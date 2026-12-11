"""Today's (v0.4) whole-frame drawing maths, kept for good as the reference.

`--plain` uses these two functions. The faster versions in compositor.blend and effects.before_after must give
exactly the same pixels (checked by tests/test_same_picture.py). Do not "improve" this file.
"""
from __future__ import annotations

from typing import Optional

import numpy as np


def blend(a: np.ndarray, b: np.ndarray, mask: np.ndarray, line: Optional[np.ndarray] = None,
          line_color=(255, 255, 255), line_brightness: float = 0.85) -> np.ndarray:
    out = a.astype(np.float32) * (1.0 - mask) + b.astype(np.float32) * mask
    if line is not None:
        l = line[:, :, None] * float(line_brightness)
        color = np.array(line_color, dtype=np.float32).reshape(1, 1, 3)
        out = out * (1.0 - l) + color * l
    return np.clip(out, 0, 255).astype(np.uint8)


def before_after(plate: np.ndarray, comp: np.ndarray, pos: float, line_width_px: int, line_color,
                 line_brightness: float, glow_px: int) -> np.ndarray:
    H, W = plate.shape[:2]
    if pos <= 0.0:
        return comp
    x = int(round(pos * W))
    out = comp.copy()
    out[:, :x] = plate[:, :x]
    if line_width_px <= 0 and glow_px <= 0:
        return out
    k = max(1.0, H / 1080.0)
    dist = np.abs(np.arange(W, dtype=np.float32) + 0.5 - x)
    line = (dist <= line_width_px * k / 2.0).astype(np.float32)
    if glow_px > 0:
        line = np.maximum(line, np.clip(1.0 - dist / (glow_px * k), 0.0, 1.0) ** 2 * 0.5)
    l = (line * float(line_brightness))[None, :, None]
    color = np.array(line_color, np.float32).reshape(1, 1, 3)
    return np.clip(out.astype(np.float32) * (1.0 - l) + color * l, 0, 255).astype(np.uint8)
