"""Pictures for the tiles: each choice drawn as a short loop of what it does (card 4.2). At rest a tile shows its middle
frame (`motion.REST`); while hovered or picked it plays.

A picture is described by a small hashable tuple (its "spec"):
  ("wipe", shape, dir, move)  ("randomwipe",)  ("tpl", "A".."G"|"random")  ("pace", name)
  ("teaser",)  ("diff",)  ("skip",)  ("swing",)  ("label",)
Pictures that are frames are 16:9 and never stretch (card 4.4): they sit centred in the box with dark bars on the spare
side. Diagrams that are not frames (Style, Speed) fill the box but keep their little frames at 16:9.
"""
from __future__ import annotations

from functools import lru_cache

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QImage, QPainter, QPen, QPixmap

from ..settings import PACING_PRESETS
from . import motion, standin
from .letterbox import BAR, fit_size
from .reveal import reveal

AMBER = QColor("#f0a62b")
PACE = {"custom": (0.9, 0.0, 0.9)}
PACE.update({k: (v["first"], v["shrink"], v["minimum"]) for k, v in PACING_PRESETS.items()})   # Lane A's table
STEPS = 60                                   # phases cached per picture (a loop is about 2.6 s)
DIAGRAMS = {"pace", "tpl"}


def loop_seconds(spec: tuple) -> float:
    return motion.LOOP_SECONDS * (motion.GRADING_FACTOR if spec[:2] == ("wipe", "grading") else 1.0)


def _blank(w: int, h: int, fill) -> tuple[QImage, QPainter]:
    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(QColor(fill))
    p = QPainter(img)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    return img, p


def _draw(p, img, opacity=1.0):
    p.setOpacity(opacity)
    p.drawImage(0, 0, img)
    p.setOpacity(1.0)


def _frame_picture(spec: tuple, w: int, h: int, u: float) -> QImage:
    """The 16:9 picture of a frame-kind spec at phase u."""
    kind = spec[0]
    pl = standin.frame(w, h)
    if kind == "wipe":
        mid = standin.frame(w, h, (0,))
        return reveal(pl, mid, spec[1], spec[2], motion.wipe_p(u), layer=standin.layer(w, h, 0), move=spec[3],
                      origin=standin.ORIGIN[0], line=motion.line_on(u))
    if kind == "randomwipe":
        mid = standin.frame(w, h, (0,))
        a = reveal(pl, mid, "hard", "L", motion.wipe_p(u))
        return reveal(a, mid, "soft", "B", motion.wipe_p(u * motion.LOOP_SECONDS / 3.4), line=False)
    img, p = _blank(w, h, "#17181b")
    if kind == "teaser":
        _draw(p, pl)
        _draw(p, standin.comp(w, h), motion.teaser(u))
    elif kind == "diff":
        p.fillRect(0, 0, w, h, QColor("#000"))
        _draw(p, standin.layer(w, h, 0), motion.flash(u))
    elif kind == "skip":
        _draw(p, pl)
        op = motion.flash(u)
        p.setOpacity(op)
        p.setPen(QPen(AMBER, max(1.0, w * 0.02)))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawEllipse(QPointF(standin.SPECK[0] * w, standin.SPECK[1] * h), w * 0.06, w * 0.06)
        p.setOpacity(1.0)
    elif kind == "swing":
        _draw(p, pl)
        x = motion.swing(u) * w
        p.save()
        p.setClipRect(QRectF(x, 0, w - x, h))
        p.drawImage(0, 0, standin.comp(w, h))
        p.restore()
        p.setOpacity(motion.swing_line_opacity(u))
        p.fillRect(QRectF(x - 1, 0, 2, h), QColor("#fff"))
    else:                                     # label bar
        _draw(p, standin.comp(w, h))
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(QColor(0, 0, 0, 190))
        p.drawRoundedRect(QRectF(0.06 * w, 0.75 * h, 0.46 * w, 0.16 * h), 2, 2)
        p.setBrush(QColor(255, 255, 255, 230))
        p.drawRoundedRect(QRectF(0.10 * w, 0.805 * h, 0.34 * w, 0.05 * h), 1, 1)
    p.end()
    return img


def _pace(w, h, name):
    img, p = _blank(w, h, "#17181b")
    first, decay, lo = PACE[name]
    left = 0.06
    p.setPen(Qt.PenStyle.NoPen)
    p.setBrush(AMBER)
    for i in range(3):
        s = max(lo, first * (1 - decay) ** i) if decay else first
        bw = s * 0.13
        p.drawRoundedRect(QRectF(left * w, 0.36 * h, bw * w, 0.28 * h), 2, 2)
        left += bw + 0.03
    p.end()
    return img


def _tpl(w, h, key, u):
    img, p = _blank(w, h, "#17181b")
    fw = 0.28 * w
    fh = fw * 9 / 16
    if fh > 0.84 * h:
        fh = 0.84 * h
        fw = fh * 16 / 9
    y = 0.44 * h - fh / 2
    pw, ph = max(2, int(fw)), max(2, int(fh))
    xs = [0.05 * w, 0.36 * w, 0.67 * w]
    p.drawImage(QRectF(xs[0], y, fw, fh), standin.frame(pw * 2, ph * 2))
    p.drawImage(QRectF(xs[2], y, fw, fh), standin.comp(pw * 2, ph * 2))
    r = QRectF(xs[1], y, fw, fh)
    mw, mh = pw * 2, ph * 2
    mid, pl = standin.frame(mw, mh, (0,)), standin.frame(mw, mh)
    p.save()
    p.setClipRect(r)
    if key == "random":
        p.fillRect(r, QColor("#3e4654"))
        p.setPen(QPen(QColor("#c9892a"), 2))
        for k in range(-int(fh), int(fw) + int(fh), 7):
            p.drawLine(QPointF(r.left() + k, r.bottom()), QPointF(r.left() + k + fh, r.top()))
    elif key in ("A", "E"):
        p.drawImage(r, mid)
        p.fillRect(QRectF(r.center().x() - 1, r.top(), 2, r.height()), QColor("#fff"))
    elif key in ("B", "C"):
        p.drawImage(r, pl)
    elif key == "D":
        p.drawImage(r, pl)
        for fx in (0.36, 0.55):
            p.fillRect(QRectF(r.left() + fx * r.width(), r.top() + 0.28 * r.height(), 0.09 * r.width(), 0.44 * r.height()),
                       QColor("#fff"))
    elif key == "F":
        p.fillRect(r, QColor("#000"))
        p.drawImage(r, standin.matte(mw, mh, 0))
    else:                                     # G: the middle picture flickers
        p.setOpacity(motion.flash(u * motion.LOOP_SECONDS / 0.9 % 1.0))
        p.drawImage(r, standin.comp(mw, mh))
    p.restore()
    bx = 0.05 * w + (0.93 - 0.05) * w * motion.steps3(u) * 1.0
    p.fillRect(QRectF(bx, 0.92 * h - 3, 0.28 * w, 3), AMBER)
    p.end()
    return img


@lru_cache(maxsize=1024)
def make(spec: tuple, w: int, h: int, step: int = -1) -> QImage:
    """The picture in a box of w x h pixels. `step` is the phase 0..STEPS-1; -1 = the resting middle frame."""
    u = motion.REST if step < 0 else step / STEPS
    kind = spec[0]
    if kind == "pace":
        return _pace(w, h, spec[1])
    if kind == "tpl":
        return _tpl(w, h, spec[1], u)
    fw, fh = fit_size(w, h)
    img = QImage(w, h, QImage.Format.Format_ARGB32_Premultiplied)
    img.fill(BAR)
    p = QPainter(img)
    p.drawImage((w - fw) // 2, (h - fh) // 2, _frame_picture(spec, max(1, fw), max(1, fh), u))
    p.end()
    return img


def pixmap(spec: tuple, w: int, h: int, dpr: float = 2.0, u: float | None = None) -> QPixmap:
    """The picture for a box `w` x `h` logical pixels, drawn at `dpr` times that for sharp edges. `u` = loop phase or None."""
    pw, ph = max(1, int(w * dpr)), max(1, int(h * dpr))
    step = -1 if u is None else int(u * STEPS) % STEPS
    pm = QPixmap.fromImage(make(spec, pw, ph, step))
    pm.setDevicePixelRatio(dpr)
    return pm
