"""Draws every segment of a Plan into frames. Shared by the export (render.py) and the quick preview.

Everything here belongs to the breakdown part. The final comp that follows is never drawn here: the export
copies it untouched. When the plan has `out_size` (quick preview) the plate and comp frames are shrunk to it.
"""
from __future__ import annotations

from typing import Callable, Optional

import cv2
import numpy as np

from .compositor import WipeMaskBuilder, blend, ease, emphasize_before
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
        if self.native:
            return frame
        return cv2.resize(frame, self.size, interpolation=cv2.INTER_AREA)

    def plate(self, index: int) -> np.ndarray:
        index = max(0, min(index, self.shot.plate.frame_count - 1))
        if index != self._p[0]:
            self._p = (index, self.fit(read_single_frame(self.shot.plate, index)))
        return self._p[1]

    def comp(self, index: int) -> np.ndarray:
        index = max(0, min(index, self.shot.comp.frame_count - 1))
        if index != self._c[0]:
            self._c = (index, self.fit(read_single_frame(self.shot.comp, index)))
        return self._c[1]


def write_segments(shot: Shot, plan: Plan, write: Callable[[np.ndarray], None], progress: ProgressFn,
                   total: int, cancel: Optional[Callable[[], bool]] = None) -> int:
    """Draw the plan's segments and hand every frame to `write`. Returns the number of frames written."""
    W, H = plan.out_size or (shot.width, shot.height)
    pics = _Pictures(shot, (W, H))
    state = {"done": 0}
    name = shot.name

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

    for seg in plan.segments:
        check_cancel()
        progress(state["done"], total, seg.describe())
        if isinstance(seg, Play):
            _play(shot, seg, pics, emit, tick, check_cancel)
        elif isinstance(seg, CompPlay):
            reader = iter(FrameReader(shot.comp, start=seg.start, count=seg.frames))
            last = pics.comp(seg.start)
            for i in range(seg.frames):
                f = next(reader, None)
                last = pics.fit(f) if f is not None else last
                emit(last, seg)
                tick(seg, i)
        elif isinstance(seg, Hold):
            if seg.stack is None:   # hold on the final comp's frame (end of the morph)
                pic = pics.comp(seg.index)
            else:
                pic = seg.stack.compose(seg.index, pics.plate(seg.index))
            for _ in range(seg.frames):
                emit(pic, seg)
        elif isinstance(seg, DiffFlash):
            plate = pics.plate(seg.index)
            pic = diff_picture(seg.before.compose(seg.index, plate), seg.after.compose(seg.index, plate))
            for _ in range(seg.frames):
                emit(pic, seg)
        elif isinstance(seg, Wipe):
            _wipe(shot, seg, pics, W, H, emit, tick)
        elif isinstance(seg, MatteFlash):
            pic = seg.layer.matte(seg.index)
            for _ in range(seg.frames):
                emit(pic, seg)
        elif isinstance(seg, MorphToComp):
            plate = pics.plate(seg.index)
            a = emphasize_before(seg.stack.compose(seg.index, plate), seg.spec.before_dim, seg.spec.before_saturation)
            b = pics.comp(seg.index)
            masks = WipeMaskBuilder(seg.spec, W, H)
            for i in range(seg.frames):
                emit(blend(a, b, masks.mask(ease((i + 1) / seg.frames))), seg)
                tick(seg, i)
        elif isinstance(seg, BeforeAfter):
            _before_after(shot, seg, pics, plan.ending_line, emit, tick)
        else:
            raise RuntimeError(f"Unknown segment {seg}")
    return state["done"]


def _play(shot, seg, pics, emit, tick, check_cancel):
    count_src = seg.frames * seg.step
    if seg.reverse:
        start = max(0, seg.start - count_src + 1)
        reader = FrameReader(shot.plate, start=start, count=min(count_src, seg.start - start + 1), reverse=True)
        indices = range(seg.start, start - 1, -1)
    else:
        reader = FrameReader(shot.plate, start=seg.start, count=count_src)
        indices = range(seg.start, seg.start + count_src)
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
    while written < seg.frames:
        last = pics.plate(indices[-1])
        emit(seg.stack.compose(indices[-1], last) if seg.stack else last, seg)
        written += 1


def _wipe(shot, seg, pics, W, H, emit, tick):
    spec = seg.spec
    masks = WipeMaskBuilder(spec, W, H)
    sched = seg.schedule or [ease((i + 1) / seg.frames) for i in range(seg.frames)]
    lc, lb = spec.line_color, spec.line_brightness

    def frame_of(a, b, p):
        b, alpha = apply_movement(b, p, spec.movement, spec.travel)
        m = masks.mask(p)
        if alpha is not None:
            m = m * alpha
        return blend(a, b, m, masks.line_mask(p), lc, lb)

    if seg.moving:
        # plate keeps playing: decode the frames in lockstep (hold the last one if the plate ends)
        reader = iter(FrameReader(shot.plate, start=seg.index, count=seg.frames))
        last = pics.plate(seg.index)
        for i in range(seg.frames):
            idx = min(seg.index + i, shot.plate.frame_count - 1)
            f = next(reader, None)
            last = pics.fit(f) if f is not None else last
            a = emphasize_before(seg.before.compose(idx, last), spec.before_dim, spec.before_saturation)
            emit(frame_of(a, seg.after.compose(idx, last), sched[i]), seg)
            tick(seg, i)
    else:
        plate = pics.plate(seg.index)
        a = emphasize_before(seg.before.compose(seg.index, plate), spec.before_dim, spec.before_saturation)
        b = seg.after.compose(seg.index, plate)
        for i in range(seg.frames):
            emit(frame_of(a, b, sched[i]), seg)
            tick(seg, i)


def _before_after(shot, seg, pics, line, emit, tick):
    """Plate and comp play together from frame 0 (the last frame is held if one runs out)."""
    n = seg.frames
    plate_r = iter(FrameReader(shot.plate, start=0, count=min(n, shot.plate.frame_count)))
    comp_r = iter(FrameReader(shot.comp, start=0, count=min(n, shot.comp.frame_count)))
    p_last, c_last = pics.plate(0), pics.comp(0)
    width_px, color, brightness, glow = line
    for i in range(n):
        f = next(plate_r, None)
        p_last = pics.fit(f) if f is not None else p_last
        f = next(comp_r, None)
        c_last = pics.fit(f) if f is not None else c_last
        pos = divider_position(i / n)
        emit(before_after(p_last, c_last, pos, width_px, color, brightness, glow), seg)
        tick(seg, i)

