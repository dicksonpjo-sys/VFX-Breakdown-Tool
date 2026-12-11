"""Saves the checkpoint-1 video frames (960 px wide PNGs) so they can be looked at.

    python tools/save_v04_frames.py <shot folder> [output folder]     (default output: docs/screenshots)
"""
import sys
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from breakdown_tool.presets import apply_preset                      # noqa: E402
from breakdown_tool.project import load_shot                         # noqa: E402
from breakdown_tool.segments import write_segments                   # noqa: E402
from breakdown_tool.settings import Settings                         # noqa: E402
from breakdown_tool.templates import BeforeAfter, CompPlay, DiffFlash, Plan, Play, Wipe, build_plan   # noqa: E402

shot_dir = Path(sys.argv[1])
out = Path(sys.argv[2]) if len(sys.argv) > 2 else ROOT / "docs" / "screenshots"
out.mkdir(parents=True, exist_ok=True)
shot = load_shot(shot_dir / "INPUT", shot_dir / "ASSETS", shot_dir / "OUTPUT")


def plan_for(**kw):
    st = apply_preset(Settings(), kw.pop("preset", "clean"))
    for k, v in kw.items():
        setattr(st, k, v)
    return build_plan(shot, seed=5, template="A", settings=st)


def frames(plan, seg):
    got = []
    sub = Plan(template="A", seed=0, segments=[seg], asset_order=[], wipe_styles=[], label_bar=plan.label_bar,
               ending_line=plan.ending_line)
    write_segments(shot, sub, got.append, lambda *a: None, 1)
    return got


def save(name, pic):
    h, w = pic.shape[:2]
    pic = cv2.resize(pic, (960, int(round(h * 960 / w))), interpolation=cv2.INTER_AREA)
    cv2.imwrite(str(out / f"{name}.png"), cv2.cvtColor(pic, cv2.COLOR_RGB2BGR))
    print("saved", name)


def fire_wipe(plan):
    return next(s for s in plan.segments if isinstance(s, Wipe) and "fire" in s.asset_name)


p = plan_for(ending_on=True)
ba = next(s for s in p.segments if isinstance(s, BeforeAfter))
f = frames(p, ba)
save("v04_before_after_rest", f[0])
save("v04_before_after_sweep_right", f[30])
save("v04_before_after_sweep_left", f[61])
save("v04_before_after_slide_away", f[86])
for d in ("ltr", "rtl", "ttb", "btt"):
    p = plan_for(wipe_shape_choice="hard", wipe_move_choice=d)
    w = fire_wipe(p)
    save(f"v04_dir_{d}", frames(p, w)[int(w.frames * 0.4)])
p = plan_for(teaser_on=True)
save("v04_teaser", frames(p, next(s for s in p.segments if isinstance(s, CompPlay)))[6])
for mv in ("slide", "scale"):
    p = plan_for(movement_choice=mv, wipe_shape_choice="hard", wipe_move_choice="ltr")
    w = fire_wipe(p)
    save(f"v04_{mv}_mid", frames(p, w)[int(w.frames * 0.45)])
p = plan_for(wipe_shape_choice="grading", wipe_move_choice="ltr")
w = fire_wipe(p)
save("v04_grading_mid", frames(p, w)[w.frames // 2])
p = plan_for(diff_flash_on=True)
save("v04_diff_flash", frames(p, next(s for s in p.segments if isinstance(s, DiffFlash) and "paintover" in s.label))[3])
p = plan_for(label_bar_on=True)
save("v04_label_plate", frames(p, next(s for s in p.segments if isinstance(s, Play)))[10])
w = fire_wipe(p)
save("v04_label_asset", frames(p, w)[w.frames // 2])
