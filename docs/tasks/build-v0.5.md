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

## 11. Report: Build v0.5 B (Lane B, checkpoint 2), 11 Dec 2026 20:15 IST

**Status: part 1 done and checked. Part 2 (merge A, wire into the render, full check 5.1-5.6) is NOT done: `origin/build-v0.5-a` did not exist.**
(Dickson chose "stop and report" for this case.)

Done (branch `build-v0.5-b`):
- `media.encoder_args(ref, fast=False, threads=None)`: pushed first. Defaults give v0.4's exact arguments (tested for ProRes, H.264, HEVC, DNxHD).
- `accel.py`: probe (6 encoders in parallel, 5 s timeout each, cached, background start from the window; hw-decode probe only when a GPU is found);
  `fast_encoder_args` (4.2: `prores_aw` for yuv422p10le / yuv444p10le / yuva444p10le, else `prores_ks`; GPU H.264 high/main 8-bit 4:2:0 and
  H.265 main / main10 4:2:0 only, order NVIDIA, Intel, AMD, comp bit rate else constant quality 16; anything else unchanged); `preview_encoder_args`;
  `hwaccel_args` (H.264/H.265/AV1 only, probe passed, 1-frame md5 equal to software); `with_cpu_fallback(make, check)` (4.4);
  `MAX_GPU_ENCODERS = 2`; `speed_line`, `cores_used`; test seam `VFX_ACCEL=nvenc|qsv|amf`.
- Settings: `cpu_share` 65, `fast_encoding` True, `low_priority` True (same names and defaults as section 2; identical lines expected from Lane A).
- Fine-tune: Speed block at the top (`ui/finetune_speed.py`).
- Tests: `tests/test_accel.py` 14 pass. Probe on this machine: "Speed: CPU only", under 3 s. Fake NVENC: arguments as 4.2; the real NVENC encoder fails here
  (no card) and the fallback redoes it on the CPU (tested). `prores_aw` vs `prores_ks` on the test plate: **61.6 dB** (target 48), joins with the ProRes comp by `-c copy`,
  comp tail hash identical. v0.4 check kit on this branch: window 89/89, cp3 149/149, CLI A-G seed 7 all "verified: identical", pytest (non-Qt files) 44 pass.
  The Qt pytest files hang or crash here when run together; not investigated (outside this lane).

Still to do after A's final exists:
1. Merge `origin/build-v0.5-a`; resolve `settings.py` (same three lines) and `media.py`.
2. Wire into the render: `FrameWriter(fast=, threads=)`, GPU encoder limit of 2 in A's chunk pool, `with_cpu_fallback` around the breakdown part in `render.py`, the speed and encoder lines in `render.log`, GPU preview encoder in `preview_file.py`, `hwaccel_args` in the reader.
3. Full check 5.1-5.6.

Numbers not measured: GPU speed and quality (no GPU here; Dickson's rows 2.1-2.3).

**Desk decision (Dickson, via Desk message 11 Dec 2026): one switch rules all GPU use.** `fast_encoding` off = no GPU encode, no `-hwaccel`, no `prores_aw`.
Done: `accel.hwaccel_args(info, fast, pr)` returns `[]` when `fast` is off; the `-hwaccel` probe now runs lazily, only when a render with fast encoding on asks for it.
Test `test_switch_off_means_no_gpu_anywhere` (with `VFX_ACCEL=nvenc`, `--set fast_encoding=false`, every ffmpeg command recorded: none has `-hwaccel`, `_nvenc`, `prores_aw`). 15 tests pass.
Note: the app-start probe still tries each GPU encoder on one black frame to fill the "Speed:" line; that is detection, not a render. When wiring after A's merge, `FrameWriter`, the reader and the preview must pass `settings.fast_encoding`.
## 11. Report

### Report: checkpoint 1 (Lane A, Build v0.5 A, 11 Dec 2026), branch `build-v0.5-a`

Built: strip-only drawing (`compositor.blend`, `effects.before_after`; bit-identical, whole-frame v0.4 maths kept in
`legacy_draw.py` for `--plain`), frame-range drawing in `segments.py`, `parallel.py` (chunks + worker processes, cancel,
error stop), writer thread + read-ahead reader in `media.py`, comp hashed during drawing, tail hash by seek (falls back to
the exact slow way if it disagrees), preview decoded small by FFmpeg, low priority, `prores_aw` behind `fast_encoding`
(inside `media.encoder_args`; Lane B's `accel` hook still runs after it), settings `cpu_share` / `fast_encoding` /
`low_priority`, CLI `--cpu-share --plain --timings`, `--size` and `--h264` in `make_test_shot.py`, `speed_test.bat` +
`tools/speed_test.py`, automatic plain retry when a fast path fails (tested with a forced failure).
Pop-up answers used: B's `encoder_args` merged from origin first; prores_aw in checkpoint 1; `--plain` keeps the old maths;
`.bat` written but only its Python was run here.
Deviations: workers get the pickled `Plan` instead of rebuilding it (same plan, no repeated "skip tiny" frame reads).
`app.py` RenderWorker and `ui/workers.py` PreviewWorker each got `settings=self.st` (one line each) so the window obeys the cap.

Checks (this cloud machine, 4 cores, default C = 3, CPU only; it is noisy, ±10 %):
- Same picture (5.1): 21 template x preset runs at 720p vs saved v0.4 frames: 0 differences (plain, strip, chunked);
  `tests/test_same_picture.py` 22 passed. Cap (5.4): cpu_share 50 -> 2 cores, 1 chunk, FFmpeg threads 2. Cancel (5.5) at 50 %,
  chunked and single: no FFmpeg or worker left, only render.log left. Comp untouched (5.3): A-G with `--cpu-share 100`
  (4 chunks, 2 workers) all "identical". v0.4 kit (5.6): pytest 150 passed / 2 skipped, window 89/89, cp3 149/149 at 1.0 and 1.25.

| Run | v0.4 measured | Plain today | Target | Now |
|---|---|---|---|---|
| 1080p ProRes export | 25.3 s | 35.4 s | 12 s | **9.8 s** |
| 1080p H.264 export | 15.0 s | 19.0 s | 12 s | **16.2 s (missed, +35 %)** |
| 4K ProRes export | 82.7 s | (not run) | 40 s | **37.0 s** |
| 4K H.264 export | 67.6 s | (not run) | 55 s | **58.1 s (+6 %)** |
| 1080p preview | 4.2 s | 4.0 s | 2.5 s | **3.2 s (missed, +28 %)** |
| 4K preview | 16.2 s | (not run) | 8 s | **9.7 s (missed, +21 %)** |

What holds the misses: H.264 is the encoder (x264 slow at 3 threads is about 22 fps; with C = 3 there is one worker, so no
parallel encoders; `workers = C` instead of `C // 2` gave 14.5 s in a test, 16.2 s -> 14.5 s). Previews: waiting on FFmpeg to
decode ProRes plate and comp (about half of it) plus worker start-up that costs more than it saves on a 320-frame preview.
I did not change the worker rule or loosen a target. Tail verify went 2.9 -> 1.2 s (1080p) and 9.7 -> 4.8 s (4K).

Tolerances (5.2), not met on this synthetic shot: `prores_aw` vs plain ProRes, breakdown part: 43.0 dB average in RGB
(47.4 dB in YUV), clean frames 55-56 dB, but the wipe frames that show the noisy fire clip 37-47 dB (target 48). Preview
vs today's preview: 37.8 dB average, min 30.5 (target 38). Both are driven by the random noise in the test fire asset;
Desk to confirm whether the targets stand for real footage.

Not done / for the Desk: `speed_test.bat` itself was not run (Windows). Its `Speed:` line falls back to "CPU only" until
Lane B adds `accel.speed_line(cores)`. Real GPU numbers are checkpoint 2. Dickson's rows 1.1-1.3 are still to be run.
My next step for Dickson is the Desk.

## 12. Report: Build v0.5 B, part 2 (merge, wiring, icon, full check), 11 Dec 2026 21:19 IST

Merged: `origin/claude/great-babbage-49sell` (3252bc9, icon assets) and `origin/build-v0.5-a` at ca73522, which is labelled **WIP** ("timing table pending"), so
this is **not A's final**; re-merge and re-run when A pushes its final. Conflicts were only in docs (kept both sides); `settings.py` had the same three keys twice: kept A's.
A had already added `FrameWriter(fast, threads)`, `prores_aw` in `media.py` and a plain-path retry in `render.py` (any failed fast path or verify -> one plain CPU re-render + warning). I kept A's retry as the one fallback (it also covers GPU) and did not use `accel.with_cpu_fallback` there; the wording of the warning is A's, not "GPU encoding failed; made on the CPU instead" (the preview uses my wording).

Wired by me: GPU H.264 for the quick preview with one CPU retry (`preview_file.py`); at most 2 worker processes with a GPU encoder (`parallel.encode_workers`); hardware decode in the frame reader only when `fast_encoding` is on and a GPU was found (env `VFX_HWDEC`, set by `accel.set_hwdec_env`, inherited by workers); `render.log` gets "Speed: ... GPU found / CPU only, using N of M cores" or "fast encoding switched off (no GPU used)" plus A's ENCODER line.
**Rule from the Desk:** `fast_encoding` off = no GPU encode, no `-hwaccel`, no `prores_aw`. Test `test_switch_off_means_no_gpu_anywhere` records every ffmpeg command of a CLI render with `VFX_ACCEL=nvenc`: none has them.
**App icon (4.9):** `appicon.py` (icon from .ico with PNG fallback, `AppUserModelID`), window + application icon in `app.main`; `run_windows.bat` creates the shortcut with the .ico and, if it exists, sets the icon again; spec has `icon=` and the assets in `datas`; the handover ZIP holds both files. Tests `tests/test_app_icon.py` (5) and the ZIP test. Not tested here: the real taskbar, shortcut and .exe on Windows (row 2.4).

Check on this machine (4 cores, no GPU):
- 5.3 CLI A-G seed 7 (ProRes comp): all "Final comp section verified: identical". H.264 comp with `VFX_ACCEL=nvenc`: the fake NVENC encode really fails here (no card), render.log says FAST PATH FAILED, the breakdown part is remade on the plain CPU path, verified identical, warning shown. Same shot with `--set fast_encoding=false`: libx264, no GPU word anywhere in the commands.
- 5.1 / 5.2 same picture: A's `tests/test_same_picture.py` passes in the merged tree (37 passed with test_accel). `prores_aw` vs `prores_ks` 61.6 dB.
- 5.6 v0.4 kit: window 89/89, cp3 149/149, pytest 171 passed, 2 skipped, 1 failed that was my own test writing into the shared shot folder (fixed; test_accel + test_renders 74 passed). `test_same_picture.py` run on its own (long).
- 5.4 cap obeyed and 5.5 cancel: A's lane; I did not re-test them.
- Not done: no speed numbers measured by me (A's timing table is pending); GPU numbers are Dickson's rows 2.1-2.3.
### Report addendum: Desk rulings on checkpoint 1 (Build v0.5 A, 11 Dec 2026, evening IST)

1. **Never slower than v0.4.** `workers = C` (one single-threaded encoder per core) for libx264 / libx265 comps; the quick
   preview and plans under 96 frames always use one piece. Measured on this machine in one session, `--plain` (= v0.4 path)
   against the new default, seconds, seed 7, Clear change, template A, C = 3:

   | Run | v0.4 measured earlier | `--plain` today | New | Now vs plain |
   |---|---|---|---|---|
   | 1080p ProRes export | 25.3 | 32.3 | 9.9 | 3.3x faster |
   | 1080p H.264 export | 15.0 | 17.9 | 16.3 | 9 % faster |
   | 1080p preview | 4.2 | 4.0 | 3.2 | 20 % faster |
   | 4K ProRes export | 82.7 | 100.4 | 35.7 | 2.8x faster |
   | 4K H.264 export | 67.6 | 73.4 | 55.5 | 24 % faster |
   | 4K preview | 16.2 | 15.1 | 9.9 | 34 % faster |

   Every row is faster than the plain path. This machine runs about 20-30 % slower than the Plan's measuring run, so the
   H.264 1080p row is "faster than v0.4 on the same machine", not the old 15.0 s number. Re-run:
   `python -m breakdown_tool.cli <shot> --template A --seed 7 --preset clear --timings [--plain]`.
   Pytest `test_renders`, `test_clean_equals_v03`, `test_video_truth`: 91 passed, 2 skipped after the change.

2. **ProRes quality, measured, not chosen** (24 frames at 1080p, 8 frames at 4K, 3 encoder threads; "noisy" = the fire-clip
   wipe frames, "clean" = plate frames; dB = RGB-equivalent average vs the reference named; the source is the drawn RGB):

   | | encode time | dB vs `prores_ks` output | dB vs the drawn source | file size |
   |---|---|---|---|---|
   | 1080p noisy: ks / aw | 4.65 s / 0.58 s | - / 41.1 | 33.2 / 34.2 | 22 MB / 37 MB |
   | 1080p clean: ks / aw | 1.74 s / 0.39 s | - / 56.5 | 47.6 / 47.5 | 7 MB / 6 MB |
   | 4K noisy: ks / aw | 2.96 s / 0.85 s | - / 48.8 | 39.2 / 39.5 | 28 MB / 38 MB |
   | 4K clean: ks / aw | 2.62 s / 0.55 s | - / 57.1 | 47.8 / 47.5 | 8 MB / 6 MB |

   (a) `prores_ks` with parallel chunks (fast_encoding off, whole renders): 1080p 35.7 s single piece vs 43.9 s chunked
   (workers = C); 4K 99.9 s vs 123.2 s. ks already uses every core, so chunking makes it slower; `prores_aw`: 9.6 s / 37.2 s.
   (b) `prores_aw` has **no quality setting** in this FFmpeg (only `-vendor`; `-q:v` changes nothing, output identical). So a
   "higher aw quality" does not exist. What the numbers say: the 41-43 dB against ks is mostly ks losing detail, not aw:
   against the real source aw is as good as ks on clean frames and 0.3-1 dB better on noisy ones, because ks stops at
   the ProRes HQ data-rate cap and aw does not (aw files are 1.7x bigger on noise). The 48 dB target is met at 4K
   noisy (48.8) and clean, missed at 1080p noisy (41.1) only because the reference (ks) is the lossy one.
   Also measured: `prores_ks -bits_per_mb 1500` (still ks): 1080p noisy 2.74 s, 41.3 dB vs ks, 34.2 vs source, files 35 MB.
   Desk decides: keep aw (default), or turn `fast_encoding` off for ProRes, or add `-bits_per_mb` to ks.
3. Previews: accepted as faster than v0.4 (3.2 vs 4.0 s, 9.9 vs 15.1 s here). Deviations accepted as ruled.

## 13. Report: Build v0.5 B, final pass (A final 8f43e20 + working branch 59c3f6c merged), 11 Dec 2026 21:31 IST

Merged: `origin/build-v0.5-a` 8f43e20 (A's final), then `origin/claude/great-babbage-49sell` 59c3f6c (icon assets, About 4.10, reorder 4.11). Only docs conflicted (kept both sides).
- **ProRes fast encoder in one place:** `accel.PRORES_FAST_ENCODER` / `PRORES_FAST_EXTRA` (`prores_aw` now). Switch to `prores_ks` + `-bits_per_mb 1500` = change those two lines. A's duplicate `_fast_prores` in `media.py` removed.
- **speed_test:** `accel.speed_line(cores)` takes the core count (A's call) or the Settings; prints "Speed: <vendor> GPU found / CPU only, using N of M cores".
- **4.9 icon, switch-off rule, GPU preview/cap/hw-decode wiring:** as in section 12 (unchanged).
- **4.10 About:** new tab "About" in the Settings panel (`ui/about.py`, `TAB_LABELS`); texts from `assets/releases.json` (v0.5, v0.4, v0.3) and `assets/developer.json`; version label from `__version__`; links via `QDesktopServices`; no update button; test that no network module is imported. **I bumped `__version__` to "0.5"** so the label matches the top release note (ZIP name becomes v0.5): say if you want it kept at 0.4 until release. The v0.4/v0.3 notes are my wording from the build log; check them.
- **4.11 reorder:** `ShotFolder.files("ASSETS")`, `load_shot(asset_order=)` and `window_actions.current_shot` use the saved order; saved in the project's `project.json` under `asset_order` -> {shot name: file names} (the shot folder has no project.json of its own); `rng.shuffle` now shuffles a throwaway copy, so every other seeded draw is unchanged; drag a row (8 px threshold) and drop; "Reset to name order" button; new files go last, missing files drop out. CLI has no project.json so it uses name order.
  Test values changed: `tests/test_clean_equals_v03.py` — none of its expected values were edited (they are v0.3's own output). The new run is fed each v0.3 plan's asset order through `plan_signature.py` (new optional argument), so only the way the order is chosen differs; all 24 plans still equal v0.3 exactly. Added: never dragged = name order for all 24. New tests: `tests/test_asset_order.py` (5, incl. a real drop on the panel), `tests/test_about.py` (3), `tests/test_app_icon.py` (5).

Full check on this machine (4 cores, no GPU), merged tree: pytest **202 passed, 2 skipped** (includes A's same-picture, cap and cancel tests); window 89/89; cp3 149/149 at 1.0 and 1.25; CLI A-G seed 7 all "verified: identical"; fake NVENC on an H.264 comp falls back to CPU and verifies (section 12). Not checked here: real Windows taskbar / shortcut / .exe icon, mail and browser links, a visual look at the About tab and the drag, GPU numbers (Dickson's rows 2.1-2.6).
### Report: fix round, empty tail hash on Windows (Build v0.5 A, 11 Dec 2026, evening IST)

Dickson's Windows run (BtbN master `ffmpeg.exe`, 16 cores, path with spaces): the 72 hashes of the original comp came back, but
the output tail came back with 0 hashes (rc 0) by both the seek and the select way, on the plain and the fast path, so every
render was re-made once for nothing. **Not reproduced here.** With the BtbN `ffmpeg-master-latest-linux64-gpl` build
(`N-129876-gaf226e2171-20261211`) on the 1080p ProRes speed-test export: select tail = 72 hashes, seek tail = 72, apt FFmpeg 6.1.1
select = 72. So the build alone is not the cause; the cause is something only seen on the Windows run (suspects left: the
Windows pipe / `communicate` loop, quoting, or the joined file itself being unreadable past the join there).
Changes (commit in the Desk message): `media.tail_hashes` reads the tail three ways in turn (seek, select, every frame sliced)
and takes the first that gives all frames; 0 frames (or a wrong count) is now "could not verify" (comp_verified = None, a warning
that says so), never "FAILED" and never a plain-path re-render; `render.log` gets `HASH ... returned 0 frames` with the command,
stdout and stderr, and `DIAG` lines (what FFmpeg decodes from the joined file, ffprobe counts, FFmpeg version).
`tests/test_verify_tail.py`: exact tail on FFmpeg from PATH (path with spaces), the same again with a second build when
`VFX_TEST_FFMPEG_ALT=<path to ffmpeg>` is set, and the zero-frames case. Ran: 2 passed with PATH FFmpeg; the ALT run was
done by hand (three commands above) because only that was allowed here. test_renders + test_verify_tail: 59 passed.
Next: Dickson runs `speed_test.bat` once on this commit and sends `render.log` (the `HASH` and `DIAG` lines).
