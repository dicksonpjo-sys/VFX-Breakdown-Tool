"""Tests 2, 3 and 7 of the card: every choice, every preset and the quick preview, through the real CLI.

Each export must end 'Final comp section verified: identical' and have exactly plan + comp frames."""
import re
import subprocess
from pathlib import Path

import pytest

from breakdown_tool import cli, media
from breakdown_tool.media import frame_hashes, probe

SEED = ["--template", "A", "--seed", "42"]


def run_cli(shot, *args, capsys, expect=0):
    rc = cli.main([str(shot), *args])
    out = capsys.readouterr().out
    assert rc == expect, out
    return out


def export_ok(out):
    assert "Final comp section verified: identical" in out, out
    plan = int(re.search(r"Breakdown part: (\d+) frames", out).group(1))
    comp = int(re.search(r"final comp (\d+) frames", out).group(1))
    total = int(re.search(r"Total (\d+) frames", out).group(1))
    assert total == plan + comp, out
    return plan, comp



CHOICES = (
    [f"wipe_shape_choice={s},wipe_move_choice={d}" for s in ("hard", "soft", "angled", "grading")
     for d in ("ltr", "rtl", "ttb", "btt")]
    + ["movement_choice=slide", "movement_choice=scale", "pacing_preset=fast", "pacing_preset=slow",
       "pacing_preset=custom", "teaser_on=true", "ending_on=false", "diff_flash_on=false", "label_bar_on=true"]
)


@pytest.mark.parametrize("choice", CHOICES)
def test_each_choice_alone(shot_dir, tmp_path, capsys, choice):
    sets = [x for kv in choice.split(",") for x in ("--set", kv)]
    export_ok(run_cli(shot_dir, *SEED, "--preset", "clean", *sets, "--out", str(tmp_path / "o.mov"), capsys=capsys))


def test_skip_tiny(shot_dir, tmp_path, capsys):
    out = run_cli(shot_dir, *SEED, "--preset", "clean", "--set", "skip_tiny_on=true", "--dry-run", capsys=capsys)
    assert "Skipped 'dust_fix'" in out and "0.3" in out
    out = run_cli(shot_dir, *SEED, "--preset", "clean", "--set", "skip_tiny_on=true", "--out", str(tmp_path / "o.mov"),
                  capsys=capsys)
    export_ok(out)
    assert "skipped asset 'dust_fix'" in (tmp_path / "render.log").read_text(encoding="utf-8")


@pytest.mark.parametrize("preset", ["clean", "clear", "show", "quick"])
@pytest.mark.parametrize("template", ["A", "D", "E", "F"])
def test_each_preset_each_template(shot_dir, tmp_path, capsys, preset, template):
    export_ok(run_cli(shot_dir, "--template", template, "--seed", "7", "--preset", preset,
                      "--out", str(tmp_path / "o.mov"), capsys=capsys))


@pytest.mark.parametrize("template", ["B", "C", "G"])
def test_remaining_templates(shot_dir, tmp_path, capsys, template):
    export_ok(run_cli(shot_dir, "--template", template, "--seed", "7", "--preset", "clear",
                      "--out", str(tmp_path / "o.mov"), capsys=capsys))


@pytest.mark.parametrize("movement", ["slide", "scale"])
@pytest.mark.parametrize("template", ["A", "D", "E", "F"])
def test_everything_on(shot_dir, tmp_path, capsys, movement, template):
    sets = ["teaser_on=true", "ending_on=true", "diff_flash_on=true", "label_bar_on=true", "skip_tiny_on=true",
            f"movement_choice={movement}", "pacing_preset=normal"]
    args = [x for kv in sets for x in ("--set", kv)]
    export_ok(run_cli(shot_dir, "--template", template, "--seed", "9", *args, "--out", str(tmp_path / "o.mov"),
                      capsys=capsys))


def test_bad_set_is_refused(shot_dir, capsys):
    run_cli(shot_dir, "--set", "nonsense=1", "--dry-run", capsys=capsys, expect=2)
    run_cli(shot_dir, "--set", "teaser_on=maybe", "--dry-run", capsys=capsys, expect=2)


def test_preview_file(shot_dir, tmp_path, capsys):
    """--preview writes the mp4 next to the export, h264 yuv420p 24 fps, half size, and leaves the export alone."""
    export = tmp_path / "BREAKDOWN" / "comp_v001_breakdown_v001.mov"
    export.parent.mkdir()
    out = run_cli(shot_dir, *SEED, "--preset", "clear", "--out", str(export), capsys=capsys)
    plan, comp = export_ok(out)
    before = frame_hashes(str(export))
    pv = tmp_path / "BREAKDOWN" / "p.mp4"
    out = run_cli(shot_dir, *SEED, "--preset", "clear", "--preview", "--out", str(pv), capsys=capsys)
    info = probe(pv)
    assert (info.codec_name, info.pix_fmt, info.fps_float) == ("h264", "yuv420p", 24.0)
    assert (info.width, info.height) == (320, 180)
    assert info.frame_count == plan + comp
    assert frame_hashes(str(export)) == before
    assert "Note:" not in out


def test_preview_default_name_and_sizes(shot_dir, capsys):
    from breakdown_tool.preview_file import default_preview_path, preview_size
    from tests.conftest import load
    assert preview_size(1920, 1080) == (960, 540)
    assert preview_size(3840, 2160) == (1920, 1080)
    assert preview_size(2048, 858) == (1024, 428)
    shot = load(shot_dir)
    d = shot_dir / "BREAKDOWN"
    assert Path(default_preview_path(shot, d)).name == "comp_v001_breakdown_v001_preview.mp4"
    assert Path(default_preview_path(shot, d, "clean")).name == "comp_v001_breakdown_v001_preview_clean.mp4"


def test_skip_tiny_same_in_preview_and_export(shot_dir, tmp_path, capsys):
    """The quick preview must skip exactly the assets the export skips (and not crash)."""
    args = [*SEED, "--preset", "clean", "--set", "skip_tiny_on=true"]
    exp = run_cli(shot_dir, *args, "--dry-run", capsys=capsys)
    prev = run_cli(shot_dir, *args, "--preview", "--out", str(tmp_path / "p.mp4"), capsys=capsys)
    skipped = lambda t: re.findall(r"Skipped '([^']+)': only ([\d.]+) %", t)
    assert skipped(exp) == skipped(prev) == [("dust_fix", "0.3")]
    from tests.conftest import load
    from breakdown_tool.preview_file import preview_size
    from breakdown_tool.settings import Settings
    from breakdown_tool.templates import build_plan
    shot = load(shot_dir)
    st = Settings(skip_tiny_on=True)
    a = build_plan(shot, seed=5, template="A", settings=st)
    b = build_plan(shot, seed=5, template="A", settings=st, size=preview_size(shot.width, shot.height))
    assert a.skipped == b.skipped and a.asset_order == b.asset_order
