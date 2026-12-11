"""The 16:9 picture rule (card 4.4): a picture never stretches.

Every picture is 16:9. It sits centred in its box at the largest size that fits; spare room is dark bars.
Used by the tiles, the small preview, the file-row thumbnails and (Lane D) the Projects cards.
"""
from __future__ import annotations

from PySide6.QtCore import QRectF, QSize
from PySide6.QtGui import QColor, QPainter, QPainterPath

BAR = QColor("#0d0e10")
ASPECT = 16 / 9
RADIUS = 4


def fit_size(box_w: float, box_h: float) -> tuple[int, int]:
    """Largest 16:9 size (whole logical pixels) inside `box_w` x `box_h`."""
    if box_w <= 0 or box_h <= 0:
        return 0, 0
    w = box_w
    h = round(w * 9 / 16)
    if h > box_h:
        h = box_h
        w = round(h * 16 / 9)
    return int(w), int(h)


def fit_rect(box: QRectF) -> QRectF:
    """The 16:9 rectangle centred inside `box`."""
    w, h = fit_size(box.width(), box.height())
    return QRectF(box.x() + (box.width() - w) / 2, box.y() + (box.height() - h) / 2, w, h)


def fill_rect(box: QRectF) -> QRectF:
    """For diagrams that are not frames (Style, Speed): the whole box; their little frames stay 16:9 themselves."""
    return QRectF(box)


def paint_picture(p: QPainter, box: QRectF, draw, radius: float = RADIUS, bars: bool = True) -> QRectF:
    """Paint the dark bars over `box` (rounded), then call `draw(painter, rect)` for the 16:9 rect. Returns that rect.

    `draw` paints a 16:9 picture into `rect` (logical pixels); it should render at the screen's device ratio.
    """
    r = fit_rect(box)
    clip = QPainterPath()
    clip.addRoundedRect(box, radius, radius)
    p.save()
    p.setClipPath(clip)
    if bars:
        p.fillRect(box, BAR)
    draw(p, r)
    p.restore()
    return r


def target_size(box: QSize | tuple, dpr: float = 1.0) -> tuple[int, int]:
    """Pixel size to draw a picture at for a box: its 16:9 fit times the device pixel ratio."""
    bw, bh = (box.width(), box.height()) if isinstance(box, QSize) else box
    w, h = fit_size(bw, bh)
    return max(1, round(w * dpr)), max(1, round(h * dpr))
