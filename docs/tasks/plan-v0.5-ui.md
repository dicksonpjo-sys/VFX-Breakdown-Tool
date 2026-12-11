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

## Report (filled in by the Plan chat)
