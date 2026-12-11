"""A screen too small for the 1366 x 696 window (card 4.4). Two ways to cope, chosen in Fine-tune (`small_screen`):

"scroll" (default): only the Shot settings column scrolls; text stays its size.
"shrink":           the whole window is drawn smaller (a scaled view), no scroll bar anywhere.
On a screen big enough neither does anything.
"""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QBrush, QColor
from PySide6.QtWidgets import (QFrame, QGraphicsScene, QGraphicsView, QScrollArea, QSizePolicy, QVBoxLayout, QWidget)

MIN_W, MIN_H = 1366, 696
COLUMN_MIN_W = 520                       # the Shot settings column keeps this width; it scrolls when the room is smaller


class SettingsScroll(QScrollArea):
    """Holds the Shot settings panel. With room, it is invisible: no bar, no frame, the panel fills it."""

    def __init__(self, panel: QWidget):
        super().__init__()
        self.setWidgetResizable(True)
        self.setFrameShape(QFrame.Shape.NoFrame)
        self.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setStyleSheet("QScrollArea { background: transparent; border: none; }")
        self.viewport().setAutoFillBackground(False)
        panel.setMinimumWidth(COLUMN_MIN_W)
        self.setWidget(panel)

    def minimumSizeHint(self):  # noqa: N802
        return QSize(0, 0)


class ShrinkHost(QWidget):
    """Shows `content` as it is, or (shrink on) drawn at a scale so the whole 1366 x 696 window fits the space."""

    def __init__(self, content: QWidget):
        super().__init__()
        self.content = content
        self.scale = 1.0
        self.shrunk = False
        self._lay = QVBoxLayout(self)
        self._lay.setContentsMargins(0, 0, 0, 0)
        self._lay.addWidget(content)
        self.view = self.proxy = None

    def set_shrink(self, on: bool):
        if on == self.shrunk:
            return
        self.shrunk = on
        if on:
            self._lay.removeWidget(self.content)
            self.scene = QGraphicsScene(self)
            self.view = QGraphicsView(self.scene, self)
            self.view.setFrameShape(QFrame.Shape.NoFrame)
            self.view.setBackgroundBrush(QBrush(QColor('#1b1c1f')))
            self.view.setAlignment(Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop)
            self.content.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)
            self.content.setObjectName("shrunk_root")
            self.content.setStyleSheet("QWidget#shrunk_root { background: #1b1c1f; }")
            self.view.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.view.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            self.content.setParent(None)
            self.proxy = self.scene.addWidget(self.content)
            self._lay.addWidget(self.view)
            self.content.setFixedSize(MIN_W, MIN_H)
        else:
            self.proxy.setWidget(None)
            self.scene.deleteLater()
            self.view.deleteLater()
            self.view = self.proxy = None
            self.content.setParent(self)
            self.content.setStyleSheet("")
            self.content.setMinimumSize(0, 0)
            self.content.setMaximumSize(16777215, 16777215)
            self._lay.addWidget(self.content)
            self.content.show()
        self.refit()

    def refit(self):
        if not (self.shrunk and self.view):
            self.scale = 1.0
            return
        s = min(self.width() / MIN_W, self.height() / MIN_H)
        self.scale = s
        self.view.resetTransform()
        self.view.scale(s, s)
        self.scene.setSceneRect(0, 0, MIN_W, MIN_H)

    def resizeEvent(self, e):  # noqa: N802
        super().resizeEvent(e)
        self.refit()
