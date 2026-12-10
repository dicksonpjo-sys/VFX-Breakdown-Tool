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
Also done: each still asset is matched to the plate frame it was made from, and its wipe happens
on exactly that frame (no jump). The breakdown part uses the final comp's time scale, so the joined
file has the right length, and ProRes is written at Apple's standard data rate (no oversized files).
Phase 2 (next): Re-roll button, template lock in the window, zoom during wipes, grading wipes
(grain, noise, chromatic aberration). Phase 3: smart asset placement and frame selection.

## Install on a new Windows PC (step by step, about 15 minutes)

### 1. Install Python
1. Open https://www.python.org/downloads/windows/ and download the latest **Python 3.12** "Windows installer (64-bit)".
2. Run it. On the FIRST screen tick **"Add python.exe to PATH"**, then click **Install Now**.
3. When it says Setup was successful, close it.

### 2. Get the tool
1. Download the ZIP: https://github.com/dicksonpjo-sys/VFX-Breakdown-Tool/archive/refs/heads/claude/great-babbage-49sell.zip
   (if a GitHub page opens instead, click the green **Code** button and choose **Download ZIP**).
2. In Downloads, right-click `VFX-Breakdown-Tool-claude-great-babbage-49sell.zip` > **Extract All...** and extract to
   `D:\01 VFX STUDIO CONSOLE` (or any folder you like).
3. Rename the extracted folder `VFX-Breakdown-Tool-claude-great-babbage-49sell` to `VFXBreakdownTool`.
4. Open it. You must see `run_windows.bat`, `README.md`, a `breakdown_tool` folder and a `tools` folder directly inside.
   If you see one more folder with the long name instead, open it and move everything up one level.

### 3. Add FFmpeg
1. Download https://www.gyan.dev/ffmpeg/builds/ffmpeg-release-essentials.zip
2. Extract it anywhere and open its `bin` folder.
3. Inside `VFXBreakdownTool` create a new folder called `bin`.
4. Copy `ffmpeg.exe` and `ffprobe.exe` into `VFXBreakdownTool\bin`.

### 4. First start
1. Double-click `run_windows.bat`. A black window appears and installs the libraries. This takes 2 to 5 minutes the first time.
2. The VFX Breakdown Tool window opens. From now on the first start is instant.

If the window does not open, run `run_windows.bat` again and read the message in the black window. The two usual causes are
"Python was not found" (step 1, the PATH tick box) and "ffmpeg was not found" (step 3).

### 5. Check it works
1. **File > New project**, type a name, OK. Then **Add shot**, type a name such as `SH010`, OK.
2. Drop the plate on the **INPUT** card, one or more assets on **ASSETS**, the final comp on **OUTPUT**.
3. Press **GENERATE**. The bar fills; the status then reads "Done in ... s. Final comp untouched, verified."
4. Press **Open video**. You should see: plate, a wipe per asset with a bright edge, a soft morph into the comp, then the full comp.

### Updating later
Download the ZIP again and copy its `breakdown_tool` folder over the one in `VFXBreakdownTool`, replacing files.
Your `Projects`, `bin` and `settings.json` are not touched.

### Optional: a double-click .exe that needs no Python
After steps 1 to 3, double-click `build_exe.bat` once. It writes `dist\VFXBreakdownTool\VFXBreakdownTool.exe` with FFmpeg bundled.
Copy that whole `dist\VFXBreakdownTool` folder to any Windows PC; no installation is needed there.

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
4. Press **GENERATE**. The **Breakdown options** window opens: pick the breakdown style (or Random),
   the wipe type (or a random mix), direction, edge line, wipe timing and automatic asset-frame
   matching, then press GENERATE in that window. Your choices are remembered. The breakdown is written to the shot's `BREAKDOWN` folder as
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
