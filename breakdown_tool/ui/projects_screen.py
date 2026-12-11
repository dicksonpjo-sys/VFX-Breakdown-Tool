"""The Projects screen (card 4.5): welcome and project list in one. Every start opens on it.

Nothing here deletes, moves or renames a file. "Remove from list" only edits known_projects.json.
"""
from __future__ import annotations

from pathlib import Path
from typing import Callable

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QFileDialog, QFrame, QGridLayout, QHBoxLayout, QLabel, QMessageBox, QPushButton,
                               QScrollArea, QStackedLayout, QVBoxLayout, QWidget)

from .. import __version__, known_projects
from ..app import button
from ..projects import Project
from .new_project import NewProjectDialog
from .project_card import ProjectCard, StillWorker

CARD_MIN_W, GAP = 214, 12


class NewCard(QPushButton):
    def __init__(self, size=(0, 214)):
        super().__init__()
        self.setFixedHeight(size[1])
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setObjectName("newcard")
        self.setStyleSheet("QPushButton#newcard { background: #26231d; border: 1px dashed #f0a62b; border-radius: 8px; }"
                           "QPushButton#newcard:hover { background: #2e2a22; }")
        lay = QVBoxLayout(self)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(8)
        plus = QLabel("+")
        plus.setFixedSize(44, 44)
        plus.setAlignment(Qt.AlignmentFlag.AlignCenter)
        plus.setStyleSheet("background: #f0a62b; color: #1a1205; font-size: 26px; font-weight: 700; border-radius: 22px;")
        title = QLabel("New project")
        title.setStyleSheet("font-size: 13px; font-weight: 700; background: transparent;")
        sub = QLabel("Name it, then drop in the plate, assets and final comp")
        sub.setWordWrap(True)
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub.setStyleSheet("color: #a0a3ab; font-size: 11px; background: transparent; padding: 0 12px;")
        for w in (plus, title, sub):
            w.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents)
            lay.addWidget(w, 0, Qt.AlignmentFlag.AlignHCenter)


class ProjectsScreen(QWidget):
    project_chosen = Signal(str)       # a project folder to open (the window loads it and notes the time)

    def __init__(self, root_fn: Callable[[], Path]):
        super().__init__()
        self.root_fn = root_fn
        self.cards: list[ProjectCard] = []
        self.items: list[QWidget] = []
        self.worker = None
        self._retired: list = []        # interrupted workers kept alive until they really finish
        self._cols = 0
        self.pick_folder = self._ask_folder          # tests replace this
        self.new_box_factory = NewProjectDialog      # tests replace this

        outer = QVBoxLayout(self)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        self.pages = QStackedLayout()
        outer.addLayout(self.pages, 1)
        self.pages.addWidget(self._list_page())
        self.pages.addWidget(self._first_start_page())
        foot = QFrame()
        foot.setFixedHeight(20)
        foot.setStyleSheet("QFrame { background: #161719; border: none; }")
        fl = QHBoxLayout(foot)
        fl.setContentsMargins(14, 0, 14, 0)
        self.footer_path = QLabel()
        self.footer_path.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        ver = QLabel(f"v{__version__}")
        ver.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        fl.addWidget(self.footer_path)
        fl.addStretch()
        fl.addWidget(ver)
        outer.addWidget(foot)

    # -- pages
    def _list_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setContentsMargins(24, 18, 24, 12)
        lay.setSpacing(14)
        head = QHBoxLayout()
        t = QLabel("Your projects")
        t.setStyleSheet("font-size: 13px; font-weight: 700;")
        self.count = QLabel()
        self.count.setStyleSheet("color: #a0a3ab; font-size: 11px;")
        head.addWidget(t)
        head.addWidget(self.count)
        head.addStretch()
        self.open_other = button("Open a project from another folder…", "ghost")
        self.open_other.clicked.connect(self.open_other_folder)
        head.addWidget(self.open_other)
        lay.addLayout(head)
        self.scroll = QScrollArea()
        self.scroll.setWidgetResizable(True)
        self.scroll.setFrameShape(QFrame.Shape.NoFrame)
        self.scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        self.scroll.setStyleSheet("QScrollArea { background: transparent; } QScrollArea > QWidget > QWidget { background: transparent; }")
        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(GAP)
        self.grid.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.scroll.setWidget(self.grid_host)
        lay.addWidget(self.scroll, 1)
        note = QLabel("New projects go in the tool's projects folder. Projects you open from elsewhere are remembered here; "
                      "nothing is ever deleted from this screen.")
        note.setStyleSheet("color: #a0a3ab; font-size: 11px;")
        lay.addWidget(note)
        return page

    def _first_start_page(self) -> QWidget:
        page = QWidget()
        lay = QVBoxLayout(page)
        lay.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lay.setSpacing(14)
        h = QLabel("Welcome. Your projects will show here.")
        h.setStyleSheet("font-size: 13px; font-weight: 700;")
        sub = QLabel("Start one: name it, then drop in a plate, your assets and the final comp. "
                     "Every choice already shows a moving picture, so you can look around first.")
        sub.setWordWrap(True)
        sub.setFixedWidth(460)
        sub.setAlignment(Qt.AlignmentFlag.AlignCenter)
        sub.setStyleSheet("color: #a0a3ab;")
        self.first_new = NewCard((0, 150))
        self.first_new.setFixedWidth(260)
        self.first_new.clicked.connect(self.new_project_box)
        self.first_open = button("Open a project from another folder…", "ghost")
        self.first_open.clicked.connect(self.open_other_folder)
        for w in (h, sub, self.first_new, self.first_open):
            lay.addWidget(w, 0, Qt.AlignmentFlag.AlignHCenter)
        return page

    # -- the list
    def refresh(self):
        root = self.root_fn()
        self.footer_path.setText(f"Projects folder: {root}")
        items = known_projects.cards(root)
        self._retire_worker()
        for c in self.cards:
            c.deleteLater()
        self.cards = []
        while self.grid.count():
            it = self.grid.takeAt(0)
            if it.widget():
                it.widget().setParent(None)
        self.new_card = NewCard()
        self.new_card.clicked.connect(self.new_project_box)
        self.items = [self.new_card]
        for c in items:
            pc = ProjectCard(c)
            pc.clicked.connect(self.project_chosen)
            pc.remove_requested.connect(self._remove)
            self.cards.append(pc)
            self.items.append(pc)
        n = len(items)
        self.count.setText(f"{n} project{'' if n == 1 else 's'} · last opened first · click one to open it")
        self.pages.setCurrentIndex(0 if items else 1)
        self._cols = 0
        self._layout_grid()
        paths = [c.path for c in items if not c.missing]
        w = self.worker = StillWorker(paths)
        w.ready.connect(self._still_ready)
        w.start()

    def _layout_grid(self):
        avail = self.scroll.viewport().width() or max(1, self.width() - 48)
        cols = max(1, (avail + GAP) // (CARD_MIN_W + GAP + 6))
        if cols == self._cols and self.grid.count() == len(self.items):
            return
        self._cols = cols
        while self.grid.count():
            self.grid.takeAt(0)
        for i, w in enumerate(self.items):
            self.grid.addWidget(w, i // cols, i % cols)
        for c in range(cols):
            self.grid.setColumnStretch(c, 1)
        self.grid.setColumnStretch(cols, 0)

    def resizeEvent(self, e):  # noqa: N802
        super().resizeEvent(e)
        if self.items:
            self._layout_grid()

    def _still_ready(self, path: str, img):
        for c in self.cards:
            if str(c.card.path) == path:
                c.still.set_image(img)

    def _retire_worker(self):
        """Ask the running still worker to stop, but keep a reference until it has finished: a QThread that is
        garbage-collected while running aborts the program."""
        w, self.worker = self.worker, None
        if w is None:
            return
        w.requestInterruption()
        w.ready.disconnect()
        if w.isRunning():
            self._retired.append(w)
            w.finished.connect(lambda w=w: self._retired.remove(w) if w in self._retired else None)

    def stop(self):
        """Closing the tool or leaving the screen for good: stop every worker and wait for it."""
        self._retire_worker()
        for w in list(self._retired):
            w.wait(15000)
        self._retired = [w for w in self._retired if w.isRunning()]

    # -- actions
    def _remove(self, path: str):
        known_projects.remove(Path(path))
        self.refresh()

    def new_project_box(self):
        root = self.root_fn()
        dlg = self.new_box_factory(root, self)
        if not dlg.exec():
            return
        name, shot = dlg.values()
        proj = Project.create(root, name)
        proj.add_shot(shot)
        self.project_chosen.emit(str(proj.path))

    def _ask_folder(self) -> str:
        return QFileDialog.getExistingDirectory(self, "Open a project from another folder", str(self.root_fn()))

    def open_other_folder(self):
        d = self.pick_folder()
        if not d:
            return
        if not known_projects.is_project(Path(d)):
            QMessageBox.information(self, "Not a project", known_projects.NOT_A_PROJECT)
            return
        self.project_chosen.emit(d)
