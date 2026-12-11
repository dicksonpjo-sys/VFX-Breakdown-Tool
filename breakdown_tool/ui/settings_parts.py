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
TAB_LABELS = [("look", "Style & speed"), ("wipe", "Wipe"), ("addons", "Add-ons")]


class TabButton(QAbstractButton):
    """One button of the switch bar (fix round 1, U1): off = plain, under the mouse = light fill, open = amber outline."""

    def __init__(self, text: str):
        super().__init__()
        self.setText(text)
        self.on = False
        self._hover = False
        self.setFixedHeight(26)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setAttribute(Qt.WidgetAttribute.WA_Hover, True)

    def _font(self, bold: bool) -> QFont:
        f = QFont(self.font())
        f.setPixelSize(12)
        f.setWeight(QFont.Weight.Bold if bold else QFont.Weight.Normal)
        return f

    def sizeHint(self):  # noqa: N802
        return QSize(QFontMetrics(self._font(True)).horizontalAdvance(self.text()) + 24, 26)    # width of the bold text + 24

    def minimumSizeHint(self):  # noqa: N802
        return self.sizeHint()

    def enterEvent(self, e):  # noqa: N802
        self._hover = True
        self.update()
        super().enterEvent(e)

    def leaveEvent(self, e):  # noqa: N802
        self._hover = False
        self.update()
        super().leaveEvent(e)

    def paintEvent(self, e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        r = QRectF(self.rect()).adjusted(0.5, 0.5, -0.5, -0.5)
        if self.on:
            p.setBrush(QColor("#2e2a22"))
            p.setPen(QColor("#f0a62b"))
            p.drawRoundedRect(r, 5, 5)
        elif self._hover:
            p.setBrush(QColor("#2c2d32"))
            p.setPen(Qt.PenStyle.NoPen)
            p.drawRoundedRect(r, 5, 5)
        p.setFont(self._font(self.on))
        p.setPen(QColor("#e4e5e8" if (self.on or self._hover) else "#a0a3ab"))
        p.drawText(self.rect(), Qt.AlignmentFlag.AlignCenter, self.text())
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
