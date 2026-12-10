"""The desktop window (PySide6). Three drop zones, a Generate button, projects and settings.

Layout follows the approved design: a top bar, a project/shot column on the left, the three
drop cards in the middle, and the Generate bar at the bottom. Rendering runs in a worker
thread so the window stays responsive and shows progress.
"""
from __future__ import annotations

import os
import subprocess
import sys
import traceback
from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, QThread, Signal, QSettings, QUrl
from PySide6.QtGui import QAction, QDesktopServices, QDragEnterEvent, QDropEvent, QFont
from PySide6.QtWidgets import (QApplication, QCheckBox, QColorDialog, QComboBox, QDialog, QDialogButtonBox, QDoubleSpinBox, QFileDialog,
                               QFormLayout, QFrame, QGridLayout, QGroupBox, QHBoxLayout, QInputDialog, QLabel, QLineEdit,
                               QListWidget, QMainWindow, QMessageBox, QProgressBar, QPushButton, QScrollArea, QSpinBox,
                               QTabWidget, QVBoxLayout, QWidget)

from . import settings as settings_mod
from .project import Shot, ShotError, load_shot
from .projects import Project, ShotFolder, default_projects_root, list_projects, newest_version
from .render import RenderResult, default_output_path, render
from .settings import ALL_TEMPLATES, Settings
from .matching import find_asset_frames
from .templates import TEMPLATES, build_plan

ACCENT = "#f5a623"
STYLE = f"""
QMainWindow, QDialog {{ background: #15171b; }}
QMenuBar {{ background: #1d2026; color: #c9cfdb; }} QMenuBar::item:selected {{ background: #2a2e36; }}
QMenu {{ background: #1d2026; color: #e8e9ec; border: 1px solid #2a2e36; }} QMenu::item:selected {{ background: #3a4050; }}
QWidget {{ color: #e8e9ec; font-family: Inter, 'Segoe UI', system-ui, sans-serif; font-size: 12px; }}
QFrame#card {{ background: #1a1d23; border: 2px dashed #3a4050; border-radius: 10px; }}
QFrame#card[hover="true"] {{ border-color: {ACCENT}; }}
QFrame#panel {{ background: #1d2026; border: 1px solid #2a2e36; border-radius: 10px; }}
QFrame#list {{ background: #22262e; border-radius: 6px; }}
QLabel#h {{ font-size: 13px; font-weight: 600; letter-spacing: 1px; color: #c9cfdb; }}
QLabel#muted {{ color: #8a919e; }}
QLabel#ok {{ color: #4fc27a; }}
QLabel#warn {{ color: #e3b341; }}
QLabel#file {{ font-size: 13px; font-weight: 500; }}
QPushButton {{ height: 34px; border: 1px solid #3a4050; border-radius: 6px; background: transparent; color: #c9cfdb; padding: 0 14px; }}
QPushButton:hover {{ border-color: #6f7786; }}
QPushButton#generate {{ height: 48px; border: none; border-radius: 8px; background: {ACCENT}; color: #0f1115; font-size: 15px; font-weight: 700; padding: 0 36px; }}
QPushButton#generate:disabled {{ background: #6a5a3a; color: #2a2a2a; }}
QProgressBar {{ border: 1px solid #2a2e36; border-radius: 4px; background: #22262e; height: 8px; text-align: center; }}
QProgressBar::chunk {{ background: {ACCENT}; border-radius: 3px; }}
QListWidget, QComboBox, QLineEdit, QSpinBox, QDoubleSpinBox {{ background: #22262e; border: 1px solid #3a4050; border-radius: 6px; padding: 4px; }}
QListWidget::item:selected {{ background: #3a4050; }}
QGroupBox {{ border: 1px solid #2a2e36; border-radius: 8px; margin-top: 10px; padding-top: 10px; }}
QGroupBox::title {{ subcontrol-origin: margin; left: 10px; color: #c9cfdb; }}
QTabWidget::pane {{ border: 1px solid #2a2e36; background: #1d2026; }}
QTabWidget QLabel, QFormLayout QLabel {{ color: #e8e9ec; }}
QTabBar::tab {{ background: #1d2026; padding: 8px 14px; border: 1px solid #2a2e36; }}
QTabBar::tab:selected {{ background: #2a2e36; }}
"""


def open_in_explorer(path: Path):
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(path)))


# --------------------------------------------------------------------------- worker thread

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


# --------------------------------------------------------------------------- drop card

class DropCard(QFrame):
    """One of the three folder cards. Dropping files copies them into the shot's folder."""
    changed = Signal()

    def __init__(self, kind: str, number: int, blurb: str, single: bool):
        super().__init__()
        self.kind, self.single = kind, single
        self.shot_folder: Optional[ShotFolder] = None
        self.setObjectName("card")
        self.setAcceptDrops(True)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 18, 18, 18)
        lay.setSpacing(12)
        head = QHBoxLayout()
        self.title = QLabel(f"{number}. {kind}")
        self.title.setObjectName("h")
        self.count = QLabel("empty")
        self.count.setObjectName("muted")
        head.addWidget(self.title)
        head.addStretch()
        head.addWidget(self.count)
        lay.addLayout(head)
        b = QLabel(blurb)
        b.setObjectName("muted")
        b.setWordWrap(True)
        lay.addWidget(b)
        self.listbox = QFrame()
        self.listbox.setObjectName("list")
        self.list_layout = QVBoxLayout(self.listbox)
        self.list_layout.setContentsMargins(12, 12, 12, 12)
        self.list_layout.setSpacing(8)
        self.list_layout.addStretch()
        lay.addWidget(self.listbox, 1)
        self.version_box: Optional[QComboBox] = None
        if single:
            self.version_box = QComboBox()
            self.version_box.currentIndexChanged.connect(lambda _: self.changed.emit())
            lay.addWidget(self.version_box)
        row = QHBoxLayout()
        add = QPushButton("Add files...")
        add.clicked.connect(self.pick_files)
        openb = QPushButton("Open folder")
        openb.clicked.connect(lambda: self.shot_folder and open_in_explorer(self.shot_folder.folder(self.kind)))
        row.addWidget(add)
        row.addWidget(openb)
        lay.addLayout(row)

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
        files = self.files()
        n = len(files)
        self.count.setText("empty" if n == 0 else f"{n} file" + ("s" if n > 1 else ""))
        self.count.setObjectName("ok" if n else "muted")
        self.count.style().unpolish(self.count)
        self.count.style().polish(self.count)
        for f in files[:12]:
            w = QWidget()
            h = QVBoxLayout(w)
            h.setContentsMargins(0, 0, 0, 0)
            h.setSpacing(1)
            name = QLabel(f.name)
            name.setObjectName("file")
            name.setToolTip(str(f))
            nbytes = f.stat().st_size
            size = QLabel(f"{nbytes / 1e6:.1f} MB" if nbytes >= 1e6 else f"{nbytes / 1e3:.0f} KB")
            size.setObjectName("muted")
            h.addWidget(name)
            h.addWidget(size)
            self.list_layout.insertWidget(self.list_layout.count() - 1, w)
        if n > 12:
            more = QLabel(f"... and {n - 12} more")
            more.setObjectName("muted")
            self.list_layout.insertWidget(self.list_layout.count() - 1, more)
        if self.version_box is not None:
            self.version_box.blockSignals(True)
            self.version_box.clear()
            newest = newest_version(files)
            for f in sorted(files, key=lambda p: p.name):
                self.version_box.addItem(("Use: " if n > 1 else "") + f.name, str(f))
            if newest is not None:
                self.version_box.setCurrentIndex(self.version_box.findData(str(newest)))
            self.version_box.setVisible(n > 1)
            self.version_box.blockSignals(False)
        self.changed.emit()

    # -- drops
    def dragEnterEvent(self, e: QDragEnterEvent):
        if e.mimeData().hasUrls() and self.shot_folder:
            e.acceptProposedAction()
            self.setProperty("hover", True)
            self.style().unpolish(self)
            self.style().polish(self)

    def dragLeaveEvent(self, e):
        self.setProperty("hover", False)
        self.style().unpolish(self)
        self.style().polish(self)

    def dropEvent(self, e: QDropEvent):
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


# --------------------------------------------------------------------------- settings dialog

class SettingsDialog(QDialog):
    def __init__(self, st: Settings, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Settings")
        self.st = st
        self.setMinimumWidth(520)
        lay = QVBoxLayout(self)
        tabs = QTabWidget()
        lay.addWidget(tabs)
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

        def check(name):
            w = QCheckBox()
            w.setChecked(bool(getattr(st, name)))
            self.widgets[name] = w
            return w

        def combo(name, options):
            w = QComboBox()
            w.addItems(options)
            w.setCurrentText(str(getattr(st, name)))
            self.widgets[name] = w
            return w

        # Pacing tab
        pacing = QWidget()
        f = QFormLayout(pacing)
        f.addRow("Hold before each wipe", dbl("hold_before_wipe", 0, 5))
        f.addRow("Wipe duration", dbl("wipe_duration", 0.1, 5))
        f.addRow("Hold after each wipe", dbl("hold_after_wipe", 0, 5))
        f.addRow("Morph into final comp", dbl("morph_duration", 0.1, 5))
        f.addRow("Hold on comp frame before it plays", dbl("hold_on_comp", 0, 5))
        f.addRow("Rewind speed (template C)", dbl("reverse_speed", 1, 8, 1, "x"))
        f.addRow("Split-screen rest (template E)", dbl("split_hold", 0, 5))
        f.addRow("Matte flash length (template F)", dbl("matte_flash", 0.05, 2))
        f.addRow("Flicker count (template G)", integer("flicker_count", 1, 10))
        f.addRow("Flicker length (template G)", dbl("flicker_duration", 0.05, 1))
        tabs.addTab(pacing, "Pacing")

        # Wipe look tab
        look = QWidget()
        f = QFormLayout(look)
        f.addRow("Edge line width (at 1080p, scales with resolution)", integer("line_width_px", 0, 60, " px"))
        f.addRow("Edge line brightness", dbl("line_brightness", 0, 1, 0.05, ""))
        lc = QLineEdit(st.line_color)
        self.widgets["line_color"] = lc
        f.addRow("Edge line colour (hex)", lc)
        f.addRow("Edge glow width (at 1080p)", integer("glow_px", 0, 300, " px"))
        f.addRow("Dim the not-yet-revealed side to", dbl("before_dim", 0.2, 1.0, 0.05, ""))
        f.addRow("Desaturate the not-yet-revealed side to", dbl("before_saturation", 0.0, 1.0, 0.05, ""))
        f.addRow("Wipe direction", combo("direction", ["random", "forward", "reverse"]))
        f.addRow("Angled wipes: min angle", dbl("angle_min", 0, 89, 1, " deg"))
        f.addRow("Angled wipes: max angle", dbl("angle_max", 0, 89, 1, " deg"))
        f.addRow("Soft wipes: min feather", dbl("softness_min", 0.01, 0.9, 0.01, ""))
        f.addRow("Soft wipes: max feather", dbl("softness_max", 0.01, 0.9, 0.01, ""))
        f.addRow("Final morph feather", dbl("morph_softness", 0.01, 0.9, 0.01, ""))
        f.addRow("Allow vertical wipes", check("allow_vertical"))
        f.addRow("Allow horizontal wipes", check("allow_horizontal"))
        f.addRow("Allow angled wipes", check("allow_angled"))
        f.addRow("Allow soft-edge wipes", check("allow_soft"))
        tabs.addTab(look, "Wipe look")

        # Templates tab
        tpl = QWidget()
        f = QFormLayout(tpl)
        self.template_checks: dict[str, QCheckBox] = {}
        for key in ALL_TEMPLATES:
            c = QCheckBox(f"{key}. {TEMPLATES[key]}")
            c.setChecked(key in st.allowed_templates)
            self.template_checks[key] = c
            f.addRow(c)
        f.addRow("Never the same template twice in a row", check("avoid_repeat_template"))
        f.addRow("Find each still asset's plate frame automatically", check("auto_match_asset_frame"))
        f.addRow("Otherwise, asset frame picked from", combo("asset_frame_zone", ["middle", "start", "end", "random"]))
        tabs.addTab(tpl, "Templates")

        # Output tab
        outp = QWidget()
        f = QFormLayout(outp)
        f.addRow("Verify final comp is identical after export", check("verify_comp"))
        f.addRow("Upscale filter", combo("upscale_filter", ["lanczos", "cubic"]))
        tabs.addTab(outp, "Output")

        btns = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel | QDialogButtonBox.RestoreDefaults)
        btns.accepted.connect(self.accept)
        btns.rejected.connect(self.reject)
        btns.button(QDialogButtonBox.RestoreDefaults).clicked.connect(self.restore)
        lay.addWidget(btns)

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
        self.setMinimumWidth(560)
        self.st = st
        self.open_more = False
        lay = QVBoxLayout(self)
        lay.setSpacing(12)

        head = QLabel(f"Plate: {Path(shot.plate.path).name}   |   Final comp: {Path(shot.comp.path).name}   |   "
                      f"Assets: {len(shot.assets)}")
        head.setObjectName("muted")
        head.setWordWrap(True)
        lay.addWidget(head)

        box1 = QGroupBox("1. Breakdown style")
        f = QFormLayout(box1)
        self.template = QComboBox()
        self.template.addItem("Random (different from the last shot)", "random")
        for k in ALL_TEMPLATES:
            self.template.addItem(f"{k}. {TEMPLATES[k]}", k)
        self.template.setCurrentIndex(max(0, self.template.findData(st.template_choice)))
        self.template_help = QLabel()
        self.template_help.setObjectName("muted")
        self.template_help.setWordWrap(True)
        self.template.currentIndexChanged.connect(self._update_help)
        f.addRow("Style", self.template)
        f.addRow("", self.template_help)
        lay.addWidget(box1)

        box2 = QGroupBox("2. Transition")
        f = QFormLayout(box2)
        self.wipe = QComboBox()
        for key, label in WIPE_CHOICES:
            self.wipe.addItem(label, key)
        self.wipe.setCurrentIndex(max(0, self.wipe.findData(st.wipe_style_choice)))
        f.addRow("Wipe type", self.wipe)
        self.direction = QComboBox()
        for key, label in [("random", "Random"), ("forward", "Left to right / top to bottom"),
                           ("reverse", "Right to left / bottom to top")]:
            self.direction.addItem(label, key)
        self.direction.setCurrentIndex(max(0, self.direction.findData(st.direction)))
        f.addRow("Direction", self.direction)
        self.line_on = QCheckBox("Show a bright line on the wipe edge")
        self.line_on.setChecked(st.line_width_px > 0 or st.glow_px > 0)
        f.addRow("Edge line", self.line_on)
        self.line_width = QSpinBox()
        self.line_width.setRange(1, 60)
        self.line_width.setSuffix(" px")
        self.line_width.setValue(max(1, st.line_width_px))
        f.addRow("Line width", self.line_width)
        self.color = st.line_color
        self.color_btn = QPushButton()
        self.color_btn.clicked.connect(self._pick_color)
        self._paint_color()
        f.addRow("Line colour", self.color_btn)
        self.line_on.toggled.connect(lambda on: (self.line_width.setEnabled(on), self.color_btn.setEnabled(on)))
        self.line_width.setEnabled(self.line_on.isChecked())
        self.color_btn.setEnabled(self.line_on.isChecked())
        lay.addWidget(box2)

        box3 = QGroupBox("3. Timing")
        f = QFormLayout(box3)
        self.wipe_dur = QDoubleSpinBox()
        self.wipe_dur.setRange(0.1, 5)
        self.wipe_dur.setSingleStep(0.1)
        self.wipe_dur.setSuffix(" s")
        self.wipe_dur.setValue(st.wipe_duration)
        f.addRow("Wipe duration", self.wipe_dur)
        self.hold_after = QDoubleSpinBox()
        self.hold_after.setRange(0, 5)
        self.hold_after.setSingleStep(0.1)
        self.hold_after.setSuffix(" s")
        self.hold_after.setValue(st.hold_after_wipe)
        f.addRow("Hold after each wipe", self.hold_after)
        self.match = QCheckBox("Find the plate frame each asset image was made from")
        self.match.setChecked(st.auto_match_asset_frame)
        f.addRow("Asset frames", self.match)
        lay.addWidget(box3)

        row = QHBoxLayout()
        more = QPushButton("More settings...")
        more.clicked.connect(self._more)
        row.addWidget(more)
        row.addStretch()
        cancel = QPushButton("Cancel")
        cancel.clicked.connect(self.reject)
        row.addWidget(cancel)
        go = QPushButton("GENERATE")
        go.setObjectName("generate")
        go.setDefault(True)
        go.clicked.connect(self.accept)
        row.addWidget(go)
        lay.addLayout(row)
        self._update_help()

    def _update_help(self):
        k = self.template.currentData()
        self.template_help.setText(TEMPLATE_HELP.get(k, "A style is picked at random, never the same as the previous shot."))

    def _paint_color(self):
        self.color_btn.setText(self.color.upper())
        self.color_btn.setStyleSheet(f"border-left: 18px solid {self.color};")

    def _pick_color(self):
        from PySide6.QtGui import QColor
        c = QColorDialog.getColor(QColor(self.color), self, "Edge line colour")
        if c.isValid():
            self.color = c.name()
            self._paint_color()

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
        st.line_color = self.color
        st.wipe_duration = self.wipe_dur.value()
        st.hold_after_wipe = self.hold_after.value()
        st.auto_match_asset_frame = self.match.isChecked()
        return st


# --------------------------------------------------------------------------- main window

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VFX Breakdown Tool")
        self.resize(1180, 760)
        self.st = settings_mod.load()
        self.qs = QSettings("VFXBreakdownTool", "app")
        self.project: Optional[Project] = None
        self.shot_folder: Optional[ShotFolder] = None
        self.worker: Optional[RenderWorker] = None
        self.last_result: Optional[RenderResult] = None

        self._build_menu()
        central = QWidget()
        self.setCentralWidget(central)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

        # top bar
        top = QFrame()
        top.setStyleSheet("background: #1d2026; border-bottom: 1px solid #2a2e36;")
        top.setFixedHeight(48)
        tl = QHBoxLayout(top)
        tl.setContentsMargins(20, 0, 20, 0)
        title = QLabel("VFX Breakdown Tool")
        title.setStyleSheet("font-size: 14px; font-weight: 600;")
        self.crumb = QLabel("No project open")
        self.crumb.setObjectName("muted")
        tl.addWidget(title)
        tl.addSpacing(12)
        tl.addWidget(self.crumb)
        tl.addStretch()
        off = QLabel("●  Offline. Nothing leaves this machine.")
        off.setStyleSheet("color: #9aa3b2;")
        tl.addWidget(off)
        root.addWidget(top)

        body = QHBoxLayout()
        body.setContentsMargins(24, 20, 24, 20)
        body.setSpacing(20)
        root.addLayout(body, 1)

        # left: project / shots
        side = QFrame()
        side.setObjectName("panel")
        side.setFixedWidth(230)
        sl = QVBoxLayout(side)
        sl.setContentsMargins(14, 14, 14, 14)
        sl.setSpacing(8)
        ph = QLabel("PROJECT")
        ph.setObjectName("h")
        sl.addWidget(ph)
        self.project_label = QLabel("none")
        self.project_label.setWordWrap(True)
        sl.addWidget(self.project_label)
        pr = QHBoxLayout()
        newp = QPushButton("New")
        newp.clicked.connect(self.new_project)
        openp = QPushButton("Open")
        openp.clicked.connect(self.open_project)
        pr.addWidget(newp)
        pr.addWidget(openp)
        sl.addLayout(pr)
        sl.addSpacing(10)
        sh = QLabel("SHOTS")
        sh.setObjectName("h")
        sl.addWidget(sh)
        self.shot_list = QListWidget()
        self.shot_list.currentTextChanged.connect(self.select_shot)
        sl.addWidget(self.shot_list, 1)
        adds = QPushButton("Add shot")
        adds.clicked.connect(self.add_shot)
        sl.addWidget(adds)
        openshot = QPushButton("Open shot folder")
        openshot.clicked.connect(lambda: self.shot_folder and open_in_explorer(self.shot_folder.path))
        sl.addWidget(openshot)
        body.addWidget(side)

        # middle: cards + generate bar
        mid = QVBoxLayout()
        mid.setSpacing(20)
        body.addLayout(mid, 1)
        grid = QGridLayout()
        grid.setSpacing(16)
        self.card_in = DropCard("INPUT", 1, "The plate. One video file straight from editorial.", single=True)
        self.card_as = DropCard("ASSETS", 2, "Everything used in the shot: stock, paint-overs, PNGs, AI clips. One wipe per file.", single=False)
        self.card_out = DropCard("OUTPUT", 3, "The final comp from Nuke. Never touched.", single=True)
        for i, c in enumerate((self.card_in, self.card_as, self.card_out)):
            grid.addWidget(c, 0, i)
            c.changed.connect(self.refresh_status)
        mid.addLayout(grid, 1)

        bar = QFrame()
        bar.setObjectName("panel")
        bl = QVBoxLayout(bar)
        bl.setContentsMargins(16, 14, 16, 14)
        bl.setSpacing(8)
        row = QHBoxLayout()
        txt = QVBoxLayout()
        txt.setSpacing(4)
        self.status_main = QLabel("Open or create a project to begin.")
        self.status_main.setStyleSheet("font-size: 13px; font-weight: 600;")
        self.status_sub = QLabel("")
        self.status_sub.setObjectName("muted")
        self.status_sub.setWordWrap(True)
        txt.addWidget(self.status_main)
        txt.addWidget(self.status_sub)
        row.addLayout(txt, 1)
        settings_btn = QPushButton("Settings")
        settings_btn.clicked.connect(self.open_settings)
        row.addWidget(settings_btn)
        self.open_video_btn = QPushButton("Open video")
        self.open_video_btn.clicked.connect(lambda: self.last_result and open_in_explorer(Path(self.last_result.output_path)))
        self.open_video_btn.setVisible(False)
        row.addWidget(self.open_video_btn)
        self.cancel_btn = QPushButton("Cancel")
        self.cancel_btn.clicked.connect(self.cancel_render)
        self.cancel_btn.setVisible(False)
        row.addWidget(self.cancel_btn)
        self.generate_btn = QPushButton("GENERATE")
        self.generate_btn.setObjectName("generate")
        self.generate_btn.clicked.connect(self.generate)
        self.generate_btn.setEnabled(False)
        row.addWidget(self.generate_btn)
        bl.addLayout(row)
        self.progress = QProgressBar()
        self.progress.setTextVisible(False)
        self.progress.setVisible(False)
        bl.addWidget(self.progress)
        mid.addWidget(bar)

        # footer
        foot = QFrame()
        foot.setStyleSheet("border-top: 1px solid #2a2e36;")
        foot.setFixedHeight(30)
        fl = QHBoxLayout(foot)
        fl.setContentsMargins(20, 0, 20, 0)
        self.foot_left = QLabel("Breakdowns are saved in the shot's BREAKDOWN folder, auto-versioned.")
        self.foot_left.setObjectName("muted")
        fl.addWidget(self.foot_left)
        fl.addStretch()
        v = QLabel("v0.2")
        v.setObjectName("muted")
        fl.addWidget(v)
        root.addWidget(foot)

        last = self.qs.value("last_project", "")
        if last and Path(last, "project.json").exists():
            self.load_project(Project.open(Path(last)))

    # -- menu
    def _build_menu(self):
        m = self.menuBar().addMenu("File")
        for text, fn, key in (("New project...", self.new_project, "Ctrl+N"), ("Open project...", self.open_project, "Ctrl+O"),
                              ("Add shot...", self.add_shot, "Ctrl+Shift+N"), (None, None, None),
                              ("Settings...", self.open_settings, "Ctrl+,"), (None, None, None), ("Quit", self.close, "Ctrl+Q")):
            if text is None:
                m.addSeparator()
                continue
            a = QAction(text, self)
            a.setShortcut(key)
            a.triggered.connect(fn)
            m.addAction(a)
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
            if QMessageBox.question(self, "Not a project", "This folder has no project.json. Turn it into a project?") != QMessageBox.Yes:
                return
            proj = Project.create(p.parent, p.name)
        else:
            proj = Project.open(p)
        self.load_project(proj)

    def load_project(self, proj: Project):
        self.project = proj
        self.qs.setValue("last_project", str(proj.path))
        self.project_label.setText(f"{proj.name}\n{proj.path}")
        self.shot_list.blockSignals(True)
        self.shot_list.clear()
        self.shot_list.addItems(proj.shots)
        self.shot_list.blockSignals(False)
        if proj.shots:
            self.shot_list.setCurrentRow(len(proj.shots) - 1)
        else:
            self.select_shot("")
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
        self.update_crumb()
        self.refresh_status()

    def update_crumb(self):
        if not self.project:
            self.crumb.setText("No project open")
        elif not self.shot_folder:
            self.crumb.setText(f"Project: {self.project.name}")
        else:
            self.crumb.setText(f"Project: {self.project.name}   Shot: {self.shot_folder.name}")

    # -- status
    def refresh_status(self):
        if self.worker and self.worker.isRunning():
            return
        if not self.shot_folder:
            self.status_main.setText("Open or create a project, then add a shot.")
            self.status_sub.setText("")
            self.generate_btn.setEnabled(False)
            return
        try:
            shot = self.current_shot()
        except ShotError as e:
            self.status_main.setText("Not ready yet.")
            self.status_sub.setText(str(e))
            self.generate_btn.setEnabled(False)
            return
        except Exception as e:  # noqa: BLE001
            self.status_main.setText("Could not read a file.")
            self.status_sub.setText(str(e))
            self.generate_btn.setEnabled(False)
            return
        self.status_main.setText("Ready. Three folders filled.")
        notes = [f"Export matches the comp: {shot.comp.describe()}. Template picked at random."] + shot.warnings[:3]
        self.status_sub.setText("  ".join(notes))
        self.generate_btn.setEnabled(True)

    def current_shot(self) -> Shot:
        sf = self.shot_folder
        return load_shot(sf.folder("INPUT"), sf.folder("ASSETS"), sf.folder("OUTPUT"),
                         plate_file=self.card_in.selected_file(), comp_file=self.card_out.selected_file())

    # -- settings
    def open_settings(self):
        dlg = SettingsDialog(self.st, self)
        r = dlg.exec()
        if r == QDialog.Accepted:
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
        if dlg.exec() != QDialog.Accepted:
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
        self.progress.setVisible(True)
        self.progress.setValue(0)
        self.status_main.setText("Generating...")
        self.status_sub.setText("Reading the plate")
        self.worker.start()

    def cancel_render(self):
        if self.worker:
            self.worker.cancel()
            self.status_sub.setText("Cancelling after the current frame...")

    def on_progress(self, done: int, total: int, msg: str):
        self.progress.setMaximum(max(1, total))
        self.progress.setValue(done)
        self.status_sub.setText(f"{100 * done / max(1, total):.0f}%  {msg}")

    def on_done(self, res: RenderResult):
        self.last_result = res
        self.progress.setVisible(False)
        self.cancel_btn.setVisible(False)
        self.open_video_btn.setVisible(True)
        self.generate_btn.setEnabled(True)
        self.generate_btn.setText("GENERATE AGAIN")
        fps = res.plan_fps
        verified = {True: "Final comp untouched, verified.", False: "WARNING: final comp verification FAILED.", None: "Final comp not verified."}[res.comp_verified]
        self.status_main.setText(f"Done in {res.seconds:.0f} s. {verified}")
        p = res.plan
        self.status_sub.setText(f"Template {p.template} ({TEMPLATES[p.template]}). Assets: {', '.join(p.asset_order)}. "
                                f"Wipes: {', '.join(p.wipe_styles)}. Total {res.total_frames / fps:.1f} s. "
                                f"Saved: {Path(res.output_path).name}" + ("  " + "  ".join(res.warnings) if res.warnings else ""))
        if self.shot_folder:
            self.shot_folder.add_history({"template": p.template, "seed": p.seed, "output": Path(res.output_path).name,
                                          "verified": res.comp_verified, "asset_order": p.asset_order, "wipes": p.wipe_styles})
        self.foot_left.setText(f"Saved {res.output_path}")

    def on_failed(self, msg: str):
        self.progress.setVisible(False)
        self.cancel_btn.setVisible(False)
        self.generate_btn.setEnabled(True)
        self.status_main.setText("Generation failed." if "Cancelled" not in msg else "Cancelled.")
        self.status_sub.setText(msg.splitlines()[0])
        if "Cancelled" not in msg:
            QMessageBox.critical(self, "Generation failed", msg)


def main() -> int:
    app = QApplication(sys.argv)
    app.setStyleSheet(STYLE)
    app.setFont(QFont("Segoe UI" if sys.platform == "win32" else "Inter", 10))
    w = MainWindow()
    w.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
