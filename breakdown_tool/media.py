"""Reading and writing video with FFmpeg.

This module is the only place that talks to ffmpeg / ffprobe. It gives the rest
of the program three things:

  * probe(path)        -> MediaInfo (resolution, fps, codec, frame count...)
  * FrameReader        -> yields decoded RGB frames (numpy arrays) one at a time,
                          so a 4K shot never has to fit in memory all at once.
  * FrameWriter        -> accepts RGB frames and encodes them with the same codec
                          and resolution as the plate / final comp.
  * concat_copy(...)   -> glues finished video files together WITHOUT re-encoding,
                          which is how the final comp stays bit-for-bit untouched.
"""
from __future__ import annotations

import json
import os
import queue
import shutil
import subprocess
import sys
import threading
from dataclasses import dataclass, field
from fractions import Fraction
from pathlib import Path
from typing import Iterator, Optional

import numpy as np

VIDEO_EXTENSIONS = {".mov", ".mp4", ".mxf", ".mkv", ".avi", ".m4v", ".webm", ".mpg", ".mpeg"}
IMAGE_EXTENSIONS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".exr", ".bmp", ".webp"}


def _tool(name: str) -> str:
    """Find ffmpeg / ffprobe. Looks next to the program first (bundled copy), then on PATH."""
    here = Path(__file__).resolve().parent.parent
    candidates = [here / "bin" / f"{name}.exe", here / "bin" / name, here / f"{name}.exe", here / name]
    for c in candidates:
        if c.exists():
            return str(c)
    found = shutil.which(name)
    if found:
        return found
    raise FileNotFoundError(
        f"{name} was not found. Put {name}.exe in the 'bin' folder next to this program, "
        f"or install FFmpeg and add it to PATH."
    )


LOG_PATH: Optional[str] = None   # render.py points this at BREAKDOWN/render.log during a render


def log(text: str):
    """Append a line to the render log (if one is active). Never raises."""
    if not LOG_PATH:
        return
    try:
        with open(LOG_PATH, "a", encoding="utf-8") as f:
            f.write(text.rstrip() + "\n")
    except OSError:
        pass


def ffmpeg() -> str:
    return _tool("ffmpeg")


def ffprobe() -> str:
    return _tool("ffprobe")


# Windows: hide the console window ffmpeg would otherwise flash open.
_POPEN_FLAGS = {}
if sys.platform == "win32":
    _POPEN_FLAGS["creationflags"] = 0x08000000  # CREATE_NO_WINDOW

# v0.5 speed work. LOW_PRIORITY: FFmpeg runs below normal priority (Windows BELOW_NORMAL_PRIORITY_CLASS, Linux nice 5).
# DECODE_THREADS: when set, every FFmpeg reader gets `-threads N` (render workers use 1).
LOW_PRIORITY = False
DECODE_THREADS: Optional[int] = None


def popen_flags() -> dict:
    """Extra Popen arguments: no console window on Windows, and below-normal priority when LOW_PRIORITY is on."""
    flags = dict(_POPEN_FLAGS)
    if LOW_PRIORITY and sys.platform == "win32":
        flags["creationflags"] = flags.get("creationflags", 0) | 0x00004000   # BELOW_NORMAL_PRIORITY_CLASS
    return flags       # Linux: render workers lower themselves with os.nice(5) instead (lower_this_process)


def lower_this_process():
    """Run the rest of this process below normal priority (render workers). Never raises."""
    try:
        if sys.platform == "win32":
            import ctypes
            ctypes.windll.kernel32.SetPriorityClass(ctypes.windll.kernel32.GetCurrentProcess(), 0x00004000)
        else:
            os.nice(5)
    except Exception:  # noqa: BLE001
        pass


@dataclass
class MediaInfo:
    """Everything we need to know about one video (or still image) file."""
    path: str
    width: int
    height: int
    fps: Fraction                 # e.g. Fraction(24, 1) or Fraction(24000, 1001)
    frame_count: int
    codec_name: str               # ffprobe name: prores, h264, dnxhd, hevc, png ...
    profile: str = ""             # e.g. "HQ" for ProRes 422 HQ, "High" for h264
    pix_fmt: str = "yuv422p10le"
    bit_rate: int = 0             # bits per second, 0 if unknown
    is_image: bool = False
    has_alpha: bool = False
    duration: float = 0.0
    container: str = ""           # file extension, e.g. ".mov"
    time_base: Fraction = Fraction(1, 24)   # the stream's time unit (MOV 'timescale' = denominator)
    raw: dict = field(default_factory=dict)

    @property
    def fps_float(self) -> float:
        return float(self.fps)

    @property
    def size(self) -> tuple[int, int]:
        return self.width, self.height

    def describe(self) -> str:
        """Short human line, e.g. 'ProRes 422 HQ, 3840x2160, 24 fps, 7.2 s'."""
        if self.is_image:
            return f"{self.codec_name.upper()} still, {self.width}x{self.height}" + (" with alpha" if self.has_alpha else "")
        codec = {"prores": "ProRes", "h264": "H.264", "hevc": "H.265", "dnxhd": "DNxHD"}.get(self.codec_name, self.codec_name)
        if self.profile and self.codec_name == "prores":
            codec = f"ProRes {self.profile}"
        fps = f"{self.fps_float:g}"
        return f"{codec}, {self.width}x{self.height}, {fps} fps, {self.duration:.1f} s"


def probe(path: str | os.PathLike) -> MediaInfo:
    """Ask ffprobe about a file and return a MediaInfo."""
    path = str(path)
    ext = Path(path).suffix.lower()
    cmd = [ffprobe(), "-v", "error", "-select_streams", "v:0", "-count_packets",
           "-show_entries", "stream=width,height,r_frame_rate,avg_frame_rate,time_base,nb_frames,nb_read_frames,nb_read_packets,"
           "codec_name,profile,pix_fmt,bit_rate,duration:format=duration,bit_rate",
           "-of", "json", path]
    out = subprocess.run(cmd, capture_output=True, text=True, **popen_flags())
    if out.returncode != 0 or not out.stdout.strip():
        raise RuntimeError(f"ffprobe could not read {path}:\n{out.stderr.strip()}")
    data = json.loads(out.stdout)
    streams = data.get("streams") or []
    if not streams:
        raise RuntimeError(f"No video stream found in {path}")
    s = streams[0]
    fmt = data.get("format", {})

    is_image = ext in IMAGE_EXTENSIONS or s.get("codec_name") in {"png", "mjpeg", "tiff", "bmp", "webp", "exr"}
    rate_str = s.get("avg_frame_rate") or s.get("r_frame_rate") or "24/1"
    fps = Fraction(rate_str) if rate_str not in ("0/0", "0") else Fraction(24, 1)
    duration = float(s.get("duration") or fmt.get("duration") or 0.0)

    if is_image:
        frame_count = 1
        fps = Fraction(24, 1)
        duration = 0.0
    else:
        frame_count = int(s.get("nb_frames") or s.get("nb_read_packets") or s.get("nb_read_frames") or 0)
        if frame_count <= 0 and duration > 0:
            frame_count = int(round(duration * float(fps)))
        if duration <= 0 and frame_count > 0:
            duration = frame_count / float(fps)

    pix_fmt = s.get("pix_fmt", "") or ""
    has_alpha = any(tag in pix_fmt for tag in ("rgba", "argb", "bgra", "abgr", "yuva", "ya8", "ya16", "gbrap"))

    return MediaInfo(
        path=path, width=int(s["width"]), height=int(s["height"]), fps=fps, frame_count=frame_count,
        codec_name=s.get("codec_name", ""), profile=str(s.get("profile", "") or ""), pix_fmt=pix_fmt,
        bit_rate=int(s.get("bit_rate") or fmt.get("bit_rate") or 0), is_image=is_image, has_alpha=has_alpha,
        duration=duration, container=ext, raw=data, time_base=_time_base(s.get("time_base")),
    )


def _time_base(text) -> Fraction:
    try:
        tb = Fraction(str(text))
        return tb if tb > 0 else Fraction(1, 24)
    except (ValueError, ZeroDivisionError):
        return Fraction(1, 24)


def track_timescale(ref: MediaInfo) -> int:
    """Timescale for the breakdown part. It MUST equal the final comp's, otherwise the
    copy-join stretches the comp's timestamps and the file claims to be many minutes long."""
    ts = ref.time_base.denominator if ref.time_base.numerator == 1 else 0
    if ts <= 0:
        ts = ref.fps.numerator * 1000 if ref.fps.denominator != 1 else ref.fps.numerator
    return ts


class FrameReader:
    """Decode frames [start, start+count) of a video as RGB (or RGBA) numpy arrays, one at a time.

    reverse=True yields the same frames in reverse order (ffmpeg buffers that range for us).
    Frames are decoded at their native size; scaling happens later in the compositor,
    because the rule is 'upscale only' and we want one high-quality resize, not two.
    """

    def __init__(self, info: MediaInfo, start: int = 0, count: Optional[int] = None,
                 reverse: bool = False, want_alpha: bool = False, size: Optional[tuple] = None):
        self.info = info
        self.size = tuple(size) if size and tuple(size) != (info.width, info.height) else None
        self.start = max(0, start)
        total = info.frame_count
        if count is None:
            count = total - self.start
        self.count = max(0, min(count, total - self.start))
        self.reverse = reverse
        self.want_alpha = want_alpha and info.has_alpha
        self.channels = 4 if self.want_alpha else 3
        self._proc: Optional[subprocess.Popen] = None

    def __iter__(self) -> Iterator[np.ndarray]:
        if self.count <= 0:
            return iter(())
        return self._frames()

    def _frames(self) -> Iterator[np.ndarray]:
        w, h = self.size or (self.info.width, self.info.height)
        pix = "rgba" if self.want_alpha else "rgb24"
        # Seek by frame index using the select filter (frame accurate, unlike -ss on some codecs).
        end = self.start + self.count - 1
        vf = f"select='between(n\\,{self.start}\\,{end})',setpts=N/FRAME_RATE/TB"
        if self.size:   # the quick preview asks FFmpeg for the small size directly
            vf += f",scale={w}:{h}:flags=area"
        if self.reverse:
            vf += ",reverse"
        threads = ["-threads", str(DECODE_THREADS)] if DECODE_THREADS else []
        cmd = [ffmpeg(), "-v", "error", "-nostdin", *threads, "-i", self.info.path, "-an", "-sn",
               "-vf", vf, "-frames:v", str(self.count), "-f", "rawvideo", "-pix_fmt", pix, "-"]
        frame_bytes = w * h * self.channels
        self._proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, bufsize=frame_bytes * 2, **popen_flags())
        assert self._proc.stdout is not None
        # A small thread reads ahead (4 frames) so FFmpeg decodes while the caller draws.
        q: queue.Queue = queue.Queue(4)
        stop = threading.Event()
        proc = self._proc

        def put(item) -> bool:
            while not stop.is_set():
                try:
                    q.put(item, timeout=0.1)
                    return True
                except queue.Full:
                    continue
            return False

        def pump():
            try:
                for _ in range(self.count):
                    buf = proc.stdout.read(frame_bytes)
                    if len(buf) < frame_bytes or not put(buf):
                        break
            except (ValueError, OSError):
                pass
            finally:
                put(None)
        threading.Thread(target=pump, daemon=True).start()
        try:
            while True:
                buf = q.get()
                if buf is None:
                    break
                yield np.frombuffer(buf, dtype=np.uint8).reshape(h, w, self.channels)
        finally:
            stop.set()
            self.close()

    def close(self):
        if self._proc is not None:
            try:
                if self._proc.stdout:
                    self._proc.stdout.close()
                self._proc.kill()
                self._proc.wait(timeout=5)
            except Exception:
                pass
            self._proc = None


def read_single_frame(info: MediaInfo, index: int, want_alpha: bool = False, size: Optional[tuple] = None) -> np.ndarray:
    """Decode exactly one frame. For still images 'index' is ignored."""
    if info.is_image:
        index = 0
    index = max(0, min(index, info.frame_count - 1))
    frames = list(FrameReader(info, start=index, count=1, want_alpha=want_alpha, size=size))
    if not frames:
        raise RuntimeError(f"Could not decode frame {index} of {info.path}")
    return frames[0]


def encoder_args(ref: MediaInfo, fast: bool = False, threads: int | None = None) -> list[str]:
    """FFmpeg output arguments that match the reference file's codec as closely as possible.

    `fast` and `threads` are for the speed work (v0.5). With the defaults the result is exactly
    what v0.4 produced. `fast` lets breakdown_tool.accel pick a faster encoder (GPU / prores_aw);
    `threads` adds `-threads N` after the encoder arguments.

    The reference is the plate / final comp. Matching it matters twice: the brief says
    'same codec and resolution', and concat_copy() can only glue files that share a codec.
    """
    args = _base_encoder_args(ref)
    if fast:
        args = _fast_prores(args)
        from . import accel  # local import: accel imports media
        args = accel.fast_encoder_args(ref, args)
    if threads:
        args = [*args, "-threads", str(int(threads))]
    return args


AW_PIX_FMTS = ("yuv422p10le", "yuv444p10le", "yuva444p10le")


def _fast_prores(args: list[str]) -> list[str]:
    """prores_aw makes the same ProRes profile about 6x faster than prores_ks (53 dB apart). Only for the pixel
    formats it supports; any other ProRes case stays on prores_ks."""
    if "prores_ks" in args and args[args.index("-pix_fmt") + 1] in AW_PIX_FMTS:
        return ["prores_aw" if a == "prores_ks" else a for a in args]
    return args


def _base_encoder_args(ref: MediaInfo) -> list[str]:
    codec = ref.codec_name
    pix = ref.pix_fmt or "yuv422p10le"
    if codec == "prores":
        profiles = {"proxy": "0", "lt": "1", "standard": "2", "hq": "3", "4444": "4", "4444 xq": "5"}
        p = ref.profile.lower().replace("apple prores", "").replace("422", "").strip()
        prof = profiles.get(p, "3")
        if "4444" in ref.profile.lower():
            prof = "5" if "xq" in ref.profile.lower() else "4"
        # Standard Apple data rates for the profile (no forced bit budget, which made files huge).
        return ["-c:v", "prores_ks", "-profile:v", prof, "-pix_fmt", pix, "-vendor", "apl0"]
    if codec == "h264":
        args = ["-c:v", "libx264", "-preset", "slow", "-pix_fmt", pix if pix else "yuv420p"]
        if ref.bit_rate:
            args += ["-b:v", str(ref.bit_rate), "-maxrate", str(int(ref.bit_rate * 1.5)), "-bufsize", str(ref.bit_rate * 2)]
        else:
            args += ["-crf", "14"]
        if ref.profile:
            prof = ref.profile.lower().replace(" ", "")
            prof = {"high10": "high10", "high422": "high422", "high444": "high444"}.get(prof, prof.split("4:")[0] if "4:" in prof else prof)
            if prof in ("baseline", "main", "high", "high10", "high422", "high444"):
                args += ["-profile:v", prof]
        return args
    if codec == "hevc":
        return ["-c:v", "libx265", "-preset", "slow", "-crf", "14", "-pix_fmt", pix or "yuv420p", "-tag:v", "hvc1"]
    if codec == "dnxhd":
        args = ["-c:v", "dnxhd", "-pix_fmt", pix or "yuv422p"]
        if ref.bit_rate:
            args += ["-b:v", str(ref.bit_rate)]
        else:
            args += ["-profile:v", "dnxhr_hqx"]
        return args
    if codec in ("mpeg4", "mpeg2video", "mjpeg", "vp9", "av1"):
        return ["-c:v", codec if codec != "vp9" else "libvpx-vp9", "-q:v", "2", "-pix_fmt", pix]
    # Unknown codec: fall back to ProRes HQ. The caller warns the user and concat_copy
    # will have to re-wrap, so we only reach this for exotic formats.
    return ["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le"]


class FrameWriter:
    """Feed RGB frames in, get an encoded video file out. Frame rate and codec come from `ref`.

    A small thread feeds the encoder from a queue of 4 frames, so drawing and encoding overlap.
    `fast` / `threads` go to encoder_args. `enc_args` replaces the encoder arguments (the quick preview's
    x264); `tag_colors=False` leaves out the BT.709 tags (preview)."""

    QUEUE_FRAMES = 4

    def __init__(self, out_path: str, ref: MediaInfo, width: int, height: int, fast: bool = False,
                 threads: Optional[int] = None, enc_args: Optional[list] = None, tag_colors: bool = True):
        self.out_path = out_path
        self.width, self.height = width, height
        fps = f"{ref.fps.numerator}/{ref.fps.denominator}"
        colors = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709"] if tag_colors else []
        args = list(enc_args) if enc_args is not None else encoder_args(ref, fast=fast, threads=threads)
        if enc_args is not None and threads:
            args += ["-threads", str(int(threads))]
        cmd = [ffmpeg(), "-v", "error", "-nostdin", "-y",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width}x{height}", "-r", fps, "-i", "-",
               "-an", "-r", fps, *colors,
               *args, "-video_track_timescale", str(track_timescale(ref)),
               out_path]
        self._cmd = cmd
        self._proc = subprocess.Popen(cmd, stdin=subprocess.PIPE, stderr=subprocess.PIPE, **popen_flags())
        self.frames_written = 0
        self._q: queue.Queue = queue.Queue(self.QUEUE_FRAMES)
        self._error: Optional[BaseException] = None
        self._thread = threading.Thread(target=self._pump, daemon=True)
        self._thread.start()

    def _pump(self):
        assert self._proc.stdin is not None
        while True:
            data = self._q.get()
            if data is None:
                return
            if self._error is None:
                try:
                    self._proc.stdin.write(data)
                except (OSError, ValueError) as e:     # the encoder died: close() reports ffmpeg's own message
                    self._error = e

    def write(self, frame: np.ndarray):
        if frame.shape[0] != self.height or frame.shape[1] != self.width or frame.shape[2] != 3:
            raise ValueError(f"Frame is {frame.shape}, expected {self.height}x{self.width}x3")
        if self._error is not None:
            raise RuntimeError("The encoder stopped early: " + str(self._error))
        self._q.put(np.ascontiguousarray(frame, dtype=np.uint8).tobytes())
        self.frames_written += 1

    def abort(self):
        """Stop at once (cancel or error): kill the encoder, no checks."""
        try:
            self._q.put_nowait(None)
        except queue.Full:
            pass
        try:
            self._proc.kill()
            self._proc.communicate(timeout=5)
        except Exception:  # noqa: BLE001
            pass

    def close(self):
        self._q.put(None)
        self._thread.join()
        try:
            if self._proc.stdin:
                self._proc.stdin.close()
        except OSError:
            pass
        _, err = self._proc.communicate()
        log("ENCODE: " + " ".join(self._cmd))
        log(f"ENCODE wrote {self.frames_written} frames, rc={self._proc.returncode}")
        if err:
            log("ENCODE stderr: " + err.decode(errors="replace"))
        if self._proc.returncode != 0:
            raise RuntimeError("ffmpeg encoding failed:\n" + err.decode(errors="replace") + "\n" + " ".join(self._cmd))

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc, tb):
        if exc_type is not None:
            self.abort()        # an error or a cancel while drawing: do not wait for a half-fed encoder
            return False
        self.close()


def concat_copy(parts: list[str], out_path: str, strip_audio: bool = True):
    """Join video files end to end WITHOUT re-encoding (ffmpeg concat demuxer, -c copy).

    This is the heart of hard rule 2: the final comp's compressed frames are copied
    byte for byte into the output, so they cannot be altered by anything we do.
    """
    list_path = out_path + ".concat.txt"
    with open(list_path, "w", encoding="utf-8") as f:
        for p in parts:
            safe = str(Path(p).resolve()).replace("\\", "/").replace("'", "'\\''")
            f.write(f"file '{safe}'\n")
    cmd = [ffmpeg(), "-v", "error", "-nostdin", "-y", "-f", "concat", "-safe", "0", "-i", list_path,
           "-c", "copy", "-map", "0:v:0"]
    if strip_audio:
        cmd += ["-an"]
    cmd += ["-movflags", "+faststart", out_path]
    out = subprocess.run(cmd, capture_output=True, text=True, **popen_flags())
    log("CONCAT: " + " ".join(cmd))
    for p in parts:
        try:
            info = probe(p)
            log(f"CONCAT part {p}: {info.codec_name} {info.profile} {info.pix_fmt} {info.width}x{info.height} "
                f"{info.fps} {info.frame_count} frames")
        except Exception as e:  # noqa: BLE001
            log(f"CONCAT part {p}: could not probe: {e}")
    log(f"CONCAT rc={out.returncode} stderr: {out.stderr}")
    try:
        os.remove(list_path)
    except OSError:
        pass
    if out.returncode != 0:
        raise RuntimeError("ffmpeg concat failed:\n" + out.stderr)


def frame_hashes(path: str, start: int = 0, count: Optional[int] = None,
                 stop: Optional[threading.Event] = None, seek_fps: Optional[float] = None) -> list[str]:
    """MD5 of every decoded frame in a range. Used to prove the final comp part is identical.
    `stop` (an Event) kills the FFmpeg process early (cancel). `seek_fps`: jump straight to frame `start` (half a
    frame early) instead of decoding everything before it; the caller compares the result and falls back if unsure."""
    vf = None
    if count is not None and seek_fps and start > 0:
        cmd = [ffmpeg(), "-v", "error", "-nostdin", "-ss", f"{(start - 0.5) / seek_fps:.6f}", "-i", path, "-an",
               "-frames:v", str(count), "-f", "framemd5", "-"]
        return _run_hashes(cmd, stop)
    if count is not None:
        vf = f"select='between(n\\,{start}\\,{start + count - 1})',setpts=N/FRAME_RATE/TB"
    cmd = [ffmpeg(), "-v", "error", "-nostdin", "-i", path, "-an"]
    if vf:
        cmd += ["-vf", vf]
    cmd += ["-f", "framemd5", "-"]
    return _run_hashes(cmd, stop)


def _run_hashes(cmd: list, stop: Optional[threading.Event]) -> list[str]:
    proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, **popen_flags())
    while True:
        try:
            out_text, err_text = proc.communicate(timeout=0.2)
            break
        except subprocess.TimeoutExpired:
            if stop is not None and stop.is_set():
                proc.kill()
                proc.communicate()
                raise RuntimeError("Cancelled by user.")
    if proc.returncode != 0:
        log("HASH failed: " + " ".join(cmd) + "\n" + err_text)
        raise RuntimeError("framemd5 failed:\n" + err_text)
    hashes = []
    for line in out_text.splitlines():
        if line.startswith("#") or not line.strip():
            continue
        hashes.append(line.split(",")[-1].strip())
    if not hashes:      # rc 0 but no frames: keep FFmpeg's own words so the cause can be read in render.log
        log("HASH returned 0 frames: " + " ".join(cmd) + f"\n  stdout: {out_text.strip()[:500]!r}\n  stderr: {err_text.strip()[:1000]!r}")
    return hashes


def diagnose_file(path: str):
    """Write to render.log what FFmpeg really decodes from `path` (used when the tail check comes back empty):
    the frames it can decode, the streams, and any warning it prints. Never raises."""
    try:
        r = subprocess.run([ffmpeg(), "-v", "warning", "-nostdin", "-i", path, "-an", "-f", "null", "-"],
                           capture_output=True, text=True, timeout=300, **popen_flags())
        log(f"DIAG decode of {path}: rc={r.returncode} stderr: {r.stderr.strip()[-1500:]!r}")
        r = subprocess.run([ffprobe(), "-v", "error", "-count_frames", "-select_streams", "v:0", "-show_entries",
                            "stream=codec_name,nb_frames,nb_read_frames,avg_frame_rate,r_frame_rate,time_base,duration",
                            "-of", "default=nw=1", path], capture_output=True, text=True, timeout=300, **popen_flags())
        log("DIAG probe: " + r.stdout.strip().replace("\n", " ") + f" stderr: {r.stderr.strip()[-500:]!r}")
        r = subprocess.run([ffmpeg(), "-version"], capture_output=True, text=True, timeout=30, **popen_flags())
        log("DIAG ffmpeg: " + r.stdout.splitlines()[0] if r.stdout else "DIAG ffmpeg: ?")
    except Exception as e:  # noqa: BLE001
        log(f"DIAG failed: {e}")


def tail_hashes(path: str, start: int, count: int, fps: float, stop: Optional[threading.Event] = None,
                expect: Optional[list] = None) -> tuple[list[str], str]:
    """Frame hashes of frames start .. start+count-1, read three ways in turn until one gives `count` frames (and, when
    `expect` is given, the right ones): a seek (fast), the select filter, then every frame of the file sliced.
    The three behave the same in theory; FFmpeg builds differ in practice. Returns (hashes, which way worked or 'none')."""
    ways = [("seek", lambda: frame_hashes(path, start, count, stop, seek_fps=fps)),
            ("select", lambda: frame_hashes(path, start, count, stop)),
            ("all frames", lambda: frame_hashes(path, stop=stop)[start:start + count])]
    best: list[str] = []
    for name, way in ways:
        try:
            got = way()
        except RuntimeError as e:
            if "Cancelled" in str(e):
                raise
            log(f"HASH way '{name}' failed: {e}")
            continue
        log(f"HASH way '{name}': {len(got)} of {count} frames")
        if len(got) == count and (expect is None or got == expect):
            return got, name
        if len(got) > len(best):
            best = got
    return best, "none"
