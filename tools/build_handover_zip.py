"""Builds the handover ZIP for a Windows PC:  dist/VFX_Breakdown_Tool_v0.3.zip

    python tools/build_handover_zip.py

Layout inside the ZIP:
    README.txt                     (the beginner guide, outside the program folder)
    VFXBreakdownTool/
        run_windows.bat, VFXBreakdownTool.py, requirements.txt, README.md
        breakdown_tool/*.py, tools/make_test_shot.py, wheels/*.whl, bin/PUT_FFMPEG_HERE.txt

.bat and .txt files are written with Windows (CRLF) line endings.
"""
import re
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from breakdown_tool import __version__  # noqa: E402

NAME = f"VFX_Breakdown_Tool_v{__version__}.zip"
PROGRAM = "VFXBreakdownTool"


def crlf(data: bytes) -> bytes:
    return re.sub(rb"\r?\n", b"\r\n", data)


def collect() -> list[tuple[Path, str]]:
    """(source file, path inside the ZIP) for everything that ships."""
    items: list[tuple[Path, str]] = [(ROOT / "README.txt", "README.txt")]
    prog = [
        "run_windows.bat", "VFXBreakdownTool.py", "requirements.txt", "README.md",
        "tools/make_test_shot.py", "bin/PUT_FFMPEG_HERE.txt", "test_presets.bat", "test_direction.bat",
    ]
    items += [(ROOT / p, f"{PROGRAM}/{p}") for p in prog]
    items += [(p, f"{PROGRAM}/breakdown_tool/{p.name}") for p in sorted((ROOT / "breakdown_tool").glob("*.py"))]
    items += [(p, f"{PROGRAM}/wheels/{p.name}") for p in sorted((ROOT / "wheels").glob("*.whl"))]
    return items


def main() -> int:
    items = collect()
    missing = [str(s) for s, _ in items if not s.exists()]
    if missing:
        print("Missing files:\n  " + "\n  ".join(missing))
        return 1
    if not any(a.endswith(".whl") for _, a in items):
        print("Warning: no wheels found in wheels/ (the offline install will not work).")
    out = ROOT / "dist" / NAME
    out.parent.mkdir(exist_ok=True)
    if out.exists():
        out.unlink()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for src, arc in items:
            data = src.read_bytes()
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
