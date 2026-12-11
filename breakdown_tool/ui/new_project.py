"""The New project box (card 4.5): project name, first shot, Cancel, Create."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QLineEdit, QVBoxLayout

from .. import known_projects
from ..app import button


class NewProjectDialog(QDialog):
    def __init__(self, root: Path, parent=None):
        super().__init__(parent)
        self.root = root
        self.setWindowTitle("New project")
        self.setModal(True)
        self.setFixedWidth(420)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(18, 16, 18, 14)
        lay.setSpacing(6)
        title = QLabel("New project")
        title.setStyleSheet("font-size: 14px; font-weight: 700;")
        lay.addWidget(title)
        lay.addSpacing(4)
        lay.addWidget(self._caption("Project name"))
        self.name = QLineEdit()
        lay.addWidget(self.name)
        lay.addWidget(self._caption("First shot"))
        self.shot = QLineEdit("SH010")
        lay.addWidget(self.shot)
        hint = QLabel("Saved in the projects folder. You can add more shots later.")
        hint.setStyleSheet("color: #a0a3ab; font-size: 11px;")
        hint.setWordWrap(True)
        lay.addWidget(hint)
        self.error = QLabel("")
        self.error.setStyleSheet("color: #e5564f;")
        self.error.setWordWrap(True)
        lay.addWidget(self.error)
        row = QHBoxLayout()
        row.addStretch()
        self.cancel = button("Cancel", "ghost")
        self.create = button("Create", "primary")
        self.cancel.clicked.connect(self.reject)
        self.create.clicked.connect(self.try_create)
        row.addWidget(self.cancel)
        row.addWidget(self.create)
        lay.addLayout(row)
        self.name.returnPressed.connect(self.try_create)
        self.shot.returnPressed.connect(self.try_create)
        self.name.setFocus()

    @staticmethod
    def _caption(text: str) -> QLabel:
        lb = QLabel(text)
        lb.setStyleSheet("color: #a0a3ab; font-size: 11px;")
        return lb

    def try_create(self):
        """Close with OK only when both names are good; otherwise say why, in the box."""
        msg = known_projects.check_names(self.name.text(), self.shot.text(), self.root)
        self.error.setText(msg or "")
        if not msg:
            self.accept()

    def values(self) -> tuple[str, str]:
        return self.name.text().strip(), self.shot.text().strip()
