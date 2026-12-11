# Build card: v0.5 ship = v0.4 + app icon + About + drag-to-reorder (no speed code)

Written by the Desk, 12 Dec 2026 00:15 IST. Dickson's decision (pop-up, after two failed speed tests on his PC):
"v0.4 + icon, About, drag", speed work parked as v0.6; one-run FFmpeg diagnostic included in the ZIP.
Size: **medium**. Chat: Build v0.5 B (it wrote 4.9-4.11). Branch: **`build-v0.5-ship`**, started from **`origin/main`** (432a19b, v0.4).

## 0. Rules that do not move
- The render path is v0.4's, byte for byte: `breakdown_tool/media.py`, `render.py`, `segments.py`, `compositor.py`,
  `effects.py`, `preview_file.py`, `cli.py` and `settings.py` keys stay as on `origin/main`. No `parallel.py`, no `accel.py`,
  no `speed_test`, no `-threads`, no chunking, no GPU probe, no new verify code, no `fast_encoding` setting.
  Check: `git diff origin/main -- breakdown_tool/media.py breakdown_tool/render.py breakdown_tool/segments.py breakdown_tool/compositor.py breakdown_tool/effects.py breakdown_tool/preview_file.py breakdown_tool/cli.py` is **empty**.
- Everything else in CLAUDE.md (offline, untouched comp, no text in the video) as before.

## 1. What goes in (port from `build-v0.5-b` at 1cac414; cherry-pick or copy, your choice, but nothing from section 0's files)
1. **App icon** — card `build-v0.5.md` item 4.9 (assets are in commit 3252bc9 on `claude/great-babbage-49sell`; `tests/test_app_icon.py`).
2. **About tab in Settings** — item 4.10 (`ui/about.py`, `assets/releases.json`, `assets/developer.json`, `tests/test_about.py`).
   `__version__ = "0.5"`. **Rewrite the v0.5 entry of `releases.json`**: only the icon, the About section and drag-to-reorder
   (New) and "Changed: assets are revealed in the order of the list"; **no speed, GPU or Fine-tune Speed lines**.
3. **Drag to reorder assets** — item 4.11 (`projects.py` apply_order/move_name, `project.py` `load_shot(asset_order=)`,
   `templates.py` throwaway shuffle, `ui/filepanel.py`, `ui/file_rows.py`, `window_actions`, `tests/test_asset_order.py`,
   `plan_signature.py` argument + `test_clean_equals_v03` fed v0.3's order). Note: `templates.py` changes only the shuffle line.
4. **`check_ffmpeg.bat` + `tools/check_ffmpeg.py`** (new, Desk-specified): one double-click, about 30 s, writes
   `ffmpeg_check.txt` next to the bat and prints "Done: send ffmpeg_check.txt to the Desk". Offline. It must not import
   anything that changed since v0.4 beyond `media.ffmpeg()`/`ffprobe()`/`popen_flags()`. What it writes, each with the exact
   command, return code, stdout and stderr:
   a. `ffmpeg -version` and `ffprobe -version` (first lines), `sys.platform`, `os.cpu_count()`.
   b. Makes in a temp folder a 24-frame 1920x1080 ProRes HQ `part.mov` and a 24-frame `comp.mov` from `testsrc2`
      (lavfi), `-c:v prores_ks -profile:v 3 -pix_fmt yuv422p10le -vendor apl0 -r 24 -video_track_timescale 12288`, then
      `joined.mov` = concat demuxer `-c copy -map 0:v:0 -an -movflags +faststart` of both (same flags as `media.concat_copy`).
   c. `ffprobe -count_frames` frame counts of comp.mov and joined.mov.
   d. framemd5 of comp.mov, all frames (the "original" hashes), count + the hashes.
   e. framemd5 of joined.mov **five ways**, each as a Popen **list** exactly like `media._run_hashes` (text=True, popen_flags):
      1. `-vf select='between(n\,24\,47)',setpts=N/FRAME_RATE/TB` (v0.4's way, as the tool spells it);
      2. `-vf select=between(n\,24\,47),setpts=N/FRAME_RATE/TB` (no quotes);
      3. `-vf select=gte(n\,24)` (no setpts);
      4. `-ss 0.979167 -i joined.mov -frames:v 24` (the seek way);
      5. all frames, then the last 24 (the all-frames way).
      For each: count, the hashes, and **"MATCHES comp: yes/no"** against d. Then the same five once more with the
      command passed as **one string** (`shell=False`, `subprocess.list2cmdline`), to separate quoting from filter behaviour.
   f. `ffmpeg -v info -i joined.mov -f null -` stderr (decoder, frame count, any warning).
   g. (added by the Desk, Lane A's hypothesis) **Where does the comp start?** framemd5 of joined.mov, all frames: report the
      total frame count, the frame count of part.mov decoded on its own (expected 24), and the **position of the first
      comp hash inside the joined list** (expected 24; "not found" if absent), plus whether the next 24 match in order.
      Also encode part.mov a second time the way the tool does it (rawvideo rgb24 piped on stdin, `-r 24/1` before and after
      `-i -`, 24 frames of testsrc2 drawn with numpy) and report its decoded frame count (expected 24; an off-by-one here is
      the finding).
   Test: on Linux the file is written and ways 1-5 all say MATCHES comp: yes.
5. `VFXBreakdownTool.spec` datas + `tools/build_handover_zip.py`: include `breakdown_tool/assets`, `check_ffmpeg.bat`,
   `tools/check_ffmpeg.py`; `tests/test_zip.py` asserts them. **Remove** `speed_test.bat`/`tools/speed_test.py` from the recipe
   (they are not on this branch).
6. README: icon, About, drag-to-reorder, check_ffmpeg.bat (one line each). No speed text.

## 2. Checks (one full run at the end)
pytest (all), `tools/check_window.py`, `tools/check_cp3.py` at 1.0 and 1.25, CLI A-G seed 7 on the test shot all
"verified: identical", `tools/check_projects.py` 10/10, the section-0 diff empty, `python tools/check_ffmpeg.py` written.

## 3. Dickson's rows (Windows)
1. Run `run_windows.bat` once. Desktop shortcut, title bar and taskbar show the amber split-frame icon.
2. Settings -> About: icon, v0.5, the v0.5 notes on top, the developer card; Instagram and the email open outside the app.
3. A shot with 3+ assets: drag the last asset to the top, QUICK PREVIEW: it is revealed first; close and reopen: order kept;
   "Reset to name order" restores it.
4. (Any time) double-click `check_ffmpeg.bat`, send `ffmpeg_check.txt` to the Desk.

## 3b. For v0.6 (not this card)
Lane A's second suspect: the comp's hashes and the export's tail must go through the same decode path (no `-hwaccel` in
`frame_hashes`, ever). v0.6's card inherits this line.

## 4. Report
Fill in below: branch, commit, every number from section 2, the list of files that differ from origin/main, and what you
could not test. Then message the Desk (session_01SRrqnSe7HAbzEAyxNNjqVh).

### Report
(not yet)
