"""Card 4.10: the About page builds, reads its texts from JSON, and the app imports nothing from the network."""
import json
import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "breakdown_tool" / "assets"


def test_page_builds_with_version_notes_and_developer():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    app = QApplication.instance() or QApplication([])
    from breakdown_tool import __version__
    from breakdown_tool.ui import about
    page = about.build_about_page()
    assert page.version_label.text() == f"v{__version__}"
    rel = json.loads((ASSETS / "releases.json").read_text(encoding="utf-8"))
    assert [r["version"] for r in rel][:3] == ["0.5", "0.4", "0.3"]            # newest first
    assert rel[0]["version"] == __version__
    for r in rel:
        assert all(n.split(":")[0] in ("New", "Changed", "Fixed") for n in r["notes"])
    assert len(page.release_labels) == len(rel)
    html = [l.text() for l in page.release_labels]
    assert html[0].index("v0.5") < 5 and "v0.4" in html[1]
    dev = json.loads((ASSETS / "developer.json").read_text(encoding="utf-8"))
    assert page.dev_name.text() == dev["name"] == "Dickson P Jo"
    assert dev["instagram_url"] == "https://www.instagram.com/dickson_p_jo" and dev["email"] == "dicksonpjo@gmail.com"


def test_no_update_button_and_no_network_import():
    src = "\n".join(p.read_text(encoding="utf-8") for p in (ROOT / "breakdown_tool").rglob("*.py"))
    assert not re.search(r"^\s*(import|from)\s+(PySide6\.QtNetwork|urllib|requests|http\.client|socket)\b", src, re.M)
    assert "check for updates" not in src.lower()


def test_about_files_are_in_exe_and_zip_recipes():
    assert '"breakdown_tool/assets"' in (ROOT / "VFXBreakdownTool.spec").read_text()
    assert '".json"' in (ROOT / "tools" / "build_handover_zip.py").read_text()
