"""Prints a JSON 'signature' of the plans a package builds, so v0.3 and v0.4 can be compared in two processes.

    python plan_signature.py <package root> <shot folder> [clean] [orders.json]

With 'clean' the v0.4 Clean preset is applied (and no wipe shape / direction is picked: both stay Random).
"""
import dataclasses
import json
import os
import sys
from pathlib import Path

root, shot_dir = Path(sys.argv[1]), Path(sys.argv[2])
sys.path.insert(0, str(root))
from breakdown_tool import templates                      # noqa: E402
from breakdown_tool.project import load_shot               # noqa: E402
from breakdown_tool.settings import Settings               # noqa: E402

if len(sys.argv) > 3 and sys.argv[3] == "clean":
    from breakdown_tool.presets import apply_preset        # noqa: E402
    apply_preset(Settings(), "clean")

SPEC_FIELDS = ["style", "direction", "angle_deg", "softness", "line", "line_width_px", "line_brightness", "line_color",
               "glow_px"]
SKIP = {"stack", "layer", "before", "after", "label"}


def seg_sig(seg):
    d = {"type": type(seg).__name__}
    for f in dataclasses.fields(seg):
        if f.name in SKIP:
            continue
        v = getattr(seg, f.name)
        if f.name == "spec" and v is not None:
            v = {k: getattr(v, k) for k in SPEC_FIELDS}
        d[f.name] = v
    if hasattr(seg, "layer") and seg.layer is not None:
        d["layer"] = seg.layer.asset.name
    for side in ("stack", "before", "after"):
        s = getattr(seg, side, None)
        d[side] = None if s is None else [l.asset.name for l in s.layers]
    return d


# v0.5 (card 4.11): the list order is the reveal order. orders.json = {"<seed>-<template>": [asset names]} from v0.3's run;
# each plan is then built with the assets in v0.3's shuffled order, so only the way the order is chosen differs.
orders = json.loads(Path(sys.argv[4]).read_text()) if len(sys.argv) > 4 else None
shot = load_shot(shot_dir / "INPUT", shot_dir / "ASSETS", shot_dir / "OUTPUT")
out = {}
for seed in (1, 2, 42):
    for tmpl in list("ABCDEFG") + [None]:
        st = Settings()
        if len(sys.argv) > 3 and sys.argv[3] == "clean":
            apply_preset(st, "clean")
        state = Path.home() / ".vfx_breakdown_tool.json"
        if state.exists():
            state.unlink()
        if orders is not None:
            by_name = {a.name: a for a in shot.assets}
            shot.assets = [by_name[n] for n in orders[f"{seed}-{tmpl}"]]
        plan = templates.build_plan(shot, seed=seed, template=tmpl, settings=st)
        out[f"{seed}-{tmpl}"] = {"template": plan.template, "order": plan.asset_order,
                                 "segments": [seg_sig(s) for s in plan.segments]}
print(json.dumps(out, sort_keys=True, default=str))
