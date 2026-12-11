"""The desktop window (PySide6). Three drop cards, a Generate bar, projects and settings.

Look and layout follow the approved design (docs/design). Rendering runs in a worker thread so
the window stays responsive and shows progress. Thumbnails and file info are made in another
thread so a big file never freezes the window.
"""
from __future__ import annotations

import atexit
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QPointF, QSize, Qt, QThread, QUrl, Signal
from PySide6.QtGui import (QColor, QGuiApplication, QDesktopServices, QFont, QFontDatabase, QIcon, QImage,
                           QPainter, QPainterPath, QPen, QPixmap)
from PySide6.QtWidgets import (QApplication, QCheckBox, QColorDialog, QComboBox, QFrame, QGridLayout, QHBoxLayout,
                               QLabel, QLineEdit, QPushButton, QSizePolicy, QVBoxLayout, QWidget)

from .matching import find_asset_frames
from .media import _POPEN_FLAGS, ffmpeg, probe
from .project import Shot
from .render import render
from .settings import Settings
from .templates import build_plan

# --------------------------------------------------------------------------- design tokens

BG = "#1b1c1f"
PANEL = "#242528"
PANEL_2 = "#26272b"
INPUT_BG = "#1e1f22"
BORDER = "#36373c"
BORDER_HI = "#4a4b52"
TEXT = "#e4e5e8"
TEXT_2 = "#a0a3ab"
TEXT_3 = "#74777f"
ACCENT = "#f0a62b"
ACCENT_HOVER = "#f7b94f"
ACCENT_PRESSED = "#c98a1f"
ACCENT_DISABLED_BG = "#3a3324"
ACCENT_DISABLED_TEXT = "#7a6a45"
GREEN = "#4fc27a"
RED = "#e5564f"
ON_ACCENT = "#1a1205"

FONT_STACK = '"Inter", "Segoe UI", "Helvetica Neue", "DejaVu Sans", sans-serif'
UI_FONT_PT = 9


def build_stylesheet(icons: dict[str, str]) -> str:
    """The whole look of the program. `icons` maps names to PNG paths drawn at startup."""
    up, down, check = icons["up"], icons["down"], icons["check"]
    return f"""
* {{ outline: 0; }}
QWidget {{ color: {TEXT}; font-family: {FONT_STACK}; font-size: 12px; }}
QMainWindow, QDialog, QMessageBox, QInputDialog, QColorDialog {{ background: {BG}; }}
QLabel {{ background: transparent; }}
QToolTip {{ background: {PANEL}; color: {TEXT}; border: 1px solid {BORDER_HI}; padding: 4px 6px; }}

QMenuBar {{ background: #202124; color: #c2c4ca; border-bottom: 1px solid #2d2e33; padding: 0 6px; }}
QMenuBar::item {{ background: transparent; padding: 4px 9px; border-radius: 4px; }}
QMenuBar::item:selected {{ background: #33343a; color: {TEXT}; }}
QMenu {{ background: {PANEL}; color: {TEXT}; border: 1px solid {BORDER_HI}; padding: 4px; }}
QMenu::item {{ padding: 6px 26px 6px 14px; border-radius: 4px; background: transparent; }}
QMenu::item:selected {{ background: #3a3b41; }}
QMenu::item:disabled {{ color: {TEXT_3}; }}
QMenu::separator {{ height: 1px; background: {BORDER}; margin: 4px 6px; }}

QFrame#topbar {{ background: {PANEL}; border: none; border-bottom: 1px solid {BORDER}; }}
QFrame#footer {{ background: transparent; border: none; border-top: 1px solid #2d2e33; }}
QFrame#panel {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 8px; }}
QFrame#card {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 8px; }}
QFrame#card[hover="true"], QFrame#panel[hover="true"] {{ border: 1px solid {ACCENT}; }}
QFrame#row2 {{ background: {INPUT_BG}; border: 1px solid transparent; border-radius: 6px; }}
QFrame#row2[on="true"] {{ background: #2e2a22; border: 1px solid {ACCENT}; }}
QFrame#section {{ background: {PANEL}; border: 1px solid {BORDER}; border-radius: 8px; }}
QFrame#projectbox {{ background: {INPUT_BG}; border: 1px solid #2f3035; border-radius: 6px; }}
QFrame#listbox {{ background: {INPUT_BG}; border: 1px solid #2f3035; border-radius: 6px; }}
QFrame#listbox[empty="true"] {{ border: 1px dashed {BORDER_HI}; }}
QFrame#fileRow {{ background: {PANEL_2}; border: none; border-radius: 5px; }}
QFrame#divider {{ background: {BORDER}; border: none; }}
QFrame#vdivider {{ background: {BORDER}; border: none; }}
QFrame#dlgbar {{ background: transparent; border: none; border-top: 1px solid #2d2e33; }}
QScrollArea {{ background: transparent; border: none; }}
QScrollArea > QWidget > QWidget {{ background: transparent; }}
QWidget#scrollInner {{ background: transparent; }}

QLabel[role="caption"] {{ font-size: 10px; font-weight: 700; color: {TEXT_2}; }}
QLabel[role="title"] {{ font-size: 13px; font-weight: 700; }}
QLabel[role="brand"] {{ font-size: 13px; font-weight: 700; }}
QLabel[role="muted"] {{ color: {TEXT_2}; }}
QLabel[role="dim"] {{ color: {TEXT_3}; font-size: 11px; }}
QLabel[role="boldline"] {{ font-size: 13px; font-weight: 600; }}
QLabel[role="verbadge"] {{ font-size: 10px; font-weight: 600; color: {ACCENT}; border: 1px solid #5a4a26; border-radius: 10px; padding: 2px 8px; }}
QLabel[role="badge"] {{ background: {ACCENT}; color: {ON_ACCENT}; font-weight: 700; font-size: 11px; border-radius: 6px; }}
QLabel[role="badge_s"] {{ background: {ACCENT}; color: {ON_ACCENT}; font-weight: 700; font-size: 11px; border-radius: 5px; }}
QLabel[role="pill"] {{ font-size: 10px; font-weight: 600; border-radius: 10px; padding: 3px 9px; color: {TEXT_2}; background: #2b2c30; }}
QLabel[role="pill"][filled="true"] {{ color: {GREEN}; background: #1f3328; }}
QLabel[role="chip"] {{ background: {PANEL_2}; border: 1px solid {BORDER}; border-radius: 10px; padding: 3px 10px; color: {TEXT_2}; }}
QLabel[role="percent"] {{ font-size: 13px; font-weight: 600; color: {ACCENT}; }}
QLabel[role="emptytitle"] {{ color: #c2c4ca; font-weight: 600; }}
QLabel[role="emptysub"] {{ color: {TEXT_3}; }}
QLabel#dot {{ border-radius: 5px; background: {TEXT_3}; }}
QLabel#dot[state="ready"], QLabel#dot[state="done"] {{ background: {GREEN}; }}
QLabel#dot[state="working"] {{ background: {ACCENT}; }}
QLabel#dot[state="failed"] {{ background: {RED}; }}
QLabel#greendot {{ border-radius: 4px; background: {GREEN}; }}

QPushButton {{ background: #33343a; border: 1px solid #44454c; border-radius: 6px; color: {TEXT}; font-weight: 500; padding: 0 14px; }}
QPushButton:hover {{ background: #3c3d44; border: 1px solid #55565e; color: #ffffff; }}
QPushButton:pressed {{ background: #2a2b30; border: 1px solid #44454c; color: {TEXT}; }}
QPushButton:disabled {{ background: #27282c; border: 1px solid #27282c; color: #5e616a; }}

QPushButton[kind="ghost"] {{ background: transparent; border: 1px solid #3c3d43; color: {TEXT_2}; font-weight: 400; }}
QPushButton[kind="ghost"]:hover {{ background: #2c2d32; border: 1px solid {BORDER_HI}; color: {TEXT}; }}
QPushButton[kind="ghost"]:pressed {{ background: #222326; border: 1px solid #3c3d43; color: {TEXT_2}; }}
QPushButton[kind="ghost"]:disabled {{ background: transparent; border: 1px solid #2d2e33; color: #4e5159; }}

QPushButton[kind="primary"] {{ background: {ACCENT}; border: 1px solid {ACCENT}; color: {ON_ACCENT}; font-weight: 700; }}
QPushButton[kind="primary"]:hover {{ background: {ACCENT_HOVER}; border: 1px solid {ACCENT_HOVER}; color: {ON_ACCENT}; }}
QPushButton[kind="primary"]:pressed {{ background: {ACCENT_PRESSED}; border: 1px solid {ACCENT_PRESSED}; color: {ON_ACCENT}; }}
QPushButton[kind="primary"]:disabled {{ background: {ACCENT_DISABLED_BG}; border: 1px solid {ACCENT_DISABLED_BG}; color: {ACCENT_DISABLED_TEXT}; }}
QPushButton[kind="primary"][big="true"] {{ font-size: 14px; border-radius: 8px; padding: 0 34px; }}

QMessageBox QPushButton, QInputDialog QPushButton, QColorDialog QPushButton {{ min-width: 76px; min-height: 30px; }}
QMessageBox QPushButton:default, QInputDialog QPushButton:default, QColorDialog QPushButton:default {{ background: {ACCENT}; border: 1px solid {ACCENT}; color: {ON_ACCENT}; font-weight: 700; }}
QMessageBox QPushButton:default:hover, QInputDialog QPushButton:default:hover, QColorDialog QPushButton:default:hover {{ background: {ACCENT_HOVER}; border: 1px solid {ACCENT_HOVER}; }}
QMessageBox QPushButton:default:pressed, QInputDialog QPushButton:default:pressed, QColorDialog QPushButton:default:pressed {{ background: {ACCENT_PRESSED}; border: 1px solid {ACCENT_PRESSED}; }}

QLineEdit {{ background: {INPUT_BG}; border: 1px solid {BORDER}; border-radius: 6px; padding: 0 8px; min-height: 28px; selection-background-color: {ACCENT}; selection-color: {ON_ACCENT}; }}
QLineEdit:focus {{ border: 1px solid {ACCENT}; }}
QLineEdit:disabled {{ color: #5e616a; }}

QComboBox {{ background: {INPUT_BG}; border: 1px solid {BORDER}; border-radius: 6px; padding: 0 24px 0 10px; min-height: 28px; combobox-popup: 0; }}
QComboBox:hover {{ border: 1px solid {BORDER_HI}; }}
QComboBox:disabled {{ color: #5e616a; }}
QComboBox::drop-down {{ subcontrol-origin: padding; subcontrol-position: center right; width: 24px; border: none; background: transparent; }}
QComboBox::down-arrow {{ image: url("{down}"); width: 10px; height: 10px; }}
QComboBox QAbstractItemView {{ background: {PANEL}; border: 1px solid {BORDER_HI}; border-radius: 4px; selection-background-color: #3a3b41; selection-color: {TEXT}; padding: 2px; outline: 0; }}

QSpinBox, QDoubleSpinBox {{ background: {INPUT_BG}; border: 1px solid {BORDER}; border-radius: 6px; padding: 0 22px 0 8px; min-height: 26px; selection-background-color: {ACCENT}; selection-color: {ON_ACCENT}; }}
QSpinBox:focus, QDoubleSpinBox:focus {{ border: 1px solid {ACCENT}; }}
QSpinBox:disabled, QDoubleSpinBox:disabled {{ color: #5e616a; }}
QSpinBox::up-button, QDoubleSpinBox::up-button {{ subcontrol-origin: border; subcontrol-position: top right; width: 20px; border: none; border-left: 1px solid {BORDER}; border-top-right-radius: 5px; background: transparent; }}
QSpinBox::down-button, QDoubleSpinBox::down-button {{ subcontrol-origin: border; subcontrol-position: bottom right; width: 20px; border: none; border-left: 1px solid {BORDER}; border-bottom-right-radius: 5px; background: transparent; }}
QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover, QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover {{ background: #2c2d32; }}
QSpinBox::up-arrow, QDoubleSpinBox::up-arrow {{ image: url("{up}"); width: 8px; height: 8px; }}
QSpinBox::down-arrow, QDoubleSpinBox::down-arrow {{ image: url("{down}"); width: 8px; height: 8px; }}

QCheckBox {{ spacing: 10px; background: transparent; }}
QCheckBox::indicator {{ width: 16px; height: 16px; border-radius: 4px; border: 1px solid {BORDER_HI}; background: {INPUT_BG}; }}
QCheckBox::indicator:hover {{ border: 1px solid {TEXT_3}; }}
QCheckBox::indicator:checked {{ background: {ACCENT}; border: 1px solid {ACCENT}; image: url("{check}"); }}
QCheckBox::indicator:checked:hover {{ background: {ACCENT_HOVER}; border: 1px solid {ACCENT_HOVER}; }}
QCheckBox::indicator:disabled {{ background: #27282c; border: 1px solid #30313a; }}
QCheckBox::indicator:checked:disabled {{ background: {ACCENT_DISABLED_BG}; border: 1px solid {ACCENT_DISABLED_BG}; }}
QCheckBox:disabled {{ color: #5e616a; }}

QListWidget {{ background: {INPUT_BG}; border: 1px solid #2f3035; border-radius: 6px; padding: 6px; outline: 0; }}
QListWidget::item {{ height: 30px; padding-left: 10px; border-radius: 4px; border-left: 3px solid transparent; color: #c2c4ca; }}
QListWidget::item:hover {{ background: #2a2b30; }}
QListWidget::item:selected, QListWidget::item:selected:active, QListWidget::item:selected:!active {{ background: #3a3b41; border-left: 3px solid {ACCENT}; color: {TEXT}; }}

QTabWidget::pane {{ border: 1px solid {BORDER}; border-radius: 6px; background: transparent; top: -1px; }}
QTabBar {{ background: transparent; }}
QTabBar::tab {{ background: transparent; color: {TEXT_2}; padding: 8px 14px; margin-right: 4px; border: none; border-bottom: 2px solid transparent; }}
QTabBar::tab:hover {{ color: {TEXT}; }}
QTabBar::tab:selected {{ color: {TEXT}; font-weight: 700; border-bottom: 2px solid {ACCENT}; }}

QProgressBar {{ background: {INPUT_BG}; border: none; border-radius: 3px; min-height: 6px; max-height: 6px; text-align: center; }}
QProgressBar::chunk {{ background: {ACCENT}; border-radius: 3px; }}

QScrollBar:vertical {{ background: transparent; width: 10px; margin: 0; }}
QScrollBar::handle:vertical {{ background: #44454c; border-radius: 4px; min-height: 24px; margin: 1px 2px; }}
QScrollBar::handle:vertical:hover {{ background: #55565e; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; background: none; }}
QScrollBar::add-page:vertical, QScrollBar::sub-page:vertical {{ background: transparent; }}
QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 0; }}
QScrollBar::handle:horizontal {{ background: #44454c; border-radius: 4px; min-width: 24px; margin: 2px 1px; }}
QScrollBar::add-line:horizontal, QScrollBar::sub-line:horizontal {{ width: 0; background: none; }}
QScrollBar::add-page:horizontal, QScrollBar::sub-page:horizontal {{ background: transparent; }}
"""


# --------------------------------------------------------------------------- icons (drawn at startup, no SVG plugin needed)

def _poly(p: QPainter, pts):
    path = QPainterPath()
    path.moveTo(QPointF(*pts[0]))
    for x, y in pts[1:]:
        path.lineTo(QPointF(x, y))
    p.drawPath(path)


def _canvas(size: int):
    img = QImage(size, size, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    return img, p


def make_icons(folder: Path) -> dict[str, str]:
    """Draw the small arrows, the check mark and the upload icon as PNG files and return their paths."""
    folder.mkdir(parents=True, exist_ok=True)
    out: dict[str, str] = {}

    def save(name: str, img: QImage):
        path = folder / f"{name}.png"
        img.save(str(path))
        out[name] = path.as_posix()

    def pen(color, w):
        pn = QPen(QColor(color), w)
        pn.setCapStyle(Qt.PenCapStyle.RoundCap)
        pn.setJoinStyle(Qt.PenJoinStyle.RoundJoin)
        return pn

    img, p = _canvas(20)
    p.setPen(pen(TEXT_2, 2.4))
    _poly(p, [(5, 7.5), (10, 13), (15, 7.5)])
    p.end()
    save("down", img)

    img, p = _canvas(20)
    p.setPen(pen(TEXT_2, 2.4))
    _poly(p, [(5, 12.5), (10, 7), (15, 12.5)])
    p.end()
    save("up", img)

    img, p = _canvas(24)
    p.setPen(pen(ON_ACCENT, 3.2))
    _poly(p, [(5, 12.5), (10, 17.5), (19, 7)])
    p.end()
    save("check", img)

    img, p = _canvas(56)
    p.scale(56 / 24, 56 / 24)
    p.setPen(pen("#5f626a", 1.6))
    _poly(p, [(12, 16), (12, 4)])
    _poly(p, [(7, 9), (12, 4), (17, 9)])
    _poly(p, [(4, 16), (4, 19), (5, 20), (19, 20), (20, 19), (20, 16)])
    p.end()
    save("upload", img)
    return out


_ICON_DIR: Optional[Path] = None
ICONS: dict[str, str] = {}


FONT_DIR = Path(__file__).resolve().parent / "fonts"
_FONT_FAMILY: Optional[str] = None


def load_fonts() -> Optional[str]:
    """Load the bundled Inter files (card 1.2). Returns the family name, or None so the caller falls back to Segoe UI."""
    global _FONT_FAMILY
    if _FONT_FAMILY is None:
        fam = None
        for f in ("Inter-Regular", "Inter-Medium", "Inter-SemiBold", "Inter-Bold"):
            fid = QFontDatabase.addApplicationFont(str(FONT_DIR / f"{f}.ttf"))
            if fid >= 0 and not fam:
                fam = (QFontDatabase.applicationFontFamilies(fid) or [None])[0]
        _FONT_FAMILY = fam or ""
    return _FONT_FAMILY or None


def ui_font() -> QFont:
    """12 px body text in Inter (Segoe UI if the files are missing), tabular numbers where Qt supports it."""
    f = QFont(load_fonts() or "Segoe UI")
    f.setPixelSize(12)
    if hasattr(f, "setFeature"):
        try:
            f.setFeature("tnum", 1)
        except Exception:  # noqa: BLE001
            pass
    return f


def apply_style(app: QApplication):
    """Draw the icons, build the stylesheet and set the font. Call once after QApplication exists."""
    global _ICON_DIR, ICONS
    if _ICON_DIR is None:
        _ICON_DIR = Path(tempfile.mkdtemp(prefix="vfxbt_icons_"))
        atexit.register(shutil.rmtree, str(_ICON_DIR), True)
        ICONS = make_icons(_ICON_DIR)
    app.setStyleSheet(build_stylesheet(ICONS))
    app.setFont(ui_font())


# --------------------------------------------------------------------------- small helpers

def open_in_explorer(path: Path):
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))


def show_in_folder(path: Path):
    """Windows: open Explorer with the file selected. Elsewhere: open the folder the file is in."""
    path = Path(path)
    if sys.platform == "win32":
        subprocess.Popen(f'explorer /select,"{path}"', **_POPEN_FLAGS)
    else:
        open_in_explorer(path.parent)


def set_prop(w: QWidget, name: str, value):
    """Change a dynamic property and make the stylesheet re-read it."""
    w.setProperty(name, value)
    w.style().unpolish(w)
    w.style().polish(w)
    w.update()


def label(text: str = "", role: Optional[str] = None, wrap: bool = False) -> QLabel:
    lb = QLabel(text)
    if role:
        lb.setProperty("role", role)
    lb.setWordWrap(wrap)
    return lb


def button(text: str, kind: str = "secondary", height: Optional[int] = None, big: bool = False) -> QPushButton:
    b = QPushButton(text)
    b.setProperty("kind", kind)
    if big:
        b.setProperty("big", True)
    b.setFixedHeight(height or {"primary": 32, "secondary": 32, "ghost": 30}.get(kind, 32))
    b.setCursor(Qt.CursorShape.PointingHandCursor)
    b.setAutoDefault(False)
    return b


def hline(name: str = "divider") -> QFrame:
    f = QFrame()
    f.setObjectName(name)
    f.setFixedHeight(1)
    return f


def human_size(n: int) -> str:
    if n >= 1e9:
        return f"{n / 1e9:.1f} GB"
    if n >= 1e6:
        return f"{n / 1e6:.0f} MB" if n >= 1e8 else f"{n / 1e6:.1f} MB"
    return f"{max(1, round(n / 1e3))} KB"


def short(name: str, n: int = 30) -> str:
    return name if len(name) <= n else name[: n - 1] + "…"


class ElidedLabel(QLabel):
    """A one-line label that shortens its text with '…' to fit, and shows the full text as a tooltip."""

    def __init__(self, text: str = "", role: Optional[str] = None, mode=Qt.TextElideMode.ElideRight):
        super().__init__()
        self._full = ""
        self._mode = mode
        if role:
            self.setProperty("role", role)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
        self.setText(text)

    def setText(self, text: str):  # noqa: N802
        self._full = text
        self.setToolTip(text)
        self._apply()

    def fullText(self) -> str:  # noqa: N802
        return self._full

    def _apply(self):
        w = max(8, self.width())
        super().setText(self.fontMetrics().elidedText(self._full, self._mode, w))

    def resizeEvent(self, e):  # noqa: N802
        super().resizeEvent(e)
        self._apply()

    def minimumSizeHint(self):  # noqa: N802
        return QSize(8, super().minimumSizeHint().height())


class ColorButton(QPushButton):
    """A colour swatch plus its hex code. Click to pick another colour."""

    def __init__(self, color: str, title: str = "Colour", parent=None):
        super().__init__(parent)
        self.setProperty("kind", "secondary")
        self.setFixedHeight(30)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAutoDefault(False)
        self.title = title
        self.color = color
        self._paint()
        self.clicked.connect(self._pick)

    def _paint(self):
        pm = QPixmap(36, 36)
        pm.setDevicePixelRatio(2)
        pm.fill(Qt.GlobalColor.transparent)
        p = QPainter(pm)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        p.setPen(QPen(QColor("#5a5b62"), 1))
        p.setBrush(QColor(self.color))
        p.drawRoundedRect(0.5, 0.5, 17, 17, 4, 4)
        p.end()
        self.setIcon(QIcon(pm))
        self.setIconSize(QSize(18, 18))
        self.setText(self.color.upper())
        self.setMinimumWidth(18 + 8 + self.fontMetrics().horizontalAdvance("#WWWWWW") + 28)

    def _pick(self):
        c = QColorDialog.getColor(QColor(self.color), self, self.title, QColorDialog.ColorDialogOption.DontUseNativeDialog)
        if c.isValid():
            self.color = c.name()
            self._paint()


# --------------------------------------------------------------------------- worker threads

class RenderWorker(QThread):
    progress = Signal(int, int, str)
    finished_ok = Signal(object)
    failed = Signal(str)

    def __init__(self, shot: Shot, seed: Optional[int], template: Optional[str], out_path: str, st: Settings):
        super().__init__()
        self.shot, self.seed, self.template, self.out_path, self.st = shot, seed, template, out_path, st
        self._cancel = False

    def cancel(self):
        self._cancel = True

    def run(self):
        try:
            for a in self.shot.assets:
                a.anchor_frame = None
            if getattr(self.st, "auto_match_asset_frame", True):
                self.progress.emit(0, 1, "Finding the plate frame of each asset")
                find_asset_frames(self.shot, self.progress.emit, cancel=lambda: self._cancel)
            plan = build_plan(self.shot, seed=self.seed, template=self.template, settings=self.st)
            res = render(self.shot, plan, self.out_path, progress=self.progress.emit,
                         verify=self.st.verify_comp, cancel=lambda: self._cancel, settings=self.st)
            self.finished_ok.emit(res)
        except Exception as e:  # noqa: BLE001
            self.failed.emit(f"{e}\n\n{traceback.format_exc()}")


# (path, mtime, size) -> (QImage or None, info line). Filled by the thumbnail thread, read by the window.
THUMB_CACHE: dict[tuple, tuple[Optional[QImage], str]] = {}


def cache_key(path: Path) -> tuple:
    st = path.stat()
    return str(path), st.st_mtime_ns, st.st_size


def codec_label(info) -> str:
    names = {"h264": "H.264", "hevc": "H.265", "dnxhd": "DNxHD", "mpeg4": "MPEG-4"}
    if info.codec_name == "prores":
        return f"ProRes {info.profile}".strip()
    return names.get(info.codec_name, info.codec_name.upper())


def describe_file(path: Path, mi) -> str:
    """The muted line under a file name: 'codec · WxH · fps · length · size'."""
    size = human_size(path.stat().st_size)
    if mi is None:
        return size
    if mi.is_image:
        return f"{path.suffix.lstrip('.').upper()} still{' with alpha' if mi.has_alpha else ''} · {mi.width}×{mi.height} · {size}"
    return f"{codec_label(mi)} · {mi.width}×{mi.height} · {mi.fps_float:g} fps · {mi.duration:.1f} s · {size}"


def make_thumbnail(path: Path, mi) -> Optional[QImage]:
    """One frame as a 160px-wide image: the middle frame of a video, or the still itself."""
    import subprocess as sp
    cmd = [ffmpeg(), "-v", "error", "-nostdin"]
    if mi is not None and not mi.is_image and mi.duration > 0:
        cmd += ["-ss", f"{mi.duration / 2:.3f}"]
    cmd += ["-i", str(path), "-frames:v", "1", "-an", "-vf", "scale=160:-2:flags=bilinear",
            "-f", "image2pipe", "-vcodec", "png", "-"]
    out = sp.run(cmd, capture_output=True, timeout=90, **_POPEN_FLAGS)
    if out.returncode != 0 or not out.stdout:
        return None
    img = QImage.fromData(out.stdout, "PNG")
    return None if img.isNull() else img


class ThumbWorker(QThread):
    """Makes thumbnails and info lines one file at a time, off the UI thread."""
    ready = Signal(str, object, str)

    def __init__(self, files: list[Path]):
        super().__init__()
        self.files = list(files)

    def run(self):
        for f in self.files:
            if self.isInterruptionRequested():
                return
            try:
                key = cache_key(f)
            except OSError:
                continue
            if key not in THUMB_CACHE:
                mi = None
                try:
                    mi = probe(f)
                except Exception:  # noqa: BLE001
                    mi = None
                try:
                    img = make_thumbnail(f, mi)
                except Exception:  # noqa: BLE001
                    img = None
                try:
                    info = describe_file(f, mi)
                except Exception:  # noqa: BLE001
                    info = ""
                THUMB_CACHE[key] = (img, info)
            img, info = THUMB_CACHE[key]
            self.ready.emit(str(f), img, info)


THUMB_W, THUMB_H = 72, 40


def thumb_pixmap(img: Optional[QImage]) -> QPixmap:
    """Draw a thumbnail into a 72x40 rounded box on #0f1012, keeping its aspect ratio."""
    dpr = 2
    pm = QPixmap(THUMB_W * dpr, THUMB_H * dpr)
    pm.setDevicePixelRatio(dpr)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    clip = QPainterPath()
    clip.addRoundedRect(0, 0, THUMB_W, THUMB_H, 4, 4)
    p.setClipPath(clip)
    p.fillRect(0, 0, THUMB_W, THUMB_H, QColor("#0f1012"))
    if img is not None and not img.isNull():
        s = img.scaled(THUMB_W * dpr, THUMB_H * dpr, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        s.setDevicePixelRatio(dpr)
        p.drawImage(QPointF((THUMB_W - s.width() / dpr) / 2, (THUMB_H - s.height() / dpr) / 2), s)
    p.end()
    return pm


# --------------------------------------------------------------------------- dialog building blocks

class GroupPanel(QFrame):
    """A panel with an optional numbered header and one or more captioned groups of label/field rows."""

    def __init__(self, number: Optional[int] = None, title: str = "", label_width: int = 0, field_width: int = 0):
        super().__init__()
        self.setObjectName("section")
        self.label_width, self.field_width = label_width, field_width
        self.lay = QVBoxLayout(self)
        self.lay.setContentsMargins(14, 12, 14, 12)
        self.lay.setSpacing(10)
        self._grid: Optional[QGridLayout] = None
        self._row = 0
        self._groups = 0
        if number is not None:
            head = QHBoxLayout()
            head.setSpacing(10)
            b = label(str(number), "badge_s")
            b.setFixedSize(20, 20)
            b.setAlignment(Qt.AlignmentFlag.AlignCenter)
            head.addWidget(b)
            head.addWidget(label(title, "caption"))
            head.addStretch()
            self.lay.addLayout(head)
            self.group()

    def group(self, caption: str = ""):
        if self._groups and caption:
            self.lay.addWidget(hline())
        if caption:
            self.lay.addWidget(label(caption, "caption"))
        self._groups += 1
        self._grid = QGridLayout()
        self._grid.setHorizontalSpacing(12)
        self._grid.setVerticalSpacing(9)
        if self.label_width:
            self._grid.setColumnMinimumWidth(0, self.label_width)
            self._grid.setColumnStretch(1, 1)
        else:
            self._grid.setColumnStretch(0, 1)
        if self.field_width:
            self._grid.setColumnMinimumWidth(1, self.field_width)
        self._row = 0
        self.lay.addLayout(self._grid)

    def row(self, text: str, widget: QWidget | QHBoxLayout, color: str = "c2c4ca"):
        lb = QLabel(text)
        lb.setWordWrap(True)
        lb.setStyleSheet(f"color: #{color};")
        self._grid.addWidget(lb, self._row, 0, Qt.AlignmentFlag.AlignVCenter)
        if isinstance(widget, QWidget):
            if self.field_width and not isinstance(widget, QCheckBox):
                widget.setFixedWidth(max(widget.minimumWidth(), self.field_width + (16 if isinstance(widget, QComboBox) else 0)))
                self._grid.addWidget(widget, self._row, 1, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignRight)
            elif isinstance(widget, (QComboBox, QLineEdit)):
                self._grid.addWidget(widget, self._row, 1, Qt.AlignmentFlag.AlignVCenter)
            else:
                self._grid.addWidget(widget, self._row, 1, Qt.AlignmentFlag.AlignVCenter | Qt.AlignmentFlag.AlignLeft)
        else:
            self._grid.addLayout(widget, self._row, 1)
        self._row += 1

    def full(self, widget: QWidget):
        self._grid.addWidget(widget, self._row, 0, 1, 2)
        self._row += 1

    def note(self, text: str):
        lb = label(text, "dim", wrap=True)
        lb.setStyleSheet("font-size: 12px;")
        self._grid.addWidget(lb, self._row, 1)
        self._row += 1

    def checks(self, widgets: list[QWidget], cols: int = 2):
        g = QGridLayout()
        g.setHorizontalSpacing(12)
        g.setVerticalSpacing(9)
        for i, w in enumerate(widgets):
            g.addWidget(w, i // cols, i % cols)
        for c in range(cols):
            g.setColumnStretch(c, 1)
        self.lay.addLayout(g)


def dialog_bar(left: Optional[QPushButton], *right: QPushButton) -> QFrame:
    bar = QFrame()
    bar.setObjectName("dlgbar")
    h = QHBoxLayout(bar)
    h.setContentsMargins(0, 12, 0, 0)
    h.setSpacing(10)
    if left is not None:
        h.addWidget(left)
    h.addStretch()
    for b in right:
        h.addWidget(b)
    return bar


# --------------------------------------------------------------------------- settings dialog

def main() -> int:
    from .ui.window import MainWindow          # imported here: the window modules import this file
    # Per-monitor scaling (card 4.4): Windows 125 % / 150 % are used as they are, not rounded, so text and pictures re-fit.
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(Qt.HighDpiScaleFactorRoundingPolicy.PassThrough)
    from . import appicon
    appicon.set_windows_app_id()                # before any window: the taskbar then shows our icon, not Python's
    app = QApplication(sys.argv)
    apply_style(app)
    icon = appicon.load_icon()
    app.setWindowIcon(icon)
    w = MainWindow()
    w.setWindowIcon(icon)
    w.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
