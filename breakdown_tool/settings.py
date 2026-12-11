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

# Pacing presets: first wipe length, how much shorter each later wipe is, shortest allowed, hold after each wipe.
# "custom" is not in the table: it uses Settings.wipe_duration and Settings.hold_after_wipe for every asset.
PACING_PRESETS = {
    "fast":   {"first": 0.9, "shrink": 0.15, "minimum": 0.5, "hold": 0.30},
    "normal": {"first": 1.4, "shrink": 0.15, "minimum": 0.7, "hold": 0.50},
    "slow":   {"first": 2.0, "shrink": 0.10, "minimum": 1.0, "hold": 0.70},
}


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

    # ---- v0.4 choices (all on the main window; remembered for every shot)
    wipe_shape_choice: str = "random"     # random | hard | soft | angled | grading
    wipe_move_choice: str = "random"      # random | ltr | rtl | ttb | btt  (the way the wipe travels)
    movement_choice: str = "none"         # none | slide | scale
    pacing_preset: str = "normal"         # custom | fast | normal | slow
    teaser_on: bool = False               # comp teaser first
    teaser_seconds: float = 1.5           # 0.5 to 5
    ending_on: bool = True                # before | after ending
    ending_seconds: float = 4.2           # 1.5 to 10, the whole before | after move
    diff_flash_on: bool = True            # difference flash before each asset wipe
    diff_flash_seconds: float = 0.3       # 0.1 to 2
    skip_tiny_on: bool = False            # leave out assets that barely change anything
    skip_tiny_percent: float = 1.0        # 0.1 to 10 (% of pixels)
    label_bar_on: bool = False            # small label bar, breakdown part only
    grading_softness: float = 0.6         # grading wipe feather
    grading_slowdown: float = 1.3         # grading wipe is this many times slower
    settings_tab: str = "look"            # last open tab: look | wipe | addons
    small_screen: str = "scroll"          # on a screen too small for the window: scroll (Shot settings column) | shrink

    # ---- templates
    allowed_templates: list[str] = field(default_factory=lambda: ALL_TEMPLATES[:])
    avoid_repeat_template: bool = True    # never the same template twice in a row

    # ---- asset frame choice (Phase 1 rule, replaced by Phase 3 detection)
    asset_frame_zone: str = "middle"      # middle | start | end | random (used when no frame match is found)
    auto_match_asset_frame: bool = True   # still assets are wiped in on the plate frame they were made from

    # ---- speed (v0.5)
    cpu_share: int = 65                   # 25-100, step 5: percent of the PC's logical cores a render may use
    fast_encoding: bool = True            # GPU encoders and prores_aw for the breakdown part (off = v0.4 encoders)
    low_priority: bool = True             # render runs below normal priority so other programs come first

    # ---- output
    verify_comp: bool = True              # hash-check the final comp section after export
    upscale_filter: str = "lanczos"       # lanczos | cubic

    # ---- speed (v0.5)
    cpu_share: int = 65                   # 25 to 100, step 5: percent of the PC's logical cores a render may use
    fast_encoding: bool = True            # GPU encoders and prores_aw for the breakdown part (off = v0.4 encoders)
    low_priority: bool = True             # render processes run below normal priority

    def wipe_seconds(self, i: int) -> float:
        """Length of wipe number i (0-based, in reveal order) for the current pacing."""
        p = PACING_PRESETS.get(self.pacing_preset)
        if p is None:
            return self.wipe_duration
        return max(p["minimum"], p["first"] * (1.0 - p["shrink"]) ** max(0, i))

    def hold_after_seconds(self) -> float:
        p = PACING_PRESETS.get(self.pacing_preset)
        return self.hold_after_wipe if p is None else p["hold"]

    def wipe_styles(self) -> list[str]:
        # v0.4: wipe_style_choice and direction are old keys that nothing reads after load (see _migrate_v03)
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

    def cores_used(self, logical: int | None = None) -> int:
        """C = max(1, round(logical cores x cpu_share / 100)): 4 cores -> 3, 8 -> 5, 16 -> 10, 24 -> 16."""
        import os
        n = logical or os.cpu_count() or 1
        share = max(25, min(100, int(self.cpu_share)))
        return max(1, int(share * n / 100 + 0.5))

    def templates(self) -> list[str]:
        t = [x for x in self.allowed_templates if x in ALL_TEMPLATES]
        return t or ALL_TEMPLATES[:]


def _migrate_v03(s: Settings, data: dict):
    """A file with no wipe_shape_choice is from v0.3: map its wipe style and direction to shape and way of travel.
    Every other new key keeps its default (so the user starts on 'Clear change')."""
    style = data.get("wipe_style_choice", "random")
    shape = {"vertical": "hard", "horizontal": "hard", "angled": "angled",
             "soft_vertical": "soft", "soft_angled": "soft"}.get(style, "random")
    move = "random"
    if shape != "random":
        old = data.get("direction", "random")
        if old in ("forward", "reverse"):
            fwd = old == "forward"
            if style == "horizontal":
                move = "ttb" if fwd else "btt"
            else:
                move = "ltr" if fwd else "rtl"
    s.wipe_shape_choice = shape
    s.wipe_move_choice = move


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
    if "wipe_shape_choice" not in data:
        _migrate_v03(s, data)
    return s


def save(s: Settings, path: Path = SETTINGS_FILE):
    Path(path).write_text(json.dumps(asdict(s), indent=2), encoding="utf-8")
