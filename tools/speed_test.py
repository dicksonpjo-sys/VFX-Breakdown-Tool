"""Speed test for Dickson (speed_test.bat): old way vs new way on a 1080p test shot, and proof the pictures match.

    python tools/speed_test.py [h264] [--size WxH]

Prints:  Old way: N s   /   New way: N s   /   Same picture: yes   /   Speed: ...
The shot is made in `speed_test_shot` next to the tool (deleted and made again each run)."""
import hashlib
import multiprocessing
import os
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


def main() -> int:
    from breakdown_tool import media
    from breakdown_tool.presets import apply_preset
    from breakdown_tool.project import load_shot
    from breakdown_tool.render import render
    from breakdown_tool.segments import write_segments
    from breakdown_tool.settings import Settings
    from breakdown_tool.templates import build_plan

    argv = sys.argv[1:]
    h264 = "h264" in argv
    size = argv[argv.index("--size") + 1] if "--size" in argv else "1920x1080"
    shot_dir = ROOT / "speed_test_shot"
    shutil.rmtree(shot_dir, ignore_errors=True)
    print(f"Making a {size} test shot ({'H.264' if h264 else 'ProRes'} final comp). A moment...")
    subprocess.run([sys.executable, str(ROOT / "tools" / "make_test_shot.py"), str(shot_dir), "--size", size,
                    *(["--h264"] if h264 else [])], check=True, stdout=subprocess.DEVNULL)
    shot = load_shot(shot_dir / "INPUT", shot_dir / "ASSETS", shot_dir / "OUTPUT")
    st = apply_preset(Settings(), "clear")
    plan = build_plan(shot, seed=7, template="A", settings=st)
    out = shot_dir / "BREAKDOWN"
    out.mkdir(exist_ok=True)

    print("Making it the old way (one piece, v0.4 maths and encoders)...")
    t = time.time()
    r_old = render(shot, plan, str(out / "old_way.mov"), settings=st, plain=True)
    old = time.time() - t
    print("Making it the new way...")
    t = time.time()
    r_new = render(shot, plan, str(out / "new_way.mov"), settings=st)
    new = time.time() - t

    print("Comparing the drawn pictures frame by frame...")

    def hashes(plain):
        hs = []
        write_segments(shot, plan, lambda f: hs.append(hashlib.md5(f.tobytes()).hexdigest()), lambda *a: None,
                       plan.total_frames, plain=plain)
        return hs
    same = hashes(True) == hashes(False)
    ok = same and r_old.comp_verified and r_new.comp_verified

    cores = st.cores_used()
    try:
        from breakdown_tool import accel
        speed = accel.speed_line(cores)
    except Exception:  # noqa: BLE001   (the GPU probe belongs to checkpoint 2)
        speed = f"Speed: CPU only, using {cores} of {os.cpu_count()} cores"
    print()
    print(f"Old way: {old:.1f} s")
    print(f"New way: {new:.1f} s")
    print(f"Same picture: {'yes' if same else 'NO'}")
    print(speed)
    verdicts = (r_old.comp_verified, r_new.comp_verified)
    if False not in verdicts and None in verdicts:      # the check itself could not run (0 tail hashes): not a mismatch
        print("Comp check: could not verify (see render.log)")
    if not ok:
        print("Something did not check out: send render.log from speed_test_shot\\BREAKDOWN to the Desk.")
    return 0 if ok else 1


if __name__ == "__main__":
    multiprocessing.freeze_support()
    sys.exit(main())
