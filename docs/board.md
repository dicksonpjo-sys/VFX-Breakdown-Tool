# Board — now

Written by the Desk only, rewritten every session. Last written 11 Dec 2026 14:35 IST.

## Your next step

**Open the chat named `VFX Breakdown Tool · Desk`** (the fresh one started 11 Dec 14:35 IST) and tell it the
result of your real-shot test: are the wipes visible now?

For the next Desk:
- 11 Dec 2026 14:35 IST: the Desk started 10 Dec 20:45 UTC renewed itself (293k tokens, over the 150k
  setting) right after Dickson chose it as the one Desk. It is renamed `VFX Breakdown Tool · Desk (10-11 Dec, closed)`.
  Artist test form (db, collection `reports`, empty at 14:35 IST): https://claude.ai/artifact/HG3JnMMCCm4QEYjdGPckWa
  Read it with ArtifactData `list` on `reports` when Dickson says "check the report". It only opens for people in
  Dickson's organisation; if the artist is outside it, make a file-based version (Forms chat).
  Plan v0.4 and research chats are done but their work is not on main, so they stay until the merge.
- 11 Dec 2026 14:33 IST: the Desk method pages (this board, handoff, chats, desk, build plan, cards README, recap) were
  added by the original build chat, which found afterwards that a second Desk (started 10 Dec 20:45 UTC from the
  troubleshooting chat) had already built v0.3 and planned v0.4 without these pages. Both histories are now in
  the repo. The original chat also pushed on 11 Dec: `render.log`, strict frame-count checks after the join,
  dimmed/desaturated "before" side and a glow edge line so wipes read between near-identical layers, a Settings
  button beside GENERATE, a step-by-step README install section. These must be kept by the v0.4 build (they
  do not change `plan.summary()`, so test 6.1 of the v0.4 card still holds).
- 10 Dec 2026 (IST 02:xx on 11 Dec): v0.3 built and Desk-checked (`docs/tasks/build-v0.3.md` section 6);
  v0.4 planned and approved (`docs/plan-v0.4.md`, `docs/tasks/build-v0.4.md`). v0.3 not yet merged to main.
- **Rule change by Dickson (10 Dec):** the brief said no text in the video; he chose a label bar "as an option,
  off by default", breakdown part only. Written into `docs/desk.md` rules and the build plan.

## Waiting on you

1. Dickson's own test of the 11 Dec build on his real shot: are the wipes visible now? (He reported invisible
   wipes with full-frame PNG layers on 11 Dec morning; the fix is pushed, untested on his PC.)
2. The artist's install test of the v0.3 ZIP (the other Desk made a form for the report; say "check the report"
   there once it is in).
3. Yes or no to merging the branch `claude/great-babbage-49sell` (v0.3 + the 11 Dec fixes) into main.
4. Whether assets can be exported from Nuke with alpha (`docs/open-questions.md`).

## The chats

| Chat | State | Doing |
|---|---|---|
| `VFX Breakdown Tool · Desk (11 Dec 2026, closed)` (the original build chat) | closed | Set up the method pages; handed over to the Desk below |
| `VFX Breakdown Tool · Desk (10-11 Dec, closed)` | closed | Ran v0.3 build, research, v0.4 plan, made the artist form; renewed 11 Dec 14:35 IST |
| `VFX Breakdown Tool · Desk` (started 11 Dec 14:35 IST) | open, THE Desk | Waiting on Dickson's test and the artist's form |
| `VFX Breakdown Tool_Plan v0.4` | idle, done | Spec pushed; can be archived |
| `VFX Breakdown Tool_Plan research v1` | idle, done | Report pushed; can be archived |
| `VFX Breakdown Tool: Windows install troubleshooting` | idle | Pre-Desk support chat; can be archived once v0.3 is on Dickson's PC |

Archived: `VFX Breakdown Tool_Build v0.3`. Do not start work in an archived chat; ask the Desk.

## Where to see it

- On Dickson's PC: `D:\01 VFX STUDIO CONSOLE\VFXBreakdownTool`, `run_windows.bat` (v0.1 code; v0.3 ZIP not yet installed there).
- Handover ZIP: rebuild with `python tools/build_handover_zip.py` (143.6 MB, not committed).
- Artist test form: https://claude.ai/artifact/HG3JnMMCCm4QEYjdGPckWa
- Designs: v0.1 https://claude.ai/artifact/Ha9erc6qX9tVRASjssiuDD · v0.3 https://claude.ai/artifact/78FpVNAAFhRiGoSGAZLKuR · v0.4 https://claude.ai/artifact/WKSidgZbgLNSW8yTXWksMx
- Code: https://github.com/dicksonpjo-sys/VFX-Breakdown-Tool/tree/claude/great-babbage-49sell

## Tasks

| Card | Chat | State |
|---|---|---|
| `docs/tasks/build-v0.3.md` | Build v0.3 (archived) | done, Desk-checked, awaiting Dickson's and the artist's test, then merge |
| `docs/tasks/plan-v0.4.md` | Plan v0.4 | done |
| `docs/tasks/build-v0.4.md` | (not started) | ready to hand out after v0.3 is merged |

## Coming after that

v0.4 build (large). Then v0.5 candidates parked in `docs/plan-v0.4.md` (dissolve, asset order, card stack...),
and the brief's Phase 3 (placement, frame pick). The full list is in `docs/build-plan.md`.
