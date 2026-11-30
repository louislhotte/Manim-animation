"""Embeddings: how a list of numbers carries meaning.

A short film made to be narrated. One picture carries it: **the map**, a cloud of
points in space where every point is a word (later: a page). Three ideas, one per
scene, then what machines do with them:

    a word is a point   ->   close means similar   ->   a direction is an idea
                        ->   searching is measuring a distance

STORYBOARD (question | hero visual | what moves | takeaway)

    1 Point      how can numbers hold a word?   the word "king" as letter tiles, then
                 as its 300 real numbers (a grid of cells), then as one point | the
                 grid collapses into a point; 300 directions leave it and fold down
                 to three; 740 words drift from random places to their own, while a
                 counter runs to six billion words read; families light up; the view
                 goes close to "king" and names its five nearest words |
                 "Close in space means close in meaning."
    2 Direction  what does a difference mean?   four words pulled out of the map and
                 laid flat, the map staying behind them | the step man -> woman is
                 drawn, slides onto king and lands beside queen; four more pairs take
                 the same step; king - man + woman lands on an empty spot whose
                 nearest word is queen; then another sheet: the step france -> paris
                 started from 43 countries, a field of identical arrows |
                 "A direction in space is a relation between meanings."
    3 Search     what is that good for?   120 pages of a handbook as a second map |
                 pages become points; a question becomes a point and lands among them;
                 every page slides to its exact distance from the question (a radar);
                 the three closest are listed with their scores and the words they
                 share with the question | "It matched the meaning, not the words."
    4 Machines   and beyond search?   the same radar | the closest pages flow into a
                 language model's prompt; the radar re-centres on a page: related
                 pages; then the word map comes back, with its gold step |
                 "Meaning, turned into geometry."

Motif: the map (``kit.Space``). A pale point is a word or a page; **gold is a
direction that means something**; amber is the question, mint what a search returns.

What is real: every position, score and count (``data.py``, baked by
``generate_assets.py``): GloVe 6B 300-d word vectors (Pennington, Socher, Manning,
2014) and the sentence model all-MiniLM-L6-v2. What is drawn for the film: the
drift of scene 1 (the end positions are real, the path is not), and the handbook
of scenes 3 and 4, which was written for it (``corpus.py``). The two maps are
3-D sketches of 300 and 384 dimensions (t-SNE): they keep neighbours together,
not distances. Wherever the film measures, it uses the real vectors and says how.

Scenes render alone (``./render.sh point --quick --check``) or stitched
(``./render.sh``). Pacing: the film is cut to its recorded voice (``narration/``:
each beat lasts as long as its line, each cue lands on its word). ``EMB_VOICE=0``
ignores the recording and paces for a reader at ``EMB_WPS`` words a second;
``EMB_QUICK`` collapses the holds.
"""

from __future__ import annotations

import bisect
import json
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manimx import *

from kit import *  # noqa: F403
import data as D

# One line per scene: what is real, what is drawn for the film.
POINT_NOTE = "Vectors: GloVe 6B, 300-d (Pennington et al., 2014). 3-D map: a t-SNE sketch. The drift is drawn."
DIRECTION_NOTE = "GloVe 6B, 300-d: flat views of the real vectors. Nearest word by cosine, the sum's own words aside."
SEARCH_NOTE = "A handbook written for the film, embedded with all-MiniLM-L6-v2. Scores: real cosine similarities."
MACHINES_NOTE = "Same handbook, same model. No language model was run: the answer is drawn, not generated."
NOTES = [POINT_NOTE, DIRECTION_NOTE, SEARCH_NOTE, MACHINES_NOTE]

# The recorded voice (narration/speak.py): for every line, how long it takes to say
# and when each of its words starts. Lines it does not hold fall back to EMB_WPS.
_VOICE_FILE = Path(__file__).resolve().parent / "narration" / "voice.json"
VOICE = (
    json.loads(_VOICE_FILE.read_text())["lines"]
    if os.environ.get("EMB_VOICE", "1") != "0" and _VOICE_FILE.exists()
    else {}
)
assert all(len(n) <= 100 for n in NOTES), [len(n) for n in NOTES]  # Pango wraps a longer line at 480p

MAP_AT, MAP_UNIT = (0.3, 0.0), 2.15


def num(v, places=2):
    """A number as the film prints it: a real minus sign, fixed decimals."""
    s = f"{abs(v):.{places}f}"
    return ("−" if v < 0 and float(s) != 0 else "") + s


class Dial:
    """Two plain numbers a readout is drawn from (``Tween`` them)."""

    def __init__(self, value=0.0, alpha=0.0):
        self.value, self.alpha = float(value), float(alpha)


def readout(dial, fmt, place, fs=26, color=INK, **kw):
    """A number that follows ``dial.value`` and fades with ``dial.alpha``."""

    def build():
        m = line_txt(fmt(dial.value), fs=fs, color=color, **kw)
        place(m)
        m.body.set_fill(opacity=dial.alpha)
        return m

    return always_redraw(build)


class _Common(NarratedMixin):
    pace = Pace.from_env("EMB", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "Embeddings"
    SUBTITLE = "How a list of numbers carries meaning"
    TAGLINE = "words as points, meaning as geometry"
    RECAP = "Meaning, turned into geometry."
    RULE_COLOR = STEP_C
    TRACE_ENV = "EMB_TRACE"
    WPS = float(os.environ.get("EMB_WPS", 2.6))  # the narrator: 156 words a minute
    VO_PAD = 0.7

    # ---- the recorded voice: beats as long as their take, cues on their word ---- #
    def voice(self, vo, at=0.0):
        super().voice(vo, at)
        take = VOICE.get(vo)
        if take is None:
            return
        self._cap_need = take["dur"] + self.VO_PAD
        caps = self.__dict__.get("_caps")
        if caps and caps[-1]["note"] == vo:  # the trace row super() just wrote
            caps[-1]["need"] = self._cap_need

    def until(self, phrase, lead=0.3):
        take = VOICE.get(self._vo)
        if take is None:
            return super().until(phrase, lead)
        i = self._vo.index(phrase)
        marks = take["marks"]  # [[index of a word in the line, second it starts], ...]
        k = bisect.bisect_right([m[0] for m in marks], i) - 1  # its word, or the one before
        return self._vo_t0 + marks[max(k, 0)][1] - lead - self.renderer.time

    def over_card(self, vo):
        take = VOICE.get(vo)
        if take is None:
            return super().over_card(vo)
        self.narrate(vo, need=take["dur"] + self.VO_PAD)

    def intro_emblem(self):
        """Four points and the step between two of them: the film in one glyph."""
        pts = [(-0.3, -0.12), (0.02, -0.16), (-0.24, 0.2), (0.1, 0.16)]
        dots = VGroup(*[Dot([x, y, 0], radius=0.045, color=STAR) for x, y in pts])
        a = Line([pts[0][0], pts[0][1], 0], [pts[1][0], pts[1][1], 0]).set_stroke(STEP_C, 3)
        b = Line([pts[2][0], pts[2][1], 0], [pts[3][0], pts[3][1], 0]).set_stroke(STEP_C, 3)
        pad = Rectangle(width=0.5, height=0.1).set_stroke(opacity=0).set_fill(opacity=0)
        g = VGroup(a, b, dots)
        return VGroup(g, pad.next_to(g, RIGHT, buff=0))

    def open_world(self):
        """The scene's clock. From here on every wait is rendered as motion."""
        self.world = World()
        self.ticker = Ticker(self.world)
        self.add(self.ticker)
        return self.world

    def chapter(self, label, color=STEP_C, note=None):
        """The animations that bring in the section header and the bottom line."""
        self.head = self.section_header(label, color).set_z_index(12)
        anims = [FadeIn(self.head, shift=DOWN * 0.2)]
        if note:
            self.foot = self.note(note)
            anims.append(FadeIn(self.foot))
        return anims

    def keep(self, text, **kw):
        """The scene's one caption, its takeaway. It arrives on the sentence that says
        it and stays to the end; the narration's own clock is left alone, so the
        scene still ends on the narrator's last word (``settle``)."""
        new = self.say(text, **kw)
        new.set_z_index(20)
        self._cap = new
        return Succession(FadeIn(new, shift=UP * 0.1, run_time=0.6))

    def wipe(self, rt=None):
        if getattr(self, "ticker", None) is not None:
            self.remove(self.ticker)
            self.ticker = None
        super().wipe(rt)


class _Flat(_Common, Scene):
    """A flat scene whose painters draw straight onto the frame."""

    def __init__(self, **kw):
        kw.setdefault("camera_class", PainterCamera)
        super().__init__(**kw)

    # ====================================================================== #
    # 1 · A word becomes a point
    # ====================================================================== #
    def scene_point(self):
        w = self.open_world()
        king_id = D.WORD_ID["king"]
        space = Space(w, D.XYZ, at=MAP_AT, unit=MAP_UNIT)
        space.on[:] = 0.0
        space.yaw, space.pitch = -0.35, 0.22
        home = space.home[king_id]

        # ---- 1.1 letters say nothing about meaning ------------------------------------ #
        king = letter_tiles("king").move_to([0, 1.35, 0])
        kind = letter_tiles("kind").move_to([-3.55, -0.85, 0])
        queen = letter_tiles("queen").move_to([3.3, -0.85, 0])
        assert "king"[:3] == "kind"[:3] and set("king") & set("queen") == {"n"}

        def tie(a, b):  # the same letter in two words
            return Line(a.get_bottom() + DOWN * 0.08, b.get_top() + UP * 0.08).set_stroke(STEP_C, width=4)

        def ring(box):  # ... and the two tiles that hold it
            return box.copy().set_fill(opacity=0).set_stroke(STEP_C, width=4)

        ties_kind = VGroup(*[tie(king.tiles[k], kind.tiles[k]) for k in range(3)])
        rings_kind = VGroup(*[ring(b) for b in (*king.tiles[:3], *kind.tiles[:3])])
        tie_queen = tie(king.tiles[2], queen.tiles[4])
        rings_queen = VGroup(ring(queen.tiles[4]))

        def verdict(count, meaning, mark, under):
            a = line_txt(count, fs=23, color=STEP_C, weight="MEDIUM")
            row = VGroup(mark, line_txt(meaning, fs=29, color=INK, weight="BOLD")).arrange(RIGHT, buff=0.2)
            return VGroup(a, row).arrange(DOWN, buff=0.1).next_to(under, DOWN, buff=0.3)

        v_kind = verdict("3 letters out of 4 in common", "unrelated", make_cross(MUTED, sw=6, scale=0.7), kind)
        v_queen = verdict("1 letter in common", "closely related", make_tick(GOOD, sw=6, scale=0.7), queen)
        codes = VGroup(*king.codes)
        for c in codes:
            c.set_opacity(0)

        self.voice(
            "To a computer, a word is only letters, and letters say nothing about meaning. "
            "King and kind are one letter apart. King and queen share a single one."
        )
        self.play(
            *self.chapter("1 · A word becomes a point", STEP_C, POINT_NOTE),
            LaggedStart(*[FadeIn(t, shift=UP * 0.2) for t in king], lag_ratio=0.2),
            run_time=1.1,
        )
        self.cue("only letters")
        self.play(LaggedStart(*[c.animate.set_opacity(1) for c in codes], lag_ratio=0.3), run_time=1.0)
        self.cue(
            "King and kind",
            ambient=lambda rt: [LaggedStart(*[Throb(c, rt * 0.6, amp=0.2) for c in codes], lag_ratio=0.2)],
        )
        self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.15) for t in kind], lag_ratio=0.12), run_time=0.6)
        self.play(LaggedStart(*[Create(ln) for ln in ties_kind], lag_ratio=0.25), FadeIn(rings_kind), run_time=0.8)
        self.play(FadeIn(v_kind, shift=UP * 0.1), run_time=0.5)
        self.cue("King and queen", ambient=lambda rt: [Throb(v_kind[1], rt, amp=0.06)])
        self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.15) for t in queen], lag_ratio=0.1), run_time=0.6)
        self.play(Create(tie_queen), FadeIn(rings_queen), run_time=0.6)
        self.play(FadeIn(v_queen, shift=UP * 0.1), run_time=0.5)
        self.hold(ambient=lambda rt: [Throb(v_queen[1], rt, amp=0.06), Throb(v_kind[1], rt, amp=0.06)])

        # ---- 1.2 numbers instead ------------------------------------------------------- #
        grid = vec_grid(D.KING, cols=30, cell=0.255, gap=0.05).move_to([0, -0.62, 0])
        first = ",  ".join(num(v) for v in D.KING[:6])
        values = mono(f"[ {first},  …  ]", fs=22, color=INK)
        slot = Rectangle(width=king.width * 0.46, height=king.height * 0.46)
        row = VGroup(slot, mono("=", fs=26, color=MUTED), values).arrange(RIGHT, buff=0.3).move_to([0, 1.75, 0])
        assert row.width < 13.0, row.width
        count = line_txt("300 numbers", fs=25, color=STEP_C, weight="BOLD")
        key = VGroup(
            RoundedRectangle(width=0.24, height=0.24, corner_radius=0.04, stroke_width=0).set_fill(NEG_C, 1),
            line_txt("below zero", fs=20, color=MUTED),
            RoundedRectangle(width=0.24, height=0.24, corner_radius=0.04, stroke_width=0).set_fill(POS_C, 1),
            line_txt("above zero", fs=20, color=MUTED),
        ).arrange(RIGHT, buff=0.14)
        key[2:].shift(RIGHT * 0.3)
        put(count, grid.get_left()[0], grid.get_bottom()[1] - 0.4)
        key.shift([grid.get_right()[0] - key.get_right()[0], count.get_center()[1] - key.get_center()[1], 0])
        gone = VGroup(kind, queen, ties_kind, tie_queen, rings_kind, rings_queen, v_kind, v_queen)

        self.voice(
            "So an embedding model swaps the letters for numbers. This is king: three hundred "
            "of them, learned from text."
        )
        self.play(FadeOut(gone, shift=DOWN * 0.15), run_time=0.5)
        self.play(king.animate.scale(0.46).move_to(slot), run_time=0.7)
        self.cue("for numbers")
        self.play(FadeIn(row[1]), Write(values), run_time=1.1)
        self.cue("This is king")
        self.play(
            LaggedStart(*[FadeIn(c, shift=UP * 0.12) for c in grid.cols], lag_ratio=0.07),
            run_time=self.span("of them", floor=1.4),
        )
        self.play(FadeIn(count, shift=RIGHT * 0.15), FadeIn(key), run_time=0.5)
        self.hold(ambient=lambda rt: [LaggedStart(*[Throb(c, rt * 0.5, amp=0.1) for c in grid.cols], lag_ratio=0.04)])

        # ---- 1.3 numbers are coordinates ----------------------------------------------- #
        space.lx, space.ly, space.lz = home
        space.zoom = 2.2
        space.lum[king_id] = 2.2
        space.lag[king_id] = -3.0  # it is already at home when the others start to drift
        space.tint[king_id] = rgb(STEP_C)
        burst = Burst(space, home, length=0.6)
        name = Tag("king", lambda: space.at(king_id), side="u", gap=0.22, fs=30, color=STEP_C, weight="BOLD")
        self.add(space, burst, name)

        self.voice(
            "Read them as coordinates, and the word becomes a point, in a space with three "
            "hundred directions. A drawing can only keep three."
        )
        self.play(FadeOut(VGroup(king, row[1], values, count, key)), run_time=0.4)
        self.play(
            grid.animate(rate_func=rate_functions.ease_in_cubic).scale(0.012).move_to(space.at(king_id)).set_opacity(0.6),
            run_time=self.span("becomes a point", floor=1.0, cap=1.6),
        )
        self.remove(grid)
        self.play(ArrTween(space, "on", 1.0, idx=[king_id], run_time=0.35), show(name, rt=0.4))
        self.cue("in a space")
        self.play(
            Tween(burst, grow=1.0, run_time=1.5),
            Tween(space, yaw=-0.05, run_time=self.span("A drawing", floor=2.0), rate_func=rate_functions.ease_in_out_sine),
        )
        self.cue("A drawing")
        self.play(
            Tween(burst, keep=0.0, run_time=1.3),
            Tween(space, yaw=0.12, run_time=1.6, rate_func=rate_functions.ease_in_out_sine),
        )
        self.hold(ambient=lambda rt: [Sonar(lambda: space.at(king_id), STEP_C, rt, r1=0.8)])

        # ---- 1.4 every word, placed by what it is read with ---------------------------- #
        dial = Dial()
        label = line_txt("words of text read", fs=20, color=MUTED)
        label.shift([6.55 - label.get_right()[0], 3.32 - label.get_center()[1], 0])
        read = readout(
            dial,
            lambda v: f"{v:,.0f}",
            lambda m: m.shift([6.55 - m.get_right()[0], 2.88 - m.get_center()[1], 0]),
            fs=27, font=MONO,
        )  # fmt: skip
        self.add(read)
        others = np.array([i for i in range(space.num) if i != king_id])
        space.form = 0.0

        self.voice(
            "Do it for every word. Nobody tells the model where they belong: it reads six "
            "billion words of text, and words that keep the same company drift to the same place."
        )
        self.play(
            Tween(burst, alpha=0.0, run_time=0.8),
            hide(name, rt=0.5),
            ArrTween(space, "lum", 1.0, idx=[king_id], run_time=1.2),
            ArrTween(space, "tint", C_STAR, idx=[king_id], run_time=1.2),
            ArrTween(space, "on", 1.0, idx=others, lag=0.85, run_time=self.span("it reads", floor=2.4)),
            Tween(space, zoom=1.0, lx=0.0, ly=0.0, lz=0.0, run_time=2.2),
        )
        self.remove(burst, name)
        self.cue("it reads")
        self.play(FadeIn(label), Tween(dial, alpha=1.0, run_time=0.4))
        self.play(
            Tween(space, form=1.0, yaw=0.95, run_time=self.span(floor=5.0), rate_func=rate_functions.ease_in_out_sine),
            Tween(dial, value=float(D.GLOVE["tokens"]), run_time=self.span(floor=5.0), rate_func=rate_functions.ease_out_sine),
        )
        self.hold()

        # ---- 1.5 a map ------------------------------------------------------------------ #
        fams = [
            ("animals", FAM_A, ("dog", "tiger", "whale")),
            ("countries", FAM_B, ("france", "japan", "brazil")),
            ("music", FAM_C, ("piano", "guitar", "violin")),
        ]
        sx, sy, _, _ = space.project(space.spots())
        heart = {}
        for fam, _, _ in fams:  # the middle of each family: the member closest to all the others
            ids = D.family_ids(fam)
            d = np.hypot(sx[ids][:, None] - sx[ids][None], sy[ids][:, None] - sy[ids][None])
            heart[fam] = np.array([sx[ids[d.sum(1).argmin()]], sy[ids[d.sum(1).argmin()]], 0.0])
        # a family's words stand beside the map, on the side its points are on
        ys = {"l": [], "r": []}
        notes = {}
        for fam, hue, words in sorted(fams, key=lambda f: -heart[f[0]][1]):
            assert all(D.FAMILY[D.WORD_ID[x]] == fam for x in words)
            side = "l" if heart[fam][0] < space.cx else "r"
            y = float(np.clip(heart[fam][1], -1.9, 1.7))
            if ys[side]:
                y = min(y, ys[side][-1] - 1.55)
            ys[side].append(y)
            lines = VGroup(*[line_txt(x, fs=25, color=INK, weight="MEDIUM") for x in words])
            lines.arrange(DOWN, buff=0.0, aligned_edge=LEFT if side == "r" else RIGHT)
            bar = Line(lines.get_corner(UL), lines.get_corner(DL)).set_stroke(hue, width=6)
            bar.shift((LEFT if side == "r" else RIGHT) * 0.16)
            if side == "l":
                bar.move_to([lines.get_right()[0] + 0.16, lines.get_center()[1], 0])
            block = VGroup(bar, lines)
            x = space.cx + (4.75 if side == "r" else -4.75)
            block.move_to([x, y, 0])
            start = bar.get_center() + (LEFT if side == "r" else RIGHT) * 0.14
            lead = Line(start, heart[fam] + (start - heart[fam]) / np.linalg.norm(start - heart[fam]) * 0.3)
            lead.set_stroke(hue, width=2.2, opacity=0.8)
            notes[fam] = VGroup(lead, block)

        def light(fam, hue, _words):
            ids = D.family_ids(fam)
            return [
                ArrTween(space, "tint", rgb(hue), idx=ids, lag=0.5, run_time=0.75),
                ArrTween(space, "lum", 1.6, idx=ids, lag=0.5, run_time=0.75),
                ArrTween(space, "big", 1.3, idx=ids, lag=0.5, run_time=0.75),
                Create(notes[fam][0], run_time=0.5),
                FadeIn(notes[fam][1], run_time=0.6),
            ]

        self.voice(
            "And a map appears. Animals here, countries there, music over there. And right "
            "around king: queen, prince, monarch, throne. Close in space means close in meaning."
        )
        self.play(FadeOut(label), Tween(dial, alpha=0.0, run_time=0.4), ArrTween(space, "lum", 0.62, run_time=0.8))
        self.remove(read)
        self.cue("Animals here")
        self.play(*light(*fams[0]))
        self.cue("countries there")
        self.play(*light(*fams[1]))
        self.cue("music over")
        self.play(*light(*fams[2]))
        self.cue("And right around king")
        near = [D.WORD_ID[word] for word, _ in D.KING_NEAR]
        group = space.home[[king_id, *near]]
        middle = group.mean(0)
        gx, gy, _, _ = space.project(group)
        zoom = float(np.clip(1.75 / max(np.hypot(gx - gx.mean(), gy - gy.mean())), 4.0, 12.0))
        self.play(
            FadeOut(VGroup(*notes.values())),
            ArrTween(space, "tint", C_STAR, run_time=0.8),
            ArrTween(space, "big", 1.0, run_time=0.8),
            ArrTween(space, "lum", 0.5, run_time=0.8),
            Tween(space, zoom=zoom, **space.look_at(middle), run_time=1.5, rate_func=rate_functions.ease_in_out_sine),
        )
        here = space.at(king_id)

        def side_of(i):  # a neighbour's name hangs on the side away from king
            d = space.at(i) - here
            return ("r" if d[0] >= 0 else "l") if abs(d[0]) > 0.6 * abs(d[1]) else ("u" if d[1] >= 0 else "d")

        king_tag = Tag("king", lambda: space.at(king_id), side="u", gap=0.24, fs=30, color=STEP_C, weight="BOLD")
        near_tags = [Tag(D.WORDS[i], lambda i=i: space.at(i), side=side_of(i), gap=0.2, fs=25) for i in near]
        links = [
            Link(lambda: space.at(king_id), lambda i=i: space.at(i), color=STEP_C, sw=2.4, gaps=(0.2, 0.16))
            for i in near
        ]
        for ln in links:
            ln.grow, ln.alpha = 0.0, 0.8
        self.add(*links, king_tag, *near_tags)
        self.play(
            ArrTween(space, "lum", 2.2, idx=[king_id], run_time=0.5),
            ArrTween(space, "tint", rgb(STEP_C), idx=[king_id], run_time=0.5),
            show(king_tag, rt=0.4),
        )

        def reveal(word, rt=0.35):
            i = D.WORD_ID[word]
            j = near.index(i)
            return [
                Tween(links[j], grow=1.0, run_time=rt),
                ArrTween(space, "lum", 1.7, idx=[i], run_time=rt),
                show(near_tags[j], rt=rt),
            ]

        for word in ("queen", "prince", "monarch", "throne"):
            self.cue(word)
            self.play(*reveal(word))
            if word == "monarch":  # kingdom, the fourth nearest, is shown though it is not said
                self.play(*reveal("kingdom", rt=0.3))
        self.cue("Close in space")
        self.play(self.keep("Close in space means close in meaning."), Pulse(space, near, 0.9, amp=0.9))

        def closeness(rt):  # the king's light reaches its neighbours, again and again
            lines = [Line(space.at(king_id), space.at(i)) for i in near]
            return [flow(ln, STEP_C, n=max(2, int(rt / 0.8)), run_time=rt, r=0.05) for ln in lines]

        self.settle(ambient=closeness)
        self.wipe()


    # ====================================================================== #
    # 2 · A direction is an idea
    # ====================================================================== #
    def scene_direction(self):
        w = self.open_world()
        space = Space(w, D.XYZ, at=MAP_AT, unit=MAP_UNIT)
        space.yaw, space.pitch = 0.95, 0.22
        wid = D.WORD_ID

        # the flat sheet on the left, the map (small) and a panel on the right
        BOX = (-6.55, -2.72, -0.05, 2.5)
        MINI = {"cx": 3.45, "cy": 1.15, "unit": 1.1, "wx0": 1.3, "wy0": -0.6, "wx1": 5.6, "wy1": 3.25}
        board = RoundedRectangle(
            width=BOX[2] - BOX[0], height=BOX[3] - BOX[1], corner_radius=0.2,
            stroke_color=FAINT, stroke_width=2, fill_color=SHEET, fill_opacity=0.94,
        ).move_to([(BOX[0] + BOX[2]) / 2, (BOX[1] + BOX[3]) / 2, 0]).set_z_index(2)  # fmt: skip
        extra = [("prince", "princess"), ("uncle", "aunt"), ("actor", "actress")]
        assert all(p in D.G_PAIRS for p in extra)
        shown = ["man", "woman", "king", "queen", *[x for p in extra for x in p]]
        sheet = Sheet(
            [D.G_POINTS[x] for x in shown] + [D.G_LANDING],
            (BOX[0] + 1.5, BOX[1] + 0.5, BOX[2] - 1.65, BOX[3] - 0.5),
        )
        rules = VGroup()
        for gx in np.arange(-3, 4):
            x = sheet.p([gx, 0])[0]
            if BOX[0] + 0.3 < x < BOX[2] - 0.3:
                rules.add(Line([x, BOX[1] + 0.25, 0], [x, BOX[3] - 0.25, 0]))
        for gy in np.arange(-4, 5):
            y = sheet.p([0, gy])[1]
            if BOX[1] + 0.25 < y < BOX[3] - 0.25:
                rules.add(Line([BOX[0] + 0.3, y, 0], [BOX[2] - 0.3, y, 0]))
        rules.set_stroke(FAINT, width=1.2, opacity=0.4).set_z_index(2.1)

        def spot(word):
            return sheet.p(D.G_POINTS[word])

        def side(word):
            return "l" if D.G_POINTS[word][0] < 0 else "r"

        dots = {x: word_dot(x, spot(x), side(x), fs=25).set_z_index(5) for x in shown}
        assert all(BOX[0] + 0.2 < d.get_left()[0] and d.get_right()[0] < BOX[2] - 0.2 for d in dots.values())

        def step(a, b, **kw):
            return step_arrow(spot(a), spot(b), **kw).set_z_index(4)

        a_mw, a_kq = step("man", "woman"), step("king", "queen")
        steps = {p: step(*p) for p in extra}

        # the same steps, moved to one starting point: an arrow is the same wherever it starts
        hub = np.array([1.25, -1.72, 0.0])

        def from_hub(a, b):
            d = spot(b) - spot(a)
            a = arr(hub, hub + d, color=STEP_C, sw=3.4, buff=0.0, tip=0.17).set_z_index(4)
            return a.set_stroke(opacity=0.85).set_fill(opacity=0.85)

        fan = {p: from_hub(*p) for p in [("man", "woman"), ("king", "queen"), *extra]}
        hub_dot = Dot(hub, radius=0.07, color=STEP_C).set_z_index(5)
        gender = txt("gender", fs=36, color=STEP_C, weight="BOLD")
        gender.next_to(VGroup(*fan.values()), UP, buff=0.22, aligned_edge=LEFT).shift(RIGHT * 0.3)
        assert VGroup(*fan.values()).get_right()[0] < 6.6

        # ---- 2.1 four words, laid flat --------------------------------------------------- #
        four = ["man", "woman", "king", "queen"]
        self.add(space)
        space.alpha = 0.0
        self.voice("Pull four words out of the map, and lay them flat: man, woman, king, queen.")
        self.play(
            *self.chapter("2 · A direction is an idea", STEP_C, DIRECTION_NOTE),
            Tween(space, alpha=1.0, run_time=0.9),
        )
        for x in four:
            dots[x].dot.move_to(space.at(wid[x]))
        self.cue("four words")
        self.play(
            ArrTween(space, "lum", 0.55, run_time=0.6),
            LaggedStart(*[FadeIn(dots[x].dot, scale=2.2) for x in four], lag_ratio=0.2, run_time=0.8),
        )
        self.cue("and lay them flat")
        self.play(
            Tween(space, run_time=1.5, **MINI),
            ArrTween(space, "big", 0.62, run_time=1.5),
            ArrTween(space, "lum", 1.3, idx=[wid[x] for x in four], run_time=1.5),
            FadeIn(board, run_time=1.0),
            FadeIn(rules, run_time=1.4),
            *[dots[x].dot.animate(run_time=1.5, path_arc=-0.5).move_to(spot(x)) for x in four],
        )
        for x in four:
            self.cue(x if x != "man" else "man,")
            self.play(FadeIn(dots[x].label, shift=(RIGHT if side(x) == "r" else LEFT) * 0.1), run_time=0.3)
        self.hold(ambient=lambda rt: [LaggedStart(*[Sonar(spot(x), STAR, rt * 0.7, r1=0.45) for x in four], lag_ratio=0.3)])

        # ---- 2.2 two steps, one direction ------------------------------------------------- #
        self.voice("The step from man to woman and the step from king to queen point the same way.")
        self.cue("man to woman", ambient=lambda rt: [Sonar(spot("man"), STEP_C, rt, r1=0.45)])
        self.play(GrowArrow(a_mw), run_time=0.8)
        self.cue("king to queen", ambient=lambda rt: [flow(Line(spot("man"), spot("woman")), STEP_C, n=3, run_time=rt)])
        self.play(GrowArrow(a_kq), run_time=0.8)
        self.cue("point the same way")
        self.play(
            FadeIn(hub_dot, scale=0.5),
            TransformFromCopy(a_mw, fan[("man", "woman")], path_arc=-0.4),
            TransformFromCopy(a_kq, fan[("king", "queen")], path_arc=-0.4),
            run_time=1.2,
        )
        along = [Line(spot(a), spot(b)) for a, b in (("man", "woman"), ("king", "queen"))]
        self.hold(ambient=lambda rt: [flow(ln, STEP_C, n=3, run_time=rt) for ln in along])

        # ---- 2.3 the same step, again and again ------------------------------------------- #
        self.voice(
            "So do prince to princess, uncle to aunt, actor to actress. That direction no longer "
            "belongs to a word. It carries an idea: gender."
        )
        for a, b in extra:
            for x in (a, b):
                dots[x].dot.move_to(space.at(wid[x]))
            self.cue(f"{a} to")
            self.add(dots[a].dot, dots[b].dot)  # they leave the map from where their words are
            self.play(
                ArrTween(space, "lum", 1.3, idx=[wid[a], wid[b]], run_time=0.5),
                *[dots[x].dot.animate(run_time=0.6, path_arc=-0.5).move_to(spot(x)) for x in (a, b)],
                *[Succession(Wait(0.5), FadeIn(dots[x].label, run_time=0.25)) for x in (a, b)],
                Succession(Wait(0.55), GrowArrow(steps[(a, b)], run_time=0.35)),
            )
            self.play(TransformFromCopy(steps[(a, b)], fan[(a, b)], path_arc=-0.4), run_time=0.4)
        self.cue("That direction")
        bundle = VGroup(*fan.values())
        self.play(*[a.animate.set_stroke(opacity=0.45).set_fill(opacity=0.45) for a in (a_mw, a_kq, *steps.values())], run_time=0.5)
        self.cue("gender", ambient=lambda rt: [flow(Line(hub, hub + RIGHT * 2.2), STEP_C, n=4, run_time=rt)])
        self.play(FadeIn(gender, shift=UP * 0.12), run_time=0.5)
        self.hold(ambient=lambda rt: [flow(Line(hub, hub + RIGHT * 2.2), STEP_C, n=4, run_time=rt)])

        # ---- 2.4 arithmetic with meaning --------------------------------------------------- #
        land = sheet.p(D.G_LANDING)
        a_step = step_arrow(spot("king"), land, buff=0.13).set_z_index(4)
        here = Circle(radius=0.2, color=STEP_C, stroke_width=4).move_to(spot("king")).set_z_index(5)
        empty = DashedVMobject(Circle(radius=0.17, color=STEP_C, stroke_width=3.5), num_dashes=10).move_to(land).set_z_index(5)
        reach = DashedLine(land + RIGHT * 0.2, spot("queen") + LEFT * 0.16, dash_length=0.07).set_stroke(HIT_C, width=3).set_z_index(4)
        parts = [
            line_txt("king", fs=31, color=INK, weight="BOLD"),
            line_txt("− man", fs=31, color=STEP_C, weight="BOLD"),
            line_txt("+ woman", fs=31, color=STEP_C, weight="BOLD"),
            line_txt("≈", fs=31, color=MUTED, weight="BOLD"),
            line_txt("queen", fs=31, color=HIT_C, weight="BOLD"),
        ]
        formula = VGroup(*parts).arrange(RIGHT, buff=0.2)
        x0 = min(0.75, config.frame_x_radius - SAFE - formula.width)  # the column starts where "≈ queen" still ends inside
        formula.shift([x0 - formula.get_left()[0], -0.98 - formula.get_center()[1], 0])
        top = D.G_NEAREST[0][1]
        rows = VGroup()
        for k, (word, c) in enumerate(D.G_NEAREST):
            y = -1.5 - 0.36 * k
            name = put(line_txt(word, fs=22, color=INK if k else HIT_C, weight="BOLD" if k == 0 else "NORMAL"), x0, y)
            bar = RoundedRectangle(width=2.5 * c / top, height=0.2, corner_radius=0.06, stroke_width=0)
            bar.set_fill(HIT_C if k == 0 else MUTED, 0.95 if k == 0 else 0.55)
            put(bar, x0 + 1.5, y)
            val = put(line_txt(num(c), fs=20, color=MUTED, font=MONO), bar.get_right()[0] + 0.16, y)
            rows.add(VGroup(name, bar, val))
        legend = line_txt("of 400,000 words; king, man, woman set aside", fs=18, color=MUTED)
        put(legend, x0, -1.5 - 0.36 * len(rows) - 0.02)
        assert D.GLOVE["vocab"] == 400_000
        assert legend.body.get_bottom()[1] > -3.15 and legend.get_right()[0] < 6.6, (legend.get_bottom(), legend.get_right())
        rest = VGroup(*[m for p in extra for m in (dots[p[0]], dots[p[1]], steps[p])])

        self.voice(
            "Which means you can calculate with meaning. King, minus man, plus woman: start at "
            "king, and take that step. You land on an empty spot, and the nearest word, besides "
            "the three you used, is queen."
        )
        self.play(
            FadeOut(VGroup(bundle, hub_dot, gender), run_time=0.5),
            rest.animate(run_time=0.6).set_opacity(0.22),
            FadeOut(a_kq, run_time=0.6),
            a_mw.animate(run_time=0.6).set_stroke(opacity=1).set_fill(opacity=1),
        )
        self.cue("King, minus", ambient=lambda rt: [flow(Line(spot("man"), spot("woman")), STEP_C, n=3, run_time=rt)])
        self.play(FadeIn(parts[0], shift=UP * 0.1), Create(here), run_time=0.4)
        self.cue("minus man")
        self.play(FadeIn(parts[1], shift=UP * 0.1), run_time=0.35)
        self.cue("plus woman")
        self.play(FadeIn(parts[2], shift=UP * 0.1), run_time=0.35)
        self.cue("take that step", ambient=lambda rt: [Sonar(spot("king"), STEP_C, rt, r1=0.55, r0=0.2)])
        self.play(TransformFromCopy(a_mw, a_step, path_arc=-0.25), run_time=1.1)
        self.cue("You land")
        self.play(Create(empty), FadeOut(here), run_time=0.5)
        self.cue("the nearest word", ambient=lambda rt: [Sonar(land, STEP_C, rt, r1=0.6, r0=0.17)])
        self.play(
            Create(reach),
            LaggedStart(*[FadeIn(r, shift=RIGHT * 0.12) for r in rows], lag_ratio=0.25),
            FadeIn(legend),
            run_time=1.2,
        )
        self.cue("is queen", ambient=lambda rt: [Sonar(land, STEP_C, rt, r1=0.6, r0=0.17)])
        self.play(
            FadeIn(VGroup(parts[3], parts[4]), shift=LEFT * 0.1),
            dots["queen"].label.animate.set_color(HIT_C),
            Flash(spot("queen"), color=HIT_C, flash_radius=0.3, line_length=0.14),
            run_time=0.6,
        )
        self.hold(ambient=lambda rt: [Sonar(spot("queen"), HIT_C, rt, r1=0.55), flow(Line(spot("king"), land), STEP_C, n=3, run_time=rt)])

        # ---- 2.5 another direction: country -> capital ------------------------------------ #
        trials = sorted(D.C_TRIALS, key=lambda t: -D.C_POINTS[t["country"]][1])
        cap_sheet = Sheet(
            list(D.C_POINTS.values()) + [t["landing"] for t in trials],
            (BOX[0] + 1.25, BOX[1] + 0.35, BOX[2] - 1.25, BOX[3] - 0.8),
        )

        def cpos(word):
            return cap_sheet.p(D.C_POINTS[word])

        countries = ["france", *[t["country"] for t in trials]]
        cities = [x for x in D.C_POINTS if x not in countries]
        marks = {x: star(STAR, r=0.045).set_z_index(5) for x in D.C_POINTS}
        for x, m in marks.items():
            m.move_to(space.at(wid[x]))
        heads = VGroup(
            txt("countries", fs=22, color=MUTED, weight="MEDIUM").move_to([np.mean([cpos(x)[0] for x in countries]), BOX[3] - 0.38, 0]),
            txt("cities", fs=22, color=MUTED, weight="MEDIUM").move_to([np.mean([cpos(x)[0] for x in cities]), BOX[3] - 0.38, 0]),
        ).set_z_index(5)
        fr = txt("france", fs=23, color=STEP_C, weight="BOLD").next_to(cpos("france"), LEFT, buff=0.16).set_z_index(6)
        pa = txt("paris", fs=23, color=STEP_C, weight="BOLD").next_to(cpos("paris"), RIGHT, buff=0.16).set_z_index(6)
        assert fr.get_left()[0] > BOX[0] + 0.15 and pa.get_right()[0] < BOX[2] - 0.15
        a_fp = arr(cpos("france"), cpos("paris"), color=STEP_C, sw=5.5, buff=0.1, tip=0.2).set_z_index(4.5)
        shots = []
        for t in trials:
            hue = STEP_C if t["hit"] else ASK_C
            shots.append(arr(cpos(t["country"]), cap_sheet.p(t["landing"]), color=hue, sw=1.8, buff=0.07, tip=0.09).set_z_index(4))
        found = [marks[t["found"]] for t in trials if t["found"] in marks]

        tally = Dial()
        big = readout(tally, lambda v: f"{v:.0f}", lambda m: m.shift([1.9 - m.get_right()[0], -1.12 - m.get_center()[1], 0]),
                      fs=56, color=STEP_C, font=MONO, weight="BOLD")  # fmt: skip
        of = put(line_txt(f"of {len(trials)} countries:", fs=24, color=INK), 2.1, -1.02)
        what = put(line_txt("the step lands on the capital", fs=20, color=MUTED), 2.1, -1.38)
        miss_rows = VGroup()
        for k, c in enumerate(("australia", "canada", "turkey")):
            y = -2.0 - 0.38 * k
            capital = next(t["capital"] for t in trials if t["country"] == c)
            row = VGroup(
                put(line_txt(c, fs=22, color=INK), 0.75, y),
                put(line_txt("lands on", fs=19, color=MUTED), 2.3, y),
                put(line_txt(D.C_MISSES[c], fs=22, color=ASK_C, weight="BOLD"), 3.45, y),
                put(line_txt(f"not {capital}", fs=19, color=MUTED), 4.8, y),
            )
            miss_rows.add(row)
        assert miss_rows.get_right()[0] < 6.6 and miss_rows.get_bottom()[1] > -3.0
        gender_view = VGroup(*dots.values(), a_mw, a_step, *steps.values(), empty, reach, formula, rows, legend)

        self.voice(
            "Other directions carry other ideas. Take the step from France to Paris, and start it "
            "from forty-three other countries: it lands on the capital thirty-five times. And when "
            "it misses, it usually finds the biggest city instead: Sydney, Toronto, Istanbul. "
            "A direction in space is a relation between meanings."
        )
        assert len(trials) == 43 and D.C_HITS == 35
        self.play(
            FadeOut(gender_view, run_time=0.5),
            ArrTween(space, "lum", 0.55, run_time=0.6),
        )
        self.play(
            ArrTween(space, "lum", 1.25, idx=[wid[x] for x in D.C_POINTS], lag=0.5, run_time=1.2),
            LaggedStart(*[FadeIn(m, run_time=0.1) for m in marks.values()], lag_ratio=0.01, run_time=0.5),
            LaggedStart(
                *[m.animate(path_arc=-0.5, run_time=0.8).move_to(cpos(x)) for x, m in marks.items()],
                lag_ratio=0.012,
            ),
            FadeIn(heads, run_time=1.4),
        )
        self.cue("from France to Paris")
        self.play(GrowArrow(a_fp), FadeIn(fr), FadeIn(pa), run_time=0.8)
        self.cue("and start it")
        self.add(big)
        self.play(Tween(tally, alpha=1.0, run_time=0.3), FadeIn(of), FadeIn(what))
        self.play(
            LaggedStart(*[GrowArrow(sh, run_time=0.45) for sh in shots], lag_ratio=0.5 / len(shots) * 4),
            Tween(tally, value=float(D.C_HITS), run_time=self.span("And when", floor=3.0), rate_func=linear),
            run_time=self.span("And when", floor=3.0),
        )
        missed = [Line(cpos(c), cap_sheet.p(next(t["landing"] for t in trials if t["country"] == c))) for c in ("australia", "canada", "turkey")]
        self.cue("And when it misses", ambient=lambda rt: [flow(Line(cpos("france"), cpos("paris")), STEP_C, n=4, run_time=rt)])
        self.play(
            *[sh.animate.set_stroke(opacity=0.25).set_fill(opacity=0.25) for sh, t in zip(shots, trials, strict=True) if t["hit"]],
            *[m[2].animate.set_fill(ASK_C).scale(1.5) for m in found if m in [marks[c] for c in D.BIGGEST.values()]],
            a_fp.animate.set_stroke(opacity=0.35).set_fill(opacity=0.35),
            run_time=0.7,
        )
        for k, city in enumerate(("Sydney", "Toronto", "Istanbul")):
            self.cue(city, ambient=lambda rt: [flow(ln, ASK_C, n=max(2, int(rt / 0.8)), run_time=rt, r=0.05) for ln in missed])
            self.play(FadeIn(miss_rows[k], shift=RIGHT * 0.12), Flash(marks[city.lower()].get_center(), color=ASK_C, flash_radius=0.22, line_length=0.1), run_time=0.45)
        def steps_again(rt):
            return [
                flow(Line(cpos("france"), cpos("paris")), STEP_C, n=max(3, int(rt / 0.7)), run_time=rt),
                *[flow(ln, ASK_C, n=max(2, int(rt / 0.9)), run_time=rt, r=0.05) for ln in missed],
            ]

        self.cue("A direction in space", ambient=steps_again)
        self.play(self.keep("A direction in space is a relation between meanings."), *steps_again(0.8))
        self.settle(ambient=steps_again)
        self.wipe()


    # ====================================================================== #
    # 3 · Search by meaning  /  4 · One map, many machines
    # ====================================================================== #
    COL_X, COL_W = -6.55, 6.2  # the left column: the question, the answers
    RADAR_R = 2.25  # frame units at similarity 0

    def search_stage(self, w):
        """Everything scenes 3 and 4 share: the map of the pages (the question is its
        last point), the radar's rings, the search bar and the three answers."""
        from types import SimpleNamespace

        st = SimpleNamespace()
        st.q = len(D.TITLES)  # the question's index on the map
        space = Space(w, np.vstack([D.P_XYZ, D.Q_XYZ]), at=(3.05, -0.1), unit=1.72, dot=0.05, reach=1.45)
        space.yaw, space.pitch = 0.4, 0.2
        space.wx0 = 0.1
        space.tint[st.q] = rgb(ASK_C)
        space.lum[st.q], space.big[st.q] = 2.1, 1.3
        st.space = space
        st.centre = np.array([space.cx, space.cy, 0.0])
        st.sims = np.append(D.SIM, 1.0)
        st.top = D.ORDER[:3]
        assert st.top[0] == D.BEST and st.top[1] == D.DECOY

        rings = VGroup()
        for sim in (0.5, 0.25, 0.0):
            r = self.RADAR_R * (1 - sim)
            ring = Circle(radius=r, color=MUTED, stroke_width=1.6, fill_opacity=0).set_stroke(opacity=0.55).move_to(st.centre)
            tag = plate(mono(f"{sim:.2f}", fs=17, color=MUTED), pad_x=0.09, pad_y=0.06, op=1.0)
            tag.move_to(st.centre + DOWN * r)  # moved by scale_spots() once the radar is known
            rings.add(VGroup(ring.set_z_index(0.8), tag.set_z_index(3)))
        st.rings = rings
        st.scale_name = txt("similarity to the centre", fs=17, color=MUTED).move_to(st.centre + DOWN * (self.RADAR_R + 0.56))
        assert st.scale_name.get_bottom()[1] > -3.05

        x_mid = self.COL_X + self.COL_W / 2
        st.bar = search_bar(D.QUESTION, w=self.COL_W).move_to([x_mid, 2.13, 0])
        st.rows = [
            result_row(k + 1, D.TITLES[i], float(D.SIM[i]), w=self.COL_W, top=(k == 0), unit=2.8).move_to([x_mid, 0.88 - 1.2 * k, 0])
            for k, i in enumerate(st.top)
        ]
        assert all(r.title.get_right()[0] < r.box.get_right()[0] - 0.15 for r in st.rows)
        shared = set(D.SHARED[D.DECOY])
        st.marks_q = word_marks(st.bar.words, D.QUESTION, shared, ASK_C)
        st.marks_2 = word_marks(st.rows[1].title, D.TITLES[D.DECOY], shared, ASK_C)
        assert len(st.marks_q) == len(st.marks_2) == 3
        st.chip_1 = chip_at("0 words in common", HIT_C, st.rows[0].slot())
        st.chip_2 = chip_at("3 words in common", ASK_C, st.rows[1].slot())
        assert all(c.get_left()[0] > r.value.get_right()[0] + 0.2 for c, r in ((st.chip_1, st.rows[0]), (st.chip_2, st.rows[1])))

        def dim_radar(op):  # the rings are outlines: fade the stroke, never the fill
            return [
                *[ring.animate.set_stroke(opacity=0.55 * op) for ring, _ in st.rings],
                *[tag.animate.set_opacity(op) for _, tag in st.rings],
                st.scale_name.animate.set_opacity(op),
            ]

        st.dim_radar = dim_radar

        def scale_spots(ids):
            """Where the ring values go: on the ray that is farthest from the points
            ``ids`` and from the name that hangs above the centre."""
            v = (space.alt[list(ids)] - space.alt[st.hub]) @ space.turn().T
            busy = [*np.degrees(np.arctan2(v[:, 1], v[:, 0])), 50.0, 90.0, 130.0, -90.0]
            # The values sit one ring apart along the ray: on a ray too flat, each one
            # runs into the next ("0.00" over "0.25"). Keep the rays where they clear.
            step = min(abs(a.width - b.width) / 2 for (a, _), (b, _) in zip(st.rings, st.rings[1:]))
            tw = max(tag.width for _, tag in st.rings) + 0.05
            th = max(tag.height for _, tag in st.rings) + 0.05
            rays = [
                c for c in np.arange(-165, 181, 15)
                if step * abs(np.cos(np.radians(c))) >= tw or step * abs(np.sin(np.radians(c))) >= th
            ]  # fmt: skip
            best = max(rays, key=lambda c: min(abs((c - b + 180) % 360 - 180) for b in busy))
            u = np.array([np.cos(np.radians(best)), np.sin(np.radians(best)), 0.0])
            return [st.centre + u * ring.width / 2 for ring, _ in st.rings]

        st.scale_spots = scale_spots
        st.hub = st.q
        for m in (st.marks_q, st.marks_2):
            m.set_z_index(3)
        for m in (st.bar, *st.rows, st.chip_1, st.chip_2):
            m.set_z_index(4)
        st.bar.box.set_z_index(2)
        for r in st.rows:
            r.box.set_z_index(2)

        def side_of(i):  # a rank hangs on the outer side of its point
            d = space.alt[i] - space.alt[st.q]
            v = space.turn() @ d
            return ("r" if v[0] >= 0 else "l") if abs(v[0]) > abs(v[1]) else ("u" if v[1] >= 0 else "d")

        st.side_of = side_of
        return st

    def to_radar(self, st, centre_id, sims):
        """Give every point its place on the radar around point ``centre_id`` (the map
        keeps its current places as the start of the move)."""
        space = st.space
        space.home = space.spots().copy()
        space.move[:] = 0.0
        space.alt = radar_spots(space, space.home[centre_id], sims, self.RADAR_R)
        return space.home[centre_id]

    def scene_search(self):
        w = self.open_world()
        st = self.search_stage(w)
        space = st.space
        space.on[:] = 0.0
        x_mid = self.COL_X + self.COL_W / 2

        # ---- 3.1 a page becomes a point --------------------------------------------------- #
        samples = list(D.SAMPLES)
        cards = [page_card(t, w=self.COL_W, h=1.2, fs=23).move_to([x_mid, 1.25 - 1.5 * k, 0]) for k, t in enumerate(samples)]
        strips = [
            vec_grid(D.SAMPLES[t], cols=48, cell=0.1, gap=0.026, radius=0.015).move_to(c)
            for t, c in zip(samples, cards, strict=True)
        ]
        ids = [D.TITLES.index(t) for t in samples]
        count = line_txt("384 numbers", fs=22, color=STEP_C, weight="BOLD")
        count.next_to(strips[0], UP, buff=0.12, aligned_edge=LEFT)
        total = txt("120 pages", fs=22, color=MUTED, weight="MEDIUM").move_to(st.centre + UP * 2.72)
        self.add(space)

        self.voice(
            "Sentences work the same way. An embedding model reads a sentence or a page, and "
            "returns one point. Here are the hundred and twenty pages of a company handbook."
        )
        self.play(
            *self.chapter("3 · Search by meaning", HIT_C, SEARCH_NOTE),
            LaggedStart(*[FadeIn(c, shift=RIGHT * 0.2) for c in cards], lag_ratio=0.25),
            run_time=1.2,
        )
        self.cue("An embedding model", ambient=lambda rt: [LaggedStart(*[Throb(c.title, rt * 0.7, amp=0.04) for c in cards], lag_ratio=0.3)])
        for k in range(3):
            self.play(
                FadeOut(cards[k], run_time=0.25),
                Succession(Wait(0.2), FadeIn(strips[k], run_time=0.4)),
                *([Succession(Wait(0.35), FadeIn(count, run_time=0.3))] if k == 0 else []),
            )
            if k == 0:
                self.cue(
                    "returns one point",
                    ambient=lambda rt: [LaggedStart(*[Throb(c, rt * 0.45, amp=0.3) for c in strips[0].cols], lag_ratio=0.03)],
                )
            self.play(
                strips[k].animate(rate_func=rate_functions.ease_in_cubic).scale(0.02).move_to(space.at(ids[k])).set_opacity(0.5),
                *([FadeOut(count, run_time=0.3)] if k == 0 else []),
                run_time=0.75 if k == 0 else 0.6,
            )
            self.remove(strips[k])
            self.play(ArrTween(space, "on", 1.0, idx=[ids[k]], run_time=0.25))
        self.cue("Here are")
        rest = np.array([i for i in range(len(D.TITLES)) if i not in ids])
        self.play(
            ArrTween(space, "on", 1.0, idx=rest, lag=0.8, run_time=self.span("of a company", floor=1.8)),
            FadeIn(total, run_time=0.8),
        )
        self.hold(ambient=lambda rt: [Pulse(space, np.arange(st.q), rt, amp=0.8, lag=0.9)])

        # ---- 3.2 a question is a text too ------------------------------------------------- #
        letters = list(st.bar.words.body)
        strip_q = vec_grid(D.Q_VEC, cols=48, cell=0.1, gap=0.026, radius=0.015).move_to([x_mid, 0.95, 0])
        asked = Tag("the question", lambda: space.at(st.q), side="u", gap=0.2, fs=21, color=ASK_C, weight="BOLD", back=0.94)  # spokes pass behind it
        self.add(asked)
        for g in letters:
            g.set_opacity(0)

        self.voice("A question is a text too. Embed it the same way, and it lands among the pages.")
        self.play(FadeIn(VGroup(st.bar.box, st.bar[1]), shift=DOWN * 0.15), run_time=0.5)
        self.play(LaggedStart(*[g.animate.set_opacity(1) for g in letters], lag_ratio=0.9 / len(letters)), run_time=1.2)
        self.cue("Embed it")
        self.play(FadeIn(strip_q, shift=DOWN * 0.25), run_time=0.5)
        self.cue("and it lands")
        self.play(
            strip_q.animate(rate_func=rate_functions.ease_in_cubic).scale(0.02).move_to(space.at(st.q)).set_opacity(0.5),
            run_time=0.9,
        )
        self.remove(strip_q)
        self.play(
            ArrTween(space, "on", 1.0, idx=[st.q], run_time=0.3),
            Flash(space.at(st.q), color=ASK_C, flash_radius=0.3, line_length=0.16, run_time=0.6),
            show(asked, rt=0.4),
        )
        self.hold(ambient=lambda rt: [Sonar(lambda: space.at(st.q), ASK_C, rt, r1=0.7)])

        # ---- 3.3 searching is measuring ---------------------------------------------------- #
        rays = Rays(space, lambda: space.at(st.q))
        self.add(rays)
        ranks = []

        self.voice(
            "Searching is now a measurement. How far is each page from the question? Sort by "
            "distance, and keep the closest."
        )
        self.cue("How far", ambient=lambda rt: [Sonar(lambda: space.at(st.q), ASK_C, rt, r1=0.7)])
        self.play(Tween(rays, reach=1.0, run_time=1.0), FadeOut(total, run_time=0.5))
        self.cue("Sort by distance")
        centre = self.to_radar(st, st.q, st.sims)
        for (_, tag), at in zip(st.rings, st.scale_spots(st.top), strict=True):
            tag.move_to(at)
        by_distance = np.argsort(-st.sims)
        self.play(
            Tween(space, run_time=2.0, rate_func=rate_functions.ease_in_out_sine, **space.look_at(centre)),
            ArrTween(space, "move", 1.0, idx=by_distance, lag=0.45, run_time=2.0),
            Tween(rays, alpha=0.0, run_time=1.6),
            LaggedStart(*[FadeIn(r) for r in reversed(st.rings)], lag_ratio=0.3, run_time=2.0),
            FadeIn(st.scale_name, run_time=2.0),
        )
        self.remove(rays)
        for k, i in enumerate(st.top):
            ranks.append(Tag(str(k + 1), lambda i=i: space.at(i), side=st.side_of(i), gap=0.16, fs=21,
                             color=HIT_C, weight="BOLD"))  # fmt: skip
        links = [Link(lambda: space.at(st.q), lambda i=i: space.at(i), color=HIT_C, sw=2.4, gaps=(0.16, 0.13)) for i in st.top]
        for ln in links:
            ln.grow, ln.alpha = 0.0, 0.85
        self.add(*links, *ranks)
        self.cue("keep the closest")
        self.play(
            ArrTween(space, "lum", 0.5, idx=by_distance[4:], run_time=0.8),
            ArrTween(space, "tint", C_HIT, idx=st.top, lag=0.4, run_time=0.9),
            ArrTween(space, "lum", 2.0, idx=st.top, lag=0.4, run_time=0.9),
            ArrTween(space, "big", 1.3, idx=st.top, lag=0.4, run_time=0.9),
            LaggedStart(*[Tween(ln, grow=1.0, run_time=0.45) for ln in links], lag_ratio=0.4),
            LaggedStart(*[show(t, rt=0.4) for t in ranks], lag_ratio=0.4),
            LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in st.rows], lag_ratio=0.35, run_time=1.3),
        )

        def measuring(rt):  # rings leave the question and reach its closest pages
            return [Sonar(st.centre, ASK_C, rt, r1=self.RADAR_R * (1 - D.SIM[st.top[2]]), r0=0.12, period=1.6, sw=2.4, z=0.9)]

        self.hold(ambient=measuring)

        # ---- 3.4 the meaning, not the words ------------------------------------------------ #
        self.voice(
            "The winner shares no word with the question. The page that shares three of them "
            "comes second. It matched the meaning, not the words."
        )
        self.cue("shares no word", ambient=measuring)
        self.play(FadeIn(st.chip_1, shift=LEFT * 0.12), glow(st.rows[0].box, HIT_C, rt=1.0), run_time=1.0)
        self.cue("The page that shares", ambient=measuring)
        self.play(
            LaggedStart(*[FadeIn(a) for pair in zip(st.marks_q, st.marks_2, strict=True) for a in pair], lag_ratio=0.25),
            run_time=1.0,
        )
        self.play(FadeIn(st.chip_2, shift=LEFT * 0.12), run_time=0.4)
        self.cue("It matched", ambient=measuring)
        self.play(self.keep("It matched the meaning, not the words."), *measuring(0.9))
        self.settle(ambient=measuring)
        self.wipe()

    def scene_machines(self):
        w = self.open_world()
        st = self.search_stage(w)
        space = st.space
        # the end of scene 3, as it was left
        centre = self.to_radar(st, st.q, st.sims)
        for (_, tag), at in zip(st.rings, st.scale_spots(st.top), strict=True):
            tag.move_to(at)
        space.move[:] = 1.0
        space.lx, space.ly, space.lz = centre
        rest = np.argsort(-st.sims)[4:]
        space.lum[rest] = 0.5
        for i in st.top:
            space.tint[i], space.lum[i], space.big[i] = C_HIT, 2.0, 1.3
        ranks = [
            Tag(str(k + 1), lambda i=i: space.at(i), side=st.side_of(i), gap=0.16, fs=21, color=HIT_C, weight="BOLD")
            for k, i in enumerate(st.top)
        ]
        links = [Link(lambda: space.at(st.q), lambda i=i: space.at(i), color=HIT_C, sw=2.4, gaps=(0.16, 0.13)) for i in st.top]
        asked = Tag("the question", lambda: space.at(st.q), side="u", gap=0.2, fs=21, color=ASK_C, weight="BOLD", back=0.94)  # spokes pass behind it
        for m in (*ranks, *links, asked):
            m.alpha = 0.0
        radar_text = VGroup(st.rings, st.scale_name)
        column = VGroup(st.bar, st.marks_q, *st.rows, st.marks_2, st.chip_1, st.chip_2)
        space.alpha = 0.0
        self.add(space, *links, *ranks, asked)

        # ---- 4.1 answers from your own documents ------------------------------------------- #
        y_flow = 0.3
        model = chip("language model", LILAC, fs=23, h=1.25, weight="MEDIUM").move_to([1.8, y_flow, 0]).set_z_index(6)
        answer_box = RoundedRectangle(width=3.1, height=2.6, corner_radius=0.16, stroke_color=LILAC, stroke_width=2.4,
                                      fill_color=PANEL, fill_opacity=1.0).move_to([4.95, y_flow, 0])  # fmt: skip
        head = put(line_txt("answer", fs=22, color=LILAC, weight="BOLD"), answer_box.get_left()[0] + 0.3, answer_box.get_top()[1] - 0.4)
        said = VGroup(*[
            RoundedRectangle(width=k * 2.5, height=0.12, corner_radius=0.05, stroke_width=0).set_fill(INK, 0.75)
            for k in (1.0, 0.86, 0.94, 0.5)
        ]).arrange(DOWN, buff=0.17, aligned_edge=LEFT)  # fmt: skip
        put(said, answer_box.get_left()[0] + 0.3, answer_box.get_center()[1] + 0.02)
        src = VGroup(line_txt("source: page", fs=19, color=MUTED), pill("1", HIT_C, fs=19)).arrange(RIGHT, buff=0.14)
        put(src, answer_box.get_left()[0] + 0.3, answer_box.get_bottom()[1] + 0.38)
        answer = VGroup(answer_box, head, said, src).set_z_index(6)
        x_trunk = 0.0
        feeds = [
            polyline(m.get_right() + RIGHT * 0.08, [x_trunk, m.get_center()[1], 0], [x_trunk, y_flow, 0], model.get_left() + LEFT * 0.08)
            for m in (st.bar.box, *[r.box for r in st.rows])
        ]
        for f in feeds:
            f.set_stroke(MUTED, width=2.2, opacity=0.8).set_z_index(5)
        out = Line(model.get_right() + RIGHT * 0.08, answer_box.get_left() + LEFT * 0.08).set_stroke(MUTED, width=2.2, opacity=0.8).set_z_index(5)
        rag = txt("retrieval-augmented generation", fs=26, color=STEP_C, weight="BOLD")
        rag.move_to([(model.get_left()[0] + answer_box.get_right()[0]) / 2, y_flow + 1.85, 0]).set_z_index(6)
        assert answer_box.get_right()[0] < 6.6 and rag.get_right()[0] < 6.6 and rag.get_left()[0] > x_trunk + 0.2

        def feed(rt):  # the question and the pages travel to the model
            return [flow(f, HIT_C if k else ASK_C, n=max(2, int(rt / 0.9)), run_time=rt, r=0.055) for k, f in enumerate(feeds)]

        self.voice(
            "Hand the closest pages to a language model, and it answers from your own documents: "
            "retrieval-augmented generation."
        )
        self.play(
            *self.chapter("4 · One map, many machines", LILAC, MACHINES_NOTE),
            Tween(space, alpha=1.0, run_time=0.7),
            FadeIn(radar_text, run_time=0.7),
            FadeIn(column, run_time=0.7),
            *[Tween(m, alpha=0.85 if isinstance(m, Link) else 1.0, run_time=0.7) for m in (*ranks, *links, asked)],
        )
        self.cue("to a language model")
        self.play(
            Tween(space, haze=0.16, run_time=0.7),
            *st.dim_radar(0.0),
            hide(*ranks, *links, asked, rt=0.5),
            FadeIn(model, shift=LEFT * 0.15, run_time=0.6),
            LaggedStart(*[Create(f) for f in feeds], lag_ratio=0.15, run_time=0.9),
        )
        self.cue("and it answers", ambient=feed)
        self.play(Create(out), FadeIn(VGroup(answer_box, head), shift=LEFT * 0.15), run_time=0.5)
        self.play(
            LaggedStart(*[GrowFromEdge(b, LEFT) for b in said], lag_ratio=0.5, run_time=1.2),
            Succession(Wait(0.9), FadeIn(src, run_time=0.4)),
            *feed(1.4),
        )
        self.cue("retrieval-augmented", ambient=feed)
        self.play(FadeIn(rag, shift=UP * 0.12), *feed(0.8))
        self.hold(ambient=feed)

        # ---- 4.2 the neighbours of a page: what to read next --------------------------------- #
        liked = D.LIKED
        x_mid = self.COL_X + self.COL_W / 2
        reading = page_card(D.TITLES[liked], w=self.COL_W, hue=STEP_C).move_to([x_mid, 2.0, 0]).set_z_index(4)
        reading_name = txt("you are reading", fs=18, color=STEP_C, weight="MEDIUM")
        reading_name.next_to(reading, UP, buff=0.1, aligned_edge=LEFT).shift(RIGHT * 0.1)
        assert reading_name.get_top()[1] < 2.95
        nxt = put(line_txt("read next", fs=20, color=HIT_C, weight="BOLD"), self.COL_X + 0.1, 1.02)
        recs = VGroup()
        for k, i in enumerate(D.NEAR_LIKED):
            y = 0.52 - 0.76 * k
            name = put(line_txt(D.TITLES[i], fs=19, color=INK, weight="MEDIUM"), self.COL_X + 0.1, y)
            bar = RoundedRectangle(width=4.2 * D.SIM_LIKED[i], height=0.15, corner_radius=0.06, stroke_width=0).set_fill(HIT_C, 0.9)
            put(bar, self.COL_X + 0.1, y - 0.31)
            val = put(line_txt(f"{D.SIM_LIKED[i]:.2f}", fs=18, color=MUTED, font=MONO), bar.get_right()[0] + 0.14, y - 0.31)
            recs.add(VGroup(name, bar, val))
            assert name.get_right()[0] < self.COL_X + self.COL_W
        assert recs.get_bottom()[1] > -2.75
        sims2 = np.append(D.SIM_LIKED, -1.0)
        here = Tag("this page", lambda: space.at(liked), side="u", gap=0.2, fs=21, color=STEP_C, weight="BOLD")
        self.add(here)

        self.voice("Measure from a page instead of a question, and you get recommendations: what to read next.")
        self.play(
            FadeOut(VGroup(model, answer, rag, out, *feeds), run_time=0.5),
            FadeOut(column, run_time=0.5),
            Tween(space, haze=1.0, run_time=0.8),
            *st.dim_radar(1.0),
            ArrTween(space, "tint", C_STAR, idx=st.top, run_time=0.8),
            ArrTween(space, "big", 1.0, idx=st.top, run_time=0.8),
            ArrTween(space, "lum", 1.0, idx=np.arange(st.q), run_time=0.8),
        )
        self.cue("from a page")
        centre2 = self.to_radar(st, liked, sims2)
        st.hub = liked
        order2 = np.argsort(-sims2)
        self.play(
            Tween(space, run_time=1.9, rate_func=rate_functions.ease_in_out_sine, **space.look_at(centre2)),
            *[tag.animate(run_time=1.2).move_to(at) for (_, tag), at in zip(st.rings, st.scale_spots(D.NEAR_LIKED), strict=True)],
            FadeIn(VGroup(reading, reading_name), shift=RIGHT * 0.15, run_time=0.6),
            ArrTween(space, "on", 0.0, idx=[st.q], run_time=0.5),
            ArrTween(space, "tint", C_STEP, idx=[liked], run_time=0.6),
            ArrTween(space, "lum", 2.1, idx=[liked], run_time=0.6),
            ArrTween(space, "big", 1.3, idx=[liked], run_time=0.6),
            ArrTween(space, "move", 1.0, idx=order2, lag=0.45, run_time=1.9),
            Succession(Wait(1.5), show(here, rt=0.4)),
        )
        self.cue("recommendations")
        near = np.array(D.NEAR_LIKED)
        self.play(
            ArrTween(space, "lum", 0.5, idx=order2[5:-1], run_time=0.8),
            ArrTween(space, "tint", C_HIT, idx=near, lag=0.4, run_time=0.9),
            ArrTween(space, "lum", 2.0, idx=near, lag=0.4, run_time=0.9),
            ArrTween(space, "big", 1.3, idx=near, lag=0.4, run_time=0.9),
            FadeIn(nxt, run_time=0.4),
            LaggedStart(*[FadeIn(r, shift=RIGHT * 0.12) for r in recs], lag_ratio=0.3, run_time=1.2),
        )
        self.hold(ambient=lambda rt: [
            Sonar(st.centre, STEP_C, rt, r1=self.RADAR_R * (1 - D.SIM_LIKED[D.NEAR_LIKED[-1]]), r0=0.12, period=1.6, sw=2.4, z=0.9)
        ])

        # ---- 4.3 meaning, turned into geometry ----------------------------------------------- #
        words = Space(w, D.XYZ, at=(0.0, 0.15), unit=1.9)
        words.yaw, words.pitch = 0.95, 0.22
        words.haze, words.alpha = 0.42, 0.0
        words.add_updater(lambda m, dt: setattr(m, "yaw", m.yaw + 0.07 * dt))  # the one slow turn of the film's end
        self.add(words)

        def mini(body, name, x):
            body.move_to([x, 0.55, 0])
            label = line_txt(name, fs=31, color=INK, weight="BOLD").move_to([x, -1.42, 0])  # one baseline for the three
            pad = RoundedRectangle(width=3.9, height=3.9, corner_radius=0.22, stroke_color=FAINT, stroke_width=2,
                                   fill_color=BG, fill_opacity=0.86).move_to([x, -0.15, 0])  # fmt: skip
            assert body.width < 3.5 and body.height < 2.4, (name, body.width, body.height)
            return VGroup(pad, body, label).set_z_index(5)

        cells = vec_grid(D.KING[:35], cols=7, cell=0.21, gap=0.05)
        dot1 = star(STEP_C, r=0.12)
        m1 = VGroup(cells, dot1).arrange(RIGHT, buff=0.85)
        m1.add(arr(cells.get_right(), dot1.get_left(), color=MUTED, sw=4, buff=0.16, tip=0.17))
        k = 0.27
        four = {x: np.array([D.G_POINTS[x][0] * k, D.G_POINTS[x][1] * k, 0.0]) for x in ("man", "woman", "king", "queen")}
        m2 = VGroup(
            *[star(STAR, r=0.085).move_to(p) for p in four.values()],
            arr(four["man"], four["woman"], color=STEP_C, sw=5, buff=0.16, tip=0.19),
            arr(four["king"], four["queen"], color=STEP_C, sw=5, buff=0.16, tip=0.19),
        )
        scale3 = 0.95
        circles = VGroup(*[Circle(radius=scale3 * (1 - v), stroke_color=MUTED, stroke_width=1.6).set_stroke(opacity=0.6) for v in (0.5, 0.0)])
        rng = np.random.default_rng(3)
        some = rng.choice(np.argsort(-D.SIM)[3:], size=16, replace=False)
        m3 = VGroup(circles, star(ASK_C, r=0.085))
        for i in [*some, *st.top]:
            ang = rng.uniform(0, TAU) if i not in st.top else {0: 0.6, 1: 2.5, 2: 4.4}[st.top.index(i)]
            dot = star(HIT_C if i in st.top else STAR, r=0.06 if i in st.top else 0.04)
            m3.add(dot.move_to(scale3 * (1 - D.SIM[i]) * np.array([np.cos(ang), np.sin(ang), 0.0])))
        minis = [mini(m1, "a point", -4.3), mini(m2, "a direction", 0.0), mini(m3, "a distance", 4.3)]

        self.voice("An embedding turns meaning into geometry. And geometry is something a machine can compute.")
        self.play(
            FadeOut(VGroup(reading, reading_name, nxt, recs, radar_text), run_time=0.6),
            Tween(space, alpha=0.0, run_time=0.6),
            hide(here, rt=0.4),
        )
        self.remove(space, here)
        self.play(
            Tween(words, alpha=1.0, run_time=0.8),
            LaggedStart(*[Succession(Wait(0.25), FadeIn(m, shift=UP * 0.15, run_time=0.6)) for m in minis], lag_ratio=0.45, run_time=self.span("And geometry", floor=2.2)),
        )

        def alive(rt):  # the three pictures keep doing what they showed
            p1, p2 = minis[0][1], minis[1][1]
            return [
                flow(Line(p1[0].get_right(), p1[1].get_center()), STEP_C, n=max(2, int(rt / 0.9)), run_time=rt, r=0.05),
                flow(Line(p2[0].get_center(), p2[1].get_center()), STEP_C, n=max(2, int(rt / 0.9)), run_time=rt, r=0.05),
                flow(Line(p2[2].get_center(), p2[3].get_center()), STEP_C, n=max(2, int(rt / 0.9)), run_time=rt, r=0.05),
                Sonar(minis[2][1][1].get_center(), ASK_C, rt, r1=scale3, r0=0.1, period=1.5, sw=2.4, z=6),
            ]

        self.cue("And geometry", ambient=alive)
        self.play(self.keep("Meaning, turned into geometry.", fs=30, color=STEP_C, weight="BOLD"), *alive(0.9))
        self.settle(ambient=alive)
        self.wipe()


# ---- renderable scenes ------------------------------------------------------ #
class Intro(_Flat):
    def construct(self):
        self.over_card("How can a machine know what a word means?")
        self.play_intro()


class Point(_Flat):
    def construct(self):
        self.scene_point()


class Direction(_Flat):
    def construct(self):
        self.scene_direction()


class Search(_Flat):
    def construct(self):
        self.scene_search()


class Machines(_Flat):
    def construct(self):
        self.scene_machines()


class Outro(_Flat):
    def construct(self):
        self.play_outro()
