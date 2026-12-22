# The house look: a title, one picture, a flat warm page

Every film made since December 2026 looks like the second cut of
`animations/BirchSwinnertonDyer`. Three rules, in the user's words:

- **A view is its title and its picture.** "NEVER add subtitles, and focus on clean,
  text-free scenes (only title and scene, nothing else, no explication, no sourcing, no
  subtitle, no weird things)."
- **One flat warm page.** "Any chance the background can be more unified / claude-like.
  No stars, or points, only things that feel minimalist and clean."
- **Clean forms and motion.** Asked for all three at once: "that level of conciseness in
  the views, that background colour and that cleanliness in animations from now on".

Films made before keep their look (dark page, captions, `cite`). Convert one only when
asked (§7).

## 1. A view is its title and its picture

On screen at any moment: one short title and one picture. The narrator says the rest.

| Picture (allowed) | Text about the picture (never) |
|---|---|
| the view's title: 2 to 6 words, a question works well | a caption sentence, wherever it sits |
| an equation, a value on an axis, a number with its unit | a line that explains, comments or concludes |
| a name on the thing it names (a curve, a node, a file) | a source line (`cite`, `note`) |
| the subject's own text: code, a log line, a page of a paper | a takeaway card, a recap, a bullet list |
| | subtitles, burned in, muxed, or as a file beside the video |

The test: if the narrator says it, it is not written. A label is a name, never a clause.

- **Beats** start with `self.voice(VO[...])`, never `tell(caption, vo)`. No `caption`,
  `say`, `cap`, `lead`, `keep`, `note`, `cite`, `takeaway` in a new film.
- **The title**: `self.header("What is the problem?", HERO_C)` (top left, a coloured
  rule under it), or the film's own (the BSD film: a centred question in the film's
  serif, kept on screen across the scenes of one chapter). One per view.
- **The cards** carry the title, the rule and the byline: set `TITLE` only and leave
  `SUBTITLE`, `TAGLINE` and `RECAP` empty.
- **Sources** go in the README ("Sources"). The facts are checked as before
  (`real-data.md`, SKILL §5.7); they are just not printed on the film.
- **Subtitles: never.** `tools/narration/place.py` writes a `.srt` only when
  `narration/config.json` has `"subtitles": true`: leave it out. Never mux a subtitle
  stream, never leave a `.srt` named like the video beside it (players load it by
  themselves). `tools/voiceover.py` writes `voiceover.srt` at the film's root as a
  teleprompter: it stays there.

With no text to lean on, the picture has to do more: every claim the narrator makes
gets its picture, on its word (SKILL §4), and a wait for the narrator must move.

## 2. The page

`MX_THEME=warm` is read once, when `manimx` is imported: the film's first module sets
it (`os.environ.setdefault("MX_THEME", "warm")` before `from manimx import *`) and its
render.sh exports it (`tools/edgecheck.py` reads it). `tools/new_film.py` writes both.

| Role | Name | Value | Use |
|---|---|---|---|
| page | `BG` | `#E8D1BF` | peach paper, one flat colour |
| card | `PANEL` | `#FAF7F2` | cream: cards, code panels, the rim of a dot, a highlight |
| ink | `INK` | `#221C18` | warm black: text, the main line of a drawing |
| secondary | `MUTED` | `#7A695C` | axes, quiet labels |
| hairline | `FAINT` | `#D2B7A3` | the edge of a card, inactive cells |
| accent | `GOLD` | `#BD4E28` | clay, not gold: the one thing to look at, the rule under a title |
| status | `GOOD` `BAD` | `#3E7D46` `#B3323C` | checked / wrong |
| hues | `SKY` `MINT` `LILAC` `AMBER` | `#2F64AD` `#167A78` `#7A4AA5` `#A9650F` | the film's colour language: alias them |

- **Nothing on the background**: no stars, dots, grid, gradient, vignette, texture or
  drifting particles. The empty part of a frame is the flat page.
- **One accent.** Clay marks what to look at. The hues carry meaning (a category keeps
  its colour all film); three or four in a view at most. Every hue reads at 3 : 1 or
  better on the page.
- **Mid-tones are mixed, not transparent**: `mix(BG, MUTED, 0.5)` for something
  inactive, `mix(PANEL, c, t)` for a tint of `c`.
- **Text is `INK`** (`MUTED` when secondary). A hue on text only for a name written in
  the colour of its thing.

## 3. Forms

- **Cards.** A picture that needs a ground sits on a cream card with a hairline edge
  and a soft shadow: `card(mob)` (sized to `mob`, placed behind it, not containing
  it), `card(w=5, h=3)`. A code panel is already a cream card on this page: give it
  its shadow, `VGroup(soft_shadow(panel[0]), panel)`. Never a dark panel.
- **Fills are flat.** A translucent colour over peach turns grey. `heatmap`, `vcells`,
  `chip` and `pill` fill with a flat tint from cream to the colour on this page; do
  the same by hand (`set_fill(mix(PANEL, c, v), opacity=1)`), also when a cell's
  value changes.
- **Dots.** Nothing glows. `glow_dot(c)` is a flat dot with a cream rim on this page
  (so `stream` sends flat packets); a marked value on a graph is
  `Dot(p, color=c).set_stroke(PANEL, width=2.6)`. A dot that a line will cross later
  gets `set_z_index`.
- **Lines** are plain strokes (width 2 to 4) in `INK` or a hue; axes and guides in
  `MUTED`.
- **Highlights get darker, not whiter**: `mix(c, INK, 0.45)` for an `Indicate`, a
  pulse of `mix(c, INK, 0.6)` along a coloured line that is already drawn, a thin
  cream stroke inside an ink line.

## 4. Motion

- One thing moves at a time, and it is what the narrator is talking about.
- Motion means something or it is not there: no sparks, bursts of particles, drifting
  dots, glow pulses. An announcement may send a ring or two out of its source
  (`ripple`); that is the loudest thing a film does.
- A wait moves quietly: what is being discussed swells by 5 to 8 % (`Throb`,
  `throbs`), a darker pulse runs along a line, a counter runs. `look()` in
  `animations/BirchSwinnertonDyer/bsd.py` makes that the default of every `cue` and
  `hold`.
- Arrivals are small: `FadeIn(shift=...)`, `Create` for a line, `Write` for a formula.

## 5. What a dark-page habit breaks on this page

| Habit | What happens | Instead |
|---|---|---|
| `Indicate`, `Flash`, `Circumscribe`, `SurroundingRectangle` without `color=` | yellow: it washes out | pass the hue, or the hue darkened (`mix(c, INK, 0.45)`) |
| `color=WHITE`, `mix(c, WHITE, t)` to light something up | paler reads as weaker | `mix(c, INK, t)`; `PANEL` when a light tone is wanted |
| a shape left at Manim's default (white stroke or fill) | a pale ghost | always pass a colour |
| a white `ShowPassingFlash` along a coloured line | reads as a gap in the line | the same hue, darker |
| a translucent fill over the page | colour plus peach is grey | a flat tint at opacity 1 |
| stacked translucent discs (a glow) | a smudge | a flat dot, a cream rim |
| `Write` of a `MarkupText` or an SVG | each glyph flashes a pale outline (its default stroke is white) | `own_stroke(m)` first; `manimx.Text` does it by itself on this page |
| a dark card or panel | a hole in the page | `card()` |

Film-specific pieces to read before writing your own: `animations/BirchSwinnertonDyer/
kit.py` (`pulse_c`, `halo_dot`, `shockwave`, `PageShot` for a page of a paper, `M` for
formulas in Pango markup) and `bsd.py` (`chapter`, `look`, `glint`).

## 6. Checking the look

- `python3 tools/lint_film.py <film>.py` on a warm-page film: `E104` (subtitles asked
  for, or a `.srt` beside a video), `W207` (a sentence on screen, a card subtitle),
  `W208` (white or yellow).
- In every contact sheet and full-size frame: is anything on screen besides the title
  and the picture? Anything on the background? A glow, a halo, a grey film of colour?
  A flash that went pale? A pale outline while text is being written (take a frame
  *during* a `Write`)? More than one accent?

## 7. Giving an older voiced film the look

Only when asked, and as a picture-only pass: the voice is not touched.

1. Keep a copy of the sources and of the first cut (`data/` is git-ignored).
2. Set the theme (§2), then walk the film through §3 to §5. Change no `run_time`.
3. Render scene by scene; each clip must be as long as before, to the frame (compare
   with `narration/cues.json`).
4. Stitch, then `tools/narration/place.py`: `placement.json` and the audio stream
   come out identical, so nothing needs to be said again.
5. Read a contact sheet per scene and full-size frames as for a new film (SKILL §5).
