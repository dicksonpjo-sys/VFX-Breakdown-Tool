"""The quick preview file: one small H.264 file of the WHOLE video (breakdown part + final comp).

It re-encodes everything, the comp too, so it is only a preview and never the export. Half the comp's width
and height (each rounded down to an even number), libx264 -preset veryfast -crf 26, yuv420p, same frame rate,
no sound. The breakdown part is drawn straight at the small size by the same plan code (build_plan(size=...)),
the comp is scaled down by ffmpeg, and the two small files are joined into the one mp4. No hash check.
"""
from __future__ import annotations

import os
import subprocess
import tempfile
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Callable, Optional

import numpy as np

from . import media
from .media import _POPEN_FLAGS, concat_copy, ffmpeg, probe, track_timescale
from .project import Shot
from .segments import write_segments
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
                 cancel: Optional[Callable[[], bool]] = None) -> PreviewResult:
    """Write the preview. `plan` must have been built with build_plan(..., size=preview_size(...))."""
    t0 = time.time()
    progress = progress or (lambda a, b, m: None)
    w, h = plan.out_size or preview_size(shot.width, shot.height)
    if plan.out_size is None:
        raise ValueError("The plan was not built for the preview size: use build_plan(..., size=preview_size(w, h)).")
    total = plan.total_frames + shot.comp.frame_count
    out_dir = Path(output_path).parent
    out_dir.mkdir(parents=True, exist_ok=True)
    media.LOG_PATH = str(out_dir / "render.log")
    media.log(f"=== quick preview {time.strftime('%Y-%m-%d %H:%M:%S')} -> {output_path} ({w}x{h})")
    from .render import log_inputs
    log_inputs(shot, plan)

    fps = f"{shot.comp.fps.numerator}/{shot.comp.fps.denominator}"
    ts = str(track_timescale(shot.comp))
    part, comp_part = _tmp(out_dir, ".mp4"), _tmp(out_dir, ".mp4")
    warnings: list[str] = []
    try:
        cmd = [ffmpeg(), "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{w}x{h}",
               "-r", fps, "-i", "-", "-an", "-r", fps, *X264, "-video_track_timescale", ts, part]
        proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE, **_POPEN_FLAGS)
        written = {"n": 0}

        def write(frame: np.ndarray):
            proc.stdin.write(np.ascontiguousarray(frame, dtype=np.uint8).tobytes())
            written["n"] += 1
        try:
            write_segments(shot, plan, write, progress, total, cancel)
        finally:
            proc.stdin.close()
            _, err = proc.communicate()
        media.log(f"PREVIEW encode rc={proc.returncode} frames={written['n']} {err.decode(errors='replace')}")
        if proc.returncode != 0:
            raise RuntimeError("ffmpeg could not encode the preview:\n" + err.decode(errors="replace"))

        progress(plan.total_frames, total, "Scaling the final comp down for the preview")
        cmd = [ffmpeg(), "-v", "error", "-nostdin", "-y", "-i", shot.comp.path, "-an",
               "-vf", f"scale={w}:{h}:flags=area", "-r", fps, *X264, "-video_track_timescale", ts, comp_part]
        r = subprocess.run(cmd, capture_output=True, text=True, **_POPEN_FLAGS)
        if r.returncode != 0:
            raise RuntimeError("ffmpeg could not scale the final comp for the preview:\n" + r.stderr)
        concat_copy([part, comp_part], output_path)
        progress(total, total, "Preview written")
        info = probe(output_path)
        expected = plan.total_frames + shot.comp.frame_count
        media.log(f"PREVIEW OUTPUT: {info.codec_name} {info.pix_fmt} {info.width}x{info.height} "
                  f"{info.frame_count} frames, expected {expected}")
        if info.frame_count != expected:
            warnings.append(f"The preview has {info.frame_count} frames, expected {expected}.")
    finally:
        for p in (part, comp_part):
            try:
                os.remove(p)
            except OSError:
                pass
    return PreviewResult(output_path=output_path, total_frames=plan.total_frames + shot.comp.frame_count,
                         seconds=time.time() - t0, size=(w, h), plan=plan, warnings=warnings)
