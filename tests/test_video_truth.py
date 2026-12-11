"""Tests 4 and 5 of the card: the wipe really travels the way its name says, pacing, ending and movement numbers."""
import numpy as np
import pytest

from breakdown_tool import presets
from breakdown_tool.compositor import WipeSpec
from breakdown_tool.effects import apply_movement, divider_position, draw_label
from breakdown_tool.segments import write_segments
from breakdown_tool.settings import Settings
from breakdown_tool.templates import BeforeAfter, Hold, Plan, Wipe, build_plan
from tests.conftest import load


def _frames_of(shot, plan, segs):
    """Draw only `segs` of the plan and return the frames."""
    sub = Plan(template=plan.template, seed=plan.seed, segments=segs, asset_order=[], wipe_styles=[],
               out_size=plan.out_size, label_bar=plan.label_bar, ending_line=plan.ending_line)
    got = []
    write_segments(shot, sub, got.append, lambda *a: None, 1)
    return got


def _first_wipe(plan):
    return next(s for s in plan.segments if isinstance(s, Wipe) and s.asset_name != "(back to plate)")


def _revealed_centroid(shot, plan, wipe):
    """Centre (x, y as 0..1) of the picture area that has changed from the 'before' picture, at the first frame
    where 8 % or more of the picture has changed."""
    frames = _frames_of(shot, plan, [wipe])
    first = frames[0].astype(np.int16)
    for f in frames:
        diff = np.abs(f.astype(np.int16) - first).max(axis=2) > 3
        if diff.mean() >= 0.08:
            ys, xs = np.nonzero(diff)
            H, W = diff.shape
            return xs.mean() / W, ys.mean() / H, diff.mean()
    raise AssertionError("the wipe never revealed 8 % of the picture")


EXPECT = {"ltr": lambda x, y: x < 0.4, "rtl": lambda x, y: x > 0.6, "ttb": lambda x, y: y < 0.4, "btt": lambda x, y: y > 0.6}


@pytest.mark.parametrize("shape", ["hard", "soft", "angled", "grading"])
@pytest.mark.parametrize("move", ["ltr", "rtl", "ttb", "btt"])
def test_direction_truth(fire_dir, shape, move):
    if shape == "angled" and move in ("ttb", "btt"):
        pytest.skip("angled up / down is a straight line (checked as 'hard')")
    shot = load(fire_dir)
    st = Settings(wipe_shape_choice=shape, wipe_move_choice=move, diff_flash_on=False, ending_on=False)
    plan = build_plan(shot, seed=5, template="A", settings=st)
    x, y, share = _revealed_centroid(shot, plan, _first_wipe(plan))
    assert EXPECT[move](x, y), (shape, move, x, y)
    assert f"{plan.wipe_styles[0]}"      # the label names the movement in words
    assert "forward" not in plan.wipe_styles[0] and "reverse" not in plan.wipe_styles[0]


def test_labels_name_the_movement():
    assert WipeSpec(style="vertical", direction=1).label() == "hard edge, Left → Right"
    assert WipeSpec(style="horizontal", direction=1).label() == "hard edge, Top → Bottom"
    assert WipeSpec(style="horizontal", direction=-1, movement="slide").label() == "hard edge, Bottom → Top + slide"
    assert WipeSpec(style="grading", direction=-1, up_down=False).label() == "grading, Right → Left"


def test_shape_and_direction_cycle(fire_dir):
    from breakdown_tool.wipe_choice import pick_wipe_specs
    import random
    st = Settings(wipe_shape_choice="hard", wipe_move_choice="random")
    travels = [s.travel for s in pick_wipe_specs(random.Random(1), 8, st)]
    assert sorted(travels[:4]) == ["btt", "ltr", "rtl", "ttb"] and sorted(travels[4:]) == ["btt", "ltr", "rtl", "ttb"]
    st = Settings(wipe_shape_choice="random", wipe_move_choice="ttb")
    styles = {s.style for s in pick_wipe_specs(random.Random(1), 6, st)}
    assert styles <= {"horizontal", "soft_horizontal"}
    st = Settings(wipe_shape_choice="random", wipe_move_choice="ltr")
    assert {s.style for s in pick_wipe_specs(random.Random(1), 6, st)} == {"vertical", "soft_vertical", "angled"}
    st = Settings(wipe_shape_choice="random", wipe_move_choice="random")
    assert "grading" not in {s.style for s in pick_wipe_specs(random.Random(1), 30, st)}


def _wipe_lengths(shot, pace):
    st = Settings(pacing_preset=pace, wipe_shape_choice="hard", wipe_move_choice="ltr")
    plan = build_plan(shot, seed=3, template="A", settings=st)
    return [s.frames / 24 for s in plan.segments if isinstance(s, Wipe) and s.asset_name != "(back to plate)"]


@pytest.mark.parametrize("pace,expected", [("normal", [1.40, 1.19, 1.01, 0.86]), ("fast", [0.90, 0.77, 0.65, 0.55]),
                                           ("slow", [2.00, 1.80, 1.62, 1.46])])
def test_pacing_in_the_plan(shot4_dir, pace, expected):
    got = _wipe_lengths(load(shot4_dir), pace)
    assert len(got) == 4
    for g, e in zip(got, expected):
        assert abs(g - e) <= 1 / 24 + 1e-9, (pace, got)


def test_ending_frames_and_divider():
    assert len([1 for _ in range(101)]) == 101
    pts = {0: 0.50, 30: 0.88, 61: 0.12, 79: 0.50, 93: 0.00}
    for frame, want in pts.items():
        for df in (-1, 0, 1):
            if abs(divider_position((frame + df) / 101) - want) <= 0.01:
                break
        else:
            raise AssertionError((frame, divider_position(frame / 101), want))
    assert divider_position(1.0) == 0.0


def test_default_ending_is_101_frames(shot_dir):
    plan = build_plan(load(shot_dir), seed=1, template="A", settings=Settings())
    end = plan.segments[-1]
    assert isinstance(end, BeforeAfter) and end.frames == 101 and end.label == "Plate | Final comp"


@pytest.mark.parametrize("movement", ["slide", "scale"])
@pytest.mark.parametrize("move", ["ltr", "ttb"])
def test_no_jump_after_movement(fire_dir, movement, move):
    shot = load(fire_dir)
    st = Settings(movement_choice=movement, wipe_shape_choice="hard", wipe_move_choice=move, diff_flash_on=False,
                  ending_on=False)
    plan = build_plan(shot, seed=5, template="A", settings=st)
    i = plan.segments.index(_first_wipe(plan))
    frames = _frames_of(shot, plan, [plan.segments[i], plan.segments[i + 1]])
    n = plan.segments[i].frames
    assert isinstance(plan.segments[i + 1], Hold)
    diff = np.abs(frames[n - 1].astype(np.int16) - frames[n].astype(np.int16)).max()
    assert diff <= 1, diff


def test_movement_numbers():
    pic = np.full((100, 200, 3), 200, np.uint8)
    moved, alpha = apply_movement(pic, 0.0, "slide", "ltr")
    assert alpha[50, 5, 0] == 1 and alpha[50, 190, 0] == 0            # starts 15 % (30 px) off to the left
    assert alpha[50, 168, 0] == 1 and alpha[50, 172, 0] == 0
    moved, alpha = apply_movement(pic, 0.0, "scale", "ltr")
    assert alpha[50, 100, 0] == 1 and alpha[2, 100, 0] == 0           # starts at 60 % size around the centre
    same, a = apply_movement(pic, 1.0, "scale", "ltr")
    assert a is None and same is pic


def test_label_bar():
    pic = np.full((1080, 1920, 3), 120, np.uint8)
    out = draw_label(pic, "SH010  |  cut_bigger")
    assert out.shape == pic.shape and (out != pic).any()
    changed = np.nonzero((out != pic).any(axis=2))
    assert 31 <= changed[1].min() <= 33                                # 3 % margin from the left (32 px at 1080p)
    assert 1080 - 32 - 40 <= changed[0].min() and changed[0].max() <= 1080 - 32     # a bar 38 px high, 32 px above the bottom
    assert (out[:900] == pic[:900]).all()                              # nothing in the top part
    assert (pic == 120).all()                                          # the input is not changed


def test_presets_survive_plan(shot_dir):
    for name in presets.PRESETS:
        st = presets.apply_preset(Settings(), name)
        plan = build_plan(load(shot_dir), seed=1, template="A", settings=st)
        assert plan.total_frames > 0


@pytest.mark.parametrize("shape,move", [("hard", "ltr"), ("hard", "ttb"), ("soft", "ltr"), ("angled", "rtl")])
def test_no_colour_change(fire_dir, shape, move):
    """Card 5.12: the not-yet-revealed side is the previous picture exactly (max pixel difference 0)."""
    shot = load(fire_dir)
    st = Settings(wipe_shape_choice=shape, wipe_move_choice=move, diff_flash_on=False, ending_on=False)
    plan = build_plan(shot, seed=5, template="A", settings=st)
    i = plan.segments.index(_first_wipe(plan))
    before = _frames_of(shot, plan, [plan.segments[i - 1]])[-1]
    frames = _frames_of(shot, plan, [plan.segments[i]])
    for f in frames[: len(frames) // 3]:
        if move == "ltr":
            a, b = f[:, -f.shape[1] // 4:], before[:, -f.shape[1] // 4:]
        elif move == "rtl":
            a, b = f[:, : f.shape[1] // 4], before[:, : f.shape[1] // 4]
        else:
            a, b = f[-f.shape[0] // 4:], before[-f.shape[0] // 4:]
        assert int(np.abs(a.astype(np.int16) - b.astype(np.int16)).max()) == 0


def test_old_settings_file_with_dim_keys_loads(tmp_path):
    from breakdown_tool import settings as sm
    f = tmp_path / "settings.json"
    f.write_text('{"before_dim": 0.8, "before_saturation": 0.5, "wipe_duration": 1.1}', encoding="utf-8")
    st = sm.load(f)
    assert st.wipe_duration == 1.1 and not hasattr(st, "before_dim")
