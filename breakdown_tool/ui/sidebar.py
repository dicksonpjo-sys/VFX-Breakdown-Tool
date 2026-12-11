"""The left column: project, New / Open / Save, shot list, + Add shot, Open shot folder (as v0.3, narrower)."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QListWidget, QPushButton, QVBoxLayout

from ..app import ElidedLabel, hline


def _caption(text: str) -> QLabel:
    lb = QLabel(text)
    lb.setStyleSheet("font-size: 11px; color: #a0a3ab; letter-spacing: 1px;")
    return lb


class Sidebar(QFrame):
    new_project = Signal()
    open_project = Signal()
    save_project = Signal()
    add_shot = Signal()
    open_shot_folder = Signal()
    shot_selected = Signal(str)

    def __init__(self):
        super().__init__()
        self.setFixedWidth(176)
        self.setStyleSheet("Sidebar { background: #242528; border: none; border-right: 1px solid #36373c; }")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(10, 10, 10, 10)
        lay.setSpacing(8)
        lay.addWidget(_caption("PROJECT"))
        box = QFrame()
        box.setObjectName("projectbox")
        bl = QVBoxLayout(box)
        bl.setContentsMargins(8, 6, 8, 6)
        bl.setSpacing(0)
        self.name = ElidedLabel("No project")
        self.name.setStyleSheet("font-weight: 700;")
        self.path = ElidedLabel("Create or open one below", mode=Qt.TextElideMode.ElideMiddle)
        self.path.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        bl.addWidget(self.name)
        bl.addWidget(self.path)
        lay.addWidget(box)
        row = QHBoxLayout()
        row.setSpacing(5)
        self.save_btn = None
        for text, sig in (("New", self.new_project), ("Open", self.open_project), ("Save", self.save_project)):
            b = QPushButton(text)
            b.setFixedHeight(26)
            b.setStyleSheet("padding: 0;")
            b.clicked.connect(sig)
            row.addWidget(b, 1)
            if text == "Save":
                self.save_btn = b
                b.setEnabled(False)
        lay.addLayout(row)
        lay.addWidget(hline())
        h = QHBoxLayout()
        h.addWidget(_caption("SHOTS"))
        h.addStretch()
        self.count = _caption("0")
        h.addWidget(self.count)
        lay.addLayout(h)
        self.shots = QListWidget()
        self.shots.currentTextChanged.connect(self.shot_selected)
        lay.addWidget(self.shots, 1)
        a = QPushButton("+ Add shot")
        a.setFixedHeight(28)
        a.clicked.connect(self.add_shot)
        o = QPushButton("Open shot folder")
        o.setProperty("kind", "ghost")
        o.setFixedHeight(28)
        o.clicked.connect(self.open_shot_folder)
        lay.addWidget(a)
        lay.addWidget(o)

    def set_project(self, proj):
        self.name.setText(proj.name)
        self.path.setText(str(proj.path))
        self.save_btn.setEnabled(True)
        self.count.setText(str(len(proj.shots)))
        self.shots.blockSignals(True)
        self.shots.clear()
        self.shots.addItems(proj.shots)
        self.shots.blockSignals(False)
