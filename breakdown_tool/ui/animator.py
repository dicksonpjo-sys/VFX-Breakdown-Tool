"""One 30 fps timer for the whole window (card 4.2). Things that move register with it; it runs only while one of them
wants to move and the window is showing, so a minimised window or a window with nothing playing costs nothing."""
from __future__ import annotations

import time
import weakref

from PySide6.QtCore import QObject, QTimer

INTERVAL_MS = 33


class Animator(QObject):
    """A client has `wants_motion() -> bool` and `advance(dt_seconds)`. Both are called only while the timer runs."""

    def __init__(self, parent=None, clock=time.monotonic):
        super().__init__(parent)
        self.clients: "weakref.WeakSet" = weakref.WeakSet()
        self.paused = False
        self._clock = clock
        self._last = None
        self.timer = QTimer(self)
        self.timer.setInterval(INTERVAL_MS)
        self.timer.timeout.connect(self._tick)

    def register(self, client):
        self.clients.add(client)

    def wake(self):
        """Something started to want motion: start the timer if it is not running."""
        if not self.paused and not self.timer.isActive():
            self._last = self._clock()
            self.timer.start()

    def set_paused(self, paused: bool):
        self.paused = paused
        if paused:
            self.timer.stop()
        else:
            self.wake()

    def _tick(self):
        now = self._clock()
        dt = min(0.25, now - (self._last or now))
        self._last = now
        self.step(dt)

    def step(self, dt: float):
        """One tick with a given time step (tests call this with a fake clock)."""
        busy = False
        for c in list(self.clients):
            if c.wants_motion():
                c.advance(dt)
                busy = True
        if not busy:
            self.timer.stop()
