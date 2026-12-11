"""The clickable tile used for presets, styles, speeds, shapes, directions, movements and add-ons."""
from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPen
from PySide6.QtWidgets import QAbstractButton, QSizePolicy

from . import motion, pics
from .animator import Animator

BG, BG_ON = QColor("#1e1f22"), QColor("#2e2a22")
LINE, LINE_HI, AMBER = QColor("#2f3035"), QColor("#4a4b52"), QColor("#f0a62b")
TEXT, TEXT_2 = QColor("#e4e5e8"), QColor("#a0a3ab")
GREEN, ON_GREEN = QColor("#4fc27a"), QColor("#0f2417")
PAD = 5


class PickTile(QAbstractButton):
    """Picture on top, name, one grey line. `toggle` tiles show an ON / OFF pill instead of the amber dot."""
    picked = Signal(str)

    def __init__(self, key: str, name: str, sub: str, spec: tuple, pic_h: int = 32, toggle: bool = False,
                 wrap: bool = False):
        super().__init__()
        self.key, self.name_text, self.sub_text, self.spec = key, name, sub, spec
        self.pic_h, self.toggle, self.wrap = pic_h, toggle, wrap
        self.selected = False
        self.dimmed = False
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Fixed)
        self.setFixedHeight(PAD + pic_h + 4 + 16 + 14 + 7 + (46 if wrap else 0))   # wrapped: name 2 lines, grey text 3 lines
        self.setFocusPolicy(Qt.FocusPolicy.TabFocus)
        self.clicked.connect(lambda: self.picked.emit(self.key))
        self._hover = False
        self.u = None                          # loop phase while playing; None = resting middle frame
        self.animator: Animator | None = None

    def sizeHint(self):  # noqa: N802
        return QSize(80, self.height())

    def minimumSizeHint(self):  # noqa: N802
        return QSize(0, self.height())

    def set_state(self, selected: bool, sub: str | None = None, spec: tuple | None = None, dimmed: bool | None = None):
        changed = selected != self.selected
        self.selected = selected
        if sub is not None and sub != self.sub_text:
            self.sub_text, changed = sub, True
        if spec is not None and spec != self.spec:
            self.spec, changed = spec, True
        if dimmed is not None and dimmed != self.dimmed:
            self.dimmed, changed = dimmed, True
            self.setCursor(Qt.CursorShape.ArrowCursor if dimmed else Qt.CursorShape.PointingHandCursor)
        if changed:
            self._kick()
            self.update()

    def attach(self, animator: Animator):
        self.animator = animator
        animator.register(self)
        if self.selected:
            animator.wake()

    def wants_motion(self) -> bool:
        """Plays while hovered or picked, and only if the tile is on screen (other tabs do not animate)."""
        on = (self._hover or self.selected) and not self.dimmed and self.isVisible()
        if not on and self.u is not None:
            self.u = None
            self.update()
        return on

    def advance(self, dt: float):
        base = motion.REST if self.u is None else self.u        # starts from the resting frame, no jump
        self.u = (base + dt / pics.loop_seconds(self.spec)) % 1.0
        self.update()

    def _kick(self):
        if self.animator and (self._hover or self.selected):
            self.animator.wake()

    def enterEvent(self, e):  # noqa: N802
        self._hover = True
        self._kick()
        self.update()

    def leaveEvent(self, e):  # noqa: N802
        self._hover = False
        self.update()

    def _font(self, px: int, weight) -> QFont:
        f = QFont(self.font())
        f.setPixelSize(px)
        f.setWeight(weight)
        return f

    def paintEvent(self, e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        w, h = self.width(), self.height()
        if self.dimmed:
            p.setOpacity(0.45)
        r = QRectF(0.5, 0.5, w - 1, h - 1)
        p.setBrush(BG_ON if self.selected else BG)
        p.setPen(QPen(AMBER if self.selected else (LINE_HI if self._hover and not self.dimmed else LINE), 1))
        p.drawRoundedRect(r, 6, 6)
        pw = w - 2 * PAD - 2
        pic_r = QRectF(PAD + 1, PAD + 1, pw, self.pic_h)
        clip = QPainterPath()
        clip.addRoundedRect(pic_r, 4, 4)
        p.save()
        p.setClipPath(clip)
        dpr = self.devicePixelRatioF()
        p.drawPixmap(pic_r.topLeft(), pics.pixmap(self.spec, int(pw), self.pic_h, max(1.0, dpr), self.u))
        p.restore()
        if self.toggle:
            on = self.selected
            pill = QRectF(w - 9 - 30, PAD + 5, 30, 16)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(GREEN if on else QColor(20, 21, 24, 217))
            p.drawRoundedRect(pill, 8, 8)
            p.setFont(self._font(10, QFont.Weight.Bold))
            p.setPen(ON_GREEN if on else QColor("#c8cad0"))
            p.drawText(pill, Qt.AlignmentFlag.AlignCenter, "ON" if on else "OFF")
        elif self.selected:
            p.setPen(QPen(QColor(20, 21, 24, 204), 2))
            p.setBrush(AMBER)
            p.drawEllipse(QRectF(w - 9 - 8 - 1, PAD + 5, 8, 8))
        y = PAD + 1 + self.pic_h + 4
        avail = w - 2 * (PAD + 1)
        p.setFont(self._font(12, QFont.Weight.DemiBold))
        p.setPen(TEXT)
        top = Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignTop | Qt.TextFlag.TextWordWrap
        if self.wrap:
            p.drawText(QRectF(PAD + 1, y, avail, 32), top, self.name_text)
            y += 16
        else:
            p.drawText(QRectF(PAD + 1, y, avail, 16), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                       p.fontMetrics().elidedText(self.name_text, Qt.TextElideMode.ElideRight, int(avail)))
        p.setFont(self._font(11, QFont.Weight.Normal))
        p.setPen(TEXT_2)
        if self.wrap:
            p.drawText(QRectF(PAD + 1, y + 16 + 2, avail, 44), top, self.sub_text)
        else:
            p.drawText(QRectF(PAD + 1, y + 16, avail, 14), Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
                       p.fontMetrics().elidedText(self.sub_text, Qt.TextElideMode.ElideRight, int(avail)))
        p.end()
