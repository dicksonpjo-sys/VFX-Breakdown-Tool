"""What the video will do, as a list of stages (a port of the prototype's `stages()`), and its summary lines.

Pure Python, no Qt: the window shows it as text now, and the small preview plays it in checkpoint 3.
Directions here are the prototype letters: L left to right, R right to left, T top to bottom, B bottom to top.
"""
from __future__ import annotations

from . import standin

DIR_OF = {"ltr": "L", "rtl": "R", "ttb": "T", "btt": "B"}
ARROW = {"L": "Left → Right", "R": "Right → Left", "T": "Top → Bottom", "B": "Bottom → Top"}
SHAPE_NAME = {"hard": "hard edge", "soft": "soft edge", "angled": "angled", "grading": "grading"}
TPL_NAME = {"A": "Direct jump", "B": "Replay", "C": "Reverse", "D": "Play-stop-wipe", "E": "Split screen",
            "F": "Matte flash", "G": "Flicker"}
PACE = {"fast": (0.9, 0.15, 0.5, 0.30), "normal": (1.4, 0.15, 0.7, 0.50), "slow": (2.0, 0.10, 1.0, 0.70)}
PARTS = [("start", "PLATE", "#4b5546"), ("work", "YOUR WORK, 1 BY 1", "#6b4a1f"),
         ("ba", "BEFORE | AFTER", "#3f4a5e"), ("final", "FINAL COMP", "#2e4c38")]


def pace_numbers(st) -> tuple[float, float, float, float]:
    """(first wipe, shrink per wipe, shortest wipe, hold after) for the picked speed."""
    if st.pacing_preset in PACE:
        return PACE[st.pacing_preset]
    return (st.wipe_duration, 0.0, st.wipe_duration, st.hold_after_wipe)


def wipe_seconds(st, i: int) -> float:
    first, decay, lo, _hold = pace_numbers(st)
    return max(lo, first * (1 - decay) ** i) if decay else first


def stages(st, shot_name: str = "SH010") -> list[dict]:
    """The stand-in's whole video from the current choices."""
    first, decay, lo, hold = pace_numbers(st)
    tpl = "D" if st.template_choice == "random" else st.template_choice
    out: list[dict] = []

    def add(**o):
        o.setdefault("play", max(0.9, o["secs"]))
        out.append(o)

    if st.teaser_on:
        add(kind="teaser", part="start", tag="COMP", bar="Final comp", secs=st.teaser_seconds,
            label="Comp teaser: a short look at the finished shot first")
    plate_say = {"D": "The original plate plays, then stops on the frame where your work goes",
                 "A": "The original plate plays, then jumps straight to the frame where your work goes"}.get(tpl, "The original plate plays")
    add(kind="plate", part="start", tag="PLATE", bar="Plate", label=plate_say, secs=4.0, play=1.0, short=True)
    if tpl == "B":
        add(kind="replay", part="start", tag="PLATE AGAIN", bar="Plate", secs=2.0, play=0.9, short=True,
            label="Replay: the plate plays a second time, up to the frame where your work goes")
    if tpl == "C":
        add(kind="reverse", part="start", tag="PLATE, BACKWARDS", bar="Plate", secs=2.0, play=0.9, short=True,
            label="Reverse: the plate runs backwards to the frame where your work goes")
    todo = [i for i in range(4) if not (st.skip_tiny_on and i == standin.TINY)]
    dirs, shapes = ["L", "T", "R", "B"], ["hard", "soft", "angled"]
    for n, ai in enumerate(todo):
        name = standin.ASSET_NAMES[ai]
        x = dict(asset=ai, part="work", before=tuple(todo[:n]), after=tuple(todo[:n + 1]))
        d = DIR_OF.get(st.wipe_move_choice) or dirs[n % 4]
        shape = st.wipe_shape_choice if st.wipe_shape_choice != "random" else shapes[n % 3]
        move = "none" if shape == "grading" else st.movement_choice
        of = f" ({n + 1} of {len(todo)})"
        if tpl == "F":
            add(kind="matte", tag="MATTE", bar=f"{name} matte", secs=0.4, label=f"Matte flash: the shape of {name}{of} in white", **x)
        if st.diff_flash_on:
            add(kind="diff", tag="CHANGED PIXELS", bar=f"{name} difference", secs=st.diff_flash_seconds,
                label=f"Difference flash: only the pixels {name}{of} changes", **x)
        if tpl == "G":
            add(kind="flicker", tag="FLICKER", bar=name, secs=0.5, label=f"Flicker: quick cuts between before and after {name}{of}", **x)
        w = wipe_seconds(st, n) * (st.grading_slowdown if shape == "grading" else 1)
        split = tpl == "E"
        mv_say = ", sliding in" if move == "slide" else ", scaling up" if move == "scale" else ""
        add(kind="wipe", tag="PLATE" if split else f"WIPE {n + 1}/{len(todo)}", tagR=f"WIPE {n + 1}/{len(todo)}" if split else "",
            bar=name, dir=d, shape=shape, move=move, split=split,
            label=("Split screen, plate left: wipe in " if split else "Wipe in ") + f"{name}{of}: {SHAPE_NAME[shape]}, {ARROW[d]}{mv_say}",
            secs=round((w + hold) * 10) / 10, **x)
    add(kind="morph", part="work", tag="GRADE", bar="Final comp", before=tuple(todo), secs=1.0,
        label="The colours blend from the plate grade into the comp grade")
    if st.ending_on:
        add(kind="swing", part="ba", tag="PLATE", tagR="COMP", bar="Plate | Final comp", secs=st.ending_seconds,
            label="Before | after: plate left, comp right; the divider sweeps across and back, then slides away")
    add(kind="comp", part="final", tag="FINAL COMP", bar="", secs=4.0, play=1.5, short=True,
        label="Your final comp plays in full, untouched (the exact delivered file)")
    return out


def total_seconds(st) -> float:
    return round(sum(s["secs"] for s in stages(st)) * 10) / 10


def parts_of(st_list: list[dict]) -> list[tuple[str, str, str, float]]:
    """The strip: (key, label, colour, width weight) for the parts present, widths by play time with a minimum."""
    play = sum(s["play"] for s in st_list)
    mins = {"start": 0.17, "work": 0.0, "ba": 0.36, "final": 0.27}
    res = []
    for key, lab, col in PARTS:
        pp = sum(s["play"] for s in st_list if s["part"] == key)
        if pp:
            res.append((key, lab, col, max(pp, play * mins[key])))
    return res


def summary(st) -> list[tuple[str, str]]:
    todo = 3 if st.skip_tiny_on else 4
    tpl = ("Random (this time D · Play-stop-wipe)" if st.template_choice == "random"
           else f"{st.template_choice} · {TPL_NAME[st.template_choice]}")
    shape = "mixed shapes" if st.wipe_shape_choice == "random" else SHAPE_NAME[st.wipe_shape_choice]
    way = "mixed directions" if st.wipe_move_choice == "random" else ARROW[DIR_OF[st.wipe_move_choice]]
    move = ", no movement" if (st.wipe_shape_choice == "grading" or st.movement_choice == "none") else (
        ", sliding in" if st.movement_choice == "slide" else ", scaling up")
    speed = {"custom": f"Custom ({st.wipe_duration:g} s each)", "fast": "Fast, later wipes shorter",
             "normal": "Normal, later wipes shorter", "slow": "Slow, later wipes shorter"}[st.pacing_preset]
    adds = [n for n, on in (("comp teaser", st.teaser_on), ("difference flash", st.diff_flash_on), ("skip tiny", st.skip_tiny_on),
                            ("before | after", st.ending_on), ("label bar", st.label_bar_on)) if on]
    return [("Style", tpl),
            ("Opens with", f"Comp teaser ({st.teaser_seconds:g} s), then the plate" if st.teaser_on else "The plate"),
            ("Your work", f"{todo} assets, one by one" + (" (dust_fix skipped)" if st.skip_tiny_on else "")),
            ("Wipes", f"{shape}, {way}{move}"),
            ("Speed", speed),
            ("Ends with", ("Before | after, then " if st.ending_on else "") + "the full final comp, untouched"),
            ("Add-ons on", ", ".join(adds) or "none")]
