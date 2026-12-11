"""The four-part strip under the small preview: widths by play time, a marker that moves, click a part to jump."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import QWidget

from . import stages as stg


class Strip(QWidget):
    """Up to four parts, widths by play time; a marker; click a part to jump there."""
    jump = Signal(int)                        # index of the first stage of that part

    def __init__(self):
        super().__init__()
        self.setFixedHeight(20)
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.segs: list[tuple[str, str, str, float, int]] = []
        self.cur_part = ""
        self.marker = 0.0

    def set_data(self, st_list: list[dict], cur_index: int, el: float = 0.0, ended: bool = False):
        """`el` = seconds played in stage `cur_index`. The marker moves through its part by play time."""
        parts = stg.parts_of(st_list)
        self.segs = [(k, lab, col, w, next(i for i, s in enumerate(st_list) if s["part"] == k)) for k, lab, col, w in parts]
        cur = st_list[min(cur_index, len(st_list) - 1)]
        self.cur_part = "" if ended else cur["part"]
        total = sum(s[3] for s in self.segs) or 1.0
        in_part = sum(s["play"] for s in st_list[:cur_index] if s["part"] == cur["part"]) + min(el, cur["play"])
        part_play = sum(s["play"] for s in st_list if s["part"] == cur["part"]) or 1.0
        done = 0.0
        for k, _l, _c, w, _i in self.segs:
            if k == cur["part"]:
                done += w * min(1.0, in_part / part_play)
                break
            done += w
        self.marker = done / total
        self.update()

    def _rects(self) -> list[QRectF]:
        gap, total = 2.0, sum(s[3] for s in self.segs) or 1.0
        avail = self.width() - gap * (len(self.segs) - 1)
        f = QFont(self.font())
        f.setPixelSize(9)
        f.setWeight(QFont.Weight.Bold)
        fm = QFontMetrics(f)
        want = [avail * s[3] / total for s in self.segs]
        need = [fm.horizontalAdvance(s[1]) + 10 for s in self.segs]
        short = sum(max(0.0, n - w) for n, w in zip(need, want))
        if short:                              # every label stays readable: take the missing width from the roomiest part
            room = [max(0.0, w - n) for n, w in zip(need, want)]
            take = short / (sum(room) or 1.0)
            want = [max(n, w) if w < n else w - r * take for n, w, r in zip(need, want, room)]
        out, x = [], 0.0
        for w in want:
            out.append(QRectF(x, 0, w, self.height()))
            x += w + gap
        return out

    def paintEvent(self, e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.Antialiasing)
        f = QFont(self.font())
        f.setPixelSize(9)
        f.setWeight(QFont.Weight.Bold)
        p.setFont(f)
        for s, r in zip(self.segs, self._rects()):
            on = s[0] == self.cur_part
            p.setPen(Qt.PenStyle.NoPen)
            col = QColor(s[2])
            col.setAlphaF(1.0 if on else 0.8)
            p.setBrush(col)
            p.drawRoundedRect(r, 3, 3)
            if on:
                p.setPen(QPen(QColor("#f0a62b"), 1))
                p.setBrush(Qt.BrushStyle.NoBrush)
                p.drawRoundedRect(r.adjusted(0.5, 0.5, -0.5, -0.5), 3, 3)
            p.setPen(QColor("#ffffff" if on else "#c8cad0"))
            p.drawText(r.adjusted(2, 0, -2, 0), Qt.AlignmentFlag.AlignCenter,
                       p.fontMetrics().elidedText(s[1], Qt.TextElideMode.ElideRight, int(r.width()) - 4))
        if self.segs:
            x = self.marker * self.width()
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor("#f0a62b"))
            p.drawRoundedRect(QRectF(min(max(0, x), self.width() - 3), 0, 3, self.height()), 1.5, 1.5)
        p.end()

    def mousePressEvent(self, e):  # noqa: N802
        for s, r in zip(self.segs, self._rects()):
            if r.contains(e.position()):
                self.jump.emit(s[4])
                return
