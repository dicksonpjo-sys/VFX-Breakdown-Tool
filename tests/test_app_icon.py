"""Card 4.9: the app icon reaches the window, the shortcut (create and update), the .exe recipe."""
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ICO = ROOT / "breakdown_tool" / "assets" / "app_icon.ico"


def test_icon_files_exist():
    assert ICO.stat().st_size > 1000 and (ICO.parent / "app_icon.png").stat().st_size > 1000


def test_window_icon_is_not_null():
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from breakdown_tool import appicon
    app = QApplication.instance() or QApplication([])
    icon = appicon.load_icon()
    assert not icon.isNull() and icon.availableSizes()
    assert appicon.assets_dir() == ICO.parent


def test_app_id_only_acts_on_windows():
    from breakdown_tool import appicon
    appicon.set_windows_app_id()          # must never raise, on any system


def test_run_windows_bat_names_the_icon_in_create_and_update():
    lines = (ROOT / "run_windows.bat").read_text().splitlines()
    create = [l for l in lines if l.startswith("if not exist") and ".lnk" in l]
    update = [l for l in lines if l.startswith("if exist") and ".lnk" in l]
    assert create and update
    assert "app_icon.ico" in create[0] and "app_icon.ico" in update[0]
    assert "IconLocation=$i" in update[0]


def test_exe_recipe_uses_the_icon():
    spec = (ROOT / "VFXBreakdownTool.spec").read_text()
    assert 'icon="breakdown_tool/assets/app_icon.ico"' in spec and '"breakdown_tool/assets"' in spec
