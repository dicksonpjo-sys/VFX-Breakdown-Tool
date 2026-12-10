"""The breakdown templates (A to G) and the random choices inside them.

A template turns a Shot into a Plan: an ordered list of Segments that the renderer plays
one after another. Every plan starts with the plate and ends by morphing into the final
comp; the final comp itself is NOT a segment, because it is copied untouched by the
renderer after the breakdown part (see render.py).

Templates A to D come from the brief. E, F and G are the other 2D devices that real
breakdown reels use all the time:
  E  Split screen   : the wipe divider parks mid-frame while the shot keeps playing,
                      so the viewer sees before and after side by side, then completes.
  F  Matte flash    : the asset's black-and-white matte flashes up before it wipes in
                      (the classic 'here is the roto / key' beat of compositing reels).
  G  Before / after : a few quick flips between plate and final comp on the asset frame
                      before the per-asset wipes start.
All timings come from Settings (settings.py), so the Settings panel changes the pacing.
"""
from __future__ import annotations

import json
import random
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from .compositor import Layer, Stack, WipeSpec, ease, hex_to_rgb
from .project import Shot
from .settings import Settings

TEMPLATES = {
    "A": "Direct jump",
    "B": "Replay",
    "C": "Reverse",
    "D": "Play, stop, wipe",
    "E": "Split screen",
    "F": "Matte flash",
    "G": "Before / after flicker",
}


# --------------------------------------------------------------------------- segments

@dataclass
class Segment:
    """Base class. `frames` is how many output frames the segment produces."""
    frames: int

    def describe(self) -> str:
        return self.__class__.__name__


@dataclass
class Play(Segment):
    """Plate plays from `start` for `frames` frames (reverse=True plays backwards from start)."""
    start: int = 0
    reverse: bool = False
    step: int = 1                 # 2 = every second frame (fast rewind)
    stack: Stack = None           # layers composited on top while playing

    def describe(self) -> str:
        return f"plate {'reverse' if self.reverse else 'play'} from {self.start} for {self.frames} frames"


@dataclass
class Hold(Segment):
    """Freeze on plate frame `index` with the given stack. stack=None means 'the final comp frame'."""
    index: int = 0
    stack: Stack = None

    def describe(self) -> str:
        return f"hold {'comp' if self.stack is None else 'plate'} frame {self.index} for {self.frames}"


@dataclass
class Wipe(Segment):
    """Wipe from `before` stack to `after` stack.

    moving=False: the plate is frozen on `index` during the wipe.
    moving=True : the plate keeps playing from `index` (used by the split-screen template).
    `schedule` is the wipe progress (0..1) for each frame; None = plain eased sweep.
    """
    index: int = 0
    before: Stack = None
    after: Stack = None
    spec: WipeSpec = None
    asset_name: str = ""
    moving: bool = False
    schedule: Optional[list[float]] = None

    def describe(self) -> str:
        kind = "split wipe" if self.moving else "wipe"
        return f"{kind} in '{self.asset_name}' at frame {self.index}: {self.spec.label()}"


@dataclass
class MatteFlash(Segment):
    """Show the black-and-white matte of `layer` on top of plate frame `index`."""
    index: int = 0
    layer: Layer = None

    def describe(self) -> str:
        return f"matte flash '{self.layer.asset.name}' at frame {self.index}"


@dataclass
class MorphToComp(Segment):
    """Freeze on plate frame `index` and soft-wipe from `stack` to the final comp's frame `index`."""
    index: int = 0
    stack: Stack = None
    spec: WipeSpec = None

    def describe(self) -> str:
        return f"morph to final comp at frame {self.index}"


@dataclass
class Plan:
    template: str
    seed: int
    segments: list[Segment]
    asset_order: list[str]
    wipe_styles: list[str]
    notes: list[str] = field(default_factory=list)

    @property
    def total_frames(self) -> int:
        return sum(s.frames for s in self.segments)

    def summary(self) -> str:
        lines = [f"Template {self.template}: {TEMPLATES[self.template]} (seed {self.seed})",
                 f"Asset order: {', '.join(self.asset_order)}",
                 f"Wipes: {', '.join(self.wipe_styles)}"]
        lines += [f"  {i + 1:2d}. {s.describe()} ({s.frames} f)" for i, s in enumerate(self.segments)]
        return "\n".join(lines)


# --------------------------------------------------------------------------- helpers

def _f(seconds: float, fps: float) -> int:
    return max(1, int(round(seconds * fps)))


def pick_wipe_specs(rng: random.Random, count: int, st: Settings) -> list[WipeSpec]:
    """One WipeSpec per asset, never repeating a style within the shot (variety rule 2)."""
    styles = st.wipe_styles()[:]
    rng.shuffle(styles)
    specs = []
    used_dirs: dict[str, list[int]] = {}
    for i in range(count):
        style = styles[i % len(styles)]
        if st.direction == "forward":
            direction = 1
        elif st.direction == "reverse":
            direction = -1
        else:
            # if a style has to repeat (more assets than styles), flip its direction
            prev = used_dirs.get(style, [])
            direction = -prev[-1] if prev else rng.choice([1, -1])
        used_dirs.setdefault(style, []).append(direction)
        angle = rng.uniform(st.angle_min, st.angle_max) * rng.choice([1, -1])
        spec = WipeSpec(
            style=style, direction=direction, angle_deg=angle,
            softness=rng.uniform(st.softness_min, st.softness_max) if style.startswith("soft") else 0.0,
            line=not style.startswith("soft"), line_width_px=st.line_width_px,
            line_brightness=st.line_brightness, line_color=hex_to_rgb(st.line_color), glow_px=st.glow_px,
            before_dim=st.before_dim, before_saturation=st.before_saturation,
        )
        specs.append(spec)
    return specs


def asset_frame_index(rng: random.Random, usable: int, st: Settings) -> int:
    """Which plate frame to stop on for the asset reveal.

    Phase 1 has no vision. 'middle' uses the middle third of the shot so motion blur at
    the head and tail is less likely. Phase 3 replaces this with a real 'most visible'
    pick plus the artist slider.
    """
    if usable <= 2:
        return 0
    zone = st.asset_frame_zone
    if zone == "start":
        lo, hi = 0, max(0, usable // 4)
    elif zone == "end":
        lo, hi = (3 * usable) // 4, usable - 1
    elif zone == "random":
        lo, hi = 0, usable - 1
    else:
        lo, hi = usable // 3, max(usable // 3, (2 * usable) // 3)
    return rng.randint(lo, max(lo, hi))


def _state_path() -> Path:
    return Path.home() / ".vfx_breakdown_tool.json"


def last_template_used() -> Optional[str]:
    try:
        return json.loads(_state_path().read_text()).get("last_template")
    except Exception:  # noqa: BLE001
        return None


def remember_template(t: str):
    try:
        _state_path().write_text(json.dumps({"last_template": t}))
    except Exception:  # noqa: BLE001
        pass


def choose_template(rng: random.Random, st: Settings, locked: Optional[str] = None) -> str:
    """Random template from the allowed list, never the previous shot's (variety rule 1), unless locked."""
    if locked:
        return locked.upper()
    options = st.templates()[:]
    last = last_template_used()
    if st.avoid_repeat_template and last in options and len(options) > 1:
        options.remove(last)
    return rng.choice(options)


def split_schedule(frames_in: int, frames_hold: int, frames_out: int) -> list[float]:
    """Progress curve for the split-screen wipe: sweep to 50%, rest, sweep to 100%."""
    sched = [0.5 * ease((i + 1) / frames_in) for i in range(frames_in)]
    sched += [0.5] * frames_hold
    sched += [0.5 + 0.5 * ease((i + 1) / frames_out) for i in range(frames_out)]
    return sched


# --------------------------------------------------------------------------- the planner

def build_plan(shot: Shot, seed: Optional[int] = None, template: Optional[str] = None,
               settings: Optional[Settings] = None) -> Plan:
    """Turn a shot into a Plan. Same seed + same files + same settings = same plan."""
    st = settings or Settings()
    if seed is None:
        seed = random.randrange(1, 2**31)
    rng = random.Random(seed)
    fps = shot.plate.fps_float
    W, H = shot.width, shot.height
    n_plate = shot.plate.frame_count
    usable = max(1, min(n_plate, shot.comp.frame_count))   # frames where plate and comp line up

    t = choose_template(rng, st, template)

    assets = shot.assets[:]
    rng.shuffle(assets)                                      # random reveal order
    specs = pick_wipe_specs(rng, len(assets), st)
    layers = [Layer(a, W, H, st.upscale_filter) for a in assets]

    morph_spec = WipeSpec(style="soft_vertical", direction=rng.choice([1, -1]), softness=st.morph_softness, line=False,
                          before_dim=st.before_dim, before_saturation=st.before_saturation)

    segs: list[Segment] = []
    base = Stack(W, H)
    notes: list[str] = []

    hold_b, wipe_f, hold_a = _f(st.hold_before_wipe, fps), _f(st.wipe_duration, fps), _f(st.hold_after_wipe, fps)

    def wipe_run(index: int, stack: Stack, matte: bool = False) -> Stack:
        """Hold, then one wipe per asset at a fixed plate frame. Returns the final stack."""
        segs.append(Hold(frames=hold_b, index=index, stack=stack))
        for layer, spec in zip(layers, specs):
            if matte:
                segs.append(MatteFlash(frames=_f(st.matte_flash, fps), index=index, layer=layer))
            after = stack.with_layer(layer)
            segs.append(Wipe(frames=wipe_f, index=index, before=stack, after=after, spec=spec, asset_name=layer.asset.name))
            segs.append(Hold(frames=hold_a, index=index, stack=after))
            stack = after
        return stack

    def finish(index: int, stack: Stack):
        segs.append(MorphToComp(frames=_f(st.morph_duration, fps), index=index, stack=stack, spec=morph_spec))
        segs.append(Hold(frames=_f(st.hold_on_comp, fps), index=index, stack=None))   # on the comp frame, then cut to the comp

    if t in ("A", "B", "C", "F", "G"):
        target = asset_frame_index(rng, usable, st)
        segs.append(Play(frames=n_plate, start=0, stack=base))                         # 1. full plate
        if t == "B":
            segs.append(Play(frames=max(1, target + 1), start=0, stack=base))
            notes.append("Replays the plate from the start up to the asset frame.")
        elif t == "C":
            step = max(1, int(round(st.reverse_speed)))
            back = (n_plate - 1) - target
            segs.append(Play(frames=max(1, back // step), start=n_plate - 1, reverse=True, step=step, stack=base))
            notes.append(f"Rewinds at {step}x from the last frame to the asset frame.")
        elif t == "G":
            flip = _f(st.flicker_duration, fps)
            for _ in range(max(1, st.flicker_count)):
                segs.append(Hold(frames=flip, index=target, stack=base))
                segs.append(Hold(frames=flip, index=target, stack=None))
            notes.append("Flicks between plate and final comp before the wipes.")
        elif t == "F":
            notes.append("Flashes each asset's matte before wiping it in.")
        else:
            notes.append("Cuts straight from the end of the plate to the asset frame.")
        stack = wipe_run(target, base, matte=(t == "F"))
        finish(target, stack)

    elif t == "E":
        # Plate plays in full, then replays; each asset wipe parks at 50% while the plate keeps moving.
        segs.append(Play(frames=n_plate, start=0, stack=base))
        k = len(layers)
        hold_split = _f(st.split_hold, fps)
        per = wipe_f + hold_split
        total_needed = k * (per + hold_a)
        start = max(0, min(usable // 4, usable - total_needed - 1))
        pos, stack = 0, base
        if start > 0:
            segs.append(Play(frames=start, start=0, stack=base))
            pos = start
        for layer, spec in zip(layers, specs):
            after = stack.with_layer(layer)
            sched = split_schedule(wipe_f // 2 or 1, hold_split, wipe_f - wipe_f // 2 or 1)
            segs.append(Wipe(frames=len(sched), index=pos, before=stack, after=after, spec=spec,
                             asset_name=layer.asset.name, moving=True, schedule=sched))
            pos = min(pos + len(sched), n_plate - 1)
            segs.append(Play(frames=hold_a, start=pos, stack=after))
            pos = min(pos + hold_a, n_plate - 1)
            stack = after
        if n_plate - 1 > pos:
            segs.append(Play(frames=(n_plate - 1) - pos, start=pos, stack=stack))
        finish(min(n_plate - 1, usable - 1), stack)
        notes.append("Split-screen: each wipe parks mid-frame while the shot keeps playing.")

    else:  # D: play, stop, wipe, play on...
        k = len(layers)
        stops = [int(round(usable * (i + 1) / (k + 1))) for i in range(k)]
        stops = [min(max(0, s), max(0, usable - 1)) for s in stops]
        pos, stack = 0, base
        for layer, spec, stop in zip(layers, specs, stops):
            if stop > pos:
                segs.append(Play(frames=stop - pos, start=pos, stack=stack))
            segs.append(Hold(frames=hold_b, index=stop, stack=stack))
            after = stack.with_layer(layer)
            segs.append(Wipe(frames=wipe_f, index=stop, before=stack, after=after, spec=spec, asset_name=layer.asset.name))
            segs.append(Hold(frames=hold_a, index=stop, stack=after))
            stack, pos = after, stop
        if n_plate - 1 > pos:
            segs.append(Play(frames=(n_plate - 1) - pos, start=pos, stack=stack))
        finish(min(n_plate - 1, usable - 1), stack)
        notes.append("Plate stops once per asset, wipes it in, then plays on.")

    remember_template(t)
    return Plan(template=t, seed=seed, segments=segs, asset_order=[a.name for a in assets],
                wipe_styles=[s.label() for s in specs], notes=notes)
