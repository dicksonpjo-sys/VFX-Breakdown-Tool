"""The list behind the Projects screen (card 4.5). No windows in this file, so it is easy to test.

`known_projects.json` sits beside `settings.json`: [{"path": ..., "last_opened": "2026-12-11T17:40:00"}].
It remembers every project opened in the tool. The Projects screen shows those plus every project in the tool's
projects folder. Nothing here ever deletes, moves or renames a project folder; "remove" only edits the list.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Optional

from .projects import Project, list_projects
from . import settings

KNOWN_FILE: Optional[Path] = None      # tests set this; otherwise it sits beside settings.json (read at call time)
NAME_OK = re.compile(r"^[A-Za-z0-9_-]+$")
BAD_NAME = "Use letters, numbers, - and _ only."
NAME_USED = "A project with this name already exists."
NOT_A_PROJECT = "This folder is not a VFX Breakdown Tool project."


@dataclass
class Card:
    path: Path
    name: str
    last_opened: datetime
    shots: int
    other_folder: bool      # outside the projects folder
    missing: bool           # remembered, but the folder or its project.json is gone


def known_file() -> Path:
    return KNOWN_FILE or settings.SETTINGS_FILE.parent / "known_projects.json"


def _key(p: Path) -> str:
    try:
        return str(p.resolve()).lower()
    except OSError:
        return str(p).lower()


def load(file: Optional[Path] = None) -> list[dict]:
    try:
        data = json.loads((file or known_file()).read_text(encoding="utf-8"))
        return [d for d in data if isinstance(d, dict) and d.get("path")]
    except Exception:  # noqa: BLE001  (missing or damaged file: start with an empty list)
        return []


def _save(items: list[dict], file: Optional[Path]):
    f = file or known_file()
    try:
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps(items, indent=2), encoding="utf-8")
    except OSError:
        pass


def touch(path: Path, when: Optional[datetime] = None, file: Optional[Path] = None):
    """Remember a project as opened now."""
    when = when or datetime.now()
    items = [d for d in load(file) if _key(Path(d["path"])) != _key(path)]
    items.append({"path": str(path), "last_opened": when.isoformat()})
    _save(items, file)


def remove(path: Path, file: Optional[Path] = None):
    """Take a project off the list. The folder itself is never touched."""
    _save([d for d in load(file) if _key(Path(d["path"])) != _key(path)], file)


def _when(text: str) -> Optional[datetime]:
    try:
        return datetime.fromisoformat(text)
    except (TypeError, ValueError):
        return None


def cards(root: Path, file: Optional[Path] = None) -> list[Card]:
    """Every project in `root` plus every remembered one, last opened first."""
    known = {_key(Path(d["path"])): d for d in load(file)}
    seen: dict[str, Card] = {}
    root_key = _key(root)

    def add(path: Path):
        k = _key(path)
        if k in seen:
            return
        rec = known.get(k)
        opened = _when(rec["last_opened"]) if rec else None
        missing = not (path / "project.json").exists()
        if opened is None:   # never opened here: the day project.json was last saved
            try:
                opened = datetime.fromtimestamp((path / "project.json").stat().st_mtime)
            except OSError:
                opened = datetime.fromtimestamp(0)
        name, shots = path.name, 0
        if not missing:
            try:
                p = Project.open(path)
                name, shots = p.name or path.name, len(p.shots)
            except OSError:
                missing = True
        other = _key(path.parent) != root_key
        seen[k] = Card(path, name, opened, shots, other, missing)

    for p in list_projects(root):
        add(p)
    for d in load(file):
        add(Path(d["path"]))
    return sorted(seen.values(), key=lambda c: c.last_opened, reverse=True)


def when_text(opened: datetime, now: Optional[datetime] = None) -> str:
    """'today, 17:40' | 'yesterday' | '8 Dec 2026'."""
    now = now or datetime.now()
    days = (now.date() - opened.date()).days
    if days == 0:
        return f"today, {opened:%H:%M}"
    if days == 1:
        return "yesterday"
    return f"{opened.day} {opened:%b %Y}"


def check_names(name: str, shot: str, root: Path) -> Optional[str]:
    """The message for a bad new-project box, or None when it is fine."""
    name, shot = name.strip(), shot.strip()
    if not name:
        return "Type a project name."
    if not NAME_OK.match(name) or (shot and not NAME_OK.match(shot)):
        return BAD_NAME
    if not shot:
        return "Type a name for the first shot."
    if root.exists() and any(d.name.lower() == name.lower() for d in root.iterdir()):
        return NAME_USED
    return None


def is_project(folder: Path) -> bool:
    return (folder / "project.json").is_file()
