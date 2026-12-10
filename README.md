# VFX Breakdown Tool

Builds a client-ready VFX breakdown video from three folders: the plate (INPUT), the assets
(ASSETS) and the final comp (OUTPUT). Runs 100% offline on the local machine. No cloud, no AI
service, nothing is uploaded.

Output = plate plays, one 2D wipe per asset, a morph into the final comp, then the final comp
plays in full. The final comp section is copied without re-encoding and verified frame by frame
against the file you supplied.

## Status

Version 0.3: redesigned window (dark theme, thumbnails and file info on every file, status dot, Save project,
Show in folder), offline install from the `wheels` folder, handover ZIP builder.

Phase 1 (done): folders and drop zones, projects/shots/versions, templates A to G, one wipe per
asset, upscale-only fitting, export matching the comp's codec/resolution/fps, untouched final
comp with verification, settings panel, command-line runner.
Also done: each still asset is matched to the plate frame it was made from, and its wipe happens
on exactly that frame (no jump). The breakdown part uses the final comp's time scale, so the joined
file has the right length, and ProRes is written at Apple's standard data rate (no oversized files).
Phase 2 (next): Re-roll button, template lock in the window, zoom during wipes, grading wipes
(grain, noise, chromatic aberration). Phase 3: smart asset placement and frame selection.

## Install on a new Windows PC (step by step, about 15 minutes)

The handover ZIP (`VFX_Breakdown_Tool_v0.3.zip`, built with `python tools/build_handover_zip.py`) holds a
beginner guide `README.txt` and the program folder `VFXBreakdownTool`. The same steps in short:

1. **Python 3.12**: https://www.python.org/downloads/windows/ , tick **"Add python.exe to PATH"** on the first screen.
2. **Unzip** the handover ZIP to a simple folder such as `D:\VFX`.
3. **FFmpeg**: download https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip and copy `ffmpeg.exe` and
   `ffprobe.exe` into `VFXBreakdownTool\bin` (the note `bin\PUT_FFMPEG_HERE.txt` says the same).
4. **First start**: double-click `run_windows.bat`. It makes a private `.venv` and installs the libraries from the
   `wheels` folder, so **no internet is needed** (Windows, Python 3.12). Online install is only the fallback if those
   files do not fit. It then checks that the libraries import and starts the program. Every error message in the
   black window says which step to redo.

The `wheels` folder holds numpy, opencv-python-headless, PySide6-Essentials and shiboken6 (the app only needs
QtCore, QtGui and QtWidgets, so the big full PySide6 is not used). To refresh them:
`pip download --only-binary=:all: --platform win_amd64 --python-version 3.12 --implementation cp --abi cp312 -d wheels -r requirements.txt`

Updating later: copy the new `breakdown_tool` folder over the old one. Your `Projects`, `bin` and `settings.json` stay.

Optional: `build_exe.bat` writes a double-click `.exe` (FFmpeg bundled) that needs no Python.

## How to use

1. **New** (left column, or File > New project): give it a name, then name the first shot (`SH0420`).
   Projects live in the `Projects` folder next to the program (one folder per project, one sub-folder per shot).
2. **+ Add shot** adds more shots. **Save** (or File > Save project, Ctrl+S) saves the project and says "Project saved".
3. Drag files onto the three cards (or use *Add files...*):
   - 1 INPUT: the plate.
   - 2 ASSETS: every asset used in the shot. Stills (PNG with alpha are composited), clips.
   - 3 OUTPUT: the final comp from Nuke.
   Files are copied into the shot folder. Each file shows a thumbnail and codec, size, fps, length and file size.
   Dropping another version of a file never overwrites; the newest version (`_v###`) is used and a drop-down
   lets you pick another.
4. The status dot tells the state: grey = not ready (the line says what is missing), green = ready or done,
   amber = rendering, red = failed.
5. Press **GENERATE**. The **Breakdown options** window opens: pick the breakdown style (or Random),
   the wipe type (or a random mix), direction, edge line, wipe timing and automatic asset-frame
   matching, then press GENERATE in that window. Your choices are remembered. The breakdown is written to the
   shot's `BREAKDOWN` folder as `<comp name>_breakdown_v001.mov` (auto-versioned). **Open video** plays it and
   **Show in folder** opens the folder with the file selected.
6. **Settings** (button or File > Settings) changes pacing, edge line width/colour/brightness, wipe direction, angles,
   feather, which wipe styles and templates are allowed, and the verification switch.

Each render is logged in the shot's `history.json` with its template and seed.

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
random) is used and render.log says so. Turn this off in Settings > Templates.

Random per shot: template (never the same twice in a row), asset order, wipe style (never
repeated within a shot), direction, angle, feather. All wipes are 2D.

## Command line (for scripts or testing)

```
python -m breakdown_tool.cli <shot folder> [--template C] [--seed 42] [--dry-run]
```
The shot folder must contain INPUT, ASSETS and OUTPUT. `--dry-run` prints the plan only.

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
- `breakdown_tool/app.py`         the PySide6 window
- `breakdown_tool/cli.py`         command-line runner
- `VFXBreakdownTool.py`           entry point (the .exe is built from it)
- `run_windows.bat`               Windows launcher (venv, offline install from `wheels/`, start)
- `wheels/`                       Windows (Python 3.12) libraries for the offline install
- `bin/`                          put `ffmpeg.exe` and `ffprobe.exe` here
- `tools/build_handover_zip.py`   builds `dist/VFX_Breakdown_Tool_v0.3.zip`
- `docs/screenshots/`             window screenshots from the offscreen proof run
