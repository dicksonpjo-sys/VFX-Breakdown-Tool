"""Small picture effects used by the plan and the renderer (all 2D, all in the breakdown part only).

  stage_name       : the plain name shown on the label bar for an asset
  draw_label       : the optional label bar, bottom left
  diff_picture     : the 'difference flash' picture (after where it differs from before, black elsewhere)
  changed_percent  : how much of the picture an asset changes (used by 'Skip tiny assets')
  divider_position : where the before | after divider is at a point of the ending
  before_after     : one frame of the before | after ending
  apply_movement   : slide / scale for a layer that is being wiped in
"""
from __future__ import annotations

import re

import cv2
import numpy as np

from .compositor import ease

# ---------------------------------------------------------------------------- names and label bar


def stage_name(asset_name: str) -> str:
    """'sky_matte_v003' -> 'sky_matte' (file name without extension and without a trailing _v###)."""
    return re.sub(r"_v\d+$", "", asset_name)


def draw_label(pic: np.ndarray, text: str, height: int | None = None) -> np.ndarray:
    """Return a copy of `pic` with the label bar drawn bottom left.

    Bar height 3.5 % of the frame height, margin 3 % from the left and bottom, black at 75 %, small rounded
    corners, text Hershey Duplex in white at 90 %, cap height about 45 % of the bar. The bar fits the text.
    """
    H, W = pic.shape[:2]
    height = height or H
    bar_h = max(10, int(round(0.035 * height)))
    margin = int(round(0.03 * height))
    k = height / 1080.0
    pad = max(4, int(round(12 * k)))
    radius = max(1, int(round(4 * k)))
    font = cv2.FONT_HERSHEY_DUPLEX
    thick = max(1, int(round(k)))
    cap = cv2.getTextSize("H", font, 1.0, thick)[0][1]
    scale = 0.45 * bar_h / max(1, cap)
    (tw, _), _ = cv2.getTextSize(text, font, scale, thick)
    bar_w = min(W - margin, tw + 2 * pad)
    x0, y1 = margin, H - margin
    y0 = y1 - bar_h
    if y0 < 0 or x0 + bar_w > W:
        return pic
    out = pic.copy()
    region = out[y0:y1, x0:x0 + bar_w].astype(np.float32)
    # rounded-rectangle opacity mask
    m = np.zeros((bar_h, bar_w), np.uint8)
    cv2.rectangle(m, (radius, 0), (bar_w - 1 - radius, bar_h - 1), 255, -1)
    cv2.rectangle(m, (0, radius), (bar_w - 1, bar_h - 1 - radius), 255, -1)
    for cx, cy in ((radius, radius), (bar_w - 1 - radius, radius), (radius, bar_h - 1 - radius),
                   (bar_w - 1 - radius, bar_h - 1 - radius)):
        cv2.circle(m, (cx, cy), radius, 255, -1)
    a = (m.astype(np.float32) / 255.0 * 0.75)[:, :, None]
    region = region * (1.0 - a)
    # text, anti-aliased, white at 90 %
    t = np.zeros((bar_h, bar_w), np.uint8)
    ty = (bar_h + int(cap * scale)) // 2
    cv2.putText(t, text, (pad, ty), font, scale, 255, thick, cv2.LINE_AA)
    ta = (t.astype(np.float32) / 255.0 * 0.9)[:, :, None]
    region = region * (1.0 - ta) + 255.0 * ta
    out[y0:y1, x0:x0 + bar_w] = np.clip(region, 0, 255).astype(np.uint8)
    return out


# ---------------------------------------------------------------------------- difference

CHANGE_THRESHOLD = 6   # of 255: largest channel difference that counts as 'changed'


def _changed_mask(before: np.ndarray, after: np.ndarray) -> np.ndarray:
    a = cv2.blur(before, (3, 3)).astype(np.int16)
    b = cv2.blur(after, (3, 3)).astype(np.int16)
    return np.abs(a - b).max(axis=2) > CHANGE_THRESHOLD


def changed_percent(before: np.ndarray, after: np.ndarray) -> float:
    """Share (0..100) of pixels whose largest channel difference is above 6/255 after a 3x3 blur."""
    return float(100.0 * _changed_mask(before, after).mean())


def diff_picture(before: np.ndarray, after: np.ndarray) -> np.ndarray:
    """The 'after' picture where it differs from 'before', black everywhere else."""
    m = _changed_mask(before, after)
    out = np.zeros_like(after)
    out[m] = after[m]
    return out


# ---------------------------------------------------------------------------- before | after ending

# (share of the ending's length, divider position as a share of the width from the left)
DIVIDER_PATH = [(0.00, 0.50), (0.08, 0.50), (0.30, 0.88), (0.60, 0.12), (0.78, 0.50), (0.92, 0.00), (1.00, 0.00)]


def divider_position(t: float) -> float:
    """Eased (smoothstep) position of the divider at t = 0..1 of the ending."""
    t = max(0.0, min(1.0, t))
    for (t0, p0), (t1, p1) in zip(DIVIDER_PATH, DIVIDER_PATH[1:]):
        if t <= t1:
            if t1 <= t0:
                return p1
            return p0 + (p1 - p0) * ease((t - t0) / (t1 - t0))
    return DIVIDER_PATH[-1][1]


def before_after(plate: np.ndarray, comp: np.ndarray, pos: float, line_width_px: int, line_color,
                 line_brightness: float, glow_px: int) -> np.ndarray:
    """Plate left of the divider, comp right of it, neither dimmed; the edge line sits on the divider.
    At pos 0 the comp fills the frame and there is no line."""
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
    # same maths as legacy_draw.before_after, only on the columns where the line is not zero
    cols = np.flatnonzero(l[0, :, 0] > 0.0)
    if cols.size == 0:
        return out
    c0, c1 = cols[0], cols[-1] + 1
    color = np.array(line_color, np.float32).reshape(1, 1, 3)
    ls = l[:, c0:c1]
    out[:, c0:c1] = np.clip(out[:, c0:c1].astype(np.float32) * (1.0 - ls) + color * ls, 0, 255).astype(np.uint8)
    return out


# ---------------------------------------------------------------------------- movement

SLIDE_SHARE = 0.15     # the new layer starts this share of the frame away
SCALE_FROM = 0.60      # the new layer starts at this size


def apply_movement(pic: np.ndarray, e: float, movement: str, travel: str):
    """Move the layer being wiped in. e = 0..1 wipe progress. Returns (picture, alpha or None).
    alpha (HxWx1 float) is 0 where the moved picture does not cover the frame. Identity at e = 1."""
    if movement not in ("slide", "scale") or e >= 0.9999:
        return pic, None
    H, W = pic.shape[:2]
    if movement == "slide":
        dx = dy = 0.0
        d = (1.0 - e) * SLIDE_SHARE
        if travel == "ltr":
            dx = -d * W
        elif travel == "rtl":
            dx = d * W
        elif travel == "ttb":
            dy = -d * H
        else:
            dy = d * H
        M = np.array([[1, 0, dx], [0, 1, dy]], np.float32)
    else:
        s = SCALE_FROM + (1.0 - SCALE_FROM) * e
        M = np.array([[s, 0, (1 - s) * W / 2.0], [0, s, (1 - s) * H / 2.0]], np.float32)
    moved = cv2.warpAffine(pic, M, (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    alpha = cv2.warpAffine(np.ones((H, W), np.float32), M, (W, H), flags=cv2.INTER_LINEAR,
                           borderMode=cv2.BORDER_CONSTANT, borderValue=0)
    return moved, alpha[:, :, None]
