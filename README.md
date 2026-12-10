# VFX Breakdown Tool

Builds a client-ready VFX breakdown video from three folders: the plate (INPUT), the assets
(ASSETS) and the final comp (OUTPUT). Runs 100% offline on the local machine. No cloud, no AI
service, nothing is uploaded.

Output = plate plays, one 2D wipe per asset, a morph into the final comp, then the final comp
plays in full. The final comp section is copied without re-encoding and verified frame by frame
against the file you supplied.

## Status

Phase 1 (done): folders and drop zones, projects/shots/versions, templates A to G, one wipe per
asset, upscale-only fitting, export matching the comp's codec/resolution/fps, untouched final
comp with verification, settings panel, command-line runner.
Phase 2 (next): Re-roll button, template lock in the window, zoom during wipes, grading wipes
(grain, noise, chromatic aberration). Phase 3: smart asset placement and frame selection.

## Install on Windows (one time)

1. Install Python 3.10 or newer from python.org. Tick **Add Python to PATH** in the installer.
2. Download FFmpeg (gyan.dev "release essentials" zip). Copy `ffmpeg.exe` and `ffprobe.exe`
   from its `bin` folder into this project's `bin` folder (create `bin` next to `run_windows.bat`).
3. Double-click `run_windows.bat`. The first run installs the libraries (a few minutes), then
   the window opens. Later runs open straight away.

To get a true double-click `.exe` that needs no Python on the target machine, double-click
`build_exe.bat` once (after steps 1 and 2). It writes `dist\VFXBreakdownTool\VFXBreakdownTool.exe`
with FFmpeg bundled. Copy that whole folder anywhere; it runs by double-click.

## How to use

1. **File > New project**: give it a name. Projects live in the `Projects` folder next to the
   program (one folder per project, one sub-folder per shot).
2. **Add shot**: give it a name like `SH0420`.
3. Drag files onto the three cards (or use *Add files...*):
   - INPUT: the plate.
   - ASSETS: every asset used in the shot. Stills (PNG with alpha are composited), clips.
   - OUTPUT: the final comp from Nuke.
   Files are copied into the shot folder. Dropping another version of a file never overwrites;
   the newest version (`_v###`) is used and a drop-down lets you pick another.
4. Press **GENERATE**. The breakdown is written to the shot's `BREAKDOWN` folder as
   `<comp name>_breakdown_v001.mov` (auto-versioned). **Open video** plays it.
5. **File > Settings** changes pacing, edge line width/colour/brightness, wipe direction, angles,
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
