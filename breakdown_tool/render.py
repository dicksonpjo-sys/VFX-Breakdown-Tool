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
import shutil
import tempfile
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

from . import accel, media
from .media import concat_copy, frame_hashes, probe, tail_hashes
from .parallel import EncodeSpec, draw_parts
from .settings import Settings
from .project import Shot
from .templates import Plan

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


def log_inputs(shot: Shot, plan: Plan):
    """Write what went in and the plan (with the wipe directions in words) to render.log."""
    media.log(f"plate: {shot.plate.path} {shot.plate.codec_name} {shot.plate.profile} {shot.plate.pix_fmt} {shot.plate.frame_count} frames")
    media.log(f"comp : {shot.comp.path} {shot.comp.codec_name} {shot.comp.profile} {shot.comp.pix_fmt} {shot.comp.frame_count} frames")
    for a in shot.assets:
        media.log(f"asset: {a.path} {a.info.codec_name} {a.info.width}x{a.info.height} {a.info.frame_count} frames alpha={a.info.has_alpha}")
    for name, pc in plan.skipped:
        media.log(f"skipped asset '{name}': only {pc:.2f} % change")
    media.log(plan.summary())


def render(shot: Shot, plan: Plan, output_path: str, progress: Optional[ProgressFn] = None,
           verify: bool = True, cancel: Optional[Callable[[], bool]] = None,
           settings: Optional[Settings] = None, plain: bool = False,
           timings: Optional[dict] = None) -> RenderResult:
    """Make the export. `plain=True` is the reference path: one chunk in this process, v0.4 drawing maths and encoders.

    If a fast path (chunks in parallel, prores_aw / GPU) fails the join checks or the verify, the breakdown part is made
    once more on the plain path, by itself, and render.log says why. A failed verify is never delivered."""
    st = settings or Settings()
    t0 = time.time()
    try:
        res = _render_once(shot, plan, output_path, progress, verify, cancel, st, plain, timings)
    except RuntimeError as e:
        if plain or "Cancelled" in str(e) or (cancel and cancel()):
            raise
        media.log(f"FAST PATH FAILED: {e}\nRendering the breakdown part again on the plain CPU path.")
        res = _render_once(shot, plan, output_path, progress, verify, cancel, st, True, timings)
        res.warnings.append("The fast path failed; the breakdown part was made again the plain way. See render.log.")
    else:
        if res.comp_verified is False and not plain:
            media.log("FAST PATH: the comp verify failed. Rendering the breakdown part again on the plain CPU path.")
            res = _render_once(shot, plan, output_path, progress, verify, cancel, st, True, timings)
            res.warnings.append("The fast path failed its check; the breakdown part was made again the plain way. See render.log.")
    res.seconds = time.time() - t0
    return res


def _render_once(shot, plan, output_path, progress, verify, cancel, st, plain, timings) -> RenderResult:
    t0 = time.time()
    progress = progress or (lambda a, b, m: None)
    total_breakdown = plan.total_frames
    total = total_breakdown + shot.comp.frame_count
    warnings: list[str] = []
    stage = timings if timings is not None else {}

    ext = shot.comp.container or ".mov"
    out_dir = Path(output_path).parent
    out_dir.mkdir(parents=True, exist_ok=True)
    tmp_dir = tempfile.mkdtemp(prefix="breakdown_parts_", dir=str(out_dir))
    media.LOG_PATH = str(out_dir / "render.log")
    media.LOW_PRIORITY = bool(st.low_priority) and not plain
    media.log(f"=== render {time.strftime('%Y-%m-%d %H:%M:%S')} -> {output_path}")
    log_inputs(shot, plan)
    cores = 1 if plain else st.cores_used()
    spec = EncodeSpec(fast=bool(st.fast_encoding) and not plain, cpu_bound=shot.comp.codec_name in ("h264", "hevc"))
    media.log(f"SPEED: {os.cpu_count()} logical cores, using {cores} ({st.cpu_share} %), plain={plain}")
    fast_on = spec.fast
    media.log(accel.speed_line(st) if fast_on else "Speed: fast encoding switched off (no GPU used)")
    accel.set_hwdec_env(fast_on)
    media.log("ENCODER: " + " ".join(media.encoder_args(shot.comp, fast=spec.fast)))

    hash_pool = ThreadPoolExecutor(max_workers=1) if verify else None
    # the original comp's frame hashes do not depend on the render: compute them while the frames are drawn
    stop_hash = threading.Event()
    orig_future = hash_pool.submit(frame_hashes, shot.comp.path, 0, None, stop_hash) if hash_pool else None
    parts: list[str] = []
    try:
        t1 = time.time()
        drawn = draw_parts(shot, plan, spec, tmp_dir, ext, cores, progress, total, cancel, plain=plain,
                           low_priority=media.LOW_PRIORITY)
        parts = drawn.parts
        breakdown_frames = drawn.frames
        stage["draw+encode"] = time.time() - t1
        media.log(f"DRAW: {len(drawn.chunks)} chunk(s), {drawn.workers} worker(s), {breakdown_frames} frames, {stage['draw+encode']:.1f} s")

        progress(breakdown_frames, total, "Attaching the untouched final comp")
        if cancel and cancel():
            raise RuntimeError("Cancelled by user.")
        part_frames = sum(probe(p).frame_count for p in parts)
        if part_frames < breakdown_frames - 2 * len(parts):
            raise RuntimeError(f"The breakdown part has {part_frames} frames but {breakdown_frames} were rendered. "
                               f"See {media.LOG_PATH}.")
        t1 = time.time()
        concat_copy([*parts, shot.comp.path], output_path)
        stage["join"] = time.time() - t1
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
            t1 = time.time()
            try:
                orig = orig_future.result()
                outp, how = tail_hashes(output_path, breakdown_frames, len(orig), shot.comp.fps_float, stop_hash, expect=orig)
                if len(outp) != len(orig) or not orig:
                    # FFmpeg did not hand over the frames: that is "could not check", never "the comp differs"
                    media.diagnose_file(output_path)
                    media.log(f"VERIFY: could not read the comp section back: {len(outp)} of {len(orig)} frames (see HASH lines above)")
                    warnings.append(f"Could not verify the final comp section: FFmpeg gave {len(outp)} of {len(orig)} frames "
                                    f"when reading it back. See {media.LOG_PATH} (HASH lines).")
                    verified = None
                else:
                    verified = orig == outp
                    media.log(f"VERIFY: comp {len(orig)} hashes, output tail {len(outp)} hashes (read by: {how}), identical={verified}")
                if verified is False:
                    warnings.append("Verification FAILED: the final comp section does not hash-match the original. "
                                    "Please report this; do not deliver the file.")
            except Exception as e:  # noqa: BLE001
                verified = None
                warnings.append(f"Could not verify the final comp section: {e}")
            stage["verify (after join)"] = time.time() - t1
    finally:
        stop_hash.set()
        if hash_pool:
            hash_pool.shutdown(wait=False, cancel_futures=True)
        shutil.rmtree(tmp_dir, ignore_errors=True)

    stage["total"] = time.time() - t0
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
