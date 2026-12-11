"""v0.5 checkpoint 1, tests 5.1 and 5.2: the fast CPU path draws exactly the same pictures as the plain path.

Drawn frames (the RGB arrays handed to the encoder) are hashed: plain path (v0.4 maths), new strip drawing in one
piece, and the same plan cut into chunks. All must be identical, template by template and preset by preset."""
import hashlib

import numpy as np
import pytest

from breakdown_tool import settings as settings_mod
from breakdown_tool.parallel import split_chunks
from breakdown_tool.presets import apply_preset
from breakdown_tool.project import load_shot
from breakdown_tool.segments import write_segments
from breakdown_tool.templates import build_plan


def drawn(shot, plan, **kw):
    out = []
    write_segments(shot, plan, lambda f: out.append(hashlib.md5(np.ascontiguousarray(f).tobytes()).hexdigest()),
                   lambda *a: None, plan.total_frames, **kw)
    return out


@pytest.fixture(scope="module")
def shot(shot_dir):
    return load_shot(shot_dir / "INPUT", shot_dir / "ASSETS", shot_dir / "OUTPUT")


@pytest.mark.parametrize("preset", ["clean", "clear", "show"])
@pytest.mark.parametrize("template", list("ABCDEFG"))
def test_same_pictures(shot, preset, template):
    st = settings_mod.Settings()
    apply_preset(st, preset)
    plan = build_plan(shot, seed=7, template=template, settings=st)
    plain = drawn(shot, plan, plain=True)
    assert len(plain) == plan.total_frames
    assert drawn(shot, plan) == plain
    n = plan.total_frames
    cuts = [0, n // 5, n // 2 + 3, n - 7, n]
    chunked = []
    for a, b in zip(cuts, cuts[1:]):
        chunked += drawn(shot, plan, frames=(a, b))
    assert chunked == plain


def test_chunk_plan(shot):
    plan = build_plan(shot, seed=7, template="A", settings=settings_mod.Settings())
    for workers in (1, 2, 3, 8):
        chunks = split_chunks(plan, workers)
        assert chunks[0][0] == 0 and chunks[-1][1] == plan.total_frames
        assert all(b == c for (_, b), (c, _) in zip(chunks, chunks[1:]))
        if len(chunks) > 1:
            assert all(b - a >= 24 for a, b in chunks)
    assert split_chunks(plan, 1) == [(0, plan.total_frames)]
    assert len(split_chunks(plan, 2)) <= 4
