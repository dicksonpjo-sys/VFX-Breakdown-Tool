"""Command-line runner. Same engine as the window, no GUI needed.

    python -m breakdown_tool.cli shots            (uses shots/INPUT, shots/ASSETS, shots/OUTPUT)
    python -m breakdown_tool.cli shots --template D --seed 42
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .project import ShotError, load_shot
from .render import default_output_path, render
from .matching import find_asset_frames
from .templates import build_plan
from . import settings as settings_mod


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description="Generate a VFX breakdown video from INPUT / ASSETS / OUTPUT folders.")
    ap.add_argument("shot_dir", help="Folder that contains INPUT, ASSETS and OUTPUT sub-folders")
    ap.add_argument("--template", choices=list("ABCDEFGabcdefg"), help="Lock a template (default: random)")
    ap.add_argument("--seed", type=int, help="Random seed (same seed = same look)")
    ap.add_argument("--out", help="Output file (default: BREAKDOWN/<comp>_breakdown_v001.<ext>)")
    ap.add_argument("--no-verify", action="store_true", help="Skip the frame-hash check of the final comp section")
    ap.add_argument("--dry-run", action="store_true", help="Only print the plan")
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
    if st.auto_match_asset_frame:
        for note in find_asset_frames(shot):
            print(f"Match : {note}")
    plan = build_plan(shot, seed=args.seed, template=args.template, settings=st)
    print()
    print(plan.summary())
    fps = shot.plate.fps_float
    print(f"Breakdown part: {plan.total_frames} frames ({plan.total_frames / fps:.1f} s) + final comp "
          f"{shot.comp.frame_count} frames ({shot.comp.frame_count / fps:.1f} s)")
    if args.dry_run:
        return 0

    out = args.out or default_output_path(shot, root / "BREAKDOWN")

    def progress(done, total, msg):
        pct = 100 * done / max(1, total)
        print(f"\r  {pct:5.1f}%  {msg[:70]:<70}", end="", flush=True)

    result = render(shot, plan, out, progress=progress, verify=(not args.no_verify) and st.verify_comp)
    print()
    print(f"Done in {result.seconds:.1f} s -> {result.output_path}")
    print(f"Total {result.total_frames} frames = {result.total_frames / fps:.1f} s at {fps:g} fps")
    if result.comp_verified is True:
        print("Final comp section verified: identical to the original, frame for frame.")
    elif result.comp_verified is False:
        print("WARNING: final comp verification FAILED.")
    for w in result.warnings:
        print(f"Note: {w}")
    return 0 if result.comp_verified is not False else 1


if __name__ == "__main__":
    sys.exit(main())
