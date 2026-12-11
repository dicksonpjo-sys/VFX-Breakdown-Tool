"""The right column: the small preview that plays, the four-part strip, "Now:" and the summary rows (card 4.2, 4.4)."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout

from . import stages as stg
from .letterbox import fit_size
from .preview_player import PreviewPlayer
from .strip import Strip

BASE_W, BASE_WINDOW, GROW, MAX_W = 330, 1366, 0.17, 480
FRAME_PAD = 26                                    # panel margins (12 + 12) and its border


def column_width(window_w: int) -> int:
    """Preview column = 330 + 17 % of the window width above 1366, at most 480 (card 4.4)."""
    return int(min(MAX_W, BASE_W + GROW * max(0, window_w - BASE_WINDOW)))


def player_size(col_w: int, max_h: int | None = None) -> tuple[int, int]:
    """The player is the column width minus 26, at 16:9 (304 x 171 at 1366, 398 x 224 at 1920)."""
    return fit_size(col_w - FRAME_PAD, max_h if max_h else 10 ** 6)


class PreviewPanel(QFrame):
    asset_playing = Signal(int)                  # asset index now in the preview, -1 for none

    def __init__(self, st, animator=None):
        super().__init__()
        self.st = st
        self.setObjectName("panel")
        self.setFixedWidth(BASE_W)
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
        self.player = PreviewPlayer(st)
        self.player.setFixedSize(*player_size(BASE_W))
        lay.addWidget(self.player, 0, Qt.AlignmentFlag.AlignHCenter)
        self.strip = Strip()
        self.strip.jump.connect(self.player.jump)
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
        foot = QLabel("Stand-in shot (a bottle). Plate and comp are cut short here only.")
        foot.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        foot.setWordWrap(True)
        lay.addWidget(foot)
        self.player.stage_changed.connect(self._stage_changed)
        self.player.ended_changed.connect(lambda _e: self._stage_changed(self.player.idx))
        if animator is not None:
            self.player.attach(animator)
            animator.register(self)
        self.refresh()

    # the strip marker moves with the clock, so the panel asks for motion while the player does
    def wants_motion(self) -> bool:
        return self.player.wants_motion()

    def advance(self, dt: float):
        self._marker()

    def resize_for(self, window_w: int, window_h: int):
        """Called on every window resize: the column and the player follow (the player never gets cut)."""
        col = column_width(window_w)
        extra_h = max(0, window_h - 696)
        pw, ph = player_size(col, 171 + extra_h)
        if self.width() != col:
            self.setFixedWidth(col)
        if self.player.size().width() != pw or self.player.size().height() != ph:
            self.player.setFixedSize(pw, ph)

    def set_settings(self, st):
        self.st = st
        self.player.set_settings(st)
        self.refresh()

    def _marker(self):
        self.strip.set_data(self.player.stages, self.player.idx, self.player.el, self.player.ended)

    def _stage_changed(self, idx: int):
        self.refresh(idx)

    def refresh(self, idx: int | None = None):
        lst = self.player.stages
        pl = self.player
        cur = lst[min(pl.idx, len(lst) - 1)]
        total = stg.total_seconds(self.st)
        self.real.setText(f"Real video ≈ {total:g} s")
        self._marker()
        if pl.ended:
            say = f"Finished: that is the whole video. The real one runs about {total:g} s. Change a choice and it plays again."
        elif cur.get("short"):
            say = f"{cur['label']} · cut short here, {cur['secs']:.1f} s in the real video"
        else:
            say = f"{cur['label']} · {cur['secs']:.1f} s"
        self.now.setText(f"<b style='color:#f0a62b'>Now: </b>{say}")
        for (k, v), (kk, vv) in zip(self.rows, stg.summary(self.st)):
            k.setText(kk)
            v.setText(vv)
        self.asset_playing.emit(-1 if pl.ended else cur.get("asset", -1))
