"""User settings: everything the Settings panel can change, saved as JSON next to the program.

Keep this file boring on purpose: a flat dataclass, a load() and a save().
The planner (templates.py) and compositor read from a Settings object, never from disk.
"""
from __future__ import annotations

import json
import sys
from dataclasses import asdict, dataclass, field, fields
from pathlib import Path


def app_dir() -> Path:
    """Folder the program lives in (works for both 'python app.py' and the packaged .exe)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).resolve().parent
    return Path(__file__).resolve().parent.parent


SETTINGS_FILE = app_dir() / "settings.json"

ALL_TEMPLATES = ["A", "B", "C", "D", "E", "F", "G"]


@dataclass
class Settings:
    # ---- pacing (seconds)
    hold_before_wipe: float = 0.4
    wipe_duration: float = 0.9
    hold_after_wipe: float = 0.35
    morph_duration: float = 1.0
    hold_on_comp: float = 0.5
    reverse_speed: float = 2.0            # template C rewind speed (1 = real time)
    split_hold: float = 0.8               # template E: how long the divider rests mid-frame
    matte_flash: float = 0.3              # template F: how long the black-and-white matte shows
    flicker_count: int = 3                # template G: number of before/after flips
    flicker_duration: float = 0.2         # template G: length of each flip

    # ---- wipe look
    line_width_px: int = 6                # edge line width on hard wipes, in pixels at 1080p (scaled up for 4K; 0 = none)
    line_brightness: float = 0.85         # 0..1, how white the edge line is
    line_color: str = "#FFFFFF"           # edge line colour
    glow_px: int = 40                     # soft glow around the edge line, pixels at 1080p (0 = none)
    before_dim: float = 0.8               # brightness of the not-yet-revealed side during a wipe (1 = off)
    before_saturation: float = 0.5        # saturation of the not-yet-revealed side during a wipe (1 = off)
    direction: str = "random"             # random | forward | reverse
    angle_min: float = 15.0               # angled wipes pick an angle between these (degrees)
    angle_max: float = 35.0
    softness_min: float = 0.12            # soft wipes: feather width as a fraction of the frame
    softness_max: float = 0.30
    allow_vertical: bool = True
    allow_horizontal: bool = True
    allow_angled: bool = True
    allow_soft: bool = True
    morph_softness: float = 0.35          # feather of the final morph into the comp

    # ---- choices made in the window that opens when GENERATE is pressed
    template_choice: str = "random"       # random | A..G
    wipe_style_choice: str = "random"     # random | vertical | horizontal | angled | soft_vertical | soft_angled

    # ---- templates
    allowed_templates: list[str] = field(default_factory=lambda: ALL_TEMPLATES[:])
    avoid_repeat_template: bool = True    # never the same template twice in a row

    # ---- asset frame choice (Phase 1 rule, replaced by Phase 3 detection)
    asset_frame_zone: str = "middle"      # middle | start | end | random (used when no frame match is found)
    auto_match_asset_frame: bool = True   # still assets are wiped in on the plate frame they were made from

    # ---- output
    verify_comp: bool = True              # hash-check the final comp section after export
    upscale_filter: str = "lanczos"       # lanczos | cubic

    def wipe_styles(self) -> list[str]:
        if self.wipe_style_choice and self.wipe_style_choice != "random":
            return [self.wipe_style_choice]
        styles = []
        if self.allow_vertical:
            styles.append("vertical")
        if self.allow_horizontal:
            styles.append("horizontal")
        if self.allow_angled:
            styles.append("angled")
        if self.allow_soft:
            if self.allow_vertical or not styles:
                styles.append("soft_vertical")
            if self.allow_angled or not styles:
                styles.append("soft_angled")
        return styles or ["vertical"]

    def templates(self) -> list[str]:
        t = [x for x in self.allowed_templates if x in ALL_TEMPLATES]
        return t or ALL_TEMPLATES[:]


def load(path: Path = SETTINGS_FILE) -> Settings:
    s = Settings()
    try:
        data = json.loads(Path(path).read_text(encoding="utf-8"))
    except Exception:  # noqa: BLE001  (missing or broken file = defaults)
        return s
    names = {f.name for f in fields(Settings)}
    for k, v in data.items():
        if k in names:
            setattr(s, k, v)
    return s


def save(s: Settings, path: Path = SETTINGS_FILE):
    Path(path).write_text(json.dumps(asdict(s), indent=2), encoding="utf-8")
