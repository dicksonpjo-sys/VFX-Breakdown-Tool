"""About page of the Settings panel (card 4.10): icon, version, What's new, developer card. Offline: it only opens links."""
from __future__ import annotations

import json
import time
from html import escape

from PySide6.QtCore import Qt, QUrl
from PySide6.QtGui import QDesktopServices, QPixmap
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QPushButton, QScrollArea, QVBoxLayout, QWidget

from .. import __version__, appicon

MUTED = "font-size: 11px; color: #a0a3ab;"


def load_json(name: str, default):
    try:
        return json.loads((appicon.assets_dir() / name).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return default


def releases() -> list[dict]:
    """Newest version first, as written in releases.json."""
    return load_json("releases.json", [])


def developer() -> dict:
    return load_json("developer.json", {})


def _open(link: str):
    QDesktopServices.openUrl(QUrl(link))      # the system browser / mail app; the app itself fetches nothing


def _label(text: str, style: str = "", wrap: bool = True) -> QLabel:
    lab = QLabel(text)
    lab.setWordWrap(wrap)
    lab.setTextFormat(Qt.TextFormat.RichText)
    lab.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
    lab.setOpenExternalLinks(False)
    lab.linkActivated.connect(_open)
    if style:
        lab.setStyleSheet(style)
    return lab


def _fold_row(older: list, n: int) -> QPushButton:
    """One full-width ghost button, 30 px high, text left: '▸ Older updates (n)'. Starts closed; click opens / closes."""
    b = QPushButton(f"▸ Older updates ({n})")
    b.setProperty("kind", "ghost")
    b.setFixedHeight(30)
    b.setStyleSheet("text-align: left; padding: 0 10px;")
    b.setCursor(Qt.CursorShape.PointingHandCursor)

    state = {"open": False}

    def toggle():
        show = state["open"] = not state["open"]
        for lab in older:
            lab.setVisible(show)
        b.setText(f"{'▾' if show else '▸'} Older updates ({n})")
    b.clicked.connect(toggle)
    return b


def build_about_page(rels: list | None = None) -> QWidget:
    """`rels` is for tests (a made-up release list); the app reads assets/releases.json."""
    page = QWidget()
    v = QVBoxLayout(page)
    v.setContentsMargins(0, 0, 0, 0)
    inner = QWidget()
    inner.setObjectName("scrollInner")
    col = QVBoxLayout(inner)
    col.setContentsMargins(4, 4, 8, 4)
    col.setSpacing(8)

    head = QHBoxLayout()
    icon = QLabel()
    pm = QPixmap(str(appicon.assets_dir() / "app_icon.png"))
    if not pm.isNull():
        icon.setPixmap(pm.scaled(56, 56, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
    icon.setFixedSize(60, 60)
    head.addWidget(icon)
    names = QVBoxLayout()
    names.setSpacing(2)
    title = QLabel("VFX Breakdown Tool")
    title.setStyleSheet("font-size: 16px; font-weight: 700;")
    names.addWidget(title)
    names.addWidget(_label("Turns a plate, assets and final comp into a client-ready VFX breakdown video.", MUTED))
    page.version_label = QLabel(f"v{__version__}")
    page.version_label.setStyleSheet("font-weight: 700; color: #f0a62b;")
    names.addWidget(page.version_label)
    head.addLayout(names, 1)
    col.addLayout(head)

    col.addWidget(QLabel("WHAT'S NEW"))
    col.itemAt(col.count() - 1).widget().setStyleSheet("font-size: 11px; font-weight: 700; letter-spacing: 1px;")
    page.release_labels = []
    rels = page.release_data = releases() if rels is None else rels
    NEWEST = 3                                            # the newest updates stay open; older ones fold into one row
    older: list[QLabel] = []
    for i, rel in enumerate(rels):
        lines = "".join(f"<li>{escape(n)}</li>" for n in rel.get("notes", []))
        lab = _label(f"<b>v{escape(str(rel.get('version', '')))}</b> <span style='color:#a0a3ab'>{escape(rel.get('date', ''))}</span>"
                     f"<ul style='margin-top:2px; margin-left:-24px'>{lines}</ul>")
        page.release_labels.append(lab)
        if i == NEWEST:                                   # the fold row goes right before the first older entry
            page.fold_button = _fold_row(older, len(rels) - NEWEST)
            col.addWidget(page.fold_button)
        if i >= NEWEST:
            lab.setVisible(False)
            older.append(lab)
        col.addWidget(lab)

    dev = developer()
    card = QFrame()
    card.setObjectName("devCard")
    card.setStyleSheet("QFrame#devCard { border: 1px solid #36373c; border-radius: 8px; }")
    cl = QVBoxLayout(card)
    cl.setContentsMargins(12, 10, 12, 10)
    cl.setSpacing(4)
    page.dev_name = QLabel(dev.get("name", ""))
    page.dev_name.setStyleSheet("font-size: 14px; font-weight: 700;")
    cl.addWidget(page.dev_name)
    cl.addWidget(_label(escape(dev.get("role", "")), MUTED))
    cl.addWidget(_label(f"<i>{escape(dev.get('headline', ''))}</i>"))
    cl.addWidget(_label(escape(dev.get("bio", ""))))
    if dev.get("instagram_url"):
        cl.addWidget(_label(f"Instagram: <a href='{escape(dev['instagram_url'])}'>{escape(dev.get('instagram_handle', ''))}</a>"))
    if dev.get("email"):
        cl.addWidget(_label(f"Email: <a href='mailto:{escape(dev['email'])}'>{escape(dev['email'])}</a>"))
    col.addWidget(card)
    col.addWidget(_label(f"© {time.strftime('%Y')} {escape(dev.get('name', ''))}", MUTED))
    col.addStretch(1)

    sc = QScrollArea()
    sc.setWidgetResizable(True)
    sc.setFrameShape(QFrame.Shape.NoFrame)
    sc.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
    sc.setWidget(inner)
    v.addWidget(sc)
    return page
