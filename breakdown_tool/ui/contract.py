"""The one place the window talks to the settings and presets of Lane A (card sections 2.1 and 2.2).

TEMPORARY STAND-IN: until Lane A's `settings.py` keys and `presets.py` are merged, the new keys are
added to the Settings object here and saved next to the old ones. Once A is merged `Settings` already has
every key, `_extras()` finds nothing to add, and this file only forwards. Delete the stand-in parts then.
"""
from __future__ import annotations

import json
from dataclasses import asdict, fields
from pathlib import Path

from .. import settings as settings_mod
from ..settings import Settings

# Section 2.1: the new keys and their defaults.
NEW_DEFAULTS = {
    "wipe_shape_choice": "random", "wipe_move_choice": "random", "movement_choice": "none",
    "pacing_preset": "normal", "teaser_on": False, "teaser_seconds": 1.5, "ending_on": True,
    "ending_seconds": 4.2, "diff_flash_on": True, "diff_flash_seconds": 0.3, "skip_tiny_on": False,
    "skip_tiny_percent": 1.0, "label_bar_on": False, "grading_softness": 0.6, "grading_slowdown": 1.3,
    "settings_tab": "look",
}

# Section 2.2: the seven keys a preset writes, in this order.
PRESET_KEYS = ["movement_choice", "pacing_preset", "teaser_on", "ending_on", "diff_flash_on", "skip_tiny_on", "label_bar_on"]
PRESETS = {
    "clean": ("Clean", "Plain wipes, as v0.3", ["none", "custom", False, False, False, False, False]),
    "clear": ("Clear change", "Flash + before/after", ["none", "normal", False, True, True, False, False]),
    "show": ("Showcase", "Teaser, slide, ending", ["slide", "normal", True, True, False, False, False]),
    "quick": ("Quick", "Fast, no add-ons", ["none", "fast", False, False, False, False, False]),
}
PRESET_ORDER = ["clean", "clear", "show", "quick"]
DEFAULT_PRESET = "clear"


def _extras(st: Settings) -> list[str]:
    """Keys of 2.1 that the Settings class does not have yet (empty once Lane A is merged)."""
    names = {f.name for f in fields(Settings)}
    return [k for k in NEW_DEFAULTS if k not in names]


def _migrate(st: Settings, raw: dict):
    """2.1: a file with no `wipe_shape_choice` came from v0.3; map its two old wipe keys once."""
    old = raw.get("wipe_style_choice", "random")
    direction = raw.get("direction", "random")
    shape = {"vertical": "hard", "horizontal": "hard", "angled": "angled"}.get(old, "soft" if str(old).startswith("soft") else "random")
    move = "random"
    if direction in ("forward", "reverse") and old in ("vertical", "horizontal"):
        if old == "vertical":
            move = "ltr" if direction == "forward" else "rtl"
        else:
            move = "ttb" if direction == "forward" else "btt"
    st.wipe_shape_choice, st.wipe_move_choice = shape, move


def load(path: Path | None = None) -> Settings:
    path = path or settings_mod.SETTINGS_FILE
    st = settings_mod.load(path)
    try:
        raw = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001
        raw = {}
    for k in _extras(st):
        setattr(st, k, raw.get(k, NEW_DEFAULTS[k]) if "wipe_shape_choice" in raw else NEW_DEFAULTS[k])
    if _extras(st) and raw and "wipe_shape_choice" not in raw:
        _migrate(st, raw)
    return st


def save(st: Settings, path: Path | None = None):
    path = path or settings_mod.SETTINGS_FILE
    data = asdict(st)
    for k in _extras(st):
        data[k] = getattr(st, k, NEW_DEFAULTS[k])
    Path(path).write_text(json.dumps(data, indent=2), encoding="utf-8")


def fresh() -> Settings:
    st = Settings()
    for k in _extras(st):
        setattr(st, k, NEW_DEFAULTS[k])
    return st


def current_preset(st: Settings) -> str | None:
    vals = [getattr(st, k) for k in PRESET_KEYS]
    for pid, (_n, _s, v) in PRESETS.items():
        if vals == v:
            return pid
    return None


def apply_preset(st: Settings, pid: str):
    for k, v in zip(PRESET_KEYS, PRESETS[pid][2]):
        setattr(st, k, v)
