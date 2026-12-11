"""check_ffmpeg.py writes its report and (on Linux) the five list ways all match the comp."""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def test_check_ffmpeg_writes_report_and_all_ways_match(tmp_path):
    out = tmp_path / "ffmpeg_check.txt"
    r = subprocess.run([sys.executable, str(ROOT / "tools" / "check_ffmpeg.py"), "--out", str(out)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr
    assert "Done: send ffmpeg_check.txt to the Desk" in r.stdout
    text = out.read_text(encoding="utf-8")
    assert "sys.platform" in text and "os.cpu_count()" in text and "ffmpeg version" in text
    assert re.search(r"nb_read_frames=24", text) and re.search(r"nb_read_frames=48", text)
    assert "original: 24 hashes" in text
    ways = re.findall(r"^way (\d) .*\[list\] MATCHES comp: (yes|no)$", text, re.M)
    assert [w for w, _ in ways] == ["1", "2", "3", "4", "5"] and all(v == "yes" for _, v in ways), ways
    assert "ONE STRING" in text


def test_bat_runs_the_tool():
    bat = (ROOT / "check_ffmpeg.bat").read_text()
    assert "tools\\check_ffmpeg.py" in bat and "ffmpeg_check.txt" in bat
