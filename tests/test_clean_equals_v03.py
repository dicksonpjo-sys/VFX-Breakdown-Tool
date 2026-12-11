"""Test 1 of the card: the Clean preset (Style, Shape, Direction on Random) gives v0.3's plan, exactly."""
import json
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
V03_COMMIT = "5c7bbca"      # the last commit before v0.4 work: v0.3's templates.py, compositor.py, settings.py


def _v03_tree(tmp_path):
    out = tmp_path / "v03"
    out.mkdir()
    try:
        tar = subprocess.run(["git", "archive", V03_COMMIT, "breakdown_tool"], cwd=ROOT, check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        pytest.skip("v0.3 is not in this checkout's git history")
    subprocess.run(["tar", "-x", "-C", str(out)], input=tar.stdout, check=True)
    return out


def _signature(package_root, shot, home, *extra):          # extra: "clean" and / or a path to orders.json
    env = {"HOME": str(home), "PATH": __import__("os").environ["PATH"], "USERPROFILE": str(home)}
    r = subprocess.run([sys.executable, str(ROOT / "tests" / "plan_signature.py"), str(package_root), str(shot), *extra],
                       capture_output=True, text=True, env=env)
    assert r.returncode == 0, r.stderr
    return json.loads(r.stdout)


def test_clean_plan_equals_v03(shot_dir, tmp_path):
    old = _signature(_v03_tree(tmp_path), shot_dir, tmp_path / "h1")
    # Card 4.11 (v0.5): reveal order is now the list order, no longer a random shuffle. So the new run is fed each v0.3
    # plan's own asset order; everything else (template, wipes, frames, timings) must still equal v0.3 exactly.
    orders = tmp_path / "orders.json"
    orders.write_text(json.dumps({k: v["order"] for k, v in old.items()}))
    new = _signature(ROOT, shot_dir, tmp_path / "h2", "clean", str(orders))
    assert old.keys() == new.keys() and len(old) == 24
    for key in old:
        assert old[key] == new[key], key
    plain = _signature(ROOT, shot_dir, tmp_path / "h3", "clean")                    # never dragged: name order
    names = sorted(plain["1-A"]["order"])
    assert all(p["order"] == names for p in plain.values())
