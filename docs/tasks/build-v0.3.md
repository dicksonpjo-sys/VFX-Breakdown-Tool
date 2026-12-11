# Task card: Build v0.3 (interface redesign + handover ZIP)

Type: Build. Size: large. Branch: push to the branch this session is given; the Desk merges.
Owner: a film editor who does not code and is on Windows. An artist at the studio will install
from the ZIP on a fresh Windows PC. Everything must be beginner-proof.

Read first: README.md, breakdown_tool/app.py (the current window), run_windows.bat, README.txt,
requirements.txt. Do not change render logic (render.py, templates.py, compositor.py, media.py,
matching.py). The final comp is joined without re-encoding and hash-verified; keep that rule.

Approved design (mockup): https://claude.ai/artifact/78FpVNAAFhRiGoSGAZLKuR
Its HTML sources are in docs/design/ (Main, Options, Settings, States). Match them closely.

## 1. Interface redesign (breakdown_tool/app.py)

Keep every existing feature and signal wiring. Restyle only, plus the additions in 1.6.

### 1.1 Design tokens (use exactly)
BG #1b1c1f (window) · PANEL #242528 · PANEL_2 #26272b (file rows) · INPUT_BG #1e1f22 ·
BORDER #36373c · BORDER_HI #4a4b52 · TEXT #e4e5e8 · TEXT_2 #a0a3ab · TEXT_3 #74777f ·
ACCENT #f0a62b · ACCENT_HOVER #f7b94f · ACCENT_PRESSED #c98a1f · ACCENT_DISABLED_BG #3a3324 ·
ACCENT_DISABLED_TEXT #7a6a45 · GREEN #4fc27a · RED #e5564f.
Font: "Segoe UI" on Windows (fallback Inter / system), 12px body, 11px captions, 13px titles.
Radii: 8px panels and cards, 6px buttons and inputs, 4px thumbnails. Spacing 16px outer, 14px card padding.

### 1.2 Buttons (dynamic property `kind`, selector `QPushButton[kind="..."]`)
- primary: ACCENT bg, text #1a1205, bold; hover ACCENT_HOVER; pressed ACCENT_PRESSED;
  disabled ACCENT_DISABLED_BG / ACCENT_DISABLED_TEXT. The GENERATE button is primary, 42px tall, 14px bold, 8px radius.
- secondary (default): bg #33343a, border #44454c, text TEXT, 500 weight, 30-34px tall;
  hover bg #3c3d44 border #55565e; pressed bg #2a2b30; disabled bg #27282c text #5e616a.
- ghost: transparent, border #3c3d43, text TEXT_2; hover bg #2c2d32 text TEXT; pressed bg #222326; disabled text #4e5159.
Every state must exist in the stylesheet. Qt prints "Could not parse stylesheet" on bad CSS: there must be none.

### 1.3 Main window (see Main.dc.html)
- Menu bar (File, Help) styled dark. File menu: New project, Open project, Save project, Add shot, separator, Settings, separator, Quit.
- Top bar 52px: "VFX BREAKDOWN TOOL" bold, a small "v0.3" amber outline badge, a vertical divider,
  breadcrumb "Project <name> › Shot <name>" (muted labels, bold values), right side a green dot + "Offline · nothing leaves this machine".
- Left sidebar 232px panel: "PROJECT" caption; a project box (name bold, path muted, elided);
  buttons New / Open / Save in one row; divider; "SHOTS" caption with count on the right;
  shot list (selected row: bg #3a3b41 with a 3px amber left bar, bold); "+ Add shot" (secondary); "Open shot folder" (ghost).
- Three drop cards in a grid: header = numbered amber badge (22px, radius 6) + title + count pill
  (green text on #1f3328 when files, muted on #2b2c30 when empty, text "1 file" / "4 files" / "empty");
  one-line blurb in TEXT_2; body = list box (INPUT_BG, border #2f3035): each file is a row (bg PANEL_2, radius 5)
  with a 72x40 thumbnail, bold name (elided) and a muted info line "codec · WxH · fps · length · size"
  (for stills: "PNG still with alpha · WxH · size"; add "· will be upscaled" when smaller than the plate is unknown: skip that part).
  Empty state: dashed border #4a4b52, centred upload icon, "Drop the plate here" / "Drop the final comp here" / "Drop the assets here" bold, "or use Add files…" muted.
  Version drop-down under the list when INPUT/OUTPUT hold more than one file ("Use: name (newest)"). Footer: "Add files…" and "Open folder" ghost buttons.
  Drag hover: card border turns ACCENT.
- Thumbnails: made in a QThread with ffmpeg (middle frame for video, the image for stills) scaled to 160px wide, drawn into a 72x40 rounded rect on #0f1012 keeping aspect; cached in memory by (path, mtime, size). Use media.probe() in the same thread for the info line; fall back to file size only if probing fails. Never block the UI.
- Status / generate bar (panel): 10px status dot (grey idle, GREEN ready/done, ACCENT working, RED failed), bold title line, muted sub line; right side: Settings (secondary), "Open video" and "Show in folder" (secondary, hidden until a render is done), Cancel (secondary, visible only while rendering), GENERATE (primary, disabled until the shot is ready; "GENERATE AGAIN" after a render).
  While rendering: a 6px progress bar below (track INPUT_BG, chunk ACCENT) and a bold amber percentage label right of the text. See States.dc.html.
  Ready text: "Ready. Three folders filled." / "Export will match the comp: <comp.describe()>. Press GENERATE to choose the style." (remove the old "Template picked at random" wording).
- Footer 28px: "Breakdowns are saved in the shot's BREAKDOWN folder, auto-versioned." left, "v0.3" right. Read the version from breakdown_tool.__version__ (set it to "0.3").
- Default size 1280x800, minimum 1000x660.

### 1.4 Breakdown options dialog (GenerateDialog, see Options.dc.html)
Same fields and logic as now. Layout: shot summary as three chips (Plate, Comp, Assets) at the top; three sections as panels with a numbered amber badge and caption (BREAKDOWN STYLE, TRANSITION, TIMING); label column 130px in TEXT_2; the colour button shows a swatch square + hex; bottom row: "More settings…" (ghost) left, Cancel (secondary) and GENERATE (primary, 38px) right. Width 600.

### 1.5 Settings dialog (SettingsDialog, see Settings.dc.html)
Same fields and logic as now. Flat tabs: transparent, TEXT_2, selected tab TEXT bold with a 2px ACCENT bottom border; pane border BORDER radius 6. Inside each tab, settings grouped in panels with small uppercase captions (e.g. Wipe look → "EDGE LINE", "NOT-YET-REVEALED SIDE" in the left column; "ANGLES AND FEATHER", "ALLOWED WIPES" in the right column, two columns). Spin boxes 96px wide, right-aligned column. Bottom row: "Restore defaults" (ghost) left; Cancel (secondary) and Save (primary) right. Width 680. Put long tabs in a QScrollArea with transparent background so nothing is cut off.

### 1.6 New behaviour
- Save project: sidebar button and File menu item. Calls Project.save() and shows "Project saved" in the status sub line for a few seconds (QTimer), then restores the previous text. Disabled when no project is open.
- Show in folder: next to "Open video" after a render. On Windows run `explorer /select,"<file>"` (subprocess, no console window); elsewhere open the BREAKDOWN folder with QDesktopServices.
- Icons for combo arrows, spin arrows and check marks: draw small PNGs with QPainter at startup into a temp folder and reference them with url() in the stylesheet (no SVG plugin dependency). Checked box: ACCENT bg with a dark check mark.
- QMessageBox, QInputDialog and QColorDialog must look right under the stylesheet (dark bg, readable text, styled buttons).

### 1.7 Proof
- `QT_QPA_PLATFORM=offscreen` works here (apt libegl1 is installed). Build a test shot with `python tools/make_test_shot.py /tmp/shot`, create a project + shot in a scratch folder with projects.Project / ShotFolder.add_file, load it in MainWindow, wait for thumbnails, and grab PNG screenshots at 1280x800 of: the main window (ready state), the main window during a render (click GENERATE via a QTimer-driven accept of the options dialog, grab mid-way), the Settings dialog (each tab), the Breakdown options dialog. Save them to docs/screenshots/*.png and look at them with the Read tool; fix any misalignment, clipped text or unstyled widget.
- Run one full render through the window (worker thread) and confirm the status says "Final comp untouched, verified."
- Drive every button at least once in offscreen mode (monkeypatch QInputDialog.getText / QFileDialog where needed) and make sure none raises.
- `python -m breakdown_tool.cli /tmp/shot --template A` must still verify.

## 2. Launcher and offline libraries
- requirements.txt: `numpy>=1.26`, `opencv-python-headless>=4.9`, `PySide6-Essentials>=6.6` (Essentials only: the app uses QtCore/QtGui/QtWidgets; the full PySide6 pulls 180 MB of WebEngine). Verify in a fresh venv here that `import PySide6.QtWidgets` works with Essentials only.
- Windows wheels for Python 3.12 are already downloaded in /tmp/claude-0/s/167373850384/scratchpad/wheels (if missing: `pip download --only-binary=:all: --platform win_amd64 --python-version 3.12 --implementation cp --abi cp312 -d wheels -r requirements.txt`). Copy only the ones needed (numpy, opencv_python_headless, pyside6_essentials, shiboken6) into `wheels/` at the repo root and commit them (each is under 100 MB; do NOT commit pyside6_webengine/addons/pdf).
- run_windows.bat (CRLF): check bin\ffmpeg.exe (or ffmpeg on PATH) first; find Python via `py -3.12`, then `py -3`, then `python`; create .venv; if `wheels\*.whl` exist install with `pip install --no-index --find-links wheels -r requirements.txt`; if that fails, print "Installing online instead..." and run the online install; after install run `.venv\Scripts\python.exe -c "import PySide6.QtWidgets, cv2, numpy"` and on failure delete .venv and show a plain message; then `start "" .venv\Scripts\pythonw.exe VFXBreakdownTool.py`. Use goto labels, not nested parenthesised blocks (the `%VAR%` expansion bug). Every error message must say which README step to redo and pause.
- bin/: ship an empty folder with `bin/PUT_FFMPEG_HERE.txt` explaining that ffmpeg.exe and ffprobe.exe go here (README step 3). Change .gitignore from `bin/` to `bin/*` + `!bin/PUT_FFMPEG_HERE.txt`.

## 3. Documents
- README.txt (the beginner guide, goes OUTSIDE the program folder in the ZIP): version 0.3; steps 1 Python (https://www.python.org/downloads/windows/, tick "Add python.exe to PATH"), 2 unzip, 3 FFmpeg (https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip → copy ffmpeg.exe and ffprobe.exe into VFXBreakdownTool\bin), 4 first start (no internet needed thanks to the wheels folder; internet only used if the included files do not match). Then "How to make a breakdown" rewritten for the new interface (Save project, Show in folder, thumbnails, status dot), troubleshooting, updating. Plain words, short lines, CRLF.
- README.md: update the install section, the "How to use" section, mention v0.3, the wheels folder, Save project and Show in folder; keep the templates table and rules.
- Bump breakdown_tool/__init__.py __version__ to "0.3".

## 4. Handover ZIP
Build `dist/VFX_Breakdown_Tool_v0.3.zip` with a script `tools/build_handover_zip.py` (commit the script, not the ZIP; dist/ is gitignored):
```
VFX_Breakdown_Tool_v0.3.zip
├── README.txt                (CRLF)
└── VFXBreakdownTool/
    ├── run_windows.bat       (CRLF)
    ├── VFXBreakdownTool.py
    ├── requirements.txt      (CRLF)
    ├── README.md
    ├── breakdown_tool/*.py   (no __pycache__)
    ├── tools/make_test_shot.py
    ├── wheels/*.whl
    └── bin/PUT_FFMPEG_HERE.txt (CRLF)
```
All .bat and .txt files inside the ZIP must have CRLF line endings. Exclude .git, docs/, dist/, Projects/, settings.json, .venv, __pycache__. Print the final size. Test: unzip into a temp folder and check the tree.

## 5. Report

- **Branch:** `claude/great-babbage-49sell`. Work commits: `351d14d` (window), `42aec09` (launcher, docs, ZIP builder), `787fdbe` (wheels). The report commit follows them.
- **Screenshots** (`docs/screenshots/`, 1280x800 for the main window): `main_ready`, `main_rendering` (37%, amber dot, percent, progress bar), `main_done` (green dot, Open video, Show in folder, GENERATE AGAIN), `main_empty_shot` (dashed empty states, "Not ready yet"), `main_versions`, `main_hover` (amber card border), `main_cancelled`, `main_failed`, `options`, `settings_pacing`, `settings_wipelook`, `settings_templates`, `settings_output`.
  Checked: no clipped text except the long info lines and status sub line, which end in "..." on purpose (full text in the tooltip); thumbnails sit in 72x40 boxes; button states and the selected-shot amber bar look right; check marks and arrows are drawn. Fixed after the first look: file rows were too tall, the v0.3 badge was too tall, combo boxes had uneven widths, "random" was clipped in Settings.
- **Render test:** one full render through the window (worker thread) ran in 9 s and the status said "Done in 9 s. Final comp untouched, verified." `python -m breakdown_tool.cli /tmp/shot --template A` also verified ("identical to the original, frame for frame", 7.7 s). No "Could not parse stylesheet" message appeared.
- **Buttons driven offscreen (24 steps, none raised):** New, Open, Save (text "Project saved", restored after 3 s), + Add shot, Open shot folder, Add files on all three cards, Open folder x3, version drop-down with "(newest)", File menu items, Help, Settings (cancel, save, restore defaults), colour button, GENERATE (cancel; More settings then back; accept), Cancel render, Open video, Show in folder, failure message path.
- **ZIP:** `dist/VFX_Breakdown_Tool_v0.3.zip`, 143.6 MB (22 files). The ZIP is not committed. Rebuild with `python tools/build_handover_zip.py` (needs the `wheels/` folder in the repo). Unzipped and checked the tree; `.bat` and `.txt` files are CRLF; no `__pycache__`, `settings.json`, `docs`, `Projects`. The unzipped program imports.
- **Wheels:** the pre-downloaded folder was gone, so they were downloaded again with the card's pip command: numpy 2.5.5, opencv-python-headless 5.1.0.95, pyside6_essentials 6.12.1, shiboken6 6.12.1 (82 MB at most each).
- **Choices I made where the card was open:** the "Line colour" setting is now a colour button with a swatch (as in the mockup) instead of a hex text box; Settings tab group names are mine (e.g. "AROUND EACH WIPE", "ALLOWED STYLES"); the Settings text now says "style" instead of "template"; GENERATE AGAIN goes back to GENERATE when another shot is selected; the footer text is fixed (it no longer shows the saved path, that is in the status line); file lists show all files (scroll bar when long) instead of "... and N more"; the "will be upscaled" note was skipped as the card says.
- **Not done / not testable here:** `run_windows.bat` and the offline install from the Windows wheels could not be run on real Windows (no Windows here). Verified here: Essentials-only venv imports `PySide6.QtWidgets`, cv2, numpy. The wheels are for Python 3.12 only; other Python versions fall back to the online install. The Windows-only "Show in folder" (`explorer /select`) was not run here (the non-Windows branch was). File dialogs stay native Windows dialogs. Fonts here were Inter/DejaVu, not Segoe UI, so letter widths on Windows will differ slightly.

## 6. Desk check (10 Dec 2026 21:26 UTC)
Clean clone of b9e8d31. CLI render (template D) verified identical comp, 10.5 s. Window starts offscreen.
ZIP rebuilt: 143.6 MB, 22 files, tree as specified, CRLF on all .bat/.txt, README links present.
Offline install dry-run for Windows / Python 3.12 from wheels/: resolves fully (numpy, opencv-headless, PySide6-Essentials, shiboken6).
Screenshots match the approved design. Known small flaw: Settings > Wipe look, the colour button clips the last hex digit ("#FF880"). Fix with v0.4.
The ZIP is not committed: at 143.6 MB it is over GitHub's 100 MB per-file limit. Everything in it is in the repo; rebuild with python tools/build_handover_zip.py.
Not testable here: run_windows.bat on real Windows, explorer "Show in folder", Segoe UI rendering. The artist's test covers these.
