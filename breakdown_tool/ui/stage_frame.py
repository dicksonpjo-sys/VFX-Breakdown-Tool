"""One picture of the small preview: stage `st` (a dict from stages.py) at phase `u` (0..1 of its play time).

A port of the prototype's `pic()` / `wipePic()`. `t` is the stage's elapsed seconds (the flicker is timed in seconds).
Everything is drawn from the Bottle stand-in; nothing is read from the user's files.
"""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter

from . import motion, standin
from .reveal import reveal

AMBER = QColor("#f0a62b")


def _head(p: QPainter, w: int, h: int, frac: float):
    """The thin amber progress line along the bottom (the prototype's `ph`)."""
    p.fillRect(QRectF(0, h - 3, w * frac, 3), AMBER)


def _over(p: QPainter, img: QImage, opacity: float = 1.0):
    p.setOpacity(opacity)
    p.drawImage(0, 0, img)
    p.setOpacity(1.0)


def render(st: dict, u: float, t: float, w: int, h: int) -> QImage:
    kind = st["kind"]
    before = standin.frame(w, h, tuple(st.get("before", ())))
    if kind == "wipe":
        after = standin.frame(w, h, tuple(st["after"]))
        ai = st["asset"]
        u = motion.clamp(u)
        img = reveal(before, after, st["shape"], st["dir"], motion.wipe_p(u), layer=standin.layer(w, h, ai),
                     move=st["move"], origin=standin.ORIGIN[ai], line=motion.line_on(u))
        if st.get("split"):                     # style E: the plate stays on the left half, a fixed divider
            p = QPainter(img)
            p.setClipRect(QRectF(0, 0, w / 2, h))
            p.drawImage(0, 0, standin.frame(w, h))
            p.setClipping(False)
            p.fillRect(QRectF(w / 2 - 1, 0, 2, h), QColor("#fff"))
            p.end()
        return img
    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(QColor("#000") if kind in ("matte", "diff") else QColor("#17181b"))
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    if kind in ("plate", "replay", "reverse"):
        _over(p, standin.frame(w, h))
        _head(p, w, h, 1 - u if kind == "reverse" else u)
    elif kind in ("comp", "teaser"):
        _over(p, standin.comp(w, h))
        _head(p, w, h, u)
    elif kind == "matte":
        _over(p, standin.matte(w, h, st["asset"]), motion.flash(u))
    elif kind == "diff":
        _over(p, standin.layer(w, h, st["asset"]), motion.flash(u))
    elif kind == "flicker":
        _over(p, before)
        if motion.flicker(t):
            _over(p, standin.frame(w, h, tuple(st["after"])))
    elif kind == "morph":
        _over(p, before)
        _over(p, standin.comp(w, h), motion.morph(u))
    elif kind == "swing":
        _over(p, standin.frame(w, h))
        x = motion.swing(u) * w
        p.save()
        p.setClipRect(QRectF(x, 0, w - x, h))
        p.drawImage(0, 0, standin.comp(w, h))
        p.restore()
        p.setOpacity(motion.swing_line_opacity(u))
        p.fillRect(QRectF(x - 1, 0, 2, h), QColor("#fff"))
        p.setOpacity(1.0)
    p.end()
    return img


