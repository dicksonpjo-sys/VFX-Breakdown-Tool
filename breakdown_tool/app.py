"""The desktop window (PySide6). Three drop cards, a Generate bar, projects and settings.

Look and layout follow the approved design (docs/design). Rendering runs in a worker thread so
the window stays responsive and shows progress. Thumbnails and file info are made in another
thread so a big file never freezes the window.
"""
from __future__ import annotations

import atexit
import html
import shutil
import subprocess
import sys
import tempfile
import traceback
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QPointF, QSettings, QSize, Qt, QThread, QTimer, QUrl, Signal
from PySide6.QtGui import (QAction, QColor, QDesktopServices, QDragEnterEvent, QDropEvent, QFont, QIcon, QImage,
                           QPainter, QPainterPath, QPen, QPixmap)
from PySide6.QtWidgets import (QApplication, QCheckBox, QColorDialog, QComboBox, QDialog, QDoubleSpinBox, QFileDialog,
                               QFrame, QGridLayout, QHBoxLayout, QInputDialog, QLabel, QLineEdit, QListWidget,
                               QMainWindow, QMessageBox, QProgressBar, QPushButton, QScrollArea, QSizePolicy,
                               QSpinBox, QStackedWidget, QTabWidget, QVBoxLayout, QWidget)

from . import __version__
from . import settings as settings_mod
from .matching import find_asset_frames
from .media import _POPEN_FLAGS, ffmpeg, probe
from .project import Shot, ShotError, load_shot
from .projects import Project, ShotFolder, default_projects_root, newest_version
from .render import RenderResult, default_output_path, render
from .settings import ALL_TEMPLATES, Settings
from .templates import TEMPLATES, build_plan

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

FONT_STACK = '"Segoe UI", "Inter", "Helvetica Neue", "DejaVu Sans", sans-serif'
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
QFrame#card[hover="true"] {{ border: 1px solid {ACCENT}; }}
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


def apply_style(app: QApplication):
    """Draw the icons, build the stylesheet and set the font. Call once after QApplication exists."""
    global _ICON_DIR, ICONS
    if _ICON_DIR is None:
        _ICON_DIR = Path(tempfile.mkdtemp(prefix="vfxbt_icons_"))
        atexit.register(shutil.rmtree, str(_ICON_DIR), True)
        ICONS = make_icons(_ICON_DIR)
    app.setStyleSheet(build_stylesheet(ICONS))
    app.setFont(QFont("Segoe UI" if sys.platform == "win32" else "Inter", UI_FONT_PT))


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
                         verify=self.st.verify_comp, cancel=lambda: self._cancel)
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


# --------------------------------------------------------------------------- drop card

class FileRow(QFrame):
    """One file in a card: thumbnail, name, and an info line."""

    def __init__(self, path: Path):
        super().__init__()
        self.path = path
        self.setObjectName("fileRow")
        self.setFixedHeight(THUMB_H + 12)
        lay = QHBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(10)
        self.thumb = QLabel()
        self.thumb.setFixedSize(THUMB_W, THUMB_H)
        self.thumb.setPixmap(thumb_pixmap(None))
        lay.addWidget(self.thumb)
        col = QVBoxLayout()
        col.setSpacing(2)
        col.setContentsMargins(0, 0, 0, 0)
        self.name = ElidedLabel(path.name)
        f = self.name.font()
        f.setBold(True)
        self.name.setFont(f)
        self.name.setToolTip(str(path))
        try:
            fallback = human_size(path.stat().st_size)
        except OSError:
            fallback = ""
        self.info = ElidedLabel(fallback, role="dim")
        col.addStretch()
        col.addWidget(self.name)
        col.addWidget(self.info)
        col.addStretch()
        lay.addLayout(col, 1)

    def set_media(self, img: Optional[QImage], info: str):
        self.thumb.setPixmap(thumb_pixmap(img))
        if info:
            self.info.setText(info)
            self.info.setToolTip(f"{self.path}\n{info}")


class DropCard(QFrame):
    """One of the three folder cards. Dropping files copies them into the shot's folder."""
    changed = Signal()

    def __init__(self, kind: str, number: int, blurb: str, empty_title: str, single: bool):
        super().__init__()
        self.kind, self.single, self.empty_title = kind, single, empty_title
        self.shot_folder: Optional[ShotFolder] = None
        self.rows: dict[str, FileRow] = {}
        self._workers: list[ThumbWorker] = []
        self.setObjectName("card")
        self.setAcceptDrops(True)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(14, 14, 14, 14)
        lay.setSpacing(10)

        head = QHBoxLayout()
        head.setSpacing(10)
        badge = label(str(number), "badge")
        badge.setFixedSize(22, 22)
        badge.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.title = label(kind, "title")
        self.count = label("empty", "pill")
        head.addWidget(badge)
        head.addWidget(self.title)
        head.addStretch()
        head.addWidget(self.count)
        lay.addLayout(head)

        lay.addWidget(label(blurb, "muted", wrap=True))

        self.listbox = QFrame()
        self.listbox.setObjectName("listbox")
        self.listbox.setProperty("empty", True)
        lb = QVBoxLayout(self.listbox)
        lb.setContentsMargins(0, 0, 0, 0)
        self.stack = QStackedWidget()
        lb.addWidget(self.stack)
        # page 0: empty state
        empty = QWidget()
        el = QVBoxLayout(empty)
        el.setContentsMargins(20, 20, 20, 20)
        el.setSpacing(8)
        el.addStretch()
        icon = QLabel()
        icon.setPixmap(self._upload_pixmap())
        icon.setAlignment(Qt.AlignmentFlag.AlignCenter)
        el.addWidget(icon)
        t = label(empty_title, "emptytitle")
        t.setAlignment(Qt.AlignmentFlag.AlignCenter)
        t.setWordWrap(True)
        s = label("or use Add files…", "emptysub")
        s.setAlignment(Qt.AlignmentFlag.AlignCenter)
        el.addWidget(t)
        el.addWidget(s)
        el.addStretch()
        self.stack.addWidget(empty)
        # page 1: file rows
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        inner = QWidget()
        inner.setObjectName("scrollInner")
        self.list_layout = QVBoxLayout(inner)
        self.list_layout.setContentsMargins(8, 8, 8, 8)
        self.list_layout.setSpacing(6)
        self.list_layout.addStretch()
        self.scroll.setWidget(inner)
        self.stack.addWidget(self.scroll)
        lay.addWidget(self.listbox, 1)

        self.version_box: Optional[QComboBox] = None
        if single:
            self.version_box = QComboBox()
            self.version_box.currentIndexChanged.connect(lambda _: self.changed.emit())
            lay.addWidget(self.version_box)

        row = QHBoxLayout()
        row.setSpacing(8)
        self.add_btn = button("Add files…", "ghost", 28)
        self.add_btn.clicked.connect(self.pick_files)
        self.open_btn = button("Open folder", "ghost", 28)
        self.open_btn.clicked.connect(lambda: self.shot_folder and open_in_explorer(self.shot_folder.folder(self.kind)))
        row.addWidget(self.add_btn)
        row.addWidget(self.open_btn)
        lay.addLayout(row)

    @staticmethod
    def _upload_pixmap() -> QPixmap:
        pm = QPixmap(ICONS["upload"]) if ICONS.get("upload") else QPixmap(56, 56)
        pm.setDevicePixelRatio(2)
        return pm

    # -- data
    def set_shot(self, shot_folder: Optional[ShotFolder]):
        self.shot_folder = shot_folder
        self.refresh()

    def files(self) -> list[Path]:
        return self.shot_folder.files(self.kind) if self.shot_folder else []

    def selected_file(self) -> Optional[Path]:
        if not self.single or not self.version_box or self.version_box.count() == 0:
            return None
        return Path(self.version_box.currentData())

    def refresh(self):
        while self.list_layout.count() > 1:
            item = self.list_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        self.rows.clear()
        files = self.files()
        n = len(files)
        self.count.setText("empty" if n == 0 else f"{n} file" + ("s" if n > 1 else ""))
        set_prop(self.count, "filled", n > 0)
        set_prop(self.listbox, "empty", n == 0)
        self.stack.setCurrentIndex(1 if n else 0)
        todo: list[Path] = []
        for f in files:
            row = FileRow(f)
            self.rows[str(f)] = row
            self.list_layout.insertWidget(self.list_layout.count() - 1, row)
            try:
                cached = THUMB_CACHE.get(cache_key(f))
            except OSError:
                cached = None
            if cached:
                row.set_media(*cached)
            else:
                todo.append(f)
        if todo:
            w = ThumbWorker(todo)
            w.ready.connect(self._on_thumb)
            w.finished.connect(lambda w=w: self._worker_done(w))
            self._workers.append(w)
            w.start()
        if self.version_box is not None:
            self.version_box.blockSignals(True)
            self.version_box.clear()
            newest = newest_version(files)
            for f in sorted(files, key=lambda p: p.name):
                suffix = " (newest)" if (n > 1 and f == newest) else ""
                self.version_box.addItem(("Use: " if n > 1 else "") + f.name + suffix, str(f))
            if newest is not None:
                self.version_box.setCurrentIndex(self.version_box.findData(str(newest)))
            self.version_box.setVisible(n > 1)
            self.version_box.blockSignals(False)
        self.changed.emit()

    def _on_thumb(self, path: str, img, info: str):
        row = self.rows.get(path)
        if row is not None:
            row.set_media(img, info)

    def _worker_done(self, w: ThumbWorker):
        if w in self._workers:
            self._workers.remove(w)
        w.deleteLater()

    def thumbs_running(self) -> bool:
        return any(w.isRunning() for w in self._workers)

    def stop_workers(self):
        for w in list(self._workers):
            w.requestInterruption()
            w.wait(5000)

    # -- drops
    def dragEnterEvent(self, e: QDragEnterEvent):  # noqa: N802
        if e.mimeData().hasUrls() and self.shot_folder:
            e.acceptProposedAction()
            set_prop(self, "hover", True)

    def dragLeaveEvent(self, e):  # noqa: N802
        set_prop(self, "hover", False)

    def dropEvent(self, e: QDropEvent):  # noqa: N802
        self.dragLeaveEvent(e)
        paths = [Path(u.toLocalFile()) for u in e.mimeData().urls() if u.isLocalFile()]
        self.add_paths(paths)

    def pick_files(self):
        if not self.shot_folder:
            return
        files, _ = QFileDialog.getOpenFileNames(self, f"Add to {self.kind}", "", "Media (*.mov *.mp4 *.mxf *.mkv *.png *.jpg *.jpeg *.tif *.tiff *.exr);;All files (*)")
        self.add_paths([Path(f) for f in files])

    def add_paths(self, paths: list[Path]):
        if not self.shot_folder:
            return
        for p in paths:
            if p.is_dir():
                self.add_paths(sorted(p.iterdir()))
            elif p.is_file():
                self.shot_folder.add_file(self.kind, p)
        self.refresh()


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
                widget.setFixedWidth(self.field_width + (16 if isinstance(widget, QComboBox) else 0))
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

class SettingsDialog(QDialog):
    def __init__(self, st: Settings, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.st = st
        self.setMinimumWidth(680)
        self.resize(680, 640)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(12)
        self.tabs = QTabWidget()
        self.tabs.tabBar().setDrawBase(False)
        lay.addWidget(self.tabs, 1)
        self.widgets: dict[str, QWidget] = {}

        def dbl(name, lo, hi, step=0.05, suffix=" s"):
            w = QDoubleSpinBox()
            w.setRange(lo, hi)
            w.setSingleStep(step)
            w.setDecimals(2)
            w.setSuffix(suffix)
            w.setValue(getattr(st, name))
            self.widgets[name] = w
            return w

        def integer(name, lo, hi, suffix=""):
            w = QSpinBox()
            w.setRange(lo, hi)
            w.setSuffix(suffix)
            w.setValue(getattr(st, name))
            self.widgets[name] = w
            return w

        def check(name, text=""):
            w = QCheckBox(text)
            w.setChecked(bool(getattr(st, name)))
            self.widgets[name] = w
            return w

        def combo(name, options):
            w = QComboBox()
            w.addItems(options)
            w.setCurrentText(str(getattr(st, name)))
            self.widgets[name] = w
            return w

        def panel() -> GroupPanel:
            return GroupPanel(label_width=0, field_width=96)

        def tab(title: str, left: list[GroupPanel], right: list[GroupPanel]):
            inner = QWidget()
            inner.setObjectName("scrollInner")
            cols = QHBoxLayout(inner)
            cols.setContentsMargins(12, 12, 12, 12)
            cols.setSpacing(12)
            for col in (left, right):
                v = QVBoxLayout()
                v.setSpacing(12)
                for p in col:
                    v.addWidget(p)
                v.addStretch()
                cols.addLayout(v, 1)
            sc = QScrollArea()
            sc.setWidgetResizable(True)
            sc.setFrameShape(QFrame.Shape.NoFrame)
            sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            sc.setWidget(inner)
            self.tabs.addTab(sc, title)

        # Pacing
        a = panel()
        a.group("AROUND EACH WIPE")
        a.row("Hold before each wipe", dbl("hold_before_wipe", 0, 5))
        a.row("Wipe duration", dbl("wipe_duration", 0.1, 5))
        a.row("Hold after each wipe", dbl("hold_after_wipe", 0, 5))
        a.group("INTO THE FINAL COMP")
        a.row("Morph into final comp", dbl("morph_duration", 0.1, 5))
        a.row("Hold on comp frame before it plays", dbl("hold_on_comp", 0, 5))
        b = panel()
        b.group("STYLE TIMING")
        b.row("Rewind speed (style C)", dbl("reverse_speed", 1, 8, 1, "x"))
        b.row("Split-screen rest (style E)", dbl("split_hold", 0, 5))
        b.row("Matte flash length (style F)", dbl("matte_flash", 0.05, 2))
        b.group("FLICKER (STYLE G)")
        b.row("Flicker count", integer("flicker_count", 1, 10))
        b.row("Flicker length", dbl("flicker_duration", 0.05, 1))
        tab("Pacing", [a], [b])

        # Wipe look
        self.widgets["line_color"] = ColorButton(st.line_color, "Edge line colour")
        a = panel()
        a.group("EDGE LINE")
        a.row("Line width (at 1080p)", integer("line_width_px", 0, 60, " px"))
        a.row("Line brightness", dbl("line_brightness", 0, 1, 0.05, ""))
        a.row("Line colour", self.widgets["line_color"])
        a.row("Glow width (at 1080p)", integer("glow_px", 0, 300, " px"))
        a.group("NOT-YET-REVEALED SIDE")
        a.row("Dim to", dbl("before_dim", 0.2, 1.0, 0.05, ""))
        a.row("Desaturate to", dbl("before_saturation", 0.0, 1.0, 0.05, ""))
        a.row("Final morph feather", dbl("morph_softness", 0.01, 0.9, 0.01, ""))
        b = panel()
        b.group("ANGLES AND FEATHER")
        b.row("Wipe direction", combo("direction", ["random", "forward", "reverse"]))
        b.row("Angled wipes: min angle", dbl("angle_min", 0, 89, 1, " deg"))
        b.row("Angled wipes: max angle", dbl("angle_max", 0, 89, 1, " deg"))
        b.row("Soft wipes: min feather", dbl("softness_min", 0.01, 0.9, 0.01, ""))
        b.row("Soft wipes: max feather", dbl("softness_max", 0.01, 0.9, 0.01, ""))
        b.group("ALLOWED WIPES")
        b.checks([check("allow_vertical", "Vertical"), check("allow_horizontal", "Horizontal"),
                  check("allow_angled", "Angled"), check("allow_soft", "Soft edge")])
        tab("Wipe look", [a], [b])

        # Templates
        a = panel()
        a.group("ALLOWED STYLES")
        self.template_checks: dict[str, QCheckBox] = {}
        for key in ALL_TEMPLATES:
            c = QCheckBox(f"{key}. {TEMPLATES[key]}")
            c.setChecked(key in st.allowed_templates)
            self.template_checks[key] = c
            a.full(c)
        b = panel()
        b.group("VARIETY")
        b.full(check("avoid_repeat_template", "Never the same style twice in a row"))
        b.group("ASSET FRAMES")
        b.full(check("auto_match_asset_frame", "Find each still asset's plate frame automatically"))
        b.row("Otherwise, pick from", combo("asset_frame_zone", ["middle", "start", "end", "random"]))
        tab("Templates", [a], [b])

        # Output
        a = panel()
        a.group("VERIFICATION")
        a.full(check("verify_comp", "Verify final comp is identical after export"))
        b = panel()
        b.group("SCALING")
        b.row("Upscale filter", combo("upscale_filter", ["lanczos", "cubic"]))
        tab("Output", [a], [b])

        restore = button("Restore defaults", "ghost")
        restore.clicked.connect(self.restore)
        cancel = button("Cancel", "secondary")
        cancel.clicked.connect(self.reject)
        save = button("Save", "primary")
        save.setDefault(True)
        save.setAutoDefault(True)
        save.clicked.connect(self.accept)
        lay.addWidget(dialog_bar(restore, cancel, save))

    def restore(self):
        self.st = Settings()
        self.done(2)

    def result_settings(self) -> Settings:
        st = self.st
        for name, w in self.widgets.items():
            if isinstance(w, (QDoubleSpinBox, QSpinBox)):
                setattr(st, name, w.value())
            elif isinstance(w, QCheckBox):
                setattr(st, name, w.isChecked())
            elif isinstance(w, QComboBox):
                setattr(st, name, w.currentText())
            elif isinstance(w, ColorButton):
                setattr(st, name, w.color or "#FFFFFF")
            elif isinstance(w, QLineEdit):
                setattr(st, name, w.text().strip() or "#FFFFFF")
        st.allowed_templates = [k for k, c in self.template_checks.items() if c.isChecked()] or ALL_TEMPLATES[:]
        if st.angle_max < st.angle_min:
            st.angle_min, st.angle_max = st.angle_max, st.angle_min
        if st.softness_max < st.softness_min:
            st.softness_min, st.softness_max = st.softness_max, st.softness_min
        return st


# --------------------------------------------------------------------------- options shown before each render

WIPE_CHOICES = [
    ("random", "Random mix (a different wipe per asset)"),
    ("vertical", "Vertical line"),
    ("horizontal", "Horizontal line"),
    ("angled", "Angled line"),
    ("soft_vertical", "Soft edge, vertical"),
    ("soft_angled", "Soft edge, angled"),
]
TEMPLATE_HELP = {
    "A": "Plate plays, then cuts to the asset frame and wipes each asset in.",
    "B": "Plate plays, replays up to the asset frame, then the wipes.",
    "C": "Plate plays, rewinds fast to the asset frame, then the wipes.",
    "D": "Plate plays and stops at each asset's frame for its wipe.",
    "E": "Each wipe parks half way, showing before and after side by side.",
    "F": "Each asset's black-and-white matte flashes before it wipes in.",
    "G": "Quick flips between plate and final comp, then the wipes.",
}


class GenerateDialog(QDialog):
    """Pick the breakdown style and transition before the video is made."""

    def __init__(self, st: Settings, shot: Shot, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Breakdown options")
        self.setFixedWidth(600)
        self.st = st
        self.open_more = False
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(12)

        chips = QHBoxLayout()
        chips.setSpacing(8)

        def chip(name: str, value: str):
            c = label(f"{name} <span style='color:{TEXT}; font-weight:600'>{html.escape(value)}</span>", "chip")
            c.setTextFormat(Qt.TextFormat.RichText)
            c.setToolTip(value)
            return c
        chips.addWidget(chip("Plate", short(Path(shot.plate.path).name)))
        chips.addWidget(chip("Comp", short(Path(shot.comp.path).name)))
        chips.addWidget(chip("Assets", str(len(shot.assets))))
        chips.addStretch()
        lay.addLayout(chips)

        # 1. style
        p1 = GroupPanel(1, "BREAKDOWN STYLE", label_width=130)
        self.template = QComboBox()
        self.template.addItem("Random (different from the last shot)", "random")
        for k in ALL_TEMPLATES:
            self.template.addItem(f"{k}. {TEMPLATES[k]}", k)
        self.template.setCurrentIndex(max(0, self.template.findData(st.template_choice)))
        self.template_help = label("", "dim", wrap=True)
        self.template_help.setStyleSheet("font-size: 12px;")
        self.template.currentIndexChanged.connect(self._update_help)
        p1.row("Style", self.template, "a0a3ab")
        p1.full(self.template_help)
        lay.addWidget(p1)

        # 2. transition
        p2 = GroupPanel(2, "TRANSITION", label_width=130)
        self.wipe = QComboBox()
        for key, text in WIPE_CHOICES:
            self.wipe.addItem(text, key)
        self.wipe.setCurrentIndex(max(0, self.wipe.findData(st.wipe_style_choice)))
        p2.row("Wipe type", self.wipe, "a0a3ab")
        self.direction = QComboBox()
        for key, text in [("random", "Random"), ("forward", "Left to right / top to bottom"),
                          ("reverse", "Right to left / bottom to top")]:
            self.direction.addItem(text, key)
        self.direction.setCurrentIndex(max(0, self.direction.findData(st.direction)))
        p2.row("Direction", self.direction, "a0a3ab")
        self.line_on = QCheckBox("Show a bright line on the wipe edge")
        self.line_on.setChecked(st.line_width_px > 0 or st.glow_px > 0)
        p2.row("Edge line", self.line_on, "a0a3ab")
        self.line_width = QSpinBox()
        self.line_width.setRange(1, 60)
        self.line_width.setSuffix(" px")
        self.line_width.setValue(max(1, st.line_width_px))
        self.line_width.setFixedWidth(110)
        self.color_btn = ColorButton(st.line_color, "Edge line colour")
        wl = QHBoxLayout()
        wl.setSpacing(10)
        wl.addWidget(self.line_width)
        cl = QLabel("Colour")
        cl.setStyleSheet(f"color: {TEXT_2};")
        wl.addSpacing(4)
        wl.addWidget(cl)
        wl.addWidget(self.color_btn)
        wl.addStretch()
        p2.row("Line width", wl, "a0a3ab")
        self.line_on.toggled.connect(lambda on: (self.line_width.setEnabled(on), self.color_btn.setEnabled(on)))
        self.line_width.setEnabled(self.line_on.isChecked())
        self.color_btn.setEnabled(self.line_on.isChecked())
        lay.addWidget(p2)

        # 3. timing
        p3 = GroupPanel(3, "TIMING", label_width=130)
        self.wipe_dur = QDoubleSpinBox()
        self.wipe_dur.setRange(0.1, 5)
        self.wipe_dur.setSingleStep(0.1)
        self.wipe_dur.setSuffix(" s")
        self.wipe_dur.setValue(st.wipe_duration)
        self.wipe_dur.setFixedWidth(110)
        p3.row("Wipe duration", self.wipe_dur, "a0a3ab")
        self.hold_after = QDoubleSpinBox()
        self.hold_after.setRange(0, 5)
        self.hold_after.setSingleStep(0.1)
        self.hold_after.setSuffix(" s")
        self.hold_after.setValue(st.hold_after_wipe)
        self.hold_after.setFixedWidth(110)
        p3.row("Hold after each wipe", self.hold_after, "a0a3ab")
        self.match = QCheckBox("Find the plate frame each asset image was made from")
        self.match.setChecked(st.auto_match_asset_frame)
        p3.row("Asset frames", self.match, "a0a3ab")
        lay.addWidget(p3)

        lay.addStretch()
        more = button("More settings…", "ghost")
        more.clicked.connect(self._more)
        cancel = button("Cancel", "secondary")
        cancel.clicked.connect(self.reject)
        go = button("GENERATE", "primary", 38, big=True)
        go.setProperty("big", True)
        go.setStyleSheet("padding: 0 30px;")
        go.setDefault(True)
        go.setAutoDefault(True)
        go.clicked.connect(self.accept)
        lay.addWidget(dialog_bar(more, cancel, go))
        self._update_help()

    def _update_help(self):
        k = self.template.currentData()
        self.template_help.setText(TEMPLATE_HELP.get(k, "A style is picked at random, never the same as the previous shot."))

    def _more(self):
        self.open_more = True
        self.reject()

    def result_settings(self) -> Settings:
        st = self.st
        st.template_choice = self.template.currentData()
        st.wipe_style_choice = self.wipe.currentData()
        st.direction = self.direction.currentData()
        if self.line_on.isChecked():
            st.line_width_px = self.line_width.value()
            if st.glow_px <= 0:
                st.glow_px = Settings().glow_px
        else:
            st.line_width_px, st.glow_px = 0, 0
        st.line_color = self.color_btn.color
        st.wipe_duration = self.wipe_dur.value()
        st.hold_after_wipe = self.hold_after.value()
        st.auto_match_asset_frame = self.match.isChecked()
        return st


# --------------------------------------------------------------------------- main window

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VFX Breakdown Tool")
        self.resize(1280, 800)
        self.setMinimumSize(1000, 660)
        self.st = settings_mod.load()
        self.qs = QSettings("VFXBreakdownTool", "app")
        self.project: Optional[Project] = None
        self.shot_folder: Optional[ShotFolder] = None
        self.worker: Optional[RenderWorker] = None
        self.last_result: Optional[RenderResult] = None
        self._status_timer = QTimer(self)
        self._status_timer.setSingleShot(True)
        self._status_timer.setInterval(0)
        self._status_timer.timeout.connect(self._refresh_status_now)

        self._build_menu()
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # top bar
        top = QFrame()
        top.setObjectName("topbar")
        top.setFixedHeight(52)
        tl = QHBoxLayout(top)
        tl.setContentsMargins(20, 0, 20, 0)
        tl.setSpacing(14)
        tl.addWidget(label("VFX BREAKDOWN TOOL", "brand"))
        vb = label(f"v{__version__}", "verbadge")
        vb.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
        vb.setFixedHeight(20)
        tl.addWidget(vb, 0, Qt.AlignmentFlag.AlignVCenter)
        vd = QFrame()
        vd.setObjectName("vdivider")
        vd.setFixedSize(1, 20)
        tl.addWidget(vd)
        self.crumb = QLabel()
        self.crumb.setTextFormat(Qt.TextFormat.RichText)
        tl.addWidget(self.crumb)
        tl.addStretch()
        gd = QLabel()
        gd.setObjectName("greendot")
        gd.setFixedSize(8, 8)
        tl.addWidget(gd)
        tl.addSpacing(-6)
        tl.addWidget(label("Offline · nothing leaves this machine", "muted"))
        root.addWidget(top)

        body = QHBoxLayout()
        body.setContentsMargins(20, 16, 20, 16)
        body.setSpacing(16)
        root.addLayout(body, 1)

        # left: project / shots
        side = QFrame()
        side.setObjectName("panel")
        side.setFixedWidth(232)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(14, 14, 14, 14)
        sl.setSpacing(10)
        sl.addWidget(label("PROJECT", "caption"))
        pbox = QFrame()
        pbox.setObjectName("projectbox")
        pl = QVBoxLayout(pbox)
        pl.setContentsMargins(12, 10, 12, 10)
        pl.setSpacing(2)
        self.project_name = ElidedLabel("No project", role="boldline")
        self.project_path = ElidedLabel("Create or open one below", role="dim", mode=Qt.TextElideMode.ElideMiddle)
        pl.addWidget(self.project_name)
        pl.addWidget(self.project_path)
        sl.addWidget(pbox)
        pr = QHBoxLayout()
        pr.setSpacing(8)
        newp = button("New", height=30)
        newp.clicked.connect(self.new_project)
        openp = button("Open", height=30)
        openp.clicked.connect(self.open_project)
        self.save_btn = button("Save", height=30)
        self.save_btn.clicked.connect(self.save_project)
        self.save_btn.setEnabled(False)
        for b in (newp, openp, self.save_btn):
            pr.addWidget(b, 1)
        sl.addLayout(pr)
        sl.addSpacing(2)
        sl.addWidget(hline())
        sh = QHBoxLayout()
        sh.addWidget(label("SHOTS", "caption"))
        sh.addStretch()
        self.shot_count = label("0", "dim")
        sh.addWidget(self.shot_count)
        sl.addLayout(sh)
        self.shot_list = QListWidget()
        self.shot_list.currentTextChanged.connect(self.select_shot)
        sl.addWidget(self.shot_list, 1)
        adds = button("+ Add shot", height=30)
        adds.clicked.connect(self.add_shot)
        sl.addWidget(adds)
        openshot = button("Open shot folder", "ghost")
        openshot.clicked.connect(lambda: self.shot_folder and open_in_explorer(self.shot_folder.path))
        sl.addWidget(openshot)
        body.addWidget(side)

        # middle: cards + generate bar
        mid = QVBoxLayout()
        mid.setSpacing(16)
        body.addLayout(mid, 1)
        grid = QGridLayout()
        grid.setSpacing(14)
        self.card_in = DropCard("INPUT", 1, "The plate. One video file straight from editorial.", "Drop the plate here", single=True)
        self.card_as = DropCard("ASSETS", 2, "Everything used in the shot: stock, paint-overs, PNGs, AI clips. One wipe per file.", "Drop the assets here", single=False)
        self.card_out = DropCard("OUTPUT", 3, "The final comp from Nuke. Never re-encoded.", "Drop the final comp here", single=True)
        for i, c in enumerate((self.card_in, self.card_as, self.card_out)):
            c.setMinimumWidth(0)
            grid.addWidget(c, 0, i)
            grid.setColumnStretch(i, 1)
            c.changed.connect(self.refresh_status)
        mid.addLayout(grid, 1)

        bar = QFrame()
        bar.setObjectName("panel")
        bl = QVBoxLayout(bar)
        bl.setContentsMargins(16, 14, 16, 14)
        bl.setSpacing(10)
        row = QHBoxLayout()
        row.setSpacing(10)
        self.dot = QLabel()
        self.dot.setObjectName("dot")
        self.dot.setFixedSize(10, 10)
        self.dot.setProperty("state", "idle")
        row.addWidget(self.dot)
        row.addSpacing(4)
        txt = QVBoxLayout()
        txt.setSpacing(2)
        self.status_main = ElidedLabel("Open or create a project to begin.", role="boldline")
        self.status_sub = ElidedLabel("", role="muted")
        txt.addWidget(self.status_main)
        txt.addWidget(self.status_sub)
        row.addLayout(txt, 1)
        self.percent = label("", "percent")
        self.percent.setVisible(False)
        row.addWidget(self.percent)
        row.addSpacing(4)
        self.settings_btn = button("Settings", height=34)
        self.settings_btn.clicked.connect(self.open_settings)
        row.addWidget(self.settings_btn)
        self.open_video_btn = button("Open video", height=34)
        self.open_video_btn.clicked.connect(lambda: self.last_result and open_in_explorer(Path(self.last_result.output_path)))
        self.open_video_btn.setVisible(False)
        row.addWidget(self.open_video_btn)
        self.show_folder_btn = button("Show in folder", height=34)
        self.show_folder_btn.clicked.connect(self.show_result_in_folder)
        self.show_folder_btn.setVisible(False)
        row.addWidget(self.show_folder_btn)
        self.cancel_btn = button("Cancel", height=34)
        self.cancel_btn.clicked.connect(self.cancel_render)
        self.cancel_btn.setVisible(False)
        row.addWidget(self.cancel_btn)
        self.generate_btn = button("GENERATE", "primary", 42, big=True)
        self.generate_btn.clicked.connect(self.generate)
        self.generate_btn.setEnabled(False)
        row.addWidget(self.generate_btn)
        bl.addLayout(row)
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setFixedHeight(6)
        self.progress.setVisible(False)
        bl.addWidget(self.progress)
        mid.addWidget(bar)

        # footer
        foot = QFrame()
        foot.setObjectName("footer")
        foot.setFixedHeight(28)
        fl = QHBoxLayout(foot)
        fl.setContentsMargins(20, 0, 20, 0)
        fl.addWidget(label("Breakdowns are saved in the shot's BREAKDOWN folder, auto-versioned.", "dim"))
        fl.addStretch()
        fl.addWidget(label(f"v{__version__}", "dim"))
        root.addWidget(foot)

        self.update_crumb()
        self._set_status("idle", "Open or create a project to begin.", "")
        last = self.qs.value("last_project", "")
        if last and Path(last, "project.json").exists():
            self.load_project(Project.open(Path(last)))

    # -- menu
    def _build_menu(self):
        m = self.menuBar().addMenu("File")
        self.save_action: Optional[QAction] = None
        for text, fn, key in (("New project", self.new_project, "Ctrl+N"), ("Open project", self.open_project, "Ctrl+O"),
                              ("Save project", self.save_project, "Ctrl+S"), ("Add shot", self.add_shot, "Ctrl+Shift+N"),
                              (None, None, None), ("Settings", self.open_settings, "Ctrl+,"), (None, None, None),
                              ("Quit", self.close, "Ctrl+Q")):
            if text is None:
                m.addSeparator()
                continue
            a = QAction(text, self)
            a.setShortcut(key)
            a.triggered.connect(fn)
            m.addAction(a)
            if text == "Save project":
                self.save_action = a
                a.setEnabled(False)
        h = self.menuBar().addMenu("Help")
        a = QAction("How it works", self)
        a.triggered.connect(lambda: QMessageBox.information(self, "How it works",
            "1. New project, then Add shot.\n2. Drop the plate on INPUT, every asset on ASSETS, the final comp on OUTPUT.\n"
            "3. Press GENERATE. The breakdown is written to the shot's BREAKDOWN folder.\n\n"
            "The final comp is copied without re-encoding and verified frame by frame.\n"
            "Everything runs on this machine. No internet is used."))
        h.addAction(a)

    # -- projects
    def new_project(self):
        name, ok = QInputDialog.getText(self, "New project", "Project name:")
        if not ok or not name.strip():
            return
        root = Path(self.qs.value("projects_root", str(default_projects_root())))
        self.load_project(Project.create(root, name.strip()))
        self.add_shot()

    def open_project(self):
        root = Path(self.qs.value("projects_root", str(default_projects_root())))
        root.mkdir(parents=True, exist_ok=True)
        d = QFileDialog.getExistingDirectory(self, "Open project folder", str(root))
        if not d:
            return
        p = Path(d)
        if not (p / "project.json").exists():
            if QMessageBox.question(self, "Not a project", "This folder has no project.json. Turn it into a project?") != QMessageBox.StandardButton.Yes:
                return
            proj = Project.create(p.parent, p.name)
        else:
            proj = Project.open(p)
        self.load_project(proj)

    def save_project(self):
        if not self.project:
            return
        self.project.save()
        prev = self.status_sub.fullText()
        self.status_sub.setText("Project saved")

        def restore():
            if self.status_sub.fullText() == "Project saved":
                self.status_sub.setText(prev)
        QTimer.singleShot(3000, restore)

    def load_project(self, proj: Project):
        self.project = proj
        self.qs.setValue("last_project", str(proj.path))
        self.project_name.setText(proj.name)
        self.project_path.setText(str(proj.path))
        self.save_btn.setEnabled(True)
        if self.save_action:
            self.save_action.setEnabled(True)
        self.shot_count.setText(str(len(proj.shots)))
        self.shot_list.blockSignals(True)
        self.shot_list.clear()
        self.shot_list.addItems(proj.shots)
        self.shot_list.blockSignals(False)
        if proj.shots:
            self.shot_list.setCurrentRow(len(proj.shots) - 1)
        else:
            self.select_shot("")
        self._bold_current_shot()
        self.update_crumb()

    def add_shot(self):
        if not self.project:
            QMessageBox.information(self, "No project", "Create or open a project first.")
            return
        name, ok = QInputDialog.getText(self, "Add shot", "Shot name (e.g. SH0420):")
        if not ok or not name.strip():
            return
        s = self.project.add_shot(name.strip())
        self.load_project(self.project)
        self.shot_list.setCurrentRow(self.project.shots.index(s.name))

    def select_shot(self, name: str):
        self.shot_folder = self.project.shot(name) if (self.project and name) else None
        for c in (self.card_in, self.card_as, self.card_out):
            c.set_shot(self.shot_folder)
        self.last_result = None
        self.open_video_btn.setVisible(False)
        self.show_folder_btn.setVisible(False)
        self.generate_btn.setText("GENERATE")
        self._bold_current_shot()
        self.update_crumb()
        self.refresh_status()

    def _bold_current_shot(self):
        cur = self.shot_list.currentRow()
        for i in range(self.shot_list.count()):
            it = self.shot_list.item(i)
            f = it.font()
            f.setBold(i == cur)
            it.setFont(f)

    def update_crumb(self):
        def part(name, value):
            return f"<span style='color:{TEXT_2}'>{name}</span> <b>{html.escape(value)}</b>"
        if not self.project:
            self.crumb.setText(f"<span style='color:{TEXT_2}'>No project open</span>")
        elif not self.shot_folder:
            self.crumb.setText(part("Project", self.project.name))
        else:
            self.crumb.setText(part("Project", self.project.name) + f" <span style='color:#5f626a'>&nbsp;›&nbsp;</span> " +
                               part("Shot", self.shot_folder.name))

    # -- status
    def _set_status(self, state: str, main: str, sub: str):
        set_prop(self.dot, "state", state)
        self.status_main.setText(main)
        self.status_sub.setText(sub)

    def refresh_status(self):
        self._status_timer.start()

    def _refresh_status_now(self):
        if self.worker and self.worker.isRunning():
            return
        if not self.shot_folder:
            self._set_status("idle", "Open or create a project, then add a shot.", "")
            self.generate_btn.setEnabled(False)
            return
        try:
            shot = self.current_shot()
        except ShotError as e:
            self._set_status("idle", "Not ready yet", str(e))
            self.generate_btn.setEnabled(False)
            return
        except Exception as e:  # noqa: BLE001
            self._set_status("failed", "Could not read a file.", str(e))
            self.generate_btn.setEnabled(False)
            return
        notes = [f"Export will match the comp: {shot.comp.describe()}. Press GENERATE to choose the style."] + shot.warnings[:3]
        self._set_status("ready", "Ready. Three folders filled.", "  ".join(notes))
        self.generate_btn.setEnabled(True)

    def current_shot(self) -> Shot:
        sf = self.shot_folder
        return load_shot(sf.folder("INPUT"), sf.folder("ASSETS"), sf.folder("OUTPUT"),
                         plate_file=self.card_in.selected_file(), comp_file=self.card_out.selected_file())

    # -- settings
    def open_settings(self):
        dlg = SettingsDialog(self.st, self)
        r = dlg.exec()
        if r == QDialog.DialogCode.Accepted:
            self.st = dlg.result_settings()
        elif r == 2:
            self.st = Settings()
        else:
            return
        settings_mod.save(self.st)

    # -- generate
    def generate(self):
        try:
            shot = self.current_shot()
        except Exception as e:  # noqa: BLE001
            QMessageBox.warning(self, "Not ready", str(e))
            return
        dlg = GenerateDialog(self.st, shot, self)
        if dlg.exec() != QDialog.DialogCode.Accepted:
            if dlg.open_more:
                self.open_settings()
                self.generate()          # back to the options window with the new settings
            return
        self.st = dlg.result_settings()
        settings_mod.save(self.st)
        template = None if self.st.template_choice == "random" else self.st.template_choice
        out = default_output_path(shot, self.shot_folder.folder("BREAKDOWN"))
        self.worker = RenderWorker(shot, None, template, out, self.st)
        self.worker.progress.connect(self.on_progress)
        self.worker.finished_ok.connect(self.on_done)
        self.worker.failed.connect(self.on_failed)
        self.generate_btn.setEnabled(False)
        self.cancel_btn.setVisible(True)
        self.open_video_btn.setVisible(False)
        self.show_folder_btn.setVisible(False)
        self.progress.setVisible(True)
        self.progress.setValue(0)
        self.percent.setText("0%")
        self.percent.setVisible(True)
        self._set_status("working", "Generating…", "Reading the plate")
        self.worker.start()

    def cancel_render(self):
        if self.worker:
            self.worker.cancel()
            self.status_sub.setText("Cancelling after the current frame...")

    def on_progress(self, done: int, total: int, msg: str):
        self.progress.setMaximum(max(1, total))
        self.progress.setValue(done)
        self.percent.setText(f"{100 * done / max(1, total):.0f}%")
        self.status_sub.setText(msg)

    def _render_finished_ui(self):
        self.progress.setVisible(False)
        self.percent.setVisible(False)
        self.cancel_btn.setVisible(False)

    def on_done(self, res: RenderResult):
        self.last_result = res
        self._render_finished_ui()
        self.open_video_btn.setVisible(True)
        self.show_folder_btn.setVisible(True)
        self.generate_btn.setEnabled(True)
        self.generate_btn.setText("GENERATE AGAIN")
        fps = res.plan_fps
        verified = {True: "Final comp untouched, verified.", False: "WARNING: final comp verification FAILED.", None: "Final comp not verified."}[res.comp_verified]
        p = res.plan
        sub = (f"Style {p.template} ({TEMPLATES[p.template]}) · {len(p.asset_order)} assets · {res.total_frames / fps:.1f} s · "
               f"saved as {Path(res.output_path).name}" + ("  " + "  ".join(res.warnings) if res.warnings else ""))
        self._set_status("failed" if res.comp_verified is False else "done", f"Done in {res.seconds:.0f} s. {verified}", sub)
        if self.shot_folder:
            self.shot_folder.add_history({"template": p.template, "seed": p.seed, "output": Path(res.output_path).name,
                                          "verified": res.comp_verified, "asset_order": p.asset_order, "wipes": p.wipe_styles})

    def on_failed(self, msg: str):
        self._render_finished_ui()
        self.generate_btn.setEnabled(True)
        cancelled = "Cancelled" in msg
        self._set_status("idle" if cancelled else "failed", "Cancelled." if cancelled else "Generation failed.", msg.splitlines()[0])
        if not cancelled:
            QMessageBox.critical(self, "Generation failed", msg)

    def show_result_in_folder(self):
        if self.last_result:
            show_in_folder(Path(self.last_result.output_path))

    def closeEvent(self, e):  # noqa: N802
        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait(15000)
        for c in (self.card_in, self.card_as, self.card_out):
            c.stop_workers()
        super().closeEvent(e)


def main() -> int:
    app = QApplication(sys.argv)
    apply_style(app)
    w = MainWindow()
    w.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
