"""One-run FFmpeg diagnostic for a Windows PC (check_ffmpeg.bat). Writes ffmpeg_check.txt next to the .bat.

    python tools/check_ffmpeg.py [--out PATH]

It makes a 24-frame ProRes part and comp in a temp folder, joins them like media.concat_copy, then reads the comp's
frame hashes back out of the joined file five ways (as a Popen list, like the tool does, and again as one string) and
says for each whether it MATCHES the comp. Offline. Imports only media.ffmpeg() / ffprobe() / _POPEN_FLAGS."""
from __future__ import annotations

import os
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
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
    out_path.write_text("\n".join(LINES) + "\n", encoding="utf-8")
    print(f"Done: send {out_path.name} to the Desk")
    return 0


if __name__ == "__main__":
    sys.exit(main())
