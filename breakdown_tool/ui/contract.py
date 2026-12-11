"""The one place the window talks to Lane A's settings and presets (card sections 2.1 and 2.2).

Everything here forwards to `settings.py` and `presets.py`; nothing is decided here. (The temporary stand-in
used before Lane A was merged is gone.)
"""
from __future__ import annotations

from pathlib import Path

from .. import presets as presets_mod
from .. import settings as settings_mod
from ..settings import Settings

PRESET_KEYS = presets_mod.PRESET_KEYS
PRESET_ORDER = ["clean", "clear", "show", "quick"]
DEFAULT_PRESET = presets_mod.DEFAULT_PRESET
# id -> (name, grey line, the seven values in PRESET_KEYS order)
PRESETS = {pid: (presets_mod.PRESET_LABELS[pid], presets_mod.PRESET_HINTS[pid],
                 [presets_mod.PRESETS[pid][k] for k in PRESET_KEYS]) for pid in PRESET_ORDER}
# the v0.4 keys of card 2.1 (the window's own tests check they survive a restart)
NEW_KEYS = ["wipe_shape_choice", "wipe_move_choice", "movement_choice", "pacing_preset", "teaser_on", "teaser_seconds",
            "ending_on", "ending_seconds", "diff_flash_on", "diff_flash_seconds", "skip_tiny_on", "skip_tiny_percent",
            "label_bar_on", "grading_softness", "grading_slowdown", "settings_tab"]


def load(path: Path | None = None) -> Settings:
    return settings_mod.load(path or settings_mod.SETTINGS_FILE)


def save(st: Settings, path: Path | None = None):
    settings_mod.save(st, path or settings_mod.SETTINGS_FILE)


def fresh() -> Settings:
    return Settings()


def current_preset(st: Settings) -> str | None:
    """The preset id the seven values equal, or None for Custom."""
    cur = presets_mod.current_preset(st)
    return None if cur == "custom" else cur


def apply_preset(st: Settings, pid: str):
    presets_mod.apply_preset(st, pid)
