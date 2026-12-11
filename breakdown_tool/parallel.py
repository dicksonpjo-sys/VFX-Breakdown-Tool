"""Draws the breakdown part in chunks, several at once (v0.5, CPU speed).

The plan's frames are cut into chunks (at segment boundaries where possible, never under 24 frames). Each worker
process draws its chunk (frames identical to the same frames of a one-piece run) and encodes it to its own temp
file with the same encoder arguments; the caller joins the parts with `concat_copy`.

With one core or a plan under 48 frames there is one chunk, drawn in this process: the "plain path".
`cores` is C from Settings.cores_used(); workers = max(1, C // 2); each worker's FFmpeg gets T = max(1, C // workers).
"""
from __future__ import annotations

import multiprocessing as mp
import os
import queue
import time
from dataclasses import dataclass, field
from typing import Callable, Optional

from . import accel, media
from .media import FrameWriter
from .project import Shot
from .segments import write_segments
from .templates import Plan

MIN_CHUNK = 24
ProgressFn = Callable[[int, int, str], None]


@dataclass
class EncodeSpec:
    """How a part is encoded. Export: today's comp-matched arguments (fast = prores_aw / GPU). Preview: enc_args."""
    fast: bool = False
    enc_args: Optional[list] = None
    tag_colors: bool = True
    cpu_bound: bool = False       # libx264 / libx265 export: one single-threaded encoder per core
    preview: bool = False         # the quick preview: always one piece (worker start-up costs more than it saves)


@dataclass
class DrawResult:
    parts: list[str]
    frames: int
    workers: int
    threads: int
    chunks: list[tuple]
    seconds: float = 0.0
    notes: list[str] = field(default_factory=list)


MIN_PARALLEL_FRAMES = 96      # a shorter plan is drawn in one piece: worker start-up would cost more than it saves


def worker_count(cores: int, cpu_encoder: bool = False) -> int:
    """C // 2 workers (one Python drawer + one multi-threaded encoder each). With a CPU-bound encoder that scales
    badly over threads (libx264 / libx265) one single-threaded encoder per core is faster: workers = C."""
    return max(1, cores if cpu_encoder else cores // 2)


def encode_workers(cores: int, spec: EncodeSpec, ref) -> int:
    """worker_count, but at most MAX_GPU_ENCODERS when the breakdown part goes through a GPU encoder."""
    workers = worker_count(cores, cpu_encoder=spec.cpu_bound)
    if spec.fast and accel.is_gpu(spec.enc_args or media.encoder_args(ref, fast=True)):
        workers = min(workers, accel.MAX_GPU_ENCODERS)     # consumer GPUs allow only a few encode sessions
    return workers


def split_chunks(plan: Plan, workers: int) -> list[tuple]:
    """[(first frame, end frame)] covering the breakdown part. About 2 chunks per worker, none under MIN_CHUNK."""
    total = plan.total_frames
    n = min(2 * workers, total // MIN_CHUNK)
    if workers <= 1 or total < 2 * MIN_CHUNK or n <= 1:
        return [(0, total)]
    edges, g = [], 0
    for seg in plan.segments:
        g += seg.frames
        edges.append(g)
    target = total / n
    cuts = []
    for k in range(1, n):
        ideal = int(round(k * target))
        near = min(edges, key=lambda e: abs(e - ideal))
        cuts.append(near if abs(near - ideal) <= target * 0.25 else ideal)
    keep, prev = [], 0
    for c in sorted(set(cuts)):
        if c - prev >= MIN_CHUNK and total - c >= MIN_CHUNK:
            keep.append(c)
            prev = c
    bounds = [0, *keep, total]
    return list(zip(bounds, bounds[1:]))


def _writer(spec: EncodeSpec, shot: Shot, plan: Plan, path: str, threads: Optional[int]) -> FrameWriter:
    W, H = plan.out_size or (shot.width, shot.height)
    return FrameWriter(path, shot.comp, W, H, fast=spec.fast, threads=threads, enc_args=spec.enc_args,
                       tag_colors=spec.tag_colors)


def draw_chunk(shot: Shot, plan: Plan, spec: EncodeSpec, path: str, frames: tuple, threads: Optional[int],
               plain: bool, progress: ProgressFn, total: int, cancel: Optional[Callable[[], bool]]) -> int:
    with _writer(spec, shot, plan, path, threads) as w:
        write_segments(shot, plan, w.write, progress, total, cancel, frames=frames, plain=plain)
    return w.frames_written


def _worker(tasks, results, cancel_ev, shot, plan, spec, tmp_dir, ext, threads, plain, low_priority, total, log_path):
    try:
        import cv2
        cv2.setNumThreads(1)
    except Exception:  # noqa: BLE001
        pass
    media.DECODE_THREADS = 1
    media.LOG_PATH = log_path
    media.LOW_PRIORITY = low_priority
    if low_priority:
        media.lower_this_process()
    cancel = cancel_ev.is_set
    try:
        while True:
            task = tasks.get()
            if task is None:
                return
            idx, frames = task
            path = os.path.join(tmp_dir, f"chunk_{idx:03d}{ext}")
            last = {"t": 0.0}

            def progress(done, tot, msg, idx=idx, last=last):
                now = time.time()
                if now - last["t"] > 0.1:
                    last["t"] = now
                    results.put(("progress", idx, done, msg))
            n = draw_chunk(shot, plan, spec, path, frames, threads, plain, progress, total, cancel)
            results.put(("done", idx, path, n))
    except BaseException as e:  # noqa: BLE001
        results.put(("error", f"{type(e).__name__}: {e}"))


def draw_parts(shot: Shot, plan: Plan, spec: EncodeSpec, tmp_dir: str, ext: str, cores: int,
               progress: ProgressFn, total: int, cancel: Optional[Callable[[], bool]] = None,
               plain: bool = False, low_priority: bool = False, base_done: int = 0) -> DrawResult:
    """Draw and encode the breakdown part. Returns the part files in order (the caller joins and removes them)."""
    t0 = time.time()
    workers = encode_workers(cores, spec, shot.comp)
    chunks = split_chunks(plan, workers) if plan.total_frames >= MIN_PARALLEL_FRAMES and not spec.preview else [(0, plan.total_frames)]
    threads = max(1, cores // workers)
    if plain:
        chunks, workers, threads = [(0, plan.total_frames)], 1, None
    media.log(f"SPEED: {cores} cores used, {len(chunks)} chunk(s) {chunks}, "
              f"{workers if len(chunks) > 1 else 0} worker process(es), FFmpeg threads {threads}, "
              f"fast_encoding={spec.fast}, plain={plain}")
    if len(chunks) == 1:
        path = os.path.join(tmp_dir, f"chunk_000{ext}")
        res = DrawResult([path], 0, 1, threads or 0, chunks)
        res.parts = [path]
        n = draw_chunk(shot, plan, spec, path, chunks[0], cores if not plain else None, plain,
                       lambda d, t, m: progress(base_done + d, total, m), total, cancel)
        res.frames, res.seconds = n, time.time() - t0
        return res

    workers = min(workers, len(chunks))
    ctx = mp.get_context("spawn")
    tasks, results, cancel_ev = ctx.Queue(), ctx.Queue(), ctx.Event()
    for i, c in enumerate(chunks):
        tasks.put((i, c))
    for _ in range(workers):
        tasks.put(None)
    procs = [ctx.Process(target=_worker, daemon=True,
                         args=(tasks, results, cancel_ev, shot, plan, spec, tmp_dir, ext, threads, plain,
                               low_priority, total, media.LOG_PATH))
             for _ in range(workers)]
    for p in procs:
        p.start()
    done_parts: dict[int, str] = {}
    done_frames: dict[int, int] = {}
    seen: dict[int, int] = {}
    message = ""
    error: Optional[str] = None
    try:
        while len(done_parts) < len(chunks):
            if cancel and cancel() and not cancel_ev.is_set():
                cancel_ev.set()
                error = "Cancelled by user."
            try:
                item = results.get(timeout=0.1)
            except queue.Empty:
                if not any(p.is_alive() for p in procs) and len(done_parts) < len(chunks):
                    error = error or "A render worker stopped without finishing. See render.log."
                if error:
                    break
                continue
            if item[0] == "progress":
                seen[item[1]] = item[2]
                message = item[3]
                progress(base_done + sum(seen.values()), total, message)
            elif item[0] == "done":
                done_parts[item[1]] = item[2]
                done_frames[item[1]] = item[3]
                seen[item[1]] = item[3]
            else:
                error = item[1]
                cancel_ev.set()
                break
            if error:
                break
    finally:
        if error or len(done_parts) < len(chunks):
            cancel_ev.set()
        for p in procs:
            p.join(timeout=8 if cancel_ev.is_set() else 30)
            if p.is_alive():
                p.terminate()
                p.join(timeout=5)
    if error:
        for path in done_parts.values():
            _remove(path)
        for i in range(len(chunks)):
            _remove(os.path.join(tmp_dir, f"chunk_{i:03d}{ext}"))
        raise RuntimeError(error)
    order = sorted(done_parts)
    return DrawResult([done_parts[i] for i in order], sum(done_frames.values()), workers, threads, chunks,
                      time.time() - t0)


def _remove(path: str):
    try:
        os.remove(path)
    except OSError:
        pass
