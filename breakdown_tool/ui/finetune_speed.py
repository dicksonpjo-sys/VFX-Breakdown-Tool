"""The Speed block at the top of Fine-tune (v0.5, D1-D5): what was found, how much of the PC, the two switches."""
from __future__ import annotations

import threading

from PySide6.QtCore import QObject, QTimer, Signal
from PySide6.QtWidgets import QCheckBox, QFrame, QHBoxLayout, QLabel, QSpinBox, QVBoxLayout

from .. import accel


class _Done(QObject):
    done = Signal()


def build_speed_block(dlg) -> QFrame:
    """Add the Speed block's widgets to dlg.widgets (so Save writes them) and return the frame to show."""
    st = dlg.st
    box = QFrame()
    box.setObjectName("speedBox")
    lay = QVBoxLayout(box)
    lay.setContentsMargins(0, 0, 0, 0)
    lay.setSpacing(6)
    line = QLabel()
    line.setObjectName("speedLine")
    lay.addWidget(line)

    share = QSpinBox()
    share.setRange(25, 100)
    share.setSingleStep(5)
    share.setSuffix(" %")
    share.setValue(int(getattr(st, "cpu_share", 65)))
    dlg.widgets["cpu_share"] = share
    row = QHBoxLayout()
    row.addWidget(QLabel("Use this much of the PC"))
    row.addWidget(share)
    row.addStretch()
    lay.addLayout(row)
    for name, text, default in (("fast_encoding", "Fast export encoding (GPU and fast ProRes)", True),
                                ("low_priority", "Render at low priority", True)):
        c = QCheckBox(text)
        c.setChecked(bool(getattr(st, name, default)))
        dlg.widgets[name] = c
        lay.addWidget(c)
    dlg.rows += ["Use this much of the PC", "Fast export encoding (GPU and fast ProRes)", "Render at low priority"]

    def refresh():
        used, n = accel.cores_used(share.value())
        found = accel.cached_probe()
        head = found.speed_line() if found else "Speed: checking..."
        line.setText(f"{head}, using {used} of {n} cores")

    share.valueChanged.connect(lambda _v: refresh())
    refresh()
    if accel.cached_probe() is None:          # the app-start probe has not finished: wait for it, never block the page
        sig = _Done(box)
        sig.done.connect(refresh)
        box._speed_sig = sig                  # keep alive
        threading.Thread(target=lambda: (accel.probe(), QTimer.singleShot(0, sig.done.emit)), daemon=True).start()
    return box
