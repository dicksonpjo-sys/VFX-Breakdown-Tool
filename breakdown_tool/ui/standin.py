"""The built-in stand-in shot: a green glass Bottle with four asset layers (card 4.3). Drawn with QPainter, no image
files, and only ever in the window (tiles, small preview); never written into a video or a project.

Shapes and colours are the prototype's `SCENES.bottle` (Main.dc.html). Coordinates there are % of the width and height,
so they are used here as fractions of the picture and port one to one.
"""
from __future__ import annotations

from functools import lru_cache

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QLinearGradient, QPainter, QRadialGradient

ASSET_NAMES = ["label", "shine", "splash", "dust_cleanup"]
ASSET_FILES = ["label_v002.png", "shine_v001.png", "splash_v001.mov", "dust_cleanup_v001.png"]
ASSET_INFO = ["PNG still with alpha · 1920x1080 · 2.1 MB", "PNG still · 1280x720 · will be upscaled",
              "ProRes 4444 · 1920x1080 · 24 fps · 4.0 s", "PNG still with alpha · 1920x1080 · 0.4 MB"]
TINY = 3                                      # dust_cleanup: the one that changes only 0.3 %
PROJECT = "BOTTLE_AD"
SPECK = (0.73, 0.24)
# where each asset grows from for "scale up" (the prototype's `org`)
ORIGIN = [(0.50, 0.54), (0.46, 0.50), (0.50, 0.78), (0.73, 0.24)]
BACK_PLATE = ("#5d646e", "#2c3036", "#202328")
BACK_COMP = ("#8a7458", "#3b3026", "#2b2219")


def _new(w: int, h: int) -> tuple[QImage, QPainter]:
    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(Qt.GlobalColor.transparent)
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    return img, p


def _c(color: str) -> QColor:
    """'#rrggbb' or 'rgba(r,g,b,a)' (the prototype's two spellings)."""
    if color.startswith("rgba"):
        r, g, b, a = [float(x) for x in color[5:-1].split(",")]
        return QColor(int(r), int(g), int(b), round(a * 255))
    return QColor(color)


def rect(p, w, h, l, t, ww, hh, c):
    p.fillRect(QRectF(l / 100 * w, t / 100 * h, ww / 100 * w, hh / 100 * h), _c(c))


def ell(p, w, h, x, y, rx, ry, c):
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(_c(c))
    p.drawEllipse(QPointF(x / 100 * w, y / 100 * h), rx / 100 * w, ry / 100 * h)


def soft(p, w, h, x, y, rx, ry, c):
    """A patch that fades from `c` in the middle to nothing at its edge."""
    g = QRadialGradient(0, 0, 1)
    col = _c(c)
    g.setColorAt(0, col)
    g.setColorAt(1, QColor(col.red(), col.green(), col.blue(), 0))
    p.save()
    p.translate(x / 100 * w, y / 100 * h)
    p.scale(rx / 100 * w, ry / 100 * h)
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(g)
    p.drawEllipse(QPointF(0, 0), 1, 1)
    p.restore()


def back(p, w, h, a, b, floor):
    g = QRadialGradient(0, 0, 1)
    g.setColorAt(0, _c(a))
    g.setColorAt(1, _c(b))
    p.save()
    p.fillRect(QRectF(0, 0, w, h), _c(b))
    p.translate(0.5 * w, 0.35 * h)
    p.scale(0.70 * w, 0.80 * h)
    p.fillRect(QRectF(-2, -2, 4, 4), g)
    p.restore()
    rect(p, w, h, 0, 80, 100, 20, floor)


def _subject(p, w, h):                         # drawn bottom layer first
    ell(p, w, h, 50, 80, 13, 2.6, "rgba(0,0,0,.5)")
    rect(p, w, h, 43, 32, 14, 47, "#1f4a33")
    ell(p, w, h, 50, 33, 7, 8, "#1f4a33")
    rect(p, w, h, 47.8, 12, 4.4, 21, "#1f4a33")
    rect(p, w, h, 47.3, 10, 5.4, 3, "#123323")


def _asset(p, w, h, i: int, white: str | None = None):
    k = white
    if i == 0:
        rect(p, w, h, 43, 45, 14, 19, k or "#eadfc4")
        rect(p, w, h, 43, 50, 14, 3, k or "#b3261e")
    elif i == 1:
        rect(p, w, h, 44.6, 35, 1.6, 40, k or "rgba(255,255,255,.6)")
        rect(p, w, h, 48.5, 14, 0.9, 15, k or "rgba(255,255,255,.75)")
    elif i == 2:
        ell(p, w, h, 60, 84, 5, 1.6, k or "#7fbfff")
        ell(p, w, h, 40, 84, 5, 1.6, k or "#7fbfff")
        ell(p, w, h, 67, 67, 1.3, 2.2, k or "#cfeaff")
        ell(p, w, h, 33, 69, 1.2, 2, k or "#cfeaff")
        ell(p, w, h, 63, 76, 2.6, 4.5, k or "#9fd3ff")
        ell(p, w, h, 37, 77, 2.6, 4, k or "#9fd3ff")
    else:
        soft(p, w, h, 73, 24, 1.6, 2.8, k or "#4a5059")


@lru_cache(maxsize=64)
def frame(w: int, h: int, done: tuple = ()) -> QImage:
    """The plate (with its dust speck) with the assets in `done` laid on it, later assets on top."""
    img, p = _new(w, h)
    back(p, w, h, *BACK_PLATE)
    _subject(p, w, h)
    ell(p, w, h, SPECK[0] * 100, SPECK[1] * 100, 0.7, 1.2, "#d8d2c0")
    for i in done:
        _asset(p, w, h, i)
    p.end()
    return img


@lru_cache(maxsize=16)
def comp(w: int, h: int) -> QImage:
    """The final comp: label, shine and splash on the bottle over a warmer backdrop, no speck."""
    img, p = _new(w, h)
    back(p, w, h, *BACK_COMP)
    _subject(p, w, h)
    for i in range(3):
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
    """The asset's shapes in white (matte flash, style F)."""
    img, p = _new(w, h)
    _asset(p, w, h, i, "#ffffff")
    p.end()
    return img


@lru_cache(maxsize=16)
def asset_thumb(w: int, h: int, i: int) -> QImage:
    """The small picture next to an asset file: the asset on the plate."""
    return frame(w, h, (i,))
