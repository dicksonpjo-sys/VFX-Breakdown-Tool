"""Builds the handover ZIP for a Windows PC:  dist/VFX_Breakdown_Tool_v<version>.zip

    python tools/build_handover_zip.py --ffmpeg-dir <folder>

<folder> holds the Windows 64-bit "release essentials" FFmpeg build from gyan.dev (the exe files are too big for git):
ffmpeg.exe, ffprobe.exe and the build's licence file (LICENSE or LICENSE.txt). The folder itself or its "bin" sub-folder
may hold the exe files. The script refuses to build without them, and without libx264 in ffmpeg.exe (the quick preview
needs it). It writes bin/FFMPEG_SOURCE.txt (where the build came from, its version, the sha256 of both exe files and
where its source code is offered) and bin/FFMPEG_LICENSE.txt into the ZIP.

Layout inside the ZIP:
    README.txt                     (the beginner guide, outside the program folder)
    VFXBreakdownTool/
        run_windows.bat, VFXBreakdownTool.py, requirements.txt, README.md, test_*.bat
        breakdown_tool/**/*.py, breakdown_tool/fonts/*, breakdown_tool/assets/*, tools/make_test_shot.py, check_ffmpeg.bat, tools/check_ffmpeg.py, wheels/*.whl
        bin/ffmpeg.exe, ffprobe.exe, FFMPEG_LICENSE.txt, FFMPEG_SOURCE.txt

.bat and .txt files are written with Windows (CRLF) line endings.
"""
import argparse
import hashlib
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from breakdown_tool import __version__  # noqa: E402

NAME = f"VFX_Breakdown_Tool_v{__version__}.zip"
PROGRAM = "VFXBreakdownTool"
BUILD_URL = "https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip"
SOURCE_URLS = ["https://www.gyan.dev/ffmpeg/builds/ (the build's page, with its configuration)",
               "https://ffmpeg.org/download.html#get-sources (the FFmpeg source code)"]


def crlf(data: bytes) -> bytes:
    return re.sub(rb"\r?\n", b"\r\n", data)


def find_ffmpeg(folder: Path) -> tuple[Path, Path, Path | None]:
    """(ffmpeg.exe, ffprobe.exe, licence file or None) in `folder`, or its bin sub-folder; raises if the exe files are missing."""
    for base in (folder, folder / "bin"):
        if (base / "ffmpeg.exe").is_file() and (base / "ffprobe.exe").is_file():
            lic = next((p for d in (base, base.parent, folder) for n in ("LICENSE", "LICENSE.txt", "license.txt")
                        for p in [d / n] if p.is_file()), None)
            return base / "ffmpeg.exe", base / "ffprobe.exe", lic
    raise FileNotFoundError(f"ffmpeg.exe and ffprobe.exe not found in {folder} (or {folder / 'bin'})")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def ffmpeg_version(exe: Path) -> str:
    m = re.search(rb"ffmpeg version (\S+)", exe.read_bytes())
    return m.group(1).decode("ascii", "replace") if m else "unknown (not found in the file)"


def source_note(ffmpeg: Path, ffprobe: Path, source: str | None = None) -> str:
    """`source` (from --ffmpeg-source, a text or a URL) replaces the default gyan.dev text; the GPL v3 line stays."""
    what = "the Windows 64-bit 'release essentials' build from gyan.dev" if not source else "a Windows 64-bit FFmpeg build (see 'Taken from')"
    urls = SOURCE_URLS if not source else [f"{source} (the build's page, with its configuration)", SOURCE_URLS[1]]
    lines = ["FFmpeg inside this tool", "",
             f"What it is:   {what}",
             f"Taken from:   {source or BUILD_URL}",
             f"Version:      {ffmpeg_version(ffmpeg)}",
             f"sha256 ffmpeg.exe:   {sha256(ffmpeg)}",
             f"sha256 ffprobe.exe:  {sha256(ffprobe)}",
             "Licence:      FFMPEG_LICENSE.txt (this build is GPL v3 because it includes libx264)",
             "Source code is offered at:"]
    return "\n".join(lines + [f"  {u}" for u in urls]) + "\n"


def collect(ffmpeg_dir: Path, ffmpeg_source: str | None = None) -> list[tuple[Path | bytes, str]]:
    """(source file or bytes, path inside the ZIP) for everything that ships."""
    ffmpeg, ffprobe, lic = find_ffmpeg(ffmpeg_dir)
    if b"libx264" not in ffmpeg.read_bytes():
        raise ValueError("ffmpeg.exe has no libx264 (the quick preview needs it). Use the gyan.dev 'release essentials' build.")
    if lic is None:
        raise FileNotFoundError(f"The FFmpeg build's licence file (LICENSE) is not in {ffmpeg_dir}.")
    items: list[tuple] = [(ROOT / "README.txt", "README.txt")]
    prog = ["run_windows.bat", "VFXBreakdownTool.py", "requirements.txt", "README.md", "tools/make_test_shot.py",
            "test_presets.bat", "test_direction.bat", "check_ffmpeg.bat", "tools/check_ffmpeg.py"]
    items += [(ROOT / p, f"{PROGRAM}/{p}") for p in prog]
    pkg = ROOT / "breakdown_tool"
    items += [(p, f"{PROGRAM}/breakdown_tool/{p.relative_to(pkg).as_posix()}")
              for p in sorted(pkg.rglob("*")) if p.is_file() and "__pycache__" not in p.parts and p.suffix in (".py", ".ttf", ".txt", ".png", ".ico", ".json")]
    items += [(p, f"{PROGRAM}/wheels/{p.name}") for p in sorted((ROOT / "wheels").glob("*.whl"))]
    items += [(ffmpeg, f"{PROGRAM}/bin/ffmpeg.exe"), (ffprobe, f"{PROGRAM}/bin/ffprobe.exe"),
              (lic, f"{PROGRAM}/bin/FFMPEG_LICENSE.txt"), (source_note(ffmpeg, ffprobe, ffmpeg_source).encode("utf-8"), f"{PROGRAM}/bin/FFMPEG_SOURCE.txt")]
    return items


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--ffmpeg-dir", required=True, type=Path, help="folder with ffmpeg.exe, ffprobe.exe and the licence file")
    ap.add_argument("--ffmpeg-source", default=None, metavar="TEXT_OR_URL",
                    help="where the FFmpeg build came from, written into FFMPEG_SOURCE.txt (default: the gyan.dev text)")
    ap.add_argument("--out", type=Path, default=ROOT / "dist" / NAME, help="where to write the ZIP")
    a = ap.parse_args(argv)
    try:
        items = collect(a.ffmpeg_dir, a.ffmpeg_source)
    except (FileNotFoundError, ValueError) as e:
        print("Cannot build:", e)
        return 1
    missing = [str(s) for s, _ in items if isinstance(s, Path) and not s.exists()]
    if missing:
        print("Missing files:\n  " + "\n  ".join(missing))
        return 1
    if not any(arc.endswith(".whl") for _, arc in items):
        print("Warning: no wheels found in wheels/ (the offline install will not work).")
    out = a.out
    out.parent.mkdir(parents=True, exist_ok=True)
    if out.exists():
        out.unlink()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for src, arc in items:
            data = src if isinstance(src, bytes) else src.read_bytes()
            if arc.endswith((".bat", ".txt")):
                data = crlf(data)
            info = zipfile.ZipInfo(arc, date_time=(2026, 1, 1, 0, 0, 0))
            info.compress_type = zipfile.ZIP_STORED if arc.endswith(".whl") else zipfile.ZIP_DEFLATED
            info.external_attr = 0o644 << 16
            z.writestr(info, data)
    print(f"Built {out}")
    print(f"Size: {out.stat().st_size / 1e6:.1f} MB ({len(items)} files)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
