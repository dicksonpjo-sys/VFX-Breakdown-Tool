"""2D layering, scaling and wipe masks. Pure numpy / OpenCV, no AI.

Vocabulary used across the program:
  * a 'layer' is one asset placed over the plate. In Phase 1 every asset is placed
    FULL-FRAME (the safe fallback from the brief). Phase 3 will add real placement.
  * the 'stack' is the plate plus the layers revealed so far. stack.compose(i) returns
    the picture for plate frame i with every revealed layer on top.
  * a 'wipe' blends picture A into picture B using a mask that sweeps across the
    frame. Masks are 2D only: vertical line, angled line, soft edge, horizontal line.
"""
from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Optional

import cv2
import numpy as np

from .media import MediaInfo, read_single_frame
from .project import Asset


# --------------------------------------------------------------------------- scaling

def fit_full_frame(img: np.ndarray, width: int, height: int, filter_name: str = "lanczos") -> np.ndarray:
    """Make an asset fill the output frame.

    Rule 5 from the brief: never downscale, only upscale.
      * Smaller than the frame -> scale UP so it covers the frame (Lanczos), then centre-crop.
      * Larger than the frame -> no scaling at all; centre-crop at 100%.
      * Aspect ratio differences are handled by covering and cropping, never by letterboxing,
        so there are never black bars in the breakdown.
    Works for 3-channel (RGB) and 4-channel (RGBA) images.
    """
    h, w = img.shape[:2]
    scale = max(width / w, height / h)
    if scale > 1.0:
        new_w, new_h = max(width, int(math.ceil(w * scale))), max(height, int(math.ceil(h * scale)))
        interp = cv2.INTER_CUBIC if filter_name == "cubic" else cv2.INTER_LANCZOS4
        img = cv2.resize(img, (new_w, new_h), interpolation=interp)
        h, w = img.shape[:2]
    # centre crop
    x0 = max(0, (w - width) // 2)
    y0 = max(0, (h - height) // 2)
    out = img[y0:y0 + height, x0:x0 + width]
    if out.shape[0] < height or out.shape[1] < width:
        # Only happens when the source is smaller on one axis and scale rounding bit us: pad with edge pixels.
        pad_h, pad_w = height - out.shape[0], width - out.shape[1]
        out = cv2.copyMakeBorder(out, 0, pad_h, 0, pad_w, cv2.BORDER_REPLICATE)
    return np.ascontiguousarray(out)


def over(bottom_rgb: np.ndarray, top_rgba: np.ndarray) -> np.ndarray:
    """Standard 'over' composite of an RGBA picture on an RGB picture (both same size)."""
    alpha = top_rgba[:, :, 3:4].astype(np.float32) / 255.0
    top = top_rgba[:, :, :3].astype(np.float32)
    out = top * alpha + bottom_rgb.astype(np.float32) * (1.0 - alpha)
    return out.astype(np.uint8)


# --------------------------------------------------------------------------- layers

@dataclass
class Layer:
    """One asset ready to draw at output size.

    For stills the frame is cached. For video assets we decode the needed frame on demand,
    using the asset's own frame index clamped to its length (short stock clips freeze on
    their last frame rather than disappearing).
    """
    asset: Asset
    width: int
    height: int
    filter_name: str = "lanczos"
    out_size: Optional[tuple] = None     # (w, h) smaller than width x height: the quick preview only
    _cache_index: int = -2
    _cache: Optional[np.ndarray] = None

    @property
    def has_alpha(self) -> bool:
        return self.asset.info.has_alpha

    def frame(self, plate_index: int) -> np.ndarray:
        """Asset picture for plate frame `plate_index`, already fitted to the output size.

        Phase 1 timing rule: asset frame = plate frame (clamped). Phase 3 may offset this.
        """
        info = self.asset.info
        idx = 0 if info.is_image else max(0, min(plate_index, info.frame_count - 1))
        if idx == self._cache_index and self._cache is not None:
            return self._cache
        raw = read_single_frame(info, idx, want_alpha=self.has_alpha)
        fitted = fit_full_frame(raw, self.width, self.height, self.filter_name)
        if self.out_size and tuple(self.out_size) != (self.width, self.height):
            fitted = cv2.resize(fitted, tuple(self.out_size), interpolation=cv2.INTER_AREA)
        self._cache_index, self._cache = idx, fitted
        return fitted

    def matte(self, plate_index: int) -> np.ndarray:
        """Black-and-white matte of this layer at the given plate frame (RGB, output size)."""
        return matte_of(self.frame(plate_index))


class Stack:
    """The plate plus the layers revealed so far. compose(i, plate_frame) gives the picture."""

    def __init__(self, width: int, height: int):
        self.width, self.height = width, height
        self.layers: list[Layer] = []

    def with_layer(self, layer: Layer) -> "Stack":
        s = Stack(self.width, self.height)
        s.layers = self.layers + [layer]
        return s

    def compose(self, plate_index: int, plate_frame: np.ndarray) -> np.ndarray:
        pic = plate_frame
        for layer in self.layers:
            top = layer.frame(plate_index)
            if layer.has_alpha:
                pic = over(pic, top)
            else:
                pic = top  # an opaque full-frame asset simply replaces what is below it
        return pic


# --------------------------------------------------------------------------- wipes

WIPE_STYLES = ["vertical", "horizontal", "angled", "soft_vertical", "soft_angled", "soft_horizontal", "grading"]

MOVE_WORDS = {"ltr": "Left \u2192 Right", "rtl": "Right \u2192 Left", "ttb": "Top \u2192 Bottom", "btt": "Bottom \u2192 Top"}


@dataclass
class WipeSpec:
    style: str              # one of WIPE_STYLES
    direction: int = 1      # +1 = left to right / top to bottom, -1 = the opposite
    angle_deg: float = 20.0 # for angled wipes
    softness: float = 0.0   # 0 = hard line, 0.25 = a quarter of the frame is feathered
    line: bool = True       # draw a thin bright line at the wipe edge (the classic look)
    line_width_px: int = 6
    line_brightness: float = 0.85
    line_color: tuple = (255, 255, 255)
    glow_px: int = 40            # soft glow either side of the edge line, in pixels at 1080p (0 = none)
    up_down: bool = False    # grading only: the field runs top to bottom instead of left to right
    movement: str = "none"   # none | slide | scale (the new layer moves while it is wiped in)

    @property
    def travel(self) -> str:
        """The way the wipe travels: ltr, rtl, ttb or btt."""
        vertical_axis = self.style in ("horizontal", "soft_horizontal") or (self.style == "grading" and self.up_down)
        if vertical_axis:
            return "ttb" if self.direction > 0 else "btt"
        return "ltr" if self.direction > 0 else "rtl"

    def label(self) -> str:
        """Plain words for render.log and the plan, e.g. 'hard edge, Left \u2192 Right + slide'."""
        shape = {"vertical": "hard edge", "horizontal": "hard edge", "angled": "angled",
                 "soft_vertical": "soft edge", "soft_horizontal": "soft edge", "soft_angled": "soft edge, angled",
                 "grading": "grading"}.get(self.style, self.style.replace("_", " "))
        extra = f" + {self.movement}" if self.movement in ("slide", "scale") else ""
        return f"{shape}, {MOVE_WORDS[self.travel]}{extra}"


def ease(t: float) -> float:
    """Smooth start and end (cubic ease in-out). t in 0..1."""
    t = max(0.0, min(1.0, t))
    return 3 * t * t - 2 * t * t * t


class WipeMaskBuilder:
    """Precomputes a 'progress field' once per wipe, so each frame's mask is one threshold op.

    The field P(x, y) is in 0..1: a pixel is revealed when progress >= P. For a vertical
    wipe P = x / width; for an angled wipe P is the projection onto the angled direction.
    """

    def __init__(self, spec: WipeSpec, width: int, height: int):
        self.spec = spec
        self.width, self.height = width, height
        ys, xs = np.mgrid[0:height, 0:width].astype(np.float32)
        if spec.style in ("vertical", "soft_vertical") or (spec.style == "grading" and not spec.up_down):
            p = xs / max(1, width - 1)
        elif spec.style in ("horizontal", "soft_horizontal") or spec.style == "grading":
            p = ys / max(1, height - 1)
        else:  # angled
            a = math.radians(spec.angle_deg)
            proj = xs * math.cos(a) + ys * math.sin(a)
            p = (proj - proj.min()) / max(1e-6, (proj.max() - proj.min()))
        if spec.direction < 0:
            p = 1.0 - p
        self.field = p
        self.softness = spec.softness if spec.style.startswith("soft") else max(spec.softness, 0.0)
        if spec.style == "grading":
            self.softness = max(spec.softness, 0.05)

    def mask(self, progress: float) -> np.ndarray:
        """Float mask HxWx1 in 0..1 for wipe progress 0..1 (1 = B fully revealed)."""
        s = self.softness
        if s <= 0.0:
            m = (self.field <= progress).astype(np.float32)
        else:
            # The feathered band travels from -s (fully hidden) to 1+s (fully revealed).
            edge = -s + progress * (1.0 + 2.0 * s)
            m = np.clip((edge - self.field) / s, 0.0, 1.0)
            m = m * m * (3.0 - 2.0 * m)  # smoothstep inside the band
        return m[:, :, None]

    def _extent(self) -> float:
        # the field spans 0..1 over the frame's extent along the wipe direction
        if self.spec.style in ("vertical", "soft_vertical"):
            return float(self.width)
        if self.spec.style in ("horizontal", "soft_horizontal"):
            return float(self.height)
        return float(max(self.width, self.height))

    def line_mask(self, progress: float) -> Optional[np.ndarray]:
        """Highlight at the leading edge of a hard wipe: a solid line plus a soft glow. HxW float 0..1, or None."""
        if progress >= 0.999 or not self.spec.line or self.softness > 0.0 or (self.spec.line_width_px <= 0 and self.spec.glow_px <= 0):
            return None
        if self.spec.style.startswith("soft"):
            return None
        scale = max(1.0, self.height / 1080.0)          # widths are given for a 1080p frame
        dist = np.abs(self.field - progress) * self._extent()   # distance from the edge in pixels
        line = (dist <= self.spec.line_width_px * scale / 2.0).astype(np.float32)
        if self.spec.glow_px > 0:
            g = self.spec.glow_px * scale
            glow = np.clip(1.0 - dist / g, 0.0, 1.0) ** 2 * 0.5
            line = np.maximum(line, glow)
        return line


def blend(a: np.ndarray, b: np.ndarray, mask: np.ndarray, line: Optional[np.ndarray] = None,
          line_color=(255, 255, 255), line_brightness: float = 0.85) -> np.ndarray:
    """out = a where mask is 0, b where mask is 1; optional coloured edge line on top.

    Exactly the same pixels as legacy_draw.blend, but the float maths is done only where the mask is between
    0 and 1 or the line is drawn; everywhere else whole rows / columns / pixels are copied."""
    m2 = mask[:, :, 0]
    full = m2 >= 1.0
    part = (m2 > 0.0) & ~full
    if line is not None:
        part |= line > 0.0
    out = _copy_sides(a, b, full)
    rows = np.flatnonzero(part.any(axis=1))
    if rows.size == 0:
        return out
    cols = np.flatnonzero(part.any(axis=0))
    r0, r1, c0, c1 = rows[0], rows[-1] + 1, cols[0], cols[-1] + 1
    H, W = m2.shape
    if (r1 - r0) * (c1 - c0) <= 0.4 * H * W:
        blocks = [(r0, r1, c0, c1)]
    else:   # a diagonal band: row blocks, each with its own column span
        blocks = []
        for r in range(r0, r1, 16):
            re = min(r + 16, r1)
            nz = np.flatnonzero(part[r:re].any(axis=0))
            if nz.size:
                blocks.append((r, re, nz[0], nz[-1] + 1))
    color = np.array(line_color, dtype=np.float32).reshape(1, 1, 3)
    for (ra, rb, ca, cb) in blocks:
        mk = mask[ra:rb, ca:cb]
        o = a[ra:rb, ca:cb].astype(np.float32) * (1.0 - mk) + b[ra:rb, ca:cb].astype(np.float32) * mk
        if line is not None:
            l = line[ra:rb, ca:cb, None] * float(line_brightness)
            o = o * (1.0 - l) + color * l
        out[ra:rb, ca:cb] = np.clip(o, 0, 255).astype(np.uint8)
    return out


def _copy_sides(a: np.ndarray, b: np.ndarray, full: np.ndarray) -> np.ndarray:
    """a where `full` is False, b where it is True, copying whole column / row runs when the pattern allows."""
    out = a.copy()
    if not full.any():
        return out
    if (full == full[:1]).all():          # same in every row (vertical edge): column runs
        for s, e in _runs(full[0]):
            out[:, s:e] = b[:, s:e]
    elif (full == full[:, :1]).all():     # same in every column (horizontal edge): row runs
        for s, e in _runs(full[:, 0]):
            out[s:e] = b[s:e]
    else:
        n = full.sum(axis=1)
        W = full.shape[1]
        idx = np.arange(W)
        pre = full[:, 0]
        if (full == np.where(pre[:, None], idx[None, :] < n[:, None], idx[None, :] >= (W - n)[:, None])).all():
            for i in np.flatnonzero(n):          # an angled edge: each row is one run, at its left or right end
                k = int(n[i])
                if pre[i]:
                    out[i, :k] = b[i, :k]
                else:
                    out[i, W - k:] = b[i, W - k:]
        else:
            np.copyto(out, b, where=full[:, :, None])
    return out


def _runs(flags: np.ndarray):
    edges = np.flatnonzero(np.diff(flags.astype(np.int8)))
    starts = [0] + [int(e) + 1 for e in edges]
    ends = [int(e) + 1 for e in edges] + [len(flags)]
    return [(s, e) for s, e in zip(starts, ends) if flags[s]]


def matte_of(pic_rgba_or_rgb: np.ndarray) -> np.ndarray:
    """Black-and-white matte view of a layer: its alpha if it has one, else its luminance.

    Used by template F to flash 'the matte' before the asset wipes in, a staple of
    compositing breakdowns.
    """
    if pic_rgba_or_rgb.shape[2] == 4:
        m = pic_rgba_or_rgb[:, :, 3]
    else:
        m = cv2.cvtColor(pic_rgba_or_rgb[:, :, :3], cv2.COLOR_RGB2GRAY)
    return np.repeat(m[:, :, None], 3, axis=2)


def hex_to_rgb(h: str) -> tuple:
    h = h.strip().lstrip("#")
    if len(h) != 6:
        return (255, 255, 255)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def dissolve(a: np.ndarray, b: np.ndarray, t: float) -> np.ndarray:
    t = ease(t)
    return cv2.addWeighted(a, 1.0 - t, b, t, 0.0)
