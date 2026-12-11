"""The main window's project and shot handling."""
from __future__ import annotations


import html
from pathlib import Path

from PySide6.QtWidgets import QInputDialog, QMessageBox

from .. import known_projects
from ..projects import Project, default_projects_root



class ProjectsMixin:
    # -- projects
    def projects_root(self) -> Path:
        return Path(self.qs.value("projects_root", str(default_projects_root())))

    def show_projects(self):
        """Save, then go back to the Projects screen (card 4.5)."""
        if self.project:
            self.project.save()
        self.projects_page.refresh()
        self.pages.setCurrentIndex(0)
        self.back_btn.setVisible(False)
        self.update_crumb()

    def new_project(self):
        self.projects_page.new_project_box()

    def open_project(self):
        self.projects_page.open_other_folder()

    def open_project_path(self, path: str):
        """A card, the New project box or the folder picker chose a project: open it on its first shot."""
        self.load_project(Project.open(Path(path)))

    def save_project(self):
        if not self.project:
            return
        self.project.save()
        self.bar.sub.setText("Project saved")

    def load_project(self, proj: Project):
        self.project = proj
        self.qs.setValue("last_project", str(proj.path))
        known_projects.touch(proj.path)
        self.pages.setCurrentIndex(1)
        self.back_btn.setVisible(True)
        self.side.set_project(proj)
        if self.save_action:
            self.save_action.setEnabled(True)
        if proj.shots:
            self.side.shots.setCurrentRow(0)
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
        if self.pages.currentIndex() == 0:
            self.crumb.setText("<b>Projects</b>")
        elif not self.project:
            self.crumb.setText("<span style='color:#a0a3ab'>No project open</span>")
        elif not self.shot_folder:
            self.crumb.setText(part("Project", self.project.name))
        else:
            self.crumb.setText(part("Project", self.project.name) + " <span style='color:#5f626a'>&nbsp;›&nbsp;</span> " + part("Shot", self.shot_folder.name))

