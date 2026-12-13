import json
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
