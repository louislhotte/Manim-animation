---
name: manim-explainer
description: >-
  How to build, edit, review and render the Manim explainer films in this repo
  (animations/<Name>/, narrated, built on the shared `manimx` library and rendered by
  each folder's render.sh): the house look of every new film (a view is its title and
  one picture, no captions, no on-screen sources, never subtitles; one flat warm page;
  clean flat forms and motion), the quality bar that separates a film from a
  slideshow, the storyboard-first workflow, the library API, the hard house rules
  (crisp text, layout, pacing, arrows, no em-dashes, real data) and the mandatory
  visual verification loop. Also the intro/outro card spec shared with the
  matplotlib Simulations/ series. Triggers: "manim", "explainer", "new film",
  "new scene", "render.sh", "manimx", "make it less basic / amateurish",
  "overlapping text", "cut off / off-screen", "spacing looks wrong",
  "how long should the film be", "intro / outro card", "Created by Ptolémé",
  "voice-over", "narration script", "subtitles", "captions", "text-free",
  "background", "theme", "cleaner / more minimalist look", "Simulations/".
---

# Manim explainers

Every film lives in `animations/<Name>/`, imports **`manimx`** (repo root) and is
rendered by a 10-line `render.sh` that sources **`tools/render_lib.sh`**. Never
copy boilerplate between films: if two films need it, it belongs in `manimx`.
A clean render is not the bar. A film is done when it has the house look, clears §1
and the frames have been *looked at* (§5).

## The house look (every new film)

Three rules the user set in December 2026, "from now on". The palette, the recipes
and what breaks on a light page: `reference/look.md`. The reference film is
`animations/BirchSwinnertonDyer`.

1. **A view is its title and its picture.** No caption, no sentence that explains,
   no source line, no takeaway card, and never subtitles (burned in, muxed, or as a
   file beside the video). Text that is part of the picture stays: an equation, a
   value on an axis, a name on its thing, real code. The film is narrated: the voice
   carries the explanation, the README carries the sources.
2. **One flat warm page**: `MX_THEME=warm` (peach paper, cream cards, warm black ink,
   one clay accent). Nothing is drawn on the background: no stars, dots, grid,
   gradient or glow.
3. **Clean forms and motion.** Flat fills, cream cards with a hairline edge and a
   soft shadow, flat dots; a highlight gets darker, not whiter. No glow, halo, spark
   or particle. One thing moves at a time, and it is what the narrator is talking
   about.

Films made before keep their look (dark page, captions, `cite`): what this skill
marks *older films* describes them. Convert one only when asked (`reference/look.md`
§7).

## 1. The bar: a film, not a slideshow

Contact sheets of all 60 films (Nov 2026) split cleanly. The user loves
**Transformer, KV Cache, Mixtral, Neural Network, LangGraph, Tensors**, and calls
films like RBAC, ElastiCache, ALB, CDN, SemanticLayer "basic / amateurish". Those six
set the bar for what a scene shows; BirchSwinnertonDyer ("Love it") sets how it looks.

What the good ones do, every scene:

1. **The data structure is the picture.** An embedding is a column of cells, attention
   is a heatmap, a prediction is a row of probability bars, an agent is its real
   `StateGraph` with the message list filling up. Not a box labelled "embedding".
2. **One hero visual fills the frame** (roughly 60% of it) under the view's title,
   and nothing sits under it (*older films*: a caption).
3. **A motif travels through the film**: the token row "Not all those who wander"
   is in every Transformer scene; the same image, graph or table keeps coming back.
4. **Real numbers, computed and asserted in code**: softmax outputs, a trained
   network's loss curve, a real benchmark, a real dataset (see `reference/real-data.md`).
5. **Motion carries meaning**: the object itself transforms (the cache grows a
   column, the shape tuple grows an axis, a counter ticks, a highlight moves with
   the narrator's sentence). FadeIn is the glue, never the explanation.
6. **Code and picture in lockstep** for software topics: the real API in a
   `code_panel`, the highlighted line driving the node that lights up.

What reads as amateur (find these in a contact sheet and remove them):

1. **Slide frames**: a centred sentence on an empty frame, checkmark bullet lists,
   "X, in one card / in one breath", pros-vs-cons boxes. None in a new film (*older
   films*: one at most, the final takeaway). Recap by **reprising the hero visuals**
   in miniature, not by listing sentences.
2. **Small things floating in an empty frame**; labels under 16 pt.
3. **Boxes and thin arrows** where nothing transforms.
4. **Toy or "illustrative" numbers** where real ones exist.
5. **Typography drift**: serif fallback (now impossible via `manimx`), LaTeX digits
   from `DecimalNumber` (use `live_number`), em-dashes, terse jargon labels.
6. **No through-line**: each scene restarts from a blank screen with new objects.
7. **Metaphors replacing the thing**: for a topic the viewer knows, glass boxes and
   floating packets lose to the real artifact (LangGraph v1 failed on this).
8. **Text doing the picture's job**: a caption that repeats the narrator, a line
   that explains or concludes, a source line, subtitles.
9. **Decoration**: stars or dots on the background, glow, halos, sparks, a second
   accent colour, anything that moves without meaning something.

## 2. Workflow

1. **Storyboard before code**, in the film's docstring. Per scene, one line:
   *question it answers | hero visual | what moves*; then the motif and the data
   source. If a scene's hero visual is "text", redesign it. Keep it tight: 4 to 7
   scenes, 2.5 to 4 minutes; cut scenes rather than pad. Then the narrator's
   script, line by line (§4, Narrated films): the narration sets the length of each
   beat, and nothing of it is written on screen.
2. **Scaffold**: `python3 tools/new_film.py Name "Title" "Subtitle" --prefix XX`
   (folder; a film module already in the house look: warm page, a title per view,
   `voice()` beats, no caption; render.sh; README).
3. **Build one scene at a time**, and after every change:
   `./render.sh <scene> --quick --check`, then **Read the contact sheet image** it
   prints, fix, repeat. `python3 tools/lint_film.py <film>.py` catches the
   mechanical rules (§4).
4. **Self-review** the whole film's sheet against §1 before showing the user.
5. **Final**: `./render.sh full -q h` in the background, then put the *measured*
   runtime and the sources in the README.

## 3. manimx cheat-sheet

```python
import os
os.environ.setdefault("MX_THEME", "warm")   # the house page: before manimx is imported (render.sh exports it too)
from manimx import *        # = from manim import *  + crisp Text, house font, palette, below

VO = {"w1": "Every step recomputes the same keys and values."}   # the script: said, never shown

class _Common(NarratedMixin):             # the scenes live here (tools/narration wraps this class)
    pace = Pace.from_env("XX", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)  # XX_QUICK / XX_DELAY
    TITLE = "The KV Cache"                # the cards: title, rule, byline; no SUBTITLE / TAGLINE / RECAP
    SCENES = ("waste", "reuse")

    def scene_waste(self):
        self.header("Where does the time go?", HOT_C)       # the view's only text furniture; content below y~2.6
        grid = heatmap(values, DATA_C)                      # data as a picture
        self.voice(VO["w1"])                                # a beat: it lasts as long as its line
        self.play(FadeIn(card(grid)), FadeIn(grid))         # a cream card lifts the picture off the page
        hot = SurroundingRectangle(grid[2][4:9], color=HOT_C)   # always a colour: the default is yellow
        self.cue("same keys")                               # the change lands on the narrator's word
        self.play(Create(hot))
        self.settle(ambient=lambda rt: [Throb(hot, rt)]); self.wipe()   # every scene ends like this

class _Base(_Common, ExplainerScene): ...  # Explainer3DScene for 3D
```

| Need | Use |
|---|---|
| Narration (every new film) | `voice(vo)` (a beat with no caption: it lasts as long as its line takes to say), `cue("phrase", ambient=)` (wait for the narrator to reach a word), `span("phrase")` (how long a motion must last to end on that word), `hold(ambient=)` / `settle(ambient=)` (what is left of the line, filled with motion), `then(anim, after)` (leave, then arrive), `over_card(vo)` (a line over a title card), `load_voice` (the recorded voice sets the timing); `tools/narration/` makes the voice |
| The view's title | `header(label, color)`: top left, a coloured rule under it; the only text furniture of a view |
| Timing | `beat(t)` rhythm, `settle()`, `wipe()`, `card_wait()`; `read(k)` reading hold (*older films*) |
| Captions (*older films* only) | `caption(text)`, `say(text)`, `clear_cap()`, `cite(src)`, `takeaway(l1, l2)`; timed: `cap(text)`, `lead(text)`; narrated: `tell(caption, vo)`, `keep(text)`, `note(src)`; `tools/voiceover.py` writes the timed script |
| A clock drives the picture | `Clock` (`clock.run(to, run_time)`) + `Layer` painters that draw the state at `clock.t` (hundreds of packets, a picture filling in, a live plot); `rgb(color)` / `ink(ctx, color, a)` for a painter's Cairo colours; flat scenes take `camera_class=PainterCamera`: `reference/gotchas.md`, "Clock-driven pictures" and "A clock that never stops" (an updater advances it: every wait moves) |
| 3D with a HUD | `ExplainerStageScene` (`hud_root`, `billboard`, `sway`, camera `screen_shift`); `Painter` = a mobject that draws itself on the frame (a textured ground, a swarm): `reference/3d.md` |
| Motion | `Tween(obj, attr=...)`, `Breathe`, `Throb` / `throbs` (one per member), `Travel` / `stream` (packets), `ripple`, `glow(box, color)` (an outline lights up and dies down), `Do`, `Pop`, `glow_dot` (a flat dot with a cream rim on the warm page), `polyline`, `mix` |
| Text | `Text` (crisp), `txt(s, fs, color)`, `mono(s)`, `mtext([...])` formulas, `safe_t2c`, `clamp_width`; `line_txt` + `align_baselines` for rows, columns and changing values (shared baseline); `own_stroke(m)` before a `Write` of a `MarkupText` or SVG on a light page |
| Cards | `card(mob)` / `card(w=, h=)` (the panel colour, a hairline edge, a soft shadow; placed behind `mob`), `soft_shadow(panel[0])` under a code panel |
| Glyphs | `chip`, `pill`, `stamp`, `plate`, `arr(p, q)` (points only), `wire`, `make_tick`, `make_cross`, `dot_label` |
| Data | `heatmap`, `vcells`, `prob_bars`, `live_number(tracker)` (LaTeX-free counter) |
| Code | `code_panel(spec, t2c_table, title)` -> `(panel, lines)`, then `self.focus(panel, lines, [i])` |
| Layout | `keep_inside(m)`, `fit_in_frame(m)`, `put(m, x, y)` (left edge at x, middle at y), `SAFE`, `CAPTION_Y`, `HEADER_CLEAR_Y` |
| Bookends | `play_intro()` / `play_outro()` from `TITLE` (*older films* also `SUBTITLE TAGLINE RECAP`); `intro_emblem()` hook |
| Palette | `BG PANEL INK MUTED FAINT GOLD GOOD BAD` + hues `SKY MINT LILAC AMBER` (alias them: `Q_C = SKY`). New films: `MX_THEME=warm`, a flat peach page with cream cards (`PANEL`) and a clay accent in the role of `GOLD`; values and rules in `reference/look.md`. The library's default is the dark theme of the older films; `MX_THEME=light` is a white page (`animations/AirplaneSeat`) |

Override any method in the film's base class when a film genuinely needs its own.
If you change `manimx` itself, prove no film changed (§5.4).

## 4. House rules (hard)

**Look (new films).** The three rules at the top, as mechanics. `MX_THEME=warm`, set
before `manimx` is imported and exported in render.sh. On screen: the view's title
and its picture, never a sentence; sources in the README; no subtitle track or
`.srt`. The background stays empty. Fills are flat (`mix(PANEL, c, t)`, never a
translucent colour over the page); nothing glows; a card is `card(mob)`, never a
dark panel; a highlight is the hue darkened with `INK`, never `WHITE` or Manim's
yellow defaults; every shape is given a colour (Manim's default is white). The
pitfalls, one by one: `reference/look.md` §5.

**Text.** `Text` only, never `Tex`/`MathTex`/`DecimalNumber` (LaTeX-free repo;
`mtext` for formulas, `live_number` for counters). Never `.set_width()` or scale
small text *up*. No em-dash in rendered text (use `.` `:` `,`). A label is a name
or a value, never a clause. A coloured word inside a line is one
`Text(..., t2c={"word": C})`, never a `VGroup` of pieces (baselines jump). Separate
inline pieces with `buff`, not padding spaces (Pango trims them). Code in Menlo via
`code_panel`. *Older films*: captions are complete plain sentences in reading
order; one caption at a time; under ~90 characters (Pango soft-wraps past ~100).

**Layout.** Content stays `SAFE` (0.35 u) inside every edge: clamp anything whose
length depends on text (`keep_inside(clamp_width(m, w))`). Boxes are sized to their
content, never content scaled into a fixed box. Side-by-side groups are
`arrange(RIGHT, buff=...)`d and `fit_in_frame`d, never pinned at fixed x (a wider
string then collides). Repeated glyphs are spaced by at least their own width.

**Pacing.** Err slow: formulas / code / dense diagrams stay 3-4 s *after* they
finish drawing; never pad empty holds to reach a target length. Measured runtime
goes in the README. Slow is not still: a hold should carry motion that means
something (the item under discussion pulses, packets keep flowing, a counter runs),
never a frozen frame for 4 s. Pattern and measuring tool: `reference/gotchas.md`,
"Pacing and motion". *Older films*: prose ~2 s on screen, `read()` after every
caption.

**Narrated films (every new film).** The picture and the voice carry the film, and
nothing the narrator says is written. Write the script in the film module first
(`VO`, numbers spelled out), start each beat with `voice(vo)` and place the visual
changes with `cue("phrase")`, so they land on the narrator's word. The screen
carries only the title and the data (flags, numbers, real bytes, status codes,
error messages). A wait for the narrator is a frozen frame unless something fills
it: give every `cue` and `hold` an `ambient=`, or let the motion itself last until
the word (`run_time=self.span("phrase")`), and check with `tools/motioncheck.py` at
the real pace. The voice is made by `tools/narration/` (`cue_times.py`, `speak.py`,
`cue_times.py` again, render, `place.py`, `listen.py`: each tool's header says what
it does); the film then follows the recorded voice through `load_voice`. **Never
subtitles**: leave `"subtitles"` out of `narration/config.json` (`place.py` writes a
`.srt` only when it is true), mux no subtitle stream, leave no `.srt` beside the
video. For a human narrator, render with `MX_TRACE_DIR=<dir>` and run `python
tools/voiceover.py animations/<Name>` for `VOICEOVER.md` (timecodes, room, words per
line; `TIGHT` marks a line that does not fit).
*Older films* pair each beat with a caption, `tell(caption, vo)`: one short
caption per beat (under ~65 characters, `fs` 27), on screen for the whole beat,
never typed, scrolled or swapped faster; `animations/Protocols` is the step in
between (five captions in eleven minutes).
**Every claim the narrator makes gets its picture, on its word.** Read the script
line by line against the cues: a sentence with a number or a "because" and no
`cue` under it is a hole (MIP: "half a ride earns half its fee" had nothing on
screen until `0.52 × €7.00 = €3.64` was added; "gap, as a share of the floor"
until the formula with the log's own numbers appeared). A picture that arrives
needs its reading time before the next cue: put the cue on the first word of the
sentence it illustrates, not the last.
Worked examples: `animations/BirchSwinnertonDyer` (the house look);
`animations/Terraform`, `animations/MIP` (captioned).

**Arrows and motion.** `arr(a.get_right(), b.get_left())`: endpoints are points
(`arr` raises on a mobject). Loop-backs are orthogonal elbows in a free lane, not
`CurvedArrow`s. No arrow may cross content or land on an image. Camera moves only in
real 3D scenes (`reference/3d.md`), and sparingly even there: the user finds the
tilt-and-orbit of the 3D films "always the same". Default to a locked camera, give
each scene its own motion mechanic instead (a traced sequence diagram, pixels
painted by arriving data, a live plot, a race of blocks), and get depth, when it
means something, from an oblique drawing of flat sheets (`Sheets` in
`animations/Protocols/kit.py`). 2D motion comes from the mobjects.

**Content.** Real data when it exists (`reference/real-data.md`); a paper's table or
figure is shown as a cropped screenshot, never rebuilt. Concrete artifact over
metaphor. Every number on screen is computed or cited, and its source is in the
README (*older films* also print it on screen with `cite`; a new film never does).
A film about a published study draws only the numbers
the paper prints, rests a claim on all its samples, and never tunes a simulation
to the result it is compared with: `reference/gotchas.md`, "Charts of a study"
(`animations/DunningKruger`).

**Bookends.** Every film opens with `play_intro()` and closes with `play_outro()`
("Created by Ptolémé"): the title, its rule and the byline, nothing else in a new
film. Spec and the matplotlib variant in `reference/bookends.md`.

## 5. Verification (mandatory before "done")

1. `./render.sh <scene> --quick --check` per changed scene: renders 480p, runs the
   edge-bleed scan (`tools/edgecheck.py`) and writes a 12-frame contact sheet.
   **Read the sheet image.** Layout is identical in quick mode; only holds change.
2. In the sheet and in individual frames (`ffmpeg -ss T -i v.mp4 -frames:v 1 f.png`,
   sampled at the *end* of a beat, never mid-fade), check: overlaps, text touching
   edges or escaping boxes, header collisions, dead space, slide frames, every
   arrow traced end to end (right endpoints, head attached, crossing nothing).
   Zoom a frame with subscripts and confirm they match the body font. And the look:
   anything on screen besides the title and the picture, anything on the
   background, a glow or a grey film of colour, a highlight gone pale, a pale
   outline round glyphs in a frame taken *during* a `Write` (`reference/look.md` §6).
3. `python3 tools/lint_film.py <film>.py`: zero errors (LaTeX, em-dashes, bare-mobject
   arrows, subtitles); read the warnings (tiny fonts, long lines, slide smells; on a
   warm-page film a sentence on screen and white or yellow; on an older film a
   missing cite).
4. Changing shared code (`manimx`, a helper used by several scenes):
   `python tools/scene_fingerprint.py <film>.py` before and after (run with the Manim
   venv python). Identical digests prove identical frames; `--ignore-code` compares
   on-screen state only (for moved helpers). Any other difference must be explained.
   A digest also changes when only something that is not drawn changes (the colour
   of a zero-width stroke): then compare the frames themselves, the scene rendered
   `--quick` before and after, `ffmpeg -i clip.mp4 -f framemd5 -` on both.
5. Final HD render only after 1-4 are clean; report the measured duration.
6. **Then read full-size frames of the HD render**, one per beat (`ffmpeg -ss T -i
   clip.mp4 -frames:v 1 -q:v 2 f.jpg`, Read it undivided: one 1920x1080 frame, not a
   grid). A contact sheet shrinks every frame to a quarter, and what it hides is
   what a viewer on a big screen sees first. In the MIP film the sheets were clean
   and the full frames showed: a dimmer whose knob had vanished, a pill stretched
   into an ellipse, a marker striking through an axis label, labels 1 px apart,
   rows of text on drifting baselines, an emblem cropped by the frame's edge, a label
   crossing a pane border. Fix, then repeat on the scenes that changed.
7. **A film that states facts gets an independent read of its claims**: a reviewer
   (a fresh agent, or you after a break) checks every narration line and on-screen
   number against the baked data, and re-runs any demo *from the committed files*.
   Ask for three lists: wrong or misleading statements, visual bugs, pacing. On the
   MIP film this found what no render check could: a comparison that flattered the
   method, a rule justified by the enumeration the film rules out, a truncated log,
   and runs that could not be reproduced from the rounded data in the repo
   (`reference/real-data.md`). On the Protocols film: a correct chart that climbed
   while the narrator said "slows down", a proof of identity taught without the
   private key, a line of code standing on the wrong layer, "53 ms" beside "105 ms",
   facts true only of the machine that baked them, and two animations that were
   silently no-ops. Give the reviewer the film and the code, not your conclusions.
   After a rewrite of the narration, a second, cheaper pass on the script alone (one
   text file: every line, caption and note) is worth it: on Protocols it found a
   recap that no longer counted right, a line count nobody had counted, and three
   sentences true for one product or version only.

For a film that has to feel dynamic, also run `python tools/motioncheck.py` on the
full-pace 480p scene videos (not `--quick`): it prints the share of time that moves
and every still stretch of 2 s or more, so freezes are found without watching. In a
narrated film most of them are waits for a `cue`: fill them (`ambient=`).

For a narrated film, `python tools/cuesheet.py animations/<Name>` (after a
real-pace render with `MX_TRACE_DIR`) writes one sheet per scene: the frame just
after every cue, with its phrase underneath. Reading them is how "every claim gets
its picture, on its word" is checked: a picture that has not changed when its word
has been said, or that has already left while its sentence is still being said;
three numbers spoken in one second while the clock races through three round
trips; a line that says "the hole is filled" two seconds before it is.

Rendering: `./render.sh [scene|full] [-q l|m|h|k] [--quick] [--check] [--stitch]
[--list] [-p] [-- manim args]`. The shared venv lives outside OneDrive at
`~/.cache/manimx/venv` (OneDrive breaks venv symlinks and stalls media writes);
`MX_PYTHON`, `MX_MEDIA_DIR` override. Details: `tools/render_lib.sh` header.

## Definition of done

- [ ] Storyboard and script in the film module; every scene has a hero visual that is
      not text.
- [ ] The house look: a title and one picture per view, no caption, source line or
      subtitle; the flat warm page with nothing on it; no glow, halo or particle.
- [ ] Clears §1: motif, real numbers, meaningful motion, no slide frame.
- [ ] Every scene renders alone and the full film renders (exit 0, file written).
- [ ] `--check` clean on every scene; sheets read; arrows traced; lint has no errors.
- [ ] README: what it teaches, scenes, sources, **measured** runtime.

## References (read when relevant)

- `reference/look.md`: the house look (read before any new film): what may be on
  screen, the warm palette, cards, flat fills, what breaks on a light page, how to
  check it, how to give an older film the look.
- `reference/gotchas.md`: Manim pitfalls (updaters, colours, groups, t2c, images, OneDrive).
- `reference/real-data.md`: fetching and baking real data; paper tables as screenshots.
- `reference/3d.md`: `Explainer3DScene`, unlit Cairo shading, fixed HUD, camera rules.
- `reference/bookends.md`: intro / outro / rules cards, incl. the matplotlib Simulations.
