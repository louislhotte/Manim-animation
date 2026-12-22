# Manim gotchas (manim 0.21, Cairo renderer)

Each of these cost a round of user feedback at least once. `manimx` already
handles the ones marked (lib). The notes about captions, `cite`, note lines and
reading time come from the older, captioned films: a new film has none of them
(`look.md`), and what they say about timing holds for its `voice()` beats.

## Text
- **Small `Text` is mangled** below ~20 pt (spacing, fallback font for sub/superscripts).
  (lib) `manimx.Text` renders at 60 pt and scales down. Never `set_width` / scale a
  small `Text` *up*; never bind the raw class (`BaseText`) for visible text.
- **Serif fallback**: without a default font Pango picks a serif. (lib) `manimx` sets
  Helvetica Neue; `MX_FONT` overrides. Do not call `Text.set_default` yourself.
- **`t2c` overlap raises** even with equal colours (`setUser` inside `setUserId`).
  (lib) `safe_t2c(s, table)`.
- **Pango trims leading/trailing spaces**: separate inline pieces with `buff`.
- **Coloured word mid-sentence**: one `Text(..., t2c=...)`; a `VGroup` of words
  misaligns baselines (descenders).
- **Text is placed by its ink, not its baseline.** `move_to`, `arrange` and `next_to`
  use the bounding box, and a `Text`'s box hugs its glyphs: "0", "none yet" and
  "1,000" centred on one y sit on three baselines; a column of names wobbles with
  their descenders (up to 4 px at 1080p); a counter jumps when its first comma
  appears; lines of a log are unevenly spaced. (lib) `line_txt(s, fs, ...)` returns
  the text in a box as tall as its *line* (same height whatever the glyphs, centre =
  middle of a capital): use it for table rows, legends, log and code lines, a label
  over a value, and any value that changes in place. Mixed sizes in one row:
  `align_baselines(a, b, ...)`. Its Text is `.body` (for a tight
  `SurroundingRectangle`). `Readout` in `animations/MIP/kit.py` is the pattern for
  label-over-value HUD numbers (`fresh(text)` gives the next value in place).
- **Soft wrap**: a single `Text` longer than ~100 characters wraps by itself. Split it.
  The limit is the frame's width *in pixels*, so it moves with the render quality: a
  125-character source note sat on one line in 1080p and broke in two in the 480p
  `--check` render (MCP). Keep notes and captions at 100 characters or less, and look
  at the bottom line of a check sheet before trusting a long one.
- **A long `MarkupText` breaks in two without a word.** Built at font size 96 (to be
  scaled down, like every `Text` of the house), Pango's layout is about 24 units
  wide, and a longer single line is wrapped silently: the product formula of the
  BSD film sat on two lines in its first cut, and only a full-size frame showed it.
  Lay such a line out at half the size and scale it by 2 (`M` in
  `animations/BirchSwinnertonDyer/kit.py` detects it by its height). After any
  change to a formula, read that frame at full size.
- **On a light page `Write` flashes a pale outline** round every glyph: Manim's
  default stroke is white and `Write` fades towards it. (lib) `manimx.Text` gives
  glyphs a zero-width stroke of their own colour on the warm page; `own_stroke(m)`
  does it for a `MarkupText` or an SVG. The other habits of a dark page that break
  on a light one (white flashes, yellow defaults, translucent fills, glows) are in
  `look.md` §5.
- **Never `Transform` a number `Text` into another number**: it crossfades into mush.
  Use `live_number` (redraw) or `FadeOut`/`FadeIn` with a small shift.
- **`DecimalNumber`/`Integer` need LaTeX** and render digits in a LaTeX font; they also
  reject `weight=`. Use `live_number(tracker, fmt)`.
- **`get_part_by_text` is not real** (`hasattr` lies via `__getattr__`): lay tokens out
  yourself if you need per-token control.
- Pass `font=` / `slant=` only when set: `font=None` can choke Pango. (lib) `txt()`.
- **Per-character control**: `Text(s, disable_ligatures=True)` has exactly one submobject
  per character, spaces included, so `t[7]` / `t[10:13]` index the string. Without it,
  ligatures and dropped spaces shift every index. For text that is typed, inserted
  into or deleted from, set the string once between sentinels (`"H" + s + "H"`) and cut
  one advance cell per character at the ink midpoints: `prose_cells` / `LiveLine` in
  `animations/Yjs/kit.py`.

## Mobjects and groups
- **`Circle`/`Ellipse`/`Arc` default to `color=RED`**, and `.set_opacity(x)` turns on the
  *fill*: a "dimmed ring" becomes a red disc. Pass `color=`/`stroke_color=` and dim with
  `set_stroke(opacity=...)`. Same for `interpolate_color`: it needs `ManimColor`s.
- **Never `set_opacity` a `CurvedArrow`**: it fills the arc into a crescent.
- **`ImageMobject` is not a `VMobject`**: it cannot go in a `VGroup`. Use `Group`, also
  in the scene-clearing `FadeOut`.
- **A submobject faded out but still inside its `VGroup` reappears** when the group is
  later faded or transformed. `group.remove(sub)` after the fade.
- **Cached centres go stale**: values computed from `get_center()` before `to_edge` /
  `arrange` describe the old position. Recompute after layout.
- **Plain `VMobject` has no `add_tip`**: build the head as a `Polygon`, or use `Arrow`.
- **A 2-tuple centre** passed to a helper that does `move_to`: coerce to 3-D first.
- **Scene classes named like Manim mobjects** (`Vector`, `Matrix`, `Line`) shadow them
  in the module after the class statement. Name scenes `VectorScene`, ...
- **Attribute names that collide with the `Mobject` API**: a custom `self.fade = 0.0`
  or `def target(self)` on a `VGroup` subclass breaks `FadeOut` / `MoveToTarget` far
  from the cause (`'float' object is not callable`). `target`, `fade`, `scale`, `shift`,
  `color`, `points` are taken: name yours `alpha`, `aim`, ...
  Three more that fail *silently* (MIP film): `self.width = 2.2` on any mobject calls
  Manim's width **setter** (it rescales the mobject) and reads back the bounding-box
  width, so a stroke width became 5 and a painter's line width 0; `self.dim` is an
  instance attribute (the dimension, 3) that shadows a method named `dim`;
  `self.name = {...}` replaces what `repr` prints. Also taken: `height`, `depth`.
  And `color` on a `VMobject` is a **property**: `dimmer.color = BLUE`, meant as "the
  colour its fill will use", repainted the whole group (track, knob and digits all
  blue: the knob vanished, and it only showed in HD frames). Name yours `hue`.
- **`stretch_to_fit_width` on a rounded shape distorts its corners**: a pill whose
  width follows a value becomes an ellipse. Rebuild the shape at the new width
  (`m.become(RoundedRectangle(width=w, ...))`) instead of stretching it.
- **`FadeOut` of a nested part splits its parent**: fading `chip.digit` makes Manim
  restructure `scene.mobjects` (the parent is replaced by its remaining pieces), and
  the leftovers no longer follow the parent. Animate the part's opacity
  (`part.animate.set_opacity(0)`) and swap in a new mobject, or fade the whole parent.
  Worse when the parent lays itself out in an updater: the scene only updates its
  top-level mobjects, so **the parent's updater stops for good, without any error**.
  After `FadeOut(panel.title)` a `TextPanel` kept its last layout: a block "opened"
  in one jump at the next explicit refresh, rows shown later never appeared, and a
  new arc stayed a default-size triangle at the origin (Terraform, scene 8).
- **Animating a new `VGroup` of mobjects that are already on stage** re-adds them as
  that group: they jump to the top of the draw order, and parents that held them are
  split the same way. Build such groups before anything is added, or fade the pieces.
  `Succession(...)` / `AnimationGroup(...)` around an animation of a *nested* mobject
  do this silently (their own group is added to the scene), so a big parent such as a
  window ends up as loose parts in `scene.mobjects`. A later `FadeOut(parent)` then
  re-adds the parent *on top* of everything added since, hiding what should survive
  it. Before adding the survivors, put the parent back: `self.add(parent)`.
- **A child taken out of its parent (`parent.remove(child)`) is not drawn at all** until
  it is added to the scene again: do both in the same breath, not a play apart.
- **`set_z_index` only reaches the family a group has *now*.** Content added later to
  a raised group (a line appended to a HUD panel whose window is at z-index 10) keeps
  z-index 0 and is drawn *under* the panel's own background: the text "does not
  appear". Give new children the parent's z-index when adding them (`TextPanel._adopt`
  in `animations/Terraform/kit.py`).
- **A film helper named like a `manimx` helper silently replaces it.** With
  `from manimx import *` followed by `from stage import *`, a 3D `plate(origin, ...)`
  shadowed the house `plate(mob)`, and the failure surfaced far away as an unexpected
  keyword argument. Give film-local helpers their own names (`ground_plate`).
- **`family_members_with_points()` skips mobjects that have no points yet.** A part
  that builds its faces in `refresh()` must walk `get_family()`, or the faces never get
  their first points and nothing is drawn.
- **A frame whose name interrupts its border** (a plate in the background colour under
  the name) breaks in three ways, all seen only at full size in the MCP film: a glow
  drawn above the plate strikes through the name (give the halo a z-index between the
  box and the plate, `box.z_index + 0.5`); a glow that starts while the name is still
  fading in shows through the half-transparent plate (name first, then glow); and
  `fade()` on the whole frame makes the plate translucent, so the dimmed border runs
  through the dimmed name (fade the title, keep the plate: `Transform` to a copy).
- **`move_to` moves a group by its bounding box.** A tile with a name sticking out of
  its top has its box centre a little above its own centre: moved "to (x, y)" it lands
  low, and the cable to its socket came out slanted by 13 px. Move by a shift
  (`near + RIGHT * dx`), or build the thing at its destination.
- **A highlight box around a Menlo token** needs a hair of padding (0.035, not 0.06) or
  it lands on the next glyph; take the trailing comma or the quotes into the token so
  the box closes in free space (`mark('"id": 1,')`).
- **Identity colours that sit side by side** (three writers, three series): run the
  `dataviz` skill's `validate_palette.js` on the film surface (`--mode dark --surface
  "#0E1117" --pairs all`). The house `SKY` / `LILAC` pair fails colour-vision
  separation; `#508FF9` / `#E26E1A` / `#C170BB` passes (Yjs film).

## Animation
- **`always_redraw`**: never `Create`/`FadeIn` the live mobject (strict-zip crash).
  Animate a static copy, then `add` the live one and remove the copy.
- **Clear updaters before fading** a scene out. (lib) `wipe()` does it.
- **`LaggedStartMap` unpacks each submobject as `*args`**: use
  `LaggedStart(*[FadeIn(m) for m in group])`.
- **Do not stretch `Wait`**: reading holds are owned by `beat`/`read`/`settle`.
  (lib) `play()` never scales a bare `Wait`; `play_unstretched()` bypasses
  `pace.anim_slow` when a fade must keep its exact length.
- **`self.play(..., run_time=X)` overrides every animation's own `run_time`**, including
  `m.animate(run_time=...)` and the parts of a `Succession`. When durations differ,
  set them per animation and leave the play-level kwarg out.
- **`Succession` / `AnimationGroup` put the mobjects of non-introducer animations on
  stage when the play starts**, not when their turn comes (only introducers such as
  `FadeIn` / `Create` are added late). A custom mover scheduled after a `Wait` shows
  early: hide it in `__init__` and reveal it in `interpolate_mobject` (`Travel` in
  `manimx/motion.py`).
- **A mobject removed from its parent during a play is still drawn until that play
  ends**: the renderer freezes its list of moving family members when the play starts.
  A label swapped by an updater (`group.remove(old); group.add(new)`) therefore shows
  old and new on top of each other (`×6` under `×11` reads `×611`). Hide before
  removing: `old.set_opacity(0)`. It only shows in frames sampled *mid-animation*:
  zoom on a counter or a typed label while it runs, not just at the end of a beat.
- **An animation that ends before its play does is re-applied at alpha = 1 on every
  later frame** (a top-level animation, or the last-ending child of a top-level
  `AnimationGroup`). So `play(FadeIn(m), ..., Succession(Wait(5), FadeOut(m)))` fades `m`
  out and then pops it back until the play ends: two captions sat on top of each other
  for 1.5 s. Put the early animation in a `Succession(...)` (it stops interpolating
  after its last child), or use two plays.
- **Recolouring a nested part re-stacks it.** The same split as above: animating
  `field.box.animate.set_stroke(AMBER)` inside a group re-adds the box *after* its
  siblings, and an opaque box then covers the caret that was drawn on it. Fade a
  stroke-only copy in over the part instead of recolouring the part.
- **Two animations on one mobject in the same play** (`FadeIn(m)` plus
  `m.animate.shift(...)`): the second captures the first's start state (transparent).
  Play them one after the other, or fold both into one animation.
- **Two `.animate` builders on one mobject share the last target**, even inside a
  `Succession`: `Succession(m.animate.set_opacity(0.2), Wait(1), m.animate.
  set_opacity(1))` never dims `m` (each `.animate` replaces `m.target`, and both are
  built when the play starts). A dip and return is one animation:
  `UpdateFromAlphaFunc(m, lambda mob, a: mob.set_opacity(...))` (`dip` in
  `animations/Protocols/protocols.py`).
- **An animation of a parent overrides an animation of its child in the same play.**
  `icon.animate.set_opacity(0.45)` next to `icon.leds.animate.set_color(RED)`: the
  LEDs stayed green, because the parent's transform carries its whole family from
  start to target on every frame. Animate disjoint groups (`VGroup(*[m for m in
  icon if m not in icon.leds])`), or set the child's colour directly first.
- **Tweening plain attributes while updaters keep running**: an `Animation` suspends
  the updaters of its mobject. Run attribute tweens on a throwaway `Mobject()` host
  with `suspend_mobject_updating=False` (`Tween`, `Breathe` in `manimx/motion.py`),
  so self-laying-out rows and lines keep following.
- **A mobject driven only by `Tween` may be painted once per play.** During a play
  Manim repaints the mobjects that are animated or own an updater, and whatever is
  drawn *after* the first of them (in z-sorted order); everything before is baked
  into a static image. A tree whose `k` was tweened stayed frozen while a counter
  next to it ran (its z-index put it before the first moving mobject). Give every
  attribute-driven mobject an updater, even an empty one (`_alive` in
  `animations/MIP/kit.py`). It shows only in frames sampled mid-play.
- **`-s` (save last frame) of a house scene is blank**: every scene ends with
  `wipe()`. To look at a layout, render the clip and pull a frame out with ffmpeg.

## Pacing and motion
- **Reading time as a guarantee**: a fixed `read()` after each caption either rushes
  long captions or freezes short ones. `cap()` / `hold()` (in `manimx`, born in the Yjs film)
  swap the caption *as an animation* (it plays under the motion) and then wait only
  for what is left of `chars / 16 + 0.9 s`. `MX_TRACE=1` (or the film's own
  `TRACE_ENV`, e.g. `YJ_TRACE=1`) prints the time each caption really stayed up and
  flags the short ones.
- **A narrated film is paced by its narration**: `tell(caption, vo)` gives the beat
  the time the line takes to say (`words / WPS + VO_PAD`), `cue("phrase")` waits
  until the narrator reaches a word, so the picture changes on it. Cues are computed
  from word counts: when a cue falls *before* the previous animation has finished it
  simply does not wait, so keep the animations between two cues shorter than the
  words between them. `MX_TRACE_DIR` + `tools/voiceover.py` give the timed script.
- **Holds that move**: `hold(ambient=lambda t: [...])` fills the remaining reading
  time with motion that means something (the item under discussion breathes, packets
  keep flowing) instead of a freeze.
- **A wait for a cue is a frozen frame.** In a narrated film with few captions the
  stills are almost all `cue()` waits: the narrator talks, nothing moves. Give the
  wait something that means "this is what is being said": `cue("phrase", ambient=
  lambda rt: [Throb(door, rt)])`, a `Shimmer` on a screen that is waiting, traffic
  that keeps flowing on open connections; or make the motion last until the word
  (`run_time=self.span("phrase")`). The Protocols film went from 45 to 80 % of
  moving time that way.
- **Numbers said in one breath need pictures that fit in one breath.** "Twenty,
  forty, eighty" takes a second to say; the three round trips it describes took
  fifteen on screen, so the clock was raced through them and the trains flashed by.
  Spread the words over the picture instead ("twenty packets in the second round
  trip, forty in the third, eighty in the fourth"), or shorten the picture. The cue
  sheets (`tools/cuesheet.py`) show it: three frames in a row with the same picture.
- **A picture must outlive its sentence.** Four status codes each got a sentence,
  and each answer left the screen half a second into its own sentence: the request
  for the *next* one had been sent as soon as the previous animation ended. Start
  the change that brings the next picture on the next number or noun (`cue("Four
  hundred and one")`, then the request leaves), so every picture stays up from its
  word to the next one. On the cue sheet: the frame under a phrase must still show
  that phrase's picture 0.9 s later.
- **Related numbers must add up on screen.** "53 ms" one way beside "105 ms" there
  and back is two correct roundings and one visible error. Give the smaller one a
  decimal (52.5 and 105), and format a running counter the same way at both ends.
- **`Throb` of a group swells the group, not its members.** Three ticks that sit
  apart, throbbed as one `VGroup`, slide towards and away from their common centre:
  a tick drifted over a certificate card and over the label it was ticking (only a
  full-size frame taken mid-hold showed it). (lib) `throbs([a, b, c], rt)` gives one
  `Throb` per member; keep the single `Throb` for a compact group.
- **Find the dead stretches without watching**: `python tools/motioncheck.py
  <video.mp4>...` prints the share of the film that moves and every still stretch
  of 2 s or more with its timestamp. Aim for no still stretch over about 3 s.
- **Swaps in one place: leave, then arrive.** `play(FadeOut(a), FadeIn(b))` with `a`
  and `b` in the same spot stacks two pictures (two captions, two code panels, a chart
  and the table that replaces it) for half the fade, and a frozen frame of it reads
  as a bug. Fade the old one out first: `FadeOut(a, run_time=0.25)` plus
  `Succession(Wait(0.25), FadeIn(b, run_time=0.4))` in the same play (no play-level
  `run_time`). `then()` and `cap()` in `manimx` do this.

## Claims, conventions and scale (`animations/Certificates`, `animations/MCP`)
- **Look a living standard up before writing a film about it.** The MCP film was
  storyboarded from memory around the `initialize` handshake; the current revision
  (2026-07-28) had removed it. A read-only search of the specification changed half
  the film. Say which revision or ballot the film shows, on screen.
- **Size glyphs for the frame from the start.** The first cut of Certificates had keys
  0.6 wide, a browser 3.6 wide and a hero card over a third of the frame: every
  contact sheet read "small things in an empty frame". Rule of thumb: a secondary
  icon is about 1 unit, a hero panel 5 or more, body text 20 pt and up. Real metrics:
  Menlo advances 0.0083 x font size per character (0.15 at 18 pt), Helvetica about
  0.12 at 18 pt; a layout planned with smaller numbers does not fit.
- **A colour convention must hold in failure states too.** "A seal has its signer's
  colour": turning a broken seal red said "signed by the forger". Mark the failure
  with a cross, do not recolour.
- **An object that "never leaves" must not be animated leaving.** The private key
  slid across the frame on the words "never leaves it". Move the other thing.
- **A source note must be true of the picture above it.** One note for the whole film
  ("fingerprints are real SHA-256") sat under scenes with no fingerprint. One note per
  scene, saying what is real in *that* picture.
- **A list said in one breath gives each item under a second on screen.** Three error
  names in three seconds could not be read: give each item its own clause.
- **Narration speed.** The voice-over is produced with a text-to-speech pipeline that
  speaks about 2.8 words a second (measured on the Protocols takes). Films paced at 2.3
  had lines padded afterwards: use `WPS = 2.6`, `VO_PAD = 0.7`.
- **When nothing may be executed**, write the artifact by hand, label it as an
  illustration on screen, and compute what plain Python can (`hashlib`, a real
  function on seeded data), with asserts at import (`facts.py`, `wire.py`). The label
  must cover the *actors* too: "messages written from the specification" said nothing
  about the model whose replies were typed on screen ("no model, client or server was
  run").
- **Every piece of a mechanism must be on screen before it is used.** In the MCP trust
  scene the model called `read_file`, a tool that was in nobody's context, and the
  consent card named a server that appeared nowhere: the attack could not be followed.
  Walk the scene as a viewer who only has the pixels: where did each name come from?
- **A label lands on the word that names it.** Drawing the host's frame *with* its
  name put "host" on screen four seconds before the narrator said it, then left a 3.6 s
  freeze. Draw the thing while the sentence describes it, fade its name in on the word
  (`cue("is the host")`), and the wait disappears with it.
- **"Nothing is lost" is a claim.** A stateless server lets another copy answer the
  next request; the one in flight on the copy that died is lost and re-sent. Say what
  the picture shows ("the others carry on").

## Clock-driven pictures (`animations/Protocols`)
When the data is a list of timed events (a packet leaves at 105.6 ms and arrives at
158.1 ms, a queue overflows, an acknowledgment comes back), do not choreograph
hundreds of mobjects. Keep "now" in a `Clock` and let painters draw the state at
that instant:

- `Layer` (`manimx`) is a `Painter` with an `alpha` that `FadeIn` / `FadeOut`
  animate; it is repainted on every frame. Its `paint(camera, pixels)` reads `clock.t` and draws
  with Cairo in frame units (`camera.get_cairo_context(pixels)`), or writes pixels
  directly (a picture whose rows appear as their bytes arrive).
- The scene only runs the clock: `self.play(clock.run(210, run_time=6))`, stopping
  where the narrator needs a word (`run_time=self.span("phrase")`). Several views of
  the same instant (packets on a wire, the receiver's picture, the sender's window,
  a live plot) stay in step for free, and the same events replay at any scale.
- A flat scene needs `camera_class=PainterCamera` (`kw.setdefault` in `__init__`).
- Manim builds a fade from a deep copy of the mobject: keep big arrays and the clock
  in objects that copy as themselves (`Shared.__deepcopy__` returns `self`).
- Cairo wants colours as blue, green, red here (Manim's frame is BGRA to Cairo).
- **Manim and the painters share one Cairo context.** Manim leaves its last vector
  path in it (it only strokes and fills with `_preserve`), so a painter's first
  `stroke()` redrew that path in the painter's colour: a thin grey bar appeared
  beside whatever text had been drawn last (the invisible strut of a `line_txt`).
  And a painter's line caps and dashes stayed set for the vector mobjects drawn
  after it. (lib) `PainterCamera` now wraps every `paint` in `save()` / `new_path()`
  / `restore()`.
- Text on moving things: a few `Text` mobjects with an updater (`ride` in the
  Protocols kit); never hundreds. Give mass glyphs a colour that carries their
  content instead (a packet tinted by the pixels it carries).

## A clock that never stops (`animations/HuggingFaceIncident`)
A film about things that are alive the whole time (agents working, traffic on
wires) does not need a scene to run its clock: let an updater do it.

- **`Ticker`**: a mobject whose updater takes `dt` and adds it to `world.t`. Manim
  then renders every `wait()` and `cue()` as animation instead of repeating one
  frame, and painters that read `world.t` keep pulsing and flowing while the
  narrator talks: scenes came out 88 to 100 % moving with almost no `ambient=`.
  Story packets stay explicit (`Send(net, wire)`, an `Animation` that owns one packet
  for the length of its play); background traffic is a `Flow` with a `gain` to tween.
- **Switch the cache off** for such a film (`disable_caching = True` in its
  `manim.cfg`): a play is keyed on the mobjects, not on the clock, so two waits with
  the same mobjects would share one clip.
- **A scene with nothing alive still freezes** (a chart, a timeline): there, a wait
  needs its `ambient=` as before. `tools/motioncheck.py` finds them.
- **Per-item state lives in NumPy arrays** the painter reads (`heat`, `mood`, `seal`,
  one entry per sandbox). `ArrTween(obj, "heat", 0.0, idx=..., lag=0.6)` tweens some
  entries, one after the other with `lag`: a wave across thirty items is one line.
- **A label is drawn *under* a painter with a higher z-index.** Layers sit at z 1
  and 2; a `Text` left at z 0 was hidden by the sandbox floor painted over it (it
  only showed as a dark ghost in a full-size frame). Give the labels of a painter
  scene a z-index of their own.
- **Pull back without a camera**: `Hive.view(k, zoom, at)` gives every position and
  size as seen from close to item `k`; tweening both arrays back to the real ones
  is a zoom-out. Content then slides under the header and the source line: `dip([
  header, note], rt)` takes them out for the length of the move.
- **Assert the layout where it is built.** `assert label.get_right()[0] < panel_right
  - 0.25` next to the label: every overflow of the later passes failed at import,
  with a line number, instead of being found in a frame.
- **The story's date readout must not lie.** A beat the source does not date was
  playing under "12 July 2026". `world.vague = True` shows the month only.

What the independent review found there (a fresh agent, given the source page, the
script and the cue sheets; all fixed), as a list of things to look for next time:
a hedge flattened ("all", "the agents" for "in many cases", "a few" for "some"); two
facts joined by a "But" that made one the cause of the other; a side effect told as
an action ("wipes the board"); a state drawn over a period the source supports for
part of it only (two "not running" tracks from May, where the source says "on these
evaluations"); "more than a day before" drawn 6 px before (enlarge that stretch of
the axis); a recap that overstated (every server orange); an identity colour reused
as a verdict (a green tick in a film where green means "inside the rules"); a
quotation cut without an ellipsis; a blog post called "the report"; a context that
changes the reading left out (the alert was about the company's own network). And:
**regenerate the cue sheets after a narration change** before anyone reads them
(`tools/cuesheet.py` takes the phrases from the source and the frames from the last
render: the two can disagree).

## Charts of a study (`animations/DunningKruger`)
A film about a published result: two marks (a solid dot = measured, a ring =
believed) on a percentile line, then on a chart. What cost a round:

- **Draw only the numbers the paper prints.** The paper printed numbers for two of
  four groups; the other two exist as points in its figures, and one of them dips
  under the straight line a chart would draw between the ends. Compare the groups
  you have numbers for, draw no line or area between them, and say so on screen
  ("the paper prints numbers for these two quarters only", not "the others are not
  printed": they are, as points).
- **A claim rests on all the samples, not on the prettiest one.** "The weakest are
  not the most confident" was shown on 11 and 13 people whose guesses did not
  follow their scores at all. Every sample that prints both numbers went into a
  list beside the chart instead. Read the paragraph around a number, not only the
  number: the limits of a result are usually printed two sentences later.
- **A simulation must not be tuned to its comparison.** "Pure noise" centred on 65
  matched the study's +50 / -18 because 65 was the midpoint of the two numbers it
  was compared with. Take the parameter from the source (the students' average
  guess, 61, is printed), say on screen where it comes from, and say what the
  simulation cannot reproduce. `np.clip` piled sixty dots on the chart's top edge:
  redraw out-of-range samples instead.
- **A cartoon gets its own axes.** The popular curve was first drawn through
  percentiles the meme never had. It now replaces the data for its beat, on axes
  named as the meme names them and without numbers, then leaves.
- **A number sits beside its mark, never on the line the mark sits on.** A plate
  under a number on a rail left a stub of rail in front of it: "-12". Numbers go in
  a row above the marks.
- **No running counter on a mark that moves between two data values**: 29, 45, 58
  on the way from 12 to 62 are nobody's data, and the narrator is saying "sixty-two"
  meanwhile. Hide the number while the mark travels (`Pair.gn`), show it when it
  lands; leave a faint mark where it was when the move is the message
  (`Pair.remember()` + a label of the difference).
- **A mobject added before the line it sits on is drawn under it.** Pairs were added
  to the scene before `Create(rail)`: in four lanes of five the rail ran through
  the bar and the numbers (the first lane, whose rail came first, was fine, so it
  looked data-dependent). Give such objects a z-index when they are built.
- **Expose parts, add parts.** A `Track` or `Chart` whose halves come in apart never
  goes on stage itself; `track.at(p)` reads the rail's current end points, so a
  hero rail can be stretched into a lane and its pair follows.
- **One object, two views.** `Series.stand` (0..1) lays a gap along x like a pair on
  a track or stands it upright on the diagonal; tweening it is the hand-off from
  the line to the chart. Bring the y axis in *during* the swing: lying pairs on a
  numbered y axis read as values.
- **A hold the eye and `motioncheck.py` both see.** A 3 to 5 % `Throb` of one shape
  changes too few pixels to count. What worked: the dashes of a dashed outline
  marching round it (`Rotate` of a `DashedVMobject` about its centre, linear, for
  the whole wait), a painted cloud whose dots twinkle on a clock its own updater
  advances, a bar that swells (`beat` + `Breathe`), a wave along a row (`RowWave`).
- **A curve drawn while it is described** takes its rate function from the sentence:
  `np.interp(a, [0, t_peak, t_floor, 1], [0, 0.2, 0.6, 1])` with `t_peak =
  until("A peak") / total`, so the tip is on the peak when the narrator says it.
- **Panel text beside a chart runs off the frame without a sound** (two lines did,
  found by the edge scan). Place such text with a helper that asserts its right
  edge (`panel()` in the film), and assert the length of source lines (<= 100).
- **Do not overwrite the clips a reviewer is reading.** Quick re-renders replaced
  the real-pace clips while the review agent was pulling frames by timecode. Give
  the reviewer a copy, or render fixes to another media dir until it reports.
- **The second pass is the first reviewer, resumed.** After the rewrite, the script
  (every `voice` line with the on-screen strings and source lines of its beat,
  pulled out of the film with `ast` into one text file) went back to the same
  agent, which still had the paper in its context: three tool calls, five more
  corrections ("only twelve did worse" said of the worst quarter; "the weakest
  quarter" for the half of it that got the lesson; "in every sample" for four).
- **A statistic of a group is not a statement about its members.** "The 12th
  percentile" of the bottom quarter is the rank of its average member; a sentence
  built on it ("only twelve did worse") must still be true of the group.

## Arrows
- **`Arrow(mobject, mobject)` comes out diagonal**: Manim takes the farthest bezier point,
  not the mid-edge. (lib) `arr()` only accepts points: `arr(a.get_right(), b.get_left())`.
- **Loop-back / cycle edges**: route an orthogonal elbow in a free lane
  (`VGroup(Line(a, s1), Line(s1, s2), arr(s2, target))`); lay agent loops as a vertical
  spine so the return runs up one free side. A `CurvedArrow`'s bow flips with the sign
  of `angle`: verify it in a frame. A compact "repeat xN" glyph (see `repeat_glyph` in
  `animations/Diffusion`) is often clearer than any return edge.

## Code panels
- (lib) `code_panel` centres the title bar on the panel before `align_to(UP)`
  (indent-shifted code re-centres the panel, not the bar).
- Highlight with one moving bar: `self.focus(panel, lines, [i, j])`.

## Environment
- **OneDrive breaks venvs**: symlinks become 10-byte text files that "run", exit 0 and
  render nothing. (lib) the shared venv lives in `~/.cache/manimx/venv`.
- **OneDrive stalls long media writes**: HD renders of long films go to a local
  `MEDIA_DEFAULT` (e.g. `/private/tmp/<film>-media`) or `MX_MEDIA_DIR`.
- **Older film folders can be cloud-only** (`ls -lO` shows `dataless`): every read
  then times out while OneDrive cannot fetch them, so an earlier film may not be
  available as a template (`manimx/`, `tools/` and this skill were local). A render
  can also sit for minutes before Manim starts, with no child process (bash reading
  the scripts through the file provider): send the output to a log
  (`> log 2>&1; echo "exit $?" >> log`) rather than through `grep | tail`, which
  shows nothing until the end, and run long renders in the background.
- **Pillow 13 rejects the `mode=` manim 0.21 passes** for `ImageMobject`: pinned `<13`
  in `pyproject.toml`.
- **`.gitignore` blocks `*.png`**: bake photos as `.jpg`, or `git add -f` on purpose.
- Unseeded randomness makes every render different: seed (`np.random.default_rng(7)`).
  `hash("a string")` is random too (it changes with every Python process): never
  derive a phase or a colour from it, use an index.
- **Manim's partial-movie cache can serve a stale clip after a fix.** A play is keyed
  on the scene state when it starts and on the animations' own attributes, not on
  the code they call. A fix inside an updater, a `refresh()` or an
  `interpolate_mobject` leaves the key unchanged, so the old clip is reused and the
  bug "is still there". Render with `./render.sh <scene> --no-cache` after such a fix,
  and for the final HD render.
