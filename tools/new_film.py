"""Scaffold a new explainer: animations/<Name>/ wired to manimx and the shared renderer.

    python3 tools/new_film.py RAFT "Retrieval-Augmented Fine-Tuning" \
        "Why a model should study the documents it will be quizzed on" --prefix RAFT

Creates <name>.py (storyboard docstring, the narrator's script, a base scene, three
scene stubs that already follow the house look, Intro/Outro), render.sh and README.md.
Fill the STORYBOARD and the script first, then the scenes.

The house look (the skill's reference/look.md): a view is its title and its picture, on
one flat warm page (``MX_THEME=warm``), with flat, clean forms. The film is narrated and
nothing the narrator says is written on screen: no caption, no source line, no subtitle.
The promise given here as the subtitle goes to the docstring and the README, not to the
title card.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]

FILM_PY = '''"""{title}: {subtitle}.

A narrated film in the house look: a view is its title and its picture, on one flat
warm page. Numbers, names and formulas that belong to the picture are picture;
sentences are not. No caption, no source line, no subtitle: the voice carries the
explanation, the README carries the sources.

STORYBOARD (write this before any code; one line per scene, see the skill):

    scene        question it answers        hero visual (fills the frame)        what moves
    1 problem    ...                        ...                                  ...
    2 mechanism  ...                        ...                                  ...
    3 payoff     ...                        ...                                  ...

Persistent motif (the object that travels through every scene): ...
Real data / source: ...  (named in the README, never on screen)
Narration: VO below is every line the narrator says, numbers spelled out. A beat starts
with ``self.voice(VO[...])``; ``self.cue("phrase")`` lands a change on the narrator's word.

Scenes render alone (``./render.sh problem --quick --check``); ``./render.sh full``
stitches them. Pacing knobs: {prefix}_QUICK, {prefix}_DELAY, {prefix}_READ;
{prefix}_VOICE=0 ignores the recorded voice (narration/voice.json).
"""

from __future__ import annotations

import os
from pathlib import Path

# The flat warm page of the house look: read once, when manimx is imported.
os.environ.setdefault("MX_THEME", "warm")

import numpy as np  # noqa: E402
from manimx import *  # noqa: E402, F403

HERE = Path(__file__).resolve().parent
# The recorded voice sets the timing. None until tools/narration/speak.py has run.
VOICE = load_voice(HERE / "narration" / "voice.json", "{prefix}")

# ---- the film's colour language (semantic aliases of the house hues) -------- #
HERO_C = GOLD  # the one to look at: the page's single accent (clay)
DATA_C = SKY  # data at rest
DONE_C = GOOD  # resolved

RNG = np.random.default_rng(7)  # seeded: every render is identical
VALUES = RNG.uniform(size=(7, 14))  # TODO: the real data; it is the film's motif
FOCUS = (2, slice(4, 9))  # the cells the story is about

# ---- the script: every line the narrator says; none of it is written on screen -- #
VO = {{
    "i1": "One sentence over the title card: the question this film answers.",
    "p1": (
        "Say what the viewer is looking at, in one plain sentence. "
        "Then point at the one thing that matters."
    ),
    "m1": (
        "Show the mechanism moving: the same object, transformed step by step, "
        "a thousand times over."
    ),
    "y1": (
        "Land the takeaway on the picture itself. "
        "The viewer has seen it before, and now it is resolved."
    ),
}}


class _Common(NarratedMixin):
    pace = Pace.from_env("{prefix}", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    # The cards carry the title and the byline: no SUBTITLE, TAGLINE or RECAP.
    TITLE = "{title}"
    SCENES = ("problem", "mechanism", "payoff")
    VOICE = VOICE
    # The narrator's pace, until a voice is recorded.
    WPS = VOICE["words_a_second"] if VOICE else 2.6
    VO_PAD = 0.6

    def play_intro(self):
        # The card lasts about nine seconds: a line of some fifteen words fits.
        self.over_card(VO["i1"])
        super().play_intro()

    def motif(self, cell=0.56):
        """The object that travels through the film (here: the data heatmap)."""
        return heatmap(VALUES, DATA_C, cell=cell)

    # ---- scene 1 --------------------------------------------------------- #
    def scene_problem(self):
        # The view's only text furniture: its title.
        self.header("What is the problem?", HERO_C)

        # The hero visual IS the explanation: real values drawn as a picture, big
        # enough to fill the frame under the title. A card lifts it off the page.
        grid = self.motif().move_to(DOWN * 0.35)
        sheet = card(grid)
        # A beat lasts as long as its line takes to say. None of it is shown.
        self.voice(VO["p1"])
        self.play(FadeIn(sheet, shift=UP * 0.2), run_time=0.7)
        rows = [FadeIn(r, shift=RIGHT * 0.2) for r in grid]
        self.play(LaggedStart(*rows, lag_ratio=0.1), run_time=1.4)

        hot = SurroundingRectangle(grid[FOCUS[0]][FOCUS[1]], color=HERO_C, buff=0.06)
        # The picture changes on the narrator's word.
        self.cue("point at")
        self.play(Create(hot), run_time=0.6)
        # A hold that moves: what the narrator talks about swells and settles.
        self.settle(ambient=lambda rt: [Throb(hot, rt, amp=0.05)])
        self.wipe()

    # ---- scene 2 --------------------------------------------------------- #
    def scene_mechanism(self):
        self.header("How does it work?", HERO_C)

        items = [("first", 0.62), ("second", 0.21), ("third", 0.17)]
        bars = prob_bars(items, unit=8.2, fs=40, gap=1.15, color=DATA_C)
        bars.move_to(UP * 0.2)
        n = ValueTracker(0)
        counter = live_number(
            n,
            fmt="{{:,.0f}} steps",
            fs=46,
            anchor=lambda m: m.next_to(bars, DOWN, buff=0.8),
        )

        self.voice(VO["m1"])
        grow = [GrowFromEdge(r, LEFT) for r in bars]
        self.play(LaggedStart(*grow, lag_ratio=0.15), run_time=1.2)
        self.add(counter)
        self.cue("a thousand")
        # The motion lasts until the end of the line: nothing freezes while the
        # narrator talks.
        run = self.span(floor=2.0)
        self.play(n.animate.set_value(1000), run_time=run, rate_func=linear)
        self.settle()
        self.wipe()

    # ---- scene 3 --------------------------------------------------------- #
    def scene_payoff(self):
        self.header("What changes?", DONE_C)

        # Reprise the motif: the same picture, now resolved. No bullet list, no
        # takeaway card: the narrator says it, the picture shows it.
        grid = self.motif().move_to(DOWN * 0.35)
        fixed = grid[FOCUS[0]][FOCUS[1]]
        self.voice(VO["y1"])
        self.play(FadeIn(card(grid)), FadeIn(grid), run_time=0.8)
        self.cue("resolved")
        self.play(fixed.animate.set_fill(DONE_C, opacity=1.0), run_time=1.0)
        self.settle(ambient=lambda rt: throbs(list(fixed), rt, amp=0.08))
        self.wipe()


class _Base(_Common, ExplainerScene):
    pass


# ---- renderable scenes ------------------------------------------------------ #
class Intro(_Base):
    def construct(self):
        self.play_intro()


class Problem(_Base):
    def construct(self):
        self.scene_problem()


class Mechanism(_Base):
    def construct(self):
        self.scene_mechanism()


class Payoff(_Base):
    def construct(self):
        self.scene_payoff()


class Outro(_Base):
    def construct(self):
        self.play_outro()
'''

RENDER_SH = """#!/usr/bin/env bash
#
# Render the "{title}" explainer.
#
# ./render.sh [SCENE] [-q l|m|h|k] [--quick] [--check] [--stitch] [--list] [-p]
# Everything else (shared venv, scene lookup, stitching, --check) lives in
# tools/render_lib.sh: run ./render.sh --help for all options.
#
export MX_THEME=warm  # the house look: a flat peach page, cream cards, a clay accent (manimx/palette.py)
FILE={snake}.py
FILM=""  # `full` stitches SCENES: one scene in memory at a time
SCENES=(Intro Problem Mechanism Payoff Outro)
source "$(cd "$(dirname "${{BASH_SOURCE[0]}}")" && pwd)/../../tools/render_lib.sh"
"""

README = """# {title}

{subtitle}. A narrated Manim film built on `manimx`, in the house look: a view is its
title and its picture, on one flat warm page. Nothing the narrator says is written on
screen: no captions, no source lines, no subtitles.

## What it teaches

1. **Problem**: ...
2. **Mechanism**: ...
3. **Payoff**: ...

## Storyboard and script

See the docstring at the top of `{snake}.py` (question, hero visual and motion per
scene; the persistent motif; the data source) and `VO`, every line the narrator says.

## Scenes

`Intro · Problem · Mechanism · Payoff · Outro`, each renderable alone;
`./render.sh full` stitches them into the film.

## Render

```bash
./render.sh problem --quick --check   # layout pass + edge scan + contact sheet
./render.sh full                      # whole film, 480p
./render.sh full -q h                 # final 1080p60 (slow: run in background)
```

Pacing knobs: `{prefix}_READ` (reading hold), `{prefix}_DELAY` (rhythm),
`{prefix}_QUICK=1` / `--quick` (collapse holds), `{prefix}_VOICE=0` (ignore the
recorded voice).

The voice: `tools/narration/` (cue_times.py, speak.py, cue_times.py again, render,
place.py, listen.py; each tool's header says what it does). No `.srt` is written, and
none should be: leave `"subtitles"` out of `narration/config.json`.

**Measured runtime:** TODO (`ffprobe` the final render).

## Sources

TODO: every number in the film, and where it comes from. The sources live here: they
are never shown on screen.
"""


def snake(name: str) -> str:
    return re.sub(r"(?<!^)(?=[A-Z])", "_", name).lower()


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("name", help="CamelCase folder name, e.g. RAFT or VectorClocks")
    ap.add_argument("title", help='on-screen title, e.g. "Vector Clocks"')
    ap.add_argument(
        "subtitle",
        help="one-line promise of the film (docstring and README only: the title "
        "card carries the title and the byline)",
    )
    ap.add_argument(
        "--prefix", help="env-var prefix for pacing knobs (default: initials)"
    )
    args = ap.parse_args()

    if not re.fullmatch(r"[A-Z][A-Za-z0-9]+", args.name):
        sys.exit("name must be CamelCase, e.g. VectorClocks")
    root = REPO / "animations" / args.name
    if root.exists():
        sys.exit(f"{root} already exists")
    prefix = (
        args.prefix
        or "".join(c for c in args.name if c.isupper())[:4]
        or args.name[:3].upper()
    )
    fields = dict(
        title=args.title,
        subtitle=args.subtitle,
        prefix=prefix,
        snake=snake(args.name),
    )
    root.mkdir(parents=True)
    (root / f"{fields['snake']}.py").write_text(FILM_PY.format(**fields))
    (root / "render.sh").write_text(RENDER_SH.format(**fields))
    (root / "render.sh").chmod(0o755)
    (root / "README.md").write_text(README.format(**fields))
    print(
        f"Created {root.relative_to(REPO)}/ ({fields['snake']}.py, render.sh, README.md)"
    )
    print(
        "Next: write the STORYBOARD and the script (VO), then  cd",
        root.relative_to(REPO),
        "&& ./render.sh problem --quick --check",
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
