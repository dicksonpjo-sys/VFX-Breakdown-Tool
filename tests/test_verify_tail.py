"""The tail check (is the final comp inside the export, frame for frame) must give the same exact answer with every
FFmpeg build. Runs with the FFmpeg on PATH, and again with a second build when VFX_TEST_FFMPEG_ALT names one
(for example the BtbN ffmpeg-master build the handover ZIP carries)."""
import os
import subprocess

import pytest

from breakdown_tool import media
from breakdown_tool.media import concat_copy, frame_hashes, probe, tail_hashes


def _builds():
    yield "PATH", None
    alt = os.environ.get("VFX_TEST_FFMPEG_ALT")
    if alt and os.path.exists(alt):
        yield "ALT", alt


@pytest.fixture(scope="module")
def joined(shot_dir, tmp_path_factory):
    """An export-shaped file: a re-encoded breakdown part followed by the untouched comp (concat, copy)."""
    d = tmp_path_factory.mktemp("tail dir with spaces")
    comp = str(next((shot_dir / "OUTPUT").glob("comp_v*.mov")))
    plate = str(next((shot_dir / "INPUT").glob("plate_v*.mov")))
    info = probe(comp)
    part = str(d / "part.mov")
    subprocess.run([media.ffmpeg(), "-v", "error", "-y", "-i", plate, "-an", *media.encoder_args(info), part], check=True)
    out = str(d / "out.mov")
    concat_copy([part, comp], out)
    return comp, out, probe(part).frame_count, info


@pytest.mark.parametrize("name,alt", list(_builds()))
def test_tail_hashes_exact(joined, monkeypatch, name, alt):
    comp, out, n_part, info = joined
    if alt:
        monkeypatch.setattr(media, "ffmpeg", lambda: alt)
    orig = frame_hashes(comp)
    assert len(orig) == info.frame_count
    got, how = tail_hashes(out, n_part, len(orig), info.fps_float, expect=orig)
    assert got == orig, how
    assert how in ("seek", "select", "all frames")


def test_zero_frames_is_not_a_mismatch(joined, monkeypatch, tmp_path):
    """If FFmpeg hands over nothing, tail_hashes says so (empty list, 'none') and logs why; it does not invent a mismatch."""
    comp, out, n_part, info = joined
    monkeypatch.setattr(media, "frame_hashes", lambda *a, **k: [])
    media.LOG_PATH = str(tmp_path / "render.log")
    got, how = tail_hashes(out, n_part, 72, info.fps_float, expect=None)
    assert got == [] and how == "none"
    assert "'seek': 0 of 72" in (tmp_path / "render.log").read_text()
    media.LOG_PATH = None
