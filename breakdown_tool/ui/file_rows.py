"""One file row of a file panel: 56x32 picture (16:9, never stretched), name, info line, optional amber note."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import QMimeData, QPointF, Qt
from PySide6.QtGui import QColor, QDrag, QImage, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import (QFrame, QHBoxLayout, QLabel, QVBoxLayout)

from ..app import ElidedLabel, human_size, set_prop

TW, TH = 56, 32
ASSET_MIME = "application/x-vfx-asset-name"      # an asset row being dragged to a new place in the list (card 4.11)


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

    draggable = False

    def mousePressEvent(self, e):  # noqa: N802
        self._press = e.position().toPoint() if e.button() == Qt.MouseButton.LeftButton else None
        super().mousePressEvent(e)

    def mouseMoveEvent(self, e):  # noqa: N802
        p = getattr(self, "_press", None)
        if self.draggable and p is not None and (e.position().toPoint() - p).manhattanLength() > 8:
            self._press = None
            mime = QMimeData()
            mime.setData(ASSET_MIME, self.path.name.encode("utf-8"))
            drag = QDrag(self)
            drag.setMimeData(mime)
            drag.setPixmap(self.grab().scaledToWidth(220, Qt.TransformationMode.SmoothTransformation))
            drag.exec(Qt.DropAction.MoveAction)
            return
        super().mouseMoveEvent(e)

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
