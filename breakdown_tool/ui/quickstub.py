"""STUB (checkpoint 2, until Lane A's preview_file.py is merged): stands in for QUICK PREVIEW.

It only pretends to work: a short progress run, then a one-second test clip so "Play preview file" has
something to open. It never touches the real renderer. Replace with Lane A's preview when merged.
"""
from __future__ import annotations

import subprocess
import time
from pathlib import Path

from PySide6.QtCore import QThread, Signal

from ..media import _POPEN_FLAGS, ffmpeg


class QuickPreviewStub(QThread):
    progress = Signal(int, int, str)
    finished_ok = Signal(str)
    failed = Signal(str)

    def __init__(self, out_path: str):
        super().__init__()
        self.out_path = out_path
        self._cancel = False

    def cancel(self):
        self._cancel = True

    def run(self):
        try:
            for i in range(10):
                if self._cancel:
                    self.failed.emit("Cancelled")
                    return
                self.progress.emit(i * 10, 100, "STUB: quick preview is not built yet")
                time.sleep(0.12)
            cmd = [ffmpeg(), "-y", "-v", "error", "-nostdin", "-f", "lavfi", "-i", "testsrc=size=480x270:rate=24",
                   "-t", "1", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "30", self.out_path]
            r = subprocess.run(cmd, capture_output=True, timeout=60, **_POPEN_FLAGS)
            if r.returncode != 0 or not Path(self.out_path).exists():
                self.failed.emit("Stub preview could not be written: " + r.stderr.decode(errors="replace")[-200:])
                return
            self.progress.emit(100, 100, "")
            self.finished_ok.emit(self.out_path)
        except Exception as e:  # noqa: BLE001
            self.failed.emit(str(e))
