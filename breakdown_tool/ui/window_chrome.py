"""The main window's top bar, footer and menu."""
from __future__ import annotations


from typing import Optional

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QMessageBox, QPushButton

from .. import __version__



class ChromeMixin:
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
        self.back_btn = QPushButton("‹ Projects")
        self.back_btn.setProperty("kind", "ghost")
        self.back_btn.setFixedHeight(24)
        self.back_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.back_btn.clicked.connect(self.show_projects)
        tl.addWidget(self.back_btn)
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

