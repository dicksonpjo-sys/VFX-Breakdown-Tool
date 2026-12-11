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

## 4. Report
Fill in below: branch, commit, every number from section 2, the list of files that differ from origin/main, and what you
could not test. Then message the Desk (now the 5th: session_01SRrqnSwcVcnL6tjTPnettw).

### Report
Branch `build-v0.5-ship` (from origin/main eb8b19a = 432a19b + docs only). Built 12 Dec 2026 by Build v0.5 B.
Full check (one run, this 4-core Linux machine): pytest **165 passed, 2 skipped**; `check_window` 89/89; `check_cp3` 149/149 at 1.0 and 1.25;
`check_projects` 17/17 x 10 runs, 0 aborts; CLI A-G seed 7 all "Final comp section verified: identical"; section-0 diff
(media, render, segments, compositor, effects, preview_file, cli, settings) **empty (0 bytes)**; `tools/check_ffmpeg.py` written, ways 1-5 (list) all "MATCHES comp: yes"
(5 of 5), joined.mov 48 frames, comp.mov 24.
Notes: `releases.json` v0.5 entry has only icon, About, drag (New) and the list-order change (Changed); no speed lines. `__version__` = 0.5.
`media.popen_flags()` and `media._run_hashes` do not exist on main, so check_ffmpeg uses `media._POPEN_FLAGS` and a Popen list like `media.frame_hashes`.
The "one string" variants (`list2cmdline`, shell=False) only work on Windows; on Linux the report says "skipped" for them. Speed lines are not in the ZIP recipe; check_ffmpeg is.
Not tested here: Windows (icon, shortcut, taskbar, links, the drag look, the string variants of check_ffmpeg).
Files that differ from origin/main:
- README.md
- VFXBreakdownTool.spec
- breakdown_tool/__init__.py
- breakdown_tool/app.py
- breakdown_tool/appicon.py
- breakdown_tool/assets/app_icon.ico
- breakdown_tool/assets/app_icon.png
- breakdown_tool/assets/developer.json
- breakdown_tool/assets/releases.json
- breakdown_tool/project.py
- breakdown_tool/projects.py
- breakdown_tool/templates.py
- breakdown_tool/ui/about.py
- breakdown_tool/ui/file_rows.py
- breakdown_tool/ui/filepanel.py
- breakdown_tool/ui/settings_parts.py
- breakdown_tool/ui/shotsettings.py
- breakdown_tool/ui/window_actions.py
- check_ffmpeg.bat
- docs/build-log.md
- docs/tasks/build-v0.5-ship.md
- run_windows.bat
- tests/plan_signature.py
- tests/test_about.py
- tests/test_app_icon.py
- tests/test_asset_order.py
- tests/test_check_ffmpeg.py
- tests/test_clean_equals_v03.py
- tests/test_zip.py
- tools/build_handover_zip.py
- tools/check_ffmpeg.py


## 5. Fix round 1 (written by the Desk, 5th, 12 Dec 2026 02:37 IST) — Build v0.5 B, same branch `build-v0.5-ship`
Dickson tested test ZIP 3 on Windows: row 3 (drag) **failed** ("Unable to move the files in the assets"). He asked for
look changes, designed and picked in Plan v0.5 UI. On his yes (pop-up, 02:37 IST) this round **starts before** his rows 1, 2
and 4 are in; the Desk adds anything they turn up as item (e) before test ZIP 4. Section 0 still holds: the section-0
diff must stay empty (no render, video or final-comp change).
Read also: `docs/tasks/plan-v0.5-ui.md` (section "UI items for the v0.5 fix round", U1-U6, rows R1-R4) and the design
page https://claude.ai/artifact/UKQf86EiKZes6QpaVC5yH4 (source `docs/design/v0.5-ui/`). Get both with
`git checkout origin/claude/great-babbage-49sell -- docs/tasks/plan-v0.5-ui.md docs/design/v0.5-ui`.

(a) **Drag works with a real mouse on Windows.** Find why a real drag does nothing: the row's mousePressEvent /
    mouseMoveEvent must start a QDrag once the move passes QApplication.startDragDistance(); the list/panel must
    accept in dragEnterEvent and dragMoveEvent (not only dropEvent) with the same mime type; check no child widget
    (label, thumbnail, QListWidget viewport) swallows the press or the move. Write down the cause in the Report.
    Test that does not depend on Windows: drive it with QTest mouse press / move / release on the real row widgets (no
    synthetic QDropEvent); if Qt offscreen cannot run a nested QDrag loop, test the press/move path up to QDrag.exec and
    the accept path separately, and say so. Order saved and the reveal order follows (as row 3).
(b) **U1-U6** exactly as written in plan-v0.5-ui.md, each with its offscreen check. U4 (one row: Add… / A–Z order /
    Open folder) replaces the old "buttons cut off" item. Row 3's text "Reset to name order" becomes "A–Z order".
(c) **U5 accepted by the Desk:** add its two lines to the v0.5 entry of `releases.json`, plus "New: Closing asks to save
    when something is not saved." and "Changed: Shorter Assets buttons; the project box shows the folder name."
(d) **Close pop-up (Dickson, by pop-up: ask only if unsaved).** Clicks keep saving at once as today. On close, if the
    project has changes not yet written by Save project (list them in the Report: what does Project.save write that is
    not autosaved?), or a render is running, show a pop-up: title "Save changes?", text naming the project, buttons
    **Save**, **Don't save**, **Cancel** (Save is the default, Esc = Cancel). Save = save_project then close; Don't save =
    close without saving (a running render is cancelled as today); Cancel = stay open. Nothing unsaved and no render =
    close at once, no pop-up. On the Projects page with no project open: no pop-up. Checks offscreen: all three buttons
    and the no-pop-up case (patch QMessageBox), and that check_projects stays 10/10.
(e) Dickson, 02:38 IST: ZIP 3 rows 1 (icon) and 2 (About) work; nothing to add. Row 4 (check_ffmpeg) he runs tomorrow; it does not block this round.

Checks: section 2 in full once at the end, plus the new tests. Dickson's rows for test ZIP 4: row 1, row 2 (About now
opens from the Settings menu, own window), row 3 (drag with a real mouse; "A–Z order"), R1-R4 of plan-v0.5-ui.md, and
row 5: change the asset order of a shot without saving the project, close the tool: the pop-up asks; Cancel keeps it open.
Report in "### Report 2" below; message the Desk at session_01SRrqnSwcVcnL6tjTPnettw (not the 4th Desk).

### Report 2
(not yet)
