"""The main window's status line, QUICK PREVIEW, GENERATE and their results."""
from __future__ import annotations


from pathlib import Path

from PySide6.QtWidgets import QMessageBox

from ..app import RenderWorker, show_in_folder
from ..project import Shot, ShotError, load_shot
from ..preview_file import default_preview_path, preview_size
from ..render import RenderResult, default_output_path
from ..templates import TEMPLATES, remember_template
from . import contract
from .workers import PreviewWorker



class ActionsMixin:
    # -- status
    def refresh_status(self):
        self._status_timer.start()

    def current_shot(self) -> Shot:
        sf = self.shot_folder
        return load_shot(sf.folder("INPUT"), sf.folder("ASSETS"), sf.folder("OUTPUT"),
                         plate_file=self.card_in.selected_file(), comp_file=self.card_out.selected_file(), asset_order=sf.asset_names())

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

