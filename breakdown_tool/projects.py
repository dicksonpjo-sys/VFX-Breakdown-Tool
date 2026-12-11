"""Projects, shots and versions on disk. Deliberately simple: folders plus one small JSON file.

    <Projects root>/
      <Project name>/
        project.json                 name, created date, list of shots, notes
        <Shot name>/
          INPUT/                     the plate(s)   -> newest version is used
          ASSETS/                    every asset
          OUTPUT/                    the final comp(s) -> newest version is used
          BREAKDOWN/                 generated breakdowns, auto-versioned _v001, _v002...
          history.json               one line per render: date, template, seed, output, verified

'Versions' of a file are just files side by side in a folder. The tool picks the highest
_v### suffix (then the newest modified file) automatically, and the window lets the editor
pick another one from a drop-down. Nothing is ever deleted by the tool.
"""
from __future__ import annotations

import json
import re
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Optional

from .project import list_media
from .settings import app_dir

SUBFOLDERS = ["INPUT", "ASSETS", "OUTPUT", "BREAKDOWN"]
_VERSION_RE = re.compile(r"[_.\-]v(\d{1,4})(?=[_.\-]|$)", re.IGNORECASE)


def default_projects_root() -> Path:
    return app_dir() / "Projects"


def version_of(path: Path) -> int:
    """Version number parsed from a name like sh010_comp_v007.mov (0 if none)."""
    m = _VERSION_RE.search(path.stem)
    return int(m.group(1)) if m else 0


def newest_version(files: list[Path]) -> Optional[Path]:
    """Highest _v### wins; ties and unversioned files fall back to modification time."""
    if not files:
        return None
    return max(files, key=lambda p: (version_of(p), p.stat().st_mtime))


def apply_order(files: list[Path], saved: list[str]) -> list[Path]:
    """Files in the saved order; new files go at the end in name order; saved names that are gone are dropped."""
    by_name = {f.name: f for f in files}
    first = [by_name[n] for n in dict.fromkeys(saved) if n in by_name]
    rest = [f for f in files if f.name not in set(saved)]
    return first + rest


def move_name(names: list[str], name: str, index: int) -> list[str]:
    """`name` moved so it sits at position `index` of the list as it was before the move (an insertion point)."""
    old = names.index(name)
    out = [n for n in names if n != name]
    out.insert(index - 1 if index > old else index, name)
    return out


@dataclass
class ShotFolder:
    project: "Project"
    name: str

    @property
    def path(self) -> Path:
        return self.project.path / self.name

    def folder(self, kind: str) -> Path:
        return self.path / kind

    def ensure(self):
        for sub in SUBFOLDERS:
            (self.path / sub).mkdir(parents=True, exist_ok=True)

    def files(self, kind: str) -> list[Path]:
        files = list_media(self.folder(kind))
        return apply_order(files, self.asset_names()) if kind == "ASSETS" else files

    # ---- asset order (card 4.11): the list order is the reveal order, saved per shot in project.json
    def asset_names(self) -> list[str]:
        return list(self.project.asset_order.get(self.name, []))

    def set_asset_order(self, names: list[str]):
        """Kept in the open project and marked 'not saved'; project.json gets it from Save project (fix round 1, d)."""
        self.project.asset_order[self.name] = list(names)
        self.project.dirty = True

    def reset_asset_order(self):
        if self.project.asset_order.pop(self.name, None) is not None:
            self.project.dirty = True

    def add_file(self, kind: str, src: Path) -> Path:
        """Copy a dropped file into INPUT / ASSETS / OUTPUT. Existing names get a _v### bump, never overwritten."""
        self.ensure()
        dst = self.folder(kind) / src.name
        if dst.exists():
            v = version_of(dst)
            stem = _VERSION_RE.sub("", dst.stem)
            n = max(v, max([version_of(p) for p in self.files(kind)] + [0])) + 1
            dst = self.folder(kind) / f"{stem}_v{n:03d}{dst.suffix}"
        shutil.copy2(src, dst)
        return dst

    def history(self) -> list[dict]:
        p = self.path / "history.json"
        try:
            return json.loads(p.read_text(encoding="utf-8"))
        except Exception:  # noqa: BLE001
            return []

    def add_history(self, entry: dict):
        h = self.history()
        entry = {"time": time.strftime("%Y-%m-%d %H:%M:%S"), **entry}
        h.append(entry)
        (self.path / "history.json").write_text(json.dumps(h, indent=2), encoding="utf-8")


@dataclass
class Project:
    path: Path
    name: str = ""
    shots: list[str] = field(default_factory=list)
    created: str = ""
    notes: str = ""
    asset_order: dict = field(default_factory=dict)      # shot name -> asset file names, the reveal order (card 4.11)
    dirty: bool = field(default=False, compare=False, repr=False)   # a change (asset order) not yet written by save()

    @property
    def file(self) -> Path:
        return self.path / "project.json"

    @staticmethod
    def create(root: Path, name: str) -> "Project":
        safe = re.sub(r"[^\w\- ]+", "", name).strip() or "Untitled"
        p = Project(path=root / safe, name=safe, created=time.strftime("%Y-%m-%d"))
        p.path.mkdir(parents=True, exist_ok=True)
        p.save()
        return p

    @staticmethod
    def open(path: Path) -> "Project":
        path = Path(path)
        if path.name == "project.json":
            path = path.parent
        p = Project(path=path, name=path.name)
        try:
            data = json.loads(p.file.read_text(encoding="utf-8"))
            p.name = data.get("name", p.name)
            p.shots = list(data.get("shots", []))
            p.created = data.get("created", "")
            p.notes = data.get("notes", "")
            p.asset_order = dict(data.get("asset_order", {}))
        except Exception:  # noqa: BLE001
            pass
        # Pick up shot folders made by hand in Explorer too.
        for d in sorted(path.iterdir()):
            if d.is_dir() and (d / "INPUT").exists() and d.name not in p.shots:
                p.shots.append(d.name)
        return p

    def save(self):
        self.dirty = False
        self.file.write_text(json.dumps({"name": self.name, "created": self.created, "shots": self.shots,
                                         "notes": self.notes, "asset_order": self.asset_order}, indent=2), encoding="utf-8")

    def shot(self, name: str) -> ShotFolder:
        return ShotFolder(self, name)

    def add_shot(self, name: str) -> ShotFolder:
        safe = re.sub(r"[^\w\- ]+", "", name).strip() or f"shot_{len(self.shots) + 1:03d}"
        s = ShotFolder(self, safe)
        s.ensure()
        if safe not in self.shots:
            self.shots.append(safe)
            self.save()
        return s


def list_projects(root: Path) -> list[Path]:
    if not root.exists():
        return []
    return sorted(d for d in root.iterdir() if d.is_dir() and (d / "project.json").exists())
