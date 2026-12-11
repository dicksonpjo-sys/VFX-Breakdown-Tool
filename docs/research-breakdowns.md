# What professional VFX breakdowns do, and what this tool could learn from them

Research note, 10 December 2026. Written for the owner in plain language.

**How this was researched.** After the network was opened, every page named below was
downloaded and read in full. Quotes are copied from those pages. Three sites refused automated
reading (ActionVFX, befores & afters, ScreenSkills) and are left out. Nothing from Reddit
r/vfx or fxguide turned up in searches, so they are not cited. Where a number is given it is a
rule of thumb from an interview or a blog, not an industry standard.

## 1. Visual techniques professionals use

**The two signature moves: the wipe and the stack.** "Two moves give a breakdown its signature
look... The wipe. A line slides across the frame with the plate on one side and the finished
shot on the other. It is the fastest way to show what changed without cutting away, which is
why almost every reel leans on it. The stack. Elements pile onto the shot one at a time while
the frame keeps playing. Often the layers get pulled apart in 3D space with the camera orbiting
around them." "Those two do most of the work. The rest is pacing and music." *Wipe: the tool
does it. Stack over a playing shot: the tool's template E is close. 3D orbit: needs a 3D scene,
not possible from flat assets, but a flat card stack is (see idea 6).*
Source: https://hollywoodcgfx.com/vfx-breakdowns/

**A over B wipes, re-times and freeze frames.** At Image Engine, "Simple A over B wipes are
common, as are re-times and freeze-frames to swap between layers", using transitions that
"don't distract from the goal of the breakdown or aren't totally out of keeping with the source
material." The Logan breakdown "included run-throughs of the shot (forward and in reverse), and
a quick side-by-side comparison of the before and after." *All possible: the tool already has
replay (B) and rewind (C); side-by-side is idea 4.*
Source: https://vfxvoice.com/image-engine-and-the-art-of-the-vfx-breakdown/

**Freeze for busy shots, play for calm ones.** "For a very dynamic shot with a lot of movement
or animation happening, you usually want to freeze on a frame and then do your breakdown on a
frozen image. In contrast, if the shot is a locked off camera and a large wide of a big
environment, it might work better to just let the shot play out in real-time and have the wipes
happen simultaneously." *Possible: measure plate motion and choose (idea 3).* Same source.

**Finished shot first, finish on it again.** "Open on the finished shot. Let the final play
once at full frame so the viewer sees the result before the pieces. A breakdown that starts on
a greenscreen plate asks the reviewer to imagine the payoff." "End the shot on the final again.
Returning to the full-frame result closes the loop." Filmustage's typical rhythm agrees:
"Opening Impact: A 2-3 second reveal of the final shot starts things off." *Possible: idea 1.*
Sources: https://uncompressed.io/guides/vfx-breakdown-reel-hosting ,
https://filmustage.com/blog/the-art-of-vfx-breakdown-understanding-the-basics/

**One comparison device per shot, and hold still while comparing.** "A wipe for before and
after on the same frame, a side-by-side when the viewer needs both at once, a grid only when
four layers truly matter. Hold still frames long enough to compare; a moving wipe over moving
footage hides the detail it is meant to show." Source: uncompressed.io guide above.

**Only show a layer if it explains a change.** "A pass should appear because it explains an
image-making decision, not merely because it exists." "Each stage should explain a visible
change in the next." "Use split screens, wipes, masks, outlines, arrows, and controlled zooms
only when they direct attention." *Possible: drop assets that barely change the comp (idea 7).*
Source: https://www.artivoxa.com/professional-vfx-breakdown-video-linkedin/

**Picture-in-picture and context cuts for variety.** Image Engine editor Ted Proctor:
"Picture-in-picture breakdowns and cutting to surrounding finals in context are just some of the
ways that we try to keep the breakdowns more interesting." *Picture-in-picture of the plate
in a corner while the comp plays is possible from plate and comp alone.* Source: VFX Voice above.

**Slow-motion and zoom on key moments.** "It's possible to slow down particularly impressive
effects sequences to 50% speed" and "subtle zooms and pans guide the viewer's eye".
*Possible: a slow replay of the comp, or a push-in during a wipe (zoom during wipes is already
on the Phase 2 list).* Source: Filmustage above.

**Wireframe, grey and depth passes.** Studio reels show "bare grey geometry, then its textures
and lighting". Such renders "may never have been produced during the actual work. Those get
made specially, after the fact." *Not possible from flat assets: there is no 3D scene.*
Source: hollywoodcgfx above.

**Labels.** "Name each layer on screen. A short label per stage, such as Plate, Roto, CG,
Lighting, Comp, in the same corner every time." "Burn in essential stage labels and ensure the
visual progression works without narration." Jorge Razon (20-year VFX supervisor): "Include
breakdown descriptions where applicable." The tool deliberately draws no text; the industry
leans the other way, so a switch is worth having (idea 11).
Sources: uncompressed.io, artivoxa and https://www.cgspectrum.com/blog/vfx-jobs-demo-reel-interview-tips

## 2. Pacing conventions

- "Breakdowns are good, don't drag it out. 3-4 quick wipes is all you need." Students: reel
  under 1 minute; 1 to 2 years' experience: under 2 minutes.
  Source: https://www.cgspectrum.com/blog/vfx-jobs-demo-reel-interview-tips
- "Two to three seconds is enough per layer transition"; in the rhythm section, "Each technical
  layer gets 1.5-2 seconds of screen time", final showcase "3-4 seconds at the end", and
  "Audio beats sync with our transitions."
  Source: https://filmustage.com/blog/the-art-of-vfx-breakdown-understanding-the-basics/
- "Hold each shot long enough for viewers to read the label and inspect the change. Fast editing
  can create energy, but cuts that hide the evidence undermine the purpose."
  Source: https://www.artivoxa.com/professional-vfx-breakdown-video-linkedin/
- Music "can often define the beats and rhythm of the reel" (Image Engine). "A breakdown cut to
  the wrong track is unwatchable no matter how good the work is" (hollywoodcgfx). Razon:
  "Keep the music fairly conservative, nobody listens to it anyway."
- Shortening later wipes: an After Effects rig drives each layer's wipe from a shared "delay"
  and "trans_time" slider offset by layer index, so one knob sets the whole cascade.
  Source: https://creativecow.net/forums/thread/linear-wipe-through-multiple-layers/

## 3. Boring versus exciting

- "Sometimes wipes can become too repetitive and the breakdowns become boring regardless of the
  complexity of the layers that are being transitioned to. We try to use some variation whenever
  possible." (Ted Proctor, Image Engine) Source: VFX Voice above.
- "First and foremost, a breakdown's most important purpose is to show the extent of the work
  that was done on a shot." (Jeremy Szostak) Same source.
- Audience: for future clients "you might show the whole process"; for a bigger audience
  "most of the time befores and afters are enough." (Joao Sita) Same source.
- "Long interface tours and repeated beauty renders add duration without adding understanding."
  Source: artivoxa above.
- Compression kills the comparison: split frames "share one bitrate", grain "is easily smoothed
  away", and "burned-in labels, wireframe lines and matte edges are high-contrast detail, which is
  where ringing shows." Source: uncompressed.io above. *Good news: the tool copies the comp
  section without re-encoding.*
- The academic view: breakdowns "operate in a register of speed, fluidity, and efficacy".
  Source: https://eprints.whiterose.ac.uk/id/eprint/190971/

## 4. Existing tools and what they have that this tool lacks

- **TT_Breakdown** (Nuke, July 2026): "Wipe animation with line that can be disabled. Transform
  animation with scale rotation and XY transforms. Dissolve animation", which "can be combined";
  up to 50 inputs. https://www.nukepedia.com/tools/gizmos/other/tt_breakdown/
- **Breakdown_Maker** (Nuke, Max van Leeuwen): "Play first version", "Play last version" (for a
  reverse breakdown), "Rewind to begin" with a Speed value, "Hold: play or pause the video during
  the breakdown", Loop mode, and per-wipe "Length, Overlap, Angle, Feather, Falloff, Line, Color,
  Width". https://maxvanleeuwen.com/project/nuke-tool-breakdown-maker/
- **Breakdowner** (Nuke, 2013): "Freeze Frame" and "Continuous Play" modes, "Wipe" and "Cross
  Dissolve", four speeds "(5, 10, 15 and 20 frames)", wipe direction and edge blur, and an
  "Edited" output that plays the whole shot first.
  https://www.nukepedia.com/tools/gizmos/other/breakdowner/
- **Breakdown_Tool** (Nuke, 2013): "Card Stack - drops each input onto its own card and spaces
  them out in 3d space... viewed from a camera at around a 45 degree angle"; "Differencer -
  differences each input with the one before it"; "Frame Hold".
  https://www.nukepedia.com/tools/gizmos/other/breakdown_tool/
- **CY Breakdown** (Nuke, 2025): up to 10 inputs, "a customizable dividing line with adjustable
  color and thickness". https://www.nukepedia.com/tools/gizmos/other/cy-breakdown/
- **Prolost Breakdown Wipe** (After Effects, Stu Maschwitz): "a simple linear wipe with a
  configurable line... You can control the width and color of the line, the duration of the wipe,
  and the direction." https://proloststore.com/faq/breakdownwipe
- **Method Studios style (Fusion write-up):** layers projected onto geometry and "image planes"
  with a camera move designed for the breakdown; "for the breakdown it's all treated like a 2D
  element." https://www.comp-fu.com/2012/05/vfx-breakdown-effect-breakdown/

This tool already matches most of these (line wipes, replay, rewind, hold, matte flash, random
variety) and beats them on automation and on the untouched final comp. What it lacks:
transform transitions (slide, scale, rotate in), dissolve, combined transitions, a card-stack
view, a difference view, a side-by-side ending, a loop render, and any text option.

## Ideas for the tool, ranked

1. **Comp teaser first.** Play 1 to 2 seconds of the final comp before the plate, then cut to
   the plate and start the breakdown. Every guide read says the viewer needs the payoff first.
   Effort: small.
2. **Pacing presets with decay.** Settings for "fast / normal / slow" where the first wipe
   takes about 2 seconds and each later wipe is a set percentage shorter, so 3 to 4 assets
   land in 6 to 8 seconds. Matches the 1.5 to 3 second per layer rule and "3-4 quick wipes".
   Effort: small.
3. **Motion-aware freeze.** Measure how much the plate moves. Busy plates get a freeze frame
   and wipes on the still; calm or locked-off plates keep playing under the wipes.
   This is Image Engine's stated rule and Breakdowner's two modes. Effort: medium.
4. **Side-by-side finale.** Before the full comp plays, show plate and comp split down the
   middle, frame-synced, for 2 seconds, then slide the divider to reveal the full comp.
   Effort: small.
5. **Slide and scale transitions.** Add "slide in from an edge" and "scale up from centre"
   as alternatives to the wipe, and allow a wipe plus a slight push as a combined move, as
   TT_Breakdown does. Answers the "wipes get repetitive" complaint. Effort: medium.
6. **Card-stack explode.** On a frozen frame, tilt the picture a few degrees and slide each
   asset layer apart with a small offset, hold, then collapse them back into the comp. A
   2D fake of Breakdown_Tool's card stack and the studio 3D orbit. Effort: large.
7. **Skip assets that barely change the picture.** Compare the comp with and without an
   asset; if the difference is tiny, merge it into the previous wipe or drop it. Keeps the
   count near 3 to 4 wipes. Effort: medium.
8. **Asset order by visual weight.** Sort assets so the biggest, most visible change wipes
   in first (or last, as a hero), instead of a random order. Effort: small.
9. **Dissolve as a transition type.** A soft cross-dissolve, with or without the edge line,
   as one more style in the random pool, as TT_Breakdown and Breakdowner offer.
   Effort: small.
10. **Optional end hold and loop.** Hold the last comp frame 3 to 4 seconds, and an option to
    render a seamless loop version for social or a lobby screen. Effort: small.
11. **Optional minimal label track.** Off by default to honour the no-text rule, but a switch
    that burns a thin bar, same corner every time, with the shot name and stage, since the
    guides read all want labels. Effort: medium.
12. **Grading before/after wipe.** If the comp differs from the plate mainly in colour, use a
    wipe with no edge line and a longer feather. Effort: small (already planned as Phase 2
    grading wipes).

Two extras surfaced by the full read, not ranked because they were not in the owner's pick list:
a **picture-in-picture plate** (small plate inset in a corner while the comp plays, Image
Engine's variety trick, effort small) and a **difference view** (flash the comp-minus-plate
difference image before an asset wipes in, as Breakdown_Tool's Differencer does, effort small).
