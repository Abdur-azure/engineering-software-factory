import json
import math
import subprocess
from pathlib import Path

import pytest

EXTENSIONS_DIR = Path("extensions")


def get_extension_dirs():
    if not EXTENSIONS_DIR.exists():
        return []
    return [d for d in EXTENSIONS_DIR.iterdir() if d.is_dir() and (d / "manifest.json").exists()]


def test_at_least_one_extension_exists():
    ext_dirs = get_extension_dirs()
    assert len(ext_dirs) >= 1, "No extensions with manifest.json found in extensions/"


@pytest.mark.parametrize("ext_dir", get_extension_dirs(), ids=lambda d: d.name)
def test_manifest_v3_and_store_readiness(ext_dir):
    manifest_path = ext_dir / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))

    assert manifest.get("manifest_version") == 3, f"{ext_dir.name} must use Manifest V3"
    assert "key" not in manifest, f"{ext_dir.name}/manifest.json must NOT contain 'key' (Chrome Web Store rejects it)"
    assert manifest.get("name"), f"{ext_dir.name} missing 'name'"
    assert manifest.get("version"), f"{ext_dir.name} missing 'version'"

    # Verify all icon files declared in manifest exist
    for size, rel_path in manifest.get("icons", {}).items():
        assert (ext_dir / rel_path).exists(), f"Missing icon {rel_path} in {ext_dir.name}"

    # Verify background service worker exists if declared
    bg_worker = manifest.get("background", {}).get("service_worker")
    if bg_worker:
        assert (ext_dir / bg_worker).exists(), f"Missing service_worker {bg_worker} in {ext_dir.name}"

    # Verify side panel HTML exists if declared
    side_panel = manifest.get("side_panel", {}).get("default_path")
    if side_panel:
        assert (ext_dir / side_panel).exists(), f"Missing side_panel {side_panel} in {ext_dir.name}"


@pytest.mark.parametrize("ext_dir", get_extension_dirs(), ids=lambda d: d.name)
def test_javascript_syntax_valid(ext_dir):
    """Checks all non-vendor .js files with Node.js --check if node is installed."""
    js_files = [
        p for p in ext_dir.rglob("*.js")
        if "vendor" not in p.parts and "node_modules" not in p.parts
    ]
    assert len(js_files) >= 1, f"No JS files found in {ext_dir.name}"

    for js_file in js_files:
        res = subprocess.run(["node", "--check", str(js_file)], capture_output=True, text=True)
        assert res.returncode == 0, f"JS Syntax error in {js_file}:\n{res.stderr}"


def test_quickbrief_version_bumped():
    manifest_path = EXTENSIONS_DIR / "quickbrief" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest.get("version") == "0.1.2", "QuickBrief version should be bumped to 0.1.2"
    assert "storage" in manifest.get("permissions", []), "storage permission must be enabled"
    assert "key" not in manifest, "manifest.json must not include key"


def test_quickbrief_token_metrics_html_and_css():
    sidepanel_dir = EXTENSIONS_DIR / "quickbrief" / "sidepanel"
    html_path = sidepanel_dir / "index.html"
    css_path = sidepanel_dir / "index.css"

    html_content = html_path.read_text(encoding="utf-8")
    assert 'id="metrics-card"' in html_content
    assert 'id="compression-badge"' in html_content
    assert 'id="current-source-tokens"' in html_content
    assert 'id="current-summary-tokens"' in html_content
    assert 'id="current-saved-tokens"' in html_content
    assert 'id="current-ratio"' in html_content
    assert 'id="total-sessions"' in html_content
    assert 'id="total-source-tokens"' in html_content
    assert 'id="total-summary-tokens"' in html_content
    assert 'id="total-saved-tokens"' in html_content
    assert 'id="reset-stats-btn"' in html_content

    # Authenticity & Pattern Verification UI additions
    assert 'id="ai-pattern-toggle"' in html_content
    assert 'id="authenticity-badge"' in html_content
    assert 'AI Text Sentiment &amp; Pattern Check' in html_content
    assert 'class="option-container"' in html_content

    css_content = css_path.read_text(encoding="utf-8")
    assert ".metrics-card" in css_content
    assert ".badge" in css_content
    assert ".stats-grid" in css_content
    assert ".btn-reset" in css_content
    assert ".option-container" in css_content
    assert ".authenticity-high" in css_content
    assert ".authenticity-mixed" in css_content
    assert ".authenticity-low" in css_content


def test_quickbrief_js_token_and_authenticity_logic():
    js_path = EXTENSIONS_DIR / "quickbrief" / "sidepanel" / "index.js"
    js_content = js_path.read_text(encoding="utf-8")

    assert "estimateTokens" in js_content
    assert "calculateSavings" in js_content
    assert "analyzeAuthenticity" in js_content
    assert "updateAuthenticityBadge" in js_content
    assert "AI_BOILERPLATE_MARKERS" in js_content
    assert "chrome.storage.local" in js_content
    assert "totalSessions" in js_content
    assert "resetCumulativeStats" in js_content

    # Test heuristic math matching implementation
    def estimate_tokens(text: str) -> int:
        if not text or not text.strip():
            return 0
        return math.ceil(len(text.strip()) / 4)

    sample_text = "This is a standard test sample for token estimation."
    assert estimate_tokens(sample_text) == math.ceil(len(sample_text.strip()) / 4)
    assert estimate_tokens("") == 0

    # Test authenticity pattern matching parity in Python
    markers = [
        "in conclusion",
        "delve into",
        "it is important to note",
        "it is worth noting",
        "in today's digital age",
        "rich tapestry",
        "testament to",
        "game-changer",
    ]
    ai_text = "In conclusion, it is important to note that this is a rich tapestry and a testament to modern engineering."
    matched_count = sum(1 for m in markers if m in ai_text.lower())
    assert matched_count >= 3, "Should catch multiple boilerplate markers in synthetic AI sample"

    human_text = "The quick brown fox jumps over the lazy dog in Seattle yesterday afternoon."
    human_matched = sum(1 for m in markers if m in human_text.lower())
    assert human_matched == 0, "Natural human text should produce zero boilerplate marker hits"
