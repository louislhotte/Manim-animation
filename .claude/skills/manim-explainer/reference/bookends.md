# Intro / outro / rules cards

Every film (the Manim explainers and the matplotlib `Simulations/<Name>/` series)
opens on a title card and closes on a thank-you card, in the palette of its page:
the warm page for every new film (`look.md` §2: peach `BG #E8D1BF`, `INK #221C18`
title, clay `GOLD #BD4E28` rule), the dark one for the films made before
(`BG #0E1117`, `INK #F5F3EF` title, `MUTED #8A93A6` subtitle, `GOLD #FFD166` rule).

## Manim (`manimx`)
Set class attributes on the film's base scene; `play_intro()` / `play_outro()` do
the rest:

| Attribute | Card |
|---|---|
| `TITLE` | bold title, `INK`, with a rule running 1 unit past both ends |
| `SUBTITLE` | *older films*: the title morphs into this one-line promise (`MUTED`) |
| `TAGLINE` | *older films*: small line under the byline |
| `RECAP` | *older films*: one-line recap on the outro, in `GOLD` |
| `RULE_COLOR`, `BYLINE_COLOR` | default `GOLD`, `SKY` (on the warm page the byline is a quiet ink: the rule is the card's one accent) |
| `intro_emblem()` | optional small mobject at the right end of the rule |

**A new film sets `TITLE` only**: its cards are the title, the rule and the byline
(the house look: no sentence on screen). What the subtitle used to promise, the
narrator says over the card: override `play_intro` to call `self.over_card(VO[...])`
before `super().play_intro()`. The card lasts about nine seconds at a narrated
film's pace: a line of some fifteen words fits.

The card **centres the emblem's box on the right end of the rule**, 0.3 above it.
With a long title the rule ends about 0.9 from the frame's edge, so an emblem that
hangs right of that point is cropped (MIP film: only its first dot was on screen).
Shift it with an invisible pad inside the returned group: `VGroup(g, pad.next_to(g,
RIGHT, buff=0))` moves `g` left by half the pad's width (`LEFT` moves it right).
Look at the intro card in a full-size frame like any other scene.

Byline: **"Created by Ptolémé"**. Outro title: **"Thank you for watching!"**.
Thin scene classes expose them: `class Intro(_Base): construct -> self.play_intro()`.
Older films keep bespoke `play_intro` overrides; new films should not need one.

## Rules / setup card (silent simulations and games only)
Before the action, state the rules and the agents' stats in two colour-coded panels,
then the one-sentence law and a punchy takeaway (*"This is math, not magic."*). A
persistent bottom key can keep the rules visible throughout. This is for a film
with no narrator. In a narrated film the narrator states the rules and the screen
shows them as a picture (the house look).

## matplotlib (`Simulations/PredatorPrey/`)
Render each card to a 1920x1080 PNG (`cards.py`), the simulation to mp4 (`viz.py`),
and stitch `intro -> rules -> sim -> outro` in **one** ffmpeg `concat` pass with a
0.4 s fade to/from black (`film.py`). Force every input to
`scale=1920:1080,fps=30,format=yuv420p,setsar=1` so concat joins cleanly. Draw the
past-both-ends underline by measuring the title with `text.get_window_extent()` after
`fig.canvas.draw()`. Render to local `/tmp` and `mv` into the OneDrive repo (writing
the mp4 straight into the synced folder stalls for minutes).
