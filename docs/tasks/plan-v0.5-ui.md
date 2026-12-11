# Task card: Plan v0.5 UI (button-like steps, a Settings menu, About folded)

Written by the Desk (5th), 12 Dec 2026 02:03 IST, on Dickson's ask (12 Dec 2026, mid-test of v0.5 test ZIP 3).
Type: Plan. Size: medium. Model: Opus class, medium effort. Branch: `spec-v0.5-ui` (push there; the Desk merges).
Owner: Dickson, a film editor who does not code, on Windows. Plain words. Decisions by pop-up, recommended first.

## Read first
CLAUDE.md and its list; `docs/tasks/build-v0.5-ship.md` (the v0.5 ship card, built at `build-v0.5-ship` 44df4d2);
the approved prototype https://claude.ai/artifact/LQ3fvxiXjhVnEC3NLR8f89 (source `docs/design/`; read the artifact
first). Code is on `origin/build-v0.5-ship` (read it with `git show origin/build-v0.5-ship:<path>`); search only
`breakdown_tool/ui/` (shotsettings.py, settings_parts.py, about.py, window_chrome.py) and the style sheet in
`breakdown_tool/app.py`. Do not read large files whole. You may run the window offscreen
(`QT_QPA_PLATFORM=offscreen`) on that branch to take screenshots of today's look.

## What Dickson asked (12 Dec 2026; his words summarised by the Desk)
1. **The steps look like plain text.** "Step 1 · Pick a preset" and "Step 2 · Or change any choice" in the SHOT
   SETTINGS column read as text only. Make the step area look and act like buttons/tabs (clearly clickable).
2. **A Settings menu next to File** in the menu bar.
3. **About shows only the 3 most recent updates**; older ones are collapsed (click to open).
4. He asked for research on UI and UX design, and to be told **how he can make small adjustments like these**
   himself in future (plain words: what to ask, where, what it costs).

## Decisions already made by Dickson (12 Dec 2026 by pop-up)
- These go into the **v0.5 fix round** (with the drag-to-reorder fix and the cut-off Assets buttons): one test ZIP 4.
  So keep it small: no new features beyond items 1-3; nothing that changes the video or the render.
- **What goes in Settings: you propose** (e.g. About, app-wide preferences vs per-shot settings); he picks.

## Your job
1. Short research (desktop apps, dark UIs, Qt): how good tools show steps (segmented control, numbered tabs, stepper),
   what a Settings menu usually holds, how release notes fold. Keep it to what helps choose; cite 3-5 sources.
2. Draw **today beside proposed** on the prototype (new version of the artifact, or a new page that links it): 2 or 3
   options for the steps, the Settings menu contents, the folded About. Must still fit 1366x768 with no scroll bar,
   and fix the three Assets buttons cut off at his width (the "Reset to name order" button) if the layout touches it.
3. Ask Dickson his choices by pop-up (up to four at a time, recommended first).
4. Write a **"UI items for the v0.5 fix round"** section below: each item numbered, exact (widget, text, sizes,
   colours from the existing style sheet), with a check the Build chat can run offscreen and a row Dickson can tick.
5. A short **"How to ask for small look changes"** note for Dickson (which chat, what to say, a screenshot helps,
   cost small/medium) for `docs/about-dickson.md` or `docs/desk.md`; the Desk will place it.

## Do not
Write app code; change the render, the video or the final comp path; start v0.6 (speed) work.

## UI items for the v0.5 fix round (written by the Plan chat, 12 Dec 2026 02:20 IST)

Design page (today beside proposed, Dickson's picks marked): https://claude.ai/artifact/UKQf86EiKZes6QpaVC5yH4
(source `docs/design/v0.5-ui/`). Dickson's picks, 12 Dec 2026: steps **Option A** (clicked on the page, 02:13 IST),
Settings menu **Fine-tune + small screen + About**, About fold **one "Older updates (n)" row**, Assets buttons **two rows**, changed by Dickson at 02:30 IST to **option B: one row, shorter words**.
Nothing here touches the render, the video or the final comp path. Colours are the tokens in `breakdown_tool/app.py`
(ACCENT #f0a62b, ON_ACCENT #1a1205, INPUT_BG #1e1f22, BORDER #36373c, TEXT #e4e5e8, TEXT_2 #a0a3ab, tile-on #2e2a22).

**Readings today** (offscreen, `build-v0.5-ship` 44df4d2, window 1366 x 696): Shot settings column 534 px; label
"Step 2 · Or change any choice" is cut to "…any choi"; the Assets buttons get 83 px each but need 91 / 145 / 97 px
("Add files…" / "Reset to name order" / "Open folder"); About lists 3 releases (0.5, 0.4, 0.3).

### U1. Steps look like buttons (Option A) — `ui/shotsettings.py`, `ui/settings_parts.py`
1. Step 1 row: replace the label "Step 1 · Pick a preset" by a number box + text: QLabel "1", 20 x 20, `role="badge_s"`
   (amber #f0a62b, text #1a1205, bold 11 px, radius 5, centred) — the same look as the Plate / Assets / Final comp chips;
   then QLabel "Pick a preset" bold. Hint "one click sets everything below" and the preset pill stay as they are.
2. Step 2 row: number box "2" (as above) + QLabel "Or change any choice" bold, margin-right 6 px, then the switch bar.
3. Switch bar: a QFrame `#segbar`, background #1e1f22, border 1px #36373c, radius 7 px, inner margin 2 px, spacing 2 px,
   holding the tab buttons; then a stretch. The row's old bottom line (`QFrame#tabwrap` border-bottom) goes; row height 34.
4. TabButton paint (height 26, radius 5, text 12 px, width = bold text width + 24): off = no fill, text #a0a3ab normal;
   under the mouse = fill #2c2d32, text #e4e5e8; open = fill #2e2a22, 1 px border #f0a62b, text #e4e5e8 bold.
   No amber underline any more. Pointing-hand cursor stays. "Add-ons · N on" text keeps updating as today.
5. About leaves the bar: `TAB_LABELS` = Style & speed, Wipe, Add-ons. A saved `settings_tab == "about"` opens Style & speed
   (the existing fallback in `show_tab` already does this; keep it).
   Check (offscreen, 1366 x 696, scale 1.0 and 1.25): the Step 2 label's width >= its sizeHint (not cut); the step-2 row's
   sizeHint width <= the column's inner width; exactly 3 tab buttons; clicking each shows its page and only that button is
   "on"; no scroll bar (cp3 rule) on every tab.

### U2. Settings menu — `ui/window_chrome.py`
1. Menu bar order: **File, Settings, Help**. File loses "Fine-tune numbers" and one of its two separators
   (File = New project, Open project, Save project, Add shot, separator, Quit).
2. Settings menu, in this order:
   - "Fine-tune numbers…" with shortcut Ctrl+, -> `open_fine_tune` (moved, not copied: one place only).
   - separator
   - a disabled item "When the screen is too small" (shows in TEXT_3 by the existing `QMenu::item:disabled` rule)
   - two checkable items in one exclusive QActionGroup: "Scroll the Shot settings column" (value "scroll") and
     "Shrink the whole window" (value "shrink"). The tick follows `self.st.small_screen` (set on the menu's aboutToShow).
     Choosing one does what Fine-tune's OK does for that field: `self.st.small_screen = value; contract.save(self.st);
     self.fit_screen()`. The Fine-tune dialog's own small-screen box stays (same setting, both stay in step).
   - separator
   - "About VFX Breakdown Tool…" -> a modal QDialog, title "About VFX Breakdown Tool", 560 x 600, holding
     `build_about_page()` and one "Close" button (bottom right, ghost kind). It fits a 1366 x 768 screen.
3. Help keeps "How it works" unchanged.
   Check: menu titles == ["File", "Settings", "Help"]; "Fine-tune numbers" appears in Settings only; picking "Shrink…"
   sets `st.small_screen == "shrink"` and saves it (re-open the shot: still shrink), the Fine-tune box shows the same value;
   About dialog opens, shows the version label "v0.5" and closes with Close.

### U3. About: 3 newest updates open, older folded — `ui/about.py`
1. Show the first 3 entries of `releases()` (newest first) as today.
2. If there are more than 3: under them one full-width button, ghost kind, height 30, text left-aligned
   "▸ Older updates (n)" (n = the number of older entries). Click: the older entries show below it (same look as the
   others) and the text becomes "▾ Older updates (n)"; click again hides them. It starts closed every time the About opens.
   With 3 or fewer entries there is no fold row (so today, with 0.5 / 0.4 / 0.3, Dickson sees no change until v0.6).
   Check: with the real releases.json: 3 release labels, no fold row. With a test list of 5 releases: 3 labels visible,
   row text "▸ Older updates (2)", after a click 5 visible and "▾", after a second click 3 visible.

### U4. Assets buttons in one row, shorter words (Option B) — `ui/filepanel.py` (the Assets panel only)
Changed by Dickson, 12 Dec 2026 02:30 IST: option B (one row, short text), not two rows.
1. One row, same order and actions as today: **"Add…"** (was "Add files…"), **"A–Z order"** (was "Reset to name order";
   the dash is an en dash U+2013), **"Open folder"**; then a stretch. Spacing 6 px (was 8). Ghost kind, height 26,
   side padding `0 10px` on these three only (was 14 px from the style sheet).
   Tooltips (hover text, not drawn in any video): "Add files…" on Add…, "Put the assets back in name order" on A–Z order.
2. Measured with the app's style sheet at scale 1.0: 56 + 78 + 89 + 2 x 6 = 235 px, room about 266 px. (With today's
   14 px padding it would be 263 px: too tight, hence the 10 px.)
   Check (1366 x 696, scale 1.0 and 1.25): every visible button in the Assets panel has width >= its sizeHint width,
   all three on one row (same y); no scroll bar outside the asset list.

### U6. Left panel project box: folder name only, full path on hover (Option B) — `ui/sidebar.py`
Asked by Dickson 12 Dec 2026 ("the left panel looks congested, the project save location area"); picked option B by
pop-up (the page's pick button did not save). Panel width stays 176 px; only the project box changes.
1. Box `#projectbox`: inner margins 10, 8, 10, 8 (was 8, 6, 8, 6); spacing 4 between its lines (was 0).
2. Line 1: the project name, ElidedLabel, bold, 13 px (as today, one size up).
3. Line 2 (replaces the middle-cut full path): one ElidedLabel, 11 px, elided at the end, rich text
   `<span style="color:#74777f">Saved in</span> <parent folder name>` with the name in #a0a3ab. The parent folder is the
   folder that holds the project folder (`Path(proj.path).parent.name`; if empty, the drive, e.g. "D:\").
   No project: line 2 stays "Create or open one below".
4. Hover (tooltip, never drawn in a video): the whole box shows the full path with Windows separators
   (`QDir.toNativeSeparators(str(proj.path))`). No project: no tooltip.
5. 12 px between the box and the New / Open / Save row (layout spacing 8 + 4 extra); the row itself is unchanged.
   Check (1366 x 696, scale 1.0 and 1.25): with the test project, line 2 text is "Saved in <parent name>" and is not
   elided for a parent name up to 16 characters; the box's toolTip equals the native full path; the name label is not
   elided for "ANT_SPOT"; no scroll bar anywhere (cp3 rule); the shots list keeps at least 200 px height.

### U5. Release notes (suggestion; the Desk decides)
Add to the v0.5 entry of `releases.json`: "Changed: The two steps in Shot settings look like buttons." and
"New: A Settings menu next to File, with Fine-tune, the small-screen choice and About."

### Dickson's rows (test ZIP 4)
- R1. Shot settings: the amber 1 and 2 boxes and the bar Style & speed | Wipe | Add-ons look like buttons; the one under
  the mouse lights up; clicking each opens it.
- R2. Menu bar File | Settings | Help: Settings holds Fine-tune numbers, the small-screen choice and About; About opens in
  its own window and shows the newest updates.
- R3. Assets panel: "Add…", "A–Z order" and "Open folder" sit on one row, fully readable at your window size; A–Z order
  puts the assets back in name order.
- R4. Left panel: the project box shows the project name and "Saved in <folder>" with room to breathe; resting the mouse
  on it shows the full path.

## How to ask for small look changes (note for Dickson; the Desk places it in `docs/about-dickson.md`)

- **Where:** tell the **Desk** chat. One message is enough: "Look change: …". The Desk sends it to the Design chat
  (draws today beside proposed, you pick on the page or by pop-up), then to a Build chat in the next fix round.
- **What to say:** which panel (e.g. "Shot settings", "Assets panel", "menu bar"), what bothers you ("looks like text",
  "cut off", "too small"), and what you would like ("should look like a button"). You do not need the exact fix.
- **A screenshot helps most:** Windows key + Shift + S, drag around the spot, paste it into the chat. Mark it if you like.
- **Cost:** one or two small changes like this round = **small to medium** (a design page and a short build). Several
  changes at once in one round costs less than one at a time. Changes to what the video does are never "small".
- **When:** look changes wait for the next fix round or release, so a build that is being tested is not disturbed.

## Report (filled in by the Plan chat)

12 Dec 2026 02:22 IST, Plan v0.5 UI. Branch `spec-v0.5-ui`.
- Research (sources on the design page): NN/g Tabs used right; Microsoft Selector bar; Apple Segmented controls;
  Microsoft Win32 Menus guide; NN/g Accordions on desktop.
- Design page https://claude.ai/artifact/UKQf86EiKZes6QpaVC5yH4 (source `docs/design/v0.5-ui/`; links the v0.4 prototype;
  page has a small database only for the step pick: `picks/steps` = option A).
- Dickson's picks: steps Option A (on the page), Settings menu = Fine-tune + small screen + About (About leaves the tabs),
  About fold = one "Older updates (n)" row, Assets buttons = option B, one row "Add…" / "A–Z order" / "Open folder"
  (Dickson changed it from two rows at 02:30 IST; measured 235 of ~266 px with 10 px padding). Later (02:33 IST) Dickson asked for the crowded left-panel project box: option B -> U6, row R4.
  Spec items U1-U4, U6 (+ U5 suggestion) and rows R1-R4 above.
- Readings (offscreen on `build-v0.5-ship` 44df4d2, 1366 x 696): Step 2 label cut; Assets buttons 83 px each vs 91/145/97 needed.
- Not done: no app code (as the card says). Not measured: Option A's real fit in Qt (estimated ~430 of 510 px from text
  widths); the Build check in U1 proves it. The drag-to-reorder fix is not in this card (Desk's fix round item a).

