# Task card: Plan v0.4 (breakdown choices before each shot)

Type: Plan. Size: medium. No app code. Output: a spec, a design artifact, decisions closed with the owner.
Owner: film editor, not a programmer, on Windows; plain short words; decisions as pop-ups with the recommended option first.

Read first: README.md, docs/research-breakdowns.md, docs/plan-v0.4.md, docs/tasks/build-v0.3.md (sections 1 and 6),
breakdown_tool/app.py (GenerateDialog), breakdown_tool/settings.py, breakdown_tool/templates.py (how a plan is built).
v0.3 design canvas (style to follow): https://claude.ai/artifact/78FpVNAAFhRiGoSGAZLKuR

## Owner's decision so far (do not reopen)
Every research idea becomes a choice in the Breakdown options window before each render; nothing forced;
today's behaviour stays the default. Label bar wanted as an option, off by default.

## Do
1. Ask the owner, in pop-ups (up to 4 questions per pop-up, recommended option first), everything still open:
   which of the 12 ideas + 2 extras go into v0.4 versus later; default for each choice; whether "Random" is offered
   per choice; layout (main choices visible, rest under "More options" fold-out: recommended); whether choices are
   remembered per shot or globally; the card-stack style (large) now or later; label bar content and position.
2. Make ONE design artifact (Design canvas type) in the v0.3 dark graphite style (tokens in docs/tasks/build-v0.3.md 1.1):
   the new Breakdown options window, collapsed and expanded "More options" states, plus a small storyboard strip
   per new choice showing what the video does (teaser, side-by-side finale, slide/scale/dissolve, card stack, label bar,
   picture-in-picture, difference flash). Send the owner the link early, then refine with their feedback.
3. Write docs/tasks/build-v0.4.md: a Build card in the same shape as docs/tasks/build-v0.3.md: exact UI fields,
   defaults, settings.json keys, how each option changes templates.py/compositor.py behaviour, the test steps and
   screenshots required, the ZIP v0.4. Include the fix: Settings > Wipe look colour button clips the last hex digit.
   Keep the rule: the final comp is joined without re-encoding and hash-verified.
4. Near the end of the spec, a numbered section "Readings for the Desk": every point you interpreted rather than
   heard from the owner.

## When you stop
Commit and push to the branch this session is given (pull first; others push too; never force-push; no PR).
send_message to "@parent" with the commit id, the artifact link and a 5-line plain summary.
Tell the owner their next step is back in the chat named "VFX Breakdown Tool · Desk".
