import json
from pathlib import Path


def test_quickbrief_version_bumped():
    manifest = json.loads((Path('extensions/quickbrief/manifest.json')).read_text())
    assert manifest['version'] == '0.1.3'