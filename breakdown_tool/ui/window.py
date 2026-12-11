"""The v0.4 main window: one place for every shot choice (card 1.1, 4.1). Wires the panels to settings and workers."""
from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtCore import QEvent, QSettings, QTimer
from PySide6.QtWidgets import (QDialog, QHBoxLayout, QMainWindow, QStackedWidget, QVBoxLayout, QWidget)

from .. import accel
from ..app import open_in_explorer
from ..projects import Project, ShotFolder
from ..render import RenderResult
from . import contract
from .actionbar import ActionBar
from .animator import Animator
from .filepanel import FilePanel
from .finetune import FineTuneDialog, restored
from .previewpanel import PreviewPanel
from .projects_screen import ProjectsScreen
from .shotsettings import ShotSettings
from .sidebar import Sidebar
from .small_screen import MIN_H, MIN_W, SettingsScroll, ShrinkHost
from .window_actions import ActionsMixin
from .window_chrome import ChromeMixin
from .window_projects import ProjectsMixin


class MainWindow(ChromeMixin, ProjectsMixin, ActionsMixin, QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("VFX Breakdown Tool")
        self.avail_override: tuple[int, int] | None = None     # tests: pretend the screen is this size
        self.setMinimumSize(MIN_W, MIN_H)
        self.resize(MIN_W, MIN_H)
        self.st = contract.load()
        accel.start_probe_in_background()      # v0.5: GPU probe off the main thread, cached for the session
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
        outer = QVBoxLayout(central)
        outer.setContentsMargins(0, 0, 0, 0)
        outer.setSpacing(0)
        outer.addWidget(self._top_bar())
        self.pages = QStackedWidget()           # page 0: Projects, page 1: the shot window (card 4.5)
        outer.addWidget(self.pages, 1)
        self.projects_page = ProjectsScreen(self.projects_root)
        self.projects_page.project_chosen.connect(self.open_project_path)
        self.pages.addWidget(self.projects_page)
        main_page = QWidget()
        self.pages.addWidget(main_page)
        root = QVBoxLayout(main_page)
        root.setContentsMargins(0, 0, 0, 0)
        root.setSpacing(0)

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
        self.show_projects()                     # every start opens on the Projects screen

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

    def closeEvent(self, e):  # noqa: N802
        if self.worker and self.worker.isRunning():
            self.worker.cancel()
            self.worker.wait(15000)
        for c in (self.card_in, self.card_as, self.card_out):
            c.stop_workers()
        self.projects_page.stop()
        super().closeEvent(e)
