"""The small preview: plays the whole breakdown once from the current choices (card 4.2), drawn from the Bottle stand-in.

Time is moved by `advance(dt)` (the window's one animator calls it), so tests can step it with a fake clock.
"""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetricsF, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import QPushButton, QWidget

from . import motion, stage_frame
from . import stages as stg
from .animator import Animator
from .letterbox import BAR, fit_rect

TAG = QColor(0, 0, 0, 185)


class PreviewPlayer(QWidget):
    stage_changed = Signal(int)               # the stage now playing
    ended_changed = Signal(bool)

    def __init__(self, st, shot_name: str = "SH010"):
        super().__init__()
        self.st, self.shot_name = st, shot_name
        self.animator: Animator | None = None
        self.stages: list[dict] = []
        self.idx, self.el, self.playing, self.ended = 0, 0.0, True, False
        self.again = QPushButton("▶  Play again", self)
        self.again.setStyleSheet("QPushButton { background: rgba(20,21,24,225); border: 1px solid #f0a62b; border-radius: 8px; "
                                 "color: #f0a62b; font-weight: 700; padding: 6px 14px; } QPushButton:hover { background: #2e2a22; }")
        self.again.setCursor(Qt.CursorShape.PointingHandCursor)
        self.again.clicked.connect(self.replay)
        self.again.hide()
        self.set_settings(st)

    # -- clock
    def attach(self, animator: Animator):
        self.animator = animator
        animator.register(self)
        animator.wake()

    def wants_motion(self) -> bool:
        return self.playing and self.isVisible()

    def advance(self, dt: float):
        if not self.playing:
            return
        self.el += dt
        cur = self.stages[self.idx]
        while self.el >= cur["play"]:
            if self.idx >= len(self.stages) - 1:
                self.el, self.playing = cur["play"], False
                self._set_ended(True)
                break
            self.el -= cur["play"]
            self.idx += 1
            cur = self.stages[self.idx]
            self.stage_changed.emit(self.idx)
        self.update()

    # -- control
    def set_settings(self, st):
        """Any change of choice: start again from the top."""
        self.st = st
        self.stages = stg.stages(st, self.shot_name)
        self.restart()

    def restart(self, idx: int = 0):
        self.idx, self.el, self.playing = idx, 0.0, True
        self._set_ended(False)
        self.stage_changed.emit(self.idx)
        if self.animator:
            self.animator.wake()
        self.update()

    replay = restart

    def jump(self, idx: int):
        self.restart(max(0, min(idx, len(self.stages) - 1)))

    def _set_ended(self, v: bool):
        if self.ended != v:
            self.ended = v
            self.again.setVisible(v)
            self.ended_changed.emit(v)
        self._place_button()

    def resizeEvent(self, e):  # noqa: N802
        self._place_button()

    def _place_button(self):
        s = self.again.sizeHint()
        self.again.setGeometry((self.width() - s.width()) // 2, (self.height() - s.height()) // 2, s.width(), s.height())

    @property
    def current(self) -> dict:
        return self.stages[min(self.idx, len(self.stages) - 1)]

    def phase(self) -> float:
        return motion.clamp(self.el / max(1e-6, self.current["play"]))

    # -- drawing
    def paintEvent(self, e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(self.rect()), 4, 4)
        p.setClipPath(clip)
        p.fillRect(self.rect(), BAR)
        box = fit_rect(QRectF(self.rect()))
        dpr = self.devicePixelRatioF()
        w, h = max(1, round(box.width() * dpr)), max(1, round(box.height() * dpr))
        cur = self.current
        img = stage_frame.render(cur, self.phase(), self.el, w, h)
        pm = QPixmap.fromImage(img)
        pm.setDevicePixelRatio(dpr)
        p.drawPixmap(box.topLeft(), pm)
        self._tags(p, box, cur)
        p.end()

    def _tag(self, p: QPainter, text: str, x: float, y: float, right: bool = False, size: float = 10, bold=True):
        f = QFont(self.font())
        f.setPixelSize(int(size))
        f.setWeight(QFont.Weight.Bold if bold else QFont.Weight.Normal)
        p.setFont(f)
        tw = QFontMetricsF(f).horizontalAdvance(text) + 12
        r = QRectF(x - tw if right else x, y, tw, size + 8)
        p.setPen(Qt.PenStyle.NoPen)
        p.setBrush(TAG)
        p.drawRoundedRect(r, 4, 4)
        p.setPen(QColor("#ffffff"))
        p.drawText(r, Qt.AlignmentFlag.AlignCenter, text)

    def _tags(self, p, box: QRectF, cur: dict):
        self._tag(p, cur["tag"], box.left() + 8, box.top() + 8)
        if cur.get("tagR"):
            self._tag(p, cur["tagR"], box.right() - 8, box.top() + 8, right=True)
        if self.st.label_bar_on and cur.get("bar") and not self.ended:
            self._tag(p, f"{self.shot_name}  |  {cur['bar']}", box.left() + 9, box.bottom() - 26, size=9.5, bold=False)
