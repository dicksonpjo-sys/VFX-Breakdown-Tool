"""The QUICK PREVIEW worker: Lane A's `make_preview` in a thread (the export uses `app.RenderWorker`)."""
from __future__ import annotations

import random
import traceback
from typing import Optional

from PySide6.QtCore import QThread, Signal

from ..matching import find_asset_frames
from ..preview_file import make_preview, preview_size
from ..project import Shot
from ..templates import build_plan, last_template_used


class PreviewWorker(QThread):
    progress = Signal(int, int, str)
    finished_ok = Signal(object)
    failed = Signal(str)

    def __init__(self, shot: Shot, seed: Optional[int], template: Optional[str], out_path: str, st):
        super().__init__()
        self.shot, self.template, self.out_path, self.st = shot, template, out_path, st
        self.seed = seed or random.randrange(1, 2**31)
        self.last_before = last_template_used()    # so a GENERATE right after can start from the same state
        self._cancel = False

    def cancel(self):
        self._cancel = True

    def run(self):
        try:
            for a in self.shot.assets:
                a.anchor_frame = None
            if getattr(self.st, "auto_match_asset_frame", True):
                self.progress.emit(0, 1, "Finding the plate frame of each asset")
                find_asset_frames(self.shot, self.progress.emit, cancel=lambda: self._cancel)
            plan = build_plan(self.shot, seed=self.seed, template=self.template, settings=self.st,
                              size=preview_size(self.shot.width, self.shot.height))
            res = make_preview(self.shot, plan, self.out_path, progress=self.progress.emit, cancel=lambda: self._cancel,
                                settings=self.st)
            self.finished_ok.emit(res)
        except Exception as e:  # noqa: BLE001
            self.failed.emit(f"{e}\n\n{traceback.format_exc()}")
