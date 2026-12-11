"""The 16:9 picture rule (card 4.4)."""
import os
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import pytest
from PySide6.QtCore import QRectF
from breakdown_tool.ui import letterbox


@pytest.mark.parametrize("bw,bh", [(300, 32), (124, 58), (60, 26), (304, 171), (200, 400), (1366, 20)])
def test_fit_is_16_9_and_inside(bw, bh):
    w, h = letterbox.fit_size(bw, bh)
    assert w <= bw and h <= bh
    assert abs(w / h - 16 / 9) < 0.06 or min(w, h) < 20
    assert abs(w - h * 16 / 9) <= 1 + 1e-9 or abs(h - w * 9 / 16) <= 1
    assert (w == bw) or (h == bh)           # bars only on the spare side


def test_rect_is_centred():
    r = letterbox.fit_rect(QRectF(10, 20, 300, 32))
    assert r.height() == 32 and abs(r.center().x() - 160) < 0.6 and r.y() == 20
