"""Finds the plate frame each still asset was made from.

Paint-overs and generated stills are made from ONE frame of the plate. If the wipe happens
on a different frame, the picture jumps when the asset is revealed. Here every plate frame is
compared (small and in grey) with the asset, and the frame that looks most alike wins.

The comparison is a normalised correlation, so a graded or slightly brighter asset still
matches its source frame. For assets with alpha only the opaque part is compared. A weak best
match (below MIN_SCORE) is not trusted and the asset falls back to the Settings rule.
"""
from __future__ import annotations

import subprocess
from typing import Callable, Optional

import cv2
import numpy as np

from . import media
from .compositor import fit_full_frame
from .media import _POPEN_FLAGS, ffmpeg, read_single_frame
from .project import Shot

SMALL_W = 192          # width of the comparison pictures
MIN_SCORE = 0.4        # below this the match is not trusted
MIN_COVERAGE = 0.02    # an alpha asset must cover at least 2% of the frame to be matched


def _small_size(w: int, h: int) -> tuple[int, int]:
    sh = max(2, int(round(SMALL_W * h / max(1, w) / 2)) * 2)
    return SMALL_W, sh


def _prep(gray: np.ndarray) -> np.ndarray:
    return cv2.GaussianBlur(gray.astype(np.float32), (3, 3), 0)


def _asset_small(asset, W: int, H: int, size: tuple[int, int]) -> tuple[np.ndarray, np.ndarray]:
    raw = read_single_frame(asset.info, 0, want_alpha=asset.info.has_alpha)
    fitted = fit_full_frame(raw, W, H)
    small = cv2.resize(fitted, size, interpolation=cv2.INTER_AREA)
    gray = cv2.cvtColor(small[:, :, :3], cv2.COLOR_RGB2GRAY)
    if small.shape[2] == 4:
        weight = small[:, :, 3].astype(np.float32) / 255.0
    else:
        weight = np.ones(gray.shape, np.float32)
    return _prep(gray), weight


def find_asset_frames(shot: Shot, progress: Optional[Callable[[int, int, str], None]] = None,
                      cancel: Optional[Callable[[], bool]] = None) -> list[str]:
    """Sets asset.anchor_frame / asset.match_score for every still asset. Returns notes for the log."""
    progress = progress or (lambda a, b, m: None)
    stills = [a for a in shot.assets if a.info.is_image]
    notes: list[str] = []
    if not stills:
        return notes
    W, H = shot.width, shot.height
    size = _small_size(W, H)
    usable = max(1, min(shot.plate.frame_count, shot.comp.frame_count))

    targets = []
    for a in stills:
        try:
            g, w = _asset_small(a, W, H, size)
        except Exception as e:  # noqa: BLE001
            notes.append(f"{a.name}: could not read for matching ({e})")
            continue
        if float(w.mean()) < MIN_COVERAGE:
            notes.append(f"{a.name}: too little opaque area to match, using the Settings rule")
            continue
        wsum = float(w.sum())
        mu = float((g * w).sum()) / wsum
        d = (g - mu) * w
        norm = float(np.sqrt((d * (g - mu)).sum())) or 1e-6
        targets.append({"asset": a, "d": d, "w": w, "wsum": wsum, "norm": norm,
                        "best": -2.0, "idx": 0})
    if not targets:
        return notes

    # Decode the plate once, small and grey.
    sw, sh = size
    cmd = [ffmpeg(), "-v", "error", "-nostdin", "-i", shot.plate.path, "-an", "-sn",
           "-vf", f"scale={sw}:{sh}:flags=area,format=gray", "-frames:v", str(usable),
           "-f", "rawvideo", "-pix_fmt", "gray", "-"]
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, **_POPEN_FLAGS)
    fb = sw * sh
    i = 0
    try:
        while i < usable:
            buf = proc.stdout.read(fb)
            if len(buf) < fb:
                break
            p = _prep(np.frombuffer(buf, np.uint8).reshape(sh, sw))
            for t in targets:
                mu_p = float((p * t["w"]).sum()) / t["wsum"]
                pc = p - mu_p
                num = float((t["d"] * pc).sum())
                den = t["norm"] * float(np.sqrt((t["w"] * pc * pc).sum())) or 1e-6
                s = num / den
                if s > t["best"]:
                    t["best"], t["idx"] = s, i
            i += 1
            if i % 24 == 0:
                progress(0, 1, f"Finding the asset frames ({i}/{usable})")
                if cancel and cancel():
                    raise RuntimeError("Cancelled by user.")
    finally:
        try:
            proc.stdout.close()
            proc.kill()
            proc.wait(timeout=5)
        except Exception:  # noqa: BLE001
            pass

    for t in targets:
        a = t["asset"]
        a.match_score = t["best"]
        if t["best"] >= MIN_SCORE:
            a.anchor_frame = t["idx"]
            notes.append(f"{a.name}: matches plate frame {t['idx']} (score {t['best']:.2f})")
        else:
            notes.append(f"{a.name}: no clear matching frame (best {t['idx']}, score {t['best']:.2f}), "
                         f"using the Settings rule")
    for n in notes:
        media.log("MATCH " + n)
    return notes
