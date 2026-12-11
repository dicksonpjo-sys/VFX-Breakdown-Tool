# Board — now

Written by the Desk only, rewritten every session. Last written 11 Dec 2026 14:33 IST.

## Your next step

**Choose which Desk chat continues** (the pop-up in the chat you are reading). Two chats carry the name
`VFX Breakdown Tool · Desk`; only one may. After that, the kept Desk's next step is below.

For the next Desk:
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

1. Which Desk chat continues (pop-up).
2. Dickson's own test of the 11 Dec build on his real shot: are the wipes visible now? (He reported invisible
   wipes with full-frame PNG layers on 11 Dec morning; the fix is pushed, untested on his PC.)
3. The artist's install test of the v0.3 ZIP (the other Desk made a form for the report; say "check the report"
   there once it is in).
4. Yes or no to merging the branch `claude/great-babbage-49sell` (v0.3 + the 11 Dec fixes) into main.
5. Whether assets can be exported from Nuke with alpha (`docs/open-questions.md`).

## The chats

| Chat | State | Doing |
|---|---|---|
| `VFX Breakdown Tool · Desk` (session 01SRrqnUdXcfVBhTVq74cJuT, the original build chat) | open, over its renewal size | Set up the method pages; waiting for Dickson's choice |
| `VFX Breakdown Tool · Desk` (session 01SRrqnRUL8q9PDAtTxKyVdC, started 10 Dec 20:45 UTC) | idle | Ran v0.3 build, research, v0.4 plan; waiting on the artist's form |
| `VFX Breakdown Tool_Plan v0.4` | idle, done | Spec pushed; can be archived |
| `VFX Breakdown Tool_Plan research v1` | idle, done | Report pushed; can be archived |
| `VFX Breakdown Tool: Windows install troubleshooting` | idle | Pre-Desk support chat; can be archived once v0.3 is on Dickson's PC |

Archived: `VFX Breakdown Tool_Build v0.3`. Do not start work in an archived chat; ask the Desk.

## Where to see it

- On Dickson's PC: `D:\01 VFX STUDIO CONSOLE\VFXBreakdownTool`, `run_windows.bat` (v0.1 code; v0.3 ZIP not yet installed there).
- Handover ZIP: rebuild with `python tools/build_handover_zip.py` (143.6 MB, not committed).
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
