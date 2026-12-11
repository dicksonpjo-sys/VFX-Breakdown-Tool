"""The v0.4 main window: one place for every shot choice (card 1.1, 4.1). Wires the panels to settings and workers."""
from __future__ import annotations

import html
from pathlib import Path
from typing import Optional

from PySide6.QtCore import QEvent, QSettings, Qt, QTimer
from PySide6.QtGui import QAction
from PySide6.QtWidgets import (QDialog, QFileDialog, QFrame, QHBoxLayout, QInputDialog, QLabel, QMainWindow, QMessageBox,
                               QVBoxLayout, QWidget)

from .. import __version__
from ..app import RenderWorker, open_in_explorer, show_in_folder
from ..project import Shot, ShotError, load_shot
from ..projects import Project, ShotFolder, default_projects_root
from ..preview_file import default_preview_path, preview_size
from ..render import RenderResult, default_output_path
from ..templates import TEMPLATES, remember_template
from . import contract
from .actionbar import ActionBar
from .animator import Animator
from .filepanel import FilePanel
from .finetune import FineTuneDialog, restored
from .previewpanel import PreviewPanel
from .shotsettings import ShotSettings
from .sidebar import Sidebar
from .small_screen import MIN_H, MIN_W, SettingsScroll, ShrinkHost
from .workers import PreviewWorker


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VFX Breakdown Tool")
        self.avail_override: tuple[int, int] | None = None     # tests: pretend the screen is this size
        self.setMinimumSize(MIN_W, MIN_H)
        self.resize(MIN_W, MIN_H)
        self.st = contract.load()
        self.animator = Animator(self)
        self.qs = QSettings("VFXBreakdownTool", "app")
        self.project: Optional[Project] = None
        self.shot_folder: Optional[ShotFolder] = None
        self.worker = None
        self.last_result: Optional[RenderResult] = None
        self.preview_path: Optional[Path] = None
        self.skipped: dict[str, float] = {}
        self.last_preview = None
        self.preview_last: Optional[str] = None       # the "last style used" the preview started from
        self.preview_seed: Optional[int] = None      # GENERATE right after a preview reuses its seed
        self._status_timer = QTimer(self)
        self._status_timer.setSingleShot(True)
        self._status_timer.setInterval(0)
        self._status_timer.timeout.connect(self._refresh_status_now)

        self._build_menu()
        central = QWidget()
        self.host = ShrinkHost(central)
        self.setCentralWidget(self.host)
        root = QVBoxLayout(central)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)
        root.addWidget(self._top_bar())

        body = QHBoxLayout()
        body.setSpacing(0)
        self.side = Sidebar()
        body.addWidget(self.side)
        main = QHBoxLayout()
        main.setContentsMargins(10, 10, 10, 10)
        main.setSpacing(8)
        files = QVBoxLayout()
        files.setSpacing(8)
        self.card_in, self.card_as, self.card_out = FilePanel("INPUT"), FilePanel("ASSETS"), FilePanel("OUTPUT")
        for c in (self.card_in, self.card_as, self.card_out):
            c.changed.connect(self._files_changed)
        files.addWidget(self.card_in)
        files.addWidget(self.card_as, 1)
        files.addWidget(self.card_out)
        fw = QWidget()
        fw.setFixedWidth(290)
        fw.setLayout(files)
        files.setContentsMargins(0, 0, 0, 0)
        main.addWidget(fw)
        self.settings_panel = ShotSettings(self.st, self.animator)
        self.settings_panel.changed.connect(self._choices_changed)
        self.settings_panel.fine_tune.connect(self.open_fine_tune)
        self.settings_scroll = SettingsScroll(self.settings_panel)
        main.addWidget(self.settings_scroll, 1)
        self.preview = PreviewPanel(self.st, self.animator)
        self.preview.asset_playing.connect(self.card_as.mark_preview)
        main.addWidget(self.preview)
        body.addLayout(main, 1)
        root.addLayout(body, 1)

        self.bar = ActionBar()
        self.bar.quick.connect(self.quick_preview)
        self.bar.generate.connect(self.generate)
        self.bar.cancel.connect(self.cancel_render)
        self.bar.play_preview.connect(lambda: self.preview_path and open_in_explorer(self.preview_path))
        self.bar.open_video.connect(lambda: self.last_result and open_in_explorer(Path(self.last_result.output_path)))
        self.bar.show_folder.connect(self.show_result_in_folder)
        root.addWidget(self.bar)
        root.addWidget(self._footer())

        self.side.new_project.connect(self.new_project)
        self.side.open_project.connect(self.open_project)
        self.side.save_project.connect(self.save_project)
        self.side.add_shot.connect(self.add_shot)
        self.side.open_shot_folder.connect(lambda: self.shot_folder and open_in_explorer(self.shot_folder.path))
        self.side.shot_selected.connect(self.select_shot)

        self.update_crumb()
        self.bar.set_status("idle", "Open or create a project to begin.", "")
        self.bar.set_mode("idle", can_run=False)
        last = self.qs.value("last_project", "")
        if last and Path(last, "project.json").exists():
            self.load_project(Project.open(Path(last)))

    # -- size and motion (card 4.2, 4.4)
    def resizeEvent(self, e):  # noqa: N802
        super().resizeEvent(e)
        self.preview.resize_for(self.width(), self.height())

    def changeEvent(self, e):  # noqa: N802
        if e.type() == QEvent.Type.WindowStateChange:
            self.animator.set_paused(self.isMinimized())
        super().changeEvent(e)

    def showEvent(self, e):  # noqa: N802
        super().showEvent(e)
        self.animator.set_paused(False)
        wh = self.windowHandle()
        if wh is not None and not getattr(self, "_screen_hooked", False):
            self._screen_hooked = True
            wh.screenChanged.connect(lambda _s: self.fit_screen())
        self.fit_screen()
        self.preview.resize_for(self.width(), self.height())

    def screen_size(self) -> tuple[int, int]:
        if self.avail_override:
            return self.avail_override
        scr = self.screen()
        g = scr.availableGeometry() if scr else None
        return (g.width(), g.height()) if g else (MIN_W, MIN_H)

    def fit_screen(self):
        """A screen too small for 1366 x 696 logical pixels: scroll the Shot settings or shrink everything (card 4.4)."""
        aw, ah = self.screen_size()
        small = aw < MIN_W or ah < MIN_H
        shrink = small and self.st.small_screen == "shrink"
        self.host.set_shrink(shrink)
        if shrink:
            self.setMinimumSize(min(MIN_W, aw) // 2, min(MIN_H, ah) // 2)
        else:
            self.setMinimumSize(min(MIN_W, aw), min(MIN_H, ah))
        if small:
            self.resize(min(self.width(), aw), min(self.height(), ah))

    # -- chrome
    def _top_bar(self) -> QFrame:
        top = QFrame()
        top.setFixedHeight(36)
        top.setStyleSheet("QFrame#topbar { background: #1b1c1f; border: none; border-bottom: 1px solid #36373c; }")
        top.setObjectName("topbar")
        tl = QHBoxLayout(top)
        tl.setContentsMargins(14, 0, 14, 0)
        tl.setSpacing(12)
        brand = QLabel("VFX BREAKDOWN TOOL")
        brand.setStyleSheet("font-size: 13px; font-weight: 700; letter-spacing: 1px;")
        ver = QLabel(f"v{__version__}")
        ver.setStyleSheet("font-size: 11px; color: #f0a62b; border: 1px solid #f0a62b; border-radius: 4px; padding: 1px 6px;")
        tl.addWidget(brand)
        tl.addWidget(ver)
        vd = QFrame()
        vd.setFixedSize(1, 20)
        vd.setStyleSheet("background: #36373c;")
        tl.addWidget(vd)
        self.crumb = QLabel()
        self.crumb.setTextFormat(Qt.TextFormat.RichText)
        tl.addWidget(self.crumb)
        tl.addStretch()
        dot = QLabel()
        dot.setFixedSize(8, 8)
        dot.setStyleSheet("background: #4fc27a; border-radius: 4px;")
        tl.addWidget(dot)
        off = QLabel("Offline · nothing leaves this machine")
        off.setStyleSheet("color: #a0a3ab;")
        tl.addWidget(off)
        return top

    def _footer(self) -> QFrame:
        foot = QFrame()
        foot.setFixedHeight(20)
        foot.setStyleSheet("QFrame { background: #161719; border: none; }")
        fl = QHBoxLayout(foot)
        fl.setContentsMargins(14, 0, 14, 0)
        a = QLabel("Breakdowns are saved in the shot's BREAKDOWN folder, auto-versioned. Quick previews sit next to them (_preview.mp4).")
        a.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        b = QLabel(f"v{__version__}")
        b.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        fl.addWidget(a)
        fl.addStretch()
        fl.addWidget(b)
        return foot

    def _build_menu(self):
        self.menuBar().setFixedHeight(24)
        m = self.menuBar().addMenu("File")
        self.save_action: Optional[QAction] = None
        for text, fn, key in (("New project", self.new_project, "Ctrl+N"), ("Open project", self.open_project, "Ctrl+O"),
                              ("Save project", self.save_project, "Ctrl+S"), ("Add shot", self.add_shot, "Ctrl+Shift+N"),
                              (None, None, None), ("Fine-tune numbers", self.open_fine_tune, "Ctrl+,"), (None, None, None),
                              ("Quit", self.close, "Ctrl+Q")):
            if text is None:
                m.addSeparator()
                continue
            a = QAction(text, self)
            a.setShortcut(key)
            a.triggered.connect(fn)
            m.addAction(a)
            if text == "Save project":
                self.save_action = a
                a.setEnabled(False)
        h = self.menuBar().addMenu("Help")
        a = QAction("How it works", self)
        a.triggered.connect(lambda: QMessageBox.information(self, "How it works",
            "1. New project, then Add shot.\n2. Drop the plate, every asset and the final comp on the three panels.\n"
            "3. Pick a preset, or change any choice on the three tabs. The small preview shows what the video will do.\n"
            "4. QUICK PREVIEW makes a small file to check; GENERATE makes the real export in the shot's BREAKDOWN folder.\n\n"
            "The final comp is copied without re-encoding and verified frame by frame.\n"
            "Everything runs on this machine. No internet is used."))
        h.addAction(a)

    # -- projects
    def new_project(self):
        name, ok = QInputDialog.getText(self, "New project", "Project name:")
        if not ok or not name.strip():
            return
        root = Path(self.qs.value("projects_root", str(default_projects_root())))
        self.load_project(Project.create(root, name.strip()))
        self.add_shot()

    def open_project(self):
        root = Path(self.qs.value("projects_root", str(default_projects_root())))
        root.mkdir(parents=True, exist_ok=True)
        d = QFileDialog.getExistingDirectory(self, "Open project folder", str(root))
        if not d:
            return
        p = Path(d)
        if not (p / "project.json").exists():
            if QMessageBox.question(self, "Not a project", "This folder has no project.json. Turn it into a project?") != QMessageBox.StandardButton.Yes:
                return
            proj = Project.create(p.parent, p.name)
        else:
            proj = Project.open(p)
        self.load_project(proj)

    def save_project(self):
        if not self.project:
            return
        self.project.save()
        self.bar.sub.setText("Project saved")

    def load_project(self, proj: Project):
        self.project = proj
        self.qs.setValue("last_project", str(proj.path))
        self.side.set_project(proj)
        if self.save_action:
            self.save_action.setEnabled(True)
        if proj.shots:
            self.side.shots.setCurrentRow(len(proj.shots) - 1)
        else:
            self.select_shot("")
        self._bold_current_shot()
        self.update_crumb()

    def add_shot(self):
        if not self.project:
            QMessageBox.information(self, "No project", "Create or open a project first.")
            return
        name, ok = QInputDialog.getText(self, "Add shot", "Shot name (e.g. SH0420):")
        if not ok or not name.strip():
            return
        s = self.project.add_shot(name.strip())
        self.load_project(self.project)
        self.side.shots.setCurrentRow(self.project.shots.index(s.name))

    def select_shot(self, name: str):
        self.shot_folder = self.project.shot(name) if (self.project and name) else None
        self.skipped = {}
        for c in (self.card_in, self.card_as, self.card_out):
            c.set_shot(self.shot_folder)
        self.last_result = None
        self.preview_path = None
        self._bold_current_shot()
        self.update_crumb()
        self.refresh_status()

    def _bold_current_shot(self):
        cur = self.side.shots.currentRow()
        for i in range(self.side.shots.count()):
            it = self.side.shots.item(i)
            f = it.font()
            f.setBold(i == cur)
            it.setFont(f)

    def update_crumb(self):
        def part(n, v):
            return f"<span style='color:#a0a3ab'>{n}</span> <b>{html.escape(v)}</b>"
        if not self.project:
            self.crumb.setText("<span style='color:#a0a3ab'>No project open</span>")
        elif not self.shot_folder:
            self.crumb.setText(part("Project", self.project.name))
        else:
            self.crumb.setText(part("Project", self.project.name) + " <span style='color:#5f626a'>&nbsp;›&nbsp;</span> " + part("Shot", self.shot_folder.name))

    # -- choices
    def _files_changed(self):
        self.preview_seed = None
        self.refresh_status()

    def _choices_changed(self):
        self.preview_seed = None
        self.preview.set_settings(self.st)
        if self.bar_state in ("previewReady", "done"):
            self.refresh_status()

    bar_state = "idle"

    def open_fine_tune(self):
        dlg = FineTuneDialog(self.st, self)
        r = dlg.exec()
        if r == QDialog.DialogCode.Accepted:
            self.st = dlg.result_settings()
        elif r == 2:
            self.st = restored(self.st)
        else:
            return
        contract.save(self.st)
        self.preview_seed = None
        self.settings_panel.set_settings(self.st)
        self.preview.set_settings(self.st)
        self.fit_screen()

    # -- status
    def refresh_status(self):
        self._status_timer.start()

    def current_shot(self) -> Shot:
        sf = self.shot_folder
        return load_shot(sf.folder("INPUT"), sf.folder("ASSETS"), sf.folder("OUTPUT"),
                         plate_file=self.card_in.selected_file(), comp_file=self.card_out.selected_file())

    def _busy(self) -> bool:
        return bool(self.worker and self.worker.isRunning())

    def _refresh_status_now(self):
        if self._busy():
            return
        if not self.shot_folder:
            self.bar_state = "idle"
            self.bar.set_status("idle", "Open or create a project, then add a shot.", "")
            self.bar.set_mode("idle", can_run=False)
            return
        try:
            shot = self.current_shot()
        except ShotError as e:
            self.bar_state = "idle"
            self.bar.set_status("idle", "Not ready yet", str(e))
            self.bar.set_mode("idle", can_run=False)
            return
        except Exception as e:  # noqa: BLE001
            self.bar_state = "idle"
            self.bar.set_status("failed", "Could not read a file.", str(e))
            self.bar.set_mode("idle", can_run=False)
            return
        self.shot = shot
        n = len(shot.assets)
        notes = [f"Export will match the comp: {shot.comp.describe()}. Try QUICK PREVIEW first, then GENERATE."] + shot.warnings[:3]
        self.bar_state = "ready"
        self.bar.set_status("ready", f"Ready. Plate, comp and {n} asset{'s' if n != 1 else ''} loaded.", "  ".join(notes))
        self.bar.set_mode("ready", has_preview=self.preview_path is not None)

    def _start(self, worker, title: str, sub: str):
        self.worker = worker
        worker.progress.connect(self.on_progress)
        worker.failed.connect(self.on_failed)
        self.bar_state = "busy"
        self.bar.set_status("busy", title, sub)
        self.bar.set_progress(0)
        self.bar.set_mode("busy")
        worker.start()

    # -- quick preview
    def quick_preview(self):
        try:
            shot = self.current_shot()
        except Exception as e:  # noqa: BLE001
            QMessageBox.warning(self, "Not ready", str(e))
            return
        path = default_preview_path(shot, self.shot_folder.folder("BREAKDOWN"))
        template = None if self.st.template_choice == "random" else self.st.template_choice
        w = PreviewWorker(shot, None, template, path, self.st)
        self.preview_seed = w.seed
        self.preview_last = w.last_before
        w.finished_ok.connect(self._preview_done)
        pw, ph = preview_size(shot.width, shot.height)
        self._start(w, "Making the quick preview…", f"Half size ({pw}x{ph}), H.264, fast settings. The real export is not touched.")

    def _preview_done(self, res):
        self.preview_path = Path(res.output_path)
        self.last_preview = res
        self.bar_state = "previewReady"
        mb = self.preview_path.stat().st_size / 1e6
        fps = self.shot.plate.fps_float
        self.bar.set_status("done", f"Quick preview ready: {self.preview_path.name}",
                            f"{res.size[0]}x{res.size[1]} · H.264 · {mb:.1f} MB · {res.total_frames / fps:.1f} s. "
                            "Happy with it? Press GENERATE for the full-quality export.")
        self.bar.set_mode("ready", has_preview=True)
        self.mark_skipped(res.plan.skipped)

    # -- generate
    def generate(self):
        try:
            shot = self.current_shot()
        except Exception as e:  # noqa: BLE001
            QMessageBox.warning(self, "Not ready", str(e))
            return
        template = None if self.st.template_choice == "random" else self.st.template_choice
        if self.preview_seed is not None:
            # "Never the same style twice" reads the last style used, which the preview just changed. Put it back so the
            # same seed gives the same video as the preview.
            remember_template(self.preview_last)
        out = default_output_path(shot, self.shot_folder.folder("BREAKDOWN"))
        w = RenderWorker(shot, self.preview_seed, template, out, self.st)
        w.finished_ok.connect(self.on_done)
        self._start(w, "Rendering the full breakdown…", "Reading the plate")

    def cancel_render(self):
        if self.worker:
            self.worker.cancel()
            self.bar.sub.setText("Cancelling after the current frame...")

    def on_progress(self, done: int, total: int, msg: str):
        self.bar.set_progress(100 * done / max(1, total))
        if msg:
            self.bar.sub.setText(msg)

    def on_done(self, res: RenderResult):
        self.last_result = res
        fps = res.plan_fps
        verified = {True: "Final comp untouched, verified (identical).", False: "WARNING: final comp verification FAILED.",
                    None: "Final comp not verified."}[res.comp_verified]
        p = res.plan
        sub = (f"{Path(res.output_path).name} · {len(p.asset_order)} assets · {res.total_frames / fps:.1f} s · style {p.template} ({TEMPLATES[p.template]})"
               + ("  " + "  ".join(res.warnings) if res.warnings else ""))
        self.bar_state = "done"
        self.bar.set_status("failed" if res.comp_verified is False else "done", f"Done. {verified}", sub)
        self.bar.set_mode("done", has_preview=self.preview_path is not None, again=True)
        self.mark_skipped(res.plan.skipped)
        if self.shot_folder:
            self.shot_folder.add_history(self.history_entry(res))

    def history_entry(self, res) -> dict:
        """Card 5.10: the preset name (or Custom), the ten choices, the seed and the skipped assets."""
        st, p = self.st, res.plan
        cur = contract.current_preset(st)
        return {"preset": contract.PRESETS[cur][0] if cur else "Custom",
                "choices": {k: getattr(st, k) for k in ("template_choice", "wipe_shape_choice", "wipe_move_choice", "movement_choice",
                                                        "pacing_preset", "teaser_on", "diff_flash_on", "skip_tiny_on", "ending_on", "label_bar_on")},
                "template": p.template, "seed": p.seed, "output": Path(res.output_path).name, "verified": res.comp_verified,
                "asset_order": p.asset_order, "wipes": p.wipe_styles, "skipped": [{"asset": n, "percent": pc} for n, pc in p.skipped]}

    def mark_skipped(self, skipped):
        """Grey out assets the last render or preview skipped, with the measured number (card 4.1)."""
        self.skipped = {}
        self.card_as.clear_notes()
        for item in skipped or []:
            name, pct = item
            self.skipped[str(name)] = float(pct)
            for path, row in self.card_as.rows.items():
                if Path(path).name == str(name) or Path(path).stem == str(name):
                    row.set_note(f"Skipped: only {pct:.1f} % change", dim=True)

    def on_failed(self, msg: str):
        cancelled = "Cancelled" in msg
        self.bar_state = "ready"
        self.bar.set_mode("ready", has_preview=self.preview_path is not None)
        self.bar.set_status("idle" if cancelled else "failed", "Cancelled." if cancelled else "Failed.", msg.splitlines()[0])
        if not cancelled:
            QMessageBox.critical(self, "Failed", msg)

    def show_result_in_folder(self):
        if self.last_result:
            show_in_folder(Path(self.last_result.output_path))

    def closeEvent(self, e):  # noqa: N802
        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait(15000)
        for c in (self.card_in, self.card_as, self.card_out):
            c.stop_workers()
        super().closeEvent(e)
