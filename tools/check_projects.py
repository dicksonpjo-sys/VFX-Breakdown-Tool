"""Checkpoint 4 window check. Run: QT_QPA_PLATFORM=offscreen python tools/check_projects.py [--shots]

Drives the real MainWindow on the Projects screen with a temporary projects folder: opens on Projects, New project
(TEST_A / SH010), back and forth keeps the window size, a "restart" shows TEST_A first, the sidebar New / Open reach
the same box and picker, stills arrive later. `--shots` writes the three checkpoint-4 screenshots.
"""
from __future__ import annotations

import os
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import datetime, timedelta
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
TMP = Path(tempfile.mkdtemp(prefix="vfxprj_"))
os.environ["XDG_CONFIG_HOME"] = str(TMP / "cfg")

from PySide6.QtCore import QCoreApplication  # noqa: E402
from PySide6.QtWidgets import QApplication, QDialog  # noqa: E402

from breakdown_tool import app as app_mod  # noqa: E402
from breakdown_tool import known_projects as kp  # noqa: E402
from breakdown_tool.projects import Project  # noqa: E402
from breakdown_tool.ui import project_card  # noqa: E402
from breakdown_tool.ui.window import MainWindow  # noqa: E402

SHOTS = ROOT / "docs" / "screenshots"
FAILS, PASSED = [], 0
kp.KNOWN_FILE = TMP / "known_projects.json"
project_card.STILL_CACHE = TMP / "cache"


def check(cond, msg):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILS.append(msg)
        print("FAIL:", msg)


def pump(secs=0.1):
    t0 = time.time()
    while time.time() - t0 < secs:
        QCoreApplication.processEvents()
        time.sleep(0.01)


def fresh_window(root: Path) -> MainWindow:
    w = MainWindow()
    w.avail_override = (1920, 1040)       # the offscreen screen is only 800 x 600
    w.fit_screen()
    w.resize(1366, 696)
    w.qs.setValue("projects_root", str(root))
    w.show_projects()
    pump(0.3)
    return w


def main():
    shots = "--shots" in sys.argv
    app = QApplication.instance() or QApplication(sys.argv)
    app_mod.apply_style(app)
    root = TMP / "Projects"
    root.mkdir()
    plate_src = TMP / "src"
    subprocess.run([sys.executable, str(ROOT / "tools" / "make_test_shot.py"), str(plate_src), "--small"], check=True, capture_output=True)

    # first start: no projects
    w = fresh_window(root)
    w.show()
    pump(0.3)
    check(w.pages.currentIndex() == 0 and not w.back_btn.isVisible(), "opens on the Projects screen")
    check(w.projects_page.pages.currentIndex() == 1, "first start shows the welcome view")
    check((w.width(), w.height()) == (1366, 696), f"window starts at 1366x696, got {w.width()}x{w.height()}")
    if shots:
        w.grab().save(str(SHOTS / "v04_projects_first_start.png"))

    # New project through the real box
    pumped = {}

    class Box(QDialog):
        def __init__(self, r, parent=None):
            from breakdown_tool.ui.new_project import NewProjectDialog
            self.real = NewProjectDialog(r, parent)
            pumped["box"] = self.real

        def exec(self):
            self.real.name.setText("TEST_A")
            if shots:
                self.real.show()
                pump(0.2)
                self.real.grab().save(str(SHOTS / "v04_projects_new.png"))
            self.real.try_create()
            return self.real.result()

        def values(self):
            return self.real.values()

    # make a few other projects with plates first (for the screenshot), then start fresh
    now = datetime.now()
    names = ["ANT_SPOT", "HALO_TEASER", "CITY_LOOP", "BOTTLE_AD", "RIVER_3D", "DRAGON_FX"]
    for i, n in enumerate(names):
        p = Project.create(root, n)
        sh = p.add_shot("SH010")
        for f in (plate_src / "INPUT").iterdir():
            sh.add_file("INPUT", f)
        kp.touch(p.path, now - timedelta(days=i, hours=i))
    other = TMP / "elsewhere"
    far = Project.create(other, "FAR_FOLDER")
    for f in (plate_src / "INPUT").iterdir():
        far.add_shot("SH010").add_file("INPUT", f)
    kp.touch(far.path, now - timedelta(days=12))

    w.projects_page.new_box_factory = Box
    w.projects_page.refresh()
    pump(0.3)
    check(len(w.projects_page.cards) == 7, f"6 + 1 remembered = 7 cards, got {len(w.projects_page.cards)}")
    check(w.projects_page.cards[-1].card.other_folder, "the outside project carries the 'other folder' tag")
    for _ in range(60):
        pump(0.1)
        if all(c.still.image is not None for c in w.projects_page.cards):
            break
    nostill = [c.card.name for c in w.projects_page.cards if c.still.image is None]
    check(not nostill, f"stills arrive for every card (missing: {nostill})")
    check(not w.projects_page.scroll.verticalScrollBar().maximum(), "8 cards: no scroll bar at 1366x696")
    if shots:
        w.grab().save(str(SHOTS / "v04_projects.png"))

    w.projects_page.new_project_box()
    pump(0.3)
    check(w.pages.currentIndex() == 1 and w.project and w.project.name == "TEST_A", "Create opens the main window on TEST_A")
    check((root / "TEST_A" / "project.json").exists() and (root / "TEST_A" / "SH010" / "INPUT").is_dir(), "TEST_A and SH010 folders made")
    check(w.side.shots.currentItem() and w.side.shots.currentItem().text() == "SH010", "opens on the first shot")
    check(w.back_btn.isVisible(), "‹ Projects button shows on the main window")
    size = (w.width(), w.height())

    before = sorted(str(p.relative_to(TMP)) for p in TMP.rglob("*") if "cache" not in p.parts and p.name != "known_projects.json")
    w.back_btn.click()
    pump(0.3)
    check(w.pages.currentIndex() == 0 and (w.width(), w.height()) == size, "‹ Projects goes back, same window size")
    check(w.projects_page.cards[0].card.name == "TEST_A", "TEST_A is the first card")
    w.projects_page.cards[1].clicked.emit(str(w.projects_page.cards[1].card.path))
    pump(0.3)
    check(w.pages.currentIndex() == 1 and (w.width(), w.height()) == size, "a card opens the main window, same size")
    w.back_btn.click()
    pump(0.2)
    after = sorted(str(p.relative_to(TMP)) for p in TMP.rglob("*") if "cache" not in p.parts and p.name != "known_projects.json")
    check(before == after, "going back and forth changes no file or folder")

    # sidebar New / Open reach the same box and picker
    called = []
    w.projects_page.new_box_factory = lambda r, parent=None: (called.append("box"), type("F", (), {"exec": lambda s: 0})())[1]
    w.side.new_project.emit()
    w.projects_page.pick_folder = lambda: (called.append("pick"), "")[1]
    w.side.open_project.emit()
    check(called == ["box", "pick"], "sidebar New / Open use the same box and folder picker")
    w.projects_page.stop()
    w.close()

    # restart
    w2 = fresh_window(root)
    check(w2.pages.currentIndex() == 0 and w2.projects_page.cards[0].card.name == names[0],
          "after a restart it opens on Projects with the last opened first")
    w2.projects_page.stop()
    w2.close()
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"{PASSED} checks passed, {len(FAILS)} failed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
