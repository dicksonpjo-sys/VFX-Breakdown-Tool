# Task card: Plan v0.5 (speed: preview and final render as fast as possible)

Written by the Desk (3rd), 11 Dec 2026 18:48 IST, on Dickson's ask ("Can u run the plan parallelly").
Type: Plan. Size: medium. Model: Opus class, medium effort. Branch: `spec-v0.5` (push there; the Desk merges).
Owner: Dickson, a film editor who does not code, on Windows. Plain words. Decisions by pop-up, recommended first.

## Read first
CLAUDE.md and its list; `docs/build-plan.md` section "v0.5 — speed" (Dickson's words and the Desk's outline);
`docs/open-questions.md` (GPU unknown, EXR comps?). v0.4 is being finished on other branches at the same time: work
from `origin/build-v0.4-d` (the joined v0.4 code; fetch it, do not edit it). Search code, do not read large files whole:
`render.py`, `compositor.py`, `effects.py`, `preview_file.py`, `cli.py`, the RenderWorker in `breakdown_tool/ui/`.

## Dickson's goal (11 Dec 2026)
"Generate the preview and the final render as fast as possible." "Make use of system resources, not completely, maybe
60 to 70 %." GPU acceleration welcome. He does not know his or the artist's GPU; comps are mixed (ProRes, H.264/H.265,
maybe EXR). The tool must auto-detect and fall back.

## The job
1. **Measure first.** On `origin/build-v0.4-d` in a scratch worktree, render the test shot (`tools/make_test_shot.py`)
   at 1280x720 and at 1920x1080 (and 3840x2160 if time allows), as preview and as export, ProRes and H.264 comps. Time each
   stage (decode, draw frames, encode, join, verify). Table of seconds and % per stage. This cloud has no GPU: say so.
2. **Plan the speed-ups** in order of gain per risk: multi-core frame drawing (process pool or chunked ffmpeg segments
   joined losslessly), a resource cap (default about 65 % of logical cores, a Fine-tune setting, also passed to ffmpeg
   `-threads`), GPU encode (NVENC / QSV / AMF probed by a 1-frame test encode at start, CPU fallback, only for codecs
   the GPU can make; ProRes stays CPU), hardware decode (`-hwaccel auto`, fallback), and only if needed, GPU drawing
   (new dependency: ask). Estimate each gain from the measurements.
3. **Rules that do not move:** offline; final comp joined with `-c copy` and hash-verified; export codec, resolution,
   fps from the comp; output identical in look whatever the speed path (a test: same seed on CPU path vs fast path gives
   the same `plan.summary()` and frames within a tiny tolerance for lossy GPU codecs; say the tolerance).
4. Ask Dickson by pop-up only what he can answer (cap default, whether the window shows "GPU: NVIDIA found" etc.).
   EXR comps: write what would be needed as an open question; do not decide.
5. Write `docs/tasks/build-v0.5.md`: checkpoints, check targets from the measurements, about three Dickson rows each
   (needing no files he has to prepare: use the built-in stand-in or a shot the tool makes), rollback, sizes, lanes if
   parts are independent. Numbered "Readings for the Desk" at the end.

Decide nothing open: pop-ups. No app code. Do not touch v0.4 branches.

## Done when
`build-v0.5.md` and the measurement table pushed on `spec-v0.5`; Report filled; message the Desk
(session `session_01SRrqnUhwGjK2S1JuBifcpk`).

## Report (filled in by the Plan chat)
Plan v0.5, 11 Dec 2026 19:01 IST, branch `spec-v0.5`.

- **Measured** (`docs/v0.5-measurements.md`) on `origin/build-v0.4-d` 476d0b5 in a scratch worktree, cloud machine with
  4 cores and **no GPU** (none to measure; GPU gains are estimates). 12 runs: 720p / 1080p / 4K x ProRes / H.264 comp x
  preview / export. 1080p ProRes export 25.3 s = drawing 41 %, encoding 35 %, decode 11 %, verify 11 %, join 1 %.
  4K ProRes export 82.7 s (drawing 52 %). Previews: decode 32-42 % (full-size decode then shrink). All exports verified.
- **Findings:** drawing is single-threaded float maths over the whole frame; computing only the edge strip is 28x faster
  on a 4K hard wipe and bit-identical. `prores_ks` costs 6x more than `prores_aw` (53 dB apart). Separately encoded chunks
  join losslessly (ProRes, H.264, H.265). FFmpeg already uses 100 % of cores to encode, so the cap alone does not speed up.
- **Dickson's decisions (pop-up):** 65 % of cores (setting); speed line in Fine-tune; GPU export encoding with an off
  switch; low priority; `prores_aw` under the same switch.
- **Card:** `docs/tasks/build-v0.5.md`: CP1 CPU speed (large: strip drawing, chunked multi-process render, overlap,
  early comp hash, small preview decode, priority, `--plain` / `--timings`, `speed_test.bat`), CP2 GPU + window (medium:
  probe, NVENC/QSV/AMF, `prores_aw`, hw decode, Fine-tune line and switches, CPU fallback). Two lanes possible.
  Check targets (this machine, C = 3): 1080p ProRes export 25.3 -> 12 s or less, 4K ProRes 82.7 -> 40 s, 1080p
  preview 4.2 -> 2.5 s. Dickson rows: 3 per checkpoint, need no files. 13 readings for the Desk.
- **Not decided:** EXR comps, written as needs in the card section 9 and in `docs/open-questions.md`. No app code changed;
  no v0.4 branch touched.
