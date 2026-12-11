"""Draws one frame of a 2D wipe between two pictures. Used for tile pictures now and the small preview later.

`dir` is the way the wipe travels: L = left to right, R = right to left, T = top to bottom, B = bottom to top.
"""
from __future__ import annotations

from typing import Optional

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QLinearGradient, QPainter, QPolygonF

Img = QImage


def _canvas(w: int, h: int) -> tuple[QImage, QPainter]:
    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    return img, QPainter(img)


def _axis(d: str, w: int, h: int):
    """(horizontal?, reversed?, length along the travel)"""
    return d in ("L", "R"), d in ("R", "B"), (w if d in ("L", "R") else h)


def _soft_mask(w: int, h: int, d: str, p: float, feather: float) -> QImage:
    horiz, rev, n = _axis(d, w, h)
    pos = p * (1 + feather) * n               # leading edge, in pixels along the travel
    a, b = pos - feather * n, pos
    g = QLinearGradient(0, 0, n, 0) if horiz else QLinearGradient(0, 0, 0, n)
    g.setColorAt(0, QColor(0, 0, 0, 255))
    lo, hi = max(0.0, min(1.0, a / n)), max(0.0, min(1.0, b / n))
    g.setColorAt(lo, QColor(0, 0, 0, 255))
    g.setColorAt(hi if hi > lo else min(1.0, lo + 1e-4), QColor(0, 0, 0, 0))
    g.setColorAt(1, QColor(0, 0, 0, 0))
    m, mp = _canvas(w, h)
    if rev:
        mp.translate(w, h)
        mp.scale(-1, -1)
    mp.fillRect(QRectF(0, 0, w, h), g)
    mp.end()
    return m


def _hard_mask(w: int, h: int, d: str, p: float, angled: bool) -> QImage:
    m, mp = _canvas(w, h)
    mp.setBrush(QColor(0, 0, 0, 255))
    mp.setPen(Qt.PenStyle.NoPen)
    if angled and d in ("L", "R"):
        skew = 0.35 * h * 0.5
        x = p * (w + 2 * skew) - skew
        poly = QPolygonF([QPointF(0, 0), QPointF(x + skew, 0), QPointF(x - skew, h), QPointF(0, h)])
        if d == "R":
            poly = QPolygonF([QPointF(w - pt.x(), pt.y()) for pt in poly])
        mp.drawPolygon(poly)
    elif d == "L":
        mp.drawRect(QRectF(0, 0, p * w, h))
    elif d == "R":
        mp.drawRect(QRectF(w - p * w, 0, p * w, h))
    elif d == "T":
        mp.drawRect(QRectF(0, 0, w, p * h))
    else:
        mp.drawRect(QRectF(0, h - p * h, w, p * h))
    mp.end()
    return m


def _moved_layer(layer: QImage, move: str, d: str, p: float, origin) -> QImage:
    w, h = layer.width(), layer.height()
    img, q = _canvas(w, h)
    q.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    t = 1 - min(1.0, p / 0.85)                # 1 at the start, 0 once the move has landed
    if move == "slide":
        off = {"L": (-0.35 * w, 0), "R": (0.35 * w, 0), "T": (0, -0.35 * h), "B": (0, 0.35 * h)}[d]
        q.translate(off[0] * t, off[1] * t)
    elif move == "scale":
        ox, oy = (origin or (0.5, 0.5))
        s = 0.55 + 0.45 * (1 - t)
        q.translate(ox * w, oy * h)
        q.scale(s, s)
        q.translate(-ox * w, -oy * h)
    q.drawImage(0, 0, layer)
    q.end()
    return img


def reveal(before: Img, after: Img, shape: str, d: str, p: float, *, layer: Optional[Img] = None,
           move: str = "none", origin=None, feather: float = 0.3, line: bool = True) -> QImage:
    """One frame. shape: hard / soft / angled / grading. With move slide/scale the asset `layer` travels in."""
    w, h = before.width(), before.height()
    p = max(0.0, min(1.0, p))
    top = after
    if move in ("slide", "scale") and shape != "grading" and layer is not None:
        top = _moved_layer(layer, move, d, p, origin)
    if shape == "soft":
        mask = _soft_mask(w, h, d, p, feather)
    elif shape == "grading":
        mask = _soft_mask(w, h, d, p, 0.7)
    else:
        mask = _hard_mask(w, h, d, p, shape == "angled")
    t, tp = _canvas(w, h)
    tp.drawImage(0, 0, top)
    tp.setCompositionMode(QPainter.CompositionMode.CompositionMode_DestinationIn)
    tp.drawImage(0, 0, mask)
    tp.end()
    out, op = _canvas(w, h)
    op.drawImage(0, 0, before)
    op.drawImage(0, 0, t)
    if line and shape in ("hard", "angled"):
        horiz, rev, n = _axis(d, w, h)
        pos = p * n if not rev else n - p * n
        op.setRenderHint(QPainter.RenderHint.Antialiasing)
        op.setPen(QColor(255, 255, 255, 235))
        op.setBrush(Qt.BrushStyle.NoBrush)
        if shape == "angled" and horiz:
            skew = 0.35 * h * 0.5
            x = p * (w + 2 * skew) - skew if d == "L" else w - (p * (w + 2 * skew) - skew)
            sgn = 1 if d == "L" else -1
            op.drawLine(QPointF(x + sgn * skew, 0), QPointF(x - sgn * skew, h))
        elif horiz:
            op.drawLine(QPointF(pos, 0), QPointF(pos, h))
        else:
            op.drawLine(QPointF(0, pos), QPointF(w, pos))
    op.end()
    return out
