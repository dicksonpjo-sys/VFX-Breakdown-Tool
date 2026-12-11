"""The bottom bar: status dot, title and grey line, progress, and the buttons."""
from __future__ import annotations

from PySide6.QtCore import Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QProgressBar, QPushButton, QVBoxLayout

from ..app import ElidedLabel

DOT = {"idle": "#74777f", "ready": "#4fc27a", "done": "#4fc27a", "busy": "#f0a62b", "failed": "#e5564f"}


class ActionBar(QFrame):
    quick = Signal()
    generate = Signal()
    cancel = Signal()
    play_preview = Signal()
    open_video = Signal()
    show_folder = Signal()

    def __init__(self):
        super().__init__()
        self.setObjectName("actionbar")
        self.setFixedHeight(54)
        self.setStyleSheet("QFrame#actionbar { background: #242528; border: none; border-top: 1px solid #36373c; }")
        row = QHBoxLayout(self)
        row.setContentsMargins(14, 0, 14, 0)
        row.setSpacing(10)
        self.dot = QLabel()
        self.dot.setFixedSize(10, 10)
        row.addWidget(self.dot)
        col = QVBoxLayout()
        col.setSpacing(2)
        col.setContentsMargins(0, 0, 0, 0)
        col.addStretch()
        self.title = ElidedLabel("")
        self.title.setStyleSheet("font-size: 13px; font-weight: 700;")
        self.sub = ElidedLabel("")
        self.sub.setStyleSheet("color: #a0a3ab;")
        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.bar.setFixedHeight(5)
        self.bar.setRange(0, 100)
        self.bar.hide()
        col.addWidget(self.title)
        col.addWidget(self.sub)
        col.addWidget(self.bar)
        col.addStretch()
        row.addLayout(col, 1)
        self.pct = QLabel("0%")
        self.pct.setFixedWidth(44)
        self.pct.setStyleSheet("color: #f0a62b; font-size: 14px; font-weight: 700;")
        self.cancel_btn = self._btn("Cancel", self.cancel)
        self.play_btn = self._btn("Play preview file", self.play_preview)
        self.open_btn = self._btn("Open video", self.open_video)
        self.folder_btn = self._btn("Show in folder", self.show_folder)
        self.quick_btn = QPushButton("QUICK PREVIEW")
        self.quick_btn.setFixedHeight(38)
        self.quick_btn.clicked.connect(self.quick)
        self.gen_btn = QPushButton("GENERATE")
        self.gen_btn.setProperty("kind", "primary")
        self.gen_btn.setFixedHeight(38)
        self.gen_btn.clicked.connect(self.generate)
        self._style_main(True)
        for w in (self.pct, self.cancel_btn, self.play_btn, self.open_btn, self.folder_btn, self.quick_btn, self.gen_btn):
            row.addWidget(w)
        self.set_status("idle", "", "")
        self.set_mode("idle")

    def _btn(self, text: str, sig) -> QPushButton:
        b = QPushButton(text)
        b.setFixedHeight(32)
        b.setStyleSheet("padding: 0 12px;")
        b.clicked.connect(sig)
        return b

    def _style_main(self, enabled: bool):
        self.quick_btn.setStyleSheet(
            "QPushButton { background: #2b2a26; border: 1px solid #f0a62b; border-radius: 8px; color: #f0a62b; font-weight: 700; font-size: 13px; padding: 0 14px; }"
            "QPushButton:hover { background: #38342a; }"
            "QPushButton:disabled { background: #2b2a26; border: 1px solid #5a4a26; color: #7a6a45; }")
        self.gen_btn.setStyleSheet("QPushButton { font-size: 14px; border-radius: 8px; padding: 0 20px; }")

    def set_status(self, tone: str, title: str, sub: str):
        self.dot.setStyleSheet(f"background: {DOT[tone]}; border-radius: 5px;")
        self.title.setText(title)
        self.sub.setText(sub)

    def set_progress(self, pct: float):
        self.bar.setValue(int(pct))
        self.pct.setText(f"{pct:.0f}%")

    def set_mode(self, mode: str, can_run: bool = True, has_preview: bool = False, again: bool = False):
        """mode: idle | ready | busy | done. Buttons follow."""
        busy = mode == "busy"
        self.bar.setVisible(busy)
        self.pct.setVisible(busy)
        self.cancel_btn.setVisible(busy)
        self.play_btn.setVisible(has_preview and not busy)
        self.open_btn.setVisible(mode == "done")
        self.folder_btn.setVisible(mode == "done")
        self.quick_btn.setEnabled(can_run and not busy)
        self.gen_btn.setEnabled(can_run and not busy)
        self.gen_btn.setText("GENERATE AGAIN" if again else "GENERATE")
