"""The three matching file panels: 1 Plate, 2 Assets, 3 Final comp. Same header, same row style, all accept drops."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtGui import QDragEnterEvent, QDropEvent
from PySide6.QtWidgets import (QFileDialog, QFrame, QHBoxLayout, QLabel, QMenu, QPushButton, QScrollArea, QVBoxLayout,
                               QWidget)

from ..app import THUMB_CACHE, ThumbWorker, cache_key, open_in_explorer, set_prop
from ..projects import ShotFolder, newest_version, version_of
from ..projects import move_name
from .file_rows import Row

KINDS = {"INPUT": (1, "Plate", "Drop the plate here"), "ASSETS": (2, "Assets", "Drop the assets here"),
         "OUTPUT": (3, "Final comp", "Drop the final comp here")}
MEDIA = "Media (*.mov *.mp4 *.mxf *.mkv *.png *.jpg *.jpeg *.tif *.tiff *.exr);;All files (*)"


class FilePanel(QFrame):
    changed = Signal()

    def __init__(self, kind: str):
        super().__init__()
        self.kind = kind
        self.single = kind != "ASSETS"
        num, title, self.empty_text = KINDS[kind]
        self.shot_folder: Optional[ShotFolder] = None
        self.rows: dict[str, Row] = {}
        self.chosen: Optional[Path] = None
        self._marker: Optional[QFrame] = None
        self.asset_buttons: list[QPushButton] = []
        self._drag_idx: Optional[int] = None
        self._workers: list[ThumbWorker] = []
        self.setObjectName("panel")
        self.setAcceptDrops(True)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(8)
        head = QHBoxLayout()
        head.setSpacing(8)
        chip = QLabel(str(num))
        chip.setFixedSize(20, 20)
        chip.setAlignment(Qt.AlignmentFlag.AlignCenter)
        chip.setStyleSheet("background: #f0a62b; color: #1a1205; font-weight: 700; font-size: 11px; border-radius: 6px;")
        t = QLabel(title)
        t.setStyleSheet("font-size: 13px; font-weight: 700;")
        head.addWidget(chip)
        head.addWidget(t)
        self.hint = QPushButton("wiped in one by one" if not self.single else "")
        self.hint.setFlat(True)
        self.hint.setStyleSheet("QPushButton { background: transparent; border: none; padding: 0; color: #a0a3ab; font-size: 11px; font-weight: 400; text-align: left; }")
        self.hint.clicked.connect(self._version_menu)
        head.addWidget(self.hint)
        head.addStretch()
        self.right: QWidget
        if self.single:
            self.right = QPushButton("Change…")
            self.right.setProperty("kind", "ghost")
            self.right.setFixedHeight(22)
            self.right.setStyleSheet("font-size: 11px; padding: 0 8px;")
            self.right.clicked.connect(self.pick_files)
        else:
            self.right = QLabel("empty")
        head.addWidget(self.right)
        lay.addLayout(head)

        self.empty = QLabel(self.empty_text + "\nor use " + ("Change…" if self.single else "Add files…"))
        self.empty.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty.setStyleSheet("color: #74777f; border: 1px dashed #4a4b52; border-radius: 6px;")
        self.empty.setMinimumHeight(46)
        self.list_box = QWidget()
        self.list_lay = QVBoxLayout(self.list_box)
        self.list_lay.setContentsMargins(0, 0, 0, 0)
        self.list_lay.setSpacing(4)
        if self.single:
            lay.addWidget(self.empty)
            lay.addWidget(self.list_box)
        else:
            sc = QScrollArea()
            sc.setWidgetResizable(True)
            sc.setFrameShape(QFrame.Shape.NoFrame)
            sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
            sc.setWidget(self.list_box)
            self.list_box.setObjectName("scrollInner")
            self.scroll = sc
            lay.addWidget(self.empty, 1)
            lay.addWidget(sc, 1)
            btns = QHBoxLayout()
            btns.setSpacing(6)
            for text, tip, fn in (("Add…", "Add files…", self.pick_files),
                                  ("A\u2013Z order", "Put the assets back in name order", self.reset_order),
                                  ("Open folder", "", lambda: self.shot_folder and open_in_explorer(self.shot_folder.folder(self.kind)))):
                b = QPushButton(text)
                b.setProperty("kind", "ghost")
                b.setFixedHeight(26)
                b.setStyleSheet("padding: 0 10px;")
                if tip:
                    b.setToolTip(tip)
                b.clicked.connect(fn)
                self.asset_buttons.append(b)
                btns.addWidget(b)
            btns.addStretch()
            lay.addLayout(btns)

    # ---- data
    def set_shot(self, sf: Optional[ShotFolder]):
        self.shot_folder = sf
        self.chosen = None
        self.refresh()

    def files(self) -> list[Path]:
        return self.shot_folder.files(self.kind) if self.shot_folder else []

    def selected_file(self) -> Optional[Path]:
        if not self.single:
            return None
        fs = self.files()
        if self.chosen in fs:
            return self.chosen
        return newest_version(fs) if fs else None

    def _version_of(self, f: Path) -> str:
        v = version_of(f)
        return f"v{v:03d}" if v else "file"

    def refresh(self):
        while self.list_lay.count():
            it = self.list_lay.takeAt(0)
            wd = it.widget()
            if wd:
                wd.hide()
                wd.setParent(None)
                wd.deleteLater()
        self.rows.clear()
        files = self.files()
        shown = [self.selected_file()] if self.single and files else files
        n = len(files)
        self.empty.setVisible(n == 0)
        if self.single:
            self.list_box.setVisible(n > 0)
            self.hint.setText(f"{n} file{'s' if n != 1 else ''} · {self._version_of(shown[0])} ▾" if n else "")
            self.hint.setEnabled(n > 1)
            self.hint.setCursor(Qt.CursorShape.PointingHandCursor if n > 1 else Qt.CursorShape.ArrowCursor)
        else:
            self.scroll.setVisible(n > 0)
            self.right.setText("empty" if n == 0 else f"{n} file" + ("s" if n > 1 else ""))
            self.right.setStyleSheet("font-size: 11px; border-radius: 10px; padding: 2px 8px; " +
                                     ("color: #4fc27a; background: #1f3328;" if n else "color: #a0a3ab; background: #2b2c30;"))
        todo: list[Path] = []
        for f in shown:
            row = Row(f)
            row.draggable = not self.single and n > 1       # drag to reorder: the list order is the reveal order
            if row.draggable:
                row.drag_moved.connect(lambda g, r=row: self._drag_moved(r, g))
                row.drag_done.connect(lambda r=row: self._drag_done(r))
            row.setToolTip("Drag to change the reveal order" if row.draggable else "")
            self.rows[str(f)] = row
            self.list_lay.addWidget(row)
            try:
                cached = THUMB_CACHE.get(cache_key(f))
            except OSError:
                cached = None
            if cached:
                row.set_media(*cached)
            else:
                todo.append(f)
        if not self.single:
            self.list_lay.addStretch(1)
        if todo:
            w = ThumbWorker(todo)
            w.ready.connect(self._on_thumb)
            w.finished.connect(lambda w=w: self._worker_done(w))
            self._workers.append(w)
            w.start()
        self.changed.emit()

    def _version_menu(self):
        fs = self.files()
        if len(fs) < 2:
            return
        m = QMenu(self)
        for f in sorted(fs, key=lambda p: p.name):
            a = m.addAction(f.name + (" (newest)" if f == newest_version(fs) else ""))
            a.triggered.connect(lambda _=False, f=f: self._choose(f))
        m.exec(self.hint.mapToGlobal(self.hint.rect().bottomLeft()))

    def _choose(self, f: Path):
        self.chosen = f
        self.refresh()

    def note_for(self, path: Path, text: str, highlight: bool = False, dim: bool = False):
        row = self.rows.get(str(path))
        if row:
            row.set_note(text, highlight, dim)

    def clear_notes(self):
        for r in self.rows.values():
            r._pv = False
            r.set_note("")

    def mark_preview(self, idx: int):
        """Outline the asset row at position `idx` (the stand-in's assets match by position); -1 = none."""
        for i, r in enumerate(self.rows.values()):
            r.set_preview(i == idx)

    def _on_thumb(self, path: str, img, info: str):
        row = self.rows.get(path)
        if row is not None:
            row.set_media(img, info)

    def _worker_done(self, w):
        if w in self._workers:
            self._workers.remove(w)
        w.deleteLater()

    def thumbs_running(self) -> bool:
        return any(w.isRunning() for w in self._workers)

    def stop_workers(self):
        for w in list(self._workers):
            w.requestInterruption()
            w.wait(5000)

    # ---- drops
    def reset_order(self):
        if self.shot_folder:
            self.shot_folder.reset_asset_order()
            self.refresh()

    # ---- drag to reorder (the rows report the mouse; see file_rows.Row)
    def insert_index(self, y_in_list: float) -> int:
        """Where a dragged row would land: the number of rows whose middle is above `y_in_list` (list_box coordinates)."""
        return sum(1 for r in self.rows.values() if r.geometry().center().y() < y_in_list)

    def _drag_moved(self, row: Row, g):
        y = self.list_box.mapFromGlobal(g).y()
        vp = self.scroll.viewport()
        top = vp.mapFromGlobal(g).y()
        bar = self.scroll.verticalScrollBar()
        if top < 20:                                   # near an edge: scroll the list
            bar.setValue(bar.value() - 14)
        elif top > vp.height() - 20:
            bar.setValue(bar.value() + 14)
        idx = self._drag_idx = self.insert_index(y)
        rows = list(self.rows.values())
        mark_y = (rows[idx].geometry().top() - 2) if idx < len(rows) else (rows[-1].geometry().bottom() + 1)
        if self._marker is None:
            self._marker = QFrame(self.list_box)
            self._marker.setFixedHeight(3)
            self._marker.setStyleSheet("background: #f0a62b; border-radius: 1px;")
        self._marker.setFixedWidth(self.list_box.width())
        self._marker.move(0, max(0, mark_y))
        self._marker.show()
        self._marker.raise_()
        row.set_dim(True)

    def _drag_done(self, row: Row):
        if self._marker is not None:
            self._marker.hide()
        row.set_dim(False)
        if not self.shot_folder or self._drag_idx is None:
            return
        names = [f.name for f in self.files()]
        new = move_name(names, row.path.name, self._drag_idx)
        self._drag_idx = None
        if new != names:
            self.shot_folder.set_asset_order(new)
            self.refresh()

    def dragEnterEvent(self, e: QDragEnterEvent):  # noqa: N802
        if e.mimeData().hasUrls() and self.shot_folder:
            e.acceptProposedAction()
            set_prop(self, "hover", True)

    def dragLeaveEvent(self, e):  # noqa: N802
        set_prop(self, "hover", False)

    def dropEvent(self, e: QDropEvent):  # noqa: N802
        self.dragLeaveEvent(e)
        self.add_paths([Path(u.toLocalFile()) for u in e.mimeData().urls() if u.isLocalFile()])

    def pick_files(self):
        if not self.shot_folder:
            return
        files, _ = QFileDialog.getOpenFileNames(self, f"Add to {KINDS[self.kind][1]}", "", MEDIA)
        self.add_paths([Path(f) for f in files])

    def add_paths(self, paths: list[Path]):
        if not self.shot_folder:
            return
        for p in paths:
            if p.is_dir():
                self.add_paths(sorted(p.iterdir()))
            elif p.is_file():
                self.shot_folder.add_file(self.kind, p)
        self.chosen = None
        self.refresh()
