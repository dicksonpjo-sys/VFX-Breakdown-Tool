"""Checkpoint 2 window check. Run: QT_QPA_PLATFORM=offscreen python tools/check_window.py [--shots]

Builds a temporary project from the synthetic test shot, drives the real window (every tile, every preset, restart,
fine-tune, the worker buttons) and asserts what card 6 (checkpoint 2) asks for. `--shots` also writes screenshots.
"""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
import faulthandler
import signal
faulthandler.register(signal.SIGUSR1, all_threads=True)
TMP = Path(tempfile.mkdtemp(prefix="vfxwin_"))
os.environ["XDG_CONFIG_HOME"] = str(TMP / "cfg")

from PySide6.QtCore import QCoreApplication, QElapsedTimer  # noqa: E402
from PySide6.QtWidgets import QMessageBox  # noqa: E402
from PySide6.QtWidgets import QAbstractScrollArea, QApplication, QScrollBar, QWidget  # noqa: E402

from breakdown_tool import app as app_mod  # noqa: E402
from breakdown_tool import settings as settings_mod  # noqa: E402
from breakdown_tool.projects import Project  # noqa: E402
from breakdown_tool.ui import contract  # noqa: E402
from breakdown_tool.ui.window import MainWindow  # noqa: E402

SHOTS = ROOT / "docs" / "screenshots"
FAILS: list[str] = []
PASSED = 0


def check(cond, msg):
    global PASSED
    if cond:
        PASSED += 1
    else:
        FAILS.append(msg)
        print("FAIL:", msg)


def pump(ms=50):
    t = QElapsedTimer()
    t.start()
    while t.elapsed() < ms:
        QCoreApplication.processEvents()
        time.sleep(0.005)


def wait(cond, secs=120, what="condition"):
    t0 = time.time()
    while time.time() - t0 < secs:
        pump(40)
        if cond():
            return True
    FAILS.append("timeout waiting for " + what)
    print("FAIL: timeout", what)
    return False


def grab(w, name, do):
    if do:
        w.grab().save(str(SHOTS / f"{name}.png"))


def scrollbars_visible(root: QWidget) -> list[str]:
    bad = []
    for sb in root.findChildren(QScrollBar):
        if sb.isVisibleTo(root) and sb.maximum() > sb.minimum():
            bad.append(type(sb.parent()).__name__)
    return bad


def too_big(root: QWidget) -> list[str]:
    bad = []
    for w in root.findChildren(QWidget):
        p = w.parentWidget()
        if p is None or not w.isVisibleTo(root) or isinstance(p, QAbstractScrollArea) or p.objectName() == "qt_scrollarea_viewport":
            continue
        if w.width() > p.width() + 1 or w.height() > p.height() + 1:
            bad.append(f"{type(w).__name__}({w.objectName()}) {w.width()}x{w.height()} in {type(p).__name__} {p.width()}x{p.height()}")
    return bad


def make_project() -> Project:
    ts = TMP / "ts"
    import subprocess
    subprocess.run([sys.executable, str(ROOT / "tools" / "make_test_shot.py"), str(ts), "--tiny"], check=True, capture_output=True)
    proj = Project.create(TMP / "Projects", "ANT_SPOT")
    proj.add_shot("SH010")
    sf = proj.shot("SH010")
    for kind in ("INPUT", "ASSETS", "OUTPUT"):
        for f in (ts / kind).iterdir():
            shutil.copy(f, sf.folder(kind) / f.name)
    return proj


def main(shots: bool):
    settings_mod.SETTINGS_FILE = TMP / "settings.json"
    QMessageBox.critical = staticmethod(lambda *a, **k: FAILS.append("error box: " + str(a[2])[:300]))   # never block on a dialog
    app = QApplication.instance() or QApplication([])
    app_mod.apply_style(app)
    SHOTS.mkdir(parents=True, exist_ok=True)
    proj = make_project()

    def new_window():
        w = MainWindow()
        w.load_project(Project.open(proj.path))
        w.show()
        pump(300)
        wait(lambda: not any(c.thumbs_running() for c in (w.card_in, w.card_as, w.card_out)), 60, "thumbnails")
        pump(100)
        return w

    # a v0.3 settings file opens as "Clear change", keeping the old fixed wipe style (card 2.1, 6.1)
    settings_mod.SETTINGS_FILE.write_text(json.dumps({"wipe_style_choice": "vertical", "direction": "forward", "wipe_duration": 1.1}))
    w = new_window()
    check(contract.current_preset(w.st) == "clear" and w.st.wipe_shape_choice == "hard" and w.st.wipe_move_choice == "ltr",
          "v0.3 settings file: Clear change, hard edge, Left -> Right")
    check(w.st.wipe_duration == 1.1, "v0.3 settings file: old numbers kept")
    w.close()
    settings_mod.SETTINGS_FILE.unlink()
    w = new_window()
    for size in ((1366, 696), (1920, 1040)):
        w.resize(*size)
        pump(150)
        for tab in ("look", "wipe", "addons"):
            w.settings_panel.show_tab(tab)
            pump(80)
            check(not scrollbars_visible(w), f"scroll bar visible at {size} on tab {tab}: {scrollbars_visible(w)}")
            check(not too_big(w), f"widget bigger than parent at {size} on {tab}: {too_big(w)[:3]}")
    w.resize(1366, 696)
    pump(100)
    check(w.card_in.selected_file() is not None and w.card_out.selected_file() is not None, "plate and comp found")
    check(len(w.card_as.rows) == 3, "assets listed")
    check(contract.current_preset(w.st) == "clear", "default preset is Clear change")
    check(w.settings_panel.pill.text() == "Preset: Clear change (default)", "pill text for default")
    check(w.bar.title.fullText().startswith("Ready. Plate, comp and 3 assets loaded."), "ready line: " + w.bar.title.fullText())

    # every tile on every tab
    sp = w.settings_panel
    for key, tiles in sp.tiles.items():
        for val, tile in tiles.items():
            if key == "movement_choice" and w.st.wipe_shape_choice == "grading":
                continue
            tile.click()
            pump(10)
            check(getattr(w.st, key) == val, f"{key} -> {val}")
    sp.tiles["wipe_shape_choice"]["random"].click()
    sp.tiles["wipe_move_choice"]["random"].click()
    sp.tiles["template_choice"]["random"].click()
    sp.tiles["pacing_preset"]["normal"].click()
    sp.tiles["movement_choice"]["none"].click()

    # presets: seven keys, pill, and the wipe picks stay
    sp.tiles["wipe_move_choice"]["ltr"].click()
    sp.tiles["wipe_shape_choice"]["soft"].click()
    sp.tiles["template_choice"]["E"].click()
    check(contract.current_preset(w.st) == "clear", "Style/Shape/Direction never turn the pill to Custom")
    for pid in contract.PRESET_ORDER:
        sp.preset_tiles[pid].click()
        pump(20)
        vals = [getattr(w.st, k) for k in contract.PRESET_KEYS]
        check(vals == contract.PRESETS[pid][2], f"preset {pid} sets the seven keys")
        check(contract.current_preset(w.st) == pid, f"pill follows preset {pid}")
        check((w.st.wipe_move_choice, w.st.wipe_shape_choice, w.st.template_choice) == ("ltr", "soft", "E"),
              f"preset {pid} keeps Style/Shape/Direction")
    sp.preset_tiles["clear"].click()
    sp.addon_tiles["label_bar_on"].click()
    check(sp.pill.text() == "Custom (changed by hand)", "one add-on changed -> Custom")
    check(sp.tab_buttons["addons"].text() == "Add-ons · 3 on", "tab label counts add-ons: " + sp.tab_buttons["addons"].text())
    sp.tiles["pacing_preset"]["fast"].click()
    sp.addon_tiles["label_bar_on"].click()
    sp.tiles["pacing_preset"]["normal"].click()
    check(sp.pill.text().startswith("Preset: Clear change"), "back to Clear change")
    # grading greys movement and keeps stored choice
    sp.tiles["movement_choice"]["slide"].click()
    sp.tiles["wipe_shape_choice"]["grading"].click()
    sp.tiles["movement_choice"]["scale"].click()
    check(w.st.movement_choice == "slide" and sp.tiles["movement_choice"]["slide"].dimmed, "grading greys Movement and keeps the stored choice")
    sp.tiles["wipe_shape_choice"]["angled"].click()
    sp.tiles["wipe_move_choice"]["ttb"].click()
    check(sp.tiles["wipe_shape_choice"]["angled"].sub_text == "Straight for up / down", "angled + top/bottom hint")
    sp.tiles["movement_choice"]["none"].click()
    sp.tiles["wipe_move_choice"]["ltr"].click()
    sp.tiles["wipe_shape_choice"]["hard"].click()
    sp.tiles["template_choice"]["D"].click()
    sp.show_tab("addons")
    sp.preset_tiles["show"].click()
    sp.addon_tiles["skip_tiny_on"].click()
    pump(50)

    # restart: choices and tab are back
    saved = {k: getattr(w.st, k) for k in contract.NEW_KEYS}
    saved["template_choice"] = w.st.template_choice
    w.close()
    w2 = new_window()
    check(all(getattr(w2.st, k) == v for k, v in saved.items()), "choices survive a restart")
    check(w2.settings_panel.current_tab() == "addons", "tab is remembered")
    check(json.loads(settings_mod.SETTINGS_FILE.read_text())["wipe_move_choice"] == "ltr", "settings.json written")
    w2.close()
    w = new_window()
    w.settings_panel.preset_tiles["clear"].click()
    w.settings_panel.tiles["template_choice"]["random"].click()
    w.settings_panel.tiles["wipe_move_choice"]["random"].click()
    w.settings_panel.tiles["wipe_shape_choice"]["random"].click()

    # fine-tune: no duplicate row, restore defaults keeps the main-window choices
    from breakdown_tool.ui.finetune import FineTuneDialog, restored
    dlg = FineTuneDialog(w.st, w)
    dlg.show()
    pump(100)
    check(len(dlg.rows) == len(set(dlg.rows)), "no duplicate row in Fine-tune")
    for banned in ("Wipe direction", "Wipe type", "Template", "Vertical", "Horizontal", "Comp teaser first", "Pacing"):
        check(banned not in dlg.rows, f"Fine-tune has no '{banned}' row")
    cb = dlg.widgets["line_color"]
    cb.color = "#FF8800"
    cb._paint()
    dlg.tabs.setCurrentIndex(1)
    pump(80)
    grab(dlg, "v04_finetune", shots)
    check(cb.text() == "#FF8800", "colour button shows #FF8800 in full")
    check(cb.width() >= cb.fontMetrics().horizontalAdvance("#FF8800") + 18 + 8, f"colour button wide enough ({cb.width()})")
    dlg.close()
    w.st.wipe_duration = 2.2
    w.settings_panel.preset_tiles["show"].click()
    r = restored(w.st)
    check(r.wipe_duration == contract.fresh().wipe_duration and r.movement_choice == "slide", "Restore defaults: numbers reset, choices kept")

    # screenshots of states
    grab(w, "v04_main_wipe", False)
    w.settings_panel.preset_tiles["clear"].click()
    for tab, name in (("look", "v04_main_look"), ("wipe", "v04_main_wipe"), ("addons", "v04_main_addons_all_on")):
        w.settings_panel.show_tab(tab)
        if tab == "addons":
            for k in ("teaser_on", "diff_flash_on", "skip_tiny_on", "ending_on", "label_bar_on"):
                if not getattr(w.st, k):
                    w.settings_panel.addon_tiles[k].click()
        pump(150)
        grab(w, name, shots)
    w.settings_panel.show_tab("look")
    w.settings_panel.addon_tiles["teaser_on"].click()
    w.settings_panel.show_tab("look")
    w.settings_panel.preset_tiles["clear"].click()
    w.settings_panel.tiles["pacing_preset"]["slow"].click()
    pump(150)
    grab(w, "v04_main_custom", shots)
    w.settings_panel.preset_tiles["clear"].click()
    w.resize(1920, 1040)
    pump(200)
    grab(w, "v04_main_1920", shots)
    w.resize(1366, 696)
    pump(150)

    # QUICK PREVIEW then GENERATE through the workers: Left -> Right, hard edge, skip tiny on
    w.settings_panel.tiles["wipe_move_choice"]["ltr"].click()
    w.settings_panel.tiles["wipe_shape_choice"]["hard"].click()
    if not w.st.skip_tiny_on:
        w.settings_panel.addon_tiles["skip_tiny_on"].click()
    pump(100)
    w.bar.quick_btn.click()
    pump(100)
    grab(w, "v04_main_rendering_preview", False)
    check(not w.bar.quick_btn.isEnabled() and not w.bar.gen_btn.isEnabled(), "buttons disabled while busy")
    wait(lambda: w.bar_state == "previewReady", 60, "quick preview")
    check(w.preview_path is not None and w.preview_path.exists(), "preview file exists")
    pv = w.last_preview
    shot = w.shot
    check(pv is not None and pv.size == (shot.width // 2 // 2 * 2, shot.height // 2 // 2 * 2), f"preview is half size: {pv and pv.size}")
    check(pv is not None and not pv.warnings and pv.total_frames == pv.plan.total_frames + shot.comp.frame_count, "preview frames = plan + comp")
    check(pv is not None and all("left" in x.lower() or "ltr" in x.lower() or "->" in x or "→" in x for x in pv.plan.wipe_styles) if pv else False,
          f"preview wipes go left to right: {pv and pv.plan.wipe_styles}")
    check(pv is not None and len(pv.plan.skipped) == 1, f"skip tiny: one asset skipped {pv and pv.plan.skipped}")
    check(any("Skipped: only" in r.note.fullText() for r in w.card_as.rows.values()), "skipped note shown after the preview")
    seed = w.preview_seed
    grab(w, "v04_main_preview_ready", shots)
    w.bar.gen_btn.click()
    pump(300)
    grab(w, "v04_main_rendering", shots)
    wait(lambda: w.bar_state in ("done", "ready"), 300, "generate")
    check(w.bar_state == "done" and w.last_result is not None, "GENERATE finished")
    check(w.last_result is not None and w.last_result.comp_verified is True, "Final comp untouched, verified")
    lr = w.last_result
    check(lr is not None and lr.plan.seed == seed == pv.plan.seed, "GENERATE after the preview reuses its seed")
    check(lr is not None and lr.total_frames == pv.total_frames, f"export frames = preview frames ({lr and lr.total_frames} vs {pv.total_frames})")
    h = w.shot_folder.history()[-1]
    check(h.get("preset") == "Custom" and len(h.get("choices", {})) == 10 and h.get("seed") == seed and h.get("skipped"), f"history.json entry: {h}")
    check("verified" in w.bar.title.fullText(), "done line: " + w.bar.title.fullText())
    check(w.bar.gen_btn.text() == "GENERATE AGAIN" and w.bar.open_btn.isVisibleTo(w), "done buttons")
    pump(100)
    grab(w, "v04_main_done", shots)
    check(not scrollbars_visible(w), "no scroll bar after render")

    # skipped note
    w.mark_skipped([(next(iter(w.card_as.rows.values())).path.name, 0.3)])
    check(any("Skipped: only 0.3 % change" == r.note.fullText() for r in w.card_as.rows.values()), "skipped note")
    w.close()
    shutil.rmtree(TMP, ignore_errors=True)
    print(f"{PASSED} checks passed, {len(FAILS)} failed")
    return 1 if FAILS else 0


if __name__ == "__main__":
    sys.exit(main("--shots" in sys.argv))
