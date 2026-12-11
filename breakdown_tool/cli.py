"""Command-line runner. Same engine as the window, no GUI needed.

    python -m breakdown_tool.cli shots            (uses shots/INPUT, shots/ASSETS, shots/OUTPUT)
    python -m breakdown_tool.cli shots --template D --seed 42
    python -m breakdown_tool.cli shots --preset clear --set wipe_move_choice=ltr --preview
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import fields
from pathlib import Path

from .project import ShotError, load_shot
from .presets import PRESETS, apply_preset
from .preview_file import default_preview_path, make_preview, preview_size
from .render import default_output_path, render
from .matching import find_asset_frames
from .templates import build_plan
from . import media
from . import settings as settings_mod


PRESET_NAMES = list(PRESETS)


def apply_sets(st, pairs: list[str]):
    """--set key=value: change any Settings key for this run only. Values are read by the key's type."""
    kinds = {f.name: type(getattr(st, f.name)) for f in fields(st)}
    for pair in pairs:
        key, sep, raw = pair.partition("=")
        key = key.strip()
        if not sep or key not in kinds:
            raise ValueError(f"--set {pair!r}: use key=value with a Settings key (unknown key {key!r}).")
        kind = kinds[key]
        if kind is bool:
            low = raw.strip().lower()
            if low not in ("1", "0", "true", "false", "on", "off", "yes", "no"):
                raise ValueError(f"--set {pair!r}: {key} is on/off (true or false).")
            value = low in ("1", "true", "on", "yes")
        elif kind in (int, float):
            value = kind(raw)
        elif kind is list:
            value = [x for x in raw.replace(",", " ").split() if x]
        else:
            value = raw
        setattr(st, key, value)


def show_timings(args, stages: dict):
    """--timings: the stage table (seconds) of this run, printed and written to render.log."""
    if not args.timings or not stages:
        return
    lines = ["Stage                      seconds"] + [f"{k:<26} {v:7.1f}" for k, v in stages.items()]
    print("\n".join(lines))
    media.log("TIMINGS\n" + "\n".join(lines))


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Generate a VFX breakdown video from INPUT / ASSETS / OUTPUT folders.")
    ap.add_argument("shot_dir", help="Folder that contains INPUT, ASSETS and OUTPUT sub-folders")
    ap.add_argument("--template", choices=list("ABCDEFGabcdefg"), help="Lock a template (default: random)")
    ap.add_argument("--seed", type=int, help="Random seed (same seed = same look)")
    ap.add_argument("--out", help="Output file (default: BREAKDOWN/<comp>_breakdown_v001.<ext>)")
    ap.add_argument("--no-verify", action="store_true", help="Skip the frame-hash check of the final comp section")
    ap.add_argument("--dry-run", action="store_true", help="Only print the plan")
    ap.add_argument("--preset", choices=PRESET_NAMES, help="One-click preset: clean, clear (Clear change), show (Showcase), quick")
    ap.add_argument("--set", dest="sets", action="append", default=[], metavar="KEY=VALUE",
                    help="Change one setting for this run (repeatable), e.g. --set teaser_on=true")
    ap.add_argument("--preview", action="store_true",
                    help="Make the small quick-preview file (half size, H.264) instead of the real export")
    ap.add_argument("--cpu-share", type=int, metavar="N", help="Percent of the PC's cores this run may use (25-100; default from settings, 65)")
    ap.add_argument("--plain", action="store_true",
                    help="The reference path: one piece, this process, v0.4 drawing and encoders, no GPU")
    ap.add_argument("--timings", action="store_true", help="Print the stage table of this run (also written to render.log)")
    ap.add_argument("--preview-tag", default="", help="Add _TAG to the preview file name (used by the test .bat files)")
    args = ap.parse_args(argv)

    root = Path(args.shot_dir)
    try:
        shot = load_shot(root / "INPUT", root / "ASSETS", root / "OUTPUT")
    except ShotError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2

    print(f"Plate : {Path(shot.plate.path).name}  {shot.plate.describe()}  ({shot.plate.frame_count} frames)")
    print(f"Comp  : {Path(shot.comp.path).name}  {shot.comp.describe()}  ({shot.comp.frame_count} frames)")
    for a in shot.assets:
        print(f"Asset : {Path(a.path).name}  {a.info.describe()}" + ("  -> upscale" if a.needs_upscale else ""))
    for w in shot.warnings:
        print(f"Note  : {w}")

    st = settings_mod.load()
    try:
        if args.preset:
            apply_preset(st, args.preset)
        apply_sets(st, args.sets)
    except ValueError as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    if args.cpu_share is not None:
        st.cpu_share = max(25, min(100, args.cpu_share))
    if st.auto_match_asset_frame:
        for note in find_asset_frames(shot):
            print(f"Match : {note}")
    size = preview_size(shot.width, shot.height) if args.preview else None
    plan = build_plan(shot, seed=args.seed, template=args.template, settings=st, size=size)
    print()
    print(plan.summary())
    for name, pc in plan.skipped:
        print(f"Skipped '{name}': only {pc:.1f} % change")
    fps = shot.plate.fps_float
    print(f"Breakdown part: {plan.total_frames} frames ({plan.total_frames / fps:.1f} s) + final comp "
          f"{shot.comp.frame_count} frames ({shot.comp.frame_count / fps:.1f} s)")
    if args.dry_run:
        return 0

    def progress(done, total, msg):
        pct = 100 * done / max(1, total)
        print(f"\r  {pct:5.1f}%  {msg[:70]:<70}", end="", flush=True)

    if args.preview:
        out = args.out or default_preview_path(shot, root / "BREAKDOWN", args.preview_tag)
        stages: dict = {}
        pres = make_preview(shot, plan, out, progress=progress, settings=st, plain=args.plain, timings=stages)
        print()
        print(f"Preview done in {pres.seconds:.1f} s -> {pres.output_path}")
        print(f"{pres.total_frames} frames = {pres.total_frames / fps:.1f} s at {pres.size[0]}x{pres.size[1]}. "
              f"This is only a preview; the real export is made without --preview.")
        for w in pres.warnings:
            print(f"Note: {w}")
        show_timings(args, stages)
        return 0 if not pres.warnings else 1

    out = args.out or default_output_path(shot, root / "BREAKDOWN")

    stages = {}
    result = render(shot, plan, out, progress=progress, verify=(not args.no_verify) and st.verify_comp,
                    settings=st, plain=args.plain, timings=stages)
    print()
    print(f"Done in {result.seconds:.1f} s -> {result.output_path}")
    print(f"Total {result.total_frames} frames = {result.total_frames / fps:.1f} s at {fps:g} fps")
    if result.comp_verified is True:
        print("Final comp section verified: identical to the original, frame for frame.")
    elif result.comp_verified is False:
        print("WARNING: final comp verification FAILED.")
    for w in result.warnings:
        print(f"Note: {w}")
    show_timings(args, stages)
    return 0 if result.comp_verified is not False else 1


if __name__ == "__main__":
    import multiprocessing
    multiprocessing.freeze_support()
    sys.exit(main())
