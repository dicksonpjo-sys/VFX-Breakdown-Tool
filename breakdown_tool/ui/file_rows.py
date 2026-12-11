"""One file row of a file panel: 56x32 picture (16:9, never stretched), name, info line, optional amber note."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import QPointF, Qt, Signal
from PySide6.QtGui import QColor, QImage, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import (QApplication, QFrame, QHBoxLayout, QLabel, QVBoxLayout)

from ..app import ElidedLabel, human_size, set_prop

TW, TH = 56, 32


def small_thumb(img: Optional[QImage]) -> QPixmap:
    dpr = 2
    pm = QPixmap(TW * dpr, TH * dpr)
    pm.setDevicePixelRatio(dpr)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    clip = QPainterPath()
    clip.addRoundedRect(0, 0, TW, TH, 4, 4)
    p.setClipPath(clip)
    p.fillRect(0, 0, TW, TH, QColor("#0f1012"))
    if img is not None and not img.isNull():
        s = img.scaled(TW * dpr, TH * dpr, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        s.setDevicePixelRatio(dpr)
        p.drawImage(QPointF((TW - s.width() / dpr) / 2, (TH - s.height() / dpr) / 2), s)
    p.end()
    return pm


class Row(QFrame):
    """56x32 picture, name, info line, optional amber note."""

    def __init__(self, path: Path):
        super().__init__()
        self.path = path
        self.setObjectName("row2")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(8)
        self.thumb = QLabel()
        self.thumb.setFixedSize(TW, TH)
        self.thumb.setPixmap(small_thumb(None))
        lay.addWidget(self.thumb, 0, Qt.AlignmentFlag.AlignVCenter)
        col = QVBoxLayout()
        col.setSpacing(1)
        col.setContentsMargins(0, 0, 0, 0)
        self.name = ElidedLabel(path.name)
        self.name.setStyleSheet("font-weight: 600;")
        self.name.setToolTip(str(path))
        try:
            fb = human_size(path.stat().st_size)
        except OSError:
            fb = ""
        self.info = ElidedLabel(fb)
        self.info.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        self.note = ElidedLabel("")
        self.note.setStyleSheet("font-size: 11px; color: #f0a62b;")
        self.note.hide()
        col.addWidget(self.name)
        col.addWidget(self.info)
        col.addWidget(self.note)
        lay.addLayout(col, 1)
        self.setMinimumHeight(46)

    # Drag to reorder (card 4.11, fix round 1 a): done with plain mouse events inside the panel, NOT with the operating
    # system's drag and drop (QDrag). On Windows the OS drag showed "Unable to move the files". The row accepts the press
    # (so it keeps the mouse), reports moves and the release; the panel draws the insertion line and moves the asset.
    drag_moved = Signal(object)          # QPoint, global position of the mouse while a row is being dragged
    drag_done = Signal()                 # the mouse was released after a drag
    draggable = False
    _press = None
    _dragging = False

    def mousePressEvent(self, e):  # noqa: N802
        if self.draggable and e.button() == Qt.MouseButton.LeftButton:
            self._press, self._dragging = e.globalPosition().toPoint(), False
            e.accept()
            return
        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):  # noqa: N802
        if self._press is not None and e.buttons() & Qt.MouseButton.LeftButton:
            g = e.globalPosition().toPoint()
            if not self._dragging and (g - self._press).manhattanLength() >= QApplication.startDragDistance():
                self._dragging = True
                self.setCursor(Qt.CursorShape.ClosedHandCursor)
            if self._dragging:
                self.drag_moved.emit(g)
            e.accept()
            return
        super().mouseMoveEvent(e)

    def mouseReleaseEvent(self, e):  # noqa: N802
        was, self._press, self._dragging = self._dragging, None, False
        self.unsetCursor()
        if was and e.button() == Qt.MouseButton.LeftButton:
            self.drag_done.emit()
            e.accept()
            return
        super().mouseReleaseEvent(e)

    def set_media(self, img, info: str):
        self.thumb.setPixmap(small_thumb(img))
        if info:
            self.info.setText(info)
            self.info.setToolTip(f"{self.path}\n{info}")

    def set_note(self, text: str, highlight: bool = False, dim: bool = False):
        self.note.setText(text)
        self.note.setVisible(bool(text))
        self.setProperty("on", highlight)
        self.set_dim(dim)
        set_prop(self, "on", highlight)

    def set_preview(self, on: bool):
        """The asset being wiped in the small preview: amber outline and a note, unless the row has its own note."""
        if on and not self.note.text():
            self._pv = True
            self.note.setText("In the preview now")
            self.note.show()
            set_prop(self, "on", True)
        elif not on and getattr(self, "_pv", False):
            self._pv = False
            self.note.setText("")
            self.note.hide()
            set_prop(self, "on", False)

    def set_dim(self, dim: bool):
        from PySide6.QtWidgets import QGraphicsOpacityEffect
        if dim and self.graphicsEffect() is None:
            ef = QGraphicsOpacityEffect(self)
            ef.setOpacity(0.55)
            self.setGraphicsEffect(ef)
        elif not dim:
            self.setGraphicsEffect(None)
