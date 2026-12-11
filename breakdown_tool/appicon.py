"""The app icon (card 4.9): window, taskbar. Files: breakdown_tool/assets/app_icon.ico and .png (works in the .exe too)."""
from __future__ import annotations

import sys
from pathlib import Path

WIN_APP_ID = "VFXBreakdownTool.App"


def assets_dir() -> Path:
    base = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent.parent))   # PyInstaller unpacks to _MEIPASS
    return base / "breakdown_tool" / "assets"


def set_windows_app_id():
    """Without an AppUserModelID the Windows taskbar shows Python's icon. No effect on other systems."""
    if sys.platform != "win32":
        return
    try:
        import ctypes
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID(WIN_APP_ID)
    except Exception:  # noqa: BLE001 - an icon is never worth a crash
        pass


def load_icon():
    """QIcon from the .ico (PNG as fallback). Needs a QApplication."""
    from PySide6.QtGui import QIcon
    for name in ("app_icon.ico", "app_icon.png"):
        p = assets_dir() / name
        if p.exists():
            icon = QIcon(str(p))
            if not icon.isNull():
                return icon
    return QIcon()
