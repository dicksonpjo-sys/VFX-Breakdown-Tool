# What professional VFX breakdowns do, and what this tool could learn from them

Research note, December 2026. Written for the owner in plain language.

**How this was researched.** This chat's network only allowed the search engine, not the
article pages themselves, so every claim below comes from the search engine's quoted extracts
of the named page, not from reading the whole page. The quotes are the engine's, the source
URL follows each group of claims. Treat exact numbers as rules of thumb from blogs and
interviews, not studio standards.

## 1. Visual techniques professionals use

**Wipes (A over B).** The default device everywhere. A moving line separates the plate from
the finished shot on the same frame. Image Engine's editors call "simple A over B wipes"
common, alongside "re-times and freeze-frames" to move between layers. ActionVFX says
"linear wipes are ideal for showcasing before and afters". *Possible today: yes, this is what
the tool does.*
Sources: https://vfxvoice.com/image-engine-and-the-art-of-the-vfx-breakdown/ ,
https://www.actionvfx.com/blog/how-to-create-an-eye-catching-vfx-breakdown-or-showreel-that-will-set-you-apart

**Freeze frame, then break down.** For "a very dynamic shot with a lot of movement or
animation happening... you usually want to freeze on a frame and then do your breakdown on a
frozen image." For a locked-off wide, "let the shot play out in real-time and have the wipes
happen simultaneously." So the choice between a still and a playing wipe depends on how much
the plate moves. *Possible: yes. The tool could measure motion in the plate and pick.*
Source: https://vfxvoice.com/image-engine-and-the-art-of-the-vfx-breakdown/

**Finished shot first, then take it apart.** Several guides say to "show the finished shot
first, since a breakdown that starts on a greenscreen plate asks the reviewer to imagine the
payoff", or to "start with a brief glimpse of the finished shot, then deconstruct it layer by
layer." *Possible: yes, the comp already exists; play a short bit of it before the plate.*
Sources: https://www.actionvfx.com/blog/how-to-avoid-common-vfx-reel-mistakes ,
https://filmustage.com/blog/how-to-create-a-stunning-vfx-breakdown/

**Side by side at the end.** "Side-by-side comparisons at the end reinforce how far the shot
has come." A hosting guide warns that "small grids, mismatched timing, weak contrast, and
inconsistent crops" make a before/after impossible to judge, so the two halves must be
frame-synced and the same size. *Possible: yes, plate and comp share resolution and frame
rate by rule.* Sources: ActionVFX guide above; https://uncompressed.io/guides/vfx-breakdown-reel-hosting

**Layer stacks, wireframe and grey passes, 3D orbits.** Studio reels show "bare grey geometry,
textures and lighting" stages and "pull the layers apart in 3D space with the camera orbiting".
ActionVFX recommends "3D layer breakouts and camera orbits for depth". An academic study
describes breakdowns that "freeze the shot in order to turn it into a kind of three-dimensional
digital space." Wireframe and clay passes need the CG scene, which this tool does not have.
A fake 3D "stack" is possible though: freeze the frame, slide each flat asset apart on a
slight perspective tilt, then collapse them back into the comp. *Wireframe/clay: not possible
from flat assets. Card stack from flat layers: possible.*
Sources: https://hollywoodcgfx.com/vfx-breakdowns/ , ActionVFX guide above,
https://doi.org/10.1177/17468477231155541

**Only show a layer if it explains a change.** "Show each pass only if it explains a decision.
A depth pass earns its place when the next view shows how it controls atmospheric falloff."
"Use split screens, wipes, masks, outlines, arrows, and controlled zooms only when they direct
attention." *Possible: skip or merge assets that change few pixels of the comp.*
Source: https://hollywoodcgfx.com/vfx-breakdowns/

**Labels.** Many sources want text: "label every shot with your role", use "black bars naming
the software and the work", and keep labels "concise so the sequence works during silent
autoplay". This tool deliberately draws no text. That is a defensible choice for a client
breakdown, but note the industry leans the other way.
Sources: https://www.artivoxa.com/professional-vfx-breakdown-video-linkedin/ ,
https://beforesandafters.com/2019/09/04/real-tips-for-your-reel/ ,
https://www.vanarts.com/news-article/vfx-showreel-tips-what-studios-look-for-when-hiring-artist/

**Matte and tracking passes.** Showing the alpha matte and tracking markers is common in
breakdowns, and the tool's template F (matte flash) already does the matte part.
Tracking markers need the original 3D track and are not possible from flat assets.

## 2. Pacing conventions

- Stage length: "two to four seconds per stage is enough. A breakdown that lingers is a
  breakdown that will be scrubbed past." Another blog says "1.5-2 seconds of screen time for
  each technical layer" and "two to three seconds... per layer transition".
  Sources: https://www.actionvfx.com/blog/how-to-create-an-eye-catching-vfx-breakdown-or-showreel-that-will-set-you-apart ,
  https://filmustage.com/blog/the-art-of-vfx-breakdown-understanding-the-basics/
- Number of wipes: CG Spectrum says "3-4 quick wipes is all you need" per shot.
  Source: https://www.cgspectrum.com/blog/vfx-jobs-demo-reel-interview-tips
- Whole reel: "anything past two minutes stops getting watched"; students under one minute.
  Sources: https://hollywoodcgfx.com/vfx-breakdowns/ , https://beforesandafters.com/2019/09/04/real-tips-for-your-reel/
- Music: "pick a track that supports the VFX rather than competing with it, and cut the shots
  to fit the music"; "don't rush through shots so fast the viewer can't follow".
  Source: https://www.actionvfx.com/blog/how-to-make-a-great-vfx-sizzle-reel
- Shortening later layers: an After Effects wipe rig uses a "decay" value so "setting a decay
  percentage then speeds up the later layers", so the first wipes are slow and later ones quick.
  Source: https://creativecow.net/forums/thread/linear-wipe-through-multiple-layers/

## 3. Boring versus exciting

- Image Engine's editor: "wipes can become too repetitive and the breakdowns become boring
  regardless of the complexity of the layers that are being transitioned to." Their fix is
  variety in transitions, chosen so they "don't distract from the breakdown's purpose".
  Source: https://vfxvoice.com/image-engine-and-the-art-of-the-vfx-breakdown/
- "Pick one comparison device per shot": a wipe for before/after on the same frame, a
  side-by-side when the viewer needs both at once, a grid only when four layers truly matter.
  Source: https://www.actionvfx.com/blog/how-to-avoid-common-vfx-reel-mistakes
- "Not every strong final shot can support a strong breakdown." Same source.
- Audience matters: for future clients the breakdown "might show the whole process", for
  general audiences "showcasing spectacle may matter more". Source: VFX Voice above.
- Repeated footage "gives the impression that you don't have enough to fill a reel".
  Source: https://www.adobe.com/fi/learn/premiere-pro/web/demo-reel-tips

## 4. Existing tools and what they have that this tool lacks

- **TT_Breakdown (Nuke, 2026):** wipe, transform (scale, rotation, XY move) and dissolve
  transitions that "can be combined", a wipe line that can be turned off, up to 50 inputs.
  https://www.nukepedia.com/tools/gizmos/other/tt_breakdown/
- **Breakdown_Maker (Nuke, Max van Leeuwen):** "play before breakdown", "rewind to begin" with a
  speed control, a "Hold" switch to play or pause during the breakdown, a loop mode, up to 40
  inputs. https://www.nukepedia.com/tools/gizmos/other/breakdown_maker/ ,
  https://maxvanleeuwen.com/project/nuke-tool-breakdown-maker/
- **CY Breakdown (Nuke):** up to 10 inputs, a dividing line with adjustable colour and
  thickness. https://www.nukepedia.com/tools/gizmos/other/cy-breakdown/
- **Breakdown_Tool (Nuke, 2013):** output modes including "a card stack and an animated layer
  sequence". https://www.nukepedia.com/tools/gizmos/other/breakdown_tool/
- **Prolost Breakdown Wipe (After Effects):** linear wipe with "a configurable line", controls
  for line width, colour, duration and direction. https://proloststore.com/faq/breakdownwipe
- **Resolve:** before/after wipes are built by hand with a rectangle mask in Fusion.
  https://siit.co/guestposts/how-to-create-a-wipe-transition-effect-in-davinci-resolve/

This tool already matches most of these (line wipes, replay, rewind, hold, matte flash,
random variety) and beats them on automation. What it lacks: transform transitions (slide,
scale, rotate in), dissolve as a transition type, combined transitions, a card-stack view,
a side-by-side ending, a loop, and any text option.

## Ideas for the tool, ranked

1. **Comp teaser first.** Play 1 to 2 seconds of the final comp before the plate, then cut to
   the plate and start the breakdown. Guides agree the viewer needs the payoff first.
   Effort: small.
2. **Pacing presets with decay.** Settings for "fast / normal / slow" where the first wipe
   takes about 2 seconds and each later wipe is a set percentage shorter, so 3 to 4 assets
   land in 6 to 8 seconds. Matches the 2 to 4 second per stage rule. Effort: small.
3. **Motion-aware freeze.** Measure how much the plate moves. Busy plates get a freeze frame
   and wipes on the still; calm or locked-off plates keep playing under the wipes.
   This is Image Engine's stated rule. Effort: medium.
4. **Side-by-side finale.** Before the full comp plays, show plate and comp split down the
   middle, frame-synced, for 2 seconds, then slide the divider to reveal the full comp.
   Effort: small.
5. **Slide and scale transitions.** Add "slide in from an edge" and "scale up from centre"
   as alternatives to the wipe, and allow a wipe plus a slight push as a combined move.
   Breaks the "wipes get repetitive" problem the editors name. Effort: medium.
6. **Card-stack explode.** On a frozen frame, tilt the picture a few degrees and slide each
   asset layer apart with a small offset, hold, then collapse them back into the comp. A
   2D fake of the 3D layer orbit that studio reels use. Effort: large.
7. **Skip assets that barely change the picture.** Compare the comp with and without an
   asset; if the difference is tiny, merge it into the previous wipe or drop it. Keeps the
   count near the 3 to 4 wipe sweet spot. Effort: medium.
8. **Asset order by visual weight.** Sort assets so the biggest, most visible change wipes
   in first (or last, as a hero), instead of a random order. Effort: small.
9. **Dissolve as a transition type.** A soft cross-dissolve, with or without the edge line,
   as one more style in the random pool, as TT_Breakdown and Breakdowner offer.
   Effort: small.
10. **Optional end hold and loop.** Hold the last comp frame for a set time, and an option to
    render a seamless loop version for social or a lobby screen. Effort: small.
11. **Optional minimal label track.** Off by default to honour the no-text rule, but a switch
    that burns a thin lower bar with the shot name and asset count, since most hiring and
    client guides want labels. Effort: medium.
12. **Grading before/after wipe.** If the comp differs from the plate mainly in colour, use a
    wipe with no edge line and a longer feather, the look colourists use for grade
    comparisons. Effort: small (already planned as Phase 2 grading wipes).
