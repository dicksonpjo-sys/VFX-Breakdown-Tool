"""The handover ZIP (card 7): built with DUMMY exe files (clearly marked) because the real FFmpeg build cannot be fetched
in the build session. Checks the tree, the sha256 note, CRLF, the single Python link and that the unzipped copy imports."""
import hashlib
import os
import re
import subprocess
import sys
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
PY_LINK = "https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe"


def dummy_ffmpeg(d: Path):
    d.mkdir()
    (d / "ffmpeg.exe").write_bytes(b"DUMMY TEST FILE, NOT FFMPEG ffmpeg version 7.1-essentials_build-test --enable-libx264")
    (d / "ffprobe.exe").write_bytes(b"DUMMY TEST FILE, NOT FFPROBE")
    (d / "LICENSE").write_text("dummy licence text\n")


def test_zip_tree_and_import(tmp_path):
    ff = tmp_path / "ff"
    dummy_ffmpeg(ff)
    out = tmp_path / "z.zip"
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "build_handover_zip.py"), "--ffmpeg-dir", str(ff), "--out", str(out)],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    z = zipfile.ZipFile(out)
    names = set(z.namelist())
    for need in ("README.txt", "VFXBreakdownTool/run_windows.bat", "VFXBreakdownTool/bin/ffmpeg.exe", "VFXBreakdownTool/bin/ffprobe.exe",
                 "VFXBreakdownTool/bin/FFMPEG_LICENSE.txt", "VFXBreakdownTool/bin/FFMPEG_SOURCE.txt",
                 "VFXBreakdownTool/breakdown_tool/ui/preview_player.py", "VFXBreakdownTool/breakdown_tool/fonts/Inter-Regular.ttf",
                 "VFXBreakdownTool/breakdown_tool/ui/letterbox.py",
                 "VFXBreakdownTool/check_ffmpeg.bat", "VFXBreakdownTool/tools/check_ffmpeg.py", "VFXBreakdownTool/tools/make_test_shot.py",
                 "VFXBreakdownTool/breakdown_tool/assets/app_icon.ico", "VFXBreakdownTool/breakdown_tool/assets/app_icon.png",
                 "VFXBreakdownTool/breakdown_tool/assets/releases.json", "VFXBreakdownTool/breakdown_tool/assets/developer.json"):
        assert need in names, need
    assert not any("PUT_FFMPEG_HERE" in n for n in names)
    note = z.read("VFXBreakdownTool/bin/FFMPEG_SOURCE.txt").decode()
    for exe in ("ffmpeg.exe", "ffprobe.exe"):
        assert hashlib.sha256(z.read(f"VFXBreakdownTool/bin/{exe}")).hexdigest() in note
    for info in z.infolist():     # .exe files are compressed (the real ffmpeg.exe shrinks a lot); only wheels are stored
        if info.filename.endswith(".exe"):
            assert info.compress_type == zipfile.ZIP_DEFLATED, info.filename
        if info.filename.endswith(".whl"):
            assert info.compress_type == zipfile.ZIP_STORED, info.filename
    assert b"\r\n" in z.read("VFXBreakdownTool/run_windows.bat") and b"\n" not in z.read("README.txt").replace(b"\r\n", b"")
    unz = tmp_path / "unz"
    z.extractall(unz)
    env = dict(os.environ, QT_QPA_PLATFORM="offscreen")
    code = "import breakdown_tool.ui.window, breakdown_tool.cli; print('imports ok')"
    r = subprocess.run([sys.executable, "-I", "-c", f"import sys; sys.path.insert(0, r'{unz / 'VFXBreakdownTool'}'); {code}"],
                       capture_output=True, text=True, env=env)
    assert "imports ok" in r.stdout, r.stdout + r.stderr


def test_refuses_without_ffmpeg_or_libx264(tmp_path):
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "build_handover_zip.py"), "--ffmpeg-dir", str(tmp_path), "--out", str(tmp_path / "x.zip")],
                       capture_output=True, text=True)
    assert r.returncode == 1 and "not found" in r.stdout
    ff = tmp_path / "ff"
    dummy_ffmpeg(ff)
    (ff / "ffmpeg.exe").write_bytes(b"no encoder here")
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "build_handover_zip.py"), "--ffmpeg-dir", str(ff), "--out", str(tmp_path / "x.zip")],
                       capture_output=True, text=True)
    assert r.returncode == 1 and "libx264" in r.stdout


def test_one_python_link_everywhere():
    for f in ("README.md", "README.txt", "run_windows.bat"):
        links = set(re.findall(r"https://www\.python\.org/[^\s\"'`),]+", (ROOT / f).read_text()))
        assert links == {PY_LINK}, (f, links)


def _note(tmp_path, *extra):
    ff = tmp_path / "ff"
    dummy_ffmpeg(ff)
    out = tmp_path / "z.zip"
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "build_handover_zip.py"), "--ffmpeg-dir", str(ff), "--out", str(out), *extra],
                       capture_output=True, text=True)
    assert r.returncode == 0, r.stdout + r.stderr
    return zipfile.ZipFile(out).read("VFXBreakdownTool/bin/FFMPEG_SOURCE.txt").decode().replace("\r\n", "\n")


def test_ffmpeg_source_option(tmp_path):
    (tmp_path / "a").mkdir()
    (tmp_path / "b").mkdir()
    default = _note(tmp_path / "a")
    assert "gyan.dev" in default and "GPL v3" in default
    url = "https://github.com/BtbN/FFmpeg-Builds/releases (ffmpeg-master-latest-win64-gpl.zip, GPL with libx264)"
    note = _note(tmp_path / "b", "--ffmpeg-source", url)
    assert f"Taken from:   {url}" in note and "BtbN" in note and "gyan.dev" not in note
    assert "GPL v3" in note and "ffmpeg.org/download.html#get-sources" in note
