"""Checkpoint 4: the Projects screen (card 4.5). Offscreen, temp folders only."""
import os
import time
from datetime import datetime, timedelta
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

import pytest
from PySide6.QtCore import Qt
from PySide6.QtTest import QTest
from PySide6.QtWidgets import QApplication, QDialog

from breakdown_tool import known_projects as kp
from breakdown_tool.projects import Project
from breakdown_tool.ui import project_card, projects_screen
from breakdown_tool.ui.new_project import NewProjectDialog

app = QApplication.instance() or QApplication([])


def tree(root: Path):
    return sorted((str(p.relative_to(root)), p.stat().st_size if p.is_file() else -1) for p in root.rglob("*"))


def make(root: Path, name: str):
    p = Project.create(root, name)
    p.add_shot("SH010")
    return p.path


@pytest.fixture
def env(tmp_path, monkeypatch):
    monkeypatch.setattr(kp, "KNOWN_FILE", tmp_path / "known_projects.json")
    monkeypatch.setattr(project_card, "STILL_CACHE", tmp_path / "cache")
    root = tmp_path / "Projects"
    root.mkdir()
    return tmp_path, root


def screen(root):
    from PySide6.QtWidgets import QMainWindow
    s = projects_screen.ProjectsScreen(lambda: root)
    s.resize(1366, 616)      # 696 minus menu bar, top bar and footer
    s.show()
    s.refresh()
    for _ in range(5):
        app.processEvents()
    return s


@pytest.mark.parametrize("n,scrolls", [(0, False), (3, False), (9, False), (20, True)])
def test_list_fits_and_scrolls(env, n, scrolls):
    tmp, root = env
    for i in range(n):
        p = make(root, f"P{i:02d}")
        kp.touch(p, datetime(2026, 12, 1) + timedelta(hours=i))
    s = screen(root)
    assert len(s.cards) == n
    assert (s.scroll.verticalScrollBar().maximum() > 0) == scrolls
    if n == 0:
        assert s.pages.currentIndex() == 1          # first-start view
    else:
        assert s.pages.currentIndex() == 0
        assert len(s.items) == n + 1 and s.items[0] is s.new_card
        assert [c.card.name for c in s.cards] == [f"P{i:02d}" for i in reversed(range(n))]   # last opened first
    if n >= 9:
        assert s._cols == 5
    s.stop()


def test_other_folder_and_missing(env):
    tmp, root = env
    make(root, "InRoot")
    other = tmp / "elsewhere"
    other.mkdir()
    a, b = make(other, "FarA"), make(other, "FarB")
    kp.touch(a, datetime.now() - timedelta(days=3))
    kp.touch(b, datetime.now() - timedelta(days=4))
    import shutil
    shutil.rmtree(b)                                  # the remembered folder is gone
    s = screen(root)
    names = {c.card.name: c for c in s.cards}
    assert len(s.cards) == 3                          # N + M
    assert names["FarA"].card.other_folder and not names["InRoot"].card.other_folder
    gone = next(c for c in s.cards if c.card.missing)
    assert gone.info.text() == "Folder not found" and gone.remove_btn is not None
    opened = []
    s.project_chosen.connect(opened.append)
    QTest.mouseClick(gone, Qt.MouseButton.LeftButton)
    assert opened == []                               # cannot be opened
    before = [t for t in tree(tmp) if not t[0].startswith(("known_projects", "cache"))]
    gone.remove_btn.click()
    app.processEvents()
    assert len(s.cards) == 2
    assert all(str(b) not in d["path"] for d in kp.load())
    assert [t for t in tree(tmp) if not t[0].startswith(("known_projects", "cache"))] == before   # only the list entry changed
    s.stop()


def test_folder_back_is_normal(env):
    tmp, root = env
    p = make(tmp / "far", "Back")
    kp.touch(p)
    hidden = tmp / "far_hidden"
    (tmp / "far").rename(hidden)
    s = screen(root)
    assert s.cards[0].card.missing
    s.stop()
    hidden.rename(tmp / "far")
    s = screen(root)
    assert not s.cards[0].card.missing
    s.stop()


def test_new_project_and_names(env):
    tmp, root = env
    make(root, "Used")
    assert kp.check_names("TEST_A", "SH010", root) is None
    assert kp.check_names("used", "SH010", root) == kp.NAME_USED
    assert kp.check_names("Ant Spot", "SH010", root) == kp.BAD_NAME     # spaces refused
    assert kp.check_names("A/B", "SH010", root) == kp.BAD_NAME
    assert kp.check_names("OK", "SH:1", root) == kp.BAD_NAME
    d = NewProjectDialog(root)
    assert d.shot.text() == "SH010" and d.name.text() == ""
    d.name.setText("Used")
    d.try_create()
    assert d.error.text() == kp.NAME_USED and d.result() != QDialog.DialogCode.Accepted
    d.name.setText("bad name!")
    d.try_create()
    assert d.error.text() == kp.BAD_NAME

    s = screen(root)
    chosen = []
    s.project_chosen.connect(chosen.append)

    class Fake:
        def __init__(self, *a): pass
        def exec(self): return 1
        def values(self): return "TEST_A", "SH010"
    s.new_box_factory = Fake
    s.new_project_box()
    p = root / "TEST_A"
    assert (p / "project.json").exists() and (p / "SH010" / "INPUT").is_dir()
    assert chosen == [str(p)]
    kp.touch(p)
    s.refresh()
    assert s.cards[0].card.name == "TEST_A"                # first card after a restart
    s.stop()


def test_open_other_folder(env, monkeypatch):
    tmp, root = env
    good = make(tmp / "far", "Good")
    notp = tmp / "plain"
    notp.mkdir()
    s = screen(root)
    chosen, msgs = [], []
    s.project_chosen.connect(chosen.append)
    monkeypatch.setattr(projects_screen.QMessageBox, "information", lambda *a: msgs.append(a[2]))
    s.pick_folder = lambda: str(notp)
    s.open_other_folder()
    assert msgs == [kp.NOT_A_PROJECT] and chosen == []
    s.pick_folder = lambda: str(good)
    s.open_other_folder()
    assert chosen == [str(good)]
    s.stop()


def test_screen_deletes_nothing(env):
    tmp, root = env
    for i in range(3):
        make(root, f"P{i}")
    far = make(tmp / "far", "Far")
    kp.touch(far)
    before = tree(tmp)
    s = screen(root)
    for c in list(s.cards):
        c.clicked.emit(str(c.card.path))
    s.refresh()
    app.processEvents()
    s.stop()
    after = [t for t in tree(tmp) if not t[0].startswith(("known_projects", "cache"))]
    assert after == [t for t in before if not t[0].startswith(("known_projects", "cache"))]


def test_dates():
    now = datetime(2026, 12, 11, 18, 0)
    assert kp.when_text(datetime(2026, 12, 11, 17, 40), now) == "today, 17:40"
    assert kp.when_text(datetime(2026, 12, 10, 9, 0), now) == "yesterday"
    assert kp.when_text(datetime(2026, 12, 8, 9, 0), now) == "8 Dec 2026"


def test_never_opened_uses_json_date(env):
    tmp, root = env
    p = make(root, "Old")
    os.utime(p / "project.json", (1_700_000_000, 1_700_000_000))
    q = make(root, "New")
    cs = kp.cards(root)
    assert [c.name for c in cs] == ["New", "Old"]


def test_stills_arrive_later(env, shot_dir):
    tmp, root = env
    p = Project.create(root, "WithPlate")
    sh = p.add_shot("SH010")
    for f in (shot_dir / "INPUT").iterdir():
        sh.add_file("INPUT", f)
    s = screen(root)
    assert s.cards[0].still.image is None             # screen is up before the still
    for _ in range(100):
        app.processEvents()
        if s.cards[0].still.image is not None:
            break
        time.sleep(0.1)
    img = s.cards[0].still.image
    assert img is not None
    r = s.cards[0].still.picture_rect()
    assert abs(r.width() / r.height() - 16 / 9) < 0.03
    assert not any(f.suffix for f in (p.path).rglob("*.png") if "cache" in str(f))   # nothing cached in the project
    s.stop()


def test_refresh_twice_while_stills_load(env, monkeypatch):
    """A refresh while the still worker is busy must not drop that QThread (it aborted the program when it did)."""
    import gc
    tmp, root = env
    for i in range(4):
        p = Project.create(root, f"S{i}")
        p.add_shot("SH010")
    monkeypatch.setattr(project_card, "plate_of", lambda path: path)
    monkeypatch.setattr(project_card, "still_for", lambda plate: (time.sleep(0.3), None)[1])   # slow, no picture
    s = screen(root)
    first = s.worker
    s.refresh()
    s.refresh()                                   # twice, quickly, while the first worker still sleeps
    gc.collect()
    assert first.isRunning() or first.isFinished()
    assert first in s._retired or first.isFinished()
    assert s.worker is not first and s.worker.isRunning()
    s.stop()                                      # shutdown path: waits for every worker
    assert not first.isRunning()
    assert not s._retired
    gc.collect()
