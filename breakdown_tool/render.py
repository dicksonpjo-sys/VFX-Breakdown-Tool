"""Turns a Plan into the finished breakdown video.

Two files are produced:
  1. <temp>_breakdown_part.<ext>  : the plate section + wipes + morph, encoded with the final
                                    comp's codec, resolution and frame rate.
  2. the output                   : part 1 followed by the ORIGINAL final comp file, joined with
                                    ffmpeg's concat demuxer in copy mode. No re-encode, so the comp
                                    frames are identical to the file the user supplied.
Afterwards the comp section of the output is hashed frame by frame and compared with the
original, and the result is reported (RenderResult.comp_verified).
"""
from __future__ import annotations

import os
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

import numpy as np

from .compositor import Stack, WipeMaskBuilder, blend, ease, emphasize_before
from . import media
from .media import FrameReader, FrameWriter, concat_copy, frame_hashes, probe, read_single_frame
from .project import Shot
from .templates import Hold, MatteFlash, MorphToComp, Plan, Play, Wipe

ProgressFn = Callable[[int, int, str], None]   # (frames_done, frames_total, message)


@dataclass
class RenderResult:
    output_path: str
    breakdown_frames: int
    comp_frames: int
    total_frames: int
    seconds: float
    comp_verified: Optional[bool]
    plan: Plan
    warnings: list[str] = field(default_factory=list)

    @property
    def duration_s(self) -> float:
        return self.total_frames / self.plan_fps if self.plan_fps else 0.0

    plan_fps: float = 24.0


class _PlateFrames:
    """Caches single plate frames by index (holds and wipes reuse the same frame many times)."""

    def __init__(self, shot: Shot):
        self.shot = shot
        self._idx, self._frame = -1, None

    def get(self, index: int) -> np.ndarray:
        index = max(0, min(index, self.shot.plate.frame_count - 1))
        if index != self._idx:
            self._frame = read_single_frame(self.shot.plate, index)
            self._idx = index
        return self._frame


def render(shot: Shot, plan: Plan, output_path: str, progress: Optional[ProgressFn] = None,
           verify: bool = True, cancel: Optional[Callable[[], bool]] = None) -> RenderResult:
    t0 = time.time()
    progress = progress or (lambda a, b, m: None)
    W, H = shot.width, shot.height
    total_breakdown = plan.total_frames
    total = total_breakdown + shot.comp.frame_count
    done = 0
    warnings: list[str] = []

    ext = shot.comp.container or ".mov"
    out_dir = Path(output_path).parent
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp = tempfile.NamedTemporaryFile(prefix="breakdown_part_", suffix=ext, dir=str(out_dir), delete=False)
    tmp_path = tmp.name
    tmp.close()

    plate_frames = _PlateFrames(shot)
    media.LOG_PATH = str(out_dir / "render.log")
    media.log(f"=== render {time.strftime('%Y-%m-%d %H:%M:%S')} -> {output_path}")
    media.log(f"plate: {shot.plate.path} {shot.plate.codec_name} {shot.plate.profile} {shot.plate.pix_fmt} {shot.plate.frame_count} frames")
    media.log(f"comp : {shot.comp.path} {shot.comp.codec_name} {shot.comp.profile} {shot.comp.pix_fmt} {shot.comp.frame_count} frames")
    for a in shot.assets:
        media.log(f"asset: {a.path} {a.info.codec_name} {a.info.width}x{a.info.height} {a.info.frame_count} frames alpha={a.info.has_alpha}")
    media.log(plan.summary())

    def check_cancel():
        if cancel and cancel():
            raise RuntimeError("Cancelled by user.")

    try:
        with FrameWriter(tmp_path, ref=shot.comp, width=W, height=H) as writer:
            for seg in plan.segments:
                check_cancel()
                progress(done, total, seg.describe())
                if isinstance(seg, Play):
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
                        writer.write(seg.stack.compose(idx, frame) if seg.stack else frame)
                        written += 1
                        done += 1
                        if written % 12 == 0:
                            progress(done, total, seg.describe())
                            check_cancel()
                    # If the file was shorter than probed, pad by holding the last frame.
                    while written < seg.frames:
                        writer.write(plate_frames.get(indices[-1]) if not seg.stack else seg.stack.compose(indices[-1], plate_frames.get(indices[-1])))
                        written += 1
                        done += 1

                elif isinstance(seg, Hold):
                    if seg.stack is None:   # hold on the final comp's frame (end of the morph)
                        pic = read_single_frame(shot.comp, seg.index)
                    else:
                        pic = seg.stack.compose(seg.index, plate_frames.get(seg.index))
                    for _ in range(seg.frames):
                        writer.write(pic)
                        done += 1

                elif isinstance(seg, Wipe):
                    masks = WipeMaskBuilder(seg.spec, W, H)
                    sched = seg.schedule or [ease((i + 1) / seg.frames) for i in range(seg.frames)]
                    lc, lb = seg.spec.line_color, seg.spec.line_brightness
                    if seg.moving:
                        # plate keeps playing: decode the frames in lockstep (hold the last one if the plate ends)
                        reader = iter(FrameReader(shot.plate, start=seg.index, count=seg.frames))
                        last = plate_frames.get(seg.index)
                        for i in range(seg.frames):
                            idx = min(seg.index + i, shot.plate.frame_count - 1)
                            frame = next(reader, last)
                            last = frame
                            a = emphasize_before(seg.before.compose(idx, frame), seg.spec.before_dim, seg.spec.before_saturation)
                            b = seg.after.compose(idx, frame)
                            p = sched[i]
                            writer.write(blend(a, b, masks.mask(p), masks.line_mask(p), lc, lb))
                            done += 1
                            if i % 6 == 0:
                                progress(done, total, seg.describe())
                    else:
                        plate = plate_frames.get(seg.index)
                        a = emphasize_before(seg.before.compose(seg.index, plate), seg.spec.before_dim, seg.spec.before_saturation)
                        b = seg.after.compose(seg.index, plate)
                        for i in range(seg.frames):
                            p = sched[i]
                            writer.write(blend(a, b, masks.mask(p), masks.line_mask(p), lc, lb))
                            done += 1
                            if i % 6 == 0:
                                progress(done, total, seg.describe())

                elif isinstance(seg, MatteFlash):
                    pic = seg.layer.matte(seg.index)
                    for _ in range(seg.frames):
                        writer.write(pic)
                        done += 1

                elif isinstance(seg, MorphToComp):
                    plate = plate_frames.get(seg.index)
                    a = emphasize_before(seg.stack.compose(seg.index, plate), seg.spec.before_dim, seg.spec.before_saturation)
                    b = read_single_frame(shot.comp, seg.index)
                    masks = WipeMaskBuilder(seg.spec, W, H)
                    for i in range(seg.frames):
                        p = ease((i + 1) / seg.frames)
                        writer.write(blend(a, b, masks.mask(p)))
                        done += 1
                        if i % 6 == 0:
                            progress(done, total, seg.describe())
                else:
                    raise RuntimeError(f"Unknown segment {seg}")
            breakdown_frames = writer.frames_written

        progress(done, total, "Attaching the untouched final comp")
        check_cancel()
        part_info = probe(tmp_path)
        if part_info.frame_count < breakdown_frames - 2:
            raise RuntimeError(f"The breakdown part has {part_info.frame_count} frames but {breakdown_frames} were rendered. "
                               f"See {media.LOG_PATH}.")
        concat_copy([tmp_path, shot.comp.path], output_path)
        done = total
        progress(done, total, "Written")
        out_info = probe(output_path)
        expected = breakdown_frames + shot.comp.frame_count
        media.log(f"OUTPUT: {out_info.frame_count} frames, {out_info.duration:.2f} s, expected {expected} frames")
        expected_s = expected / shot.comp.fps_float
        if out_info.duration > expected_s * 1.05 + 1.0:
            raise RuntimeError(f"The joined file says it lasts {out_info.duration:.0f} s but should last {expected_s:.1f} s "
                               f"(timing mismatch between the breakdown part and the final comp). See {media.LOG_PATH}.")
        if abs(out_info.frame_count - expected) > 2:
            raise RuntimeError(f"The joined file has {out_info.frame_count} frames, expected {expected} "
                               f"(breakdown {breakdown_frames} + comp {shot.comp.frame_count}). The join failed. "
                               f"See {media.LOG_PATH}.")

        verified: Optional[bool] = None
        if verify:
            progress(done, total, "Verifying the final comp is identical")
            try:
                orig = frame_hashes(shot.comp.path)
                outp = frame_hashes(output_path, start=breakdown_frames, count=len(orig))
                verified = (orig == outp) and len(orig) > 0 and len(outp) == len(orig)
                media.log(f"VERIFY: comp {len(orig)} hashes, output tail {len(outp)} hashes, identical={verified}")
                if not verified:
                    warnings.append("Verification FAILED: the final comp section does not hash-match the original. "
                                    "Please report this; do not deliver the file.")
            except Exception as e:  # noqa: BLE001
                verified = None
                warnings.append(f"Could not verify the final comp section: {e}")
    finally:
        try:
            os.remove(tmp_path)
        except OSError:
            pass

    res = RenderResult(output_path=output_path, breakdown_frames=breakdown_frames, comp_frames=shot.comp.frame_count,
                       total_frames=breakdown_frames + shot.comp.frame_count, seconds=time.time() - t0,
                       comp_verified=verified, plan=plan, warnings=warnings)
    res.plan_fps = shot.plate.fps_float
    return res


def default_output_path(shot: Shot, breakdown_dir: Path) -> str:
    """BREAKDOWN/<compname>_breakdown_v###.<ext>, picking the next free version number."""
    stem = Path(shot.comp.path).stem
    ext = shot.comp.container or ".mov"
    breakdown_dir.mkdir(parents=True, exist_ok=True)
    v = 1
    while True:
        candidate = breakdown_dir / f"{stem}_breakdown_v{v:03d}{ext}"
        if not candidate.exists():
            return str(candidate)
        v += 1
