# Task card: Build v0.5 (speed: preview and final render as fast as possible)

Written by Plan v0.5, 11 Dec 2026 19:01 IST. Brief: `docs/tasks/plan-v0.5.md`. Measurements: `docs/v0.5-measurements.md`.
Type: Build. Size: **large**, in two checkpoints that can run as two lanes. Model: Sonnet class.
Start from the joined v0.4 code: **base branch `claude/great-babbage-49sell`** (v0.4 final 729f0ff joined; Desk, 11 Dec 2026 20:02 IST).
Owner: Dickson, a film editor who does not code, on Windows. Plain words.

## 0. Rules that do not move

- 100 % offline. No new Python package without asking Dickson (none is needed by this card).
- The final comp is never decoded into the export or re-encoded: joined with `-c copy`, hash-verified, as today.
- Export codec, resolution and frame rate come from the comp. Nothing is downscaled in the export.
- **Same look whatever the speed path.** Same seed + same settings gives the same `plan.summary()` on every path.
  Drawn frames (the RGB arrays handed to the encoder) are **bit-identical** between the plain path and the fast CPU
  path. Encoded files may differ only by the encoder (tolerances in 5.2).
- A failed verify is never delivered. If a fast path (GPU or `prores_aw`) fails verify or the frame-count check,
  the tool re-renders the breakdown part on the plain CPU path once, by itself, and writes why in `render.log`.

## 1. Dickson's decisions (11 Dec 2026, by pop-up, in this Plan chat)

| # | Question | His answer (IST) |
|---|---|---|
| D1 | Default share of the PC a render uses | **About 65 %**, changeable in Fine-tune (about 18:52) |
| D2 | Show which speed path was found | **Small line in Fine-tune** (e.g. "Speed: NVIDIA GPU found" / "Speed: CPU only"); also in `render.log` (about 18:52) |
| D3 | GPU-encode the real export's breakdown part (H.264/H.265 comps) | **Yes, with a switch to turn off**, on by default; only when the GPU can match the comp's format exactly (about 18:52) |
| D4 | Lower the render's priority so other programs come first | **Yes** (about 18:52) |
| D5 | Faster ProRes encoder (`prores_aw`, 6x, 53 dB vs today's) | **Yes, same switch as GPU** (about 19:00). The switch is "Fast export encoding (GPU and fast ProRes)", on |

## 2. New settings (`breakdown_tool/settings.py`; `load()` already fills missing keys)

| Key | Default | Range | Meaning |
|---|---|---|---|
| `cpu_share` | `65` | 25-100, step 5 | percent of logical cores a render may use (D1) |
| `fast_encoding` | `True` | bool | GPU encoders and `prores_aw` for the breakdown part (D3, D5). Off = today's encoders |
| `low_priority` | `True` | bool | render processes run below normal priority (D4) |

Cores used `C = max(1, round(logical_cores * cpu_share / 100))` (`os.cpu_count()`). 4 cores -> 3; 8 -> 5; 16 -> 10; 24 -> 16.

## 3. Checkpoint 1: CPU speed (Lane A) (large)

Files: `compositor.py`, `effects.py`, `segments.py`, `render.py`, `preview_file.py`, `media.py` (reader/writer only),
new `breakdown_tool/parallel.py` (chunk planning + worker), `cli.py`, `settings.py` (the three keys).

1. **Strip-only drawing, exact.** In `blend` (hard wipes) and `before_after`: copy whole rows / columns with numpy slicing
   where the mask is exactly 0 or 1, and do the float maths only in the strip where the mask or the line / glow is
   between 0 and 1. Angled wipes: per-row strips, or a bounding box of the band. Soft wipes keep the whole-frame maths
   (no shortcut), but compute in `float32` throughout and avoid the extra copies (`astype`, `clip`) found in the profile.
   Output must be bit-identical to today (test 5.1). Measured gain on a 4K hard wipe frame: 28x.
2. **Chunks in parallel.** Split the plan's frames into chunks at **segment boundaries** (Play, CompPlay, BeforeAfter
   and moving Wipe segments longer than twice the target chunk may be split at a frame offset: give them a start offset).
   Target: about 2 chunks per worker, none shorter than 24 frames. Workers = `max(1, C // 2)` processes
   (`multiprocessing`, spawn; `freeze_support()` in the entry points for PyInstaller). Each worker rebuilds the plan
   from (shot folder, settings, seed, template, size), checks `plan.summary()` is the same string, draws its chunk, and
   encodes it to its own temp file with the same encoder arguments plus `-threads T`, `T = max(1, C // workers)`.
   FFmpeg readers inside workers get `-threads 1`; `cv2.setNumThreads(1)` in workers. Parts are joined with
   `concat_copy` (measured lossless for ProRes, H.264, H.265), then joined with the comp exactly as today.
   With `C = 1` or a plan under 48 frames: one chunk in-process (today's path = the "plain path").
3. **Overlap.** In each worker (and the plain path) a writer thread feeds the encoder pipe from a small queue (4 frames),
   so drawing and encoding overlap.
4. **Hash the original comp while drawing.** Start `frame_hashes(comp)` in a background thread at render start; after
   the join only the output tail is hashed. Same check, same result, about half the verify time hidden.
5. **Preview decodes small.** The preview's plate / comp / asset readers ask FFmpeg for the preview size directly
   (`scale=w:h:flags=area` in the reader's filter) instead of decoding full size and shrinking in OpenCV. Preview only;
   the export never does this. Tolerance in 5.2.
6. **Priority (D4).** `low_priority` on: Windows `BELOW_NORMAL_PRIORITY_CLASS` (0x4000) in `creationflags` for every
   FFmpeg `Popen` and for worker processes (via `ctypes` `SetPriorityClass` at worker start); Linux `os.nice(5)`. No psutil.
7. **Progress and cancel.** Workers report frames done through a queue; the progress bar sums them. Cancel stops every
   worker and FFmpeg process and removes all temp parts. A worker error stops the render with the worker's message.
8. **CLI:** `--cpu-share N`, `--plain` (one chunk in-process, today's encoders, no GPU: the reference path),
   `--timings` (prints the stage table of `docs/v0.5-measurements.md` for this run and writes it to `render.log`).
9. **`speed_test.bat`** (for Dickson, no files needed): makes a 1920x1080 test shot in a temp folder with the bundled
   `bin\ffmpeg.exe` into `speed_test_shot\` next to the tool (overwritten each run) (add `--size WxH` to `tools/make_test_shot.py`, and make it use `media.ffmpeg()` so the bundled
   FFmpeg is found), renders it twice (`--plain`, then the default fast path) and prints three lines:
   `Old way: N s`, `New way: N s`, `Same picture: yes` (drawn frames compared as in 5.1), then `Speed: ...` (D2 text). `speed_test.bat h264` makes the comp H.264 instead of ProRes.

**Check targets for checkpoint 1** (this cloud machine, 4 cores, default `cpu_share` 65 -> C = 3, CPU only, the
measurement shot and seed 7 of `docs/v0.5-measurements.md`; "now" is the v0.4 measurement):

| Run | Now | Target |
|---|---|---|
| 1080p ProRes export | 25.3 s | **12 s or less** |
| 1080p H.264 export | 15.0 s | **12 s or less** |
| 4K ProRes export | 82.7 s | **40 s or less** |
| 4K H.264 export | 67.6 s | **55 s or less** |
| 1080p preview | 4.2 s | **2.5 s or less** |
| 4K preview | 16.2 s | **8 s or less** |

Estimate behind the targets: core-seconds per 1080p frame after the change: draw ~0.010, decode ~0.014, encode 0.03
(`prores_aw`) or 0.083 (x264 slow); time = frames x sum / C + join + verify tail. H.264 on CPU gains least: its encoder
is the floor (the GPU in checkpoint 2 is what helps it). On a 16-thread PC (C = 10) the same model gives a 1080p
ProRes export of about 3-4 s. If a target is missed by more than 15 %, write the measured table in the Report and say
which stage holds it; do not loosen the target yourself.

## 4. Checkpoint 2: GPU, fast encoders, window (Lane B) (medium)

Files: new `breakdown_tool/accel.py` (probe + encoder choice), `media.encoder_args` (gets a `fast` flag and a `threads`
argument), `ui/finetune.py` (+ a small helper file if it passes 250 lines), `ui/workers.py` (probe at start), `README.md`.

1. **Probe once per app start** (in a background thread, cached for the session; CLI: at first use). For each of
   `h264_nvenc`, `hevc_nvenc`, `h264_qsv`, `hevc_qsv`, `h264_amf`, `hevc_amf`: encode 1 black frame of 256x256 to
   `-f null -` with a 5 s timeout. Usable = exit code 0. Also `-hwaccel auto` decode of 1 frame of a tiny H.264 clip
   made on the spot. Result: vendor name or "CPU only". Probe failures are never errors, only "not found".
2. **Encoder choice for the breakdown part** with `fast_encoding` on:
   - Comp ProRes -> `prores_aw` with the same profile and pixel format (it supports `yuv422p10le`, `yuv444p10le`,
     `yuva444p10le`; any other ProRes case -> `prores_ks` as today) and `-vendor apl0`.
   - Comp H.264 / H.265 -> first usable GPU encoder of the matching codec (NVIDIA, then Intel, then AMD), **only if it
     can make the comp's pixel format and profile** (8-bit 4:2:0 H.264 high/main; H.265 main / main10 4:2:0).
     4:2:2 or 4:4:4 comps -> CPU. Rate: the comp's bit rate as today (`-b:v`, `-maxrate`, `-bufsize`), else constant
     quality matched to CRF 14 (`-cq 16` NVENC, `-global_quality 16` QSV, `-qp_i/-qp_p 16` AMF).
   - The quick preview (H.264 small) -> the GPU H.264 encoder when found, else today's libx264 veryfast.
   - Everything else, or `fast_encoding` off -> today's `encoder_args`.
   - GPU encoders run as one chunk stream per GPU (consumer NVIDIA cards allow few sessions): with a GPU encoder,
     drawing stays parallel but encoding goes through at most 2 GPU encoder processes.
3. **Hardware decode** (`-hwaccel auto`) only when `fast_encoding` is on (Dickson, 11 Dec 2026 20:12 IST: "One switch for everything
fast": the one Fine-tune switch turns GPU encode, GPU decode and fast ProRes on or off together; off = no GPU at all),
   only for H.264 / H.265 / AV1 plates and assets, only if the probe passed, and
   only if the 1-frame check of that file gives the same frame hash as software decode; else software. ProRes and
   image sequences always decode on the CPU (there is no Windows GPU ProRes decoder).
4. **Fallback (rule 0).** Any GPU encode error, verify failure or frame-count mismatch -> redo the breakdown part on CPU
   once, note it in `render.log` and in the result's warnings ("GPU encoding failed; made on the CPU instead").
5. **Fine-tune** (D2): a line at the top of the Fine-tune page: `Speed: NVIDIA GPU found` / `Intel GPU found` /
   `AMD GPU found` / `CPU only`, plus `using N of M cores`. Below it: a slider or spin box "Use this much of the PC"
   (`cpu_share`, 25-100 %, step 5), a check "Fast export encoding (GPU and fast ProRes)" (`fast_encoding`), a check
   "Render at low priority" (`low_priority`). `render.log` gets the same speed line plus the encoder used for each part.
6. GPU drawing (OpenCL / CUDA): **not in v0.5**. After checkpoint 1 drawing is no longer the largest stage; it would need
   a new dependency. Park under "Later" if Dickson asks.

**Check targets for checkpoint 2:** this machine has no GPU, so: the probe says "CPU only" in under 3 s and the app opens
no slower than v0.4 (probe in the background); every A-G render still verifies; with a fake probe result (test seam:
`accel.FORCE` env var `VFX_ACCEL=nvenc`) the chosen arguments are the ones in 4.2, and a failing fake GPU encoder falls
back to the CPU and still verifies. Real GPU numbers come from Dickson's row 2.3.

### 4.9 App icon (added by the Desk, 11 Dec 2026 20:58 IST, Dickson: "Use it as the App icon, it must also reflect in the desktop shortcut")
Lane B. Files are ready: `breakdown_tool/assets/app_icon.png` (1024 px, transparent) and `breakdown_tool/assets/app_icon.ico`
(16, 24, 32, 48, 64, 128, 256). Use them everywhere:
- Window and taskbar: `QApplication.setWindowIcon` / main window icon from `app_icon.ico` (PNG fallback); on Windows set
  an AppUserModelID first so the taskbar shows this icon, not Python's.
- Desktop shortcut (`run_windows.bat` step 5): point `IconLocation` at `breakdown_tool\assets\app_icon.ico`. It must also
  **update an existing shortcut** (today it is created only once, so Dickson's current shortcut would keep the old
  look): if the .lnk exists, set its IconLocation again. Offline, no download.
- `VFXBreakdownTool.spec`: `icon=` the .ico, and add `breakdown_tool/assets` to `datas`.
- `tools/build_handover_zip.py`: include `breakdown_tool/assets/`; test that the ZIP holds both files.
- Test: the window's icon is not null; `run_windows.bat` names `app_icon.ico` in both the create and the update path.
Dickson row 2.4: after `run_windows.bat`, the desktop shortcut, the window title bar and the taskbar all show the
amber split-frame icon.

### 4.10 About section in Settings (added by the Desk, 11 Dec 2026 21:07 IST; Dickson: "Incorparage it in setting pannel", and by pop-up: "Lane B adds it in v0.5")
Lane B, last item, after 4.9. An **About** section inside the existing Settings panel (the one opened beside GENERATE;
a tab or a section at the bottom, whichever fits the panel's existing layout). Top to bottom:
1. App icon (`app_icon.png` from 4.9), name "VFX Breakdown Tool", one line "Turns a plate, assets and final comp into a
   client-ready VFX breakdown video.", and `v{__version__}` read from `breakdown_tool.__version__` (never typed by hand).
2. **What's new**: release notes from `breakdown_tool/assets/releases.json`, newest version first with its date; each
   line starts with `New:`, `Changed:` or `Fixed:`. Seed it with v0.5 (this card) and v0.4, v0.3 (from `docs/build-log.md`).
   Each release adds one entry at the top.
3. **Developer card** from `breakdown_tool/assets/developer.json` (not written into code): Name "Dickson P Jo";
   Role "Developer"; Headline "Made in the middle of the madness."; Bio "I'm from the world of film and VFX, where
   deadlines, render bars, and last-minute changes are practically part of the creative process. I build software to
   bring some order to that chaos. Mixing real production experience with code and AI, I make tools that solve actual
   problems, not imaginary ones."; Instagram "@dickson_p_jo" -> https://www.instagram.com/dickson_p_jo; Email
   dicksonpjo@gmail.com as a mailto link (Dickson's own published card).
4. Foot: "© <current year> Dickson P Jo". **No "Check for updates" button**: the app has no updater and makes no network
   call (CLAUDE.md offline rule).
Rules: links and the email open with `QDesktopServices.openUrl` in the system browser / mail app, never in the app; the app
itself fetches nothing. Use the app's existing fonts and colours, no new style. Fits about 480 x 640 px and scrolls when
longer. Both JSON files go into the spec's `datas` and the ZIP (they live in `breakdown_tool/assets/`, already added by 4.9).
Test: the section builds offscreen; version label equals `__version__`; notes come from the JSON (newest first); the
developer name comes from the JSON; no QNetwork import anywhere.
Dickson row 2.5: open Settings -> About. Expect the icon, the version, the v0.5 notes on top, your card; click Instagram
and the email: they open in your browser and mail app.

### 4.11 Drag to reorder assets (added by the Desk, 11 Dec 2026 21:11 IST; Dickson: "Haave a option to move the assets order in the assets pannel (Click and drag)"; pop-ups: "Video order too", "Remember per shot", "Lane B adds it in v0.5", "Always the list order")
Lane B, after 4.10.
- Assets panel: click and drag an asset row to a new place. A small "Reset to name order" action restores name order.
- **The list order is the reveal order in the video, always** (preview and export). The random shuffle of assets
  (`templates.py`, `rng.shuffle(assets)`) goes. A shot never dragged uses name order (`list_media`'s sort).
  This changes reveal order from v0.4 on purpose (Dickson's word). Keep every other seeded choice (template, wipes,
  frames) the same for a given seed: still draw from `rng` as before (e.g. shuffle a throwaway copy), so only the
  order moves.
- Saved per shot in that shot's `project.json` (file names, not paths). New files in the assets folder go at the end
  in name order; files that are gone are dropped from the saved order.
- Tests: drag order = `plan.summary()` asset order; reopening the shot keeps it; reset = name order; same seed gives
  the same template and wipe choices as v0.4. `tests/test_clean_equals_v03.py` (and any test that pins v0.4's
  shuffled order) is updated to the list order, **only for asset order**, with a note citing this item; say in the
  report exactly which expected values changed.
Dickson row 2.6: in a shot with 3 or more assets, drag the last asset to the top, press QUICK PREVIEW. Expect it to be
revealed first. Close and reopen the shot: the order is kept. "Reset to name order" puts it back.

## 5. Tests

1. **Same picture.** For templates A-G and presets Clean / Clear change / Showcase, seed 7, 720p test shot: drawn frames
   of `--plain` and the fast CPU path are identical arrays (hash every frame handed to the encoder). Same `plan.summary()`.
2. **Tolerances for encoded output** (decoded breakdown part vs the plain path, per frame, 8-bit RGB):
   ProRes via `prores_aw`: PSNR 48 dB or more (measured 53). x264 split into chunks: 45 dB or more. GPU H.264/H.265:
   40 dB or more on average and no frame under 36 dB (Dickson's row 2.3; not testable here). Preview decoded small:
   38 dB or more against today's preview.
3. **Comp untouched:** every export, every path: "Final comp section verified: identical", output frame count =
   breakdown + comp, duration within the existing check.
4. **Cap obeyed:** with `cpu_share` 50 on 4 cores, no more than 2 worker processes and FFmpeg `-threads` totals no more
   than C (read from `render.log`).
5. **Cancel:** cancel at 50 % leaves no FFmpeg or worker process and no temp file.
6. The v0.4 check kit (pytest, `tools/check_window.py`, A-G CLI renders) passes unchanged.

## 6. Dickson's rows (no files to prepare)

Checkpoint 1:
1.1 Double-click `speed_test.bat`. Expect `Old way` and `New way` seconds, `New way` clearly smaller, and `Same picture: yes`.
1.2 While `speed_test.bat` runs, open Task Manager -> Performance -> CPU. Expect the CPU around 60-70 %, not 100 %,
    and the PC still answering (open a folder, play a clip).
1.3 Drag the folder `speed_test_shot` (left next to the tool by `speed_test.bat`) onto `test_presets.bat`. Expect the
    four previews and the export to finish faster than before, and the last line "Final comp section verified: identical".

Checkpoint 2:
2.1 Open Fine-tune. Expect the `Speed:` line naming your GPU (or "CPU only") and "using N of M cores".
2.2 Run `speed_test.bat` again. Expect `Speed:` to name the same GPU and `Same picture: yes`.
2.3 If it says a GPU was found: run `speed_test.bat h264` (makes an H.264 test comp). Expect `New way` (GPU) clearly
    under `Old way` (CPU), and `Same picture: yes (within tolerance)`. Send the four lines to the Desk.
2.4 After `run_windows.bat`: desktop shortcut, title bar and taskbar show the amber split-frame icon (item 4.9).
2.5 Settings -> About: icon, version, v0.5 notes on top, your card; Instagram and email open outside the app (item 4.10).
2.6 Assets panel: drag the last asset to the top, QUICK PREVIEW: it is revealed first; reopen keeps the order; reset restores name order (item 4.11).

## 7. Two lanes

Lane A = checkpoint 1, Lane B = checkpoint 2, side by side. Overlap: `media.py` (A: reader / writer threading and
`-threads`; B: `encoder_args(fast, threads)`) and `settings.py` (A adds the three keys of section 2; B only reads them).
B starts by adding the `fast` / `threads` parameters to `encoder_args` with today's behaviour as default, pushes that
first commit, and A merges it before touching `media.py`. B merges A's final, then runs the full check (5.1-5.6).
If the Desk prefers one lane, build A then B in one chat.

## 8. Rollback

Every change sits behind `--plain` / `cpu_share` / `fast_encoding`. If a fast path misbehaves on Dickson's PC:
Fine-tune -> untick "Fast export encoding" and set "Use this much of the PC" to 25 % (one chunk on most PCs), which is
today's path. Code rollback: revert the v0.5 merge commit; settings files with the new keys still load in v0.4
(`load()` ignores unknown keys).

## 9. Not in v0.5 (open)

- **EXR comps** (open question, not decided): today `encoder_args` has no EXR case, and an image-sequence comp cannot be
  joined with `-c copy` into one movie file. Needed to support it: (a) a rule for what the export is (an EXR sequence
  with the breakdown frames numbered before the comp's frames, copied file by file and hashed, or a movie file, which
  would re-encode the comp and break the rule); (b) reading 16-bit / float half EXR and a colour rule (linear -> display)
  for drawing; (c) EXR writing (FFmpeg `exr` encoder, or OpenCV with `OPENCV_IO_ENABLE_OPENEXR`). Asked in
  `docs/open-questions.md`.
- GPU drawing; GPU ProRes (none on Windows); batch mode.

## 10. Readings for the Desk

(Confirmed as written by the Desk, 11 Dec 2026 20:02 IST. Lanes: `VFX Breakdown Tool · Build v0.5 A` on `build-v0.5-a`, `· Build v0.5 B` on
`build-v0.5-b`; message the Desk, session `session_01SRrqnUhwGjK2S1JuBifcpk`.)

Points decided by reading or measurement, not heard from Dickson. The Desk may confirm or change them.

1. `cpu_share` is a percent of **logical** cores, rounded, at least 1 (4 cores -> 3).
2. Workers = C // 2 with FFmpeg threads = C // workers: one Python drawer + one encoder per worker fits the cap.
3. Chunks cut at segment boundaries, long playing segments split at a frame offset, chunks of at least 24 frames.
4. The plain path (`--plain`) stays in the code for good, as the reference for "Same picture" and as the rollback.
5. The preview decodes at the small size (FFmpeg area scale); tolerance 38 dB against today's preview.
6. GPU encoders limited to 2 sessions at once (consumer NVIDIA limits); encoder order NVIDIA, Intel, AMD.
7. Hardware decode only when a 1-frame check of that very file gives the same hash as software decode.
8. Verify stays the same frame-hash check; only its first half (the original comp) moves to run during drawing.
9. Fast path fails verify -> automatic single CPU retry, with a warning; never a silent delivery.
10. Low priority = Windows "below normal", Linux nice 5.
11. `speed_test.bat` uses 1920x1080 and needs no files; `speed_test.bat h264` uses an H.264 comp for the GPU row.
12. Tolerances in 5.2 (48 / 45 / 40-36 / 38 dB) are set from the measured 53 dB and common GPU-vs-x264 results; the
    GPU numbers are untested here (no GPU in the cloud).
13. Sizes: checkpoint 1 large, checkpoint 2 medium.
