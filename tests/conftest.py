"""Shared test setup: small synthetic shots made with tools/make_test_shot.py (needs ffmpeg and OpenCV)."""
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))


@pytest.fixture(autouse=True)
def _no_template_memory(tmp_path, monkeypatch):
    """The planner remembers the last template in the home folder; tests must not."""
    monkeypatch.setattr("breakdown_tool.templates._state_path", lambda: tmp_path / "state.json")


def _make(folder: Path, *flags):
    subprocess.run([sys.executable, str(ROOT / "tools" / "make_test_shot.py"), str(folder), *flags], check=True,
                   capture_output=True)
    return folder


@pytest.fixture(scope="session")
def shot_dir(tmp_path_factory):
    """640x360, 1.5 s: plate, comp, a fire clip, a paint-over png and a tiny asset (0.3 %)."""
    return _make(tmp_path_factory.mktemp("shot") / "SH010", "--small", "--tiny")


@pytest.fixture(scope="session")
def shot4_dir(tmp_path_factory):
    """Four real assets (for the pacing numbers): the fire clip twice more, the paint-over and the tiny one."""
    d = _make(tmp_path_factory.mktemp("shot4") / "SH020", "--small", "--tiny")
    shutil.copy(d / "ASSETS" / "ai_fire_small.mp4", d / "ASSETS" / "fire_two.mp4")
    return d


@pytest.fixture(scope="session")
def fire_dir(tmp_path_factory):
    """One opaque asset only (the whole frame changes): for 'which side is revealed first' checks."""
    d = _make(tmp_path_factory.mktemp("fire") / "SH030", "--small")
    (d / "ASSETS" / "paintover.png").unlink()
    return d


def load(d: Path):
    from breakdown_tool.project import load_shot
    return load_shot(d / "INPUT", d / "ASSETS", d / "OUTPUT")
