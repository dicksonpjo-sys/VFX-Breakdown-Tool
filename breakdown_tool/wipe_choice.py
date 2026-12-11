"""Choosing a WipeSpec for every asset from the window's Shape and Direction (card section 3).

Shape = hard | soft | angled | grading.  Direction = ltr | rtl | ttb | btt (the way the wipe travels).
Shape Random + Direction Random runs v0.3's own code path unchanged (same random calls, same order), so the
'Clean' preset gives the same plan as v0.3.
"""
from __future__ import annotations

import random

from .compositor import WipeSpec, hex_to_rgb
from .settings import Settings

MOVES = ["ltr", "rtl", "ttb", "btt"]


def engine_style(shape: str, move: str) -> tuple[str, int, bool]:
    """(engine style, direction +1/-1, grading runs up-down) for a Shape and a way of travel."""
    sign = 1 if move in ("ltr", "ttb") else -1
    up_down = move in ("ttb", "btt")
    if shape == "grading":
        return "grading", sign, up_down
    if shape == "angled" and not up_down:
        return "angled", sign, False
    if shape == "soft":
        return ("soft_horizontal" if up_down else "soft_vertical"), sign, False
    return ("horizontal" if up_down else "vertical"), sign, False      # hard, and angled up/down (a straight line)


def _spec(rng: random.Random, st: Settings, style: str, direction: int, up_down: bool = False) -> WipeSpec:
    angle = rng.uniform(st.angle_min, st.angle_max) * rng.choice([1, -1])     # same two calls as v0.3
    soft = style.startswith("soft")
    if style == "grading":
        return WipeSpec(style="grading", direction=direction, angle_deg=angle, softness=st.grading_softness,
                        line=False, glow_px=0, before_dim=1.0, before_saturation=1.0, up_down=up_down,
                        movement="none")
    return WipeSpec(
        style=style, direction=direction, angle_deg=angle,
        softness=rng.uniform(st.softness_min, st.softness_max) if soft else 0.0,
        line=not soft, line_width_px=st.line_width_px, line_brightness=st.line_brightness,
        line_color=hex_to_rgb(st.line_color), glow_px=st.glow_px,
        before_dim=st.before_dim, before_saturation=st.before_saturation,
        movement=st.movement_choice if st.movement_choice in ("slide", "scale") else "none")


def _cycle(rng: random.Random, items: list[str], count: int) -> list[str]:
    """A shuffled list repeated, so nothing repeats until every item was used."""
    pool = items[:]
    rng.shuffle(pool)
    return [pool[i % len(pool)] for i in range(count)]


def _random_both(rng: random.Random, count: int, st: Settings) -> list[WipeSpec]:
    """v0.3's choosing, unchanged: a shuffled style list, directions flipped when a style repeats."""
    styles = st.wipe_styles()[:]
    rng.shuffle(styles)
    specs, used_dirs = [], {}
    for i in range(count):
        style = styles[i % len(styles)]
        prev = used_dirs.get(style, [])
        direction = -prev[-1] if prev else rng.choice([1, -1])
        used_dirs.setdefault(style, []).append(direction)
        specs.append(_spec(rng, st, style, direction))
    return specs


def pick_wipe_specs(rng: random.Random, count: int, st: Settings) -> list[WipeSpec]:
    shape, move = st.wipe_shape_choice, st.wipe_move_choice
    if shape == "random" and move == "random":
        return _random_both(rng, count, st)
    if shape != "random" and move != "random":
        shapes, moves = [shape] * count, [move] * count
    elif shape != "random":                                    # shape fixed, direction random
        options = ["ltr", "rtl"] if shape == "angled" else MOVES
        shapes, moves = [shape] * count, _cycle(rng, options, count)
    else:                                                      # direction fixed, shape random
        options = ["hard", "soft"] if move in ("ttb", "btt") else ["hard", "soft", "angled"]
        shapes, moves = _cycle(rng, options, count), [move] * count
    specs = []
    for sh, mv in zip(shapes, moves):
        style, direction, up_down = engine_style(sh, mv)
        specs.append(_spec(rng, st, style, direction, up_down))
    return specs
