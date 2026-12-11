"""Fix round 1 window check (U1-U6 and the close pop-up). Run: QT_QPA_PLATFORM=offscreen python tools/check_ui_round1.py [--scale 1.25]

Drives the real window offscreen at 1366 x 696 and asserts what docs/tasks/plan-v0.5-ui.md and the ship card (fix round 1) ask for."""
from __future__ import annotations

import json
import os
import sys
import types
from pathlib import Path

if "--scale" in sys.argv:
    os.environ["QT_SCALE_FACTOR"] = sys.argv[sys.argv.index("--scale") + 1]
ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
import check_window as cw  # noqa: E402  (sets the temp config folder)
from PySide6.QtCore import QDir, QTimer  # noqa: E402
from PySide6.QtWidgets import QApplication, QDialog, QMessageBox, QPushButton, QScrollBar  # noqa: E402

from breakdown_tool import app as app_mod  # noqa: E402
from breakdown_tool import settings as settings_mod  # noqa: E402
from breakdown_tool.projects import Project  # noqa: E402
from breakdown_tool.ui import about, contract  # noqa: E402
from breakdown_tool.ui.window import MainWindow  # noqa: E402

check, pump = cw.check, cw.pump


def open_window(proj):
    w = MainWindow()
    w.avail_override = (1920, 1080)          # the offscreen screen is small; pretend a normal one (as check_cp3 does)
    w.fit_screen()
    w.load_project(Project.open(proj.path))
    w.resize(1366, 696)
    w.show()
    pump(300)
    cw.wait(lambda: not any(c.thumbs_running() for c in (w.card_in, w.card_as, w.card_out)), 60, "thumbnails")
    pump(100)
    w.pages.setCurrentIndex(1)
    w.resize(1366, 696)           # like check_cp3: the size is set once the window is shown, so every page lays out at it
    pump(300)
    return w


def u1(w, tag):
    sp = w.settings_panel
    check(sp.step2_label.width() >= sp.step2_label.sizeHint().width(), f"U1 {tag}: the Step 2 label is not cut ({sp.step2_label.width()} < {sp.step2_label.sizeHint().width()})")
    inner = sp.width() - 24
    need = sp.tabwrap.layout().sizeHint().width()
    check(need <= inner, f"U1 {tag}: the step-2 row fits the column ({need} > {inner})")
    check(len(sp.tab_buttons) == 3 and list(sp.tab_buttons) == ["look", "wipe", "addons"], "U1: exactly 3 tab buttons")
    badges = [l for l in sp.findChildren(type(sp.step2_label)) if l.property("role") == "badge_s"]
    check(sorted(b.text() for b in badges) == ["1", "2"] and all((b.width(), b.height()) == (20, 20) for b in badges), "U1: amber number boxes 1 and 2, 20 x 20")
    for key, b in sp.tab_buttons.items():
        b.click()
        pump(80)
        check([k for k, p in sp.pages.items() if not p.isHidden()] == [key], f"U1: clicking {key} shows only its page")
        check([k for k, x in sp.tab_buttons.items() if x.on] == [key], f"U1: only {key} is 'on'")
        check(not cw.scrollbars_visible(w), f"U1 {tag}: no scroll bar on {key}: {cw.scrollbars_visible(w)}")
        check(b.width() >= b.sizeHint().width(), f"U1 {tag}: tab {key} is not cut")
    w.st.settings_tab = "about"
    sp.show_tab("about", save=False) if "about" in sp.pages else sp.show_tab("look", save=False)
    check(sp.current_tab() == "look", "U1: a saved 'about' tab opens Style & speed")
    sp.tab_buttons["look"].click()


def u2(w):
    top = [a.text() for a in w.menuBar().actions()]
    check(top == ["File", "Settings", "Help"], f"U2: menu titles {top}")
    menus = {a.text(): a.menu() for a in w.menuBar().actions()}
    has = lambda m: [x.text() for x in m.actions() if "Fine-tune" in x.text()]  # noqa: E731
    check(not has(menus["File"]) and len(has(menus["Settings"])) == 1, "U2: Fine-tune numbers is in Settings only")
    check([x.text() for x in menus["File"].actions() if x.text()] == ["New project", "Open project", "Save project", "Add shot", "Quit"], "U2: File menu")
    shrink = w.small_actions["shrink"]
    shrink.trigger()
    pump(100)
    check(w.st.small_screen == "shrink" and json.loads(settings_mod.SETTINGS_FILE.read_text())["small_screen"] == "shrink", "U2: 'Shrink' is set and saved")
    from breakdown_tool.ui.finetune import FineTuneDialog
    check(FineTuneDialog(w.st, w).small_combo.currentData() == "shrink", "U2: Fine-tune shows the same small-screen value")
    menus["Settings"].aboutToShow.emit()
    check(shrink.isChecked() and not w.small_actions["scroll"].isChecked(), "U2: the tick follows the setting")
    w.small_actions["scroll"].trigger()
    pump(100)
    check(w.st.small_screen == "scroll", "U2: back to scroll")
    pump(100)
    seen = {}

    def inspect():
        d = w.about_dialog
        seen["size"] = (d.width(), d.height())
        seen["version"] = d.page.version_label.text()
        close = [b for b in d.findChildren(QPushButton) if b.text() == "Close"]
        seen["close"] = bool(close)
        close[0].click()
    QTimer.singleShot(400, inspect)
    w.show_about()
    check(seen.get("version") == "v0.5" and seen.get("close") and seen["size"] == (560, 600), f"U2: About window {seen}")
    check(not w.about_dialog.isVisible(), "U2: Close closes the About window")


def u3():
    page = about.build_about_page()
    page.show()
    check(len(page.release_labels) == 3 and not hasattr(page, "fold_button"), "U3: real releases: 3 open, no fold row")
    rels = [{"version": f"0.{9 - i}", "date": "d", "notes": [f"New: n{i}"]} for i in range(5)]
    page = about.build_about_page(rels)
    page.show()
    pump(50)
    vis = lambda: sum(1 for lab in page.release_labels if lab.isVisibleTo(page))  # noqa: E731
    check(vis() == 3 and page.fold_button.text() == "▸ Older updates (2)" and page.fold_button.height() == 30, f"U3: 3 open, row text {page.fold_button.text()!r}")
    page.fold_button.click()
    check(vis() == 5 and page.fold_button.text().startswith("▾"), "U3: click opens all 5")
    page.fold_button.click()
    check(vis() == 3 and page.fold_button.text().startswith("▸"), "U3: click again folds")
    page.close()


def u4(w, tag):
    btns = w.card_as.asset_buttons
    check([b.text() for b in btns] == ["Add…", "A–Z order", "Open folder"], f"U4: button texts {[b.text() for b in btns]}")
    check(all(b.isVisible() and b.width() >= b.sizeHint().width() for b in btns), f"U4 {tag}: no button is cut {[(b.text(), b.width(), b.sizeHint().width()) for b in btns]}")
    ys = {b.mapTo(w.card_as, b.rect().topLeft()).y() for b in btns}
    check(len(ys) == 1, "U4: all three on one row")
    bars = [sb for sb in w.card_as.findChildren(QScrollBar) if sb.isVisibleTo(w) and sb.maximum() > sb.minimum() and w.card_as.scroll not in (sb.parent(), sb.parent().parent())]
    check(not bars, "U4: no scroll bar outside the asset list")


def u6(w, proj, tag):
    s = w.side
    check(s.path.fullText() == f"Saved in {Path(proj.path).parent.name}", f"U6: line 2 is {s.path.fullText()!r}")
    check("Saved in" in s.path.text() and Path(proj.path).parent.name in s.path.text(), f"U6 {tag}: the folder name is not elided: {s.path.text()!r}")
    check(s.box.toolTip() == QDir.toNativeSeparators(str(proj.path)), "U6: hovering the box shows the full path")
    check(s.name.text() == "ANT_SPOT", f"U6 {tag}: the project name is not elided")
    check(s.shots.height() >= 200, f"U6 {tag}: the shots list keeps {s.shots.height()} px")
    check(not cw.scrollbars_visible(w), f"U6 {tag}: no scroll bar anywhere: {[(type(sb.parent().parent()).__name__, sb.parent().parent().objectName(), sb.maximum()) for sb in w.findChildren(QScrollBar) if sb.isVisibleTo(w) and sb.maximum() > sb.minimum()]}")


def close_popup(w, proj):
    ask = []
    w.ask_save_changes = lambda why: ask.append(why) or answer[0]
    answer = ["cancel"]
    sf = w.shot_folder
    check(not w.unsaved_reason() and w.confirm_close() and not ask, "D: nothing unsaved, no render: closes at once, no pop-up")
    names = [f.name for f in sf.files("ASSETS")]
    sf.set_asset_order(names[::-1])
    check(w.project.dirty and w.confirm_close() is False and len(ask) == 1, "D: unsaved order, Cancel keeps the window open")
    answer[0] = "discard"
    check(w.confirm_close() is True and "asset_order" in json.loads((Path(proj.path) / "project.json").read_text()) and
          json.loads((Path(proj.path) / "project.json").read_text())["asset_order"] == {}, "D: Don't save closes and writes nothing")
    answer[0] = "save"
    check(w.confirm_close() is True and not w.project.dirty and
          json.loads((Path(proj.path) / "project.json").read_text())["asset_order"].get("SH010") == names[::-1], "D: Save writes the order, then closes")
    ask.clear()
    w.worker = types.SimpleNamespace(isRunning=lambda: True, cancel=lambda: None, wait=lambda ms=0: True)
    answer[0] = "cancel"
    check(w.confirm_close() is False and "render" in " ".join(ask[0]).lower(), "D: a running render asks too")
    w.worker = None
    w.pages.setCurrentIndex(0)
    sf.set_asset_order(names)
    ask.clear()
    check(w.confirm_close() is True and not ask, "D: on the Projects page: no pop-up")
    w.pages.setCurrentIndex(1)
    answer[0] = "cancel"
    w.close()
    check(w.isVisible(), "D: closing with Cancel leaves the window open")
    del w.ask_save_changes                                  # the real pop-up: buttons, default, Esc
    seen = {}

    def inspect():
        box = next(b for b in w.findChildren(QMessageBox) if b.isVisible())
        seen["title"], seen["text"] = box.windowTitle(), box.text()
        seen["buttons"] = [b.text() for b in box.buttons()]
        seen["default"], seen["esc"] = box.defaultButton().text(), box.escapeButton().text()
        box.escapeButton().click()
    QTimer.singleShot(400, inspect)
    check(w.ask_save_changes(["x"]) == "cancel" and seen["title"] == "Save changes?" and "ANT_SPOT" in seen["text"] and
          sorted(seen["buttons"]) == ["Cancel", "Don't save", "Save"] and seen["default"] == "Save" and seen["esc"] == "Cancel", f"D: pop-up {seen}")
    w.project.dirty = False


def main() -> int:
    settings_mod.SETTINGS_FILE = cw.TMP / "settings.json"
    QMessageBox.critical = staticmethod(lambda *a, **k: cw.FAILS.append("error box"))
    app = QApplication.instance() or QApplication([])
    app_mod.apply_style(app)
    proj = cw.make_project()
    tag = f"@{os.environ.get('QT_SCALE_FACTOR', '1')}x"
    w = open_window(proj)
    w.pages.setCurrentIndex(1)
    u1(w, tag)
    u2(w)
    u3()
    u4(w, tag)
    u6(w, proj, tag)
    close_popup(w, proj)
    w.project.dirty = False
    w.close()
    print(f"{cw.PASSED} checks passed, {len(cw.FAILS)} failed")
    return 1 if cw.FAILS else 0


if __name__ == "__main__":
    sys.exit(main())
