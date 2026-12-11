"""One-run FFmpeg diagnostic for a Windows PC (check_ffmpeg.bat). Writes ffmpeg_check.txt next to the .bat.

    python tools/check_ffmpeg.py [--out PATH]

It makes a 24-frame ProRes part and comp in a temp folder, joins them like media.concat_copy, then reads the comp's
frame hashes back out of the joined file five ways (as a Popen list, like the tool does, and again as one string) and
says for each whether it MATCHES the comp. Offline. Imports only media.ffmpeg() / ffprobe() / _POPEN_FLAGS (and numpy, to draw frames)."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
import numpy as np  # noqa: E402
from breakdown_tool import media  # noqa: E402

N = 24
LINES: list[str] = []


def put(text: str = ""):
    LINES.append(text)


def run(label: str, cmd, as_string: bool = False, quiet_out: bool = False):
    """Run one command the way the tool does (Popen, text=True, no console window) and write everything down."""
    shown = subprocess.list2cmdline(cmd) if not isinstance(cmd, str) else cmd
    put(f"--- {label}")
    put(f"command{' (one string)' if as_string else ' (list)'}: {shown}")
    arg = subprocess.list2cmdline(cmd) if as_string else cmd
    try:
        p = subprocess.Popen(arg, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True, shell=False, **media._POPEN_FLAGS)
        out, err = p.communicate()
        rc = p.returncode
    except Exception as e:  # noqa: BLE001
        put(f"could not run: {type(e).__name__}: {e}")
        return None, "", str(e)
    put(f"return code: {rc}")
    put("stdout:" + (" (not shown, parsed below)" if quiet_out else ""))
    if not quiet_out:
        put(out.rstrip())
    put("stderr:")
    put(err.rstrip())
    return rc, out, err


def hashes_of(out: str) -> list[str]:
    return [ln.split(",")[-1].strip() for ln in out.splitlines() if ln.strip() and not ln.startswith("#")]


def report_hashes(name: str, out: str, original: list[str], take_last: int | None = None):
    h = hashes_of(out)
    if take_last:
        h = h[-take_last:]
    put(f"{name}: {len(h)} hashes")
    for x in h:
        put("  " + x)
    put(f"{name} MATCHES comp: {'yes' if h == original and len(h) == N else 'no'}")


def where_comp_starts(label: str, ff: str, path: str, original: list[str]):
    """(g) Hash every frame of `path`; say how many there are and where the comp's frames start inside the list."""
    _, out, _ = run(f"framemd5 of {label}, all frames", [ff, "-v", "error", "-nostdin", "-i", path, "-an", "-f", "framemd5", "-"], quiet_out=True)
    h = hashes_of(out or "")
    put(f"{label}: {len(h)} frames in total")
    pos = h.index(original[0]) if original and original[0] in h else None
    put(f"{label}: first comp hash is at position {pos if pos is not None else 'not found'} (expected {N})")
    if pos is not None:
        put(f"{label}: the {N} frames from there match the comp in order: {'yes' if h[pos:pos + N] == original else 'no'}; "
            f"frames after them: {len(h) - pos - N}")


def piped_part(ff: str, fp: str, path: str):
    """(g) Encode a part the way the tool really does (FrameWriter): rgb24 frames piped on stdin, -r 24/1 before and after -i -."""
    W, H = 1920, 1080
    cmd = [ff, "-v", "error", "-nostdin", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "24/1", "-i", "-",
           "-an", "-r", "24/1", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709",
           "-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", "-vendor", "apl0", "-video_track_timescale", "12288", path]
    put("--- encode part_piped.mov the way the tool does (rawvideo rgb24 on stdin, 24 numpy-drawn frames)")
    put("command (list): " + subprocess.list2cmdline(cmd))
    x = np.linspace(0, 255, W, dtype=np.uint8)[None, :]
    try:
        p = subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, **media._POPEN_FLAGS)
        for i in range(N):
            fr = np.zeros((H, W, 3), np.uint8)
            fr[:, :, 0] = x
            fr[:, :, 1] = (i * 10) % 256
            fr[:, :, 2] = np.linspace(0, 255, H, dtype=np.uint8)[:, None]
            p.stdin.write(fr.tobytes())
        p.stdin.close()
        _, err = p.communicate()
        put(f"frames written: {N}   return code: {p.returncode}\nstderr:\n{err.decode(errors='replace').rstrip()}")
    except Exception as e:  # noqa: BLE001
        put(f"could not run: {type(e).__name__}: {e}")
        return
    run("ffprobe -count_frames part_piped.mov", [fp, "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries",
                                                  "stream=nb_read_frames", "-of", "default=nw=1", path])
    _, out, _ = run("framemd5 of part_piped.mov, all frames", [ff, "-v", "error", "-nostdin", "-i", path, "-an", "-f", "framemd5", "-"], quiet_out=True)
    n = len(hashes_of(out or ""))
    put(f"part_piped.mov: {n} frames decoded (expected {N}){'' if n == N else '   <-- OFF BY ' + str(n - N)}")


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    out_path = Path(argv[argv.index("--out") + 1]) if "--out" in argv else ROOT / "ffmpeg_check.txt"
    ff, fp = media.ffmpeg(), media.ffprobe()
    put(f"VFX Breakdown Tool FFmpeg check, {time.strftime('%Y-%m-%d %H:%M:%S')}")
    put(f"sys.platform: {sys.platform}   os.cpu_count(): {os.cpu_count()}   python: {sys.version.split()[0]}")
    put(f"ffmpeg: {ff}\nffprobe: {fp}")
    for tool in (ff, fp):
        _, out, _ = run(f"{Path(tool).name} -version", [tool, "-version"], quiet_out=True)
        put("\n".join((out or "").splitlines()[:3]))
    with tempfile.TemporaryDirectory(prefix="ffcheck_") as d:
        part, comp, joined = (os.path.join(d, n) for n in ("part.mov", "comp.mov", "joined.mov"))
        enc = ["-c:v", "prores_ks", "-profile:v", "3", "-pix_fmt", "yuv422p10le", "-vendor", "apl0", "-r", "24",
               "-video_track_timescale", "12288"]
        for path, src in ((part, "testsrc2"), (comp, "rgbtestsrc")):
            run(f"make {Path(path).name} ({N} frames, 1920x1080, ProRes HQ)",
                [ff, "-v", "error", "-nostdin", "-y", "-f", "lavfi", "-i", f"{src}=s=1920x1080:r=24", "-frames:v", str(N), *enc, path])
        lst = joined + ".concat.txt"
        with open(lst, "w", encoding="utf-8") as f:       # same list file and flags as media.concat_copy
            for p in (part, comp):
                f.write("file '" + str(Path(p).resolve()).replace("\\", "/").replace("'", "'\\''") + "'\n")
        run("join part + comp, -c copy (like media.concat_copy)",
            [ff, "-v", "error", "-nostdin", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", "-map", "0:v:0", "-an",
             "-movflags", "+faststart", joined])
        for p in (comp, joined):
            run(f"ffprobe -count_frames {Path(p).name}",
                [fp, "-v", "error", "-select_streams", "v:0", "-count_frames", "-show_entries", "stream=nb_read_frames", "-of",
                 "default=nw=1", p])
        base = [ff, "-v", "error", "-nostdin"]
        tail = ["-f", "framemd5", "-"]
        _, out, _ = run("framemd5 of comp.mov, all frames (the original hashes)", [*base, "-i", comp, "-an", *tail], quiet_out=True)
        original = hashes_of(out or "")
        put(f"original: {len(original)} hashes")
        for x in original:
            put("  " + x)
        ways = [
            ("1 select with quotes (the tool's way)", [*base, "-i", joined, "-an", "-vf", f"select='between(n\\,{N}\\,{2 * N - 1})',setpts=N/FRAME_RATE/TB", *tail], None),
            ("2 select without quotes", [*base, "-i", joined, "-an", "-vf", f"select=between(n\\,{N}\\,{2 * N - 1}),setpts=N/FRAME_RATE/TB", *tail], None),
            ("3 select gte, no setpts", [*base, "-i", joined, "-an", "-vf", f"select=gte(n\\,{N})", *tail], None),
            ("4 seek (-ss before -i)", [*base, "-ss", "0.979167", "-i", joined, "-an", "-frames:v", str(N), *tail], None),
            ("5 all frames, then the last 24", [*base, "-i", joined, "-an", *tail], N),
        ]
        for as_string in (False, True):
            put("")
            put("===== " + ("the same five ways, each command passed as ONE STRING (list2cmdline, shell=False)" if as_string
                            else "five ways, each command passed as a LIST (like media.frame_hashes)"))
            if as_string and sys.platform != "win32":
                put("skipped: a command string with shell=False only works on Windows; on this system the list runs above are the test.")
                continue
            for name, cmd, last in ways:
                rc, out, _ = run(f"way {name}" + (" [string]" if as_string else " [list]"), cmd, as_string=as_string, quiet_out=True)
                report_hashes(f"way {name}" + (" [string]" if as_string else " [list]"), out or "", original, last)
        put("")
        run("ffmpeg -v info -i joined.mov -f null -", [ff, "-v", "info", "-nostdin", "-i", joined, "-f", "null", "-"])
        put("")
        put("===== (g) where does the comp start?")
        _, out, _ = run("framemd5 of part.mov alone", [*base, "-i", part, "-an", *tail], quiet_out=True)
        put(f"part.mov decoded alone: {len(hashes_of(out or ''))} frames (expected {N})")
        where_comp_starts("joined.mov", ff, joined, original)
        piped = os.path.join(d, "part_piped.mov")
        piped_part(ff, fp, piped)
        if os.path.exists(piped):
            lst2 = os.path.join(d, "joined_piped.mov") + ".concat.txt"
            with open(lst2, "w", encoding="utf-8") as f:
                for p in (piped, comp):
                    f.write("file '" + str(Path(p).resolve()).replace("\\", "/").replace("'", "'\\''") + "'\n")
            jp = os.path.join(d, "joined_piped.mov")
            run("join part_piped + comp, -c copy", [ff, "-v", "error", "-nostdin", "-y", "-f", "concat", "-safe", "0", "-i", lst2, "-c", "copy",
                                                      "-map", "0:v:0", "-an", "-movflags", "+faststart", jp])
            if os.path.exists(jp):
                where_comp_starts("joined_piped.mov", ff, jp, original)
    out_path.write_text("\n".join(LINES) + "\n", encoding="utf-8")
    print(f"Done: send {out_path.name} to the Desk")
    return 0


if __name__ == "__main__":
    sys.exit(main())
