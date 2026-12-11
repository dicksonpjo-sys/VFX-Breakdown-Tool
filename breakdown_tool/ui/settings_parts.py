"""Choices and small widgets of the Shot settings column: the tile lists, the tab button, the section title."""
from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter
from PySide6.QtWidgets import QAbstractButton, QHBoxLayout, QLabel, QWidget

TEMPLATES = [("random", "Random", "New each shot"), ("A", "A · Direct jump", "Plate, wipes, comp"), ("B", "B · Replay", "Plate twice"),
             ("C", "C · Reverse", "Plate runs back"), ("D", "D · Play-stop-wipe", "Stops, then wipes"),
             ("E", "E · Split screen", "Plate | build-up"), ("F", "F · Matte flash", "White matte first"), ("G", "G · Flicker", "Quick cuts first")]
SPEEDS = [("custom", "Custom", "Your own numbers"), ("fast", "Fast", "0.9 s, then shorter"),
          ("normal", "Normal", "1.4 s, then shorter"), ("slow", "Slow", "2.0 s, then shorter")]
SHAPES = [("random", "Random", "Mixed per asset"), ("hard", "Hard edge", "Sharp, glowing"), ("soft", "Soft edge", "Feathered"),
          ("angled", "Angled", "Slanted line"), ("grading", "Grading", "Slow, very soft")]
WAYS = [("random", "Random", "Mixed per asset"), ("ltr", "Left → Right", "Moves right"), ("rtl", "Right → Left", "Moves left"),
        ("ttb", "Top → Bottom", "Moves down"), ("btt", "Bottom → Top", "Moves up")]
MOVES = [("none", "No movement", "Wipe only"), ("slide", "Slide in", "From the side"), ("scale", "Scale up", "Grows in")]
ADDONS = [("teaser_on", "Comp teaser first", "Opens with 1.5 s of the finished shot", "teaser"),
          ("diff_flash_on", "Difference flash", "Only the changed pixels, before each wipe", "diff"),
          ("skip_tiny_on", "Skip tiny assets", "Leaves out assets under 1 % change", "skip"),
          ("ending_on", "Before | after ending", "Plate | comp, the divider sweeps, then away", "swing"),
          ("label_bar_on", "Label bar", "Shot name | stage. Never on the final comp", "label")]
DIR_LETTER = {"random": "L", "ltr": "L", "rtl": "R", "ttb": "T", "btt": "B"}
PRESET_PICS = {"clean": ("wipe", "hard", "L", "none"), "clear": ("swing",), "show": ("wipe", "hard", "L", "slide"), "quick": ("pace", "fast")}
TAB_LABELS = [("look", "Style & speed"), ("wipe", "Wipe"), ("addons", "Add-ons"), ("about", "About")]


class TabButton(QAbstractButton):
    def __init__(self, text: str):
        super().__init__()
        self.setText(text)
        self.on = False
        self.setFixedHeight(30)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def sizeHint(self):  # noqa: N802
        f = QFont(self.font())
        f.setPixelSize(12)
        f.setWeight(QFont.Weight.Bold)
        return QSize(QFontMetrics(f).horizontalAdvance(self.text()) + 22, 30)

    def paintEvent(self, e):  # noqa: N802
        p = QPainter(self)
        f = QFont(self.font())
        f.setPixelSize(12)
        f.setWeight(QFont.Weight.Bold if self.on else QFont.Weight.Normal)
        p.setFont(f)
        p.setPen(QColor("#e4e5e8" if self.on else "#a0a3ab"))
        p.drawText(self.rect().adjusted(0, 0, 0, -2), Qt.AlignmentFlag.AlignCenter, self.text())
        if self.on:
            p.fillRect(QRectF(0, self.height() - 2, self.width(), 2), QColor("#f0a62b"))
        p.end()


def _title(text: str, hint: str) -> QWidget:
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(8)
    a = QLabel(text)
    a.setStyleSheet("font-size: 11px; font-weight: 700; letter-spacing: 1px;")
    b = QLabel(hint)
    b.setProperty("role", "muted11")
    b.setStyleSheet("font-size: 11px; color: #a0a3ab;")
    h.addWidget(a)
    h.addWidget(b)
    h.addStretch()
    return w
