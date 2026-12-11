"""The middle-right column: Step 1 presets, Step 2 three tabs of picture tiles. Every click saves at once."""
from __future__ import annotations

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter
from PySide6.QtWidgets import (QAbstractButton, QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QSizePolicy,
                               QVBoxLayout, QWidget)

from . import contract
from .tiles import PickTile

TEMPLATES = [("random", "Random", "New each shot"), ("A", "A · Direct jump", "Plate, wipes, comp"), ("B", "B · Replay", "Plate twice"),
             ("C", "C · Reverse", "Plate runs back"), ("D", "D · Play-stop-wipe", "Stops, then wipes"),
             ("E", "E · Split screen", "Plate | build-up"), ("F", "F · Matte flash", "White matte first"), ("G", "G · Flicker", "Quick cuts first")]
SPEEDS = [("custom", "Custom", "Your own numbers"), ("fast", "Fast", "0.9 s, then shorter"),
          ("normal", "Normal", "1.4 s, then shorter"), ("slow", "Slow", "2.0 s, then shorter")]
SHAPES = [("random", "Random", "Mixed per asset"), ("hard", "Hard edge", "Sharp, glowing"), ("soft", "Soft edge", "Feathered"),
          ("angled", "Angled", "Slanted line"), ("grading", "Grading", "Slow, very soft")]
WAYS = [("random", "Random", "Mixed per asset"), ("ltr", "Left → Right", "Moves right"), ("rtl", "Right → Left", "Moves left"),
        ("ttb", "Top → Bottom", "Moves down"), ("btt", "Bottom → Top", "Moves up")]
MOVES = [("none", "No movement", "Wipe only"), ("slide", "Slide in", "From the side"), ("scale", "Scale up", "Grows in")]
ADDONS = [("teaser_on", "Comp teaser first", "Opens with 1.5 s of the finished shot", "teaser"),
          ("diff_flash_on", "Difference flash", "Only the changed pixels, before each wipe", "diff"),
          ("skip_tiny_on", "Skip tiny assets", "Leaves out assets under 1 % change", "skip"),
          ("ending_on", "Before | after ending", "Plate | comp, the divider sweeps, then away", "swing"),
          ("label_bar_on", "Label bar", "Shot name | stage. Never on the final comp", "label")]
DIR_LETTER = {"random": "L", "ltr": "L", "rtl": "R", "ttb": "T", "btt": "B"}
PRESET_PICS = {"clean": ("wipe", "hard", "L", "none"), "clear": ("swing",), "show": ("wipe", "hard", "L", "slide"), "quick": ("pace", "fast")}
TAB_LABELS = [("look", "Style & speed"), ("wipe", "Wipe"), ("addons", "Add-ons")]


class TabButton(QAbstractButton):
    def __init__(self, text: str):
        super().__init__()
        self.setText(text)
        self.on = False
        self.setFixedHeight(30)
        self.setCursor(Qt.CursorShape.PointingHandCursor)

    def sizeHint(self):  # noqa: N802
        f = QFont(self.font())
        f.setPixelSize(12)
        f.setWeight(QFont.Weight.Bold)
        return QSize(QFontMetrics(f).horizontalAdvance(self.text()) + 22, 30)

    def paintEvent(self, e):  # noqa: N802
        p = QPainter(self)
        f = QFont(self.font())
        f.setPixelSize(12)
        f.setWeight(QFont.Weight.Bold if self.on else QFont.Weight.Normal)
        p.setFont(f)
        p.setPen(QColor("#e4e5e8" if self.on else "#a0a3ab"))
        p.drawText(self.rect().adjusted(0, 0, 0, -2), Qt.AlignmentFlag.AlignCenter, self.text())
        if self.on:
            p.fillRect(QRectF(0, self.height() - 2, self.width(), 2), QColor("#f0a62b"))
        p.end()


def _title(text: str, hint: str) -> QWidget:
    w = QWidget()
    h = QHBoxLayout(w)
    h.setContentsMargins(0, 0, 0, 0)
    h.setSpacing(8)
    a = QLabel(text)
    a.setStyleSheet("font-size: 11px; font-weight: 700; letter-spacing: 1px;")
    b = QLabel(hint)
    b.setProperty("role", "muted11")
    b.setStyleSheet("font-size: 11px; color: #a0a3ab;")
    h.addWidget(a)
    h.addWidget(b)
    h.addStretch()
    return w


class ShotSettings(QFrame):
    changed = Signal()
    fine_tune = Signal()

    def __init__(self, st, animator=None):
        super().__init__()
        self.st = st
        self.setObjectName("panel")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        lay = QVBoxLayout(self)
        lay.setContentsMargins(12, 12, 12, 12)
        lay.setSpacing(8)
        head = QHBoxLayout()
        head.setSpacing(8)
        t = QLabel("SHOT SETTINGS")
        t.setStyleSheet("font-size: 11px; font-weight: 700; letter-spacing: 1px;")
        s = QLabel("one place, remembered for every shot")
        s.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        head.addWidget(t)
        head.addWidget(s)
        head.addStretch()
        fb = QPushButton("Fine-tune numbers…")
        fb.setProperty("kind", "ghost")
        fb.setFixedHeight(22)
        fb.setStyleSheet("font-size: 11px; padding: 0 8px;")
        fb.clicked.connect(self.fine_tune)
        head.addWidget(fb)
        lay.addLayout(head)

        row = QHBoxLayout()
        row.setSpacing(8)
        r1 = QLabel("Step 1 · Pick a preset")
        r1.setStyleSheet("font-weight: 700;")
        r2 = QLabel("one click sets everything below")
        r2.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        self.pill = QLabel()
        row.addWidget(r1)
        row.addWidget(r2)
        row.addStretch()
        row.addWidget(self.pill)
        lay.addLayout(row)

        pg = QGridLayout()
        pg.setSpacing(6)
        self.preset_tiles: dict[str, PickTile] = {}
        for i, pid in enumerate(contract.PRESET_ORDER):
            name, sub, _v = contract.PRESETS[pid]
            tile = PickTile(pid, name, sub, PRESET_PICS[pid], pic_h=26)
            tile.picked.connect(self._pick_preset)
            self.preset_tiles[pid] = tile
            pg.addWidget(tile, 0, i)
            pg.setColumnStretch(i, 1)
        lay.addLayout(pg)

        tabrow = QHBoxLayout()
        tabrow.setSpacing(4)
        tabrow.setContentsMargins(0, 0, 0, 0)
        s2 = QLabel("Step 2 · Or change any choice")
        s2.setStyleSheet("font-weight: 700; margin-right: 8px;")
        tabrow.addWidget(s2)
        self.tab_buttons: dict[str, TabButton] = {}
        for key, text in TAB_LABELS:
            b = TabButton(text)
            b.clicked.connect(lambda _=False, k=key: self.show_tab(k))
            self.tab_buttons[key] = b
            tabrow.addWidget(b)
        tabrow.addStretch()
        tabwrap = QFrame()
        tabwrap.setFixedHeight(30)
        tabwrap.setObjectName("tabwrap")
        tabwrap.setStyleSheet("QFrame#tabwrap { border: none; border-bottom: 1px solid #36373c; }")
        tabwrap.setLayout(tabrow)
        lay.addWidget(tabwrap)

        self.pages: dict[str, QWidget] = {}
        self.tiles: dict[str, dict[str, PickTile]] = {"template_choice": {}, "pacing_preset": {}, "wipe_shape_choice": {},
                                                      "wipe_move_choice": {}, "movement_choice": {}}
        self.addon_tiles: dict[str, PickTile] = {}
        self._build_pages(lay)
        lay.addStretch(1)
        self.show_tab(self.st.settings_tab if self.st.settings_tab in self.pages else "look", save=False)
        self.refresh()
        if animator is not None:
            for t in self.all_tiles():
                t.attach(animator)

    def all_tiles(self):
        yield from self.preset_tiles.values()
        for tiles in self.tiles.values():
            yield from tiles.values()
        yield from self.addon_tiles.values()

    # ---- building
    def _group(self, v: QVBoxLayout, title, hint, key, rows, cols, specs, tile_kw=None):
        v.addWidget(_title(title, hint))
        g = QGridLayout()
        g.setSpacing(6)
        for i, (val, name, sub) in enumerate(rows):
            tile = PickTile(val, name, sub, specs(val), **(tile_kw or {}))
            tile.picked.connect(lambda val, key=key: self._set(key, val))
            self.tiles[key][val] = tile
            g.addWidget(tile, i // cols, i % cols)
        for c in range(cols):
            g.setColumnStretch(c, 1)
        v.addLayout(g)

    def _build_pages(self, lay: QVBoxLayout):
        look = QWidget()
        v = QVBoxLayout(look)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(8)
        self._group(v, "STYLE", "how the shot is laid out · pick one", "template_choice", TEMPLATES, 4, lambda k: ("tpl", k))
        self._group(v, "SPEED", "how long each wipe takes · pick one", "pacing_preset", SPEEDS, 4, lambda k: ("pace", k))
        v.addStretch(1)
        wipe = QWidget()
        v = QVBoxLayout(wipe)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(8)
        self._group(v, "SHAPE", "what the wipe edge looks like · pick one", "wipe_shape_choice", SHAPES, 5, lambda k: ("randomwipe",))
        self._group(v, "DIRECTION", "the way the wipe moves · pick one", "wipe_move_choice", WAYS, 5, lambda k: ("randomwipe",))
        self._group(v, "MOVEMENT", "the asset moves while it is wiped in · pick one", "movement_choice", MOVES, 5, lambda k: ("randomwipe",))
        self.move_note = QLabel("Grading wipes do not move")
        self.move_note.setStyleSheet("font-size: 11px; color: #f0a62b;")
        v.addWidget(self.move_note)
        v.addStretch(1)
        add = QWidget()
        v = QVBoxLayout(add)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(8)
        v.addWidget(_title("ADD-ONS", "click a tile to switch it on or off"))
        g = QGridLayout()
        g.setSpacing(6)
        for i, (key, name, sub, kind) in enumerate(ADDONS):
            tile = PickTile(key, name, sub, (kind,), pic_h=58, toggle=True, wrap=True)
            tile.picked.connect(self._toggle)
            self.addon_tiles[key] = tile
            g.addWidget(tile, 0, i)
            g.setColumnStretch(i, 1)
        v.addLayout(g)
        note = QLabel("In the order they appear in the video. Whatever is on or off, the full final comp always plays last, untouched.")
        note.setWordWrap(True)
        note.setStyleSheet("font-size: 11px; color: #a0a3ab;")
        v.addWidget(note)
        v.addStretch(1)
        for key, w in (("look", look), ("wipe", wipe), ("addons", add)):
            self.pages[key] = w
            lay.addWidget(w)

    # ---- state
    def show_tab(self, key: str, save: bool = True):
        for k, w in self.pages.items():
            w.setVisible(k == key)
            self.tab_buttons[k].on = k == key
            self.tab_buttons[k].update()
        if save and self.st.settings_tab != key:
            self.st.settings_tab = key
            contract.save(self.st)

    def current_tab(self) -> str:
        return next(k for k, w in self.pages.items() if not w.isHidden())

    def _pick_preset(self, pid: str):
        contract.apply_preset(self.st, pid)
        self._commit()

    def _set(self, key: str, val: str):
        if key == "movement_choice" and self.st.wipe_shape_choice == "grading":
            return
        setattr(self.st, key, val)
        self._commit()

    def _toggle(self, key: str):
        setattr(self.st, key, not getattr(self.st, key))
        self._commit()

    def _commit(self):
        contract.save(self.st)
        self.refresh()
        self.changed.emit()

    def set_settings(self, st):
        self.st = st
        self.refresh()

    def refresh(self):
        st = self.st
        cur = contract.current_preset(st)
        for pid, t in self.preset_tiles.items():
            t.set_state(pid == cur)
        if cur:
            nm = contract.PRESETS[cur][0] + (" (default)" if cur == contract.DEFAULT_PRESET else "")
            self.pill.setText("Preset: " + nm)
            self.pill.setStyleSheet("font-size: 11px; border-radius: 9px; padding: 2px 8px; color: #4fc27a; background: #1f3328;")
        else:
            self.pill.setText("Custom (changed by hand)")
            self.pill.setStyleSheet("font-size: 11px; border-radius: 9px; padding: 2px 8px; color: #f0a62b; background: #3a3324;")
        d0 = DIR_LETTER[st.wipe_move_choice]
        sh_pic = "hard" if st.wipe_shape_choice in ("random", "angled") else st.wipe_shape_choice
        shape_for_dir = sh_pic
        grading = st.wipe_shape_choice == "grading"
        ud = st.wipe_move_choice in ("ttb", "btt")
        for key, tiles in self.tiles.items():
            for val, t in tiles.items():
                spec = t.spec
                if key == "wipe_shape_choice":
                    spec = ("randomwipe",) if val == "random" else ("wipe", val, d0, "none")
                elif key == "wipe_move_choice":
                    spec = ("randomwipe",) if val == "random" else ("wipe", shape_for_dir, DIR_LETTER[val], "none")
                elif key == "movement_choice":
                    spec = ("wipe", "hard", d0, val)
                sub = None
                if key == "wipe_shape_choice" and val == "angled":
                    sub = "Straight for up / down" if ud else "Slanted line"
                t.set_state(getattr(st, key) == val, sub=sub, spec=spec, dimmed=(key == "movement_choice" and grading))
        self.move_note.setVisible(grading)
        for key, t in self.addon_tiles.items():
            t.set_state(bool(getattr(st, key)))
        n = sum(bool(getattr(st, k)) for k, *_ in ADDONS)
        self.tab_buttons["addons"].setText("Add-ons · " + (f"{n} on" if n else "all off"))
        self.tab_buttons["addons"].updateGeometry()
