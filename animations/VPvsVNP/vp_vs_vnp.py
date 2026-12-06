"""VP vs VNP: the permanent, the determinant, and a sign.

A short film made to be narrated, for curious viewers with school algebra. It
follows one square of numbers: its determinant and its permanent add the same six
products and differ only in signs; one has a shortcut and the other has none
known; Valiant turned that into VP vs VNP in 1979; and on 23 November 2026
Anthropic (credited to Claude) and OpenAI each posted a claimed proof that the
two classes differ.

STORYBOARD (question | hero visual | what moves | takeaway)

    1 Signs      what are they?        the square 1 2 3 / 2 5 3 / 1 4 2 beside its six
                 picks (mini grids) | the picks fly out of the square; their products
                 appear and pour into two tallies: the permanent adds all six (75),
                 the determinant subtracts three (5) | "Same six products. Only the
                 signs differ."
    2 Shortcut   why is one easy?      the same square, picks and tallies | row
                 operations change the square into a triangle: every product changes,
                 the determinant stays 5, the permanent wanders 75, -13, -7, 5; then a
                 log chart: n^3 against 2^n, read at n = 50 | "The determinant has a
                 shortcut. The permanent has none known."
    3 Valiant    what is the question? a real 14-operation circuit fed by the square |
                 values flow gate by gate to 5; its four -1 weights turn to +1 and the
                 same circuit gives 75 (slow circuits only); a circuit-size chart with
                 the powers of n (VP); the picks multiply, 6, 24, 120 (VNP); other VNP
                 families reduce to the permanent | "Valiant's conjecture: VP is not VNP."
    4 Disguise   can a permanent pose as a determinant? 2 x 2 with one sign flipped;
                 the 3 x 3 sign grid against the six picks; Grenet's real 7 x 7 square,
                 then 15 x 15 and 31 x 31 | flips change two signs at a time (3, 3, 1,
                 3, 5: never 0); the letters of the 7 x 7 become the square's numbers
                 and its determinant reads 75 | "If VP is not VNP, the square must
                 outgrow every power of n."
    5 Claim      what happened?        the abstract of the paper; the exponent of m
                 against the horizontal lines of m^2, m^3, ...; Mathlib-only Lean
                 statement | the claimed exponent climbs past every line; the Lean
                 lines light with the picks they define; what is checked and what is
                 not | "Claimed and machine-checked. No human check published yet."

Motif: **the square 1 2 3 / 2 5 3 / 1 4 2 and its six picks** (scenes 1 to 4, and
the Lean definition of the permanent in scene 5). Amber is the permanent, sky blue
the determinant, gold the entries of a pick, lilac a minus sign.

What is real: every number (``data.py`` computes and asserts it at import), the
circuit, Grenet's squares (checked exactly on random matrices), the 512 sign
patterns, the paper's abstract (a crop of its first page) and its Lean statement
(copied from Statement.lean). Drawn for the film: the claimed curve of scene 5
uses c = 1 (the paper proves that some c > 0 exists), said on screen.

Scenes render alone (``./render.sh signs --quick --check``) or stitched
(``./render.sh``). Pacing: a narrator at ``VP_WPS`` words a second (2.6);
``VP_QUICK`` collapses the holds.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manimx import *

import data as D
from kit import *

HERE = Path(__file__).resolve().parent

# One source line per scene: what is real in that picture.
NOTES = [
    "The square, its six picks and both sums are computed in data.py and checked at every render.",
    "Row operations keep the determinant. Ryser's formula (1963) has one term per set of columns.",
    "Valiant, Completeness classes in algebra (1979). The permanent is complete where 1 + 1 ≠ 0.",
    "Signs: Pólya asked, Szegő answered (1913). Grenet (2011). Alper, Bogart, Velasco (2017): 7 is least.",
    "Claude (Anthropic), OpenAI, 23 Nov 2026: github.com/anthropics/formal-math, github.com/openai/math.",
]
assert all(len(n) <= 100 for n in NOTES), [len(n) for n in NOTES]

V = {  # the narration, one line per beat
    "intro": "In nineteen seventy-nine, Leslie Valiant asked an algebra version of P versus NP. "
    "It comes down to two formulas that differ only in their signs.",
    # 1 · Signs
    "p1": "Take a square of numbers. Pick one number in every row and every column: "
    "for three by three, there are six ways.",
    "p2": "Multiply each pick, and add up the six products. That is the permanent: here, seventy-five.",
    "p3": "The determinant uses the same six products, but subtracts three of them. Add them up "
    "with their signs, and it comes to five.",
    "p4": "Same ingredients, different signs. That small difference is the whole story.",
    # 2 · Shortcut
    "e1": "Subtract twice the first row from the second. Every product changes, but the determinant "
    "stays at five. The permanent drops to minus thirteen.",
    "e2": "Repeat this, row after row, until the square becomes a triangle. Five products are now "
    "zero, and the determinant is just the diagonal: five.",
    "e3": "The permanent got lost along the way: it ends at five, not seventy-five. For the "
    "permanent, no shortcut like this is known.",
    "e4": "So the costs split. Elimination takes about n cubed steps. For the permanent, Ryser's "
    "method takes more than two to the n, and nothing much faster is known.",
    "e5": "At fifty by fifty, that is a hundred and twenty-five thousand steps, against more than "
    "a million billion.",
    # 3 · Valiant
    "v1": "Valiant made this precise. A circuit only adds, subtracts and multiplies, and its size "
    "counts the operations. This one computes the determinant with fourteen.",
    "v2": "Turn its minus signs into plus signs, and the same circuit computes the permanent. That "
    "works on slow circuits like this one. The fast ones we know rely on the minus signs to cancel "
    "terms: flip them, and you don't get the permanent.",
    "v3": "VP collects the polynomials whose circuits stay small, growing at most like a power of n. "
    "The determinant is one of them.",
    "v4": "VNP collects huge sums of easy terms, like the products of the permanent: six, then "
    "twenty-four, then a hundred and twenty.",
    "v5": "Valiant proved that, over the usual numbers, the permanent is the hardest family in VNP: "
    "if it had small circuits, all of VNP would. His conjecture: it does not. VP is not VNP.",
    # 4 · Disguise
    "d1": "Here is the question as a picture. Can a permanent be written as a determinant, using only "
    "its own entries and constants?",
    "d2": "For two by two, yes: flip one sign. a d plus b c is the determinant of a, minus b, c, d.",
    "d3": "For three by three, no choice of signs works. Each number sits in two picks, so a flip "
    "changes two signs at once: the number of minus signs, three at the start, stays odd, never zero.",
    "d4": "A bigger square can do it. This seven by seven determinant equals the three by three "
    "permanent, and no smaller square can.",
    "d5": "The same method needs fifteen for four by four, thirty-one for five: about double each "
    "time. If VP is not VNP, the smallest square must outgrow every power of n.",
    # 5 · Claim
    "c1": "On the twenty-third of November, twenty twenty-six, Anthropic posted a seventy-page paper "
    "credited to Claude, claiming VP is not VNP over every field. The same day, OpenAI posted its "
    "own claimed proof.",
    "c2": "Anthropic's claim: over the real numbers, a circuit for a large m by m permanent needs more "
    "than m to the power c times the cube root of log m gates, for some fixed c above zero.",
    "c3": "That exponent keeps growing, so eventually it beats every power of m. Before this, no one "
    "had proven more than about m squared times log m.",
    "c4": "Both proofs come in Lean, a language in which a computer checks every step. Here is the "
    "permanent, as Anthropic's files define it, and the statement they prove.",
    "c5": "But no computer checks that it means what Valiant meant. Anthropic says no human "
    "mathematician has checked the proof, and as of November twenty-eighth, no independent "
    "check has been published.",
    "c6": "If it holds, the signs truly matter. P versus NP, though, stays open.",
}

# ---- the shared layout of scenes 1 and 2 ------------------------------------ #
SQ_CENTER = (-4.55, 0.62)
SQ_CELL, SQ_GAP = 1.2, 0.13
TILE_X = (0.15, 2.65, 5.15)
TILE_Y = (1.25, -1.25)
TALLY_L, TALLY_R = -6.45, -2.75
TALLY_Y = (-2.15, -2.85)
SLOT_Y = -1.66  # under the square: the row operation, then the permanent's path


class Holder(Shared):
    """Plain numbers that ``Tween`` animates and redrawn mobjects read."""

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, float(v))


class _Base(NarratedMixin, Scene):
    pace = Pace.from_env("VP", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "VP vs VNP"
    SUBTITLE = "The permanent, the determinant, and a sign"
    TAGLINE = "Valiant's 1979 conjecture, and the proofs claimed in November 2026"
    RECAP = "Same six products, different signs: claimed to be a world apart."
    RULE_COLOR = MINUS_C
    TRACE_ENV = "VP_TRACE"
    WPS = float(os.environ.get("VP_WPS", 2.6))
    VO_PAD = 0.7
    SCENES = ("signs", "shortcut", "valiant", "disguise", "claim")

    def intro_emblem(self):
        """A tiny 3 x 3 square with one pick lit."""
        g = VGroup()
        for i in range(3):
            for j in range(3):
                lit = (i, j) in ((0, 1), (1, 2), (2, 0))
                b = cell_box(0.17, fill=PICK_C if lit else PANEL, stroke=PICK_C if lit else MUTED, sw=1.5)
                if lit:
                    b.set_fill(PICK_C, 0.9)
                g.add(b.move_to([(j - 1) * 0.21, (1 - i) * 0.21, 0]))
        # invisible pads: the card centres the emblem on the rule's end, 0.3 above it;
        # one on the right moves it left, one below lifts it clear of the rule
        side = Rectangle(width=0.5, height=0.1).set_stroke(opacity=0).set_fill(opacity=0)
        below = Rectangle(width=0.1, height=0.4).set_stroke(opacity=0).set_fill(opacity=0)
        return VGroup(g, side.next_to(g, RIGHT, buff=0), below.next_to(g, DOWN, buff=0))

    # ---- spoken length ---------------------------------------------------- #
    @staticmethod
    def spoken(text):
        """Words as said: "VP" is two, "VNP" and "OpenAI" three."""
        extra = {"VP": 2, "VNP": 3, "OpenAI": 3}
        return sum(extra.get(w.strip(".,:;!?\"'()"), 1) for w in text.split())

    def voice(self, vo, at=0.0):
        super().voice(vo, at)
        self._cap_need = self.spoken(vo) / self.WPS + self.VO_PAD
        caps = self.__dict__.get("_caps")
        if caps:
            caps[-1]["need"] = self._cap_need

    def until(self, phrase, lead=0.3):
        i = self._vo.index(phrase)
        return self._vo_t0 + self.spoken(self._vo[:i]) / self.WPS - lead - self.renderer.time

    def over_card(self, vo):
        self.narrate(vo, need=self.spoken(vo) / self.WPS + self.VO_PAD)

    # ---- motion while the narrator talks ----------------------------------- #
    def setup(self):
        super().setup()
        self.idle = None  # ambient(rt) used by every cue / hold that has none of its own

    def cue(self, phrase, lead=0.3, ambient=None):
        return super().cue(phrase, lead=lead, ambient=ambient or self.idle)

    def hold(self, extra=0.0, floor=0.3, ambient=None):
        return super().hold(extra=extra, floor=floor, ambient=ambient or self.idle)

    @staticmethod
    def scan(boxes, color=PICK_C, per=0.6, width=6):
        """An ambient(rt): an outline that walks over ``boxes`` in turn, "these ones"."""
        boxes = list(boxes)

        def amb(rt):
            seq, t, k = [], 0.0, 0
            while t + per <= rt + 1e-6:
                seq.append(blink(boxes[k % len(boxes)], color, width=width, rt=per))
                t += per
                k += 1
            if rt - t > 0.02:
                seq.append(Wait(rt - t))
            return [Succession(*seq)] if seq else [Wait(rt)]

        return amb

    @staticmethod
    def outline(m, buff=0.08):
        return SurroundingRectangle(m, buff=buff, corner_radius=0.08).set_stroke(width=0).set_fill(opacity=0)

    def chapter(self, label, color, note):
        self._hdr = self.header(label, color)
        self._foot = self.note(note)
        self.play(FadeIn(self._foot), run_time=0.4)

    def reveal(self, live, rt=0.5, **kw):
        """Fade in a redrawn mobject (``always_redraw``) through a still copy."""
        still = live.copy()
        still.clear_updaters()
        self.play(FadeIn(still, **kw), run_time=rt)
        self.remove(still)
        self.add(live)

    def clear_stage(self, rt=0.6):
        """Fade out everything but the header and the source line."""
        keep = (self._hdr, self._foot)
        gone = [m for m in self.mobjects if m not in keep]
        for m in gone:
            m.clear_updaters()
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=rt)
        self._cap = None

    # ---- the square, the picks and the tallies (scenes 1 and 2) -------------- #
    def build_board(self, values=D.M):
        sq = NumSquare(values, SQ_CENTER, s=SQ_CELL, gap=SQ_GAP, fs=46)
        tiles = []
        for k, p in enumerate(D.PICKS):
            t = Tile(p, values, (TILE_X[k % 3], TILE_Y[k // 3]))
            t.sgn = D.SIGNS[k]
            tiles.append(t)
        perm = Tally("permanent", PERM_C, None, TALLY_L, TALLY_R, TALLY_Y[0])
        det = Tally("determinant", DET_C, None, TALLY_L, TALLY_R, TALLY_Y[1])
        return sq, tiles, perm, det

    def badge(self, t, color=None):
        """The sign in front of a tile's product."""
        s = "+" if t.sgn > 0 else "−"
        col = color or (INK if t.sgn > 0 else MINUS_C)
        b = line_txt(s, fs=40, color=col, weight="BOLD")
        b.move_to([t.center[0] - 0.95, t.prod_y, 0])
        return b

    def pour(self, tiles, tally, signed=False, rt=0.42):
        """The products fly into a tally one by one; it counts up as they land."""
        total = 0
        for t in tiles:
            v = t.product() * (t.sgn if signed else 1)
            total += v
            fly = t.prod.copy().set_z_index(5)
            if signed and t.badge is not None:
                fly = VGroup(t.badge.copy(), t.prod.copy()).set_z_index(5)
            target = tally.value.get_center() if tally.value is not None else [TALLY_R - 0.4, tally.y, 0]
            self.play(
                fly.animate(run_time=rt, rate_func=rate_functions.ease_in_cubic).move_to(target).scale(0.5).set_opacity(0),
                Succession(Wait(rt * 0.75), AnimationGroup(*tally.set(total, rt=0.3))),
            )
            self.remove(fly)
        return total

    # ======================================================================= #
    # 1 · Two formulas, one sign
    # ======================================================================= #
    def scene_signs(self):
        self.chapter("1 · Two sums, one sign", PICK_C, NOTES[0])
        sq, tiles, perm, det = self.build_board()

        # -- beat 1: the square and its six picks ---------------------------- #
        self.voice(V["p1"])
        rows = [VGroup(*[sq.boxes[3 * i + j] for j in range(3)], *sq.labels[i]) for i in range(3)]
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in rows], lag_ratio=0.2), run_time=1.2)
        for r in rows:
            self.remove(r)
        self.add(sq.boxes, *sq.all_labels())
        self.cue("Pick one number")
        p0 = D.PICKS[1]
        rings = sq.pick_rings(p0)
        # each choice uses up its row and its column: what it rules out dims
        rows_used, cols_used = set(), set()
        for i in range(3):
            rows_used.add(i)
            cols_used.add(p0[i])
            chosen = {(k, p0[k]) for k in range(i + 1)}
            dim = [sq.labels[r][c] for r in range(3) for c in range(3)
                   if (r in rows_used or c in cols_used) and (r, c) not in chosen]
            self.play(FadeIn(rings[i], scale=1.2), *[m.animate.set_opacity(0.22) for m in dim], run_time=0.5)
        self.idle = lambda rt: [Indicate(rings, color=PICK_C, scale_factor=1.06, run_time=rt)]
        self.cue("for three by three")
        self.play(*[m.animate.set_opacity(1) for m in sq.all_labels()], run_time=0.3)
        for t in tiles:
            new = sq.pick_rings(t.pick)
            self.play(Transform(rings, new), run_time=0.16)
            ghosts = VGroup(*[r.copy() for r in rings])
            landed = VGroup(*[t.lit(i).copy() for i in range(3)])
            self.play(ReplacementTransform(ghosts, landed), FadeIn(t.grid), run_time=0.36)
            self.remove(landed)
        self.play(FadeOut(rings), run_time=0.3)
        tile_boxes = [self.outline(t.grid) for t in tiles]
        self.idle = self.scan(tile_boxes)
        self.hold()

        # -- beat 2: multiply, add: the permanent ---------------------------- #
        self.voice(V["p2"])
        self.cue("Multiply")
        self.play(LaggedStart(*[FadeIn(t.mult, shift=UP * 0.1) for t in tiles], lag_ratio=0.15), run_time=1.0)
        self.play(LaggedStart(*[FadeIn(t.prod, scale=1.2) for t in tiles], lag_ratio=0.15), run_time=1.0)
        self.cue("add up")
        self.play(FadeIn(perm.label), run_time=0.3)
        self.pour(tiles, perm, rt=0.34)
        self.cue("seventy-five")
        self.play(burst(perm.value.get_center(), PERM_C, r0=0.2, r1=0.9), run_time=0.6)
        self.idle = self.scan([self.outline(t.prod.body, 0.1) for t in tiles], color=PERM_C)
        self.hold()

        # -- beat 3: the determinant subtracts three ------------------------- #
        self.voice(V["p3"])
        self.cue("same six products")
        self.play(*[glow(SurroundingRectangle(t.prod, buff=0.1), DET_C, rt=0.9) for t in tiles], run_time=0.9)
        self.cue("subtracts three")
        for t in tiles:
            t.badge = self.badge(t)
        self.play(LaggedStart(*[FadeIn(t.badge, shift=RIGHT * 0.15) for t in tiles[:3]], lag_ratio=0.12), run_time=0.6)
        new_prods = []
        anims = []
        for t in tiles[3:]:
            np_ = t.make_prod(color=MINUS_C)
            anims += [FadeIn(t.badge, scale=1.4), Transform(t.prod, np_)]
        self.play(LaggedStart(*anims, lag_ratio=0.12), run_time=0.7)
        self.idle = self.scan([self.outline(VGroup(t.badge.body, t.prod.body), 0.1) for t in tiles[3:]], color=MINUS_C)
        self.cue("Add them up")
        self.play(FadeIn(det.label), run_time=0.25)
        self.pour(tiles, det, signed=True, rt=0.3)
        self.cue("comes to five")
        self.play(burst(det.value.get_center(), DET_C, r0=0.2, r1=0.9), run_time=0.6)
        self.idle = self.scan([self.outline(VGroup(t.badge.body, t.prod.body), 0.1) for t in tiles[3:]], color=MINUS_C)
        self.hold()

        # -- beat 4: the whole story ------------------------------------------ #
        self.voice(V["p4"])
        self.cue("different signs")
        self.play(self.keep("Same six products. Only the signs differ."), run_time=0.6)
        self.settle()
        self.idle = None
        self.wipe()

    # ======================================================================= #
    # 2 · A shortcut for one of them
    # ======================================================================= #
    def scene_shortcut(self):
        self.chapter("2 · A shortcut", DET_C, NOTES[1])
        sq, tiles, perm, det = self.build_board()
        for t in tiles:
            t.badge = self.badge(t)
            if t.sgn < 0:
                t.prod = t.make_prod(color=MINUS_C)
        perm.value, det.value = perm.make(D.PERM), det.make(D.DET)
        board = [sq.boxes, *sq.all_labels(), perm.label, perm.value, det.label, det.value]
        for t in tiles:
            board += t.parts()
        self.play(LaggedStart(*[FadeIn(m) for m in board], lag_ratio=0.01), run_time=0.8)

        hist = [D.PERM]  # the permanent's path, shown under its tally
        row_boxes = [self.outline(VGroup(*[sq.box(i, j) for j in range(3)]), buff=0.06) for i in range(3)]

        def apply_step(k, lead_rt=0.55, rt=1.0):
            """Row operation k: the row changes, then every product, then the tallies."""
            t_row, s_row, mult = D.OPS[k]
            new = D.STEPS[k + 1]
            # a ghost of the source row slides onto the target row
            ghost = VGroup(*[sq.labels[s_row][j].copy() for j in range(3)]).set_color(MINUS_C)
            what = f"{mult} × row {s_row + 1}" if mult != 1 else f"row {s_row + 1}"
            op = line_txt(f"row {t_row + 1}  −  {what}", fs=24, color=MINUS_C)
            op.move_to([SQ_CENTER[0], SLOT_Y, 0])
            shift = sq.pos[t_row][0] - sq.pos[s_row][0]
            self.play(FadeIn(op, shift=LEFT * 0.1), ghost.animate.shift(shift).set_opacity(0.55), run_time=lead_rt)
            anims = []
            for j in range(3):
                if new[t_row][j] != sq.values[t_row][j]:
                    anims += sq.set(t_row, j, new[t_row][j], color=INK)
            self.play(*anims, FadeOut(ghost), run_time=0.5 * rt)
            # every product that changed
            anims = []
            for t in tiles:
                old_mult, old_prod = t.mult, t.prod
                t.update_values(new)
                if t.sgn < 0:
                    t.prod = t.make_prod(color=MINUS_C)
                anims += swap_anims(old_mult, t.mult, rt=0.4)
                if old_prod.body.text != t.prod.body.text:
                    anims += swap_anims(old_prod, t.prod, rt=0.4)
                else:
                    self.remove(old_prod)
                    self.add(t.prod)
            self.play(LaggedStart(*anims, lag_ratio=0.04), run_time=0.8 * rt)
            return op

        # -- beat 1: one row operation ---------------------------------------- #
        self.voice(V["e1"])
        self.idle = self.scan([row_boxes[0], row_boxes[1]], color=MINUS_C, per=0.8)
        self.cue("Subtract twice")
        op = apply_step(0)
        self.idle = self.scan([self.outline(t.prod.body, 0.1) for t in tiles], color=INK)
        self.cue("the determinant")
        self.play(burst(det.value.get_center(), DET_C, r0=0.2, r1=0.8), Indicate(det.value, color=DET_C, scale_factor=1.15),
                  run_time=0.8)
        self.cue("The permanent drops")
        self.play(*perm.set(D.STEP_PERM[1]), FadeOut(op), run_time=0.6)
        hist.append(D.STEP_PERM[1])
        self.idle = self.scan([self.outline(det.value.body, 0.12), self.outline(perm.value.body, 0.12)], color=INK, per=0.9)
        self.hold()

        # -- beat 2: to a triangle ------------------------------------------- #
        self.voice(V["e2"])
        for k in (1, 2):
            op = apply_step(k, lead_rt=0.35, rt=0.8)
            self.play(*perm.set(D.STEP_PERM[k + 1]), FadeOut(op), run_time=0.4)
            hist.append(D.STEP_PERM[k + 1])
        self.cue("a triangle")
        h = (SQ_CELL + SQ_GAP) / 2  # from a cell's centre to the middle of the gap
        P_ = lambda i, j, dx, dy: sq.pos[i][j] + np.array([dx * h, dy * h, 0])  # noqa: E731
        tri = Polygon(P_(0, 0, -1, 1), P_(0, 2, 1, 1), P_(2, 2, 1, -1), P_(2, 2, -1, -1), P_(2, 2, -1, 1), P_(1, 1, -1, -1),
                      P_(1, 1, -1, 1), P_(0, 0, -1, -1)).set_stroke(DET_C, 4).set_fill(DET_C, 0.07)
        tri.set_z_index(1)
        self.play(Create(tri), run_time=0.8)
        self.idle = lambda rt: [ShowPassingFlash(tri.copy().set_stroke(INK, 6).set_fill(opacity=0), time_width=0.3,
                                                 run_time=rt)]
        self.cue("Five products")
        zeros = [t for t in tiles if t.product() == 0]
        assert len(zeros) == 5
        self.play(*[m.animate.set_opacity(0.25) for t in zeros for m in t.parts()], run_time=0.7)
        self.cue("just the diagonal")
        diag = VGroup(*[sq.ring(k, k, DET_C, 5) for k in range(3)])
        self.play(LaggedStart(*[FadeIn(r, scale=1.15) for r in diag], lag_ratio=0.3),
                  Indicate(det.value, color=DET_C, scale_factor=1.15), run_time=1.0)
        self.idle = self.scan([self.outline(r, 0.02) for r in diag], color=DET_C, per=0.5)
        self.hold()

        # -- beat 3: the permanent got lost ------------------------------------ #
        self.voice(V["e3"])
        self.cue("got lost")
        trail = line_txt("  →  ".join(num(v) for v in hist), fs=26, color=PERM_C)
        trail.move_to([SQ_CENTER[0], SLOT_Y + 0.06, 0])
        self.play(FadeIn(trail, shift=UP * 0.1), Indicate(perm.value, color=PERM_C, scale_factor=1.12), run_time=0.7)
        self.cue("no shortcut")
        self.play(self.keep("The determinant has a shortcut. The permanent has none known."), run_time=0.6)
        self.idle = lambda rt: [ShowPassingFlash(Underline(trail.body, buff=0.06).set_stroke(PERM_C, 4), time_width=0.4,
                                                 run_time=rt)]
        self.hold()

        # -- beat 4: the costs split ------------------------------------------ #
        self.voice(V["e4"])
        self.idle = None
        self.clear_stage()
        ch = LogChart(left=-4.6, bottom=-2.55, w=9.6, h=4.6, x0=0, x1=50, ymax=16)
        axes = ch.axes()
        yt = ch.y_ticks([0, 5, 10, 15])
        xt = ch.x_ticks([10, 20, 30, 40, 50])
        xlab = line_txt("size of the square, n", fs=20, color=MUTED).move_to([ch.left + ch.w / 2, ch.bottom - 0.68, 0])
        ylab = line_txt("steps", fs=20, color=MUTED).move_to([ch.left + 0.45, ch.bottom + ch.h + 0.35, 0])
        grid = ch.grid([5, 10, 15])
        self.play(Create(axes), FadeIn(yt), FadeIn(xt), FadeIn(xlab), FadeIn(ylab), FadeIn(grid), run_time=0.8)
        ns = np.linspace(1, 50, 300)
        c_elim = ch.curve(ns, 3 * np.log10(ns), DET_C, 5)
        c_ry = ch.curve(ns, ns * np.log10(2), PERM_C, 5)
        l_elim = line_txt("elimination: about n³", fs=22, color=DET_C)
        l_ry = with_sup("Ryser (1963): more than 2", "n", fs=22, color=PERM_C)
        self.cue("Elimination")
        self.play(Create(c_elim), run_time=self.span("For the permanent", floor=1.2, cap=2.5))
        l_elim.move_to(ch.P(36, 3 * np.log10(36)) + np.array([0, 0.45, 0]))
        self.play(FadeIn(l_elim), run_time=0.4)
        self.idle = lambda rt: [Travel(glow_dot(DET_C, r=0.07), c_elim, run_time=rt, rate_func=linear)]
        self.cue("Ryser's")
        self.play(Create(c_ry), run_time=self.span("and nothing much", floor=1.5, cap=3.0))
        l_ry.move_to(ch.P(30, 30 * np.log10(2)) + np.array([-1.3, 0.55, 0]))
        self.play(FadeIn(l_ry), run_time=0.4)
        self.idle = lambda rt: [Travel(glow_dot(PERM_C, r=0.07), c_ry, run_time=rt, rate_func=linear)]
        self.hold()

        # -- beat 5: at fifty -------------------------------------------------- #
        self.voice(V["e5"])
        cur = DashedLine(ch.P(50, 0), ch.P(50, 16), dash_length=0.08).set_stroke(INK, 2)
        d1 = glow_dot(DET_C, r=0.08).move_to(ch.P(50, np.log10(125_000)))
        d2 = glow_dot(PERM_C, r=0.08).move_to(ch.P(50, np.log10(2**50)))
        v1 = line_txt(num(D.COST_ELIM[-1]), fs=26, color=DET_C, weight="BOLD")
        v1.next_to(d1, LEFT, buff=0.2).shift(DOWN * 0.3)
        v2a = line_txt("more than", fs=26, color=PERM_C, weight="BOLD")
        v2b = pow10(15, fs=30, color=PERM_C)
        v2b[0].next_to(v2a, RIGHT, buff=0.14)
        align_baselines(v2a, v2b[0])
        v2b[1].next_to(v2b[0].body, RIGHT, buff=0.03).align_to(v2b[0].body, UP).shift(UP * 0.12)
        v2 = VGroup(v2a, v2b).next_to(d2, LEFT, buff=0.22)
        assert D.COST_RYSER[-1] > 10**15
        self.play(Create(cur), FadeIn(d1), FadeIn(d2), run_time=0.5)
        self.idle = None
        self.cue("a hundred and twenty-five", ambient=lambda rt: [Throb(d1, rt, amp=0.4)])
        self.play(FadeIn(v1, shift=UP * 0.1), run_time=0.4)
        self.cue("a million billion", ambient=lambda rt: [Throb(d2, rt, amp=0.4)])
        self.play(FadeIn(v2, shift=UP * 0.1), run_time=0.4)
        self.settle(ambient=lambda rt: [Travel(glow_dot(PERM_C, r=0.07), c_ry, run_time=rt, rate_func=linear),
                                        Travel(glow_dot(DET_C, r=0.07), c_elim, run_time=rt, rate_func=linear)])
        self.wipe()

    # ======================================================================= #
    # 3 · Valiant's question
    # ======================================================================= #
    GATE_POS = {
        "ei": (-3.35, 1.0), "fh": (-3.35, 0.33), "di": (-3.35, -0.4), "fg": (-3.35, -1.07),
        "dh": (-3.35, -1.8), "eg": (-3.35, -2.47),
        "m1": (-1.5, 0.66), "m2": (-1.5, -0.74), "m3": (-1.5, -2.14),
        "t1": (0.85, 1.2), "t2": (0.85, -0.25), "t3": (0.85, -1.7),
        "s1": (2.85, 0.5), "out": (4.55, -0.55),
    }
    INPUT_POS = {
        "d": (-6.05, 0.95), "e": (-6.05, 0.25), "f": (-6.05, -0.45), "g": (-6.05, -1.15),
        "h": (-6.05, -1.85), "i": (-6.05, -2.55),
        "a": (-0.4, 2.0), "b": (-0.4, 0.45), "c": (-0.4, -1.0),
    }
    LAYERS = (("ei", "fh", "di", "fg", "dh", "eg"), ("m1", "m2", "m3"), ("t1", "t2", "t3"), ("s1",), ("out",))
    GATE_R = 0.3

    def build_circuit(self):
        """Chips for the nine entries, fourteen gates, their wires and the -1 weights."""
        nodes = {}
        for name, (x, y) in self.INPUT_POS.items():
            r, c = next((r, c) for r in range(3) for c in range(3) if D.NAMES[r][c] == name)
            t = Text(f"{name} = {D.M[r][c]}", font_size=25, color=INK, t2c={f"{name} =": MUTED})
            box = RoundedRectangle(width=t.width + 0.34, height=0.5, corner_radius=0.1)
            box.set_stroke(PICK_C, 2).set_fill(PANEL, 1).move_to([x, y, 0])
            t.move_to(box)
            nodes[name] = VGroup(box, t)
        gates = {}
        for name, op, *_ in D.GATES:
            x, y = self.GATE_POS[name]
            c = Circle(radius=self.GATE_R).set_stroke(MUTED, 2.5).set_fill(PANEL, 1).move_to([x, y, 0])
            sym = txt(op, fs=32, color=INK, weight="BOLD").move_to(c)
            gates[name] = VGroup(c, sym)
            nodes[name] = gates[name]

        def port(name, toward):
            """Where a wire meets a node, on the side that faces ``toward``."""
            m = nodes[name]
            ctr = m.get_center()
            if name in gates:
                d = np.array(toward) - ctr
                return ctr + self.GATE_R * d / np.linalg.norm(d)
            return m.get_right() if toward[0] > ctr[0] else m.get_left()

        wires, tags = {}, {}
        for name, op, x, y, w in D.GATES:
            for src, slot in ((x, 0), (y, 1)):
                a = port(src, nodes[name].get_center())
                b = port(name, a)
                ln = Line(a, b).set_stroke(MUTED, 2, opacity=0.85)
                wires[(src, name)] = ln
                if slot == 1 and w == -1:
                    tag = self.weight_tag("−1", MINUS_C).move_to(ln.point_from_proportion(0.62))
                    tags[name] = tag
        return nodes, gates, wires, tags

    def weight_tag(self, s, color):
        t = line_txt(s, fs=18, color=color, weight="BOLD")
        box = RoundedRectangle(width=t.width + 0.18, height=0.3, corner_radius=0.08)
        box.set_stroke(color, 1.8).set_fill(BG, 1).move_to(t)
        return VGroup(box, t).set_z_index(3)

    def value_label(self, name, v, color):
        m = line_txt(num(v), fs=22, color=color, weight="BOLD")
        x, y = self.GATE_POS[name]
        if name in self.LAYERS[0]:  # these sit close in a column: beside the gate, not above
            m.move_to([x + self.GATE_R + 0.12 + m.width / 2, y + 0.24, 0])
        else:
            m.move_to([x, y + self.GATE_R + 0.2, 0])
        return plate(m, pad_x=0.06, pad_y=0.02, op=0.85).set_z_index(4)

    def flow(self, wires, labels, values, color, layer_rt=0.62, old=None):
        """Values travel layer by layer; each gate shows its value when its inputs arrive."""
        for layer in self.LAYERS:
            pulses = [Travel(glow_dot(color, r=0.06), wires[(src, g)], run_time=layer_rt * 0.7)
                      for g in layer for src in (next(x for x in D.GATES if x[0] == g)[2:4])]
            self.play(*pulses, run_time=layer_rt * 0.7)
            anims = []
            for g in layer:
                new = self.value_label(g, values[g], color)
                if old is not None and g in old:
                    anims += swap_anims(old[g], new, rt=0.35)
                else:
                    anims.append(FadeIn(new, scale=1.3, run_time=0.3))
                labels[g] = new
            self.play(*anims, run_time=0.35)

    def readout_pair(self, label, v, color, y):
        """A name over a big value, in the column right of the circuit's output."""
        lab = line_txt(label, fs=22, color=color).move_to([5.9, y + 0.3, 0])
        val = line_txt(num(v), fs=46, color=color, weight="BOLD").move_to([5.9, y - 0.25, 0])
        return lab, val

    def scene_valiant(self):
        self.chapter("3 · Valiant's question", MINUS_C, NOTES[2])
        nodes, gates, wires, tags = self.build_circuit()

        # -- beat 1: a circuit, its gates, the determinant ------------------- #
        self.voice(V["v1"])
        chips = [nodes[k] for k in "defghiabc"]
        self.play(LaggedStart(*[FadeIn(c, shift=RIGHT * 0.1) for c in chips], lag_ratio=0.06), run_time=0.9)
        self.cue("adds, subtracts")
        for layer in self.LAYERS:
            ws = [w for (src, g), w in wires.items() if g in layer]
            ts = [tags[g] for g in layer if g in tags]
            self.play(*[Create(w) for w in ws], *[GrowFromCenter(gates[g]) for g in layer],
                      *[FadeIn(t) for t in ts], run_time=0.38)
        count = Holder(n=0.0)
        counter = always_redraw(lambda: line_txt(f"{int(count.n)} operations", fs=30, color=INK, weight="BOLD")
                                .move_to([5.2, 2.15, 0]))
        self.cue("counts the operations")
        self.reveal(counter, rt=0.3)
        order = [g[0] for g in D.GATES]
        self.play(Tween(count, n=14.0, rate_func=linear, run_time=1.4),
                  LaggedStart(*[blink(gates[g][0], INK, width=6, rt=0.5) for g in order], lag_ratio=0.25, run_time=1.4))
        wire_list = list(wires.values())
        rng = np.random.default_rng(3)

        def trickle(color):
            def amb(rt):
                k = max(1, int(rt / 0.35))
                return [LaggedStart(*[Travel(glow_dot(color, r=0.05), wire_list[int(rng.integers(len(wire_list)))],
                                             run_time=0.7) for _ in range(k)], lag_ratio=0.5, run_time=rt)]
            return amb

        self.idle = trickle(MUTED)
        self.cue("This one computes")
        labels = {}
        self.flow(wires, labels, D.CIRCUIT_DET, DET_C, layer_rt=0.55)
        od_l, od_v = self.readout_pair("determinant", D.DET, DET_C, 0.1)
        self.play(FadeIn(od_l), FadeIn(od_v, scale=1.3), burst(gates["out"].get_center(), DET_C), run_time=0.6)
        self.idle = trickle(DET_C)
        self.hold()

        # -- beat 2: flip the minus signs: the permanent ---------------------- #
        self.voice(V["v2"])
        self.idle = self.scan([t[0] for t in tags.values()], color=MINUS_C, per=0.45)
        self.cue("minus signs")
        self.play(*[glow(t[0], MINUS_C, rt=0.8) for t in tags.values()], run_time=0.8)
        self.cue("into plus signs")
        plus = {g: self.weight_tag("+1", INK).move_to(t) for g, t in tags.items()}
        self.play(*[Transform(tags[g], plus[g]) for g in tags], run_time=0.6)
        self.cue("and the same circuit")
        self.flow(wires, labels, D.CIRCUIT_PERM, PERM_C, layer_rt=0.5,
                  old={g: labels[g] for g in labels if D.CIRCUIT_PERM[g] != D.CIRCUIT_DET[g] or True})
        op_l, op_v = self.readout_pair("permanent", D.PERM, PERM_C, -1.3)
        self.play(FadeIn(op_l), FadeIn(op_v, scale=1.3), burst(gates["out"].get_center(), PERM_C), run_time=0.6)
        self.idle = trickle(PERM_C)
        self.cue("slow circuits")
        slow = line_txt("this kind: slow for big squares", fs=19, color=MUTED)
        fast = line_txt("the fast ones known: rely on the signs", fs=19, color=MUTED)
        VGroup(slow, fast).arrange(DOWN, buff=0.14, aligned_edge=RIGHT).move_to([0, -2.35, 0])
        VGroup(slow, fast).shift(RIGHT * (6.6 - max(slow.get_right()[0], fast.get_right()[0])))
        self.play(FadeIn(slow, shift=UP * 0.1), run_time=0.4)
        self.cue("fast ones we know")
        self.play(FadeIn(fast, shift=UP * 0.1), run_time=0.4)
        self.hold()
        self.idle = None

        # -- beat 3: VP, the powers of n -------------------------------------- #
        self.voice(V["v3"])
        self.clear_stage(rt=0.5)
        ch = LogChart(left=-5.2, bottom=-2.45, w=10.6, h=4.65, x0=0, x1=100, ymax=33)
        axes, grid = ch.axes(), ch.grid([10, 20, 30])
        yt, xt = ch.y_ticks([0, 10, 20, 30]), ch.x_ticks([20, 40, 60, 80, 100])
        xlab = line_txt("size of the square, n", fs=20, color=MUTED).move_to([ch.left + ch.w / 2, ch.bottom - 0.66, 0])
        ylab = line_txt("circuit size", fs=20, color=MUTED).move_to([ch.left + 0.62, ch.bottom + ch.h + 0.32, 0])
        self.play(Create(axes), FadeIn(grid), FadeIn(yt), FadeIn(xt), FadeIn(xlab), FadeIn(ylab), run_time=0.7)
        ns = np.linspace(1, 100, 400)
        fan_k = (2, 4, 6, 8, 10)
        fan = VGroup(*[DashedVMobject(ch.curve(ns, k * np.log10(ns), DET_C, 2.5), num_dashes=60, dashed_ratio=0.5)
                       .set_stroke(opacity=0.55) for k in fan_k])
        fan_l = VGroup(*[with_sup("n", str(k), fs=20, color=DET_C).move_to(ch.P(100, k * 2) + RIGHT * 0.32)
                         for k in fan_k])
        vp_lab = VGroup(line_txt("VP", fs=40, color=DET_C, weight="BOLD"),
                        line_txt("under some power of n", fs=20, color=DET_C)).arrange(DOWN, buff=0.06)
        vp_lab.move_to(ch.P(78, 13.0))
        # the permanent's curve (about n 2^n) must pass above the label, not through it
        assert np.log10(64) + 64 * np.log10(2) > 13.0 + 2.6
        vp_lab = plate(vp_lab, pad_x=0.12, pad_y=0.06, op=0.9).set_z_index(3)
        band = VGroup()
        self.cue("stay small")
        self.play(FadeIn(vp_lab, scale=1.1), run_time=0.6)
        self.cue("a power of n")
        self.play(LaggedStart(*[Create(f) for f in fan], lag_ratio=0.15), LaggedStart(*[FadeIn(l) for l in fan_l],
                  lag_ratio=0.15), run_time=1.6)
        self.idle = lambda rt: [LaggedStart(*[ShowPassingFlash(f.copy().set_stroke(DET_C, 4, opacity=1), time_width=0.5,
                                                                run_time=rt * 0.6) for f in fan], lag_ratio=0.1, run_time=rt)]
        self.cue("The determinant")
        c_det = ch.curve(ns, 4 * np.log10(ns), DET_C, 5)
        l_det = with_sup("determinant: about n", "4", fs=19, color=DET_C, tail="  (no division)")
        # between its own curve (n^4) and n^2 over the whole width of the label
        lo_n = 78 - (l_det.width / 2) / (ch.w / 100)
        hi_n = 78 + (l_det.width / 2) / (ch.w / 100)
        roof = ch.P(lo_n, 4 * np.log10(lo_n))[1]
        floor_ = ch.P(hi_n, 2 * np.log10(hi_n))[1]
        l_det.move_to([float(ch.X(78)), (roof + floor_) / 2 - 0.02, 0])
        ink = VGroup(l_det[0].body, l_det[1], l_det[2].body)  # the glyphs, not the line boxes
        assert ink.get_top()[1] < roof - 0.04 and ink.get_bottom()[1] > floor_ + 0.04, (roof, floor_)
        self.play(Create(c_det), FadeIn(l_det), run_time=1.0)
        self.idle = lambda rt: [Travel(glow_dot(DET_C, r=0.08), c_det, run_time=rt, rate_func=linear)]
        self.hold()
        self.idle = None

        # -- beat 4: VNP, huge sums of easy terms ------------------------------ #
        self.voice(V["v4"])
        chart = VGroup(axes, grid, yt, xt, xlab, ylab, band, fan, fan_l, vp_lab, c_det, l_det)
        self.play(FadeOut(chart), run_time=0.5)
        sig = Text("Σ", font_size=150, color=PERM_C).move_to([-5.35, -0.3, 0])
        self.cue("huge sums")
        self.play(FadeIn(sig, scale=0.7), run_time=0.5)
        wall = self.pick_wall(3)
        self.cue("easy terms")
        self.play(LaggedStart(*[FadeIn(t, scale=0.8) for t in wall], lag_ratio=0.1), run_time=0.8)
        self.idle = self.scan([self.outline(t, 0.05) for t in wall], color=PERM_C, per=0.4, width=4)
        count = line_txt("3 × 3:  6 terms", fs=30, color=PERM_C).move_to([1.0, 2.2, 0])
        self.cue("six, then")
        self.play(FadeIn(count), run_time=0.3)
        for n, word in ((4, "twenty-four"), (5, "a hundred and twenty")):
            self.cue(word)
            nxt = self.pick_wall(n)
            c2 = line_txt(f"{n} × {n}:  {D.FACT[n]} terms", fs=30, color=PERM_C).move_to([1.0, 2.2, 0])
            self.play(FadeOut(wall, scale=0.9), *swap_anims(count, c2), run_time=0.4)
            self.play(LaggedStart(*[FadeIn(t, scale=0.6) for t in nxt], lag_ratio=0.6 / len(nxt)), run_time=0.7)
            wall, count = nxt, c2
            self.idle = self.scan([self.outline(t, 0.03) for t in wall], color=PERM_C, per=0.15 if n == 5 else 0.25,
                                  width=4)
        self.hold()

        # -- beat 5: the hardest in VNP; the conjecture ------------------------- #
        self.voice(V["v5"])
        self.cue("the hardest")
        vnp = line_txt("VNP", fs=44, color=PERM_C, weight="BOLD").move_to([1.0, 2.2, 0])
        self.play(*swap_anims(count, vnp), Indicate(wall, color=PERM_C, scale_factor=1.03), run_time=0.7)
        perm_chip = pill("permanent", PERM_C, fs=34).move_to([3.3, -0.35, 0])
        self.play(FadeOut(sig), wall.animate.scale(0.2).move_to(perm_chip).set_opacity(0), run_time=0.8)
        self.remove(wall)
        self.play(FadeIn(perm_chip, scale=1.3), run_time=0.4)
        self.idle = lambda rt: [Indicate(perm_chip, color=PERM_C, scale_factor=1.08, run_time=rt)]
        self.cue("if it had small circuits")
        others = VGroup(*[chip(s_, MUTED, fs=24) for s_ in ("Hamiltonian cycles", "cliques", "every other VNP family")])
        others.arrange(DOWN, buff=0.55, aligned_edge=RIGHT).move_to([-2.6, -0.35, 0])
        arrows = VGroup(*[arr(o.get_right(), perm_chip.get_left() + UP * 0.12 * (1 - k), color=MUTED, sw=3)
                          for k, o in enumerate(others)])
        self.play(LaggedStart(*[AnimationGroup(FadeIn(o, shift=RIGHT * 0.1), GrowArrow(a_)) for o, a_ in
                                zip(others, arrows, strict=True)], lag_ratio=0.3), run_time=1.2)
        self.idle = lambda rt: [LaggedStart(*[ShowPassingFlash(a_.copy().set_stroke(PERM_C, 5), time_width=0.6,
                                                               run_time=0.8) for a_ in arrows], lag_ratio=0.4, run_time=rt)]
        self.cue("His conjecture")
        self.idle = None
        self.play(FadeOut(perm_chip), FadeOut(vnp), FadeOut(others), FadeOut(arrows), FadeIn(chart), run_time=0.6)
        nsr = np.linspace(1, 100, 300)
        c_ry = ch.curve(nsr, np.log10(nsr) + nsr * np.log10(2), PERM_C, 5)
        l_ry = with_sup("permanent, best known: about n · 2", "n", fs=22, color=PERM_C)
        l_ry.move_to(ch.P(52, 21.2) + LEFT * l_ry.width / 2)
        self.play(Create(c_ry), FadeIn(l_ry), run_time=1.0)
        self.cue("VP is not VNP", ambient=lambda rt: [Travel(glow_dot(PERM_C, r=0.08), c_ry, run_time=rt,
                                                                    rate_func=linear)])
        verdict = Text("VP ≠ VNP", font_size=66, color=INK, weight="BOLD", t2c={"≠": MINUS_C})
        verdict.move_to(ch.P(21, 27.2))
        self.play(FadeIn(verdict, scale=1.1), FadeOut(xlab), self.keep("Valiant's conjecture: VP is not VNP."), run_time=0.7)
        self.settle(ambient=lambda rt: [Travel(glow_dot(PERM_C, r=0.08), c_ry, run_time=rt, rate_func=linear),
                                        Travel(glow_dot(DET_C, r=0.08), c_det, run_time=rt, rate_func=linear)])
        self.wipe()

    def pick_wall(self, n):
        """All n! picks of an n x n square as tiny grids, filling the right half."""
        import itertools

        picks = sorted(itertools.permutations(range(n)), key=lambda p: (-D.sign(p), p))
        cols = {3: 3, 4: 8, 5: 15}[n]
        cs = {3: 0.42, 4: 0.2, 5: 0.082}[n]
        step = cs * 1.12
        tw = n * step
        gx, gy = {3: (1.2, 0.85), 4: (0.3, 0.35), 5: (0.11, 0.075)}[n]
        rows = int(np.ceil(len(picks) / cols))
        cx, cy = 1.0, -0.35
        g = VGroup()
        for k, p in enumerate(picks):
            r, c = divmod(k, cols)
            ox = cx + (c - (cols - 1) / 2) * (tw + gx)
            oy = cy - (r - (rows - 1) / 2) * (tw + gy)
            t = VGroup()
            for i in range(n):
                for j in range(n):
                    lit = p[i] == j
                    b = Square(side_length=cs).set_stroke(PICK_C if lit else FAINT, 1).set_fill(PICK_C if lit else PANEL,
                                                                                        0.9 if lit else 1)
                    t.add(b.move_to([ox + (j - (n - 1) / 2) * step, oy - (i - (n - 1) / 2) * step, 0]))
            g.add(t)
        assert g.get_left()[0] > -4.4 and g.get_right()[0] < 6.7 and g.get_top()[1] < 1.85 and g.get_bottom()[1] > -2.9, (
            n, g.get_left(), g.get_right(), g.get_top(), g.get_bottom())
        return g

    # ======================================================================= #
    # 4 · A permanent in disguise
    # ======================================================================= #
    def sign_label(self, sq, i, j, sgn):
        name = D.NAMES[i][j]
        s = ("+" if sgn > 0 else "−") + name
        m = Text(s, font_size=44, color=INK, t2c={"−": MINUS_C, "+": MUTED})
        return m.move_to(sq.pos[i][j]).set_z_index(2)

    def scene_disguise(self):
        self.chapter("4 · A permanent in disguise", VAR_C, NOTES[3])

        # -- beat 1: the question as a picture -------------------------------- #
        self.voice(V["d1"])
        left = NumSquare(D.NAMES, (-4.6, 0.25), s=1.0, gap=0.12, fs=42, fmt=str)
        l_lab = line_txt("permanent", fs=30, color=PERM_C).next_to(left.boxes, UP, buff=0.3)
        right = NumSquare([["?"] * 7 for _ in range(7)], (2.75, 0.2), s=0.5, gap=0.065, fs=22, color=FAINT, fmt=str)
        r_lab = line_txt("determinant of a bigger square", fs=30, color=DET_C).next_to(right.boxes, UP, buff=0.3)
        eq = Text("=", font_size=72, color=MUTED).move_to([-1.55, 0.25, 0])
        self.play(FadeIn(left.boxes), *[FadeIn(m) for m in left.all_labels()], run_time=0.7)
        self.idle = self.scan(list(left.boxes), color=PERM_C, per=0.3)
        self.cue("Can a permanent")
        self.play(FadeIn(l_lab, shift=DOWN * 0.1), run_time=0.5)
        self.cue("as a determinant")
        self.play(FadeIn(eq), FadeIn(right.boxes), *[FadeIn(m) for m in right.all_labels()], FadeIn(r_lab), run_time=0.8)
        self.cue("its own entries")
        alphabet = VGroup(*[line_txt(x, fs=30, color=VAR_C if x.isalpha() else MUTED, weight="BOLD")
                            for x in list("abcdefghi") + ["0", "1", "−1", "…"]]).arrange(RIGHT, buff=0.32)
        alphabet.move_to([2.75, -2.35, 0])
        self.play(LaggedStart(*[FadeIn(x, shift=UP * 0.15) for x in alphabet], lag_ratio=0.08), run_time=1.2)
        self.idle = self.scan(list(right.boxes), color=DET_C, per=0.2)
        self.hold()
        self.idle = None

        # -- beat 2: two by two: flip one sign -------------------------------- #
        self.voice(V["d2"])
        self.clear_stage(rt=0.5)
        two = (("a", "b"), ("c", "d"))
        p2 = NumSquare(two, (-3.7, 0.7), s=1.15, gap=0.13, fs=46, fmt=str)
        d2 = NumSquare(two, (2.9, 0.7), s=1.15, gap=0.13, fs=46, fmt=str)
        p2_lab = line_txt("permanent", fs=30, color=PERM_C).next_to(p2.boxes, UP, buff=0.3)
        d2_lab = line_txt("determinant", fs=30, color=DET_C).next_to(d2.boxes, UP, buff=0.3)
        p2_f = Text("a d  +  b c", font_size=40, color=PERM_C).move_to([-3.7, -1.6, 0])
        self.cue("For two by two")
        self.play(FadeIn(p2.boxes), *[FadeIn(m) for m in p2.all_labels()], FadeIn(p2_lab), run_time=0.6)
        self.play(FadeIn(p2_f, shift=UP * 0.1), run_time=0.4)
        self.idle = self.scan([self.outline(p2_f, 0.1)], color=PERM_C, per=1.0)
        self.cue("flip one sign")
        self.play(TransformFromCopy(p2.boxes, d2.boxes), *[TransformFromCopy(a_, b_) for a_, b_ in
                  zip(p2.all_labels(), d2.all_labels(), strict=True)], FadeIn(d2_lab), run_time=0.7)
        nb = Text("−b", font_size=46, color=INK, t2c={"−": MINUS_C}).move_to(d2.pos[0][1]).set_z_index(2)
        self.play(*swap_anims(d2.labels[0][1], nb, rt=0.5), burst(d2.pos[0][1], MINUS_C, r0=0.3, r1=0.9), run_time=0.6)
        d2.labels[0][1] = nb
        self.idle = self.scan([d2.box(0, 1)], color=MINUS_C, per=0.8)
        self.cue("is the determinant")
        d2_f = Text("a d  −  (−b) c  =  a d  +  b c", font_size=40, color=DET_C, t2c={"(−b)": MINUS_C})
        d2_f.move_to([2.9, -1.6, 0])
        clamp_width(d2_f, 6.4)
        self.play(FadeIn(d2_f, shift=UP * 0.1), run_time=0.6)
        same = VGroup(p2_f, d2_f)
        self.play(ripple(same, color=VAR_C), run_time=0.8)
        self.idle = self.scan([self.outline(p2_f, 0.1), self.outline(d2_f, 0.1)], color=VAR_C, per=0.9)
        self.hold()
        self.idle = None

        # -- beat 3: three by three: signs never suffice ----------------------- #
        self.voice(V["d3"])
        self.clear_stage(rt=0.5)
        sq = NumSquare(D.NAMES, SQ_CENTER, s=SQ_CELL, gap=SQ_GAP, fs=44, fmt=str)
        signs = [[1] * 3 for _ in range(3)]
        for i in range(3):
            for j in range(3):
                sq.labels[i][j] = self.sign_label(sq, i, j, 1)
        tiles = [Tile(p, D.M, (TILE_X[k % 3], TILE_Y[k // 3] - 0.35)) for k, p in enumerate(D.PICKS)]

        def term_sign(t):
            return D.sign(t.pick) * int(np.prod([signs[i][t.pick[i]] for i in range(3)]))

        def tile_badge(t):
            sg = term_sign(t)
            b = line_txt("+" if sg > 0 else "−", fs=46, color=INK if sg > 0 else MINUS_C, weight="BOLD")
            return b.move_to(t.grid.get_left() + LEFT * 0.42)

        for t in tiles:
            t.badge = tile_badge(t)
        minus = Tally("minus signs", MINUS_C, 3, TALLY_L, TALLY_R, TALLY_Y[0])
        need = line_txt("the permanent needs 0", fs=24, color=MUTED)
        put(need, TALLY_L, TALLY_Y[1])
        self.cue("no choice of signs")
        self.play(FadeIn(sq.boxes), *[FadeIn(m) for m in sq.all_labels()], run_time=0.5)
        self.play(LaggedStart(*[AnimationGroup(FadeIn(t.grid), FadeIn(t.badge)) for t in tiles], lag_ratio=0.1),
                  FadeIn(minus.label), FadeIn(minus.value), FadeIn(need), run_time=0.9)
        self.idle = self.scan([self.outline(VGroup(t.badge, t.grid), 0.1) for t in tiles], color=INK, per=0.5)
        self.cue("Each number sits")
        self.idle = None
        ring = sq.ring(0, 0, PICK_C, 6)
        two_t = [t for t in tiles if t.pick[0] == 0]
        self.play(FadeIn(ring, scale=1.15), *[glow(SurroundingRectangle(t.grid, buff=0.08), PICK_C, rt=1.0) for t in two_t],
                  run_time=1.0)
        self.cue("so a flip", ambient=self.scan([self.outline(t.grid, 0.08) for t in two_t], color=PICK_C, per=0.5))
        self.play(FadeOut(ring), run_time=0.2)
        for (i, j), count in zip(D.FLIP_WALK, D.WALK_WRONG[1:], strict=True):
            signs[i][j] = -signs[i][j]
            new_l = self.sign_label(sq, i, j, signs[i][j])
            anims = swap_anims(sq.labels[i][j], new_l, rt=0.4) + [burst(sq.pos[i][j], MINUS_C, r0=0.3, r1=0.8)]
            sq.labels[i][j] = new_l
            for t in tiles:
                if t.pick[i] == j:
                    nb = tile_badge(t)
                    anims += swap_anims(t.badge, nb, rt=0.4)
                    t.badge = nb
            anims += minus.set(count, rt=0.4)
            self.play(*anims, run_time=0.5)
            assert sum(1 for t in tiles if term_sign(t) < 0) == count
            self.wait(0.35 if not self.pace.quick else 0.05)
        self.cue("never zero", ambient=lambda rt: [Indicate(minus.value, color=MINUS_C, scale_factor=1.3, run_time=rt)])
        st = stamp("all 512 patterns: never 0", MINUS_C, fs=26).move_to([2.65, -2.62, 0])
        self.play(FadeIn(st, scale=1.3), run_time=0.5)
        self.idle = self.scan([self.outline(VGroup(t.badge, t.grid), 0.1) for t in tiles if term_sign(t) < 0],
                              color=MINUS_C, per=0.55)
        self.hold()
        self.idle = None

        # -- beat 4: a seven by seven determinant ------------------------------ #
        self.voice(V["d4"])
        self.clear_stage(rt=0.5)
        small = NumSquare(D.NAMES, (-5.25, 0.55), s=0.72, gap=0.09, fs=32, fmt=str)
        s_lab = line_txt("3 × 3", fs=24, color=MUTED).next_to(small.boxes, UP, buff=0.25)
        g = D.G3["entries"]
        big_vals = [["" if e is None else ("1" if e[0] == "1" else D.NAMES[e[1]][e[2]]) for e in row] for row in g]
        big = NumSquare(big_vals, (0.95, 0.3), s=0.56, gap=0.07, fs=27, fmt=str)
        for i in range(7):
            for j in range(7):
                e = g[i][j]
                if e is not None:
                    col = VAR_C if e[0] == "x" else MUTED
                    big.labels[i][j] = big.make_label(i, j, big_vals[i][j], color=col)
                    # an entry's cell is outlined in its colour; a constant's cell is filled grey
                    if e[0] == "x":
                        big.box(i, j).set_stroke(VAR_C, 2)
                    else:
                        big.box(i, j).set_fill("#262D3A", 1).set_stroke(MUTED, 1.5)
        b_lab = line_txt("7 × 7", fs=24, color=MUTED).next_to(big.boxes, UP, buff=0.18)
        entries = [big.labels[i][j] for i in range(7) for j in range(7) if g[i][j] is not None]
        self.cue("A bigger square")
        self.play(FadeIn(small.boxes), *[FadeIn(m) for m in small.all_labels()], FadeIn(s_lab), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(b, scale=0.8) for b in big.boxes], lag_ratio=0.01), FadeIn(b_lab), run_time=0.8)
        self.idle = self.scan(list(small.boxes), color=PERM_C, per=0.3)
        self.cue("seven by seven")
        self.play(LaggedStart(*[FadeIn(m, scale=1.3) for m in entries], lag_ratio=0.05), run_time=1.2)
        lit_boxes = [big.box(i, j) for i in range(7) for j in range(7) if g[i][j] is not None]
        self.idle = self.scan(lit_boxes, color=VAR_C, per=0.22)
        self.cue("equals the three")
        anims = []
        for i in range(3):
            for j in range(3):
                anims += small.set(i, j, D.M[i][j], color=INK, rt=0.5)
        for i in range(7):
            for j in range(7):
                e = g[i][j]
                if e is not None and e[0] == "x":
                    anims += big.set(i, j, D.M[e[1]][e[2]], color=VAR_C, rt=0.5)
        self.play(LaggedStart(*anims, lag_ratio=0.01), run_time=0.9)
        pv = VGroup(line_txt("permanent", fs=26, color=PERM_C), line_txt(num(D.PERM), fs=46, color=PERM_C, weight="BOLD"))
        pv.arrange(DOWN, buff=0.15).next_to(small.boxes, DOWN, buff=0.45)
        det7 = int(D.det_exact(D.grenet_eval(g, D.M)))
        assert det7 == D.PERM
        dv = VGroup(line_txt("determinant", fs=26, color=DET_C), line_txt(num(det7), fs=46, color=DET_C, weight="BOLD"))
        dv.arrange(DOWN, buff=0.15).move_to([5.45, 0.3, 0])
        self.play(FadeIn(pv, shift=UP * 0.1), FadeIn(dv, shift=UP * 0.1), run_time=0.6)
        self.play(ripple(pv[1], dv[1], color=VAR_C), run_time=0.8)
        self.cue("no smaller square")
        least = line_txt("no smaller square works, with real or complex numbers", fs=22, color=MUTED)
        least.next_to(big.boxes, DOWN, buff=0.3)
        self.play(FadeIn(least, shift=UP * 0.1), run_time=0.5)
        self.hold(extra=1.0)
        self.idle = None

        # -- beat 5: fifteen, thirty-one ... ----------------------------------- #
        self.voice(V["d5"])
        self.clear_stage(rt=0.5)
        specs = ((3, 0.21, 0.035), (4, 0.152, 0.024), (5, 0.104, 0.013))
        grids, labels = [], []
        for n, cs, gp in specs:
            grids.append(self.type_grid(n, cs, gp))
            labels.append(line_txt(f"{n} × {n}  →  {D.G_SIZES[n]} × {D.G_SIZES[n]}", fs=26, color=INK))
        row = Group(*grids).arrange(RIGHT, buff=0.95, aligned_edge=DOWN).move_to([0, 0.15, 0])
        for gr, lab in zip(grids, labels, strict=True):
            lab.next_to(gr, DOWN, buff=0.3)
        key = VGroup(self.key_chip(VAR_C, "an entry"), self.key_chip(MUTED, "1 or −1"), self.key_chip(PANEL, "0"))
        key.arrange(RIGHT, buff=0.5).move_to([0, 2.25, 0])
        self.play(FadeIn(grids[0]), FadeIn(labels[0]), FadeIn(key), run_time=0.6)
        self.idle = self.scan([self.outline(grids[0], 0.06)], color=VAR_C, per=1.0)
        self.cue("fifteen")
        self.play(LaggedStart(*[FadeIn(c, scale=0.5) for c in grids[1]], lag_ratio=0.8 / len(grids[1])), FadeIn(labels[1]),
                  run_time=1.0)
        self.idle = lambda rt: [Succession(*[ApplyWave(gr, amplitude=0.06, run_time=rt / 2) for gr in grids[:2]])]
        self.cue("thirty-one")
        self.play(LaggedStart(*[FadeIn(c, scale=0.5) for c in grids[2]], lag_ratio=0.8 / len(grids[2])), FadeIn(labels[2]),
                  run_time=1.2)
        self.idle = lambda rt: [Succession(*[ApplyWave(gr, amplitude=0.06, run_time=rt / 3) for gr in grids])]
        self.cue("If VP is not VNP")
        self.play(self.keep("If VP ≠ VNP, the smallest such square outgrows every power of n."), run_time=0.6)
        self.settle()
        self.idle = None
        self.wipe()

    def type_grid(self, n, cs, gp):
        """Grenet's square for n x n as cells coloured by what they hold."""
        g = D.GRENET[n]["entries"]
        N = len(g)
        step = cs + gp
        out = VGroup()
        for i in range(N):
            for j in range(N):
                e = g[i][j]
                col = PANEL if e is None else (VAR_C if e[0] == "x" else MUTED)
                b = Square(side_length=cs).set_stroke(FAINT if e is None else col, 0.8).set_fill(col, 1 if e else 1)
                out.add(b.move_to([(j - (N - 1) / 2) * step, ((N - 1) / 2 - i) * step, 0]))
        return out

    def key_chip(self, color, label):
        b = Square(side_length=0.26).set_fill(color, 1).set_stroke(FAINT if color == PANEL else color, 1)
        t = line_txt(label, fs=22, color=MUTED)
        t.next_to(b, RIGHT, buff=0.14)
        return VGroup(b, t)

    # ======================================================================= #
    # 5 · November 2026
    # ======================================================================= #
    def paper(self, name, width):
        img = ImageMobject(str(HERE / "assets" / name)).scale_to_fit_width(width)
        frame = Rectangle(width=img.width + 0.08, height=img.height + 0.08).set_stroke(FAINT, 2).set_fill(opacity=0)
        return img, frame

    def mark(self, img, u0, v0, u1, v1, color=CLAIM_C):
        """A box over the image at relative coordinates (u right, v down)."""
        tl = img.get_corner(UL)
        w, h = img.width, img.height
        r = Rectangle(width=(u1 - u0) * w, height=(v1 - v0) * h).set_stroke(color, 4).set_fill(color, 0.12)
        return r.move_to(tl + np.array([(u0 + u1) / 2 * w, -(v0 + v1) / 2 * h, 0])).set_z_index(3)

    def scene_claim(self):
        self.chapter("5 · November 2026", CLAIM_C, NOTES[4])

        # -- beat 1: two papers, one day --------------------------------------- #
        self.voice(V["c1"])
        a_img, a_fr = self.paper("anthropic_abstract.jpg", 6.25)
        o_img, o_fr = self.paper("openai_abstract.jpg", 6.0)
        a_img.move_to([-3.4, 0.3, 0])
        o_img.move_to([3.45, 0.3, 0]).align_to(a_img, UP)
        a_fr.move_to(a_img)
        o_fr.move_to(o_img)
        a_meta = line_txt("23 Nov 2026 · 70 pages · with a Lean proof", fs=22, color=MUTED).next_to(a_fr, DOWN, buff=0.22)
        o_meta = line_txt("23 Nov 2026 · with a Lean proof", fs=22, color=MUTED).next_to(o_fr, DOWN, buff=0.22)
        date = line_txt("23 November 2026", fs=34, color=CLAIM_C, weight="BOLD").move_to([0, 2.45, 0])
        self.play(FadeIn(date, shift=DOWN * 0.15), run_time=0.6)
        self.idle = lambda rt: [Indicate(date, color=CLAIM_C, scale_factor=1.08, run_time=rt)]
        self.cue("Anthropic posted")
        self.play(FadeIn(a_img, shift=UP * 0.15), FadeIn(a_fr, shift=UP * 0.15), run_time=0.7)
        self.play(FadeIn(a_meta), run_time=0.4)
        self.idle = lambda rt: [Indicate(a_meta, color=CLAIM_C, scale_factor=1.06, run_time=rt)]
        self.cue("credited to Claude")
        m_auth = self.mark(a_img, 0.4, 0.17, 0.6, 0.34)
        self.play(FadeIn(m_auth, scale=1.1), run_time=0.4)
        self.idle = self.scan([m_auth], color=CLAIM_C, per=0.9)
        self.cue("over every field")
        m_title = self.mark(a_img, 0.24, 0.02, 0.76, 0.13)
        self.play(FadeOut(m_auth), FadeIn(m_title, scale=1.1), run_time=0.4)
        self.idle = self.scan([m_title], color=CLAIM_C, per=0.9)
        self.cue("The same day")
        self.play(FadeOut(m_title), FadeIn(o_img, shift=UP * 0.15), FadeIn(o_fr, shift=UP * 0.15), run_time=0.7)
        self.play(FadeIn(o_meta), run_time=0.4)
        self.idle = self.scan([a_fr, o_fr], color=CLAIM_C, per=1.0)
        self.hold()
        self.idle = None

        # -- beat 2: the bound ----------------------------------------------------- #
        self.voice(V["c2"])
        self.play(FadeOut(o_img), FadeOut(o_fr), FadeOut(o_meta), FadeOut(a_meta), FadeOut(date), run_time=0.4)
        self.play(Group(a_img, a_fr).animate.scale(1.3).move_to([0, 0.2, 0]), run_time=0.7)
        m_bound = self.mark(a_img, 0.47, 0.455, 0.607, 0.535)
        self.idle = self.scan([a_fr], color=CLAIM_C, per=1.2)
        self.cue("needs more than")
        self.play(FadeIn(m_bound), run_time=0.4)
        self.idle = self.scan([m_bound], color=CLAIM_C, per=0.8)
        self.cue("m to the power")
        formula = self.bound_formula().move_to([0, 2.3, 0])
        f_note = line_txt("for some fixed c > 0 and every large m; also over every field where 1 + 1 ≠ 0",
                          fs=19, color=MUTED).move_to([0, 1.56, 0])
        assert f_note.body.get_top()[1] < formula.get_bottom()[1] - 0.04
        self.play(FadeOut(a_img), FadeOut(a_fr), FadeOut(m_bound), FadeIn(formula, shift=DOWN * 0.1), run_time=0.7)
        ch = LogChart(left=-4.7, bottom=-2.6, w=9.9, h=3.85, x0=2, x1=1500, ymax=11.5, xlog=True)
        axes = ch.axes()
        lines_k = (2, 3, 5, 10)
        hl = VGroup(*[DashedLine(ch.P(2, k), ch.P(1500, k), dash_length=0.08).set_stroke(MUTED, 2, opacity=0.6)
                      for k in lines_k])
        hl_lab = VGroup(*[with_sup("m", str(k), fs=22, color=MUTED).move_to(ch.P(1500, k) + RIGHT * 0.38)
                          for k in lines_k])
        xt = VGroup()
        for L in (10, 100, 1000):
            px = float(ch.X(L))
            xt.add(Line([px, ch.bottom, 0], [px, ch.bottom - 0.08, 0]).set_stroke(MUTED, 2))
            xt.add(with_sup("m = 2", str(L), fs=19, color=MUTED).move_to([px, ch.bottom - 0.32, 0]))
        self.play(Create(axes), LaggedStart(*[Create(h_) for h_ in hl], lag_ratio=0.15), FadeIn(hl_lab), FadeIn(xt),
                  run_time=1.0)
        self.idle = self.scan([self.outline(formula.exponent, 0.06)], color=CLAIM_C, per=0.9)
        self.cue("the cube root")
        self.play(Indicate(formula.exponent, color=CLAIM_C, scale_factor=1.15), run_time=0.8)
        self.cue("for some fixed c")
        self.play(FadeIn(f_note, shift=UP * 0.08), run_time=0.5)
        self.hold()
        self.idle = None

        # -- beat 3: the exponent keeps growing ------------------------------------ #
        self.voice(V["c3"])
        Ls = np.logspace(np.log10(2), np.log10(1500), 400)
        assert 1500 ** (1 / 3) < 11.5
        claim = ch.curve(Ls, Ls ** (1 / 3), CLAIM_C, 6)
        c_note = line_txt("drawn with c = 1: the paper proves some c > 0", fs=18, color=MUTED)
        c_note.move_to(ch.P(2.6, 10.6) + RIGHT * c_note.width / 2)
        rider = Holder(u=0.0)  # the dot moves evenly on the log axis: L = 2 * 750^u

        def at_u(u):
            L = 2 * 750**u
            return ch.P(L, L ** (1 / 3))

        dot = glow_dot(CLAIM_C, r=0.09)
        dot.add_updater(lambda m: m.move_to(at_u(rider.u)))
        self.cue("keeps growing")
        self.add(dot)
        crossings = [k**3 for k in lines_k]
        t_total = self.span("Before this", floor=3.0, cap=6.0)
        flashes = [Succession(Wait(t_total * np.log(L / 2) / np.log(750)), Indicate(hl[i], color=CLAIM_C, scale_factor=1.0,
                   run_time=0.6)) for i, L in enumerate(crossings) if L < 1500]
        self.play(Create(claim, rate_func=linear), Tween(rider, u=1.0, rate_func=linear, run_time=t_total),
                  *[FadeIn(c_note)], *flashes, run_time=t_total)
        self.cue("Before this")
        old = DashedVMobject(ch.curve(Ls, 2 + np.log2(Ls) / Ls, INK, 4), num_dashes=70, dashed_ratio=0.55)
        o_lab = with_sup("before: nothing proven above m", "2", fs=22, color=INK, tail=" log m")
        o_lab.move_to(ch.P(40, 2.0) + DOWN * 0.42)
        self.play(Create(old), FadeIn(o_lab), run_time=1.0)
        self.idle = lambda rt: [ShowPassingFlash(claim.copy().set_stroke(INK, 7), time_width=0.35, run_time=rt)]
        self.hold()
        self.idle = None
        dot.clear_updaters()

        # -- beat 4: the Lean statement --------------------------------------------- #
        self.voice(V["c4"])
        self.clear_stage(rt=0.5)
        lean = [
            (0, "/-- The permanent of the generic `m × m` matrix. -/"),
            (0, "noncomputable def perm (F : Type u) [CommSemiring F]"),
            (2, "(m : ℕ) : MvPolynomial (Fin m × Fin m) F :="),
            (1, "∑ σ : Equiv.Perm (Fin m), ∏ i, X (σ i, i)"),
            (0, ""),
            (0, "/-- **VP ≠ VNP**: over every field VP is a proper"),
            (2, "subset of VNP. -/"),
            (0, "def Separation : Prop :="),
            (1, "∀ (F : Type u) [Field F], VP F ⊂ VNP F"),
        ]
        table = {"noncomputable": KW, "def": KW, "Prop": KW, "perm": FUNC, "Separation": FUNC, "∑": PERM_C, "∏": PICK_C,
                 "VP F": DET_C, "VNP F": PERM_C, "⊂": MINUS_C}
        panel, lines = code_panel(lean, table, title="Statement.lean · anthropics/formal-math · vp-vnp", target_w=8.6,
                                  target_h=4.6, comment="/-")
        cont = lines[6]  # "subset of VNP. -/": the docstring's second line, set as a comment
        it = txt(lean[6][1], fs=CODE_FS, color=COMMENT, font=MONO, slant=ITALIC)
        it.scale(cont.height / it.height if it.height else 1).move_to(cont, aligned_edge=LEFT)
        panel.code.remove(cont)
        panel.code.add(it)
        lines[6] = it
        panel.move_to([-1.35, 0.15, 0])
        self.cue("Both proofs")
        self.play(FadeIn(panel, shift=UP * 0.15), run_time=0.8)
        self.idle = self.scan([self.outline(lines[k], 0.05) for k in (1, 3, 7, 8)], color=INK, per=0.8)
        self.cue("Here is the permanent")
        self.focus(panel, lines, [1, 2, 3], color=PICK_C)
        mini = VGroup()
        for k, p in enumerate(D.PICKS):
            t = VGroup()
            for i in range(3):
                for j in range(3):
                    lit = p[i] == j
                    t.add(Square(side_length=0.2).set_stroke(PICK_C if lit else FAINT, 1)
                          .set_fill(PICK_C if lit else PANEL, 0.9 if lit else 1).move_to([j * 0.23, -i * 0.23, 0]))
            mini.add(t)
        mini.arrange_in_grid(rows=2, cols=3, buff=0.32).move_to([5.0, 0.75, 0])
        m_lab = line_txt("∑ over the picks of ∏", fs=22, color=PERM_C).next_to(mini, DOWN, buff=0.3)
        keep_inside(m_lab)
        self.play(LaggedStart(*[FadeIn(t, scale=0.7) for t in mini], lag_ratio=0.12), FadeIn(m_lab), run_time=0.9)
        self.idle = self.scan([self.outline(t, 0.05) for t in mini], color=PICK_C, per=0.4)
        self.cue("the statement they prove")
        self.focus(panel, lines, [7, 8], color=MINUS_C)
        self.idle = self.scan([self.outline(lines[8], 0.06)], color=MINUS_C, per=1.0)
        self.hold()
        self.idle = None

        # -- beat 5: what is checked, and what is not -------------------------------- #
        self.voice(V["c5"])
        self.clear_stage(rt=0.5)
        nodes = [self.node_card("Valiant's conjecture", "VP ≠ VNP, 1979", INK, 0),
                 self.node_card("Statement.lean", "what is claimed, ~100 lines", PICK_C, 0),
                 self.node_card("the proof", "Solution.lean and its files", DET_C, 0)]
        VGroup(*nodes).arrange(RIGHT, buff=1.0).move_to([0, 1.0, 0])
        assert nodes[0].get_left()[0] > -6.76 and nodes[2].get_right()[0] < 6.76, (nodes[0].get_left(), nodes[2].get_right())
        l1 = Line(nodes[0].get_right(), nodes[1].get_left()).set_stroke(MUTED, 3)
        l2 = Line(nodes[1].get_right(), nodes[2].get_left()).set_stroke(MUTED, 3)
        tick = make_tick(GOOD, sw=7, scale=0.5).move_to(l2.get_center() + UP * 0.5)
        q = Text("?", font_size=60, color=AMBER, weight="BOLD").move_to(l1.get_center() + UP * 0.5)
        k_note = VGroup(line_txt("Lean's kernel and a second checker", fs=21, color=MUTED),
                        line_txt("accept every step (Anthropic)", fs=21, color=MUTED)).arrange(DOWN, buff=0.1)
        k_note.move_to([l2.get_center()[0], nodes[2].get_bottom()[1] - 0.62, 0])
        q_note = VGroup(line_txt("does it say the same thing?", fs=21, color=MUTED),
                        line_txt("judged by AI readers only", fs=21, color=MUTED)).arrange(DOWN, buff=0.1)
        q_note.move_to([l1.get_center()[0], nodes[0].get_bottom()[1] - 0.62, 0])
        self.play(LaggedStart(*[FadeIn(n, shift=UP * 0.1) for n in nodes], lag_ratio=0.2), run_time=0.8)
        self.play(Create(l2), FadeIn(tick, scale=1.4), FadeIn(k_note), run_time=0.6)
        back = Line(l2.get_end(), l2.get_start())

        def checks(rt, extra=()):
            k = max(1, int(rt / 0.9))
            out = [LaggedStart(*[Travel(glow_dot(GOOD, r=0.08), back, run_time=0.9, rate_func=linear) for _ in range(k)],
                               lag_ratio=1.0, run_time=rt)]
            for f in extra:
                r = f(rt)
                out += r if isinstance(r, list) else [r]
            return out

        self.idle = checks
        self.cue("no computer checks")
        self.play(Create(l1), FadeIn(q, scale=1.4), FadeIn(q_note), run_time=0.6)
        self.idle = lambda rt: checks(rt, (lambda r: Indicate(q, color=AMBER, scale_factor=1.3, run_time=r),))
        self.cue("Anthropic says")
        human = line_txt("Anthropic: no human mathematician has checked the proof", fs=26, color=INK)
        human.move_to([0, -1.75, 0])
        self.play(FadeIn(human, shift=UP * 0.1), run_time=0.5)
        self.cue("as of November")
        status = line_txt("independent checks published by 28 Nov 2026: none", fs=26, color=AMBER)
        status.move_to([0, -2.4, 0])
        self.play(FadeIn(status, shift=UP * 0.1), run_time=0.5)
        self.cue("has been published")
        self.play(self.keep("Claimed and machine-checked. No human check published yet."), run_time=0.6)
        self.hold()

        # -- beat 6: if it holds ------------------------------------------------------ #
        self._cap = None  # the takeaway caption of beat 5 stays to the end
        self.voice(V["c6"])
        reprise = VGroup()
        for k, p in enumerate(D.PICKS):
            t = VGroup()
            for i in range(3):
                for j in range(3):
                    lit = p[i] == j
                    t.add(Square(side_length=0.15).set_stroke(PICK_C if lit else FAINT, 1)
                          .set_fill(PICK_C if lit else PANEL, 0.9 if lit else 1).move_to([j * 0.17, -i * 0.17, 0]))
            sg = D.SIGNS[k]
            b = line_txt("+" if sg > 0 else "−", fs=32, color=INK if sg > 0 else MINUS_C, weight="BOLD")
            b.next_to(t, LEFT, buff=0.14)
            reprise.add(VGroup(b, t))
        reprise.arrange(RIGHT, buff=0.42).move_to([1.6, 2.4, 0])
        self.cue("the signs truly matter")
        self.play(LaggedStart(*[FadeIn(r, shift=DOWN * 0.1) for r in reprise], lag_ratio=0.12), run_time=0.9)
        open_tag = pill("P vs NP: still open", MUTED, fs=22, weight="NORMAL")
        open_tag.move_to([-4.75, 2.4, 0])
        self.cue("P versus NP")
        self.play(FadeIn(open_tag, scale=1.15), run_time=0.5)
        minus_marks = [self.outline(r, 0.06) for r in reprise[3:]]
        self.idle = lambda rt: checks(rt, (self.scan(minus_marks, color=MINUS_C, per=0.5),
                                           lambda r: Indicate(q, color=AMBER, scale_factor=1.3, run_time=r)))
        self.settle()
        self.idle = None
        self.wipe()

    def node_card(self, title, sub, color, x):
        t = line_txt(title, fs=27, color=color, weight="BOLD")
        s_ = line_txt(sub, fs=20, color=MUTED)
        g = VGroup(t, s_).arrange(DOWN, buff=0.16)
        box = RoundedRectangle(width=max(3.0, g.width + 0.4), height=1.55, corner_radius=0.16)
        box.set_stroke(color, 2.5).set_fill(PANEL, 1)
        card = VGroup(box, g.move_to(box))
        return card.move_to([x, 1.0, 0])

    def bound_formula(self):
        """more than m^(c (log2 m)^(1/3)) gates, without LaTeX."""
        a = line_txt("more than  m", fs=50, color=INK)
        e1 = txt("c · (log₂ m)", fs=30, color=CLAIM_C)
        e1.next_to(a.body, RIGHT, buff=0.06).align_to(a.body, UP).shift(UP * 0.22)
        e2 = txt("1/3", fs=21, color=CLAIM_C)
        e2.next_to(e1, RIGHT, buff=0.04).align_to(e1, UP).shift(UP * 0.13)
        b = line_txt("gates", fs=50, color=INK)
        b.next_to(e2, RIGHT, buff=0.22)
        align_baselines(a, b)
        g = VGroup(a, e1, e2, b)
        g.exponent = VGroup(e1, e2)
        return g

class Intro(_Base):
    def construct(self):
        self.over_card(V["intro"])
        self.play_intro()


class Signs(_Base):
    def construct(self):
        self.scene_signs()


class Shortcut(_Base):
    def construct(self):
        self.scene_shortcut()


class Valiant(_Base):
    def construct(self):
        self.scene_valiant()


class Disguise(_Base):
    def construct(self):
        self.scene_disguise()


class Claim(_Base):
    def construct(self):
        self.scene_claim()


class Outro(_Base):
    def construct(self):
        self.play_outro()


class VPvsVNPFilm(_Base):
    def construct(self):
        self.play_all()
