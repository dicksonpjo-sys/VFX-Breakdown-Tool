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
from .effects import changed_percent, stage_name
from .media import read_single_frame
from .project import Shot
from .settings import Settings
from .wipe_choice import pick_wipe_specs  # noqa: F401  (re-exported: the planner and the tests import it from here)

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
    label: str = ""               # stage name for the label bar (breakdown part only)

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
class CompPlay(Segment):
    """The final comp plays from `start` for `frames` frames, re-encoded inside the breakdown part (the teaser)."""
    start: int = 0

    def describe(self) -> str:
        return f"comp teaser from frame {self.start} for {self.frames} frames"


@dataclass
class DiffFlash(Segment):
    """Show the 'after' picture only where it differs from the 'before' picture, black elsewhere."""
    index: int = 0
    before: Stack = None
    after: Stack = None

    def describe(self) -> str:
        return f"difference flash at frame {self.index}"


@dataclass
class BeforeAfter(Segment):
    """Plate | final comp split that sweeps (the ending). Both play in lockstep from frame 0."""

    def describe(self) -> str:
        return "before | after ending"


@dataclass
class Plan:
    template: str
    seed: int
    segments: list[Segment]
    asset_order: list[str]
    wipe_styles: list[str]
    notes: list[str] = field(default_factory=list)
    skipped: list = field(default_factory=list)      # [(asset name, percent changed)] left out by 'Skip tiny assets'
    label_bar: bool = False                          # draw the label bar on the breakdown part
    out_size: Optional[tuple] = None                 # (w, h) of the quick preview; None = the comp's size
    ending_line: tuple = (6, (255, 255, 255), 0.85, 40)   # divider line of the ending: width px, colour, brightness, glow px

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
               settings: Optional[Settings] = None, size: Optional[tuple] = None) -> Plan:
    """Turn a shot into a Plan. Same seed + same files + same settings = same plan.

    `size` = (w, h) draws the whole breakdown part at that smaller size (the quick preview only)."""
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
    layers = [Layer(a, W, H, st.upscale_filter, out_size=size) for a in assets]
    default_target = asset_frame_index(rng, usable, st)

    def anchor(layer: Layer) -> Optional[int]:
        f = getattr(layer.asset, "anchor_frame", None)
        return None if f is None else max(0, min(int(f), usable - 1))

    # Skip tiny assets: leave out an asset that changes less than the limit; never leave out all of them.
    skipped: list = []
    if st.skip_tiny_on and len(layers) > 1:
        pcts = []
        for l in layers:
            idx = anchor(l) if anchor(l) is not None else default_target
            plate_pic = read_single_frame(shot.plate, idx)
            # always measured at full size, so the quick preview skips exactly the assets the export skips
            full = Layer(l.asset, W, H, st.upscale_filter) if size else l
            pcts.append(changed_percent(plate_pic, Stack(W, H).with_layer(full).compose(idx, plate_pic)))
        keep = [i for i, pc in enumerate(pcts) if pc >= st.skip_tiny_percent]
        if not keep:
            keep = [max(range(len(layers)), key=lambda i: pcts[i])]
        skipped = [(layers[i].asset.name, round(pcts[i], 2)) for i in range(len(layers)) if i not in keep]
        layers = [layers[i] for i in keep]
        assets = [l.asset for l in layers]
    def is_still(layer: Layer) -> bool:
        return layer.asset.info.is_image

    morph_spec = WipeSpec(style="soft_vertical", direction=rng.choice([1, -1]), softness=st.morph_softness, line=False,
                          before_dim=st.before_dim, before_saturation=st.before_saturation)
    # Taking a still back off when the plate plays on: a quick soft wipe, no dimming.
    back_spec = WipeSpec(style="soft_vertical", direction=rng.choice([1, -1]), softness=st.morph_softness, line=False,
                         before_dim=1.0, before_saturation=1.0)

    segs: list[Segment] = []
    base = Stack(W, H)
    notes: list[str] = []
    for a in assets:
        if getattr(a, "anchor_frame", None) is not None:
            notes.append(f"Asset '{a.name}' is wiped in on plate frame {a.anchor_frame} (matched automatically).")

    hold_b, hold_a = _f(st.hold_before_wipe, fps), _f(st.hold_after_seconds(), fps)
    wipe_f = _f(st.wipe_seconds(0), fps)                     # the first wipe (also the base of the 'back to plate' wipe)

    def wipe_frames(i: int, spec: WipeSpec) -> int:
        """Length in frames of wipe number i (reveal order); grading wipes are slower."""
        secs = st.wipe_seconds(i) * (st.grading_slowdown if spec.style == "grading" else 1.0)
        return _f(secs, fps)

    def moving_layers_only(stack: Stack) -> Stack:
        s = Stack(W, H)
        s.layers = [l for l in stack.layers if not is_still(l)]
        return s

    def leave_frame(index: int, stack: Stack) -> Stack:
        """Before the plate moves on, take still layers off (they belong to one frame only)."""
        kept = moving_layers_only(stack)
        if len(kept.layers) != len(stack.layers):
            segs.append(Wipe(frames=max(1, wipe_f // 2), index=index, before=stack, after=kept, spec=back_spec,
                             asset_name="(back to plate)", label="Plate"))
        return kept

    def finish(index: int, stack: Stack):
        segs.append(MorphToComp(frames=_f(st.morph_duration, fps), index=index, stack=stack, spec=morph_spec,
                                label="Final comp"))
        segs.append(Hold(frames=_f(st.hold_on_comp, fps), index=index, stack=None, label="Final comp"))   # then the copied comp

    def diff_flash(index: int, before: Stack, after: Stack, layer: Layer):
        if st.diff_flash_on:
            segs.append(DiffFlash(frames=_f(st.diff_flash_seconds, fps), index=index, before=before, after=after,
                                  label=f"{stage_name(layer.asset.name)} difference"))

    if t in ("A", "B", "C", "F", "G"):
        # Group the assets by the frame they belong to. Assets without a matched frame join the first group.
        groups: dict[int, list[Layer]] = {}
        loose = [l for l in layers if anchor(l) is None]
        for l in layers:
            if anchor(l) is not None:
                groups.setdefault(anchor(l), []).append(l)
        if not groups:
            groups[default_target] = []
        frames_sorted = sorted(groups)
        groups[frames_sorted[0]] = loose + groups[frames_sorted[0]]
        ordered = [l for f in frames_sorted for l in groups[f]]
        specs = pick_wipe_specs(rng, len(ordered), st)
        spec_of = {id(l): sp for l, sp in zip(ordered, specs)}
        target = frames_sorted[0]

        segs.append(Play(frames=n_plate, start=0, stack=base, label="Plate"))          # 1. full plate
        if t == "B":
            segs.append(Play(frames=max(1, target + 1), start=0, stack=base, label="Plate"))
            notes.append("Replays the plate from the start up to the asset frame.")
        elif t == "C":
            step = max(1, int(round(st.reverse_speed)))
            back = (n_plate - 1) - target
            segs.append(Play(frames=max(1, back // step), start=n_plate - 1, reverse=True, step=step, stack=base,
                             label="Plate"))
            notes.append(f"Rewinds at {step}x from the last frame to the asset frame.")
        elif t == "G":
            flip = _f(st.flicker_duration, fps)
            for _ in range(max(1, st.flicker_count)):
                segs.append(Hold(frames=flip, index=target, stack=base, label="Plate"))
                segs.append(Hold(frames=flip, index=target, stack=None, label="Final comp"))
            notes.append("Flicks between plate and final comp before the wipes.")
        elif t == "F":
            notes.append("Flashes each asset's matte before wiping it in.")
        else:
            notes.append("Cuts straight from the end of the plate to the asset frame.")

        stack, prev, n_wipe = base, None, 0
        for f in frames_sorted:
            if prev is not None:
                stack = leave_frame(prev, stack)
                segs.append(Play(frames=f - prev, start=prev, stack=stack, label="Plate"))   # plate plays on to the next asset frame
            segs.append(Hold(frames=hold_b, index=f, stack=stack, label="Plate"))
            for layer in groups[f]:
                name = stage_name(layer.asset.name)
                if t == "F":
                    segs.append(MatteFlash(frames=_f(st.matte_flash, fps), index=f, layer=layer, label=f"{name} matte"))
                after = stack.with_layer(layer)
                diff_flash(f, stack, after, layer)
                spec = spec_of[id(layer)]
                segs.append(Wipe(frames=wipe_frames(n_wipe, spec), index=f, before=stack, after=after, spec=spec,
                                 asset_name=layer.asset.name, label=name))
                segs.append(Hold(frames=hold_a, index=f, stack=after, label=name))
                stack = after
                n_wipe += 1
            prev = f
        finish(prev, stack)
        specs = [spec_of[id(l)] for l in ordered]
        assets = [l.asset for l in ordered]

    else:  # D (play, stop, wipe, play on) and E (split screen that parks mid-frame)
        k = len(layers)
        even = [min(max(0, int(round(usable * (i + 1) / (k + 1)))), usable - 1) for i in range(k)]
        stops = [(anchor(l) if anchor(l) is not None else even[i], i, l) for i, l in enumerate(layers)]
        stops.sort(key=lambda x: (x[0], x[1]))
        ordered = [l for _, _, l in stops]
        specs = pick_wipe_specs(rng, len(ordered), st)
        hold_split = _f(st.split_hold, fps)
        if t == "E":
            segs.append(Play(frames=n_plate, start=0, stack=base, label="Plate"))
        pos, stack = 0, base
        for n_wipe, ((stop, _, layer), spec) in enumerate(zip(stops, specs)):
            name = stage_name(layer.asset.name)
            wf = wipe_frames(n_wipe, spec)
            if stop > pos:
                stack = leave_frame(pos, stack)
                segs.append(Play(frames=stop - pos, start=pos, stack=stack, label="Plate"))
                pos = stop
            elif stop < pos and is_still(layer):
                stack = leave_frame(pos, stack)                      # a still must sit on its own frame: cut back to it
                pos = stop
            after = stack.with_layer(layer)
            if t == "D":
                segs.append(Hold(frames=hold_b, index=pos, stack=stack, label="Plate"))
            diff_flash(pos, stack, after, layer)
            if t == "E":
                sched = split_schedule(wf // 2 or 1, hold_split, wf - wf // 2 or 1)
                # a still belongs to one frame, so the plate freezes on it; video assets keep playing
                moving = not is_still(layer) and not any(is_still(l) for l in stack.layers)
                segs.append(Wipe(frames=len(sched), index=pos, before=stack, after=after, spec=spec,
                                 asset_name=layer.asset.name, moving=moving, schedule=sched, label=name))
                if moving:
                    pos = min(pos + len(sched), n_plate - 1)
            else:
                segs.append(Wipe(frames=wf, index=pos, before=stack, after=after, spec=spec,
                                 asset_name=layer.asset.name, label=name))
            segs.append(Hold(frames=hold_a, index=pos, stack=after, label=name))
            stack = after
        end = min(n_plate - 1, usable - 1)
        if end > pos:
            stack = leave_frame(pos, stack)
            segs.append(Play(frames=end - pos, start=pos, stack=stack, label="Plate"))
            pos = end
        finish(pos, stack)
        assets = [l.asset for l in ordered]
        notes.append("Split-screen: each wipe parks mid-frame." if t == "E" else "Plate stops once per asset, wipes it in, then plays on.")

    if st.teaser_on:
        n = min(_f(st.teaser_seconds, fps), shot.comp.frame_count)
        segs.insert(0, CompPlay(frames=n, start=0, label="Final comp"))
        notes.append("Starts with a short teaser of the final comp.")
    if st.ending_on:
        segs.append(BeforeAfter(frames=_f(st.ending_seconds, fps), label="Plate | Final comp"))
        notes.append("Ends with the plate | final comp split, then the whole final comp.")
    for name, pc in skipped:
        notes.append(f"Skipped '{name}': only {pc:.1f} % change.")

    remember_template(t)
    return Plan(template=t, seed=seed, segments=segs, asset_order=[a.name for a in assets],
                wipe_styles=[s.label() for s in specs], notes=notes, skipped=skipped,
                label_bar=st.label_bar_on, out_size=tuple(size) if size else None,
                ending_line=(st.line_width_px, hex_to_rgb(st.line_color), st.line_brightness, st.glow_px))
