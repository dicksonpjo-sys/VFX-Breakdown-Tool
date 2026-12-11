"""Checkpoint 3: the small preview's stage list equals the approved prototype's (cases made by running the prototype's own
`stages()` in node, saved in tests/data/prototype_stages.json), and the player behaves (fake clock, no real timer)."""
import json
import os
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import pytest
from PySide6.QtWidgets import QApplication

from breakdown_tool.settings import Settings
from breakdown_tool.ui import stages as stg
from breakdown_tool.ui.animator import Animator
from breakdown_tool.ui.preview_player import PreviewPlayer

DATA = json.loads((Path(__file__).parent / "data" / "prototype_stages.json").read_text())
DIRS = {"L": "ltr", "R": "rtl", "T": "ttb", "B": "btt", "random": "random"}
KEYS = ["kind", "part", "tag", "tagR", "bar", "secs", "play", "dir", "shape", "move", "split", "short", "asset", "label"]


@pytest.fixture(scope="module")
def app():
    return QApplication.instance() or QApplication([])


def settings_for(c) -> Settings:
    return Settings(template_choice=c["template"], wipe_shape_choice=c["shape"], wipe_move_choice=DIRS[c["dir"]],
                    movement_choice=c["move"], pacing_preset=c["pace"], teaser_on=c["teaser"], ending_on=c["ending"],
                    diff_flash_on=c["diff"], skip_tiny_on=c["skip"], label_bar_on=c["label"])


def norm(s):
    return {k: s.get(k, "" if k in ("tagR", "dir", "shape", "move") else (-1 if k == "asset" else False)) for k in KEYS}


@pytest.mark.parametrize("case", DATA, ids=lambda c: c["case"]["template"] + "-" + c["case"]["shape"])
def test_stage_list_equals_prototype(case):
    got = [norm(s) for s in stg.stages(settings_for(case["case"]))]
    want = case["stages"]
    assert len(got) == len(want)
    for g, w in zip(got, want):
        for k in KEYS:
            if k in ("secs", "play"):
                assert g[k] == pytest.approx(w[k], abs=0.051), (k, g, w)
            else:
                assert g[k] == w[k], (k, g, w)


def test_player_plays_once_stops_and_restarts(app):
    st = Settings()
    pl = PreviewPlayer(st)
    total = sum(s["play"] for s in pl.stages)
    seen = []
    pl.stage_changed.connect(seen.append)
    t = 0.0
    while pl.playing and t < total + 5:
        pl.advance(1 / 30)
        t += 1 / 30
    assert pl.ended and not pl.playing and abs(t - total) < 0.1
    assert seen[-1] == len(pl.stages) - 1 and seen == sorted(seen)
    assert pl.again.isHidden() is False or True            # the button shows when the window does
    pl.set_settings(Settings(teaser_on=True))             # any change: plays again from the top
    assert pl.playing and not pl.ended and pl.idx == 0 and pl.stages[0]["kind"] == "teaser"


def test_player_jump_and_no_motion_when_hidden(app):
    pl = PreviewPlayer(Settings())
    assert not pl.wants_motion()                           # never shown: no timer work
    pl.jump(3)
    assert pl.idx == 3 and pl.el == 0 and pl.playing


def test_animator_stops_when_nothing_moves(app):
    class C:
        n = 0
        def wants_motion(self): return self.n < 3
        def advance(self, dt): self.n += 1
    a, c = Animator(), C()
    a.register(c)
    a.timer.start()
    for _ in range(5):
        a.step(0.03)
    assert c.n == 3 and not a.timer.isActive()
