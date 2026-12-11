import json

import pytest

from breakdown_tool import presets, settings
from breakdown_tool.settings import Settings


def _load(tmp_path, data):
    p = tmp_path / "settings.json"
    p.write_text(json.dumps(data), encoding="utf-8")
    return settings.load(p)


def test_defaults_equal_clear_change():
    s = Settings()
    assert presets.current_preset(s) == "clear"
    assert (s.wipe_shape_choice, s.wipe_move_choice, s.template_choice) == ("random",) * 3


@pytest.mark.parametrize("name", list(presets.PRESETS))
def test_each_preset_applies_and_is_recognised(name):
    s = presets.apply_preset(Settings(), name)
    assert presets.current_preset(s) == name
    for k, v in presets.PRESETS[name].items():
        assert getattr(s, k) == v


def test_preset_keeps_style_shape_direction():
    s = Settings(template_choice="D", wipe_shape_choice="soft", wipe_move_choice="rtl")
    for name in presets.PRESETS:
        presets.apply_preset(s, name)
        assert (s.template_choice, s.wipe_shape_choice, s.wipe_move_choice) == ("D", "soft", "rtl")
        assert presets.current_preset(s) == name


def test_preset_writes_only_seven_keys():
    before = Settings()
    after = presets.apply_preset(Settings(), "show")
    changed = {k for k in vars(before) if getattr(before, k) != getattr(after, k)}
    assert changed <= set(presets.PRESET_KEYS)


def test_hand_change_gives_custom_but_shape_does_not():
    s = Settings()
    s.wipe_shape_choice = "angled"
    s.wipe_move_choice = "ltr"
    s.template_choice = "E"
    assert presets.current_preset(s) == "clear"
    s.pacing_preset = "slow"
    assert presets.current_preset(s) == "custom"


def test_unknown_preset_raises():
    with pytest.raises(ValueError):
        presets.apply_preset(Settings(), "nope")


def test_pacing_targets():
    def lens(pace, n=4):
        return [round(Settings(pacing_preset=pace).wipe_seconds(i), 2) for i in range(n)]
    assert lens("normal") == [1.40, 1.19, 1.01, 0.86]
    assert lens("fast") == [0.90, 0.77, 0.65, 0.55]
    assert lens("slow") == [2.00, 1.80, 1.62, 1.46]
    assert lens("fast", 7)[4:] == [0.5, 0.5, 0.5]
    assert [Settings(pacing_preset=p).hold_after_seconds() for p in ("fast", "normal", "slow")] == [0.30, 0.50, 0.70]


def test_custom_pacing_uses_old_numbers_and_never_overwritten():
    s = Settings(pacing_preset="custom", wipe_duration=0.9, hold_after_wipe=0.35)
    assert [s.wipe_seconds(i) for i in range(3)] == [0.9] * 3
    assert s.hold_after_seconds() == 0.35
    presets.apply_preset(s, "quick")
    presets.apply_preset(s, "clean")
    assert (s.wipe_duration, s.hold_after_wipe) == (0.9, 0.35)


@pytest.mark.parametrize("style,direction,shape,move", [
    ("vertical", "forward", "hard", "ltr"),
    ("vertical", "reverse", "hard", "rtl"),
    ("horizontal", "forward", "hard", "ttb"),
    ("horizontal", "reverse", "hard", "btt"),
    ("angled", "forward", "angled", "ltr"),
    ("angled", "reverse", "angled", "rtl"),
    ("soft_vertical", "reverse", "soft", "rtl"),
    ("soft_angled", "forward", "soft", "ltr"),
    ("vertical", "random", "hard", "random"),
    ("random", "forward", "random", "random"),
    ("random", "random", "random", "random"),
])
def test_v03_migration(tmp_path, style, direction, shape, move):
    s = _load(tmp_path, {"wipe_style_choice": style, "direction": direction, "wipe_duration": 1.1})
    assert (s.wipe_shape_choice, s.wipe_move_choice) == (shape, move)
    assert s.wipe_duration == 1.1                      # old keys still load
    assert presets.current_preset(s) == "clear"        # a v0.3 user starts on Clear change


def test_v04_file_not_migrated_and_roundtrips(tmp_path):
    s = Settings(wipe_shape_choice="grading", wipe_move_choice="btt", wipe_style_choice="vertical", direction="forward")
    p = tmp_path / "s.json"
    settings.save(s, p)
    t = settings.load(p)
    assert (t.wipe_shape_choice, t.wipe_move_choice) == ("grading", "btt")
    assert t == s


def test_missing_or_broken_file_gives_defaults(tmp_path):
    assert settings.load(tmp_path / "none.json") == Settings()
    (tmp_path / "bad.json").write_text("{", encoding="utf-8")
    assert settings.load(tmp_path / "bad.json") == Settings()


def test_v04_file_loads_in_v03_load(tmp_path):
    """v0.3's load() only copies keys it knows; emulate it with the v0.3 field set."""
    s = Settings()
    p = tmp_path / "s.json"
    settings.save(s, p)
    data = json.loads(p.read_text(encoding="utf-8"))
    v03 = {"hold_before_wipe", "wipe_duration", "direction", "wipe_style_choice", "template_choice", "line_color"}
    old = Settings()
    for k, v in data.items():
        if k in v03:
            setattr(old, k, v)
    assert old.wipe_duration == s.wipe_duration
