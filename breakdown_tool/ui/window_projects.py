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

    # -- closing (fix round 1, d): ask only when something would be lost
    def unsaved_reason(self) -> list[str]:
        """What a close would lose: changes Save project has not written yet, and a render that is running."""
        why = []
        if self.project and getattr(self.project, "dirty", False):
            why.append("The asset order of a shot is changed but not saved.")      # the only thing Save project holds back
        if self.worker and self.worker.isRunning():
            why.append("A render is running; closing stops it.")
        return why

    def ask_save_changes(self, why: list[str]) -> str:
        """The pop-up. Returns 'save', 'discard' or 'cancel'. Save is the default, Esc = Cancel."""
        name = self.project.name if self.project else "this project"
        box = QMessageBox(QMessageBox.Icon.Question, "Save changes?", f"Save changes to the project \u201c{name}\u201d?",
                          QMessageBox.StandardButton.NoButton, self)
        box.setInformativeText("\n".join(why))
        b_save = box.addButton("Save", QMessageBox.ButtonRole.AcceptRole)
        b_no = box.addButton("Don't save", QMessageBox.ButtonRole.DestructiveRole)
        b_cancel = box.addButton("Cancel", QMessageBox.ButtonRole.RejectRole)
        box.setDefaultButton(b_save)
        box.setEscapeButton(b_cancel)
        box.exec()
        clicked = box.clickedButton()
        return "save" if clicked is b_save else "discard" if clicked is b_no else "cancel"

    def confirm_close(self) -> bool:
        """True when the window may close. No pop-up when nothing is unsaved and no render runs, or no project is open."""
        why = self.unsaved_reason()
        if not why or self.pages.currentIndex() == 0:
            return True
        answer = self.ask_save_changes(why)
        if answer == "save":
            self.save_project()
        return answer != "cancel"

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

