"""One card on the Projects screen, its 16:9 picture box, and the worker that makes the stills (card 4.5, 4.4)."""
from __future__ import annotations

import hashlib
import subprocess
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QRectF, Qt, QThread, Signal
from PySide6.QtGui import QImage, QPainter
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QVBoxLayout, QWidget

from .. import known_projects
from ..app import ElidedLabel, button
from ..known_projects import Card
from ..media import _POPEN_FLAGS, ffmpeg
from ..projects import Project, newest_version
from .. import settings
from .letterbox import fit_rect, paint_picture

CARD_H = 214
PIC_H = 128
STILL_CACHE: Optional[Path] = None      # tests set this; otherwise beside settings.json


def still_cache() -> Path:
    return STILL_CACHE or settings.SETTINGS_FILE.parent / "cache" / "project_stills"


class StillBox(QWidget):
    """Dark box (#0d0e10, radius 4); the picture sits in the middle at 16:9 (Lane C's letterbox helper)."""

    def __init__(self):
        super().__init__()
        self.setFixedHeight(PIC_H)
        self.image: Optional[QImage] = None

    def set_image(self, img: Optional[QImage]):
        self.image = img
        self.update()

    def picture_rect(self) -> QRectF:
        return fit_rect(QRectF(self.rect()))

    def paintEvent(self, _e):  # noqa: N802
        p = QPainter(self)
        p.setRenderHint(QPainter.RenderHint.SmoothPixmapTransform)
        img = self.image
        paint_picture(p, QRectF(self.rect()), lambda q, r: img is not None and not img.isNull() and q.drawImage(r, img))
        p.end()


class ProjectCard(QFrame):
    clicked = Signal(str)
    remove_requested = Signal(str)

    def __init__(self, card: Card):
        super().__init__()
        self.card = card
        self.setObjectName("projectcard")
        self.setFixedHeight(CARD_H)
        self.setProperty("missing", card.missing)
        self.setCursor(Qt.CursorShape.ArrowCursor if card.missing else Qt.CursorShape.PointingHandCursor)
        bg, edge = ("#1f2023", "#2d2e33") if card.missing else ("#242528", "#36373c")
        hover = "" if card.missing else "QFrame#projectcard:hover { border-color: #f0a62b; background: #2a2b30; }"
        self.setStyleSheet(f"QFrame#projectcard {{ background: {bg}; border: 1px solid {edge}; border-radius: 8px; }} {hover}"
                           "QFrame#projectcard QLabel { background: transparent; border: none; }")
        lay = QVBoxLayout(self)
        lay.setContentsMargins(8, 8, 8, 8)
        lay.setSpacing(6)
        self.still = StillBox()
        lay.addWidget(self.still)
        top = QHBoxLayout()
        top.setSpacing(6)
        self.name = ElidedLabel(card.name)
        self.name.setStyleSheet(f"font-size: 13px; font-weight: 700; color: {'#74777f' if card.missing else '#e4e5e8'};")
        top.addWidget(self.name, 1)
        self.tag = QLabel("other folder" if card.other_folder else "")
        self.tag.setStyleSheet("font-size: 10px; color: #a0a3ab; border: 1px solid #3c3d43; border-radius: 3px; padding: 0 5px;")
        self.tag.setVisible(card.other_folder)
        top.addWidget(self.tag)
        lay.addLayout(top)
        if card.missing:
            self.info = QLabel("Folder not found")
            self.info.setStyleSheet("color: #e0a050; font-size: 11px;")
        else:
            n = card.shots
            self.info = QLabel(f"{n} shot{'' if n == 1 else 's'} · last opened {known_projects.when_text(card.last_opened)}")
            self.info.setStyleSheet("color: #c8cad0; font-size: 11px;")
        lay.addWidget(self.info)
        self.path = ElidedLabel(str(card.path), mode=Qt.TextElideMode.ElideMiddle)
        self.path.setStyleSheet("color: #a0a3ab; font-size: 11px;")
        lay.addWidget(self.path)
        self.remove_btn = None
        if card.missing:
            self.remove_btn = button("Remove from list", "ghost", height=22)
            self.remove_btn.clicked.connect(lambda: self.remove_requested.emit(str(card.path)))
            lay.addWidget(self.remove_btn)
        lay.addStretch()

    def mouseReleaseEvent(self, e):  # noqa: N802
        if not self.card.missing and e.button() == Qt.MouseButton.LeftButton and self.rect().contains(e.position().toPoint()):
            self.clicked.emit(str(self.card.path))
        super().mouseReleaseEvent(e)


# --------------------------------------------------------------------------- the pictures
def plate_of(path: Path) -> Optional[Path]:
    """The newest plate of the project's first shot, or None."""
    try:
        proj = Project.open(path)
        for name in proj.shots[:1]:
            return newest_version(proj.shot(name).files("INPUT"))
    except OSError:
        pass
    return None


def still_for(plate: Path) -> Optional[QImage]:
    """One small frame of the plate, cached in the app's own cache folder (never in the project)."""
    st = plate.stat()
    key = hashlib.sha1(f"{plate}|{st.st_mtime_ns}|{st.st_size}".encode()).hexdigest()[:20]
    f = still_cache() / f"{key}.png"
    if f.exists():
        img = QImage(str(f))
        if not img.isNull():
            return img
    cmd = [ffmpeg(), "-v", "error", "-nostdin", "-i", str(plate), "-frames:v", "1", "-an",
           "-vf", "scale=320:-2:flags=bilinear", "-f", "image2pipe", "-vcodec", "png", "-"]
    out = subprocess.run(cmd, capture_output=True, timeout=60, **_POPEN_FLAGS)
    if out.returncode != 0 or not out.stdout:
        return None
    img = QImage.fromData(out.stdout, "PNG")
    if img.isNull():
        return None
    try:
        still_cache().mkdir(parents=True, exist_ok=True)
        f.write_bytes(out.stdout)
    except OSError:
        pass
    return img


class StillWorker(QThread):
    """Makes the stills one at a time, off the UI thread; the cards show their dark box until each arrives."""
    ready = Signal(str, object)

    def __init__(self, paths: list[Path]):
        super().__init__()
        self.paths = list(paths)

    def run(self):
        for path in self.paths:
            if self.isInterruptionRequested():
                return
            try:
                plate = plate_of(path)
                img = still_for(plate) if plate else None
            except Exception:  # noqa: BLE001  (a bad file means a dark box, nothing worse)
                img = None
            if img is not None:
                self.ready.emit(str(path), img)
