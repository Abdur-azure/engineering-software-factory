import json
from pathlib import Path

EXTENSIONS_DIR = Path("extensions")

def test_tablesnap_version_and_history():
    manifest_path = EXTENSIONS_DIR / "tablesnap" / "manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    assert manifest.get("version") == "1.0.2"
    assert "storage" in manifest.get("permissions", [])

def test_tablesnap_history_persistence():
    js_path = EXTENSIONS_DIR / "tablesnap" / "popup.js"
    js_content = js_path.read_text(encoding="utf-8")
    assert "chrome.storage.local.get" in js_content
    assert "chrome.storage.local.set" in js_content
    assert "exportHistory" in js_content