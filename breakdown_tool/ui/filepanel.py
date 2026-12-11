"""The three matching file panels: 1 Plate, 2 Assets, 3 Final comp. Same header, same row style, all accept drops."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import QPointF, Qt, Signal
from PySide6.QtGui import QColor, QDragEnterEvent, QDropEvent, QImage, QPainter, QPainterPath, QPixmap
from PySide6.QtWidgets import (QFileDialog, QFrame, QHBoxLayout, QLabel, QMenu, QPushButton, QScrollArea, QVBoxLayout,
                               QWidget)

from ..app import THUMB_CACHE, ElidedLabel, ThumbWorker, cache_key, human_size, open_in_explorer, set_prop
from ..projects import ShotFolder, newest_version, version_of

TW, TH = 56, 32
KINDS = {"INPUT": (1, "Plate", "Drop the plate here"), "ASSETS": (2, "Assets", "Drop the assets here"),
         "OUTPUT": (3, "Final comp", "Drop the final comp here")}
MEDIA = "Media (*.mov *.mp4 *.mxf *.mkv *.png *.jpg *.jpeg *.tif *.tiff *.exr);;All files (*)"


def small_thumb(img: Optional[QImage]) -> QPixmap:
    dpr = 2
    pm = QPixmap(TW * dpr, TH * dpr)
    pm.setDevicePixelRatio(dpr)
    pm.fill(Qt.GlobalColor.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
    clip = QPainterPath()
    clip.addRoundedRect(0, 0, TW, TH, 4, 4)
    p.setClipPath(clip)
    p.fillRect(0, 0, TW, TH, QColor("#0f1012"))
    if img is not None and not img.isNull():
        s = img.scaled(TW * dpr, TH * dpr, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        s.setDevicePixelRatio(dpr)
        p.drawImage(QPointF((TW - s.width() / dpr) / 2, (TH - s.height() / dpr) / 2), s)
    p.end()
    return pm


class Row(QFrame):
    """56x32 picture, name, info line, optional amber note."""

    def __init__(self, path: Path):
        super().__init__()
        self.path = path
        self.setObjectName("row2")
        lay = QHBoxLayout(self)
        lay.setContentsMargins(6, 6, 6, 6)
        lay.setSpacing(8)
        self.thumb = QLabel()
        self.thumb.setFixedSize(TW, TH)
        self.thumb.setPixmap(small_thumb(None))
        lay.addWidget(self.thumb, 0, Qt.AlignmentFlag.AlignVCenter)
        col = QVBoxLayout()
        col.setSpacing(1)
        col.setContentsMargins(0, 0, 0, 0)
        self.name = ElidedLabel(path.name)
        self.name.setStyleSheet("font-weight: 600;")
        self.name.setToolTip(str(path))
        try:
            fb = human_size(path.stat().st_size)
        except OSError:
            fb = ""
        self.info = ElidedLabel(fb)
        self.info.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        self.note = ElidedLabel("")
        self.note.setStyleSheet("font-size: 11px; color: #f0a62b;")
        self.note.hide()
        col.addWidget(self.name)
        col.addWidget(self.info)
        col.addWidget(self.note)
        lay.addLayout(col, 1)
        self.setMinimumHeight(46)

    def set_media(self, img, info: str):
        self.thumb.setPixmap(small_thumb(img))
        if info:
            self.info.setText(info)
            self.info.setToolTip(f"{self.path}\n{info}")

    def set_note(self, text: str, highlight: bool = False, dim: bool = False):
        self.note.setText(text)
        self.note.setVisible(bool(text))
        self.setProperty("on", highlight)
        self.set_dim(dim)
        set_prop(self, "on", highlight)

    def set_preview(self, on: bool):
        """The asset being wiped in the small preview: amber outline and a note, unless the row has its own note."""
        if on and not self.note.text():
            self._pv = True
            self.note.setText("In the preview now")
            self.note.show()
            set_prop(self, "on", True)
        elif not on and getattr(self, "_pv", False):
            self._pv = False
            self.note.setText("")
            self.note.hide()
            set_prop(self, "on", False)

    def set_dim(self, dim: bool):
        from PySide6.QtWidgets import QGraphicsOpacityEffect
        if dim and self.graphicsEffect() is None:
            ef = QGraphicsOpacityEffect(self)
            ef.setOpacity(0.55)
            self.setGraphicsEffect(ef)
        elif not dim:
            self.setGraphicsEffect(None)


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
            btns.setSpacing(8)
            for text, fn in (("Add files…", self.pick_files), ("Open folder", lambda: self.shot_folder and open_in_explorer(self.shot_folder.folder(self.kind)))):
                b = QPushButton(text)
                b.setProperty("kind", "ghost")
                b.setFixedHeight(26)
                b.clicked.connect(fn)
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
