"""The Riemann Hypothesis: primes, zeros, and one line.

A short film made to be narrated, for viewers with no mathematics beyond school.
It follows one thread: the primes look random, Riemann found a function whose
zeros control them, he guessed where all those zeros sit, and in November 2026 a
proof of that guess was checked by machine.

STORYBOARD (question | hero visual | what moves | takeaway)

    1 Primes      what is there to explain?   the numbers 1 to 100 as a grid, beside
                  the prime staircase | the primes light up; a cursor sweeps the
                  grid while the staircase climbs in step (25 steps); the view zooms
                  out to a million, the steps melt into a curve, Gauss's curve is
                  drawn over it (78,628 against 78,498); an inset shows the steps up
                  close | "Up close, they look random. From far away, a smooth curve."
    2 Zeta        what did Riemann use?       zeta(s) = 1 + 1/2^s + 1/3^s + ..., then
                  two bars on one scale | the formula is written term by term; at
                  s = 2 the top bar adds 1, 1/4, 1/9 ... and settles on 1.6449; the
                  bottom bar multiplies one factor per prime and lands on the same
                  gold mark | "Euler: zeta is built from the primes."
    3 Zeros       where are the zeros?        two planes: what goes in, what comes out
                  (the sum only works for some s; Riemann extended zeta, 1 is the one
                  point with no value) | a probe circles s = 2 and its image loops on
                  the right; the easy zeros -2, -4, -6 land on 0; the plane stretches
                  upward, the band
                  0 < Re < 1 and the line 1/2 appear; the probe walks up the line and
                  the real curve zeta(1/2 + it) loops through 0 at 14.13, 21.02,
                  25.01 ...; counting every zero in the band below 50 gives the same ten |
                  "Every zero in the band, up to height 50, sits on the line."
    4 Hypothesis  why does it matter?         the column of the first 100 zeros, beside
                  the prime staircase | the column fills with 100 zeros; Riemann's
                  formula adds one wave per zero and its curve climbs the staircase
                  (1, 10, 100 zeros, each zero lighting up as its wave is added); then
                  the first zero's wave against the same zero moved off the line |
                  "On the line, the waves grow as slowly as they can."
    5 Proof       is it true?                 a timeline 1859 to 2026, the column, the
                  Lean statement | the years light up; the column fills to twelve
                  trillion checked zeros and stays open above; Mathlib's definition
                  appears and each clause lights with its picture; the certification
                  | "Verified by machine. Understanding it comes next."

Motif: **the line at 1/2 with its zeros** (scenes 3 to 5) and **the prime
staircase** (scenes 1 and 4). Gold is a prime, mint a zero, lilac the line,
sky blue what zeta gives back, amber the probe.

What is real: every number. Primes by a sieve, Gauss's li(x), zeta and its zeros
from mpmath (``bake.py``, checked against Odlyzko's table), Riemann's explicit
formula with the real first 100 zeros (``data/waves.npz``), the Platt and
Trudgian bound, the Lean statement copied from Mathlib. Drawn for the film: the
plane of scene 3 is stretched upward once it shows heights up to 52 (said on
screen), and the zero at 0.8 in scene 4 is a "what if". ``data.py`` checks it all
at import.

Scenes render alone (``./render.sh zeros --quick --check``) or stitched
(``./render.sh``). Pacing: a narrator at ``RH_WPS`` words a second (2.6);
``RH_QUICK`` collapses the holds.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np
from manimx import *

import data as D

# ---- the film's colour language --------------------------------------------- #
PRIME_C = GOLD  # a prime, the staircase
CURVE_C = SKY  # what zeta gives back; the smooth curves
ZERO_C = MINT  # a zero of zeta
LINE_C = LILAC  # the line at real part 1/2
PROBE_C = AMBER  # the point being fed to zeta
WHATIF_C = BAD  # the zero that is not on the line (hypothetical)

# One source line per scene: what is real in that picture.
NOTES = [
    "Prime counts by a sieve to one million. Gauss's curve: li(x) (Gauss, letter to Encke, 1849).",
    "Riemann (1859); Euler (1737). Sums to 100,000 terms; products over the first 5,000 primes.",
    "Values of zeta and its zeros: mpmath, matching Odlyzko's tables. Tall plane: heights squeezed.",
    "Riemann's explicit formula with the first 100 real zeros. The zero at 0.8 is a what-if.",
    "Platt & Trudgian (2021). Alpöge, 20 Nov 2026. Lean FRO & Mathlib Initiative, 21 Nov 2026.",
]
assert all(len(n) <= 100 for n in NOTES), [len(n) for n in NOTES]

V = {  # the narration, one line per beat
    "intro": "In 1859, Bernhard Riemann made a guess that holds the key to how the primes are "
    "spread out. It became the most famous open problem in mathematics.",
    "p1": "Primes are whole numbers above one, divisible only by one and themselves: two, "
    "three, five, seven, eleven. They are the atoms of arithmetic.",
    "p2": "Count them as you go, and each prime adds a step to a staircase: twenty-five "
    "steps below one hundred, at uneven gaps.",
    "p3": "Zoom out to a million, and the steps melt into a smooth curve. "
    "Gauss guessed its shape as a teenager.",
    "p4": "His curve is off by only a hundred and thirty primes, out of seventy-eight "
    "thousand. Up close, they look random. From far away, smooth.",
    "z1": "Riemann's 1859 paper rests on one function, zeta: one, plus one over two to the "
    "s, plus one over three to the s, and so on, forever.",
    "z2": "Put in s equals two. The terms shrink, a quarter, a ninth, a sixteenth, and the "
    "total settles on one point six four four nine.",
    "z3": "Euler found a second road to the same number: multiply one factor for each "
    "prime, two, three, five, seven, and so on. Same total. The primes are built into zeta.",
    "s1": "The sum only works for some s, but Riemann extended zeta to a whole plane of "
    "numbers. Feed it any point except one, and a point comes out.",
    "s2": "Where the output is exactly zero, we have a zero. Some are easy: minus two, "
    "minus four, minus six, and so on.",
    "s3": "All the others hide in a narrow band between zero and one, "
    "around the line where the real part is one half.",
    "s4": "Walk up that line and watch the output. Each pass through zero is a zero: at "
    "height fourteen point one, then twenty-one, then twenty-five.",
    "s5": "Count every zero in the band up to height fifty, and you find exactly these "
    "ten. Every one sits on the line.",
    "h1": "The Riemann hypothesis says all the zeros in the band, infinitely many, "
    "sit exactly on that line.",
    "h2": "Why care? Riemann wrote the prime staircase as a smooth curve, "
    "plus one wave for every zero.",
    "h3": "Add the first zero's wave, and the curve bends. With ten, it finds the steps. "
    "With a hundred, it climbs them.",
    "h4": "Where a zero sits sets how fast its wave grows. On the line, the waves grow as "
    "slowly as they can. A zero off the line would make a far bigger wave, and the primes "
    "would stray much further from their curve.",
    "f1": "For a hundred and sixty-seven years, no one could prove it. Hilbert listed it "
    "in 1900; in 2000, the Clay Institute offered a million dollars.",
    "f2": "Computers checked over twelve trillion zeros, all on the line. "
    "But checking is not proving.",
    "f3": "On the twentieth of November 2026, Levent Alpöge, an Anthropic mathematician "
    "working with Claude, released a proof in Lean, a language where a computer checks every step.",
    "f4": "Its statement is the one in Mathlib, Lean's library of mathematics: if zeta of s "
    "is zero, s is not an easy zero, and s is not one, then its real part is one half.",
    "f5": "The next day, the teams behind Lean and Mathlib certified it: seventeen million "
    "lines, checked by Lean's own kernel and by several other checkers.",
    "f6": "As of November twenty-eighth, it has not been refereed, and no complete "
    "human-readable proof exists yet. Mathematicians are now working through it.",
}

PRIME_SET = set(D.SMALL_PRIMES)


def mns(s):
    """A real minus sign in printed numbers."""
    return s.replace("-", "−")


def lerp(a, b, t):
    return a + (b - a) * t


class Holder(Shared):
    """Plain numbers that ``Tween`` animates and painters read."""

    def __init__(self, **kw):
        for k, v in kw.items():
            setattr(self, k, float(v))


def poly(xs, ys, color, width=4.0, opacity=1.0):
    """A polyline through frame points (an empty mobject for fewer than two)."""
    v = VMobject()
    if len(xs) >= 2:
        v.set_points_as_corners(np.column_stack([xs, ys, np.zeros(len(xs))]))
    return v.set_stroke(color, width, opacity=opacity).set_fill(opacity=0)


def readout(text_fn, place, fs=26, color=INK, weight="NORMAL"):
    """A line of text redrawn from ``text_fn()`` every frame, placed by ``place``."""

    def build():
        m = line_txt(text_fn(), fs=fs, color=color, weight=weight)
        place(m)
        return m

    return always_redraw(build)


def at_left(x, y):
    """Place a ``line_txt`` with its left edge at x and its middle at y."""
    return lambda m: m.move_to([x + m.width / 2, y, 0])


def burst(pt, color, r0=0.08, r1=0.45, rt=0.6, width=4):
    """A ring that grows and fades at ``pt``: "here, now"."""
    ring = Circle(radius=r0).set_stroke(color, width).set_fill(opacity=0).move_to(pt)
    return Succession(
        FadeIn(ring, run_time=0.04),
        ring.animate(run_time=rt, rate_func=rate_functions.ease_out_cubic)
        .scale(r1 / r0)
        .set_stroke(opacity=0),
        FadeOut(ring, run_time=0.01),
    )


def zero_dot(r=0.07, color=ZERO_C, phase=0.0):
    """A zero: a bright core in a halo that breathes, so a waiting frame still lives."""
    d = glow_dot(color, r=r)
    d.phase, d.clock = phase, 0.0  # not ``t``: the column keeps each zero's height there

    def breathe(m, dt):
        m.clock += dt
        v = 0.5 + 0.5 * np.sin(2.2 * m.clock + m.phase)
        m[0].set_fill(opacity=m.base * (0.07 + 0.1 * v))
        m[1].set_fill(opacity=m.base * (0.16 + 0.12 * v))

    d.base = 1.0
    d.add_updater(breathe)
    return d


def tick_label(s, fs=18, color=MUTED):
    return line_txt(mns(s), fs=fs, color=color)


class _Base(NarratedMixin, Scene):
    pace = Pace.from_env("RH", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "The Riemann Hypothesis"
    SUBTITLE = "Primes, zeros, and one line"
    TAGLINE = "from Riemann's 1859 guess to a proof checked by machine"
    RECAP = "Every zero in the band on one line: verified in Lean, November 2026."
    RULE_COLOR = LINE_C
    TRACE_ENV = "RH_TRACE"
    WPS = float(os.environ.get("RH_WPS", 2.6))
    VO_PAD = 0.7
    SCENES = ("primes", "zeta", "zeros", "hypothesis", "proof")

    def intro_emblem(self):
        """The line at 1/2 with three zeros on it."""
        ln = DashedLine([0, -0.32, 0], [0, 0.32, 0], dash_length=0.06).set_stroke(LINE_C, 3)
        dots = VGroup(*[Dot([0, y, 0], radius=0.05, color=ZERO_C) for y in (-0.18, 0.02, 0.2)])
        pad = Rectangle(width=0.4, height=0.1).set_stroke(opacity=0).set_fill(opacity=0)
        g = VGroup(ln, dots)
        return VGroup(g, pad.next_to(g, RIGHT, buff=0))

    def chapter(self, label, color, note):
        self.header(label, color)
        foot = self.note(note)
        self.play(FadeIn(foot), run_time=0.4)

    def reveal(self, live, rt=0.5, **kw):
        """Fade in a redrawn mobject (``always_redraw``) through a still copy."""
        still = live.copy()
        still.clear_updaters()
        self.play(FadeIn(still, **kw), run_time=rt)
        self.remove(still)
        self.add(live)

    # ======================================================================= #
    # 1 · The primes
    # ======================================================================= #
    def scene_primes(self):
        self.chapter("1 · The primes", PRIME_C, NOTES[0])

        # -- the numbers 1 to 100, a cell each ------------------------------ #
        cells = VGroup()
        for n in range(1, 101):
            r, c = divmod(n - 1, 10)
            box = RoundedRectangle(width=0.46, height=0.46, corner_radius=0.06)
            box.set_stroke(FAINT, 1.5).set_fill(PANEL, 1)
            lab = txt(str(n), fs=17, color=MUTED).move_to(box).set_z_index(1)
            cell = VGroup(box, lab).move_to([-6.0 + 0.5 * c, 2.0 - 0.5 * r, 0])
            cell.box, cell.lab, cell.n = box, lab, n
            cells.add(cell)
        lv = Holder(**{f"c{n}": 0.0 for n in D.SMALL_PRIMES})
        sw = Holder(c=0.0)  # the sweep: numbers counted so far

        def paint(g):
            for cell in g:
                n = cell.n
                a = 0.0
                if n in PRIME_SET:
                    a = max(getattr(lv, f"c{n}"), 1.0 if sw.c >= n else 0.0)
                cell.box.set_fill(mix(PANEL, PRIME_C, a), opacity=1)
                cell.box.set_stroke(mix(FAINT, PRIME_C, a))
                cell.lab.set_color(mix(MUTED, BG, a))

        cells.add_updater(paint)
        cursor = Square(0.52).set_stroke(PROBE_C, 4).set_fill(opacity=0)

        def follow(m):
            n = int(np.clip(np.ceil(sw.c), 1, 100))
            m.move_to(cells[n - 1])
            m.set_stroke(opacity=1.0 if 0 < sw.c < 100 else 0.0)

        cursor.add_updater(follow)

        # -- beat 1: the atoms ---------------------------------------------- #
        self.voice(V["p1"])
        home = cells.get_center()
        cells.scale(1.18).move_to([0, -0.25, 0])
        rows = [VGroup(*cells[10 * i : 10 * i + 10]) for i in range(10)]
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in rows], lag_ratio=0.08),
                  run_time=1.4)
        self.remove(*rows)
        self.add(cells)
        for word, n in (("two,", 2), ("three,", 3), ("five,", 5), ("seven,", 7), ("eleven", 11)):
            self.cue(word)
            self.play(Tween(lv, run_time=0.3, **{f"c{n}": 1.0}), burst(cells[n - 1].get_center(), PRIME_C, r0=0.25, r1=0.5, rt=0.5))
        lit = [cells[n - 1] for n in (2, 3, 5, 7, 11)]
        self.hold(ambient=lambda rt: throbs(lit, rt, amp=0.08))

        # -- the staircase view: shrinks from 0..100 to a million ------------ #
        sv = Holder(u=0.0, z=0.0)  # u: the box widens; z: the numbers grow

        def geo():
            left = lerp(-0.6, -5.7, sv.u)
            w = lerp(6.9, 11.9, sv.u)
            x1 = 100 * 10 ** (4 * sv.z)
            y1 = 26 * (86000 / 26) ** sv.z
            return left, -2.55, w, 4.6, x1, y1

        def X(x, g):
            return g[0] + np.asarray(x, dtype=float) / g[4] * g[2]

        def Y(y, g):
            return g[1] + np.asarray(y, dtype=float) / g[5] * g[3]

        def axes_now():
            left, bottom, w, h, _, _ = geo()
            return VGroup(
                Line([left, bottom, 0], [left + w + 0.15, bottom, 0]),
                Line([left, bottom, 0], [left, bottom + h + 0.1, 0]),
            ).set_stroke(MUTED, 2)

        def stair_now():
            g = geo()
            top = min(sw.c, g[4])
            if top <= 0:
                return VMobject()
            n = int(D.prime_count(top))
            if n < 2500:  # every step, exactly
                ps = D.PRIMES[:n].astype(float)
                px = np.concatenate([[0.0], np.repeat(ps, 2), [top]])
                py = np.concatenate([[0.0], np.column_stack([np.arange(n), np.arange(1, n + 1)]).ravel(), [n]])
            else:  # a million: one point per pixel column is finer than a step
                px = np.linspace(0, top, 1800)
                py = D.prime_count(px).astype(float)
            return poly(X(px, g), Y(py, g), PRIME_C, lerp(4, 7, sv.z))

        axes_live = always_redraw(axes_now)
        stair = always_redraw(stair_now)

        def ticks_for(u, z, xs, ys, xfmt, yfmt):
            sv.u, sv.z = u, z
            g = geo()
            out = VGroup()
            for x in xs:
                px = float(X(x, g))
                out.add(Line([px, g[1], 0], [px, g[1] - 0.08, 0]).set_stroke(MUTED, 2))
                out.add(tick_label(xfmt(x)).move_to([px, g[1] - 0.3, 0]))
            for y in ys:
                py = float(Y(y, g))
                out.add(Line([g[0], py, 0], [g[0] - 0.08, py, 0]).set_stroke(MUTED, 2))
                lab = tick_label(yfmt(y))
                out.add(lab.move_to([g[0] - 0.16 - lab.width / 2, py, 0]))
            return out

        ticks_a = ticks_for(0, 0, (25, 50, 75, 100), (5, 10, 15, 20, 25), str, str)
        ylab_a = line_txt("primes counted", fs=20, color=MUTED).move_to([-0.6 + 1.0, 2.35, 0])
        ticks_b = ticks_for(1, 1, (250_000, 500_000, 750_000, 1_000_000), (20_000, 40_000, 60_000, 80_000),
                            lambda v: f"{v:,}", lambda v: f"{v:,}")
        ylab_b = line_txt("primes counted", fs=20, color=MUTED).move_to([-5.7 + 1.0, 2.35, 0])
        sv.u = sv.z = 0.0

        def rpos(row):  # the readouts: lower right of the box, in both states
            x = lerp(2.0, 1.4, sv.u)
            y = lerp(-1.15 - 0.5 * row, -0.55 - 0.5 * row, sv.u)
            return lambda m: m.move_to([x + m.width / 2, y, 0])

        counted = always_redraw(lambda: (lambda m: (rpos(0)(m), m)[1])(
            line_txt(f"numbers counted: {min(sw.c, geo()[4]):,.0f}", fs=22, color=MUTED)))
        found = always_redraw(lambda: (lambda m: (rpos(1)(m), m)[1])(
            line_txt(f"primes: {int(D.prime_count(min(sw.c, geo()[4]))):,}", fs=28, color=PRIME_C, weight="BOLD")))

        # -- beat 2: the staircase, in step with the grid --------------------- #
        self.voice(V["p2"])
        self.play(cells.animate.scale(1 / 1.18).move_to(home), run_time=0.8)
        self.reveal(axes_live, rt=0.4)
        self.play(FadeIn(ticks_a), FadeIn(ylab_a), run_time=0.4)
        self.add(stair, cursor)
        self.reveal(VGroup(counted, found), rt=0.4)
        self.play(Tween(sw, c=100.0, rate_func=linear, run_time=self.span("twenty-five", floor=4.0)))
        self.cue("uneven gaps")
        g0 = geo()

        def gap_mark(a, b, text):
            y = float(Y(int(D.prime_count(a)), g0)) + 0.16
            x0, x1 = float(X(a, g0)), float(X(b, g0))
            br = VGroup(Line([x0, y, 0], [x1, y, 0]), Line([x0, y - 0.07, 0], [x0, y + 0.07, 0]),
                        Line([x1, y - 0.07, 0], [x1, y + 0.07, 0])).set_stroke(INK, 3)
            lab = line_txt(text, fs=18, color=INK).next_to(br, UP, buff=0.08)
            return VGroup(br, lab)

        gaps = VGroup(gap_mark(71, 73, "2 apart"), gap_mark(89, 97, "8 apart"))
        cell_marks = VGroup(*[SurroundingRectangle(cells[n - 1], buff=0.02).set_stroke(INK, 3)
                              for n in (71, 73, 89, 97)])
        self.play(LaggedStart(*[FadeIn(m) for m in gaps], lag_ratio=0.5), FadeIn(cell_marks), run_time=0.8)
        self.hold(ambient=lambda rt: throbs(list(gaps), rt, amp=0.05))

        # -- beat 3: zoom out to a million ------------------------------------ #
        self.voice(V["p3"])
        self.play(FadeOut(cells), FadeOut(cell_marks), FadeOut(gaps), FadeOut(ticks_a), FadeOut(ylab_a), run_time=0.6)
        self.remove(cursor)
        sw.c = 1e7
        self.play(Tween(sv, u=1.0, z=1.0, rate_func=smooth, run_time=self.span("smooth curve", floor=3.5)))
        self.play(FadeIn(ticks_b), FadeIn(ylab_b), run_time=0.5)
        self.cue("Gauss")
        g1 = geo()
        gx = np.linspace(2, 1e6, 900)
        gauss = DashedVMobject(poly(X(gx, g1), Y(D.li(gx), g1), CURVE_C, 4), num_dashes=70, dashed_ratio=0.55)
        gauss.set_z_index(2)
        glab = line_txt("Gauss's curve", fs=22, color=CURVE_C).move_to(
            [float(X(330_000, g1)) - 1.1, float(Y(D.li(330_000), g1)) + 0.35, 0])
        self.play(Create(gauss), FadeIn(glab), run_time=min(2.0, max(0.8, self.time_left(-0.4))))
        self.hold(ambient=lambda rt: [Throb(glab, rt, amp=0.05)])

        # -- beat 4: off by 130; up close, random ---------------------------- #
        self.voice(V["p4"])
        g_val = line_txt(f"Gauss's curve: {round(D.LI_MILLION):,}", fs=28, color=CURVE_C, weight="BOLD")
        sv.u = 1.0
        rpos(2)(g_val)
        off = line_txt(f"off by {D.GAUSS_OFF}, out of {D.PI_MILLION:,}", fs=22, color=INK)
        rpos(3)(off)
        self.play(FadeIn(g_val, shift=UP * 0.1), run_time=0.5)
        self.cue("off by only")
        self.play(FadeIn(off, shift=UP * 0.1), run_time=0.5)

        # the inset: the real steps between 999,700 and 1,000,000
        lo, hi = 999_700, 1_000_000
        ib = (-4.5, 0.1, 3.3, 1.35)  # left, bottom, width, height
        n0, n1 = int(D.prime_count(lo)), int(D.prime_count(hi))
        ps = D.PRIMES[(D.PRIMES > lo) & (D.PRIMES <= hi)].astype(float)
        k = np.arange(len(ps))
        px = np.concatenate([[lo], np.repeat(ps, 2), [hi]])
        py = np.concatenate([[n0], np.column_stack([n0 + k, n0 + k + 1]).ravel(), [n1]])
        sx = ib[0] + (px - lo) / (hi - lo) * ib[2]
        sy = ib[1] + (py - n0) / max(1, n1 - n0) * ib[3]
        frame = Rectangle(width=ib[2] + 0.4, height=ib[3] + 0.4).set_stroke(FAINT, 2).set_fill(BG, 1)
        frame.move_to([ib[0] + ib[2] / 2, ib[1] + ib[3] / 2, 0])
        close = poly(sx, sy, PRIME_C, 4)
        ilab = line_txt(f"up close: {lo:,} to {hi:,}", fs=18, color=MUTED).next_to(frame, UP, buff=0.1)
        ilab.align_to(frame, LEFT)
        inset = VGroup(frame, close, ilab)
        assert n1 - n0 == len(ps) and n1 == D.PI_MILLION
        self.cue("Up close")
        self.play(FadeIn(frame), FadeIn(ilab), self.keep("Up close, they look random. From far away, a smooth curve."), run_time=0.5)
        self.play(Create(close), run_time=1.0)
        self.cue("From far away")
        self.play(Indicate(gauss, color=CURVE_C, scale_factor=1.0), run_time=0.8)
        self.settle(ambient=lambda rt: [Throb(close, rt, amp=0.03)])
        self.wipe()

    # ======================================================================= #
    # 2 · The zeta function
    # ======================================================================= #
    def scene_zeta(self):
        self.chapter("2 · The zeta function", CURVE_C, NOTES[1])

        def term(base, sup, fs=44, color=INK, sup_c=PROBE_C):
            b = Text(base, font_size=fs, color=color)
            s = Text(sup, font_size=int(fs * 0.62), color=sup_c)
            s.next_to(b, RIGHT, buff=0.03).align_to(b, UP).shift(UP * 0.1)
            return VGroup(b, s)

        lhs = Text("ζ(s)  =", font_size=44, color=INK, t2c={"s": PROBE_C})
        one = Text("1", font_size=44, color=INK)
        t2, t3, t4, t5 = (term(f"1/{n}", "s") for n in (2, 3, 4, 5))
        dots = Text("⋯", font_size=44, color=INK)
        plus = [Text("+", font_size=44, color=MUTED) for _ in range(5)]
        row = VGroup(lhs, one, plus[0], t2, plus[1], t3, plus[2], t4, plus[3], t5, plus[4], dots)
        row.arrange(RIGHT, buff=0.24, aligned_edge=DOWN)
        for p in plus:
            p.shift(UP * 0.06)
        row.move_to([0, 1.25, 0])
        paper = line_txt("Riemann, 1859: “On the Number of Primes Less Than a Given Magnitude”",
                         fs=21, color=MUTED, slant=ITALIC).move_to([0, 2.3, 0])
        clamp_width(paper, 12.6)

        # -- beat 1: the function, term by term ------------------------------ #
        self.voice(V["z1"])
        self.play(FadeIn(paper, shift=DOWN * 0.1), run_time=0.6)
        self.cue("one function, zeta")
        self.play(FadeIn(lhs, shift=RIGHT * 0.1), run_time=0.5)
        self.cue("one, plus")
        self.play(FadeIn(one), run_time=0.3)
        self.cue("one over two")
        self.play(FadeIn(plus[0]), FadeIn(t2), run_time=0.4)
        self.cue("one over three")
        self.play(FadeIn(plus[1]), FadeIn(t3), run_time=0.4)
        self.cue("and so on")
        self.play(LaggedStart(FadeIn(plus[2]), FadeIn(t4), FadeIn(plus[3]), FadeIn(t5), FadeIn(plus[4]),
                              FadeIn(dots), lag_ratio=0.25), run_time=1.2)
        self.hold(ambient=lambda rt: [Throb(lhs, rt, amp=0.04)])

        # -- the two bars, on one scale -------------------------------------- #
        x0, U = -5.9, 8.9 / D.BASEL
        mark_x = x0 + U * D.BASEL
        y_sum, y_prod, bh = -0.45, -1.95, 0.42

        def bar_pieces(partial, n_show, k, color, n_single=8):
            """Segments 0..k of a growing bar (k fractional: the next one in part)."""
            g = VGroup()
            k = max(0.0, k)
            whole = int(np.floor(k))
            frac = k - whole
            prev = 0.0
            last = min(whole, n_single)
            for i in range(last):
                v = partial[i]
                w = (v - prev) * U
                g.add(Rectangle(width=max(w, 1e-3), height=bh).set_stroke(BG, 1.2)
                      .set_fill(color, 0.95 if i % 2 == 0 else 0.62)
                      .move_to([x0 + U * prev + w / 2, 0, 0]))
                prev = v
            if whole > n_single:  # the rest, too thin to draw one by one
                v = partial[whole - 1]
                g.add(Rectangle(width=(v - prev) * U, height=bh).set_stroke(width=0)
                      .set_fill(color, 0.8).move_to([x0 + U * (prev + v) / 2, 0, 0]))
                prev = v
            if whole < len(partial) and frac > 0:
                v = prev + (partial[whole] - prev) * frac
                w = (v - prev) * U
                if w > 1e-3:
                    g.add(Rectangle(width=w, height=bh).set_stroke(BG, 1.2)
                          .set_fill(color, 0.95 if whole % 2 == 0 else 0.62)
                          .move_to([x0 + U * prev + w / 2, 0, 0]))
            return g

        def value_of(partial, k):
            whole = int(np.floor(max(k, 0)))
            if whole <= 0:
                base = 0.0 if whole <= 0 else partial[whole - 1]
            else:
                base = partial[min(whole, len(partial)) - 1]
            if whole < len(partial):
                nxt = partial[whole]
                return base + (nxt - base) * (max(k, 0) - whole)
            return base

        sk = Holder(u=0.0)  # sum: k = 10^(5u) - 1 terms
        pk = Holder(u=0.0)  # product: j = 5000^u - 1 primes (after the leading 1)
        prod_partial = np.concatenate([[1.0], D.PROD_PARTIAL])

        def k_sum():
            return 10 ** (5 * sk.u) - 1

        def k_prod():  # starts at 1: the empty product, before any prime
            return 5001**pk.u

        sum_bar = always_redraw(lambda: bar_pieces(D.SUM_PARTIAL, 0, k_sum(), CURVE_C).shift(UP * y_sum))
        prod_bar = always_redraw(lambda: bar_pieces(prod_partial, 0, k_prod(), PRIME_C).shift(UP * y_prod))
        sum_val = readout(lambda: f"{value_of(D.SUM_PARTIAL, k_sum()):.4f}", at_left(mark_x + 0.45, y_sum),
                          fs=34, color=CURVE_C, weight="BOLD")
        prod_val = readout(lambda: f"{value_of(prod_partial, k_prod()):.4f}", at_left(mark_x + 0.45, y_prod),
                           fs=34, color=PRIME_C, weight="BOLD")
        sum_lab = line_txt("every whole number:  1 + 1/4 + 1/9 + 1/16 + ⋯", fs=23, color=INK)
        sum_lab.move_to([x0 + sum_lab.width / 2, y_sum + 0.55, 0])
        prod_lab = line_txt("only the primes:  4/3 × 9/8 × 25/24 × 49/48 × ⋯", fs=23, color=INK)
        prod_lab.move_to([x0 + prod_lab.width / 2, y_prod + 0.55, 0])
        mark = DashedLine([mark_x, y_sum + 0.4, 0], [mark_x, y_prod - 0.4, 0], dash_length=0.08)
        mark.set_stroke(INK, 3)
        mark_lab = line_txt("π² / 6 = 1.64493…", fs=22, color=INK).next_to(mark, DOWN, buff=0.12)
        base_line = Line([x0, y_sum - bh / 2 - 0.02, 0], [x0, y_prod + bh / 2 + 0.02, 0]).set_stroke(MUTED, 2)
        n_labs = VGroup(*[tick_label(s, fs=18).move_to([x0 + U * (D.SUM_PARTIAL[i] - D.SUM_TERMS[i] / 2), y_sum - 0.42, 0])
                          for i, s in enumerate(("n = 1", "2", "3"))])
        p_labs = VGroup(*[tick_label(s, fs=18).move_to([x0 + U * (prod_partial[i] + prod_partial[i + 1]) / 2, y_prod - 0.42, 0])
                          for i, s in enumerate(("p = 2", "3", "5"))])

        # -- beat 2: s = 2 ---------------------------------------------------- #
        self.voice(V["z2"])
        s2 = VGroup(*[t[1] for t in (t2, t3, t4, t5)])
        twos = VGroup(*[Text("2", font_size=27, color=PROBE_C).move_to(m) for m in s2])
        lhs2 = Text("ζ(2)  =", font_size=44, color=INK, t2c={"2": PROBE_C}).move_to(lhs, aligned_edge=RIGHT)
        self.play(Transform(s2, twos), Transform(lhs, lhs2), run_time=0.8)
        self.play(FadeIn(sum_lab), run_time=0.5)
        self.add(sum_bar)
        self.reveal(sum_val, rt=0.3)
        self.play(Tween(sk, u=np.log10(2) / 5, run_time=0.8), FadeIn(n_labs[0]))
        for word, k in (("a quarter", 2), ("a ninth", 3), ("a sixteenth", 4)):
            self.cue(word)
            self.play(Tween(sk, u=np.log10(k + 1) / 5, run_time=0.5),
                      *([FadeIn(n_labs[k - 1])] if k <= 3 else []))
        self.cue("the total settles")
        self.play(Tween(sk, u=1.0, rate_func=rate_functions.ease_in_out_sine, run_time=self.span("six four four nine", floor=2.0)),
                  FadeIn(mark), FadeIn(mark_lab))
        self.hold(ambient=lambda rt: [Throb(sum_val, rt, amp=0.05)])

        # -- beat 3: Euler's product over the primes ------------------------- #
        self.voice(V["z3"])
        self.cue("a second road")
        self.play(FadeIn(prod_lab, shift=UP * 0.1), Indicate(mark_lab, color=INK, scale_factor=1.08), run_time=0.7)
        self.cue("one factor for each prime", ambient=lambda rt: [Throb(prod_lab, rt, amp=0.03)])
        self.add(prod_bar)
        self.reveal(prod_val, rt=0.3)
        for word, j in (("two,", 1), ("three,", 2), ("five,", 3), ("seven,", 4)):
            self.cue(word)
            self.play(Tween(pk, u=np.log(j + 1 + 1e-9) / np.log(5001), run_time=0.4),
                      *([FadeIn(p_labs[j - 1])] if j <= 3 else []))
        self.play(Tween(pk, u=1.0, rate_func=rate_functions.ease_in_out_sine, run_time=self.span("Same total", floor=1.5)))
        self.cue("Same total")
        self.play(burst(mark.get_center(), INK, r0=0.2, r1=1.2, rt=0.8), Indicate(mark_lab, color=INK, scale_factor=1.1))
        self.cue("The primes are built")
        self.play(self.keep("Euler: zeta is built from the primes."), run_time=0.6)
        self.settle(ambient=lambda rt: [Throb(prod_val, rt, amp=0.05), Throb(sum_val, rt, amp=0.05)])
        self.wipe()

    # ======================================================================= #
    # 3 · The zeros
    # ======================================================================= #
    def scene_zeros(self):
        self.chapter("3 · The zeros", ZERO_C, NOTES[2])
        # the input plane: b = 0 shows heights -1..8 at true scale, b = 1 heights 0..52
        pl = Holder(ox=-3.2, oy=-1.55, sx=0.5, sy=0.5, b=0.0)

        def P(re, im):
            return np.array([pl.ox + re * pl.sx, pl.oy + im * pl.sy, 0.0])

        OUT_O, OUT_S = np.array([2.4, -0.15, 0.0]), 1.0

        def Q(z):
            return OUT_O + OUT_S * np.array([z.real, z.imag, 0.0])

        def in_axes():
            lo, hi = lerp(-1.0, 0.0, pl.b), lerp(8.0, 52.0, pl.b)
            return VGroup(Line(P(-7, 0), P(2.6, 0)), Line(P(0, lo), P(0, hi))).set_stroke(MUTED, 2)

        axes_in = always_redraw(in_axes)
        # tick marks and labels made once, moved by updaters
        re_ticks = VGroup()
        for v in (-6, -4, -2, 1, 2):
            t = Line(UP * 0.07, DOWN * 0.07).set_stroke(MUTED, 2)
            lab = tick_label(str(v))
            if v == 2:  # "s = 2" names it, and the probe circles over it
                lab.set_opacity(0)
            grp = VGroup(t, lab)
            grp.v = v
            nudge = RIGHT * 0.08 if v == 1 else ORIGIN  # room for the ½ beside it
            grp.add_updater(lambda m, nudge=nudge: (m[0].move_to(P(m.v, 0)),
                                                    m[1].move_to(P(m.v, 0) + DOWN * 0.27 + nudge)))
            re_ticks.add(grp)
        im_ticks = VGroup()
        for v, stage in [(2, 0), (4, 0), (6, 0), (10, 1), (20, 1), (30, 1), (40, 1), (50, 1)]:
            t = Line(LEFT * 0.07, RIGHT * 0.07).set_stroke(MUTED, 2)
            lab = tick_label(str(v))
            grp = VGroup(t, lab)
            grp.v, grp.stage = v, stage

            def up(m):
                op = pl.b if m.stage else 1 - pl.b
                p = P(0, m.v)
                m[0].move_to(p).set_stroke(opacity=op)
                m[1].move_to(p + LEFT * (0.14 + m[1].width / 2)).set_opacity(op)

            grp.add_updater(up)
            im_ticks.add(grp)
        in_title = line_txt("what goes in: s", fs=22, color=PROBE_C).move_to([-5.1, 2.55, 0])
        re_name = line_txt("real part", fs=17, color=MUTED)
        re_name.add_updater(lambda m: m.move_to(P(2.6, 0) + RIGHT * (0.12 + m.width / 2)))
        im_name = line_txt("height", fs=17, color=MUTED)
        im_name.add_updater(lambda m: m.move_to(P(0, lerp(8.0, 52.0, pl.b)) + UP * 0.24))
        pole = make_cross(MUTED, sw=3, scale=0.32)
        pole.add_updater(lambda m: m.move_to(P(1, 0)))
        out_title = line_txt("what comes out: ζ(s)", fs=22, color=CURVE_C).move_to([3.4, 2.45, 0])

        out_axes = VGroup(Line(Q(-1.7 + 0j), Q(3.9 + 0j)), Line(Q(-2.45j), Q(2.3j))).set_stroke(MUTED, 2)
        out_ticks = VGroup()
        # labels on plates above the curve: its loops cross the axes again and again
        for v in (-1, 1, 2, 3):
            out_ticks.add(Line(Q(v) + UP * 0.07, Q(v) + DOWN * 0.07).set_stroke(MUTED, 2))
            out_ticks.add(plate(tick_label(str(v)).move_to(Q(v) + DOWN * 0.27), op=0.85).set_z_index(5))
        for v in (-2, -1, 1, 2):
            out_ticks.add(Line(Q(v * 1j) + LEFT * 0.07, Q(v * 1j) + RIGHT * 0.07).set_stroke(MUTED, 2))
            out_ticks.add(plate(tick_label(f"{v}i").move_to(Q(v * 1j) + LEFT * 0.32), op=0.85).set_z_index(5))
        origin_ring = Circle(radius=0.13).set_stroke(ZERO_C, 3).set_fill(opacity=0).move_to(Q(0)).set_z_index(6)
        origin_lab = plate(line_txt("0", fs=20, color=ZERO_C).move_to(Q(0) + UP * 0.28 + LEFT * 0.25), op=0.85)
        origin_lab.set_z_index(6)

        # -- beat 1: a point goes in, a point comes out ----------------------- #
        self.voice(V["s1"])
        first_axis = Line(P(-7, 0), P(2.6, 0)).set_stroke(MUTED, 2)
        self.play(FadeIn(in_title), Create(first_axis), run_time=0.8)
        self.remove(first_axis)
        self.add(axes_in)
        probe = glow_dot(PROBE_C, r=0.08).move_to(P(2, 0))
        plab = line_txt("s = 2", fs=20, color=PROBE_C).move_to(P(2, 0) + UP * 0.35)
        self.play(FadeIn(probe), FadeIn(plab), FadeIn(re_ticks), FadeIn(re_name), run_time=0.5)
        self.play(FadeIn(out_title), FadeIn(out_axes), FadeIn(out_ticks), run_time=0.6)
        out_dot = glow_dot(CURVE_C, r=0.08).move_to(Q(D.ZETA_REAL[2.0]))
        olab = line_txt(f"ζ(2) = {D.ZETA_REAL[2.0]:.4f}", fs=20, color=CURVE_C).move_to(Q(D.ZETA_REAL[2.0]) + UP * 0.38)
        self.play(burst(Q(D.ZETA_REAL[2.0]), CURVE_C), FadeIn(out_dot), FadeIn(olab), run_time=0.6)
        self.cue("a whole plane", ambient=lambda rt: [Throb(out_dot, rt, amp=0.2)])
        self.play(FadeIn(im_ticks), FadeIn(im_name), run_time=0.5)
        self.add(im_ticks, re_name, im_name)
        self.cue("except one")
        self.play(FadeIn(pole, scale=1.5), run_time=0.4)
        self.add(pole)
        # the probe circles s = 2; its image loops on the right
        ang = Holder(a=0.0)
        probe.add_updater(lambda m: m.move_to(P(2 + 0.5 * np.cos(ang.a), 0.5 * np.sin(ang.a))))
        cidx = np.linspace(0, 2 * np.pi, len(D.CIRCLE))

        def out_at(a):
            return complex(np.interp(a, cidx, D.CIRCLE.real), np.interp(a, cidx, D.CIRCLE.imag))

        out_dot.add_updater(lambda m: m.move_to(Q(out_at(ang.a))))
        loop_in = always_redraw(lambda: poly(*np.array([P(2 + 0.5 * np.cos(a), 0.5 * np.sin(a))[:2]
                                                         for a in np.linspace(0, ang.a, 120)]).T, PROBE_C, 3, 0.7))
        loop_out = always_redraw(lambda: poly(*np.array([Q(out_at(a))[:2] for a in np.linspace(0, ang.a, 120)]).T,
                                              CURVE_C, 3))
        self.cue("and a point comes out")
        self.add(loop_in, loop_out)
        self.play(FadeOut(plab), FadeOut(olab), run_time=0.3)
        self.play(Tween(ang, a=2 * np.pi, rate_func=linear, run_time=self.span(floor=2.5)))
        probe.clear_updaters()
        out_dot.clear_updaters()
        loop_in.clear_updaters()
        loop_out.clear_updaters()
        self.hold()

        # -- beat 2: the easy zeros ------------------------------------------- #
        self.voice(V["s2"])
        self.play(FadeOut(loop_in), FadeOut(loop_out), run_time=0.4)
        self.play(FadeOut(probe), FadeOut(out_dot), run_time=0.3)
        self.cue("exactly zero")
        self.play(FadeIn(origin_ring), FadeIn(origin_lab), burst(Q(0), ZERO_C), run_time=0.6)
        easy = VGroup()
        for word, v in (("minus two", -2), ("minus four", -4), ("minus six", -6)):
            self.cue(word)
            d = zero_dot(r=0.07, color=ZERO_C)
            d.move_to(P(v, 0))
            d.v = v
            easy.add(d)
            pin_, pout = glow_dot(PROBE_C, r=0.08).move_to(P(v, 0)), glow_dot(CURVE_C, r=0.08).move_to(Q(0))
            self.play(FadeIn(pin_, scale=0.5), FadeIn(pout, scale=0.5), run_time=0.3)
            self.play(FadeIn(d, scale=0.5), burst(Q(0), ZERO_C), FadeOut(pin_), FadeOut(pout), run_time=0.45)
        for d in easy:
            d.add_updater(lambda m: m.move_to(P(m.v, 0)))
        easy_lab = line_txt("easy zeros", fs=20, color=ZERO_C).move_to(P(-4, 0) + UP * 0.42)
        self.play(FadeIn(easy_lab), run_time=0.5)
        easy_lab.add_updater(lambda m: m.move_to(P(-4, 0) + UP * 0.42))
        self.hold(ambient=lambda rt: throbs(list(easy), rt, amp=0.15))

        # -- beat 3: the band and the line ----------------------------------- #
        self.voice(V["s3"])
        self.cue("narrow band")
        self.play(Tween(pl, oy=-2.45, sy=0.088, b=1.0, rate_func=smooth, run_time=1.6), FadeOut(pole))
        band = Rectangle(width=pl.sx, height=52 * pl.sy).set_stroke(MUTED, 1.5, opacity=0.7)
        band.set_fill(INK, 0.07).move_to((P(0, 0) + P(1, 52)) / 2)
        stretch = line_txt(f"heights squeezed {pl.sx / pl.sy:.1f}×", fs=17, color=MUTED)
        stretch.move_to([-6.6 + stretch.width / 2, 1.5, 0])
        self.play(FadeIn(band), FadeIn(stretch), run_time=0.6)
        self.cue("the line where")
        line = DashedLine(P(0.5, 0), P(0.5, 52), dash_length=0.1).set_stroke(LINE_C, 3)
        half = line_txt("½", fs=24, color=LINE_C).move_to(P(0.5, 0) + DOWN * 0.3 + LEFT * 0.08)
        self.play(Create(line), FadeIn(half), run_time=1.0)
        self.hold(ambient=lambda rt: [Throb(half, rt, amp=0.1)])

        # -- beats 4 and 5: walk up the line ---------------------------------- #
        walk = Holder(t=0.0)
        probe = glow_dot(PROBE_C, r=0.08)
        probe.add_updater(lambda m: m.move_to(P(0.5, walk.t)))
        out_dot = glow_dot(CURVE_C, r=0.08)
        out_dot.add_updater(lambda m: m.move_to(Q(D.zeta_on_line(walk.t))))

        def trail_now():
            i = int(walk.t / D.LINE_STEP)
            z = D.LINE[: i + 1]
            return poly(OUT_O[0] + OUT_S * z.real, OUT_O[1] + OUT_S * z.imag, CURVE_C, 3)

        trail = always_redraw(trail_now)
        found = Holder(n=0.0)
        count = readout(lambda: f"zeros on the line: {int(found.n)}", at_left(-6.6, 1.95), fs=22, color=ZERO_C)
        zdots = []

        def plant(k, label=True):
            t = D.FIRST[k]
            d = zero_dot(r=0.065, phase=k * 0.9).move_to(P(0.5, t))
            anims = [FadeIn(d, scale=0.4), burst(Q(0), ZERO_C), burst(P(0.5, t), ZERO_C, r1=0.35)]
            if label:
                lab = tick_label(f"{t:.2f}", fs=18, color=ZERO_C).move_to(P(1.0, t) + RIGHT * 0.42)
                anims.append(FadeIn(lab))
            zdots.append(d)
            found.n = k + 1
            return anims

        self.voice(V["s4"])
        self.play(FadeIn(probe), FadeIn(out_dot), run_time=0.4)
        self.add(trail)
        self.reveal(count, rt=0.3)
        self.cue("watch the output")
        for k, word in enumerate(("fourteen point one", "then twenty-one", "then twenty-five")):
            self.play(Tween(walk, t=D.FIRST[k], rate_func=linear, run_time=self.span(word, floor=1.0)))
            self.play(*plant(k), run_time=0.45)
        self.hold()

        self.voice(V["s5"])
        stops = D.FIRST[3:]
        per = max(0.05, (self.span("Every one sits", floor=3.0) - 0.3 * len(stops)) / (50 - D.FIRST[2]))
        for k in range(3, 10):
            self.play(Tween(walk, t=D.FIRST[k], rate_func=linear, run_time=per * (D.FIRST[k] - D.FIRST[k - 1])))
            self.play(*plant(k, label=False), run_time=0.3)
        self.play(Tween(walk, t=50.0, rate_func=linear, run_time=per * (50 - D.FIRST[9])))
        self.cue("sits on the line")
        self.play(self.keep("Every zero in the band, up to height 50, sits on the line."),
                  Indicate(line, color=LINE_C, scale_factor=1.0), run_time=0.8)
        self.settle(ambient=lambda rt: throbs(zdots, rt, amp=0.2))
        self.wipe()

    # ======================================================================= #
    # 4 · The hypothesis
    # ======================================================================= #
    def column(self, cx, bottom, sx, sy, top):
        """The line at 1/2 drawn as a column: band, dashed line, zero dots (all
        following ``self.col``, which ``Tween`` squeezes)."""
        col = Holder(cx=cx, bottom=bottom, sx=sx, sy=sy, top=top)
        self.col = col
        scan = Holder(y=-99.0)  # a bright front that sweeps up the column
        self.scan = scan

        def C(re, t):
            return np.array([col.cx + (re - 0.5) * col.sx, col.bottom + t * col.sy, 0.0])

        band = always_redraw(lambda: Rectangle(width=col.sx, height=col.top - col.bottom)
                             .set_stroke(MUTED, 1.5, opacity=0.7).set_fill(INK, 0.07)
                             .move_to([col.cx, (col.top + col.bottom) / 2, 0]))
        line = always_redraw(lambda: DashedLine([col.cx, col.bottom, 0], [col.cx, col.top, 0], dash_length=0.1)
                             .set_stroke(LINE_C, 3))
        dots = []
        for k, t in enumerate(D.ZEROS):
            d = zero_dot(r=0.065, phase=k * 0.7)
            d.t = t
            d.k = k

            def place(m, dt=0):
                p = C(0.5, m.t)
                # dots shrink as the column squeezes, so a hundred stay a hundred
                size = float(np.clip((col.sy / 0.0915) ** 0.5, 0.45, 1.0))
                boost = float(np.exp(-(((p[1] - scan.y) / 0.14) ** 2)))
                m.scale_to_fit_width(2 * 2.6 * 0.065 * size * (1 + 1.3 * boost))
                m.move_to(p)
                vis = 1.0 if p[1] <= col.top - 0.03 else 0.0
                lit = max(getattr(m, "lit", 1.0), boost)
                m.base = vis * lit * size
                m[2].set_fill(opacity=vis * (0.35 + 0.65 * lit))

            d.add_updater(place)
            dots.append(d)
        return C, band, line, dots

    def scene_hypothesis(self):
        self.chapter("4 · The hypothesis", LINE_C, NOTES[3])
        C, band, line, dots = self.column(cx=-5.45, bottom=-2.55, sx=1.2, sy=4.75 / 52, top=2.2)
        col = self.col
        half = line_txt("½", fs=24, color=LINE_C).move_to([col.cx, col.bottom - 0.3, 0])
        shown = readout(lambda: f"{sum(1 for t in D.ZEROS if col.bottom + t * col.sy <= col.top - 0.03)} zeros",
                        lambda m: m.move_to([col.cx, 2.5, 0]), fs=22, color=ZERO_C)
        t_ticks = VGroup()
        for v in (50, 100, 150, 200):
            lab = tick_label(str(v), fs=17)
            lab.v = v
            lab.add_updater(lambda m: m.move_to([col.cx + col.sx / 2 + 0.12 + m.width / 2, col.bottom + m.v * col.sy, 0])
                            .set_opacity(1.0 if col.bottom + m.v * col.sy <= col.top else 0.0))
            t_ticks.add(lab)
        statement = Text("Riemann hypothesis: every zero in the band has real part ½",
                         font_size=24, color=INK, t2c={"½": LINE_C})
        clamp_width(statement, 9.6)
        statement.move_to([-3.6 + statement.width / 2, 2.45, 0])

        # -- beat 1: all of them, on the line --------------------------------- #
        self.voice(V["h1"])
        self.play(FadeIn(band), FadeIn(line), FadeIn(half), run_time=0.6)
        self.add(*dots, band, line)
        self.remove(band, line)
        self.add(band, line, *dots)
        self.reveal(shown, rt=0.3)
        self.cue("all the zeros")
        self.add(t_ticks)
        self.play(Tween(col, sy=4.6 / 240, rate_func=smooth, run_time=self.span("sit exactly", floor=2.0)))
        self.play(FadeIn(statement, shift=DOWN * 0.1), run_time=0.6)
        self.hold(ambient=lambda rt: [Indicate(line, color=LINE_C, scale_factor=1.0, run_time=rt)])

        # -- the staircase plot (scene 1's motif, 0..100) -------------------- #
        bx = (-3.2, -2.55, 9.4, 4.45)  # left, bottom, width, height

        def X(x):
            return bx[0] + np.asarray(x, dtype=float) / 100 * bx[2]

        def Y(y):
            return bx[1] + np.asarray(y, dtype=float) / 26 * bx[3]

        axes = VGroup(Line([bx[0], bx[1], 0], [bx[0] + bx[2] + 0.15, bx[1], 0]),
                      Line([bx[0], bx[1], 0], [bx[0], bx[1] + bx[3] + 0.1, 0])).set_stroke(MUTED, 2)
        ticks = VGroup()
        for x in (25, 50, 75, 100):
            ticks.add(Line([X(x), bx[1], 0], [X(x), bx[1] - 0.08, 0]).set_stroke(MUTED, 2),
                      tick_label(str(x)).move_to([X(x), bx[1] - 0.3, 0]))
        for y in (5, 10, 15, 20, 25):
            lab = tick_label(str(y))
            ticks.add(Line([bx[0], Y(y), 0], [bx[0] - 0.08, Y(y), 0]).set_stroke(MUTED, 2),
                      lab.move_to([bx[0] - 0.16 - lab.width / 2, Y(y), 0]))
        ps = np.array(D.SMALL_PRIMES, dtype=float)
        n = len(ps)
        sx_ = np.concatenate([[0.0], np.repeat(ps, 2), [100.0]])
        sy_ = np.concatenate([[0.0], np.column_stack([np.arange(n), np.arange(1, n + 1)]).ravel(), [n]])
        stair = poly(X(sx_), Y(sy_), PRIME_C, 7)
        kk = Holder(k=0.0)
        curve = always_redraw(lambda: poly(X(D.WX), Y(D.staircase_estimate(kk.k)), CURVE_C, 3.5))
        curve.set_z_index(2)
        legend = VGroup(
            VGroup(Line(LEFT * 0.25, RIGHT * 0.25).set_stroke(PRIME_C, 5), line_txt("the prime staircase", fs=20)),
            VGroup(Line(LEFT * 0.25, RIGHT * 0.25).set_stroke(CURVE_C, 5), line_txt("Riemann's formula", fs=20)),
        )
        for item in legend:
            item[1].next_to(item[0], RIGHT, buff=0.15)
        legend.arrange(DOWN, aligned_edge=LEFT, buff=0.18).move_to([3.6, -1.75, 0], aligned_edge=LEFT)
        used = readout(lambda: f"zeros added: {int(np.floor(kk.k + 1e-6))}", at_left(-2.9, 1.6), fs=24, color=ZERO_C)

        # -- beat 2: the staircase, the smooth curve, one wave per zero ------- #
        self.voice(V["h2"])
        self.cue("the prime staircase")
        self.play(FadeIn(axes), FadeIn(ticks), Create(stair), FadeIn(legend[0]), run_time=1.2)
        self.cue("a smooth curve")
        self.add(curve)
        self.play(FadeIn(legend[1]), run_time=0.4)
        self.cue("one wave for every zero")
        self.scan.y = col.bottom - 0.3
        self.play(Tween(self.scan, y=col.top + 0.3, rate_func=linear, run_time=self.span(floor=1.5, cap=2.5)))
        self.hold()

        # -- beat 3: add the waves -------------------------------------------- #
        self.voice(V["h3"])
        for d in dots:
            d.lit = 0.0

        def light(m):  # a zero lights up when its wave is in the sum
            m.lit = 1.0 if kk.k >= m.k + 1 - 1e-6 else 0.0

        for d in dots:
            d.add_updater(light, index=0)
        self.reveal(used, rt=0.3)
        self.cue("Add the first")
        self.play(Tween(kk, k=1.0, run_time=1.2))
        self.cue("With ten")
        self.play(Tween(kk, k=10.0, rate_func=linear, run_time=self.span("it finds", floor=1.5)))
        self.cue("With a hundred")
        self.play(Tween(kk, k=100.0, rate_func=rate_functions.ease_in_sine, run_time=self.span("climbs them", floor=2.5)))
        self.hold(ambient=lambda rt: [Throb(used, rt, amp=0.04)])

        # -- beat 4: where a zero sits sets how its wave grows ----------------- #
        self.voice(V["h4"])
        ghost_t = D.ZEROS[0]
        ghost = VGroup(Circle(radius=0.09).set_stroke(WHATIF_C, 3), Dot(radius=0.05, color=WHATIF_C))
        ghost.move_to(C(0.5, ghost_t))
        # the wave plot replaces the staircase in the same box (log x)
        wb = (-3.2, -0.3, 9.4, 2.2)  # left, middle, width, half-height

        def WXp(x):
            return wb[0] + (np.log10(x) - np.log10(2)) / (4 - np.log10(2)) * wb[2]

        def WYp(y):
            return wb[1] + np.asarray(y) / 26 * wb[3]

        waxes = VGroup(Line([wb[0], wb[1], 0], [wb[0] + wb[2] + 0.15, wb[1], 0]),
                       Line([wb[0], wb[1] - wb[3], 0], [wb[0], wb[1] + wb[3], 0])).set_stroke(MUTED, 2)
        wticks = VGroup()
        for x in (10, 100, 1000, 10000):  # labels under the plot, clear of the waves
            wticks.add(Line([WXp(x), wb[1] - 0.08, 0], [WXp(x), wb[1] + 0.08, 0]).set_stroke(MUTED, 2),
                       tick_label(f"{x:,}").move_to([WXp(x), wb[1] - wb[3] - 0.22, 0]))
        for y in (-20, -10, 10, 20):
            lab = tick_label(str(y))
            wticks.add(Line([wb[0], WYp(y), 0], [wb[0] - 0.08, WYp(y), 0]).set_stroke(MUTED, 2),
                       lab.move_to([wb[0] - 0.16 - lab.width / 2, WYp(y), 0]))
        on = poly(WXp(D.XW), WYp(D.WAVE_ON), ZERO_C, 3.5).set_z_index(3)
        offw = poly(WXp(D.XW), WYp(D.WAVE_OFF), WHATIF_C, 3.5).set_z_index(2)
        on_lab = line_txt("the first zero's wave (real part ½)", fs=20, color=ZERO_C)
        on_lab.move_to([wb[0] + 0.3 + on_lab.width / 2, wb[1] + 0.45, 0])
        off_lab = line_txt("the same height at real part 0.8: what if?", fs=20, color=WHATIF_C)
        off_lab.move_to([wb[0] + 0.3 + off_lab.width / 2, wb[1] + wb[3] - 0.05, 0])
        xcap = line_txt("x, log scale", fs=18, color=MUTED)
        xcap.move_to([wb[0] + 0.1 + xcap.width / 2, wb[1] - wb[3] - 0.22, 0])

        self.cue("Where a zero sits")
        for d in dots:
            d.remove_updater(light)
            d.lit = 0.25 if d.k else 1.0
        self.play(FadeOut(stair), FadeOut(curve), FadeOut(axes), FadeOut(ticks), FadeOut(legend), FadeOut(used),
                  run_time=0.6)
        self.play(FadeIn(waxes), FadeIn(wticks), FadeIn(xcap), burst(C(0.5, ghost_t), ZERO_C), run_time=0.6)
        self.cue("On the line")
        self.play(Create(on), FadeIn(on_lab), run_time=self.span("as slowly", floor=1.2, cap=2.0))
        self.cue("A zero off the line", ambient=lambda rt: [Throb(on_lab, rt, amp=0.04)])
        self.add(ghost)
        whatif = line_txt("what if?", fs=18, color=WHATIF_C)
        self.play(ghost.animate.move_to(C(D.OFF_SIGMA, ghost_t)), run_time=0.8)
        whatif.move_to([col.cx + col.sx / 2 + 0.14 + whatif.width / 2, ghost.get_center()[1], 0])
        self.play(FadeIn(whatif), run_time=0.3)
        self.cue("far bigger wave")
        self.play(Create(offw), FadeIn(off_lab), run_time=self.span("the primes would stray", floor=1.5, cap=2.6))
        self.play(self.keep("On the line, the waves grow as slowly as they can."), run_time=0.6)
        self.settle(ambient=lambda rt: [Throb(ghost, rt, amp=0.2)])
        self.wipe()

    # ======================================================================= #
    # 5 · A proof, checked by machine
    # ======================================================================= #
    def scene_proof(self):
        self.chapter("5 · A proof, checked by machine", LINE_C, NOTES[4])
        # -- the timeline ---------------------------------------------------- #
        y_tl, x_a, x_b = 1.95, -6.0, 6.0

        def YX(year):
            return x_a + (year - 1859) / (2026 - 1859) * (x_b - x_a)

        tl = Line([x_a, y_tl, 0], [x_b, y_tl, 0]).set_stroke(MUTED, 3)
        events = []
        # event labels sit above the line; the two on the right are pushed apart
        for year, text, color, side in ((1859, "Riemann's guess", LINE_C, LEFT), (1900, "Hilbert's list", INK, None),
                                        (2000, "Clay prize: $1 million", INK, RIGHT),
                                        (2026, "a proof, in Lean", LINE_C, RIGHT)):
            dot = Dot([YX(year), y_tl, 0], radius=0.08, color=MUTED)
            yl = tick_label(str(year), fs=20, color=MUTED).move_to([YX(year), y_tl - 0.32, 0])
            ev = line_txt(text, fs=20, color=color)
            if side is None:
                ev.move_to([YX(year), y_tl + 0.34, 0])
            elif year == 1859:
                ev.move_to([YX(year) - 0.15 + ev.width / 2, y_tl + 0.34, 0])
            elif year == 2000:
                ev.move_to([YX(year) + 0.15 - ev.width / 2, y_tl + 0.34, 0])
            else:
                ev.move_to([YX(year) + 0.45 - ev.width / 2, y_tl + 0.34, 0])
            events.append(VGroup(dot, yl, ev))
        assert events[2][2].get_right()[0] + 0.2 < events[3][2].get_left()[0], "timeline labels collide"
        q = line_txt("?", fs=24, color=MUTED).move_to([YX(2026), y_tl + 0.34, 0])
        runner = glow_dot(PROBE_C, r=0.07).move_to([x_a, y_tl, 0])
        yr = Holder(y=1859.0)
        runner.add_updater(lambda m: m.move_to([YX(yr.y), y_tl, 0]))
        years = readout(lambda: f"{int(yr.y - 1859)} years", lambda m: m.move_to([YX(yr.y), y_tl - 0.62, 0]),
                        fs=18, color=PROBE_C)

        def light(i, color):
            ev = events[i]
            return [ev[0].animate.set_color(color).scale(1.3), FadeIn(ev[2], shift=DOWN * 0.1)]

        # -- beat 1: 167 years ------------------------------------------------ #
        self.voice(V["f1"])
        self.play(Create(tl), *[FadeIn(VGroup(e[0], e[1])) for e in events], FadeIn(events[0][2]), FadeIn(q),
                  run_time=1.0)
        self.add(runner)
        self.reveal(years, rt=0.2)
        self.play(Tween(yr, y=1900, rate_func=linear, run_time=self.span("Hilbert", floor=1.0)))
        self.play(*light(1, INK), run_time=0.4)
        self.play(Tween(yr, y=2000, rate_func=linear, run_time=self.span("in 2000", floor=1.0)))
        self.play(*light(2, INK), run_time=0.4)
        self.play(Tween(yr, y=2026, rate_func=linear, run_time=self.span(floor=1.0, cap=2.5)))
        self.hold(ambient=lambda rt: [Throb(q, rt, amp=0.15)])

        # -- the column of zeros, fills up as they are checked --------------- #
        C, band, line, dots = self.column(cx=-5.45, bottom=-2.6, sx=1.2, sy=3.45 / 52, top=0.85)
        col = self.col
        fill = Holder(f=0.0)
        checked = always_redraw(lambda: Line([col.cx, col.bottom, 0],
                                             [col.cx, col.bottom + fill.f * (col.top - 0.55 - col.bottom), 0])
                                .set_stroke(ZERO_C, 7, opacity=min(1.0, fill.f * 4)))
        beyond = line_txt("∞", fs=28, color=MUTED).move_to([col.cx, col.top + 0.22, 0])
        n_checked = Holder(n=10.0)
        ctr = readout(lambda: f"{n_checked.n:,.0f}", at_left(-3.6, -0.55), fs=40, color=ZERO_C, weight="BOLD")
        ctr_lab = line_txt("zeros checked by computer, all on the line", fs=20, color=MUTED)
        ctr_lab.move_to([-3.6 + ctr_lab.width / 2, 0.05, 0])
        ctr_src = line_txt("every zero up to height 3 × 10¹² (Platt & Trudgian)", fs=18, color=MUTED)
        ctr_src.move_to([-3.6 + ctr_src.width / 2, -1.15, 0])

        # -- beat 2: twelve trillion, and still not a proof ------------------ #
        self.voice(V["f2"])
        self.play(FadeOut(years), runner.animate.set_opacity(0), run_time=0.3)
        runner.clear_updaters()
        self.play(FadeIn(band), FadeIn(line), *[FadeIn(d) for d in dots[:10]], run_time=0.6)
        self.add(band, line, *dots)
        self.add(checked)
        self.play(FadeIn(ctr_lab), run_time=0.3)
        self.reveal(ctr, rt=0.2)
        rt = self.span("all on the line", floor=2.5)
        self.play(Tween(col, sy=(col.top - 0.55 - col.bottom) / 240, rate_func=smooth, run_time=rt * 0.4),
                  Tween(n_checked, n=100.0, run_time=rt * 0.4))
        self.play(Tween(fill, f=1.0, run_time=rt * 0.6, rate_func=smooth),
                  UpdateFromAlphaFunc(Mobject(), lambda m, a: setattr(n_checked, "n", 100 * (D.PT_ZEROS / 100) ** a),
                                      run_time=rt * 0.6, rate_func=smooth),
                  *[d.animate.set_opacity(0) for d in dots], FadeIn(ctr_src))
        n_checked.n = float(D.PT_ZEROS)  # Platt & Trudgian's exact count
        for d in dots:
            d.clear_updaters()
        self.remove(*dots)
        self.cue("not proving")
        gap = DashedLine([col.cx, col.top - 0.5, 0], [col.cx, col.top, 0], dash_length=0.06).set_stroke(MUTED, 3)
        self.play(FadeIn(beyond), FadeIn(gap), run_time=0.5)
        self.hold(ambient=lambda rt: [Throb(beyond, rt, amp=0.12)])

        # -- three dated cards beside the Lean panel -------------------------- #
        def card(date, text, color):
            head = line_txt(date, fs=23, color=color, weight="BOLD")
            body = [line_txt(t, fs=17, color=INK) for t in text.split("\n")]
            return VGroup(head, *body).arrange(DOWN, aligned_edge=LEFT, buff=0.05)

        cards = [
            card("20 Nov 2026", "Levent Alpöge (Anthropic),\nworking with Claude", LINE_C),
            card("21 Nov 2026", "certified by the Lean FRO\nand the Mathlib Initiative", GOOD),
            card("28 Nov 2026", "not yet refereed; no complete\nhuman-readable proof", INK),
        ]
        VGroup(*cards).arrange(DOWN, aligned_edge=LEFT, buff=0.24).move_to([-4.5, -0.8, 0], aligned_edge=LEFT)
        lean = [
            (0, "def RiemannHypothesis : Prop :="),
            (1, "∀ (s : ℂ) (_ : riemannZeta s = 0)"),
            (2, "(_ : ¬∃ n : ℕ, s = -2 * (n + 1))"),
            (2, "(_ : s ≠ 1), s.re = 1 / 2"),
            (0, ""),
            (0, "theorem riemannHypothesis : RiemannHypothesis"),
        ]
        table = {"def": KW, "theorem": KW, "Prop": FUNC, "RiemannHypothesis": FUNC, "riemannZeta": FUNC,
                 "riemannHypothesis": FUNC, "0": NUM, "-2": NUM, "1 / 2": NUM}
        panel, lines = code_panel(lean, table, title="Mathlib (Lean's maths library) · Alpöge's theorem",
                                  fs=18, target_w=6.0, target_h=2.4, comment="--")
        panel.move_to([6.4 - panel.width / 2, -0.55, 0])
        assert panel.get_top()[1] < y_tl - 0.55, panel.get_top()
        assert panel.get_left()[0] > max(c.get_right()[0] for c in cards) + 0.2, (panel.get_left(), [c.get_right() for c in cards])
        assert cards[2].get_bottom()[1] > -2.95 and cards[0].get_top()[1] < 1.3, (cards[0].get_top(), cards[2].get_bottom())
        stats = line_txt(f"{D.LEAN_FILES:,} Lean files, about {D.LEAN_LINES_M} million lines", fs=19, color=MUTED)
        stats.move_to([panel.get_center()[0], panel.get_bottom()[1] - 0.28, 0])
        chips = VGroup(*[VGroup(chip(name, GOOD, fs=17, h=0.5), make_tick(GOOD, sw=5, scale=0.5))
                         for name in ("Lean kernel", "con-leche", "con-ron")])
        for c_ in chips:
            c_[1].next_to(c_[0], RIGHT, buff=0.1)
        checked_by = line_txt("checked by", fs=18, color=MUTED)
        chip_row = VGroup(checked_by, *chips).arrange(RIGHT, buff=0.22)
        chip_row.move_to([panel.get_right()[0] - chip_row.width / 2, panel.get_bottom()[1] - 0.42, 0])
        assert chip_row.get_left()[0] > max(c.get_right()[0] for c in cards) + 0.15, chip_row.get_left()
        assert chip_row.get_bottom()[1] > -3.1, chip_row.get_bottom()

        # -- beat 3: the proof, in Lean ------------------------------------------ #
        self.voice(V["f3"])
        self.play(FadeOut(ctr), FadeOut(ctr_lab), FadeOut(ctr_src), run_time=0.4)
        self.cue("On the twentieth", ambient=lambda rt: [Throb(beyond, rt, amp=0.12)])
        self.play(FadeOut(q), *light(3, LINE_C), FadeIn(cards[0], shift=RIGHT * 0.1), run_time=0.6)
        self.cue("a proof in Lean", ambient=lambda rt: [Throb(events[3][0], rt, amp=0.2)])
        self.play(FadeIn(panel, shift=UP * 0.15), run_time=0.7)
        code = panel.code
        top, bot = code.get_top()[1] + 0.1, code.get_bottom()[1] - 0.1

        def checking(rt):  # a checker's pass down the lines: "checks every step"
            bar = Rectangle(width=panel.width - 0.3, height=0.07).set_stroke(width=0)
            bar.set_fill(GOOD, 0.0).move_to([panel.get_center()[0], top, 0]).set_z_index(4)
            passes = max(1, round(rt / 1.6))

            def run(m, a):
                u = (a * passes) % 1.0
                m.move_to([panel.get_center()[0], top + (bot - top) * u, 0])
                m.set_fill(GOOD, 0.5 * np.sin(np.pi * u))

            return [UpdateFromAlphaFunc(bar, run, run_time=rt, rate_func=linear, remover=True)]

        self.hold(ambient=checking)

        # -- beat 4: the statement, clause by clause -------------------------- #
        self.voice(V["f4"])
        easy_strip = VGroup(*[VGroup(Dot(radius=0.06, color=ZERO_C), make_cross(MUTED, sw=4, scale=0.45))
                              for _ in range(3)]).arrange(RIGHT, buff=0.3)
        easy_lab = line_txt("…, −6, −4, −2: the easy zeros", fs=18, color=MUTED).next_to(easy_strip, RIGHT, buff=0.2)
        easy_lab.next_to(easy_strip, DOWN, buff=0.15, aligned_edge=LEFT)
        easy = VGroup(easy_strip, easy_lab).move_to([-4.5, -0.75, 0], aligned_edge=LEFT)
        assert easy.get_right()[0] < panel.get_left()[0] - 0.15, easy.get_right()
        self.focus(panel, lines, [0], color=LINE_C)
        self.cue("if zeta of s is zero", ambient=checking)
        self.focus(panel, lines, [1], color=ZERO_C)
        self.play(burst([col.cx, col.bottom + 1.0, 0], ZERO_C, r1=0.6), run_time=0.5)
        self.cue("not an easy zero")
        self.focus(panel, lines, [2], color=MUTED)
        self.play(FadeIn(easy), run_time=0.5)
        self.cue("and s is not one")
        self.focus(panel, lines, [3], color=LINE_C)
        self.cue("real part is one half")
        self.play(Indicate(line, color=LINE_C, scale_factor=1.0), run_time=0.8)
        self.hold()

        # -- beat 5: the certification ---------------------------------------- #
        self.voice(V["f5"])
        self.play(FadeOut(easy), run_time=0.3)
        self.cue("certified it")
        self.focus(panel, lines, [5], color=GOOD)
        self.play(FadeIn(cards[1], shift=RIGHT * 0.1), run_time=0.5)
        self.cue("seventeen million")
        self.play(FadeIn(stats, shift=UP * 0.1), run_time=0.5)
        self.cue("Lean's own kernel")
        self.play(FadeOut(stats), run_time=0.3)
        self.play(LaggedStart(FadeIn(checked_by), *[FadeIn(c_, shift=UP * 0.1) for c_ in chips], lag_ratio=0.35),
                  run_time=self.span(floor=1.2, cap=2.0))
        self.hold(ambient=lambda rt: throbs([c_[1] for c_ in chips], rt, amp=0.15))

        # -- beat 6: as of 28 November ---------------------------------------- #
        self.voice(V["f6"])
        self.cue("not been refereed")
        self.play(FadeIn(cards[2], shift=RIGHT * 0.1), run_time=0.5)
        self.cue("Mathematicians")
        self.play(self.keep("Verified by machine. Understanding it comes next."), run_time=0.6)
        self.settle(ambient=lambda rt: [Indicate(line, color=LINE_C, scale_factor=1.0, run_time=rt)])
        self.wipe()


class Intro(_Base):
    def construct(self):
        self.over_card(V["intro"])
        self.play_intro()


class Primes(_Base):
    def construct(self):
        self.scene_primes()


class Zeta(_Base):
    def construct(self):
        self.scene_zeta()


class Zeros(_Base):
    def construct(self):
        self.scene_zeros()


class Hypothesis(_Base):
    def construct(self):
        self.scene_hypothesis()


class Proof(_Base):
    def construct(self):
        self.scene_proof()


class Outro(_Base):
    def construct(self):
        self.play_outro()


class RiemannHypothesisFilm(_Base):
    def construct(self):
        self.play_all()
