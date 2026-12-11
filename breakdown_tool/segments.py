"""Draws every segment of a Plan into frames. Shared by the export (render.py) and the quick preview.

Everything here belongs to the breakdown part. The final comp that follows is never drawn here: the export
copies it untouched. When the plan has `out_size` (quick preview) the plate and comp frames are shrunk to it.
"""
from __future__ import annotations

from typing import Callable, Optional

import cv2
import numpy as np

from . import legacy_draw
from .compositor import WipeMaskBuilder, blend, ease
from .effects import apply_movement, before_after, diff_picture, divider_position, draw_label
from .media import FrameReader, read_single_frame
from .project import Shot
from .templates import BeforeAfter, CompPlay, DiffFlash, Hold, MatteFlash, MorphToComp, Plan, Play, Wipe

ProgressFn = Callable[[int, int, str], None]


class _Pictures:
    """Plate and comp frames at the drawing size, with a one-frame cache for each."""

    def __init__(self, shot: Shot, size: tuple):
        self.shot, self.size = shot, size
        self.native = tuple(size) == (shot.width, shot.height)
        self._p = (-1, None)
        self._c = (-1, None)

    def fit(self, frame: np.ndarray) -> np.ndarray:
        if self.native or (frame.shape[1], frame.shape[0]) == tuple(self.size):
            return frame
        return cv2.resize(frame, self.size, interpolation=cv2.INTER_AREA)

    def reader(self, info, start: int, count: int, reverse: bool = False) -> FrameReader:
        """Plate / comp frames: for the quick preview FFmpeg hands them over already at the small size."""
        return FrameReader(info, start=start, count=count, reverse=reverse, size=None if self.native else self.size)

    def plate(self, index: int) -> np.ndarray:
        index = max(0, min(index, self.shot.plate.frame_count - 1))
        if index != self._p[0]:
            self._p = (index, self.fit(read_single_frame(self.shot.plate, index, size=None if self.native else self.size)))
        return self._p[1]

    def comp(self, index: int) -> np.ndarray:
        index = max(0, min(index, self.shot.comp.frame_count - 1))
        if index != self._c[0]:
            self._c = (index, self.fit(read_single_frame(self.shot.comp, index, size=None if self.native else self.size)))
        return self._c[1]


def write_segments(shot: Shot, plan: Plan, write: Callable[[np.ndarray], None], progress: ProgressFn,
                   total: int, cancel: Optional[Callable[[], bool]] = None,
                   frames: Optional[tuple] = None, plain: bool = False) -> int:
    """Draw the plan's segments and hand every frame to `write`. Returns the number of frames written.

    frames=(f0, f1) draws only breakdown frames f0 .. f1-1 (a chunk; the frames are identical to the same
    frames of a full run). plain=True uses today's whole-frame drawing maths (the reference path)."""
    W, H = plan.out_size or (shot.width, shot.height)
    pics = _Pictures(shot, (W, H))
    state = {"done": 0}
    name = shot.name
    blend_fn = legacy_draw.blend if plain else blend
    ba_fn = legacy_draw.before_after if plain else before_after
    f0, f1 = frames if frames else (0, plan.total_frames)

    def check_cancel():
        if cancel and cancel():
            raise RuntimeError("Cancelled by user.")

    def emit(frame: np.ndarray, seg):
        if plan.label_bar:
            text = f"{name}  |  {seg.label}" if name and seg.label else (seg.label or name)
            if text:
                frame = draw_label(frame, text, H)
        write(frame)
        state["done"] += 1

    def tick(seg, i=0, every=6):
        if i % every == 0:
            progress(state["done"], total, seg.describe())

    g = 0
    for seg in plan.segments:
        lo, hi = max(f0 - g, 0), min(f1 - g, seg.frames)    # the part of this segment inside the chunk
        g += seg.frames
        if hi <= lo:
            continue
        check_cancel()
        progress(state["done"], total, seg.describe())
        if isinstance(seg, Play):
            _play(shot, seg, pics, emit, tick, check_cancel, lo, hi)
        elif isinstance(seg, CompPlay):
            reader = iter(pics.reader(shot.comp, start=seg.start + lo, count=hi - lo))
            last = pics.comp(seg.start + lo)
            for i in range(lo, hi):
                f = next(reader, None)
                last = pics.fit(f) if f is not None else last
                emit(last, seg)
                tick(seg, i)
        elif isinstance(seg, Hold):
            if seg.stack is None:   # hold on the final comp's frame (end of the morph)
                pic = pics.comp(seg.index)
            else:
                pic = seg.stack.compose(seg.index, pics.plate(seg.index))
            for _ in range(hi - lo):
                emit(pic, seg)
        elif isinstance(seg, DiffFlash):
            plate = pics.plate(seg.index)
            pic = diff_picture(seg.before.compose(seg.index, plate), seg.after.compose(seg.index, plate))
            for _ in range(hi - lo):
                emit(pic, seg)
        elif isinstance(seg, Wipe):
            _wipe(shot, seg, pics, W, H, emit, tick, lo, hi, blend_fn)
        elif isinstance(seg, MatteFlash):
            pic = seg.layer.matte(seg.index)
            for _ in range(hi - lo):
                emit(pic, seg)
        elif isinstance(seg, MorphToComp):
            plate = pics.plate(seg.index)
            a = seg.stack.compose(seg.index, plate)
            b = pics.comp(seg.index)
            masks = WipeMaskBuilder(seg.spec, W, H)
            for i in range(lo, hi):
                emit(blend_fn(a, b, masks.mask(ease((i + 1) / seg.frames))), seg)
                tick(seg, i)
        elif isinstance(seg, BeforeAfter):
            _before_after(shot, seg, pics, plan.ending_line, emit, tick, lo, hi, ba_fn)
        else:
            raise RuntimeError(f"Unknown segment {seg}")
    return state["done"]


def _play(shot, seg, pics, emit, tick, check_cancel, lo=0, hi=None):
    hi = seg.frames if hi is None else hi
    k0, k1 = lo * seg.step, hi * seg.step               # source offsets of this part
    full = seg.frames * seg.step
    if seg.reverse:
        s_hi = seg.start - k0
        s_lo = max(0, seg.start - k1 + 1)
        reader = pics.reader(shot.plate, s_lo, max(0, min(s_hi - s_lo + 1, k1 - k0)), reverse=True)
        indices = range(s_hi, s_lo - 1, -1)
        last_index = max(0, seg.start - full + 1)
    else:
        reader = pics.reader(shot.plate, start=seg.start + k0, count=k1 - k0)
        indices = range(seg.start + k0, seg.start + k1)
        last_index = seg.start + full - 1
    written = 0
    for k, (idx, frame) in enumerate(zip(indices, reader)):
        if k % seg.step:
            continue
        frame = pics.fit(frame)
        emit(seg.stack.compose(idx, frame) if seg.stack else frame, seg)
        written += 1
        if written % 12 == 0:
            tick(seg, 0)
            check_cancel()
    # If the file was shorter than probed, pad by holding the last frame.
    while written < hi - lo:
        ii = indices[-1] if len(indices) else last_index
        last = pics.plate(ii)
        emit(seg.stack.compose(ii, last) if seg.stack else last, seg)
        written += 1


def _wipe(shot, seg, pics, W, H, emit, tick, lo, hi, blend_fn):
    spec = seg.spec
    masks = WipeMaskBuilder(spec, W, H)
    sched = seg.schedule or [ease((i + 1) / seg.frames) for i in range(seg.frames)]
    lc, lb = spec.line_color, spec.line_brightness

    def frame_of(a, b, p):
        b, alpha = apply_movement(b, p, spec.movement, spec.travel)
        m = masks.mask(p)
        if alpha is not None:
            m = m * alpha
        return blend_fn(a, b, m, masks.line_mask(p), lc, lb)

    if seg.moving:
        # plate keeps playing: decode the frames in lockstep (hold the last one if the plate ends)
        reader = iter(pics.reader(shot.plate, start=seg.index + lo, count=hi - lo))
        last = pics.plate(seg.index + lo)
        for i in range(lo, hi):
            idx = min(seg.index + i, shot.plate.frame_count - 1)
            f = next(reader, None)
            last = pics.fit(f) if f is not None else last
            a = seg.before.compose(idx, last)
            emit(frame_of(a, seg.after.compose(idx, last), sched[i]), seg)
            tick(seg, i)
    else:
        plate = pics.plate(seg.index)
        a = seg.before.compose(seg.index, plate)
        b = seg.after.compose(seg.index, plate)
        for i in range(lo, hi):
            emit(frame_of(a, b, sched[i]), seg)
            tick(seg, i)


def _before_after(shot, seg, pics, line, emit, tick, lo, hi, ba_fn):
    """Plate and comp play together from frame 0 (the last frame is held if one runs out)."""
    n = seg.frames
    npl, ncp = shot.plate.frame_count, shot.comp.frame_count
    plate_r = iter(pics.reader(shot.plate, start=min(lo, npl), count=max(0, min(hi, npl) - lo)))
    comp_r = iter(pics.reader(shot.comp, start=min(lo, ncp), count=max(0, min(hi, ncp) - lo)))
    p_last, c_last = pics.plate(min(lo, npl - 1)), pics.comp(min(lo, ncp - 1))
    width_px, color, brightness, glow = line
    for i in range(lo, hi):
        f = next(plate_r, None)
        p_last = pics.fit(f) if f is not None else p_last
        f = next(comp_r, None)
        c_last = pics.fit(f) if f is not None else c_last
        pos = divider_position(i / n)
        emit(ba_fn(p_last, c_last, pos, width_px, color, brightness, glow), seg)
        tick(seg, i)
