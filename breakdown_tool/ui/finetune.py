"""Fine-tune numbers: rare numbers only. Nothing here repeats a tile of the main window (card 4.1)."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (QCheckBox, QComboBox, QDialog, QDoubleSpinBox, QFrame, QHBoxLayout, QLabel, QScrollArea,
                               QSpinBox, QTabWidget, QVBoxLayout, QWidget)

from ..app import ColorButton, GroupPanel, button, dialog_bar
from ..settings import ALL_TEMPLATES
from ..templates import TEMPLATES
from . import contract
from .finetune_speed import build_speed_block

# main-window choices: Restore defaults leaves these alone
KEEP = ["template_choice", "wipe_shape_choice", "wipe_move_choice", "movement_choice", "pacing_preset", "teaser_on",
        "ending_on", "diff_flash_on", "skip_tiny_on", "label_bar_on", "settings_tab"]
HEAD = ("Rarely needed. Style, wipe shape, direction, movement, speed and every on / off choice live on the main "
        "window only; nothing here repeats them.")


class FineTuneDialog(QDialog):
    def __init__(self, st, parent=None):
        super().__init__(parent)
        self.setWindowTitle("Fine-tune numbers")
        self.st = st
        self.setMinimumWidth(680)
        self.resize(680, 700)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 16, 18, 16)
        lay.setSpacing(12)
        head = QLabel(HEAD)
        head.setWordWrap(True)
        head.setStyleSheet("color: #a0a3ab;")
        lay.addWidget(head)
        self.widgets: dict[str, QWidget] = {}
        self.rows: list[str] = []
        lay.addWidget(build_speed_block(self))
        self.tabs = QTabWidget()
        self.tabs.tabBar().setDrawBase(False)
        lay.addWidget(self.tabs, 1)
        self._build()
        restore = button("Restore defaults", "ghost")
        restore.clicked.connect(lambda: self.done(2))
        cancel = button("Cancel", "secondary")
        cancel.clicked.connect(self.reject)
        save = button("Save", "primary")
        save.setDefault(True)
        save.clicked.connect(self.accept)
        lay.addWidget(dialog_bar(restore, cancel, save))

    # -- field makers
    def dbl(self, name, lo, hi, step=0.05, suffix=" s", dec=2):
        w = QDoubleSpinBox()
        w.setRange(lo, hi)
        w.setSingleStep(step)
        w.setDecimals(dec)
        w.setSuffix(suffix)
        w.setValue(getattr(self.st, name))
        self.widgets[name] = w
        return w

    def integer(self, name, lo, hi, suffix=""):
        w = QSpinBox()
        w.setRange(lo, hi)
        w.setSuffix(suffix)
        w.setValue(getattr(self.st, name))
        self.widgets[name] = w
        return w

    def check(self, name, text):
        w = QCheckBox(text)
        w.setChecked(bool(getattr(self.st, name)))
        self.widgets[name] = w
        return w

    def combo(self, name, options):
        w = QComboBox()
        w.addItems(options)
        w.setCurrentText(str(getattr(self.st, name)))
        self.widgets[name] = w
        return w

    def row(self, panel: GroupPanel, text: str, widget):
        self.rows.append(text)
        panel.row(text, widget)

    def _tab(self, title, left, right):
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

    def _build(self):
        P = lambda: GroupPanel(label_width=0, field_width=96)  # noqa: E731
        d, i, R = self.dbl, self.integer, self.row
        a = P()
        a.group("AROUND EACH WIPE")
        R(a, "Hold before each wipe", d("hold_before_wipe", 0, 5))
        R(a, "Custom wipe length", d("wipe_duration", 0.1, 5))
        R(a, "Custom hold after wipe", d("hold_after_wipe", 0, 5))
        a.group("INTO THE FINAL COMP")
        R(a, "Morph into final comp", d("morph_duration", 0.1, 5))
        R(a, "Hold on comp frame before it plays", d("hold_on_comp", 0, 5))
        a.group("ADD-ON LENGTHS")
        R(a, "Comp teaser length", d("teaser_seconds", 0.5, 5))
        R(a, "Before | after length", d("ending_seconds", 1.5, 10))
        R(a, "Difference flash length", d("diff_flash_seconds", 0.1, 2))
        R(a, "Skip limit", d("skip_tiny_percent", 0.1, 10, 0.1, " %", 1))
        b = P()
        b.group("STYLE TIMING")
        R(b, "Rewind speed (style C)", d("reverse_speed", 1, 8, 1, "x"))
        R(b, "Split-screen rest (style E)", d("split_hold", 0, 5))
        R(b, "Matte flash length (style F)", d("matte_flash", 0.05, 2))
        R(b, "Flicker count", i("flicker_count", 1, 10))
        R(b, "Flicker length", d("flicker_duration", 0.05, 1))
        self._tab("Timing", [a], [b])

        self.widgets["line_color"] = ColorButton(self.st.line_color, "Edge line colour")
        a = P()
        a.group("EDGE LINE")
        R(a, "Line width (at 1080p)", i("line_width_px", 0, 60, " px"))
        R(a, "Line brightness", d("line_brightness", 0, 1, 0.05, ""))
        R(a, "Line colour", self.widgets["line_color"])
        R(a, "Glow width (at 1080p)", i("glow_px", 0, 300, " px"))
        b = P()
        b.group("ANGLES AND FEATHER")
        R(b, "Angled wipes: min angle", d("angle_min", 0, 89, 1, " deg"))
        R(b, "Angled wipes: max angle", d("angle_max", 0, 89, 1, " deg"))
        R(b, "Soft wipes: min feather", d("softness_min", 0.01, 0.9, 0.01, ""))
        R(b, "Soft wipes: max feather", d("softness_max", 0.01, 0.9, 0.01, ""))
        R(b, "Final morph feather", d("morph_softness", 0.01, 0.9, 0.01, ""))
        b.group("GRADING WIPE")
        R(b, "Grading wipe feather", d("grading_softness", 0.05, 1.0, 0.05, ""))
        R(b, "Grading wipe slowdown", d("grading_slowdown", 1.0, 3.0, 0.1, "x", 1))
        self._tab("Wipe look", [a], [b])

        a = P()
        a.group("ALLOWED STYLES (for Random)")
        self.template_checks: dict[str, QCheckBox] = {}
        for key in ALL_TEMPLATES:
            c = QCheckBox(f"{key}. {TEMPLATES[key]}")
            c.setChecked(key in self.st.allowed_templates)
            self.template_checks[key] = c
            a.full(c)
        b = P()
        b.group("VARIETY")
        b.full(self.check("avoid_repeat_template", "Never the same style twice in a row"))
        b.group("ASSET FRAMES")
        b.full(self.check("auto_match_asset_frame", "Find each still asset's plate frame automatically"))
        R(b, "Otherwise, pick from", self.combo("asset_frame_zone", ["middle", "start", "end", "random"]))
        b.group("OUTPUT")
        b.full(self.check("verify_comp", "Verify final comp is identical after export"))
        R(b, "Upscale filter", self.combo("upscale_filter", ["lanczos", "cubic"]))
        b.group("ON A SCREEN TOO SMALL FOR THE WINDOW")
        self.small_combo = QComboBox()
        self.small_combo.addItem("Scroll the Shot settings", "scroll")
        self.small_combo.addItem("Shrink everything to fit", "shrink")
        self.small_combo.setCurrentIndex(max(0, self.small_combo.findData(self.st.small_screen)))
        b.full(self.small_combo)
        self._tab("Styles and output", [a], [b])

    def result_settings(self):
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
        st.small_screen = self.small_combo.currentData()
        st.allowed_templates = [k for k, c in self.template_checks.items() if c.isChecked()] or ALL_TEMPLATES[:]
        if st.angle_max < st.angle_min:
            st.angle_min, st.angle_max = st.angle_max, st.angle_min
        if st.softness_max < st.softness_min:
            st.softness_min, st.softness_max = st.softness_max, st.softness_min
        return st


def restored(current):
    """Defaults for every number; the main-window choices stay as they are."""
    fresh = contract.fresh()
    for k in KEEP:
        setattr(fresh, k, getattr(current, k))
    return fresh
