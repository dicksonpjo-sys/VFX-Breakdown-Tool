"""Checkpoint 3 window check. Run: QT_QPA_PLATFORM=offscreen python tools/check_cp3.py [--shots] [--scale 1.25]

Drives the real window and asserts what card 6 (checkpoint 3) asks for: pictures keep 16:9 at four window widths, the small
preview's size, tiles that move on hover / pick only, no timer while minimised, the preview playing with no shot loaded,
no scroll bar at 1366 x 696 on every tab (at the scale given), and the small-screen choice (scroll / shrink).
`--scale S` sets QT_SCALE_FACTOR (offscreen stand-in for Windows 125 % / 150 %). `--shots` writes the screenshots.
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "tools"))
if "--scale" in sys.argv:
    os.environ["QT_SCALE_FACTOR"] = sys.argv[sys.argv.index("--scale") + 1]
import check_window as cw                                   # noqa: E402  (its helpers; sets the offscreen test home)
from PySide6.QtGui import QColor                            # noqa: E402
from PySide6.QtWidgets import QApplication, QMessageBox, QScrollBar  # noqa: E402

from breakdown_tool import app as app_mod                    # noqa: E402
from breakdown_tool import settings as settings_mod          # noqa: E402
from breakdown_tool.projects import Project                  # noqa: E402
from breakdown_tool.ui import letterbox, motion, pics        # noqa: E402
from breakdown_tool.ui.previewpanel import column_width, player_size  # noqa: E402
from breakdown_tool.ui.window import MainWindow              # noqa: E402

check, pump, grab = cw.check, cw.pump, cw.grab
SHOTS_ON = [True]                      # only the scale screenshot is written on a --scale run


def picture_box(img, bar: QColor):
    """Bounding box of everything that is not the dark bar colour."""
    w, h = img.width(), img.height()
    xs, ys = [], []
    for y in range(0, h, 1):
        for x in range(0, w, 1):
            c = QColor(img.pixel(x, y))
            if abs(c.red() - bar.red()) + abs(c.green() - bar.green()) + abs(c.blue() - bar.blue()) > 6:
                xs.append(x)
                ys.append(y)
    return (min(xs), min(ys), max(xs), max(ys)) if xs else None


def all_tiles(w):
    return list(w.settings_panel.all_tiles())


def main(shots: bool, scale: float) -> int:
    settings_mod.SETTINGS_FILE = cw.TMP / "settings.json"
    QMessageBox.critical = staticmethod(lambda *a, **k: cw.FAILS.append("error box"))
    app = QApplication.instance() or QApplication([])
    app_mod.apply_style(app)
    cw.SHOTS.mkdir(parents=True, exist_ok=True)
    tag = f"@{scale:g}x"
    SHOTS_ON[0] = scale == 1

    # 1. the window opens with no project and the preview plays at once
    w = MainWindow()
    w.show()
    w.pages.setCurrentIndex(1)   # CP4: every start opens on Projects; these checks need the shot window, as before CP4
    pump(150)
    check(w.preview.player.playing and w.animator.timer.isActive(), "preview plays as soon as the window shows, no files")
    i0, e0 = w.preview.player.idx, w.preview.player.el
    w.animator.step(0.5)
    check((w.preview.player.idx, w.preview.player.el) != (i0, e0), "the preview moves with the clock")
    # the picked tiles of the open tab move, the others rest
    w.animator.step(0.2)
    picked = [t for t in all_tiles(w) if t.selected and t.isVisible()]
    rest = [t for t in all_tiles(w) if not t.selected and t.isVisible() and not t._hover]
    check(picked and all(t.u is not None for t in picked), "picked tiles of the open tab play")
    check(all(t.u is None for t in rest), "other tiles rest on their middle frame")
    hidden = [t for t in all_tiles(w) if not t.isVisible() and t.selected]
    w.animator.step(0.2)
    check(all(t.u is None for t in hidden), "tiles on other tabs do not animate")
    t = w.settings_panel.tiles["template_choice"]["B"]
    t.enterEvent(None)
    w.animator.step(0.3)
    check(t.u is not None and t.u != motion.REST, "a hovered tile plays")
    t.leaveEvent(None)
    w.animator.step(0.1)
    check(t.u is None, "it rests again when the pointer leaves")
    w.setWindowState(w.windowState() | w.windowState().WindowMinimized)
    pump(100)
    check(not w.animator.timer.isActive(), "minimised window: no timer runs")
    w.setWindowState(w.windowState() & ~w.windowState().WindowMinimized)
    pump(100)
    w.close()

    proj = cw.make_project()
    w = MainWindow()
    w.load_project(Project.open(proj.path))
    w.show()
    pump(300)
    cw.wait(lambda: not any(c.thumbs_running() for c in (w.card_in, w.card_as, w.card_out)), 60, "thumbnails")
    pump(100)
    check(bool(w.card_as.rows), "assets loaded")

    # 2. any window size: preview size, no scroll bar, nothing bigger than its parent, every picture 16:9
    sizes = [(1366, 696), (1600, 900), (1920, 1040), (2249, 1040), (2560, 1200)]
    want = {1366: (304, 171), 1920: (398, 224), 2249: (454, 255), 2560: (454, 255)}
    for size in sizes:
        w.resize(*size)
        pump(200)
        if size[0] in want:
            got = (w.preview.player.width(), w.preview.player.height())
            check(got == want[size[0]], f"preview player at {size[0]}: {got}, want {want[size[0]]}")
        check(w.preview.width() == column_width(size[0]), f"column width at {size[0]}")
        for tab in ("look", "wipe", "addons"):
            w.settings_panel.show_tab(tab)
            pump(100)
            check(not cw.scrollbars_visible(w), f"scroll bar at {size} {tag} on {tab}: {cw.scrollbars_visible(w)}")
            check(not cw.too_big(w), f"widget bigger than parent at {size} {tag} on {tab}: {cw.too_big(w)[:2]}")
            for tile in w.settings_panel.pages[tab].findChildren(type(all_tiles(w)[0])):
                pw, ph = int(tile.width() - 12), tile.pic_h
                if pw < 8 or tile.spec[0] in pics.DIAGRAMS:
                    continue
                img = pics.make(tile.spec, pw * 2, ph * 2, -1)
                bb = picture_box(img, letterbox.BAR)
                if bb is None:
                    continue
                bw, bh = bb[2] - bb[0] + 1, bb[3] - bb[1] + 1
                ok = abs(bw - bh * 16 / 9) <= 3 or abs(bh - bw * 9 / 16) <= 3        # 16:9 within a pixel or so (x2 here)
                full = bw >= pw * 2 - 2 or bh >= ph * 2 - 2 or (bw < 12)
                check(ok and full, f"tile picture {tile.spec} at {size[0]} is {bw}x{bh} in {pw*2}x{ph*2}")
    w.resize(1366, 696)
    pump(150)

    # 3. the preview shows each label-bar / split / before-after state (screenshots)
    sp = w.settings_panel
    sp.preset_tiles["clear"].click()
    pl = w.preview.player
    def at(kind_filter, name):
        idx = next(i for i, s in enumerate(pl.stages) if kind_filter(s))
        pl.jump(idx)
        s = pl.stages[idx]
        pl.advance(s["play"] * 0.5)
        pump(60)
        grab(w, name, SHOTS_ON[0] and "--shots" in sys.argv)
        return s
    sp.tiles["template_choice"]["D"].click()
    sp.tiles["wipe_shape_choice"]["soft"].click()
    sp.tiles["wipe_move_choice"]["ltr"].click()
    at(lambda s: s["kind"] == "wipe", "v04_preview_wipe")
    sp.tiles["template_choice"]["E"].click()
    s = at(lambda s: s["kind"] == "wipe" and s["split"], "v04_preview_split_E")
    check(s["tag"] == "PLATE" and s["tagR"].startswith("WIPE"), "style E shows the plate tag left and the wipe tag right")
    sp.tiles["template_choice"]["D"].click()
    at(lambda s: s["kind"] == "swing", "v04_preview_before_after")
    sp.addon_tiles["label_bar_on"].click()
    s = at(lambda s: s["kind"] == "wipe", "v04_preview_label_bar")
    check(w.st.label_bar_on and s["bar"] and s["bar"] != "", "label bar on: the wipe stage names its asset: " + s["bar"])
    comp = next(s for s in pl.stages if s["kind"] == "comp")
    check(comp["bar"] == "", "the label bar never names the final comp part")
    sp.addon_tiles["label_bar_on"].click()
    while pl.playing:
        pl.advance(0.5)
    pump(80)
    check(pl.ended and not pl.again.isHidden(), "ended: 'Play again' shows")
    check("Finished" in w.preview.now.text(), "ended: Now line says Finished")
    grab(w, "v04_preview_ended", SHOTS_ON[0] and "--shots" in sys.argv)
    pl.again.click()
    check(pl.playing and not pl.ended, "Play again starts it from the top")
    # asset outline while an asset is wiped in
    pl.jump(next(i for i, s in enumerate(pl.stages) if s["kind"] == "wipe"))
    pump(50)
    check(any(r.note.fullText() == "In the preview now" for r in w.card_as.rows.values()), "the asset in the preview is outlined")
    # hover screenshot
    sp.show_tab("look")
    t = sp.tiles["template_choice"]["G"]
    t.enterEvent(None)
    w.animator.step(0.9)
    pump(60)
    grab(w, "v04_tiles_hover", SHOTS_ON[0] and "--shots" in sys.argv)
    t.leaveEvent(None)
    for size, name in (((1920, 1040), "v04_main_1920_letterbox"),):
        w.resize(*size)
        pump(200)
        grab(w, name, SHOTS_ON[0] and "--shots" in sys.argv)
    if scale != 1:
        w.resize(1366, 696)
        pump(200)
        grab(w, f"v04_main_scale{int(scale * 100)}", "--shots" in sys.argv)
    w.resize(1366, 696)
    pump(100)
    w.close()

    # 4. a screen too small for the window: 1093 x 614 logical (a 1366 x 768 laptop at 125 %)
    for mode in ("scroll", "shrink"):
        w = MainWindow()
        w.st.small_screen = mode
        w.avail_override = (1093, 614)
        w.show()
        pump(200)
        w.fit_screen()
        pump(200)
        w.settings_panel.show_tab("look")
        bars = [sb for sb in w.findChildren(QScrollBar) if sb.isVisibleTo(w) and sb.maximum() > sb.minimum()]
        inside = all(w.settings_scroll.isAncestorOf(sb) for sb in bars)
        if mode == "scroll":
            check(w.width() <= 1093 and w.height() <= 614, f"scroll: window fits the screen: {w.size()}")
            check(inside, "scroll: only the Shot settings column scrolls")
        else:
            check(not bars, f"shrink: no scroll bar anywhere: {len(bars)}")
            check(0.7 < w.host.scale < 0.85, f"shrink: the window is drawn smaller ({w.host.scale:.2f})")
        w.close()
    print(f"{cw.PASSED} checks passed, {len(cw.FAILS)} failed")
    return 1 if cw.FAILS else 0


if __name__ == "__main__":
    sc = float(sys.argv[sys.argv.index("--scale") + 1]) if "--scale" in sys.argv else 1.0
    sys.exit(main("--shots" in sys.argv, sc))
