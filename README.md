# VFX Breakdown Tool

Builds a client-ready VFX breakdown video from three folders: the plate (INPUT), the assets
(ASSETS) and the final comp (OUTPUT). Runs 100% offline on the local machine. No cloud, no AI
service, nothing is uploaded.

Output = plate plays, one 2D wipe per asset, a morph into the final comp, then the final comp
plays in full. The final comp section is copied without re-encoding and verified frame by frame
against the file you supplied.

## Status

Version 0.4: one window holds every choice (presets, wipe shape and direction named by movement, clear
before | after ending, add-ons), a **small preview** that plays your whole video from those choices the moment the tool
opens (drawn from a built-in Bottle shot, never from your files), pictures on every choice that move when you point at
them, a **QUICK PREVIEW** file, no colour change anywhere in a wipe, and an install that needs only Python (FFmpeg is
inside the ZIP). Pictures keep 16:9 on any window size or screen.
Version 0.3: dark theme, thumbnails and file info, status dot, Save project, Show in folder, offline install from the
`wheels` folder, handover ZIP builder.

Phase 1 (done): folders and drop zones, projects/shots/versions, templates A to G, one wipe per
asset, upscale-only fitting, export matching the comp's codec/resolution/fps, untouched final
comp with verification, settings panel, command-line runner.
Also done: each still asset is matched to the plate frame it was made from, and its wipe happens
on exactly that frame (no jump). The breakdown part uses the final comp's time scale, so the joined
file has the right length, and ProRes is written at Apple's standard data rate (no oversized files).
Phase 2 (next): Re-roll button, zoom during wipes, grading wipes
(grain, noise, chromatic aberration). Phase 3: smart asset placement and frame selection.

## Install on a new Windows PC (about 10 minutes, once)

The handover ZIP (`VFX_Breakdown_Tool_v0.4.zip`, built with `python tools/build_handover_zip.py --ffmpeg-dir <folder>`)
holds a beginner guide `README.txt` and the program folder `VFXBreakdownTool` with FFmpeg already in `bin`. The only
thing to install is Python:

1. **Python 3.12**: open https://www.python.org/ftp/python/3.12.10/python-3.12.10-amd64.exe (it downloads at once), open the file, **Install Now**. No tick box is needed.
2. **Unzip** the handover ZIP (right-click, Extract All).
3. **First start**: double-click `run_windows.bat`. It makes a private `.venv`, installs the libraries from the
   `wheels` folder, so **no internet is needed** (Windows, Python 3.12), puts a "VFX Breakdown Tool" icon on the desktop,
   and starts the program. Every error message in the black window says which step to redo.

The `wheels` folder holds numpy, opencv-python-headless, PySide6-Essentials and shiboken6 (the app only needs
QtCore, QtGui and QtWidgets, so the big full PySide6 is not used). To refresh them:
`pip download --only-binary=:all: --platform win_amd64 --python-version 3.12 --implementation cp --abi cp312 -d wheels -r requirements.txt`

Updating later: copy the new `breakdown_tool` folder over the old one. Your `Projects`, `bin` and `settings.json` stay.

For a developer running from source, put `ffmpeg.exe` and `ffprobe.exe` in `bin/` (see `bin/PUT_FFMPEG_HERE.txt`; the
files are not in git). Optional: `build_exe.bat` writes a double-click `.exe` (FFmpeg bundled) that needs no Python.

## How to use

1. **New** (left column, or File > New project): give it a name, then name the first shot (`SH0420`).
   Projects live in the `Projects` folder next to the program (one folder per project, one sub-folder per shot).
2. **+ Add shot** adds more shots. **Save** (or File > Save project, Ctrl+S) saves the project and says "Project saved".
3. Drag files onto the three panels (or use *Add files...*):
   - 1 Plate: the plate.
   - 2 Assets: every asset used in the shot. Stills (PNG with alpha are composited), clips.
   - 3 Final comp: the final comp from Nuke.
   Files are copied into the shot folder. Each file shows a thumbnail and codec, size, fps, length and file size.
   Dropping another version of a file never overwrites; the newest version (`_v###`) is used and a drop-down
   lets you pick another.
4. **Pick a preset** (Clean, Clear change, Showcase, Quick), or change any choice on the three tabs: **Style & speed**,
   **Wipe** (shape, direction, movement), **Add-ons** (comp teaser, difference flash, skip tiny assets, before | after
   ending, label bar). Point at a picture to see it move. Choices are remembered for every shot; changing one by hand
   shows "Custom". The **small preview** plays the whole video from them; click a part of the strip to jump there.
5. **QUICK PREVIEW** writes a small H.264 file (half size) next to the export, named `<comp name>_breakdown_v###_preview.mp4`,
   so you can check the look. It is re-encoded by design and is never the export. **GENERATE** writes the real export to
   the shot's `BREAKDOWN` folder as `<comp name>_breakdown_v###.mov` (auto-versioned) and uses the preview's seed if
   nothing changed since. **Open video** plays it, **Show in folder** opens the folder with the file selected.
6. **Fine-tune numbers** (button or File > Fine-tune numbers) holds the rare numbers: timing, edge line, feather,
   allowed styles, the verification switch, and what to do on a screen too small for the window.
7. No text is drawn into the video, unless you switch on the label bar (off by default). It names the shot and the
   stage in the breakdown part only; the final comp section has none.

Each render is logged in the shot's `history.json` with its preset, choices, template and seed.

## Templates

| Key | Name | What happens after the plate plays |
|-----|------|------------------------------------|
| A | Direct jump | Cut to the asset frame, one wipe per asset, morph to comp |
| B | Replay | Replay from the start to the asset frame, wipes, morph |
| C | Reverse | Rewind (2x) to the asset frame, wipes, morph |
| D | Play, stop, wipe | Stop once per asset, wipe it in, play on |
| E | Split screen | Each wipe parks mid-frame while the shot keeps playing |
| F | Matte flash | The asset's black-and-white matte flashes before it wipes in |
| G | Before / after | Quick flips between plate and comp, then the wipes |

Asset frames: every still asset (PNG, JPG, TIFF...) is compared with every plate frame and wiped
in on the frame it matches best. Assets from different frames get their own stop: the plate plays
on to the next asset's frame. If no frame matches clearly, the Settings rule (middle, start, end,
random) is used and render.log says so. Turn this off in Fine-tune numbers > Styles and output.

Random per shot: template (never the same twice in a row), asset order, wipe style (never
repeated within a shot), direction, angle, feather. All wipes are 2D.

## Command line (for scripts or testing)

```
python -m breakdown_tool.cli <shot folder> [--template C] [--seed 42] [--dry-run]
                             [--preset clean|clear|show|quick] [--set key=value ...] [--preview]
```
The shot folder must contain INPUT, ASSETS and OUTPUT. `--dry-run` prints the plan only. `--preset` starts from a
preset, `--set` changes one choice (repeatable, for testing), `--preview` also writes the quick preview file.

## Quick self-test without your own footage

```
python tools/make_test_shot.py test_shot
python -m breakdown_tool.cli test_shot
```
Expect "Final comp section verified: identical to the original" and a file in `test_shot/BREAKDOWN`.

## Rules the code enforces

- Final comp: joined with `ffmpeg -c copy`, never decoded or re-encoded, then hash-verified.
- Export codec, resolution and frame rate: taken from the final comp (ProRes, H.264, HEVC,
  DNxHD are matched; anything else falls back to ProRes HQ with a warning).
- Assets smaller than the frame are upscaled (Lanczos) to cover it; larger ones are shown at
  100% and centre-cropped. Nothing is ever downscaled.
- No text or captions are drawn into the video.
- Plate and comp must share resolution and frame rate; the tool refuses otherwise.
- Audio is not carried into the breakdown (frames are what the brief protects).

## Files

- `breakdown_tool/media.py`       FFmpeg reading, encoding, lossless concat, frame hashes
- `breakdown_tool/project.py`     folder scanning and validation of one shot
- `breakdown_tool/projects.py`    projects, shots, versions, render history
- `breakdown_tool/compositor.py`  upscale-only fitting, layering, wipe masks, mattes
- `breakdown_tool/templates.py`   templates A to G and the random variations
- `breakdown_tool/render.py`      runs a plan, writes the file, attaches and verifies the comp
- `breakdown_tool/settings.py`    the settings dataclass and settings.json
- `breakdown_tool/presets.py`     the four presets
- `breakdown_tool/preview_file.py` the QUICK PREVIEW file
- `breakdown_tool/app.py`         shared window parts and start-up
- `breakdown_tool/ui/`            the main window: tiles, pictures, the small preview, the Bottle stand-in
- `breakdown_tool/fonts/`         Inter, shipped inside (licence included)
- `breakdown_tool/cli.py`         command-line runner
- `VFXBreakdownTool.py`           entry point (the .exe is built from it)
- `run_windows.bat`               Windows launcher (venv, offline install from `wheels/`, start)
- `wheels/`                       Windows (Python 3.12) libraries for the offline install
- `bin/`                          `ffmpeg.exe` and `ffprobe.exe` (inside the ZIP; not in git)
- `tools/build_handover_zip.py`   builds `dist/VFX_Breakdown_Tool_v0.4.zip`
- `tools/check_window.py`, `tools/check_cp3.py`  window checks (offscreen)
- `test_presets.bat`, `test_direction.bat`  drop a shot folder on them for a set of quick previews
- `docs/screenshots/`             window screenshots from the offscreen proof run

## v0.5 additions

- **App icon.** The amber split-frame icon is used for the window, the taskbar and the desktop shortcut. `run_windows.bat` makes the shortcut on first start and gives an existing shortcut the icon again on every start. Offline.
- **About.** Settings menu -> About VFX Breakdown Tool opens its own window and shows the icon, the version, what is new in each release and the developer card. Links open in your browser and mail app; the app itself fetches nothing.
- **Drag to reorder assets.** Drag an asset row in the assets panel to change the order they are revealed in (the list order is the video order). Remembered for each shot. "A–Z order" puts it back. The new order is kept in the open project and written by Save project (or when you go back to the Projects page).
- **`check_ffmpeg.bat`.** Double-click it (about 30 seconds, no files needed). It writes `ffmpeg_check.txt` next to it; send that file to the Desk.
- **Settings menu.** Next to File: Fine-tune numbers, the small-screen choice, and About.
- **Closing.** If something is not saved (an asset order change) or a render is running, closing asks Save / Don't save / Cancel.
