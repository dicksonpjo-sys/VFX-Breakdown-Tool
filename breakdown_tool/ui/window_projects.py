"""The main window's project and shot handling."""
from __future__ import annotations


import html
from pathlib import Path

from PySide6.QtWidgets import (QFileDialog, QInputDialog, QMessageBox)

from ..projects import Project, default_projects_root



class ProjectsMixin:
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

