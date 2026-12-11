"""The quick preview file: one small H.264 file of the WHOLE video (breakdown part + final comp).

It re-encodes everything, the comp too, so it is only a preview and never the export. Half the comp's width
and height (each rounded down to an even number), libx264 -preset veryfast -crf 26, yuv420p, same frame rate,
no sound. The breakdown part is drawn straight at the small size by the same plan code (build_plan(size=...)),
the comp is scaled down by ffmpeg, and the two small files are joined into the one mp4. No hash check.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

from . import accel, media
from .media import concat_copy, ffmpeg, probe, track_timescale
from .parallel import EncodeSpec, draw_parts
from .project import Shot
from .settings import Settings
from .templates import Plan

ProgressFn = Callable[[int, int, str], None]
X264 = ["-c:v", "libx264", "-preset", "veryfast", "-crf", "26", "-pix_fmt", "yuv420p"]


def preview_size(width: int, height: int) -> tuple[int, int]:
    """Half the width and height, each rounded down to an even number (1920x1080 -> 960x540)."""
    return max(2, (width // 2) // 2 * 2), max(2, (height // 2) // 2 * 2)


def default_preview_path(shot: Shot, breakdown_dir: Path, suffix: str = "") -> str:
    """BREAKDOWN/<comp>_breakdown_v###_preview[_suffix].mp4 with the v### the next export will use.
    The preview does not use a number up; a same-named preview is overwritten."""
    from .render import default_output_path
    export = Path(default_output_path(shot, breakdown_dir))
    tag = f"_{suffix}" if suffix else ""
    return str(export.with_name(export.stem + f"_preview{tag}.mp4"))


@dataclass
class PreviewResult:
    output_path: str
    total_frames: int
    seconds: float
    size: tuple
    plan: Plan
    warnings: list[str] = field(default_factory=list)


def _tmp(dir_: Path, suffix: str) -> str:
    f = tempfile.NamedTemporaryFile(prefix="preview_part_", suffix=suffix, dir=str(dir_), delete=False)
    f.close()
    return f.name


def make_preview(shot: Shot, plan: Plan, output_path: str, progress: Optional[ProgressFn] = None,
                 cancel: Optional[Callable[[], bool]] = None, settings: Optional[Settings] = None,
                 plain: bool = False, timings: Optional[dict] = None) -> PreviewResult:
    """Write the preview. `plan` must have been built with build_plan(..., size=preview_size(...))."""
    st = settings or Settings()
    enc = accel.preview_encoder_args(X264, bool(st.fast_encoding) and not plain)
    accel.set_hwdec_env(bool(st.fast_encoding) and not plain)
    if enc == X264:
        return _make_preview(shot, plan, output_path, progress, cancel, st, plain, timings, X264)
    try:                                                  # GPU H.264 found: use it, and fall back to libx264 once
        return _make_preview(shot, plan, output_path, progress, cancel, st, plain, timings, enc)
    except RuntimeError as e:
        if "Cancelled" in str(e) or (cancel and cancel()):
            raise
        media.log(f"FAST PATH FAILED: the GPU preview encode failed ({e}). Making the preview again on the CPU.")
        res = _make_preview(shot, plan, output_path, progress, cancel, st, plain, timings, X264)
        res.warnings.append(accel.FALLBACK_WARNING)
        return res


def _make_preview(shot, plan, output_path, progress, cancel, st, plain, timings, enc) -> PreviewResult:
    t0 = time.time()
    progress = progress or (lambda a, b, m: None)
    w, h = plan.out_size or preview_size(shot.width, shot.height)
    if plan.out_size is None:
        raise ValueError("The plan was not built for the preview size: use build_plan(..., size=preview_size(w, h)).")
    total = plan.total_frames + shot.comp.frame_count
    out_dir = Path(output_path).parent
    out_dir.mkdir(parents=True, exist_ok=True)
    media.LOG_PATH = str(out_dir / "render.log")
    media.LOW_PRIORITY = bool(st.low_priority) and not plain
    media.log(f"=== quick preview {time.strftime('%Y-%m-%d %H:%M:%S')} -> {output_path} ({w}x{h})")
    from .render import log_inputs
    log_inputs(shot, plan)

    fps = f"{shot.comp.fps.numerator}/{shot.comp.fps.denominator}"
    ts = str(track_timescale(shot.comp))
    tmp_dir = tempfile.mkdtemp(prefix="preview_parts_", dir=str(out_dir))
    comp_part = os.path.join(tmp_dir, "comp_small.mp4")
    warnings: list[str] = []
    stage = timings if timings is not None else {}
    cores = 1 if plain else st.cores_used()

    def scale_comp():     # runs while the breakdown part is drawn
        cmd = [ffmpeg(), "-v", "error", "-nostdin", "-y", "-i", shot.comp.path, "-an",
               "-vf", f"scale={w}:{h}:flags=area", "-r", fps, *enc, "-video_track_timescale", ts, comp_part]
        r = subprocess.run(cmd, capture_output=True, text=True, **media.popen_flags())
        if r.returncode != 0:
            raise RuntimeError("ffmpeg could not scale the final comp for the preview:\n" + r.stderr)

    try:
        with ThreadPoolExecutor(max_workers=1) as pool:
            comp_future = pool.submit(scale_comp)
            t1 = time.time()
            drawn = draw_parts(shot, plan, EncodeSpec(enc_args=enc, tag_colors=False, preview=True), tmp_dir, ".mp4", cores,
                               progress, total, cancel, plain=plain, low_priority=media.LOW_PRIORITY)
            stage["draw+encode"] = time.time() - t1
            progress(plan.total_frames, total, "Scaling the final comp down for the preview")
            comp_future.result()
        t1 = time.time()
        concat_copy([*drawn.parts, comp_part], output_path)
        stage["join"] = time.time() - t1
        progress(total, total, "Preview written")
        info = probe(output_path)
        expected = plan.total_frames + shot.comp.frame_count
        media.log(f"PREVIEW OUTPUT: {info.codec_name} {info.pix_fmt} {info.width}x{info.height} "
                  f"{info.frame_count} frames, expected {expected}")
        if info.frame_count != expected:
            warnings.append(f"The preview has {info.frame_count} frames, expected {expected}.")
    finally:
        shutil.rmtree(tmp_dir, ignore_errors=True)
    stage["total"] = time.time() - t0
    return PreviewResult(output_path=output_path, total_frames=plan.total_frames + shot.comp.frame_count,
                         seconds=time.time() - t0, size=(w, h), plan=plan, warnings=warnings)
