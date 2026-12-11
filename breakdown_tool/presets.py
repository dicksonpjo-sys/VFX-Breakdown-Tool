"""The four one-click presets (card 2.2). A preset is a fixed set of seven Settings keys.

Picking a preset writes those seven keys only. It never touches template_choice, wipe_shape_choice or
wipe_move_choice. The current preset is not stored: it is whichever preset equals the seven current values,
else "custom".
"""
from __future__ import annotations

from .settings import Settings

PRESET_KEYS = ["movement_choice", "pacing_preset", "teaser_on", "ending_on",
               "diff_flash_on", "skip_tiny_on", "label_bar_on"]

# ids are also the CLI --preset names
PRESETS: dict[str, dict] = {
    "clean": dict(movement_choice="none", pacing_preset="custom", teaser_on=False, ending_on=False,
                  diff_flash_on=False, skip_tiny_on=False, label_bar_on=False),
    "clear": dict(movement_choice="none", pacing_preset="normal", teaser_on=False, ending_on=True,
                  diff_flash_on=True, skip_tiny_on=False, label_bar_on=False),
    "show":  dict(movement_choice="slide", pacing_preset="normal", teaser_on=True, ending_on=True,
                  diff_flash_on=False, skip_tiny_on=False, label_bar_on=False),
    "quick": dict(movement_choice="none", pacing_preset="fast", teaser_on=False, ending_on=False,
                  diff_flash_on=False, skip_tiny_on=False, label_bar_on=False),
}

DEFAULT_PRESET = "clear"

PRESET_LABELS = {"clean": "Clean", "clear": "Clear change", "show": "Showcase", "quick": "Quick",
                 "custom": "Custom"}
PRESET_HINTS = {"clean": "Plain wipes, as v0.3", "clear": "Flash + before/after",
                "show": "Teaser, slide, ending", "quick": "Fast, no add-ons"}


def apply_preset(s: Settings, name: str) -> Settings:
    """Write the seven keys of preset `name` into `s` (in place) and return it."""
    if name not in PRESETS:
        raise ValueError(f"unknown preset {name!r}; choose one of {', '.join(PRESETS)}")
    for k, v in PRESETS[name].items():
        setattr(s, k, v)
    return s


def current_preset(s: Settings) -> str:
    """Id of the preset the seven current values equal, else 'custom'."""
    for name, values in PRESETS.items():
        if all(getattr(s, k) == v for k, v in values.items()):
            return name
    return "custom"
