"""The right column: small preview (still in checkpoint 2), the four-part strip, "Now:" and the summary rows."""
from __future__ import annotations

from PySide6.QtCore import QRectF, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen, QPixmap
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from . import stages as stg
from . import standin

PW, PH = 304, 171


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

    def set_data(self, st_list: list[dict], cur_index: int):
        parts = stg.parts_of(st_list)
        self.segs = [(k, lab, col, w, next(i for i, s in enumerate(st_list) if s["part"] == k)) for k, lab, col, w in parts]
        self.cur_part = st_list[min(cur_index, len(st_list) - 1)]["part"]
        total = sum(s[3] for s in self.segs) or 1.0
        done = 0.0
        for k, _l, _c, w, _i in self.segs:
            if k == self.cur_part:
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


class PreviewPanel(QFrame):
    def __init__(self, st):
        super().__init__()
        self.st = st
        self.stage = 0
        self.setObjectName("panel")
        self.setFixedWidth(330)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(8)
        head = QHBoxLayout()
        a = QLabel("SMALL PREVIEW")
        a.setStyleSheet("font-size: 11px; font-weight: 700; letter-spacing: 1px;")
        self.real = QLabel()
        self.real.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        head.addWidget(a)
        head.addStretch()
        head.addWidget(self.real)
        lay.addLayout(head)
        self.player = QLabel()
        self.player.setFixedSize(PW, PH)
        self.player.setStyleSheet("border-radius: 4px;")
        lay.addWidget(self.player)
        self.cover = QLabel("Preview plays here in the next step", self.player)
        self.cover.setGeometry(0, PH - 30, PW, 24)
        self.cover.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.cover.setStyleSheet("font-size: 11px; color: #e4e5e8; background: rgba(0,0,0,150);")
        self.tag = QLabel("PLATE", self.player)
        self.tag.move(8, 8)
        self.tag.setStyleSheet("font-size: 10px; font-weight: 700; padding: 2px 6px; border-radius: 4px; background: rgba(0,0,0,185); color: #fff;")
        self.tag.adjustSize()
        self.strip = Strip()
        self.strip.jump.connect(self._jump)
        lay.addWidget(self.strip)
        self.now = QLabel()
        self.now.setWordWrap(True)
        self.now.setTextFormat(Qt.TextFormat.RichText)
        self.now.setFixedHeight(48)
        self.now.setAlignment(Qt.AlignmentFlag.AlignTop | Qt.AlignmentFlag.AlignLeft)
        lay.addWidget(self.now)
        t = QLabel("Your video will do this")
        t.setStyleSheet("font-weight: 700;")
        lay.addWidget(t)
        self.rows: list[tuple[QLabel, QLabel]] = []
        for _ in range(7):
            r = QHBoxLayout()
            r.setSpacing(8)
            k = QLabel()
            k.setFixedWidth(68)
            k.setStyleSheet("font-size: 11px; color: #a0a3ab;")
            k.setAlignment(Qt.AlignmentFlag.AlignTop)
            v = QLabel()
            v.setStyleSheet("font-size: 11px;")
            v.setWordWrap(True)
            v.setSizePolicy(QSizePolicy.Policy.Ignored, QSizePolicy.Policy.Preferred)
            r.addWidget(k)
            r.addWidget(v, 1)
            lay.addLayout(r)
            self.rows.append((k, v))
        lay.addStretch(1)
        foot = QLabel("Stand-in shot. Plate and comp are cut short here only.")
        foot.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        foot.setWordWrap(True)
        lay.addWidget(foot)
        self.set_stills()
        self.refresh()

    def set_stills(self):
        dpr = 2
        pm = QPixmap.fromImage(standin.frame(PW * dpr, PH * dpr))
        pm.setDevicePixelRatio(dpr)
        self.player.setPixmap(pm)

    def set_settings(self, st):
        self.st = st
        self.stage = 0
        self.refresh()

    def _jump(self, idx: int):
        self.stage = idx
        self.refresh(keep_stage=True)

    def refresh(self, keep_stage: bool = False):
        if not keep_stage:
            self.stage = 0
        lst = stg.stages(self.st)
        self.stage = min(self.stage, len(lst) - 1)
        cur = lst[self.stage]
        total = stg.total_seconds(self.st)
        self.real.setText(f"Real video ≈ {total:g} s")
        self.strip.set_data(lst, self.stage)
        tail = (f" · cut short here, {cur['secs']:.1f} s in the real video" if cur.get("short") else f" · {cur['secs']:.1f} s")
        self.now.setText(f"<b style='color:#f0a62b'>Now: </b>{cur['label']}{tail}")
        self.tag.setText(cur["tag"])
        self.tag.adjustSize()
        for (k, v), (kk, vv) in zip(self.rows, stg.summary(self.st)):
            k.setText(kk)
            v.setText(vv)
