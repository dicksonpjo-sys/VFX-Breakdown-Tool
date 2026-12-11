"""Speed paths for the breakdown part: GPU probe, faster encoder choice, CPU fallback (v0.5, checkpoint 2).

Nothing here changes the final comp (it is joined with `-c copy` and hash-checked as always).
A probe that finds nothing is never an error: the answer is "CPU only" and today's encoders are used.

Test seam: environment variable VFX_ACCEL=nvenc|qsv|amf pretends that vendor's H.264 and H.265 GPU
encoders were found (no probe runs), so the chosen arguments can be checked on a PC with no GPU.
"""
from __future__ import annotations

import hashlib
import os
import subprocess
import tempfile
import threading
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass, field

from . import media

MAX_GPU_ENCODERS = 2          # consumer NVIDIA cards allow only a few encode sessions
VENDORS = [("nvenc", "NVIDIA"), ("qsv", "Intel"), ("amf", "AMD")]      # order of choice
PROBE_TIMEOUT = 5
PRORES_AW_PIX = ("yuv422p10le", "yuv444p10le", "yuva444p10le")
# ---- THE ONE PLACE that decides which fast ProRes encoder is used (Dickson may pick the second line instead):
PRORES_FAST_ENCODER = "prores_aw"            # 6x faster than prores_ks, 53-61 dB apart
PRORES_FAST_EXTRA: list[str] = []            # or: PRORES_FAST_ENCODER = "prores_ks" and ["-bits_per_mb", "1500"]
_NO_WINDOW = media._POPEN_FLAGS


@dataclass
class Probe:
    encoders: set[str] = field(default_factory=set)      # usable GPU encoders, e.g. {"h264_nvenc"}
    hwdecode: bool | None = None                          # None = not checked yet (only checked when fast encoding is on)

    @property
    def vendor(self) -> str:
        """'NVIDIA', 'Intel', 'AMD' or '' (CPU only)."""
        for key, name in VENDORS:
            if any(e.endswith("_" + key) for e in self.encoders):
                return name
        return ""

    def speed_line(self) -> str:
        return f"Speed: {self.vendor} GPU found" if self.vendor else "Speed: CPU only"


_cache: Probe | None = None
_lock = threading.Lock()


def forced() -> str:
    return os.environ.get("VFX_ACCEL", "").strip().lower()


def _run(cmd: list[str], timeout=PROBE_TIMEOUT, **kw) -> subprocess.CompletedProcess | None:
    try:
        return subprocess.run(cmd, capture_output=True, timeout=timeout, **_NO_WINDOW, **kw)
    except (OSError, subprocess.SubprocessError):
        return None


def _try_encoder(enc: str) -> bool:
    """Encode one black 256x256 frame to nowhere. True when it works."""
    r = _run([media.ffmpeg(), "-v", "error", "-nostdin", "-f", "lavfi", "-i", "color=black:s=256x256:d=0.05",
              "-frames:v", "1", "-pix_fmt", "yuv420p", "-c:v", enc, "-f", "null", "-"])
    return bool(r and r.returncode == 0)


def _try_hwdecode() -> bool:
    """Make a tiny H.264 clip, decode one frame of it with -hwaccel auto."""
    with tempfile.TemporaryDirectory() as d:
        clip = os.path.join(d, "t.mp4")
        r = _run([media.ffmpeg(), "-v", "error", "-nostdin", "-f", "lavfi", "-i", "testsrc=s=128x128:d=0.2:r=24",
                  "-c:v", "libx264", "-pix_fmt", "yuv420p", clip])
        if not r or r.returncode != 0:
            return False
        r = _run([media.ffmpeg(), "-v", "error", "-nostdin", "-hwaccel", "auto", "-i", clip, "-frames:v", "1",
                  "-f", "null", "-"])
        return bool(r and r.returncode == 0)


def probe(refresh: bool = False) -> Probe:
    """Find the usable GPU encoders once per app start (cached). Safe to call from a background thread."""
    global _cache
    f = forced()
    if f:
        return Probe({f"h264_{f}", f"hevc_{f}"})
    with _lock:
        if _cache is not None and not refresh:
            return _cache
        names = [f"{c}_{k}" for k, _ in VENDORS for c in ("h264", "hevc")]
        with ThreadPoolExecutor(len(names)) as ex:
            ok = list(ex.map(_try_encoder, names))
        found = {n for n, good in zip(names, ok) if good}
        # a software fallback of -hwaccel auto always "works", so it only means something with a GPU present
        _cache = Probe(found)          # the -hwaccel check waits until a render with fast encoding on asks for it
        return _cache


def cached_probe() -> Probe | None:
    """The probe result if it has finished (or is faked), else None. Never runs a probe."""
    return Probe({f"h264_{forced()}", f"hevc_{forced()}"}) if forced() else _cache


def start_probe_in_background():
    """Call once at app start so Fine-tune and renders find the answer ready."""
    threading.Thread(target=probe, daemon=True, name="accel-probe").start()


def cores_used(cpu_share: int | float, logical: int | None = None) -> tuple[int, int]:
    """(cores a render may use, cores the PC has): max(1, round(logical * share / 100))."""
    n = logical or os.cpu_count() or 1
    return max(1, round(n * float(cpu_share) / 100)), n


def speed_line(st_or_cores, pr: Probe | None = None) -> str:
    """The Fine-tune / render.log / speed_test line: 'Speed: NVIDIA GPU found, using 3 of 4 cores'.
    Takes the Settings object or the number of cores already worked out."""
    if isinstance(st_or_cores, int):
        used, n = max(1, st_or_cores), os.cpu_count() or 1
    else:
        used, n = cores_used(getattr(st_or_cores, "cpu_share", 65))
    return f"{(pr or probe()).speed_line()}, using {used} of {n} cores"


# ---- encoder choice ---------------------------------------------------------------------------------------------

def _gpu_for(codec: str, pr: Probe) -> str | None:
    for key, _ in VENDORS:
        if f"{codec}_{key}" in pr.encoders:
            return f"{codec}_{key}"
    return None


def _gpu_args(enc: str, ref, h265: bool) -> list[str] | None:
    """Arguments for one GPU encoder, or None when it cannot match the comp's pixel format and profile."""
    pix = (ref.pix_fmt or "").lower()
    prof = (ref.profile or "").lower().replace(" ", "")
    if h265:
        if prof not in ("main", "main10") or pix not in ("yuv420p", "yuv420p10le"):
            return None
        if (pix == "yuv420p10le") != (prof == "main10"):
            return None
    elif prof not in ("high", "main") or pix != "yuv420p":
        return None
    vendor = enc.rsplit("_", 1)[1]
    ten = pix == "yuv420p10le"
    gpu_pix = {"qsv": "p010le" if ten else "nv12"}.get(vendor, pix)
    args = ["-c:v", enc, "-pix_fmt", gpu_pix]
    if vendor == "nvenc":
        args += ["-preset", "p5", "-profile:v", "main10" if ten else prof]
    elif vendor == "qsv":
        args += ["-preset", "slow", "-profile:v", "main10" if ten else prof]
    else:
        args += ["-quality", "quality"]
    br = ref.bit_rate
    if br:
        args += ["-b:v", str(br), "-maxrate", str(int(br * 1.5)), "-bufsize", str(br * 2)]
        if vendor == "amf":
            args += ["-rc", "vbr_peak"]
    elif vendor == "nvenc":
        args += ["-rc", "vbr", "-cq", "16", "-b:v", "0"]
    elif vendor == "qsv":
        args += ["-global_quality", "16"]
    else:
        args += ["-rc", "cqp", "-qp_i", "16", "-qp_p", "16"]
    if h265:
        args += ["-tag:v", "hvc1"]
    return args


def fast_encoder_args(ref, base_args: list[str], pr: Probe | None = None) -> list[str]:
    """The faster encoder for the breakdown part, or `base_args` (today's) when no faster one fits exactly."""
    codec = ref.codec_name
    if codec == "prores":
        if (ref.pix_fmt or "yuv422p10le") in PRORES_AW_PIX and "prores_ks" in base_args:
            return [PRORES_FAST_ENCODER if a == "prores_ks" else a for a in base_args] + PRORES_FAST_EXTRA
        return base_args
    if codec in ("h264", "hevc"):
        enc = _gpu_for(codec, pr or probe())
        gpu = _gpu_args(enc, ref, codec == "hevc") if enc else None
        return gpu or base_args
    return base_args


def preview_encoder_args(x264_args: list[str], fast: bool, pr: Probe | None = None) -> list[str]:
    """The quick preview (H.264, small): the GPU H.264 encoder when found, else today's libx264 veryfast."""
    if not fast:
        return x264_args
    enc = _gpu_for("h264", pr or probe())
    if not enc:
        return x264_args
    vendor = enc.rsplit("_", 1)[1]
    extra = {"nvenc": ["-preset", "p3", "-rc", "vbr", "-cq", "28", "-b:v", "0"],
             "qsv": ["-preset", "veryfast", "-global_quality", "28"],
             "amf": ["-quality", "speed", "-rc", "cqp", "-qp_i", "28", "-qp_p", "28"]}[vendor]
    return ["-c:v", enc, "-pix_fmt", "nv12" if vendor == "qsv" else "yuv420p", *extra]


def encoder_name(args: list[str]) -> str:
    """The encoder in an argument list, for render.log ('prores_aw', 'h264_nvenc', 'libx264' ...)."""
    return args[args.index("-c:v") + 1] if "-c:v" in args else "unknown"


def is_gpu(args: list[str]) -> bool:
    return any(encoder_name(args).endswith("_" + k) for k, _ in VENDORS)


def fast_differs(ref, pr: Probe | None = None) -> bool:
    """True when fast encoding would use a different encoder than today's (so a fallback means something)."""
    base = media.encoder_args(ref)
    return fast_encoder_args(ref, base, pr) != base


def encoders_line(ref, fast: bool) -> str:
    return "Encoder for the breakdown part: " + encoder_name(media.encoder_args(ref, fast=fast))


# ---- hardware decode --------------------------------------------------------------------------------------------

_hw_ok: dict[str, bool] = {}


def _frame_md5(path: str, hw: bool) -> str | None:
    cmd = [media.ffmpeg(), "-v", "error", "-nostdin", *(["-hwaccel", "auto"] if hw else []), "-i", path,
           "-an", "-frames:v", "1", "-f", "rawvideo", "-pix_fmt", "rgb24", "-"]
    r = _run(cmd, timeout=30)
    return hashlib.md5(r.stdout).hexdigest() if r and r.returncode == 0 and r.stdout else None


def hwaccel_args(info, fast: bool, pr: Probe | None = None) -> list[str]:
    """[] whenever `fast` (the 'Fast export encoding' switch) is off. Else ['-hwaccel', 'auto'] only for an H.264 / H.265 / AV1 file when the probe passed AND one frame of this very
    file hashes the same as in software decode; otherwise []. ProRes and image sequences always decode on the CPU."""
    if not fast or info.is_image or info.codec_name not in ("h264", "hevc", "av1"):
        return []
    pr = pr or probe()
    if pr.hwdecode is None:
        pr.hwdecode = _try_hwdecode() if pr.encoders else False
    if not pr.hwdecode:
        return []
    if info.path not in _hw_ok:
        sw = _frame_md5(info.path, False)
        _hw_ok[info.path] = sw is not None and sw == _frame_md5(info.path, True)
    return ["-hwaccel", "auto"] if _hw_ok[info.path] else []


def set_hwdec_env(fast: bool):
    """Tell the frame readers (also in worker processes, which inherit the environment) whether hardware decode may be
    tried: only when the 'Fast export encoding' switch is on AND a GPU was found. Off means no -hwaccel anywhere."""
    os.environ["VFX_HWDEC"] = "1" if (fast and probe().encoders) else "0"


# ---- fallback (rule 0 of the card) ------------------------------------------------------------------------------

FALLBACK_WARNING = "GPU encoding failed; made on the CPU instead"


def with_cpu_fallback(make, check=None, log=None):
    """Run `make(fast=True)`; on any error, or when `check(result)` returns a problem text (failed verify, wrong frame
    count), run `make(fast=False)` once. Returns (result, warnings). The plain run's own error is not caught.

    make(fast) -> result;  check(result) -> None when fine, else a short reason;  log(text) writes to render.log.
    """
    log = log or media.log
    try:
        res = make(True)
        why = check(res) if check else None
    except Exception as e:  # noqa: BLE001 - any failure of the fast path means: do it the plain way
        res, why = None, f"{type(e).__name__}: {e}"
    if why is None:
        return res, []
    log(f"FAST PATH FAILED, redoing the breakdown part on the CPU: {why}")
    return make(False), [FALLBACK_WARNING]
