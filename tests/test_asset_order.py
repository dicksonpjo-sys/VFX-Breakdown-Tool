"""Card 4.11: the asset list order is the reveal order; saved per shot; reset; drag in the panel."""
import json
import os
import shutil
from pathlib import Path

from breakdown_tool import templates
from breakdown_tool.project import load_shot
from breakdown_tool.projects import Project, apply_order, move_name
from breakdown_tool.settings import Settings


def make_project(tmp_path, shot_dir):
    proj = Project.create(tmp_path / "projects", "P")
    sf = proj.add_shot("S1")
    for kind in ("INPUT", "ASSETS", "OUTPUT"):
        for f in (shot_dir / kind).iterdir():
            if f.is_file():
                shutil.copy2(f, sf.folder(kind) / f.name)
    return proj, sf


def shot_of(sf):
    return load_shot(sf.folder("INPUT"), sf.folder("ASSETS"), sf.folder("OUTPUT"), asset_order=sf.asset_names())


def test_move_name_and_apply_order(tmp_path):
    assert move_name(["a", "b", "c", "d"], "d", 0) == ["d", "a", "b", "c"]
    assert move_name(["a", "b", "c", "d"], "a", 4) == ["b", "c", "d", "a"]
    assert move_name(["a", "b", "c", "d"], "b", 3) == ["a", "c", "b", "d"]
    files = [Path(n) for n in ("a.png", "b.png", "c.png")]
    assert [f.name for f in apply_order(files, ["c.png", "gone.png", "a.png"])] == ["c.png", "a.png", "b.png"]   # gone dropped, new last


def test_list_order_is_reveal_order_saved_and_reset(tmp_path, shot4_dir):
    proj, sf = make_project(tmp_path, shot4_dir)
    names = [f.name for f in sf.files("ASSETS")]
    assert names == sorted(names) and len(names) >= 3                       # never dragged: name order
    plain = shot_of(sf)
    assert [a.name for a in plain.assets] == [Path(n).stem for n in names]
    sf.set_asset_order([names[-1], *names[:-1]])                            # last asset to the top
    p = templates.build_plan(shot_of(sf), seed=7, template="A", settings=Settings())
    assert p.asset_order[0] == Path(names[-1]).stem and p.asset_order[1:] == [Path(n).stem for n in names[:-1]]
    assert "Asset order: " + ", ".join(p.asset_order) in p.summary()
    assert proj.dirty and Project.open(proj.path).shot("S1").asset_names() == []      # waits for Save project (fix round 1, d)
    proj.save()
    again = Project.open(proj.path).shot("S1")                              # close and reopen the shot
    assert again.asset_names()[0] == names[-1] and [f.name for f in again.files("ASSETS")][0] == names[-1]
    assert json.loads((proj.path / "project.json").read_text())["asset_order"]["S1"][0] == names[-1]
    again.reset_asset_order()
    assert again.project.dirty and [f.name for f in again.files("ASSETS")] == names


def test_new_and_missing_files(tmp_path, shot4_dir):
    proj, sf = make_project(tmp_path, shot4_dir)
    names = [f.name for f in sf.files("ASSETS")]
    sf.set_asset_order([names[1], names[0]])
    (sf.folder("ASSETS") / names[-1]).unlink()                               # a file is gone
    now = [f.name for f in sf.files("ASSETS")]
    assert now[:2] == [names[1], names[0]] and names[-1] not in now


def test_other_seeded_choices_unchanged_by_order(tmp_path, shot4_dir):
    proj, sf = make_project(tmp_path, shot4_dir)
    names = [f.name for f in sf.files("ASSETS")]
    a = templates.build_plan(shot_of(sf), seed=42, template=None, settings=Settings(avoid_repeat_template=False))
    sf.set_asset_order(names[::-1])
    b = templates.build_plan(shot_of(sf), seed=42, template=None, settings=Settings(avoid_repeat_template=False))
    assert a.template == b.template and a.total_frames == b.total_frames
    assert [type(s).__name__ for s in a.segments] == [type(s).__name__ for s in b.segments]
    assert a.asset_order == b.asset_order[::-1]


def _panel(tmp_path, shot4_dir):
    os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
    from PySide6.QtWidgets import QApplication
    from breakdown_tool.ui.filepanel import FilePanel
    app = QApplication.instance() or QApplication([])
    proj, sf = make_project(tmp_path, shot4_dir)
    panel = FilePanel("ASSETS")
    panel.resize(360, 500)
    panel.show()
    panel.set_shot(sf)
    app.processEvents()
    return app, proj, sf, panel


def _real_drag(panel, row, to_y_in_list, steps=6):
    """A real mouse drag: press on the row, move in steps, release, all sent to the top-level window like a mouse would."""
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    win = panel.windowHandle()
    start = row.mapTo(panel, QPoint(row.width() // 2, row.height() // 2))
    end = panel.list_box.mapTo(panel, QPoint(row.width() // 2, to_y_in_list))
    QTest.mousePress(win, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, start)
    for k in range(1, steps + 1):
        QTest.mouseMove(win, QPoint(start.x(), start.y() + (end.y() - start.y()) * k // steps))
    QTest.mouseRelease(win, Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, end)


def test_real_mouse_drag_in_the_panel(tmp_path, shot4_dir):
    """Fix round 1 (a): press, move and release as a real mouse sends them; the order changes, is not yet saved to disk,
    the reveal order follows, and 'A-Z order' puts it back. (The old drag used the OS drag and dropped on Windows.)"""
    app, proj, sf, panel = _panel(tmp_path, shot4_dir)
    names = [f.name for f in sf.files("ASSETS")]
    assert all(r.draggable for r in panel.rows.values()) and len(names) >= 3
    rows = list(panel.rows.values())
    _real_drag(panel, rows[-1], 1)                                          # last asset dragged to the very top
    app.processEvents()
    assert [f.name for f in sf.files("ASSETS")][0] == names[-1]
    assert [r.path.name for r in panel.rows.values()][0] == names[-1]       # the panel shows the new order
    assert proj.dirty and json.loads((proj.path / "project.json").read_text()).get("asset_order") == {}   # not written yet
    p = templates.build_plan(shot_of(sf), seed=7, template="A", settings=Settings())
    assert p.asset_order[0] == Path(names[-1]).stem                          # reveal order follows
    proj.save()
    assert not proj.dirty and Project.open(proj.path).shot("S1").asset_names()[0] == names[-1]
    panel.reset_order()
    assert [f.name for f in sf.files("ASSETS")] == names
    panel.stop_workers()
    panel.close()


def test_small_move_is_a_click_not_a_drag(tmp_path, shot4_dir):
    app, proj, sf, panel = _panel(tmp_path, shot4_dir)
    names = [f.name for f in sf.files("ASSETS")]
    from PySide6.QtCore import QPoint, Qt
    from PySide6.QtTest import QTest
    row = list(panel.rows.values())[0]
    c = row.mapTo(panel, QPoint(10, 10))
    QTest.mousePress(panel.windowHandle(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, c)
    QTest.mouseMove(panel.windowHandle(), QPoint(c.x() + 1, c.y() + 1))
    QTest.mouseRelease(panel.windowHandle(), Qt.MouseButton.LeftButton, Qt.KeyboardModifier.NoModifier, QPoint(c.x() + 1, c.y() + 1))
    assert [f.name for f in sf.files("ASSETS")] == names and not proj.dirty
    panel.stop_workers()
    panel.close()
