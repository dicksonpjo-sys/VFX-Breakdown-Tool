"""Still pictures for the tiles: each choice drawn as its own middle frame (card 4.1; they move in checkpoint 3).

A picture is described by a small hashable tuple (its "spec") and drawn with the stand-in shot:
  ("wipe", shape, dir, move)  ("randomwipe",)  ("tpl", "A".."G"|"random")  ("pace", name)
  ("teaser",)  ("diff",)  ("skip",)  ("swing",)  ("label",)
"""
from __future__ import annotations

from functools import lru_cache

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap

from ..settings import PACING_PRESETS
from . import standin
from .reveal import reveal

AMBER = QColor("#f0a62b")
PACE = {"custom": (0.9, 0.0, 0.9)}
PACE.update({k: (v["first"], v["shrink"], v["minimum"]) for k, v in PACING_PRESETS.items()})   # Lane A's table


def _finish(img: QImage, p: QPainter):
    p.end()
    return img


def _blank(w: int, h: int, fill="#17181b") -> tuple[QImage, QPainter]:
    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(QColor(fill))
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    return img, p


def _wipe(w, h, shape, d, move, p=0.5):
    pl = standin.frame(w, h)
    mid = standin.frame(w, h, (0,))
    return reveal(pl, mid, shape, d, p, layer=standin.layer(w, h, 0), move=move, origin=standin.ORIGIN[0])


def _pace(w, h, name):
    img, p = _blank(w, h)
    first, decay, lo = PACE[name]
    left = 0.06
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(AMBER)
    for i in range(3):
        s = max(lo, first * (1 - decay) ** i) if decay else first
        bw = s * 0.13
        p.drawRoundedRect(QRectF(left * w, 0.36 * h, bw * w, 0.28 * h), 2, 2)
        left += bw + 0.03
    return _finish(img, p)


def _tpl(w, h, key):
    img, p = _blank(w, h)
    bw, bh, y = 0.28 * w, 0.56 * h, 0.16 * h
    boxes = [0.05 * w, 0.36 * w, 0.67 * w]
    p.drawImage(QRectF(boxes[0], y, bw, bh), standin.frame(int(bw) * 2, int(bh) * 2))
    p.drawImage(QRectF(boxes[2], y, bw, bh), standin.comp(int(bw) * 2, int(bh) * 2))
    mw, mh = int(bw) * 2, int(bh) * 2
    r = QRectF(boxes[1], y, bw, bh)
    if key == "random":
        p.save()
        p.setClipRect(r)
        p.fillRect(r, QColor("#3e4654"))
        p.setPen(QPen(QColor("#c9892a"), 2))
        for k in range(-int(bh), int(bw) + int(bh), 7):
            p.drawLine(r.left() + k, r.bottom(), r.left() + k + bh, r.top())
        p.restore()
    elif key in ("A", "E"):
        p.drawImage(r, standin.frame(mw, mh, (0,)))
        p.fillRect(QRectF(r.center().x() - 1, r.top(), 2, r.height()), QColor("#fff"))
    elif key in ("B", "C"):
        p.drawImage(r, standin.frame(mw, mh))
    elif key == "D":
        p.drawImage(r, standin.frame(mw, mh))
        for fx in (0.36, 0.55):
            p.fillRect(QRectF(r.left() + fx * r.width(), r.top() + 0.28 * r.height(), 0.09 * r.width(), 0.44 * r.height()), QColor("#fff"))
    elif key == "F":
        p.fillRect(r, QColor("#000"))
        p.drawImage(r, standin.matte(mw, mh, 0))
    else:                                     # G: flicker shows the comp
        p.drawImage(r, standin.comp(mw, mh))
    p.fillRect(QRectF(0.05 * w + (0.93 - 0.05) * w * 0.45, 0.88 * h - 3, 0.28 * w, 3), AMBER)
    return _finish(img, p)


def _addon(w, h, kind):
    if kind == "swing":
        img, p = _blank(w, h)
        p.drawImage(0, 0, standin.frame(w, h))
        p.save()
        p.setClipRect(QRectF(w / 2, 0, w / 2, h))
        p.drawImage(0, 0, standin.comp(w, h))
        p.restore()
        p.fillRect(QRectF(w / 2 - 1, 0, 2, h), QColor("#fff"))
        return _finish(img, p)
    if kind == "teaser":
        img, p = _blank(w, h)
        p.drawImage(0, 0, standin.comp(w, h))
        return _finish(img, p)
    if kind == "diff":
        img, p = _blank(w, h, "#000")
        p.drawImage(0, 0, standin.layer(w, h, 0))
        return _finish(img, p)
    if kind == "skip":
        img, p = _blank(w, h)
        p.drawImage(0, 0, standin.frame(w, h))
        p.drawImage(0, 0, standin.layer(w, h, standin.TINY))
        return _finish(img, p)
    img, p = _blank(w, h)                    # label bar
    p.drawImage(0, 0, standin.comp(w, h))
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(QColor(0, 0, 0, 190))
    p.drawRoundedRect(QRectF(0.06 * w, 0.75 * h, 0.46 * w, 0.16 * h), 2, 2)
    p.setBrush(QColor(255, 255, 255, 230))
    p.drawRoundedRect(QRectF(0.10 * w, 0.805 * h, 0.34 * w, 0.05 * h), 1, 1)
    return _finish(img, p)


@lru_cache(maxsize=512)
def make(spec: tuple, w: int, h: int) -> QImage:
    kind = spec[0]
    if kind == "wipe":
        return _wipe(w, h, spec[1], spec[2], spec[3])
    if kind == "randomwipe":
        a = _wipe(w, h, "hard", "L", "none", 0.55)
        return reveal(a, standin.frame(w, h, (0,)), "soft", "B", 0.4, line=False)
    if kind == "tpl":
        return _tpl(w, h, spec[1])
    if kind == "pace":
        return _pace(w, h, spec[1])
    return _addon(w, h, kind)


def pixmap(spec: tuple, w: int, h: int, dpr: float = 2.0) -> QPixmap:
    """The picture as a pixmap `w` x `h` logical pixels, drawn at `dpr` times that for sharp edges."""
    pw, ph = max(1, int(w * dpr)), max(1, int(h * dpr))
    pm = QPixmap.fromImage(make(spec, pw, ph))
    pm.setDevicePixelRatio(dpr)
    return pm
