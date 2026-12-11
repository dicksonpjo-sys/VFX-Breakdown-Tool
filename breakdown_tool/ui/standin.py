"""The stand-in shot: a drawn ant, four asset layers and a graded comp. No image files (card 4.3).

Shapes and colours follow the constants at the top of the approved prototype (ANT, cutG, dripG, legG, dustG,
SKY_P, SKY_C). Everything is drawn at the size asked for and cached.
"""
from __future__ import annotations

from functools import lru_cache

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QBrush, QColor, QImage, QLinearGradient, QPainter, QPen

BODY = "#15110d"
ASSET_NAMES = ["cut_bigger", "blood_drip", "leg_cleanup", "dust_fix"]
ASSET_FILES = ["cut_bigger_v002.png", "blood_drip_v001.mov", "leg_cleanup_v001.png", "dust_fix_v001.png"]
ASSET_INFO = ["PNG still with alpha · 1920x1080 · 2.1 MB", "ProRes 4444 · 1920x1080 · 24 fps · 4.0 s",
              "PNG still · 1280x720 · will be upscaled", "PNG still with alpha · 1920x1080 · 0.4 MB"]
TINY = 3                                     # dust_fix: the one that changes only 0.3 %
ORIGIN = [(0.62, 0.46), (0.63, 0.62), (0.66, 0.66), (0.80, 0.24)]   # where each asset sits, for "scale up"


def _new(w: int, h: int) -> tuple[QImage, QPainter]:
    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    return img, p


def _ellipse(p: QPainter, w, h, cx, cy, rx, ry, color, soft=False):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(color))
    p.drawEllipse(QPointF(cx * w, cy * h), rx * w, ry * h)


def _leg(p: QPainter, w, h, x, y, ww, hh, rising: bool, color):
    """A leg: a thick diagonal inside the box (x, y, ww, hh), all in fractions of the frame."""
    pen = QPen(QColor(color), max(1.0, w * 0.006), Qt.PenStyle.SolidLine, Qt.PenCapStyle.RoundCap)
    p.setPen(pen)
    a, b = QPointF(x * w, (y + hh) * h), QPointF((x + ww) * w, y * h)
    if not rising:
        a, b = QPointF(x * w, y * h), QPointF((x + ww) * w, (y + hh) * h)
    p.drawLine(a, b)


def _scene(p: QPainter, w, h, sky_top, sky_bot, ground):
    g = QLinearGradient(0, 0, 0, h)
    g.setColorAt(0, QColor(sky_top))
    g.setColorAt(1, QColor(sky_bot))
    p.fillRect(QRectF(0, 0, w, h), QBrush(g))
    p.fillRect(QRectF(0, 0.74 * h, w, 0.26 * h), QColor(ground))
    _ellipse(p, w, h, 0.28, 0.45, 0.065, 0.085, BODY)
    _ellipse(p, w, h, 0.41, 0.50, 0.09, 0.06, BODY)
    _ellipse(p, w, h, 0.62, 0.49, 0.15, 0.11, "#241b13")
    for x, y, ww, hh, up in [(0.21, 0.30, 0.08, 0.26, False), (0.27, 0.30, 0.06, 0.26, False),
                             (0.36, 0.70, 0.07, 0.24, True), (0.44, 0.70, 0.05, 0.24, False), (0.52, 0.70, 0.07, 0.24, False)]:
        _leg(p, w, h, x, y, ww, hh, up, BODY)


def _cut(p: QPainter, w, h, big: bool, fill="#ff5a3c", ring="#b3261e"):
    if big:
        _ellipse(p, w, h, 0.62, 0.46, 0.09, 0.036 * 1.6, ring)
        _ellipse(p, w, h, 0.62, 0.46, 0.09 * 0.5, 0.036 * 1.6 * 0.5, fill)
    else:
        _ellipse(p, w, h, 0.63, 0.45, 0.026, 0.02, "#b3261e")


def _asset(p: QPainter, w, h, i: int):
    if i == 0:
        _cut(p, w, h, True)
    elif i == 1:
        _ellipse(p, w, h, 0.628, 0.72, 0.017, 0.03, "#c22a20")
        p.fillRect(QRectF(0.633 * w, 0.62 * h, 0.015 * w, 0.20 * h), QColor("#c22a20"))
    elif i == 2:
        _leg(p, w, h, 0.66, 0.72, 0.08, 0.26, False, BODY)
    else:
        _ellipse(p, w, h, 0.80, 0.24, 0.03 * 0.75, 0.03 * 1.3, "#ff5a3c")


def _matte(p: QPainter, w, h, i: int):
    """The same shape in plain white (used by matte flash, difference flash and skip pictures)."""
    if i == 0:
        _ellipse(p, w, h, 0.62, 0.46, 0.09, 0.058, "#ffffff")
    elif i == 1:
        _ellipse(p, w, h, 0.628, 0.72, 0.017, 0.03, "#ffffff")
        p.fillRect(QRectF(0.633 * w, 0.62 * h, 0.015 * w, 0.20 * h), QColor("#ffffff"))
    elif i == 2:
        _leg(p, w, h, 0.66, 0.72, 0.08, 0.26, False, "#ffffff")
    else:
        _ellipse(p, w, h, 0.80, 0.24, 0.0225, 0.039, "#ffffff")


@lru_cache(maxsize=64)
def frame(w: int, h: int, done: tuple = ()) -> QImage:
    """The plate with the assets in `done` laid on it (the small red cut is part of the plate)."""
    img, p = _new(w, h)
    _scene(p, w, h, "#5f6b58", "#3b4335", "#2c2618")
    _cut(p, w, h, False)
    for i in done:
        _asset(p, w, h, i)
    p.end()
    return img


@lru_cache(maxsize=16)
def comp(w: int, h: int) -> QImage:
    """The final comp: all four assets on a warmer grade."""
    img, p = _new(w, h)
    _scene(p, w, h, "#7d6c45", "#4a3e27", "#3a2c18")
    for i in range(4):
        _asset(p, w, h, i)
    p.end()
    return img


@lru_cache(maxsize=64)
def layer(w: int, h: int, i: int) -> QImage:
    """One asset on its own, transparent around it (what slides or scales in)."""
    img, p = _new(w, h)
    _asset(p, w, h, i)
    p.end()
    return img


@lru_cache(maxsize=64)
def matte(w: int, h: int, i: int) -> QImage:
    img, p = _new(w, h)
    _matte(p, w, h, i)
    p.end()
    return img


@lru_cache(maxsize=16)
def asset_thumb(w: int, h: int, i: int) -> QImage:
    """The small picture next to an asset file: the asset on the plate."""
    return frame(w, h, (i,))
