"""Another Millennium Problem Solved: the Birch and Swinnerton-Dyer conjecture, and the
proof OpenAI posted on 19 December 2026.

A narrated film with no text on screen besides its titles: a scene is its title and
its picture (formulas, numbers and names count as picture; sentences do not), and
there are no subtitles. The voice carries the explanation.

STORYBOARD

    scene        question it answers                hero visual                                   what moves
    intro        what happened?                     the seven Millennium problems round a dial    a year counter runs 2000 -> 2026; four orbs light up; the fourth bursts into the title
    1 curve      what is a rational point?          y² = x³ − x + 1 and its rational points       a probe reads messy coordinates until (1, 1); tangent and chord make new points; 40 multiples pop, their digits grow as a parabola
    2 rank       what is the rank?                  four curves, four Mordell-Weil lattices       lattices grow from their generators: a ring, a line, a plane, a turning 3D lattice
    3 count      what did B. and S.-D. see?         a printout of counts; the curve mod 5..13     solutions light up prime by prime; the four products fan out by rank (primes to a million)
    4 conjecture what does the conjecture say?      four L-functions near s = 1 under 4 lattices  each graph is drawn: misses, crosses, touches, flattens through zero
    5 paper      what was posted, who checked it?   page 1 of the paper; 14,694 Lean modules      the theorem is lifted off the page; a front scans the grid, then it floods green; 6 x 8 checks tick
    6 statement  what can a checker not tell you?   the Lean statement itself                     its two sides light up the lattice and the zero; a timeline fills up to today
    7 bridge     how do the two halves meet?        the paper's weighted sum over prime powers    packets run each way; the counts become the formula; zeros on a line (988 pages); four traces head for 0, 1, 2, 3
    8 forward    why do points force zeros?         the curve sliding along itself, and a circle  points flow along the curve and round the circle; an array is added up by rows, then by columns
    9 backward   why do zeros force points?         the zero's trace, a Gram matrix, its spectrum eight eigenvalues stand up; two perpendicular directions are pinned to two rational points; six papers by page count
    10 impact    what would it change?              rational right triangles; 1..40; a gauge      Tunnell's test sweeps the integers; two bounds on the rank meet at 3
    11 close     so, is it solved?                  page, grid, lattice = zero; curve and primes  the film's pictures come back; the dial closes on the statement

Persistent motif: the four curves of rank 0, 1, 2, 3, each with its colour, as a lattice
(rational points) and as a graph near s = 1 (the zero); and the hero curve y² = x³ − x + 1.
Data: every number is computed and asserted in bake.py (facts.json); the documents are the
real ones (page 1 of the paper, its formula for T_L, the Lean statement). Sources: README.

Scenes render alone (``./render.sh curve --quick --check``); ``full`` stitches them.
Pacing knobs: BSD_QUICK, BSD_DELAY, BSD_READ; BSD_VOICE=0 ignores the recorded voice.
"""

from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np

import kit  # noqa: F401  (sets the film's font before manimx is imported)
from kit import *  # noqa: F403
from manimx import *  # noqa: F403

HERE = Path(__file__).resolve().parent
VOICE = load_voice(HERE / "narration" / "voice.json", "BSD")
HERO = FACTS["hero"]
GALLERY_X = [-5.3, -1.77, 1.77, 5.3]  # the four curves, one column each
SRC = FACTS["sources"]

# ---- the script: every line the narrator says (numbers spelled out) ------------------ #
VO = {
    "i1": "In the year two thousand, seven problems in mathematics were each given a prize of one million dollars.",
    "i2": "For twenty six years, only one of them fell.",
    "i3": ("Then, in the autumn of twenty twenty six, proofs written with AI began to arrive. "
           "Navier Stokes, in September. The Riemann hypothesis, in November."),
    "i4": ("And on the nineteenth of December, OpenAI posted a proof of one more: "
           "the conjecture of Birch and Swinnerton-Dyer."),
    "t1": "What does it say? Is the proof right? And how does it work?",
    "c1": ("Take an equation like this one: y squared equals x cubed, minus x, plus one. "
           "Its solutions draw a curve, called an elliptic curve."),
    "c2": "The old question is: which points of the curve have rational coordinates? Here is one: the point one, one.",
    "c3": ("Rational points breed. Draw the tangent at this point. It meets the curve at exactly one other point, "
           "and that point is rational too. Flip it over the axis, and you have a new one."),
    "c4": ("Join two of them with a line, and you get a third. Then a fourth, and a fifth. "
           "The process never ends, and the fractions get longer and longer."),
    "c5": "By the fortieth point, the numbers are thirty five digits long.",
    "r1": ("In nineteen twenty two, Mordell proved that all the rational points of such a curve come from "
           "a finite list of generators. The number of independent generators is called the rank."),
    "r2": "Rank zero: only finitely many points. Rank one: a line of points. Rank two: a plane. Rank three: a lattice in space.",
    "r3": "But given an equation, there was no proven way to find its rank.",
    "n1": ("In the early nineteen sixties, Bryan Birch and Peter Swinnerton-Dyer tried something else, "
           "on one of the first computers in Cambridge. They counted the solutions of the same equation, modulo a prime."),
    "n2": "Modulo five, our curve has eight points. Modulo seven, twelve. Modulo eleven, ten. Modulo thirteen, nineteen.",
    "n3": ("Then they multiplied these counts together, each divided by its prime, for more and more primes. "
           "For a curve of rank zero, the product stays flat. For rank one, it climbs. "
           "Rank two climbs faster. Rank three, faster still."),
    "n4": "The number of independent rational points is written in the counts modulo primes.",
    "l1": ("To make that precise, all the counts are packed into a single function of a variable s: "
           "the L function of the curve. What matters is how it behaves at one point: s equals one."),
    "l2": ("For the curve of rank zero, it is not zero there. For rank one, it crosses zero. "
           "For rank two, it touches zero and comes back. For rank three, it flattens through zero: a triple root."),
    "l3": "That is the conjecture. The rank of the curve equals the order of the zero of its L function at one.",
    "p1": ("What OpenAI posted is a paper of eight hundred and ninety six pages, written by an unreleased model. "
           "Its first theorem is the conjecture itself, for every elliptic curve over the rationals."),
    "p2": ("No referee can check that in a weekend. But the proof also exists in Lean, a language in which "
           "a computer verifies every logical step. That version has about fifteen thousand files, and two million lines."),
    "p3": ("Within a day, it had been rebuilt independently, and Andrew Sutherland, at MIT, ran it and five "
           "related theorems through eight checks each. All forty eight passed."),
    "p4": ("So the logic holds. What a checker cannot tell you is whether the statement it verified is really "
           "the conjecture. That statement is short. It was written by other people, in a public library of open "
           "problems, two months before the proof was posted. On one side, the rank. On the other, the order of the zero."),
    "p5": ("What is still missing is human. No expert has yet vouched for the written proof, and the prize rules "
           "ask for a refereed publication, followed by two years of scrutiny."),
    "b1": ("The proof has two halves. First: rational points force the L function to vanish. "
           "If the curve has m independent points, the zero has order at least m. "
           "Second, the converse: a zero of order r forces r independent points to exist."),
    "b2": ("Both halves cross the same bridge: the counts modulo primes. Add them up with the right weights, "
           "over all prime powers below a bound, and the sum converges to the order of the zero. "
           "That step rests on a Riemann hypothesis, for the L function of the curve itself, proved in a companion paper "
           "nine hundred and eighty eight pages long. "
           "Here it is for our four curves, with every prime below one million: it heads for zero, one, two and three."),
    "f1": ("Why would points force zeros? A rational point lets you slide the curve along itself: "
           "every point moves, and the curve as a whole stays put."),
    "f2": ("The proof follows the functions that vanish at chosen points of the curve. Slide the points, and the "
           "space of those functions keeps its dimension, but its height, a measure of arithmetic size, can change."),
    "f3": ("Then it bounds the total change in two ways. Counted along the rows, it is at least two m. "
           "Counted along the columns, it is at most m, plus a correction. So the correction is at least m. "
           "And on average, that correction is the weighted sum of counts: the order of the zero."),
    "k1": ("The converse is the surprising half. Now there are no points to slide by: only a zero of order r. "
           "But the zero leaves a trace in the same counts, and from it the proof builds a table of inner products. "
           "Its rank shows that there are r independent directions in which the curve can slide, "
           "before a single point is known."),
    "k2": ("Each direction is then pinned to a single point of the curve. Tests at large primes force its "
           "coordinates to be rational. And since the directions are perpendicular, the r points are independent."),
    "k3": ("Underneath all this is new machinery, called arithmetic tensor geometry, posted by OpenAI eight days earlier. "
           "With its companion papers, the proof runs to about two thousand nine hundred pages. "
           "Experts are only starting to study it."),
    "m1": ("If the proof stands, an ancient puzzle is closed. Which whole numbers are the area of a right triangle "
           "with rational sides? Six is: three, four, five. Five is, with stranger sides. One, two and three are not."),
    "m2": ("In nineteen eighty three, Tunnell found a quick test: count the solutions of two simple equations, and compare. "
           "But one half of his test depended on this conjecture. That half would now be a theorem."),
    "m3": ("The rank would also become computable. Search for points, to push a lower bound up. "
           "Compute derivatives of the L function, to bring an upper bound down. The two would be guaranteed to meet."),
    "m4": ("And two limits. The finer formula of Birch and Swinnerton-Dyer, which predicts the exact size of the "
           "first nonzero term, is still open in general. And by itself, this does not break the elliptic curves "
           "that protect your messages."),
    "z1": ("So, is another Millennium problem solved? A machine wrote the proof. Other machines checked every step. "
           "And the statement they checked is the one a computer led Birch and Swinnerton-Dyer to, sixty years ago."),
    "z2": "Count the points of a curve modulo primes, and you know how many independent rational points it has.",
    "z3": "What remains is the human part: reading two thousand nine hundred pages, and understanding why it works.",
}


class _Common(NarratedMixin):
    pace = Pace.from_env("BSD", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "Another Millennium Problem Solved."
    TRACE_ENV = "BSD_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("BSD_WPS", 2.6))
    VO_PAD = 0.6
    BYLINE_C = mix(MUTED, INK, 0.25)

    def setup(self):
        super().setup()  # the page is the theme's flat background: nothing else is on it
        self._title = None
        self._focus, self._focus_amp = [], 0.07

    # ---- the only text furniture: a title ------------------------------------ #
    def chapter(self, label, enter=True):
        """The scene's title, top centre. ``enter=False``: it is already there (the
        scene before kept it), so consecutive scenes of one chapter share one title."""
        t = T(label, 40, INK).move_to([0, 3.36, 0])
        t.set_z_index(30)
        self._title = t
        if enter:
            self.play(FadeIn(t, shift=DOWN * 0.15), run_time=0.7)
        else:
            self.add(t)
        return t

    def wipe(self, rt=None, keep_title=False):
        self._trace_flush()
        rt = self.WIPE_RT if rt is None else rt
        for m in self.mobjects:
            m.clear_updaters()
        fades = [FadeOut(m) for m in self.mobjects if not (keep_title and m is self._title)]
        if fades:
            self.play(*fades, run_time=rt)
        self.hlrect = None
        self._focus = []

    def look(self, *mobs, amp=0.07):
        """What the narrator is talking about now. During the waits that have no motion
        of their own (a ``cue``, a ``hold``), it swells and settles, instead of a freeze."""
        self._focus, self._focus_amp = list(mobs), amp

    def _fill(self, ambient):
        focus = getattr(self, "_focus", None)
        if ambient is not None or not focus:
            return ambient
        on_stage = {id(m) for m in self.get_mobject_family_members()}
        mobs, amp = [m for m in focus if id(m) in on_stage], self._focus_amp
        return (lambda rt: throbs(mobs, rt, amp=amp)) if mobs else None

    def cue(self, phrase, lead=0.3, ambient=None):
        super().cue(phrase, lead=lead, ambient=self._fill(ambient))

    def hold(self, extra=0.0, floor=0.3, ambient=None):
        super().hold(extra=extra, floor=floor, ambient=self._fill(ambient))

    @staticmethod
    def amb(*mobs, amp=0.07):
        """Motion for a wait: what is being talked about swells and settles."""
        return lambda rt: throbs(list(mobs), rt, amp=amp)

    @staticmethod
    def glint(path, color=CREAM, width=2.2):
        """Motion for a wait: a light runs along a curve that is already drawn (by default
        a thin cream highlight inside the ink stroke; a darker pulse on a coloured line)."""
        return lambda rt: [ShowPassingFlash(path.copy().set_stroke(color, width), time_width=0.22, run_time=rt, rate_func=linear)]

    # ---- intro: seven problems, four lights ------------------------------------ #
    def play_intro(self):
        # a dial: the seven problems round an ellipse, a year in the middle
        cx, cy, rx, ry = 0.0, 0.12, 4.35, 2.3
        pos = [np.array([cx + rx * math.cos(math.radians(90 + (3 - k) * 360 / 7)),
                         cy + ry * math.sin(math.radians(90 + (3 - k) * 360 / 7)), 0]) for k in range(7)]
        orbs = [Orb(kind, radius=0.72).move_to(p) for (kind, _), p in zip(PROBLEMS, pos)]
        dial = Ellipse(width=2 * rx, height=2 * ry, stroke_color=MUTED, stroke_width=1.4).move_to([cx, cy, 0])
        dial.set_stroke(opacity=0.22)
        names = VGroup()
        for (_, name), o in zip(PROBLEMS, orbs):
            parts = ["Birch and", "Swinnerton-Dyer"] if "Birch" in name else [name]
            lab = VGroup(*[T(p, 23, mix(MUTED, INK, 0.35)) for p in parts]).arrange(DOWN, buff=0.08)
            lab.move_to([o.get_center()[0], o.get_center()[1] - 0.72 - 0.17 - lab.height / 2, 0])
            names.add(lab)
        year = ValueTracker(2000)
        date_pos = np.array([cx, cy - 0.12, 0])
        clock = live_number(year, fmt="{:.0f}", fs=84, color=INK, anchor=lambda m: m.move_to(date_pos))
        first = T("2000", 84, INK).move_to(date_pos)

        self.voice(VO["i1"])
        self.play(FadeIn(first, scale=0.8), Create(dial), run_time=1.0)
        self.remove(first)
        self.add(clock)
        self.cue("seven problems")
        order = [3, 4, 5, 6, 0, 1, 2]  # clockwise from the top
        self.play(LaggedStart(*[AnimationGroup(FadeIn(orbs[i], scale=0.6), FadeIn(names[i], shift=UP * 0.1))
                                for i in order], lag_ratio=0.16), run_time=2.4)
        self.hold(ambient=lambda rt: throbs([o.mark for o in orbs], rt, amp=0.05))

        self.voice(VO["i2"])
        run = self.span("only one", floor=1.6) + 1.2
        self.play(year.animate.set_value(2026),
                  Succession(Wait(run * 3 / 26), AnimationGroup(orbs[0].light(SOLVED_C, 0.7),
                                                                shockwave(orbs[0].get_center(), SOLVED_C, 0.72, 1.9, 1.0, 4))),
                  run_time=run, rate_func=linear)
        self.look(orbs[0].mark, amp=0.12)
        self.hold()

        def stamp_date(text):
            lab = T(text, 34, CLAIM_C).move_to(date_pos + DOWN * 0.86)
            return lab

        self.voice(VO["i3"])
        self.cue("proofs written")
        self.play(Indicate(clock, color=CLAIM_C, scale_factor=1.12), run_time=0.9)
        d = None
        for k, phrase, text in ((1, "Navier", "September"), (2, "The Riemann", "November")):
            self.cue(phrase)
            nd = stamp_date(text)
            self.play(*([FadeOut(d, shift=UP * 0.15, run_time=0.3)] if d is not None else []),
                      self.then(FadeIn(nd, shift=UP * 0.15, run_time=0.5), 0.3),
                      orbs[k].light(CLAIM_C, 0.6), shockwave(orbs[k].get_center(), CLAIM_C, 0.72, 2.0, 1.0, 4),
                      run_time=1.0)
            d = nd
            self.look(orbs[k].mark, amp=0.12)
        self.hold()

        self.voice(VO["i4"])
        self.cue("nineteenth")
        nd = stamp_date("19 December")
        self.play(FadeOut(d, shift=UP * 0.15, run_time=0.3), self.then(FadeIn(nd, shift=UP * 0.15, run_time=0.45), 0.3),
                  run_time=0.75)
        self.cue("OpenAI posted")
        c = orbs[3].get_center()
        flash_sheet = Rectangle(width=15, height=9, stroke_width=0, fill_color=CREAM, fill_opacity=0.0).set_z_index(40)
        self.add(flash_sheet)
        self.play(orbs[3].light(CLAIM_C, 0.5),  # the page lights up, and three rings leave the orb
                  Succession(flash_sheet.animate(run_time=0.12).set_fill(opacity=0.75),
                             flash_sheet.animate(run_time=0.5).set_fill(opacity=0.0)),
                  shockwave(c, CLAIM_C, 0.72, 5.2, 1.5, 7),
                  Succession(Wait(0.18), shockwave(c, CLAIM_C, 0.72, 3.6, 1.3, 5)),
                  Succession(Wait(0.36), shockwave(c, CLAIM_C, 0.72, 2.4, 1.1, 4)),
                  run_time=1.7)
        self.remove(flash_sheet)
        self.hold(ambient=lambda rt: [Throb(orbs[3], rt, amp=0.07)])

        # the fourth orb opens into the title card
        cub = Cubic(CURVES["hero"]["a"])
        pl = Plane((-0.9, 0.0), 1.55)
        big = VMobject(stroke_color=INK, stroke_width=7).set_points_as_corners(
            clip_path(pl.pts(cub.branch(4.6, 500)), (-7.4, 7.4, -4.2, 4.2))).set_stroke(opacity=0.13)
        title = T(self.TITLE, 60, INK, weight="BOLD")
        clamp_width(title, 11.8)
        title.move_to([0, 0.55, 0])
        rule = rule_under(title, color=GOLD, pad=0.6, drop=0.38)
        byline = T(BYLINE, 28, self.BYLINE_C).move_to([0, rule.get_center()[1] - 0.62, 0])
        rest = VGroup(*[o for i, o in enumerate(orbs) if i != 3], names, nd, dial)
        self.remove(clock)
        ghost = T("2026", 84, INK).move_to(date_pos)
        self.add(ghost)
        self.voice(VO["t1"])
        self.play(FadeOut(rest), FadeOut(ghost), orbs[3].animate.scale(6).move_to([0, 0.4, 0]).set_opacity(0), Create(big, run_time=1.6),
                  run_time=1.2)
        self.remove(orbs[3])
        flow = Flow(cub)
        runner = halo_dot(POINT_C, 0.09)
        runner.v = flow.of(1.0, 1.0)
        runner.move_to(pl.p(1, 1))
        self.play(Write(title), Create(rule), FadeIn(runner, scale=0.4), run_time=1.5)
        self.play(FadeIn(byline, shift=UP * 0.25), run_time=0.8)

        def drift(m, dt):
            m.v += dt * flow.period * 0.035
            x, y = flow.at(m.v)[0]
            m.move_to(pl.p(x, y))
            vis = 1.0 if (abs(m.get_center()[0]) < 7.0 and abs(m.get_center()[1]) < 3.9) else 0.0
            m.set_opacity(vis)
            m[0].set_fill(opacity=HALO_A[0] * vis), m[1].set_fill(opacity=HALO_A[1] * vis)

        runner.add_updater(drift)
        self.wait(max(1.2, self.time_left(0.6)))
        runner.clear_updaters()
        self.play(FadeOut(VGroup(title, rule, byline, big, runner)), run_time=1.0)
        self.wait(0.3)

    def play_outro(self):
        self.wait(0.4)
        header = T("Thank you for watching!", 48, INK, weight="BOLD")
        line = rule_under(header, color=GOLD)
        byline = T(BYLINE, 28, self.BYLINE_C)
        byline.move_to([line.get_center()[0], line.get_bottom()[1] - 0.55, 0])
        self.play(Write(header), Create(line), run_time=1.6)
        self.play(FadeIn(byline, shift=UP * 0.3), run_time=1.0)
        self.wait(0.6 if self.pace.quick else 2.6)
        self.play(FadeOut(VGroup(header, line, byline)), run_time=1.3)
        self.wait(0.4)


class _Scenes(_Common):
    # ---- 1 · the curve and its rational points ----------------------------------- #
    def scene_curve(self):
        self.chapter("What is the problem?")
        cub = Cubic(CURVES["hero"]["a"])
        pl = Plane((-3.55, -0.45), 1.22)
        box = (-6.75, 1.45, -3.62, 2.78)
        eq = M(EQ["hero"], 46)
        eq.move_to([-6.55 + eq.width / 2, 2.3, 0])
        axes = VGroup(Line([box[0], pl.o[1], 0], [box[1], pl.o[1], 0]),
                      Line([pl.o[0], box[2], 0], [pl.o[0], eq.get_bottom()[1] - 0.22, 0]))  # the axis stops under the equation
        axes.set_stroke(color=MUTED, width=1.6, opacity=0.5)
        curve = curve_mob(cub, pl, box, width=5.5)

        def clip_line(p, q):
            """The line through two maths points, cut to the box."""
            a, b = pl.p(*p), pl.p(*q)
            d = (b - a) / np.linalg.norm(b - a)
            ts = []
            for k, (lo, hi) in enumerate(((box[0], box[1]), (box[2], box[3]))):
                if abs(d[k]) > 1e-9:
                    ts += [(lo - a[k]) / d[k], (hi - a[k]) / d[k]]
            inside = sorted(t for t in ts if box[0] - 1e-6 <= (a + t * d)[0] <= box[1] + 1e-6
                            and box[2] - 1e-6 <= (a + t * d)[1] <= box[3] + 1e-6)
            return Line(a + inside[0] * d, a + inside[-1] * d, stroke_color=SKY, stroke_width=3.2)

        def ring(p):
            return Circle(radius=0.085, stroke_color=SKY, stroke_width=3.2).move_to(pl.p(*p)).set_fill(BG, opacity=0.9)

        def label(n, direction, buff=0.2):
            m = HERO["multiples"][n - 1]
            return M(point_markup(m), 27, POINT_C).next_to(pl.p(m["xf"], m["yf"]), direction, buff=buff)

        self.voice(VO["c1"])
        self.play(Create(axes[0]), Create(axes[1]), run_time=max(0.8, self.until("y squared")))
        self.play(Write(eq), run_time=self.span("Its solutions", floor=1.5, cap=4.2))
        self.cue("Its solutions")
        self.play(Create(curve[0], run_time=2.6, rate_func=smooth))
        self.hold(ambient=self.glint(curve[0]))

        # which points are rational? a probe runs along the curve: its coordinates are a mess, until (1, 1)
        self.voice(VO["c2"])
        flow = Flow(cub)
        v_end = flow.of(1.0, 1.0)
        v = ValueTracker(flow.of(-1.2, float(cub.y(-1.2, 1))))
        probe = always_redraw(lambda: Dot(pl.p(*flow.at(v.get_value())[0]), radius=0.075, color=INK))

        def coords():
            x, y = flow.at(v.get_value())[0]
            m = T(f"({x:.4f}…, {y:.4f}…)".replace("-", "−"), 26, MUTED)
            return m.move_to([eq.get_left()[0] + m.width / 2, 1.62, 0])  # under the equation, clear of the curve

        reading = always_redraw(coords)
        P1 = halo_dot().move_to(pl.p(1, 1))
        l1 = label(1, DR, 0.14)
        self.add(probe, reading)
        self.play(v.animate.set_value(v_end), run_time=max(1.5, self.until("Here is one")), rate_func=rate_functions.ease_in_out_sine)
        self.remove(probe, reading)
        self.add(P1)
        self.play(FadeIn(l1, shift=UP * 0.1), ripple(P1[2], color=POINT_C, buff=0.1, grow=2.2, run_time=0.9), run_time=0.9)
        self.hold(ambient=self.amb(P1, amp=0.25))

        # the tangent at P gives 2P
        self.voice(VO["c3"])
        self.cue("Draw the tangent", ambient=self.amb(P1, amp=0.25))
        tan = clip_line((1, 1), (2, 2))
        self.play(Create(tan), run_time=1.3)
        self.cue("exactly one other", ambient=self.glint(tan, pulse_c(SKY), 5.5))
        third = ring((-1, -1))
        self.play(FadeIn(third, scale=2.0), run_time=0.6)
        self.cue("rational too", lead=0.5, ambient=self.amb(third, amp=0.35))
        t_lab = M("(−1, −1)", 27, SKY).next_to(pl.p(-1, -1), DOWN, buff=0.45).shift(RIGHT * 0.42)
        self.play(FadeIn(t_lab, shift=UP * 0.1), run_time=0.5)
        self.cue("Flip it", ambient=self.amb(t_lab, amp=0.1))
        flip = DashedLine(pl.p(-1, -1), pl.p(-1, 1), stroke_color=POINT_C, stroke_width=2.6, dash_length=0.09)
        P2 = halo_dot().move_to(pl.p(-1, -1))
        l2 = label(2, UL, 0.12)
        self.play(Create(flip), P2.animate.move_to(pl.p(-1, 1)), run_time=1.1)
        self.play(FadeIn(l2, shift=UP * 0.1), run_time=0.5)
        self.hold(ambient=self.amb(P2, amp=0.25))

        # the chord through P and 2P gives 3P; then the rest
        self.voice(VO["c4"])
        self.cue("Join two")
        chord = clip_line((-1, 1), (1, 1))
        self.play(FadeOut(tan), FadeOut(third), FadeOut(flip), FadeOut(t_lab), Create(chord), run_time=1.0)
        third = ring((0, 1))
        flip = DashedLine(pl.p(0, 1), pl.p(0, -1), stroke_color=POINT_C, stroke_width=2.6, dash_length=0.09)
        P3 = halo_dot().move_to(pl.p(0, 1))
        l3 = label(3, DOWN, 0.24)
        l3.shift(RIGHT * (pl.o[0] + 0.14 - l3.get_left()[0]))  # to the right of the axis the point sits on
        self.cue("you get a third")
        self.play(FadeIn(third, scale=2.0), run_time=0.4)
        self.play(Create(flip), P3.animate.move_to(pl.p(0, -1)), run_time=0.9)
        self.play(FadeIn(l3, shift=DOWN * 0.1), FadeOut(chord), FadeOut(third), FadeOut(flip), run_time=0.5)

        # the right panel: how long the numbers are
        mult = HERO["multiples"]
        n_max = len(mult)
        bx0, bw, by0, bu = 2.15, 0.112, -2.85, 0.082
        base = Line([bx0 - 0.1, by0, 0], [bx0 + n_max * bw + 0.05, by0, 0], stroke_color=MUTED, stroke_width=2.2)
        side = Line([bx0 - 0.1, by0, 0], [bx0 - 0.1, by0 + 36 * bu, 0], stroke_color=MUTED, stroke_width=2.2)
        ticks = VGroup(*[M(str(v), 20, MUTED).next_to([bx0 + (v - 0.5) * bw, by0, 0], DOWN, buff=0.14) for v in (10, 20, 30, 40)],
                       *[M(str(v), 20, MUTED).next_to([bx0 - 0.1, by0 + v * bu, 0], LEFT, buff=0.14) for v in (10, 20, 30)])
        dig = T("digits", 20, MUTED).next_to(side, UP, buff=0.12)
        bars = VGroup(*[Rectangle(width=bw * 0.72, height=m["digits"] * bu, stroke_width=0, fill_color=POINT_C,
                                  fill_opacity=0.9).move_to([bx0 + (m["n"] - 0.5) * bw, by0 + m["digits"] * bu / 2, 0])
                        for m in mult])
        dots = VGroup(*[Dot(pl.p(m["xf"], m["yf"]), radius=0.055, color=POINT_C) for m in mult])
        inside = [box[0] + 0.1 < pl.p(m["xf"], m["yf"])[0] < box[1] - 0.1 and box[2] + 0.1 < pl.p(m["xf"], m["yf"])[1] < box[3] - 0.1
                  for m in mult]
        k = ValueTracker(3.0)

        def grow(group):
            v = k.get_value()
            for i, b in enumerate(bars):
                a = float(np.clip(v - i, 0, 1))
                b.stretch_to_fit_height(max(1e-3, mult[i]["digits"] * bu * a), about_edge=DOWN)
                b.set_fill(opacity=0.9 if a > 0 else 0)
            for i, d in enumerate(dots):
                a = float(np.clip(v - i, 0, 1)) if (inside[i] and i >= 3) else 0.0
                d.set_fill(opacity=a)

        def fraction(n):
            m = mult[n - 1]
            num, den = m["x"][0].replace("-", "−"), m["x"][1]
            top, bot = M(num, 21), M(den, 21)
            bar = Line(LEFT, RIGHT, stroke_color=INK, stroke_width=1.6).set_width(max(top.width, bot.width) + 0.16)
            fr = VGroup(top, bar, bot).arrange(DOWN, buff=0.1) if den != "1" else VGroup(top)
            xl = M("<i>x</i> =", 27, MUTED)
            g = clamp_width(VGroup(xl, fr).arrange(RIGHT, buff=0.18), 4.3)
            g.move_to([4.38, 1.5, 0])
            head = M(f"point {n}", 27, POINT_C).move_to([4.4, 2.4, 0])
            return VGroup(head, g)

        cache = {}
        readout = VGroup(fraction(3))

        def show(group):
            n = int(min(n_max, max(3, math.floor(k.get_value() + 1e-6))))
            if getattr(group, "n", None) != n:
                group.n = n
                if n not in cache:
                    cache[n] = fraction(n)
                group.become(VGroup(cache[n].copy()))

        grow(None)
        chart = VGroup(base, side, ticks, dig)
        self.play(FadeIn(chart), FadeIn(readout), run_time=0.7)
        self.add(bars, dots)
        self.cue("Then a fourth")
        holder = VGroup().add_updater(grow)
        readout.add_updater(show)
        self.add(holder)
        self.play(k.animate.set_value(n_max), run_time=max(4.0, self.time_left(0.4)),
                  rate_func=lambda a: 0.35 * a + 0.65 * a * a)
        holder.clear_updaters()
        readout.clear_updaters()
        self.remove(holder)
        self.wait(0.15 if self.pace.quick else 0.6)

        self.voice(VO["c5"])
        self.cue("thirty five", ambient=self.glint(curve[0], POINT_C, 6.0))
        tag = keep_inside(M("35", 28, INK).next_to(bars[-1], UP, buff=0.12))
        self.play(FadeIn(tag, shift=UP * 0.1), Indicate(bars[-1], color=mix(POINT_C, INK, 0.45), scale_factor=1.0), run_time=0.8)
        self.settle(ambient=lambda rt: [Throb(readout, rt, amp=0.03)])
        self.wipe(keep_title=True)


    # ---- 2 · the rank ------------------------------------------------------------ #
    def scene_rank(self):
        self.chapter("What is the problem?", enter=False)
        thumbs, eqs, gens, ranks, lats = VGroup(), VGroup(), VGroup(), VGroup(), []
        units = {"r1": 1.5, "r2": 0.74, "r3": 0.6}
        for i, name in enumerate(RANKED):
            c, col, x = CURVES[name], RANK_C[i], GALLERY_X[i]
            th, pl = thumb(name, (x, 1.75), 2.8, 1.85, col)
            thumbs.add(th)
            eqs.add(M(EQ[name], 25, mix(MUTED, INK, 0.3)).move_to([x, 0.45, 0]))
            pts = c["gens"] if c["gens"] else [(0, 0), (0, -1), (1, 0), (1, -1)]  # 11a3: its four finite points
            gens.add(VGroup(*[halo_dot(POINT_C if c["gens"] else col, 0.055).move_to(pl.p(*g)) for g in pts]))
            ranks.add(M(f"rank {i}", 30, col).move_to([x, -3.0, 0]))
            if name == "r0":
                lats.append(torsion_ring(5, col, radius=0.72).move_to([x, -1.25, 0]))
            else:
                lat = Lattice(c["basis"], col, unit=units[name], radius=1.2, reach=4 if name != "r3" else 3)
                lat.grown = 0.0
                lats.append(lat.place([x, -1.25, 0]))

        self.voice(VO["r1"])
        self.play(LaggedStart(*[Create(t) for t in thumbs], lag_ratio=0.2), FadeIn(eqs, run_time=1.6), run_time=2.2)
        self.cue("finite list", ambient=lambda rt: [LaggedStart(*[ShowPassingFlash(part.copy().set_stroke(pulse_c(RANK_C[i]), 5.5), time_width=0.3)
                                                                  for i, t in enumerate(thumbs) for part in t], lag_ratio=0.12, run_time=rt)])
        self.play(LaggedStart(*[FadeIn(g, scale=0.3) for g in gens], lag_ratio=0.25), run_time=1.6)
        self.cue("called the rank", ambient=self.amb(*[d for g in gens for d in g], amp=0.3))
        self.play(LaggedStart(*[FadeIn(r, shift=UP * 0.12) for r in ranks], lag_ratio=0.2), run_time=1.3)
        self.hold(ambient=lambda rt: throbs([d for g in gens for d in g], rt, amp=0.3))

        self.voice(VO["r2"])
        self.add(*lats[1:])
        self.cue("Rank zero")
        self.play(FadeIn(lats[0], scale=0.6), Indicate(ranks[0], color=INK, scale_factor=1.12), run_time=1.0)
        for i, phrase in ((1, "Rank one"), (2, "Rank two"), (3, "Rank three")):
            self.cue(phrase)
            if i == 3:
                lats[3].add_updater(lambda m, dt: m.spin(dt))
            self.play(Tween(lats[i], grown=1.0, run_time=1.5, rate_func=rate_functions.ease_out_cubic),
                      Indicate(ranks[i], color=INK, scale_factor=1.12), run_time=1.5)
        self.hold()

        self.voice(VO["r3"])
        self.cue("no proven way")
        unknown = VGroup(*[M("rank ?", 30, RANK_C[i]).move_to(r) for i, r in enumerate(ranks)])
        self.play(LaggedStart(*[Transform(r, u) for r, u in zip(ranks, unknown)], lag_ratio=0.12), run_time=1.2)
        self.settle()
        self.wipe(keep_title=True)

    # ---- 3 · counting modulo primes ------------------------------------------------ #
    def scene_count(self):
        self.chapter("What is the problem?", enter=False)
        only = M(EQ["hero"], 44)
        full = M(EQ["hero"] + f'    <span foreground="{SKY}">(mod <i>p</i>)</span>', 44).move_to([0, 2.38, 0])
        tail = full[len(only):]

        cell, base_y = 0.235, -2.42
        packs = []
        for p in (5, 7, 11, 13):
            mod = HERO["mod"][str(p)]
            bg = VGroup(*[Dot([x * cell, y * cell, 0], radius=0.026, color=GRID_C) for x in range(p) for y in range(p)])
            sol = VGroup(*[Dot([x * cell, y * cell, 0], radius=0.066, color=POINT_C) for x, y in sorted(map(tuple, mod["points"]))])
            inf = Dot([(p - 1) * cell / 2, p * cell + 0.08, 0], radius=0.066, color=POINT_C)
            packs.append((p, mod, VGroup(bg, sol, inf)))
        row = VGroup(*[g for _, _, g in packs]).arrange(RIGHT, buff=0.7, aligned_edge=DOWN)
        row.move_to([1.2, base_y + row.height / 2, 0])
        mods = VGroup(*[M(f"mod {p}", 26, MUTED).move_to([g[0].get_center()[0], base_y - 0.5, 0]) for p, _, g in packs])
        counts = VGroup(*[M(str(mod["N"]), 44, POINT_C).move_to([g[0].get_center()[0], g[2].get_top()[1] + 0.48, 0])
                          for _, mod, g in packs])

        # the printout: a prime, and the number of points of the curve modulo it (good primes up to 47)
        ap = CURVES["hero"]["ap_small"]
        listed = (3, 5, 7, 11, 13, 17, 19, 29, 31, 37, 41, 43, 47)
        px, py, step = -5.95, 2.12, 0.385
        head = VGroup(M("<i>p</i>", 26, MUTED).move_to([px - 0.3, py, 0]), M("<i>N<sub>p</sub></i>", 26, MUTED).move_to([px + 0.55, py, 0]))
        rule = Line([px - 0.7, py - 0.24, 0], [px + 1.0, py - 0.24, 0], stroke_color=MUTED, stroke_width=1.6)
        lines = VGroup()
        for k, q in enumerate(listed):
            y = py - 0.52 - k * step
            a = line_txt(str(q), 23, MUTED)
            b = line_txt(str(q + 1 - ap[str(q)]), 23, INK)
            a.move_to([px - 0.3, y, 0]).align_to([px - 0.08, 0, 0], RIGHT)
            b.move_to([px + 0.55, y, 0]).align_to([px + 0.78, 0, 0], RIGHT)
            lines.add(VGroup(a, b))
        row_of = {q: lines[k] for k, q in enumerate(listed)}

        self.voice(VO["n1"])
        self.play(FadeIn(head, shift=UP * 0.1), FadeIn(rule), FadeIn(full[: len(only)], shift=UP * 0.1), run_time=0.9)
        self.play(LaggedStart(*[FadeIn(ln, shift=RIGHT * 0.12) for ln in lines], lag_ratio=0.5),
                  run_time=self.span("They counted", floor=3.0), rate_func=linear)
        self.cue("counted the solutions")
        self.play(FadeIn(packs[0][2][0]), FadeIn(mods[0]), run_time=0.8)
        self.cue("modulo a prime")
        self.play(FadeIn(tail, shift=LEFT * 0.15), run_time=0.7)
        self.hold(ambient=self.amb(tail, amp=0.08))

        self.voice(VO["n2"])
        for k, (lead, number) in enumerate((("Modulo five", "eight"), ("Modulo seven", "twelve"),
                                            ("Modulo eleven", "ten."), ("Modulo thirteen", "nineteen"))):
            q, _, g = packs[k]
            self.cue(lead, lead=0.5)
            intro = [] if k == 0 else [FadeIn(g[0]), FadeIn(mods[k])]
            self.play(*intro, LaggedStart(*[FadeIn(d, scale=0.3) for d in [*g[1], g[2]]], lag_ratio=0.12),
                      run_time=min(1.5, max(0.7, self.until(number) - 0.05)))
            self.cue(number, lead=0.15)
            self.play(FadeIn(counts[k], shift=UP * 0.12), row_of[q][1].body.animate.set_color(POINT_C),
                      row_of[q][0].body.animate.set_color(POINT_C), run_time=0.4)
        self.hold(ambient=self.amb(*counts, amp=0.08))

        # the product of the counts, for the four curves
        self.voice(VO["n3"])
        self.play(FadeOut(VGroup(row, mods, counts, full, head, rule, lines), shift=UP * 0.2), run_time=0.7)
        cut = np.array([x for x, _ in CURVES["r0"]["product"]], dtype=float)
        u = np.log(np.log(cut))
        ax, furn = axes_frame((0.45, 2.66), (0, 10), 8.4, 4.5,
                              x_ticks=[(math.log(math.log(10**k)), "10" if k == 1 else f"10<sup>{k}</sup>") for k in range(1, 7)],
                              y_ticks=[(math.log(10**k), "1" if k == 0 else ("10" if k == 1 else f"10<sup>{k}</sup>")) for k in range(5)])
        VGroup(ax, furn).move_to([-0.75, -0.72, 0])
        xlab = M("<i>x</i>", 28, MUTED).next_to(ax.c2p(2.66, 0), RIGHT, buff=0.2)
        fo = M("∏<sub><i>p</i> ≤ <i>x</i></sub>  <i>N<sub>p</sub></i> / <i>p</i>", 38)
        ff = M("∏<sub><i>p</i> ≤ <i>x</i></sub>  <i>N<sub>p</sub></i> / <i>p</i>   ≈   <i>C</i> · (log <i>x</i>)"
               f'<sup><span foreground="{POINT_C}"><i>r</i></span></sup>', 38)
        ff.move_to([ax.c2p(0.45, 10)[0] + 0.45 + ff.width / 2, 2.5, 0])
        f_head, f_tail = ff[: len(fo)], ff[len(fo):]
        traces = [trace(ax, u, [v for _, v in CURVES[n]["product"]], RANK_C[i], 3.6) for i, n in enumerate(RANKED)]
        ends = VGroup(*[M(f"rank {i}", 28, RANK_C[i]).next_to(traces[i].get_end(), RIGHT, buff=0.22) for i in range(4)])
        self.cue("multiplied")
        self.play(FadeIn(f_head, shift=UP * 0.1), FadeIn(ax), FadeIn(furn), FadeIn(xlab), run_time=1.0)
        self.cue("more and more")
        self.play(*[Create(t, rate_func=linear) for t in traces], run_time=self.span("For a curve of rank zero", floor=2.5))
        for i, phrase in enumerate(("stays flat", "it climbs", "climbs faster", "faster still")):
            self.cue(phrase, lead=0.45)
            self.play(FadeIn(ends[i], shift=RIGHT * 0.1),
                      ShowPassingFlash(traces[i].copy().set_stroke(pulse_c(RANK_C[i]), 6), time_width=0.35), run_time=0.9)
        self.hold()

        self.voice(VO["n4"])
        self.cue("is written", ambient=lambda rt: [LaggedStart(*[ShowPassingFlash(t.copy().set_stroke(pulse_c(RANK_C[i]), 5.5), time_width=0.3)
                                                                 for i, t in enumerate(traces)], lag_ratio=0.25, run_time=rt)])
        self.play(FadeIn(f_tail, shift=LEFT * 0.12), run_time=0.8)
        self.settle(ambient=lambda rt: throbs(list(ends), rt, amp=0.06))
        self.wipe(keep_title=True)

    # ---- 4 · the L-function and the conjecture --------------------------------------- #
    def lpanel(self, i, cy, w=2.9, h=2.0, s0=0.52, s1=1.48, ymax=0.46, x=None):
        """A curve's L-function near s = 1: (axis, dashed line at 1, its label, graph, dot)."""
        name, col = RANKED[i], RANK_C[i]
        x = GALLERY_X[i] if x is None else x

        def to(s, v):
            return np.array([x + (s - 1) / (s1 - s0) * w, cy + float(np.clip(v, -ymax, ymax)) / (2 * ymax) * h, 0])

        axis = Line(to(s0, 0), to(s1, 0), stroke_color=MUTED, stroke_width=2.0)
        one = DashedLine(to(1, -ymax), to(1, ymax), stroke_color=MUTED, stroke_width=2.0, dash_length=0.07).set_stroke(opacity=0.85)
        lab = M("<i>s</i> = 1", 24, MUTED).next_to(to(1, -ymax), DOWN, buff=0.12)
        pts = [to(s, v) for s, v in CURVES[name]["L"] if s0 <= s <= s1]
        graph = VMobject(stroke_color=col, stroke_width=4.5).set_points_as_corners(pts)
        dot = rim_dot(to(1, CURVES[name]["L_at_1"][0]), mix(col, INK, 0.3))
        return axis, one, lab, graph, dot

    def scene_conjecture(self):
        self.chapter("What is the problem?", enter=False)
        euler = M("<i>L</i>(<i>E</i>, <i>s</i>)  =  ∏<sub><i>p</i> ∤ <i>N</i></sub> (1 − <i>a<sub>p</sub></i> <i>p</i><sup>−<i>s</i></sup>"
                  " + <i>p</i><sup>1−2<i>s</i></sup>)<sup>−1</sup>  ·  ∏<sub><i>p</i> | <i>N</i></sub> (1 − <i>a<sub>p</sub></i> "
                  "<i>p</i><sup>−<i>s</i></sup>)<sup>−1</sup>", 38)
        clamp_width(euler, 12.6).move_to([0, 2.2, 0])
        ap = M("<i>a<sub>p</sub></i>  =  <i>p</i> + 1 − <i>N<sub>p</sub></i>", 30, MUTED).move_to([0, 1.3, 0])
        cy = -0.5
        panels = [self.lpanel(i, cy, h=1.8) for i in range(4)]
        orders = VGroup(*[M(f"order {i}", 28, RANK_C[i]).move_to([GALLERY_X[i], cy - 0.9 - 0.82, 0]) for i in range(4)])

        self.voice(VO["l1"])
        self.play(Write(euler), run_time=max(2.0, self.until("packed") + 1.2))
        self.play(FadeIn(ap, shift=UP * 0.1), run_time=0.7)
        self.look(ap, amp=0.06)
        self.cue("What matters")
        self.play(LaggedStart(*[AnimationGroup(Create(a), Create(o), FadeIn(lb)) for a, o, lb, _, _ in panels], lag_ratio=0.15),
                  run_time=1.6)
        self.hold(ambient=lambda rt: throbs([lb for _, _, lb, _, _ in panels], rt, amp=0.12))

        self.voice(VO["l2"])
        for i, phrase in enumerate(("rank zero", "rank one", "rank two", "rank three")):
            _, _, _, graph, dot = panels[i]
            self.cue(phrase)
            self.play(Create(graph, rate_func=smooth), run_time=1.5)
            self.play(FadeIn(dot, scale=0.3), FadeIn(orders[i], shift=UP * 0.1), run_time=0.6)
            self.look(dot, amp=0.45)
        self.hold(ambient=lambda rt: throbs([d for *_, d in panels], rt, amp=0.35))

        self.voice(VO["l3"])
        lats, ranks = [], VGroup()
        units = {"r1": 0.95, "r2": 0.47, "r3": 0.38}
        for i, name in enumerate(RANKED):
            x, col = GALLERY_X[i], RANK_C[i]
            if name == "r0":
                lats.append(torsion_ring(5, col, radius=0.5, dot=0.045).move_to([x, 2.08, 0]))
            else:
                lats.append(Lattice(CURVES[name]["basis"], col, unit=units[name], radius=0.74, reach=4 if name != "r3" else 3,
                                    dot=0.035).place([x, 2.08, 0]))
            ranks.add(M(f"rank {i}", 28, col).move_to([x, 1.02, 0]))
        lats[3].add_updater(lambda m, dt: m.spin(dt))
        statement = M(BSD_EQ, 42).move_to([0, -3.08, 0])
        self.play(FadeOut(VGroup(euler, ap), shift=UP * 0.15), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(lt, scale=0.7) for lt in lats], lag_ratio=0.12), FadeIn(ranks), run_time=1.3)
        self.cue("equals", ambient=self.amb(*ranks, *orders, amp=0.07))
        self.play(Write(statement), run_time=1.6)
        self.play(ripple(statement, color=POINT_C, buff=0.18, run_time=1.0))
        self.settle(ambient=lambda rt: throbs([*ranks, *orders], rt, amp=0.07))
        self.wipe()


    # ---- 5 · the paper and its Lean proof ------------------------------------------ #
    def scene_paper(self):
        self.chapter("Is the proof valid?")
        pw = 3.6
        ph = pw * 2200 / 1700
        slot = slot_rect(pw, ph).move_to([-4.45, -0.3, 0])
        page = PageShot(slot, HERE / "assets" / "paper_p1.jpg", dim=0.07)
        sheets = VGroup(*[Rectangle(width=pw, height=ph, stroke_color=EDGE, stroke_width=1.0,
                                    fill_color=mix(CREAM, BG, 0.12 + 0.05 * k), fill_opacity=1.0)
                          .move_to(slot.get_center() + np.array([0.034 * k, -0.03 * k, 0])) for k in range(9, 0, -1)])
        count = ValueTracker(1)
        cpos = np.array([slot.get_center()[0] + 0.15, slot.get_bottom()[1] - 0.68, 0])
        pages = live_number(count, fmt="{:.0f} pages", fs=27, color=MUTED, anchor=lambda m: m.move_to(cpos))

        # Theorem 1.1, lifted off the page (the crop is x 205..1065, y 1800..1908 of the 1700 x 2200 page)
        u0, u1, v0, v1 = 205 / 1700, 1065 / 1700, 1800 / 2200, 1908 / 2200
        mark = Rectangle(width=(u1 - u0) * pw, height=(v1 - v0) * ph, stroke_color=GOLD, stroke_width=2.6)
        mark.move_to([slot.get_left()[0] + (u0 + u1) / 2 * pw, slot.get_top()[1] - (v0 + v1) / 2 * ph, 0])
        tw, th = shot_size(HERE / "assets" / "paper_thm.jpg")
        tw2, th2 = shot_size(HERE / "assets" / "paper_thm2.jpg")
        tslot = slot_rect(6.6, 6.6 * th / tw).move_to([2.45, 2.18, 0])  # "Theorem 1.1. For every elliptic curve E/Q,"
        dslot = slot_rect(6.4, 6.4 * th2 / tw2).move_to([2.45, 1.28, 0])  # its display, as large as the film's own formulas
        thm = PageShot(tslot, HERE / "assets" / "paper_thm.jpg", dim=0.0, mode="ink")
        thm2 = PageShot(dslot, HERE / "assets" / "paper_thm2.jpg", dim=0.0, mode="ink")
        frame = SurroundingRectangle(VGroup(tslot, dslot), buff=0.22, corner_radius=0.12, color=GOLD, stroke_width=2.2)
        card = frame.copy().set_stroke(width=0).set_fill(CREAM, opacity=0.0)  # the theorem is lifted onto a cream card

        self.voice(VO["p1"])
        self.add(sheets, page)
        page.alpha = 0.0
        self.play(FadeIn(sheets, shift=UP * 0.2), Tween(page, alpha=1.0), run_time=1.0)
        self.add(pages)
        self.play(count.animate.set_value(SRC["pages"]["bsd"]), run_time=self.span("Its first theorem", floor=1.8, lead=0.6),
                  rate_func=rate_functions.ease_out_sine)
        self.cue("Its first theorem")
        self.play(Create(mark), run_time=0.8)
        self.add(card, thm, thm2)
        thm.alpha = thm2.alpha = 0.0
        self.play(TransformFromCopy(mark, frame), card.animate.set_fill(opacity=1.0),
                  Tween(thm, alpha=1.0, run_time=1.2), Tween(thm2, alpha=1.0, run_time=1.2), run_time=1.2)
        self.hold(ambient=lambda rt: [Throb(frame, rt, amp=0.012)])

        # the Lean library: one cell per module
        gw = 6.5
        gslot = slot_rect(gw, gw * 93 / 158).move_to([2.8, -1.25, 0])
        grid = ModuleGrid(gslot)
        files = VGroup(M(f"{SRC['lean']['modules']:,}", 46, LEAN_C), T("Lean files", 23, MUTED)).arrange(DOWN, buff=0.16)
        lines = VGroup(M(f"{SRC['lean']['lines']:,}", 46, LEAN_C), T("lines", 23, MUTED)).arrange(DOWN, buff=0.16)
        files.move_to([1.15, 1.72, 0])
        lines.move_to([4.5, 1.72, 0])
        lines[1].align_to(files[1], DOWN)

        def scanning(rt):  # a front passes over the cells: a machine going through them
            grid.scan = 0.0
            return [Tween(grid, scan=1.05, run_time=rt, rate_func=linear)]

        self.voice(VO["p2"])
        self.cue("But the proof also", ambient=self.amb(frame, amp=0.012))
        self.add(grid)
        grid.alpha = 0.0
        self.play(FadeOut(VGroup(frame, mark)), FadeOut(card), Tween(thm, alpha=0.0), Tween(thm2, alpha=0.0), run_time=0.6)
        self.remove(thm, thm2)
        self.play(Tween(grid, alpha=1.0), run_time=1.0)
        self.cue("about fifteen thousand", ambient=scanning)
        self.play(FadeIn(files, shift=UP * 0.12), run_time=0.6)
        self.cue("two million", ambient=scanning)
        self.play(FadeIn(lines, shift=UP * 0.12), run_time=0.6)
        self.hold(ambient=scanning)

        self.voice(VO["p3"])
        self.cue("rebuilt", ambient=scanning)
        grid.scan = -1.0
        self.play(Tween(grid, done=1.0, run_time=self.span("ran it", floor=3.0), rate_func=linear))
        back = RoundedRectangle(width=4.5, height=3.05, corner_radius=0.18, stroke_color=LEAN_C, stroke_width=2.2,
                                fill_color=CREAM, fill_opacity=0.97).move_to(gslot)
        ticks = VGroup(*[make_tick(LEAN_C, sw=4.5, scale=0.42).move_to(
            back.get_center() + np.array([(c - 3.5) * 0.47, 0.98 - r * 0.33, 0])) for r in range(6) for c in range(8)])
        total = M(f"{SRC['lean']['checks']} / {SRC['lean']['checks']}", 36, INK).move_to(back.get_center() + DOWN * 1.12)
        self.play(FadeIn(back), run_time=0.5)  # six statements (rows), eight checks each (columns)
        self.play(LaggedStart(*[Create(t) for t in ticks], lag_ratio=0.03),
                  run_time=self.span("All forty eight", floor=1.6, cap=4.5))
        self.cue("All forty eight")
        self.play(FadeIn(total, shift=UP * 0.1), ripple(back, color=LEAN_C, buff=0.06, grow=1.05, run_time=1.0), run_time=1.0)
        self.settle(ambient=lambda rt: [Throb(total, rt, amp=0.06)])
        self.wipe(keep_title=True)

    # ---- 6 · the statement the checker checked ------------------------------------------ #
    def scene_statement(self):
        self.chapter("Is the proof valid?", enter=False)
        two = "meromorphicOrderAt L 1 = Module.finrank ℤ E.Point"
        spec = [(0, "def WeakBSD : Prop :="),
                (1, "∃ L : ℂ → ℂ, HasMeromorphicContinuation E L ∧"),
                (2, two),
                (0, ""),
                (0, "variable (E : Affine ℚ) [E.IsElliptic]"),
                (0, "theorem weakBSD : NumberField.WeakBSD E")]
        panel, lines = code_panel(spec, {"def": KW, "theorem": KW, "variable": KW, "Prop": FUNC, "∃": KW},
                                  title="FormalConjectures/Millennium/BSD.lean", fs=21, target_w=10.6, target_h=2.7,
                                  line_buff=0.1, comment="")
        panel.move_to([0, 1.0, 0])
        panel.shift(UP * (2.86 - panel.get_top()[1]))
        my = panel.get_bottom()[1] - 1.0  # the two pictures sit under the panel
        order_c, rank_c = RANK_C[2], POINT_C
        left = span_of(lines[2], two, "meromorphicOrderAt L 1")
        right = span_of(lines[2], two, "Module.finrank ℤ E.Point")
        box_l = SurroundingRectangle(left, buff=0.08, corner_radius=0.07, color=order_c, stroke_width=2.4).set_fill(order_c, opacity=0.12)
        box_r = SurroundingRectangle(right, buff=0.08, corner_radius=0.07, color=rank_c, stroke_width=2.4).set_fill(rank_c, opacity=0.12)

        # the two pictures the film has drawn all along
        axis, one, lab, graph, dot = self.lpanel(2, my, w=2.9, h=1.3, x=box_l.get_center()[0])
        zero = VGroup(axis, one, graph, dot)
        lat = Lattice(CURVES["r2"]["basis"], RANK_C[2], unit=0.45, radius=0.72, dot=0.038).place([box_r.get_center()[0], my, 0])
        under = panel.get_bottom()[1] - 0.08  # the links leave from under the panel: they cross no line of code
        link_l = Line([box_l.get_center()[0], under, 0], [box_l.get_center()[0], my + 0.72, 0], stroke_color=order_c, stroke_width=2.2)
        link_r = Line([box_r.get_center()[0], under, 0], [box_r.get_center()[0], my + 0.78, 0], stroke_color=rank_c, stroke_width=2.2)
        equals = M("=", 54).move_to([(box_l.get_center()[0] + box_r.get_center()[0]) / 2, my, 0])
        name_l = M("order of the zero", 26, order_c).move_to([box_l.get_center()[0], my - 1.05, 0])
        name_r = M("rank", 26, rank_c).move_to([box_r.get_center()[0], my - 1.05, 0])

        self.voice(VO["p4"])
        self.play(FadeIn(VGroup(soft_shadow(panel[0]), panel), shift=UP * 0.2), run_time=1.2)
        self.look(lines[5], amp=0.03)
        self.cue("That statement is short")
        self.focus(panel, lines, [0, 1, 2], color=AMBER, rt=0.6)
        self.look(lines[2], amp=0.025)
        self.cue("written by other people")
        written = T("22 October 2026", 21, GOLD)
        written.move_to([panel[0].get_right()[0] - 0.35 - written.width / 2, panel[1].get_center()[1], 0])
        self.play(self.hlrect.animate.set_fill(opacity=0.0), Indicate(panel[3], color=GOLD, scale_factor=1.2),
                  FadeIn(written, shift=LEFT * 0.15), run_time=1.2)
        self.look(written, amp=0.1)
        self.cue("On one side")
        self.play(FadeIn(box_r), Create(link_r), run_time=0.6)
        self.play(FadeIn(lat, scale=0.7), FadeIn(name_r, shift=UP * 0.1), run_time=0.7)
        self.cue("On the other")
        self.play(FadeIn(box_l), Create(link_l), run_time=0.6)
        self.play(FadeIn(zero, scale=0.85), FadeIn(name_l, shift=UP * 0.1), FadeIn(equals), run_time=0.7)
        self.hold(ambient=lambda rt: throbs([box_l, box_r], rt, amp=0.03))

        # what is still missing: a timeline
        self.voice(VO["p5"])
        self.play(FadeOut(VGroup(lat, zero, link_l, link_r, equals, name_l, name_r, written)), run_time=0.6)
        ty = my - 0.25
        xs = [-5.75, -3.25, -0.6, 1.9, 3.95, 5.75]
        rail = Line([xs[0], ty, 0], [xs[-1], ty, 0], stroke_color=MUTED, stroke_width=2.4)
        done = Line([xs[0], ty, 0], [xs[2], ty, 0], stroke_color=LEAN_C, stroke_width=4.5)
        nodes = VGroup(*[Circle(radius=0.15, stroke_color=LEAN_C if k < 3 else MUTED, stroke_width=3.2)
                         .set_fill(LEAN_C if k < 3 else CREAM, opacity=1.0).move_to([x, ty, 0]) for k, x in enumerate(xs)])
        above = VGroup(*[T(t, 22, INK).move_to([xs[k], ty + 0.52, 0])
                         for k, t in enumerate(["22 Oct 2026", "19 Dec 2026", "20 Dec 2026"])])
        below = VGroup(*[T(t, 22, INK if k < 3 else MUTED).move_to([xs[k], ty - 0.52, 0])
                         for k, t in enumerate(["statement", "proof posted", "checked by machine", "refereed", "+ 2 years", "prize"])])
        keep_inside(above[0]), keep_inside(below[0])
        self.play(Create(rail), LaggedStart(*[FadeIn(n, scale=0.5) for n in nodes[3:]], lag_ratio=0.2),
                  FadeIn(below[3:]), run_time=1.0)
        for k in range(3):
            self.play(FadeIn(nodes[k], scale=0.5), FadeIn(above[k]), FadeIn(below[k]),
                      *([Create(Line([xs[k - 1], ty, 0], [xs[k], ty, 0], stroke_color=LEAN_C, stroke_width=4.5))] if k else []),
                      run_time=0.55)
        del done
        self.look(nodes[2], amp=0.3)
        for k, phrase in ((3, "refereed publication"), (4, "two years")):
            self.cue(phrase)
            self.play(Indicate(nodes[k], color=GOLD, scale_factor=1.5), Indicate(below[k], color=GOLD, scale_factor=1.15), run_time=1.0)
        self.settle(ambient=lambda rt: throbs([nodes[5]], rt, amp=0.25))
        self.wipe()

    # ---- 7 · the two halves, and the bridge between them --------------------------------- #
    def scene_bridge(self):
        self.chapter("How was it solved?")
        lat = Lattice(CURVES["r2"]["basis"], RANK_C[2], unit=0.74, radius=1.2).place([-4.6, 0.75, 0])
        axis, one, lab, graph, dot = self.lpanel(2, 0.75, w=3.3, h=2.2, x=4.6)
        zero = VGroup(axis, one, graph, dot)
        nm_l = M("rank", 28, POINT_C).move_to([-4.6, -0.85, 0])
        nm_r = M("order of the zero", 28, RANK_C[2]).move_to([4.6, -0.85, 0])
        a1 = arr([-2.9, 1.3, 0], [2.6, 1.3, 0], color=HALF_C[0], sw=5, buff=0.0, tip=0.26)
        a2 = arr([2.6, 0.2, 0], [-2.9, 0.2, 0], color=HALF_C[1], sw=5, buff=0.0, tip=0.26)
        t1 = M("rank ≤ order", 30, HALF_C[0]).next_to(a1, UP, buff=0.16)
        t2 = M("order ≤ rank", 30, HALF_C[1]).next_to(a2, DOWN, buff=0.16)
        # the 896 pages, split as the table of contents splits them
        x0, x1, by = -5.6, 5.6, -2.35
        total = SRC["pages"]["bsd"]
        at = lambda page: x0 + (x1 - x0) * (page - 1) / (total - 1)  # noqa: E731
        (i0, i1), (j0, j1) = SRC["parts"]["I"], SRC["parts"]["II"]
        bar = VGroup(
            Rectangle(width=x1 - x0, height=0.34, stroke_width=0, fill_color=FAINT, fill_opacity=0.9).move_to([(x0 + x1) / 2, by, 0]),
            Rectangle(width=at(i1) - at(i0), height=0.34, stroke_width=0, fill_color=HALF_C[0], fill_opacity=0.92)
            .move_to([(at(i0) + at(i1)) / 2, by, 0]),
            Rectangle(width=at(j1) - at(j0), height=0.34, stroke_width=0, fill_color=HALF_C[1], fill_opacity=0.92)
            .move_to([(at(j0) + at(j1)) / 2, by, 0]))
        marks = VGroup(*[M(str(v), 22, MUTED).move_to([at(v), by - 0.5, 0]) for v in (i0, j0, total)])
        whole = M(f"{total} pages", 22, MUTED)  # one line, so the number and the word share a baseline
        whole.shift(marks[2].get_center() - whole[: len(str(total))].get_center())
        halves = VGroup(M("I", 30, HALF_C[0]).move_to([(at(i0) + at(i1)) / 2, by + 0.5, 0]),
                        M("II", 30, HALF_C[1]).move_to([(at(j0) + at(j1)) / 2, by + 0.5, 0]))
        marks.remove(marks[2])
        marks.add(whole[: len(str(total))])
        pg = whole[len(str(total)):]
        keep_inside(whole)

        self.voice(VO["b1"])
        self.play(FadeIn(lat, scale=0.8), FadeIn(zero, scale=0.9), FadeIn(nm_l), FadeIn(nm_r), run_time=1.0)
        self.cue("two halves")
        self.play(FadeIn(bar[0]), FadeIn(marks), FadeIn(pg), run_time=0.5)
        self.play(GrowFromEdge(bar[1], LEFT), GrowFromEdge(bar[2], LEFT), FadeIn(halves), run_time=1.0)
        way1 = Line([-2.9, 1.3, 0], [2.4, 1.3, 0])
        way2 = Line([2.6, 0.2, 0], [-2.7, 0.2, 0])
        flow1 = lambda rt: [packets(way1, HALF_C[0], n=max(3, int(rt * 1.6)), run_time=rt, r=0.07, lag=0.3)]  # noqa: E731
        flow2 = lambda rt: [packets(way2, HALF_C[1], n=max(3, int(rt * 1.6)), run_time=rt, r=0.07, lag=0.3)]  # noqa: E731
        self.cue("First", ambient=self.amb(halves[0], halves[1], amp=0.2))
        self.play(GrowArrow(a1), FadeIn(t1, shift=RIGHT * 0.2), Indicate(bar[1], color=mix(HALF_C[0], INK, 0.45), scale_factor=1.0), run_time=1.1)
        self.cue("Second", ambient=flow1)
        self.play(GrowArrow(a2), FadeIn(t2, shift=LEFT * 0.2), Indicate(bar[2], color=mix(HALF_C[1], INK, 0.45), scale_factor=1.0), run_time=1.1)
        self.hold(ambient=flow2)

        # the bridge: the paper's weighted sum over prime powers
        fw, fh = shot_size(HERE / "assets" / "paper_TL.jpg")
        fslot = slot_rect(8.6, 8.6 * fh / fw).move_to([0, 2.12, 0])
        formula = PageShot(fslot, HERE / "assets" / "paper_TL.jpg", dim=0.0, mode="ink")
        ax, furn = axes_frame((1.6, 13.95), (-0.45, 3.45), 9.2, 3.4,
                              x_ticks=[(math.log(10**k), "10" if k == 1 else f"10<sup>{k}</sup>") for k in range(1, 7)],
                              y_ticks=[(v, str(v)) for v in range(4)])
        VGroup(ax, furn).move_to([-0.55, -1.2, 0])
        xl = M("<i>e<sup>L</sup></i>", 28, MUTED).next_to(ax.c2p(13.95, -0.45), RIGHT, buff=0.2)
        goals = VGroup(*[DashedLine(ax.c2p(1.6, r), ax.c2p(13.95, r), stroke_color=RANK_C[r], stroke_width=1.8, dash_length=0.09)
                         .set_stroke(opacity=0.55) for r in range(4)])
        traces = [trace(ax, [l for l, _ in CURVES[n]["T"]], [t for _, t in CURVES[n]["T"]], RANK_C[i], 4.0)
                  for i, n in enumerate(RANKED)]
        reads = VGroup(*[M(f"{CURVES[n]['T_last']:.2f}", 27, RANK_C[i]).next_to(traces[i].get_end(), RIGHT, buff=0.18)
                         for i, n in enumerate(RANKED)])
        # the counts, prime by prime, then the paper's formula that adds them up
        tokens = VGroup(*[M(f"<i>N</i><sub>{q}</sub>", 34, INK) for q in (2, 3, 5, 7, 11, 13, 17, 19, 23, 29, 31)],
                        M("…", 34, INK)).arrange(RIGHT, buff=0.42, aligned_edge=DOWN).move_to([0, 2.12, 0])
        self.voice(VO["b2"])
        self.cue("the counts", lead=1.1, ambient=lambda rt: [*flow1(rt), *flow2(rt)])
        self.wipe(keep_title=True, rt=0.5)
        self.add(formula)
        formula.alpha = 0.0
        self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.12) for t in tokens], lag_ratio=0.5),
                  run_time=self.span("Add them up", floor=1.5, lead=0.5), rate_func=linear)
        self.play(FadeOut(tokens, shift=UP * 0.1), run_time=0.4)
        self.play(Tween(formula, alpha=1.0), run_time=0.8)
        self.cue("the sum converges")
        under = Line([fslot.get_center()[0] + 0.08 * fslot.width, fslot.get_bottom()[1] - 0.02, 0],
                     [fslot.get_right()[0], fslot.get_bottom()[1] - 0.02, 0], stroke_color=POINT_C, stroke_width=3.0)
        self.play(Create(under), run_time=0.8)
        self.look(under, amp=0.03)
        # ... which rests on a Riemann hypothesis for L(E, s): every zero on the line Re s = 1 (a drawing, not data)
        zx, zy = -2.6, -1.0
        strip = Rectangle(width=2.0, height=3.5, stroke_width=0, fill_color=CREAM, fill_opacity=0.75).move_to([zx, zy, 0])
        crit = Line([zx, zy - 1.75, 0], [zx, zy + 1.75, 0], stroke_color=INK, stroke_width=2.6)
        real = Line([zx - 1.6, zy, 0], [zx + 1.6, zy, 0], stroke_color=MUTED, stroke_width=2.0)
        heights = (0.0, 0.46, 0.71, 0.93, 1.22, 1.36, 1.58)
        zeros = VGroup(*[rim_dot([zx, zy + sg * h, 0], SKY, 0.07)
                         for h in heights for sg in ((1, -1) if h else (1,))])
        re1 = M("Re <i>s</i> = 1", 26, MUTED).next_to(crit, DOWN, buff=0.16)
        rh_pages = ValueTracker(0)
        rpos = np.array([2.2, zy + 0.25, 0])
        rh_count = live_number(rh_pages, fmt="{:.0f} pages", fs=40, color=INK, anchor=lambda m: m.move_to(rpos))
        rh_bar = Rectangle(width=3.4, height=0.2, stroke_width=0, fill_color=SKY, fill_opacity=0.85).move_to(rpos + DOWN * 0.62)
        rh = VGroup(strip, crit, real, zeros, re1, rh_bar)
        self.cue("That step rests", ambient=None)
        self.play(FadeIn(strip), Create(crit), Create(real), FadeIn(re1), run_time=0.9)
        self.play(LaggedStart(*[FadeIn(z, scale=0.3) for z in zeros], lag_ratio=0.12),
                  run_time=self.span("proved in", floor=1.2, cap=3.5))
        self.add(rh_count)
        self.play(rh_pages.animate.set_value(SRC["pages"]["elliptic_rh"]), GrowFromEdge(rh_bar, LEFT),
                  run_time=self.span("Here it is", floor=1.2, lead=0.8), rate_func=rate_functions.ease_out_sine)
        self.remove(rh_count)
        last = T(f"{SRC['pages']['elliptic_rh']} pages", 40, INK).move_to(rpos)
        self.add(last)
        self.play(FadeOut(VGroup(rh, last, under)), run_time=0.5)
        self.play(FadeIn(ax), FadeIn(furn), FadeIn(xl), LaggedStart(*[Create(g) for g in goals], lag_ratio=0.2), run_time=0.9)
        self.play(*[Create(t, rate_func=linear) for t in traces], run_time=self.span("it heads", floor=2.5))
        self.cue("it heads")
        self.play(LaggedStart(*[AnimationGroup(FadeIn(reads[i], shift=RIGHT * 0.1),
                                               ShowPassingFlash(goals[i].copy().set_stroke(RANK_C[i], 5, opacity=1), time_width=0.4))
                                for i in range(4)], lag_ratio=0.35), run_time=2.4)
        self.settle(ambient=lambda rt: throbs(list(reads), rt, amp=0.07))
        self.wipe(keep_title=True)

    # ---- 8 · why points force zeros ----------------------------------------------------- #
    def scene_forward(self):
        self.chapter("How was it solved?", enter=False)
        cub = Cubic(CURVES["hero"]["a"])
        pl = Plane((-3.95, -0.4), 1.12)
        box = (-6.75, 0.35, -3.6, 2.75)
        curve = curve_mob(cub, pl, box, width=4.5)
        flow = Flow(cub)
        vP = flow.of(1.0, 1.0)
        twice = flow.at(2 * vP)[0]
        assert abs(twice[0] + 1) < 1e-5 and abs(twice[1] - 1) < 1e-5, twice  # v is additive: v(2P) = 2 v(P)
        beads = Slide(flow, pl, box, np.linspace(0, flow.period, 64, endpoint=False) + 0.011,
                      lambda: Dot(radius=0.05, color=SKY))
        P = halo_dot().move_to(pl.p(1, 1))
        Pn = M("<i>P</i>", 32, POINT_C).next_to(P, DR, buff=0.08)
        half = M("I", 34, HALF_C[0]).move_to([-6.3, 2.45, 0])

        # the same points on a circle: the real curve is a circle group, the point at infinity on top
        rc, rr = np.array([3.75, -0.3, 0]), 2.0
        wheel = Circle(radius=rr, stroke_color=INK, stroke_width=3.0).move_to(rc).set_stroke(opacity=0.55)
        ring = Ring(flow.period, rc, rr, beads.vs, lambda: Dot(radius=0.05, color=SKY))
        O = Dot(ring.where(0.0), radius=0.085, color=INK)
        On = M("<i>O</i>", 30, INK).next_to(O, UP, buff=0.12)
        P2 = halo_dot().move_to(ring.where(vP))
        P2n = M("<i>P</i>", 32, POINT_C).move_to(P2.get_center() + 0.42 * (rc - P2.get_center()) / np.linalg.norm(rc - P2.get_center()))
        same = M("≅", 54, MUTED).move_to([0.95, -0.3, 0])
        circle = VGroup(wheel, ring, O, On, P2, P2n, same)

        self.voice(VO["f1"])
        self.play(Create(curve), FadeIn(half), run_time=1.3)
        self.cue("A rational point")
        self.play(FadeIn(P, scale=0.3), FadeIn(Pn), run_time=0.6)
        self.add(beads)
        beads.gain = 0.0
        self.play(Tween(beads, gain=1.0), FadeIn(circle), run_time=0.8)
        self.cue("slide the curve")
        self.play(Tween(beads, s=vP, run_time=self.span("every point", floor=2.0), rate_func=smooth),
                  Tween(ring, s=vP, run_time=self.span("every point", floor=2.0), rate_func=smooth))
        rest = max(2.0, self.time_left(0.2))
        self.play(Tween(beads, s=2 * vP, run_time=rest, rate_func=smooth), Tween(ring, s=2 * vP, run_time=rest, rate_func=smooth))
        beads.rate = ring.rate = flow.period / 26  # and they keep sliding, slowly, to the end of the scene

        # chosen points slide; the height of what vanishes there changes like t²
        marks = Slide(flow, pl, box, np.array([0.30, 0.52, 0.66]) * flow.period,
                      lambda: Circle(radius=0.12, stroke_color=BERRY, stroke_width=4.5), stroke=True)
        ax, _ = axes_frame((0, 1.08), (0, 1.15), 4.3, 3.0)
        ax.move_to([3.75, 0.25, 0])
        xl = M("slide <i>t</i>", 26, MUTED).next_to(ax.c2p(1.08, 0), DOWN, buff=0.2).shift(LEFT * 0.5)
        yl = T("height", 24, MUTED).next_to(ax.c2p(0, 1.15), UP, buff=0.14)
        para = VMobject(stroke_color=POINT_C, stroke_width=5).set_points_as_corners(
            [ax.c2p(t, t * t) for t in np.linspace(0, 1, 60)])
        law = M("<i>m</i> · <i>t</i>²", 36, POINT_C).next_to(ax.c2p(1, 1), LEFT, buff=0.35)
        self.voice(VO["f2"])
        self.cue("vanish at chosen")
        self.add(marks)
        marks.gain = 0.0
        self.play(Tween(marks, gain=1.0), Tween(beads, gain=0.35), FadeOut(circle), run_time=0.7)
        self.cue("Slide the points")
        self.play(FadeIn(ax), FadeIn(xl), FadeIn(yl), run_time=0.6)
        self.cue("its height")
        self.play(Tween(marks, s=vP, rate_func=smooth), Create(para, rate_func=smooth), run_time=max(2.6, self.time_left(-0.6)))
        self.play(FadeIn(law, shift=LEFT * 0.1), run_time=0.5)
        self.hold()

        # one array, added up two ways
        self.voice(VO["f3"])
        self.play(FadeOut(VGroup(ax, xl, yl, para, law)), run_time=0.5)
        rows, cols, cs = 5, 8, 0.5
        rng = np.random.default_rng(8)
        vals = rng.uniform(0.25, 1.0, size=(rows, cols))
        centre = np.array([3.1, 0.85, 0])
        cells = VGroup(*[VGroup(*[Square(side_length=cs * 0.9, stroke_width=0, fill_color=mix(CREAM, SKY, float(vals[r, c]) * 0.9), fill_opacity=1.0)
                                  .move_to(centre + np.array([(c - (cols - 1) / 2) * cs, ((rows - 1) / 2 - r) * cs, 0]))
                                  for c in range(cols)]) for r in range(rows)])
        row_boxes = [SurroundingRectangle(cells[r], buff=0.03, color=INK, stroke_width=3, corner_radius=0.05) for r in range(rows)]
        col_boxes = [SurroundingRectangle(VGroup(*[cells[r][c] for r in range(rows)]), buff=0.03, color=INK, stroke_width=3,
                                          corner_radius=0.05) for c in range(cols)]
        low = M("≥  2<i>m</i>", 36, INK).next_to(cells, RIGHT, buff=0.3)
        high = M("≤  <i>m</i> + 𝒬", 36, INK).next_to(cells, DOWN, buff=0.3)
        keep_inside(low)
        chain = M("2<i>m</i>   ≤   <i>m</i> + 𝒬", 42).move_to([3.1, -2.05, 0])
        chain2 = M("<i>m</i>   ≤   𝒬", 42).move_to([3.1, -2.05, 0])
        final = M("mean of 𝒬   →   ord<sub><i>s</i> = 1</sub> <i>L</i>(<i>E</i>, <i>s</i>)", 36).move_to([3.1, -2.95, 0])
        keep_inside(final)
        self.cue("in two ways")
        self.play(LaggedStart(*[FadeIn(c, scale=0.6) for r in cells for c in r], lag_ratio=0.02), run_time=1.3)
        self.cue("Counted along the rows")
        self.play(LaggedStart(*[Succession(FadeIn(b, run_time=0.15), FadeOut(b, run_time=0.35)) for b in row_boxes], lag_ratio=0.5),
                  run_time=self.span("two m", floor=1.4, cap=2.6))
        self.play(FadeIn(low, shift=LEFT * 0.1), run_time=0.4)
        self.cue("Counted along the columns")
        self.play(LaggedStart(*[Succession(FadeIn(b, run_time=0.15), FadeOut(b, run_time=0.35)) for b in col_boxes], lag_ratio=0.5),
                  run_time=self.span("at most m", floor=1.4, cap=2.6))
        self.play(FadeIn(high, shift=UP * 0.1), run_time=0.4)
        self.look(low, high, amp=0.06)
        self.cue("So the correction")
        self.play(FadeIn(chain, shift=UP * 0.1), run_time=0.6)
        self.play(ReplacementTransform(chain, chain2), run_time=0.7)
        self.look(chain2, amp=0.06)
        self.cue("on average")
        self.play(FadeIn(final, shift=UP * 0.1), run_time=0.7)
        self.play(ripple(final, color=HALF_C[0], buff=0.14, run_time=0.9))
        self.settle()
        self.wipe(keep_title=True)

    # ---- 9 · why zeros force points ------------------------------------------------------ #
    def scene_backward(self):
        self.chapter("How was it solved?", enter=False)
        half = M("II", 34, HALF_C[1]).move_to([-6.25, 2.45, 0])
        col = RANK_C[2]
        lx = -4.85
        axis, one, lab, graph, dot = self.lpanel(2, 1.5, w=3.0, h=1.7, x=lx)
        zero = VGroup(axis, one)
        order = M("order <i>r</i> = 2", 28, col).move_to([lx, 0.3, 0])
        # the trace the zero leaves in the counts: the weighted sum of scene 7, for this curve (real data)
        TL = CURVES["r2"]["T"]
        tax, _ = axes_frame((1.6, 13.95), (0.6, 2.3), 2.9, 1.5)
        tax.move_to([lx, -1.7, 0])
        goal = DashedLine(tax.c2p(1.6, 2), tax.c2p(13.95, 2), stroke_color=col, stroke_width=1.8, dash_length=0.08).set_stroke(opacity=0.6)
        two = M("2", 26, col).next_to(tax.c2p(13.95, 2), RIGHT, buff=0.12)
        sums = trace(tax, [l for l, _ in TL], [t for _, t in TL], col, 3.6)
        # a table of inner products of rank 4r: a drawing with exactly the spectrum the paper's sketch states
        # (4r eigenvalues equal to 1/4, the others zero); it is not computed from the curve
        n, r = 18, 2
        U, _ = np.linalg.qr(np.random.default_rng(4).normal(size=(n, 4 * r)))
        G = n / 4 * U @ U.T
        eig = np.sort(np.linalg.eigvalsh(G / n))[::-1]
        assert np.allclose(eig[: 4 * r], 0.25) and np.allclose(eig[4 * r:], 0.0, atol=1e-12), eig
        # on the warm page ``heatmap`` fills with flat tints from cream to the curve's colour
        table = heatmap(np.abs(G), col, cell=0.155, gap=0.02, lo=0.05, hi=0.95).move_to([-0.75, 0.75, 0])
        bx0, bw, by0, bu = 2.45, 0.215, -0.4, 9.2
        bars = VGroup(*[Rectangle(width=bw * 0.7, height=max(0.03, abs(v) * bu), stroke_width=0,
                                  fill_color=col if k < 4 * r else MUTED, fill_opacity=0.95)
                        .move_to([bx0 + (k + 0.5) * bw, by0 + max(0.03, abs(v) * bu) / 2, 0]) for k, v in enumerate(eig)])
        base = Line([bx0 - 0.08, by0, 0], [bx0 + n * bw + 0.08, by0, 0], stroke_color=MUTED, stroke_width=2.2)
        quarter = DashedLine([bx0 - 0.08, by0 + 0.25 * bu, 0], [bx0 + n * bw + 0.08, by0 + 0.25 * bu, 0], stroke_color=INK,
                             stroke_width=1.8, dash_length=0.08).set_stroke(opacity=0.7)
        qlab = M("1/4", 26, INK).next_to(quarter, LEFT, buff=0.12)
        brace = Line([bx0, by0 - 0.22, 0], [bx0 + 4 * r * bw, by0 - 0.22, 0], stroke_color=col, stroke_width=3.2)
        blab = M("4<i>r</i>", 30, col).next_to(brace, DOWN, buff=0.14)
        go1 = M("→", 44, MUTED).move_to([-2.72, 0.75, 0])
        go2 = M("→", 44, MUTED).move_to([1.3, 0.75, 0])

        def directions(o, d1, len1, len2, turn=1.0):
            """Two perpendicular arrows from ``o``: the first along ``d1``, and a right-angle mark."""
            d1 = np.array(d1, dtype=float) / np.linalg.norm(d1)
            d2 = turn * np.array([-d1[1], d1[0], 0.0])
            a = Arrow(o, o + len1 * d1, buff=0, color=POINT_C, stroke_width=6, tip_length=0.22)
            b = Arrow(o, o + len2 * d2, buff=0, color=POINT_C, stroke_width=6, tip_length=0.22)
            c = VMobject(stroke_color=POINT_C, stroke_width=2.2).set_points_as_corners(
                [o + 0.22 * d1, o + 0.22 * (d1 + d2), o + 0.22 * d2])
            return a, b, c

        e1, e2, corner = directions(np.array([1.3, -3.0, 0]), [0.95, 0.31, 0], 1.3, 1.3)

        self.voice(VO["k1"])
        self.play(FadeIn(half), FadeIn(zero), run_time=0.7)
        self.play(Create(graph, rate_func=linear), run_time=self.span("only a zero", floor=1.2))
        self.play(FadeIn(dot, scale=0.3), FadeIn(order, shift=UP * 0.1), run_time=0.5)
        self.look(dot, amp=0.5)
        self.cue("leaves a trace")
        self.play(FadeIn(tax), FadeIn(goal), FadeIn(two), run_time=0.5)
        self.play(Create(sums, rate_func=linear), run_time=self.span("a table of inner products", floor=1.5))
        self.play(FadeIn(go1), LaggedStart(*[FadeIn(c, scale=0.5) for row in table for c in row], lag_ratio=0.004), run_time=1.6)
        self.look(two, amp=0.2)
        self.cue("Its rank")
        self.play(FadeIn(go2), FadeIn(base), FadeIn(quarter), FadeIn(qlab),
                  LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.05), run_time=1.6)
        self.play(Create(brace), FadeIn(blab, shift=UP * 0.1), run_time=0.6)
        self.cue("independent directions", ambient=self.amb(*bars[: 4 * r], amp=0.05))
        self.play(GrowArrow(e1), GrowArrow(e2), run_time=0.9)
        self.play(Create(corner), run_time=0.4)
        self.hold(ambient=self.amb(e1, e2, amp=0.05))

        # each direction is pinned to a rational point: two real ones of this curve, P and -P - 3Q, whose
        # directions in its lattice are 84 degrees apart (bake.py)
        self.voice(VO["k2"])
        pair = CURVES["r2"]["pair"]
        gone = VGroup(zero, graph, dot, order, tax, goal, two, sums, table, bars, base, quarter, qlab, brace, blab, go1, go2)
        th, tpl = thumb("r2", (-3.55, -0.4), 5.3, 4.5, col, width=4.6)
        lat = Lattice(CURVES["r2"]["basis"], col, unit=0.95, radius=1.72).place([3.75, -0.75, 0])
        iu, iw = lat.coefs.index(tuple(pair["u"])), lat.coefs.index(tuple(pair["w"]))
        o = lat.centre
        vu, vw = lat.P[iu], lat.P[iw]
        turn = 1.0 if np.cross(vu, vw)[2] > 0 else -1.0
        f1, f2, fcorner = directions(o, vu, np.linalg.norm(vu), np.linalg.norm(vw), turn)
        lat.grown = 0.0
        lat.refresh()
        on_curve = [halo_dot(POINT_C, 0.09).move_to(tpl.p(*pair["Pu"])), halo_dot(POINT_C, 0.09).move_to(tpl.p(*pair["Pw"]))]
        in_lat = [halo_dot(POINT_C, 0.085).move_to(o + vu), halo_dot(POINT_C, 0.085).move_to(o + vw)]
        names = VGroup(M("<i>P</i><sub>1</sub>", 30, POINT_C).next_to(on_curve[0], UP, buff=0.14),
                       M("<i>P</i><sub>2</sub>", 30, POINT_C).next_to(on_curve[1], DR, buff=0.08),
                       M("<i>P</i><sub>1</sub>", 28, POINT_C).next_to(in_lat[0], UR, buff=0.1),
                       M("<i>P</i><sub>2</sub>", 28, POINT_C).next_to(in_lat[1], DL, buff=0.1))
        for nm in names[2:]:
            nm.add_background_rectangle(color=BG, opacity=0.88, buff=0.05)
        coords = VGroup(M("= " + pair["labels"][0], 28, POINT_C).next_to(names[0], RIGHT, buff=0.12),
                        M("= " + pair["labels"][1], 28, POINT_C).next_to(names[1], RIGHT, buff=0.12))
        tests = VGroup(*[VGroup(M(f"ℓ<sub>{k}</sub>", 30, INK), make_tick(LEAN_C, sw=4.5, scale=0.42)).arrange(RIGHT, buff=0.14)
                         for k in range(1, 6)]).arrange(RIGHT, buff=0.42).move_to([3.75, 2.25, 0])
        rk = M("rank 2", 28, col).move_to([3.75, -3.1, 0])
        self.play(FadeOut(gone), Create(th), ReplacementTransform(e1, f1), ReplacementTransform(e2, f2),
                  ReplacementTransform(corner, fcorner), run_time=1.3)
        self.look(f1, f2, amp=0.05)
        self.cue("pinned")
        self.play(FadeIn(in_lat[0], scale=0.3), FadeIn(in_lat[1], scale=0.3), FadeIn(names[2:]), run_time=0.6)
        self.play(TransformFromCopy(in_lat[0], on_curve[0]), TransformFromCopy(in_lat[1], on_curve[1]), run_time=1.1)
        self.play(FadeIn(names[:2], shift=UP * 0.1), run_time=0.4)
        self.cue("Tests at large primes")
        self.play(LaggedStart(*[AnimationGroup(FadeIn(t[0], shift=LEFT * 0.1), Succession(Wait(0.25), Create(t[1])))
                                for t in tests], lag_ratio=0.22), run_time=self.span("rational", floor=1.6, cap=3.0))
        self.look(*on_curve, amp=0.3)
        self.cue("rational")
        self.play(FadeIn(coords, shift=LEFT * 0.1), run_time=0.6)
        self.cue("perpendicular")
        self.add(lat)
        self.bring_to_back(lat)
        self.play(Tween(lat, grown=1.0, run_time=1.6, rate_func=rate_functions.ease_out_cubic), FadeIn(rk), run_time=1.6)
        self.hold(ambient=self.amb(*on_curve, *in_lat, amp=0.3))
        self.wipe(keep_title=True, rt=0.6)

        # what it stands on: the six papers of the argument, by number of pages
        self.voice(VO["k3"])
        pg = SRC["pages"]
        books = [(("Arithmetic", "tensor", "geometry"), pg["atg"], "11 Dec", LILAC),
                 (("Riemann", "hypothesis for", "number fields"), pg["dedekind"], "11 Dec", SLATE),
                 (("Adelic", "comparison", ""), pg["adelic"], "14 Dec", SLATE),
                 (("Riemann", "hypothesis for", "elliptic curves"), pg["elliptic_rh"], "19 Dec", SKY),
                 (("Finiteness of", "Tate–Shafarevich", "groups"), pg["sha"], "19 Dec", SLATE),
                 (("The rank", "conjecture", ""), pg["bsd"], "19 Dec", POINT_C)]
        base_y, k = -1.45, 0.0034
        group, bars2, nums = VGroup(), [], []
        for i, (title, pages, date, c) in enumerate(books):
            x = -5.5 + i * 2.2
            bar = Rectangle(width=1.3, height=pages * k, stroke_width=0, fill_color=c, fill_opacity=0.9).move_to([x, base_y + pages * k / 2, 0])
            num = M(f"{pages}", 30, INK).next_to(bar, UP, buff=0.14)
            rows_ = [line_txt(t, 21, INK) for t in title if t] + [line_txt(date, 20, MUTED)]
            name = VGroup()
            for j, row in enumerate(rows_):  # every paper's lines sit on the same four baselines
                jj = j if j < len(rows_) - 1 else 3
                name.add(row.move_to([x, base_y - 0.34 - jj * 0.36, 0]))
            bars2.append(bar), nums.append(num)
            group.add(name)
        floor = Line([-6.4, base_y, 0], [6.4, base_y, 0], stroke_color=MUTED, stroke_width=2.0)
        total = ValueTracker(0)
        tpos = np.array([-3.3, 1.75, 0])
        sum_lab = live_number(total, fmt="{:,.0f} pages", fs=40, color=INK, anchor=lambda m: m.move_to(tpos))
        self.play(FadeIn(floor), LaggedStart(*[FadeIn(g, shift=UP * 0.1) for g in group], lag_ratio=0.15), run_time=1.6)
        self.cue("arithmetic tensor geometry", lead=0.5)
        self.play(GrowFromEdge(bars2[0], DOWN), FadeIn(nums[0]), Indicate(group[0][:3], color=LILAC, scale_factor=1.12), run_time=1.0)
        self.look(nums[0], amp=0.12)
        self.cue("eight days earlier")
        self.play(Indicate(group[0][-1], color=POINT_C, scale_factor=1.35), Indicate(group[5][-1], color=POINT_C, scale_factor=1.35),
                  run_time=1.2)
        self.cue("With its companion")
        self.play(LaggedStart(*[AnimationGroup(GrowFromEdge(bars2[i], DOWN), FadeIn(nums[i])) for i in range(1, 6)],
                              lag_ratio=0.3), run_time=self.span("about two thousand", floor=1.6))
        self.add(sum_lab)
        self.play(total.animate.set_value(sum(b[1] for b in books)), run_time=self.span("Experts", floor=1.4, lead=0.6), rate_func=smooth)
        self.remove(sum_lab)
        final = T(f"{sum(b[1] for b in books):,} pages", 40, INK).move_to(tpos)
        self.add(final)
        self.look(nums[0], group[0], amp=0.07)
        self.settle()
        self.wipe()

    # ---- 10 · what it changes -------------------------------------------------------------- #
    def scene_impact(self):
        self.chapter("What would it change?")
        rows = FACTS["congruent"][:40]
        cw, sy = 0.325, 2.3
        sx = -cw * 39 / 2
        cells = VGroup(*[RoundedRectangle(width=cw * 0.9, height=0.46, corner_radius=0.06, stroke_width=0,
                                          fill_color=CREAM, fill_opacity=0.9).move_to([sx + k * cw, sy, 0]) for k in range(40)])
        nums = VGroup(*[T(str(k + 1), 19, INK).move_to(cells[k]) for k in range(40)])

        def triangle(a, b, unit, corner, labels, area):
            A, B, C = corner, corner + RIGHT * a * unit, corner + UP * b * unit
            tri = Polygon(A, B, C, stroke_color=INK, stroke_width=4, fill_color=POINT_C, fill_opacity=0.16)
            sq = Square(side_length=0.18, stroke_color=INK, stroke_width=2).move_to(A + np.array([0.09, 0.09, 0]))
            la = M(labels[0], 28).next_to((A + B) / 2, DOWN, buff=0.18)
            lb = M(labels[1], 28).next_to((A + C) / 2, LEFT, buff=0.18)
            mid = (B + C) / 2
            nrm = np.array([b, a, 0]) / math.hypot(a, b)
            lc = M(labels[2], 28).move_to(mid + nrm * 0.36)
            ar = M(str(area), 44, POINT_C).move_to((A + B + C) / 3 + np.array([-0.08 * a * unit, -0.05, 0]))
            return VGroup(tri, sq, la, lb, lc, ar)

        t6 = triangle(4, 3, 0.8, np.array([-5.75, -2.35, 0]), ("4", "3", "5"), 6)
        t5 = triangle(20 / 3, 3 / 2, 0.8, np.array([0.55, -1.75, 0]), ("20/3", "3/2", "41/6"), 5)

        self.voice(VO["m1"])
        self.play(LaggedStart(*[AnimationGroup(FadeIn(c), FadeIn(nm)) for c, nm in zip(cells, nums)], lag_ratio=0.06),
                  run_time=self.span("Which whole numbers", floor=2.0), rate_func=linear)
        self.cue("Six is", ambient=lambda rt: [LaggedStart(*[Indicate(nm, color=POINT_C, scale_factor=1.0) for nm in nums],
                                                           lag_ratio=0.04, run_time=rt)])
        self.play(cells[5].animate.set_fill(POINT_C, opacity=0.95), nums[5].animate.set_color(CREAM), Create(t6[0]), run_time=1.0)
        self.play(FadeIn(t6[1:]), run_time=0.5)
        self.cue("Five is", ambient=self.amb(t6[5], amp=0.15))
        self.play(cells[4].animate.set_fill(POINT_C, opacity=0.95), nums[4].animate.set_color(CREAM), Create(t5[0]), run_time=1.0)
        self.play(FadeIn(t5[1:]), run_time=0.5)
        self.cue("One, two and three", ambient=self.amb(t5[5], amp=0.15))
        self.play(*[cells[k].animate.set_fill(NO_C, opacity=1.0) for k in range(3)], run_time=0.8)
        self.hold(ambient=self.amb(t6[5], t5[5], amp=0.12))

        # Tunnell's count, swept over 1..40
        self.voice(VO["m2"])
        define = VGroup(
            M("<i>R</i><sub>8</sub>  =  # { <i>x</i>² + <i>t</i> <i>y</i>² + 8 <i>z</i>² = <i>m</i> }", 28, mix(MUTED, INK, 0.4)),
            M("<i>R</i><sub>32</sub>  =  # { <i>x</i>² + <i>t</i> <i>y</i>² + 32 <i>z</i>² = <i>m</i> }", 28, mix(MUTED, INK, 0.4)),
            VGroup(M("<i>n</i> odd:  (<i>m</i>, <i>t</i>) = (<i>n</i>, 2)", 23, MUTED),
                   M("<i>n</i> even:  (<i>m</i>, <i>t</i>) = (<i>n</i>/2, 4)", 23, MUTED)).arrange(RIGHT, buff=0.9),
        ).arrange(DOWN, buff=0.2).move_to([0, 0.98, 0])
        n_t = ValueTracker(1.0)

        def readout():
            k = int(min(40, max(1, math.floor(n_t.get_value() + 1e-6))))
            row = rows[k - 1]
            ok = row["congruent"]
            sf = row["squarefree"]  # an area scales by a square: n and its squarefree part go together
            root = math.isqrt(k // sf)
            head = M(f"<i>n</i> = {k}" + ("" if root == 1 else f" = {root}² · {sf}"), 40, POINT_C if ok else INK)
            a = M(f"<i>R</i><sub>8</sub> = {row['R8']}", 34)
            b = M(f"2 · <i>R</i><sub>32</sub> = {2 * row['R32']}", 34)
            sign = M("=" if ok else "≠", 38, LEAN_C if ok else BERRY)
            line = VGroup(a, sign, b).arrange(RIGHT, buff=0.45)
            return VGroup(head, line).arrange(DOWN, buff=0.3).move_to([0, -0.85, 0])

        cache = {}
        live = VGroup(readout())

        def follow(m):
            k = int(min(40, max(1, math.floor(n_t.get_value() + 1e-6))))
            if getattr(m, "k", None) != k:
                m.k = k
                if k not in cache:
                    cache[k] = readout()
                m.become(VGroup(cache[k].copy()))
            for j in range(40):
                if j + 1 <= k:
                    ok = rows[j]["congruent"]
                    cells[j].set_fill(POINT_C if ok else NO_C, opacity=0.95 if ok else 1.0)
                    nums[j].set_color(CREAM if ok else INK)

        cursor = SurroundingRectangle(cells[0], buff=0.03, color=INK, stroke_width=2.6, corner_radius=0.07)
        cursor.add_updater(lambda m: m.move_to(cells[int(min(39, max(0, math.floor(n_t.get_value() + 1e-6) - 1)))]))
        fwd = M("<i>n</i> is an area   ⟹   <i>R</i><sub>8</sub> = 2 · <i>R</i><sub>32</sub>", 32).move_to([-0.6, -2.35, 0])
        back = M("<i>R</i><sub>8</sub> = 2 · <i>R</i><sub>32</sub>   ⟹   <i>n</i> is an area", 32, MUTED).move_to([-0.6, -3.05, 0])
        y1 = T("1983", 24, MUTED).next_to(fwd, RIGHT, buff=0.5)
        y2 = T("2026", 24, LEAN_C).next_to(back, RIGHT, buff=0.5)
        y2.align_to(y1, LEFT)
        self.play(FadeOut(VGroup(t6, t5)), FadeIn(define), run_time=0.8)
        self.cue("a quick test", ambient=self.amb(define, amp=0.04))
        self.play(FadeIn(live), FadeIn(cursor), run_time=0.6)
        live.add_updater(follow)
        self.play(n_t.animate.set_value(40), run_time=self.span("But one half", floor=3.5), rate_func=linear)
        live.clear_updaters()
        cursor.clear_updaters()
        self.cue("But one half")
        self.play(FadeIn(fwd), FadeIn(y1), FadeIn(back), FadeOut(cursor), run_time=0.8)
        self.look(back, amp=0.04)
        self.cue("would now be")
        self.play(back.animate.set_color(LEAN_C), FadeIn(y2, shift=LEFT * 0.1), run_time=0.8)
        self.play(ripple(back, color=LEAN_C, buff=0.14, run_time=0.9))
        self.hold(ambient=self.amb(y2, amp=0.15))
        self.wipe(keep_title=True, rt=0.6)

        # the rank becomes computable: two bounds that must meet
        self.voice(VO["m3"])
        col = RANK_C[3]
        th, tpl = thumb("r3", (-3.6, -0.45), 5.2, 4.6, col, width=4.6)
        pts = [halo_dot(POINT_C, 0.09).move_to(tpl.p(*g)) for g in CURVES["r3"]["gens"]]
        gx, g0, gu = 1.55, -2.7, 1.12
        scale = Line([gx, g0, 0], [gx, g0 + 4.55 * gu, 0], stroke_color=MUTED, stroke_width=2.4)
        ticks = VGroup(*[VGroup(Line([gx - 0.09, g0 + v * gu, 0], [gx + 0.09, g0 + v * gu, 0], stroke_color=MUTED, stroke_width=2.4),
                                M(str(v), 26, MUTED).move_to([gx - 0.42, g0 + v * gu, 0])) for v in range(5)])
        lo_t, hi_t = ValueTracker(0.0), ValueTracker(4.55)
        band = always_redraw(lambda: Rectangle(width=0.34, height=max(0.02, (hi_t.get_value() - lo_t.get_value()) * gu),
                                               stroke_width=0, fill_color=mix(CREAM, col, 0.4), fill_opacity=1.0)
                             .move_to([gx + 0.36, g0 + (hi_t.get_value() + lo_t.get_value()) / 2 * gu, 0]))
        lo_m = always_redraw(lambda: Line([gx + 0.12, g0 + lo_t.get_value() * gu, 0], [gx + 0.62, g0 + lo_t.get_value() * gu, 0],
                                          stroke_color=POINT_C, stroke_width=6))
        hi_m = always_redraw(lambda: Line([gx + 0.12, g0 + hi_t.get_value() * gu, 0], [gx + 0.62, g0 + hi_t.get_value() * gu, 0],
                                          stroke_color=BERRY, stroke_width=6))
        D = CURVES["r3"]["L_at_1"]
        marks = ["", "′", "″", "‴"]
        tests = VGroup(*[M(f"<i>L</i>{marks[j]}(1)  " + ("≈  0" if j < 3 else f"=  {D[3]:.2f}"), 30, MUTED if j < 3 else BERRY)
                         for j in range(4)]).arrange(DOWN, buff=0.34, aligned_edge=LEFT).move_to([4.75, 0.55, 0])
        meet = M("rank = 3", 38, col).move_to([4.75, -2.2, 0])
        self.play(Create(th), FadeIn(scale), FadeIn(ticks), run_time=1.2)
        self.add(band, lo_m, hi_m)
        self.cue("Search for points", ambient=self.glint(th[0], pulse_c(col), 6.0))
        for j, pt in enumerate(pts):
            self.play(FadeIn(pt, scale=0.3), lo_t.animate.set_value(j + 1), run_time=0.7)
        self.cue("Compute derivatives", ambient=self.amb(*pts, amp=0.3))
        for j in range(4):
            self.play(FadeIn(tests[j], shift=LEFT * 0.1), run_time=0.45)
        self.play(hi_t.animate.set_value(3.0), Indicate(tests[3], color=BERRY, scale_factor=1.08), run_time=1.0)
        self.cue("guaranteed", ambient=self.amb(tests[3], amp=0.06))
        self.play(FadeIn(meet, shift=UP * 0.1), ripple(meet, color=col, buff=0.14, run_time=0.9), run_time=0.9)
        self.hold(ambient=self.amb(meet, amp=0.06))
        self.wipe(keep_title=True, rt=0.6)

        # two limits
        self.voice(VO["m4"])
        axis, one, lab, graph, dot = self.lpanel(3, 0.75, w=4.4, h=2.6, x=-3.7)
        lead = M(f"<i>L</i>‴(1) / 3!   =   {D[3] / 6:.4f}…", 32).move_to([-3.7, -1.35, 0])
        guess = M("=   Ω · Reg · #Ш · ∏ <i>c<sub>p</sub></i> / #<i>T</i> ²", 30, MUTED).move_to([-3.7, -2.15, 0])
        ask = M("?", 50, BERRY).next_to(guess, RIGHT, buff=0.3)
        p = 13
        mod = HERO["mod"][str(p)]
        cell = 0.24
        bg = VGroup(*[Dot([x * cell, y * cell, 0], radius=0.024, color=GRID_C) for x in range(p) for y in range(p)])
        sol = VGroup(*[Dot([x * cell, y * cell, 0], radius=0.066, color=POINT_C) for x, y in map(tuple, mod["points"])])
        field = VGroup(bg, sol).move_to([3.9, 0.55, 0])
        lock = padlock(LEAN_C, 1.0).move_to([3.9, -2.2, 0])
        self.play(FadeIn(VGroup(axis, one, lab)), Create(graph), run_time=1.2)
        self.play(FadeIn(dot, scale=0.3), run_time=0.3)
        self.cue("the exact size", ambient=self.amb(dot, amp=0.5))
        self.play(FadeIn(lead, shift=UP * 0.1), run_time=0.6)
        self.cue("still open", ambient=self.amb(lead, amp=0.04))
        self.play(FadeIn(guess), FadeIn(ask, scale=1.6), run_time=0.7)
        self.cue("does not break", ambient=self.amb(ask, amp=0.25))
        self.play(FadeIn(field), run_time=0.8)
        self.play(FadeIn(lock, scale=0.6), run_time=0.6)
        self.settle(ambient=lambda rt: [Throb(lock, rt, amp=0.08)])
        self.wipe()

    # ---- 11 · so, is it solved? -------------------------------------------------------------- #
    def scene_close(self):
        self.chapter("So, is it solved?")
        pw = 2.7
        slot = slot_rect(pw, pw * 2200 / 1700).move_to([-5.15, 0.55, 0])
        page = PageShot(slot, HERE / "assets" / "paper_p1.jpg", dim=0.07)
        gslot = slot_rect(4.3, 4.3 * 93 / 158).move_to([-0.95, 0.55, 0])
        grid = ModuleGrid(gslot)
        lat = Lattice(CURVES["r2"]["basis"], RANK_C[2], unit=0.6, radius=0.95, dot=0.045).place([2.95, 0.55, 0])
        axis, one, lab, graph, dot = self.lpanel(2, 0.55, w=2.0, h=1.6, x=5.5)
        eq = M("=", 46).move_to([4.2, 0.55, 0])
        pair = VGroup(lat, eq, axis, one, graph, dot)
        statement = M(BSD_EQ, 42).move_to([0, -2.55, 0])

        self.voice(VO["z1"])
        self.add(page, grid)
        page.alpha = grid.alpha = 0.0
        self.cue("A machine wrote")
        self.play(Tween(page, alpha=1.0), run_time=0.8)
        self.cue("Other machines")
        self.play(Tween(grid, alpha=1.0), run_time=0.5)
        self.play(Tween(grid, done=1.0, run_time=self.span("And the statement", floor=1.2, cap=2.4), rate_func=linear))
        self.cue("And the statement")
        self.play(FadeIn(pair, shift=UP * 0.1), run_time=0.8)
        self.cue("the one a computer")
        self.play(Write(statement), run_time=1.5)
        self.look(statement, amp=0.04)
        self.hold()

        # the curve, and the primes
        self.voice(VO["z2"])
        gone = [m for m in self.mobjects if m is not self._title]
        self.play(*[FadeOut(m) if not isinstance(m, Layer) else Tween(m, alpha=0.0) for m in gone], run_time=0.7)
        self.remove(page, grid)
        cub = Cubic(CURVES["hero"]["a"])
        pl = Plane((-4.0, -0.45), 1.18)
        box = (-6.75, 0.3, -3.62, 2.78)
        axes = VGroup(Line([box[0], pl.o[1], 0], [box[1], pl.o[1], 0]), Line([pl.o[0], box[2], 0], [pl.o[0], box[3], 0]))
        axes.set_stroke(color=MUTED, width=1.6, opacity=0.5)
        curve = curve_mob(cub, pl, box, width=5.5)
        P = halo_dot(POINT_C, 0.1).move_to(pl.p(1, 1))
        primes = VGroup(*[M(s, 46) for s in ("2", "3", "5", "7", "11", "13", "…")]).arrange(RIGHT, buff=0.42, aligned_edge=DOWN)
        primes.move_to([3.95, -0.45, 0])
        keep_inside(primes)
        a, b = pl.p(1, 1), primes.get_left() + LEFT * 0.25
        path = CubicBezier(a, a + np.array([1.3, 0.0, 0]), b + np.array([-1.9, 0.0, 0]), b)
        path.set_stroke(color=SKY, width=4.5)
        self.play(FadeIn(axes), Create(curve), FadeIn(P, scale=0.3), run_time=0.9)
        self.cue("modulo primes")
        self.play(Create(path), run_time=1.0)
        self.play(LaggedStart(*[FadeIn(q, shift=UP * 0.1) for q in primes], lag_ratio=0.18), run_time=1.3)
        self.hold(ambient=lambda rt: [Throb(P, rt, amp=0.3)])

        # the dial again, with the equation at its heart
        self.voice(VO["z3"])
        self.play(FadeOut(VGroup(axes, curve, P, path, primes)), run_time=0.7)
        cx, cy, rx, ry = 0.0, -0.3, 4.9, 2.25
        pos = [np.array([cx + rx * math.cos(math.radians(90 + (3 - k) * 360 / 7)),
                         cy + ry * math.sin(math.radians(90 + (3 - k) * 360 / 7)), 0]) for k in range(7)]
        orbs = [Orb(kind, radius=0.6).move_to(q) for (kind, _), q in zip(PROBLEMS, pos)]
        dial = Ellipse(width=2 * rx, height=2 * ry, stroke_color=MUTED, stroke_width=1.4).move_to([cx, cy, 0]).set_stroke(opacity=0.22)
        for k, tint in ((0, SOLVED_C), (1, CLAIM_C), (2, CLAIM_C), (3, CLAIM_C)):
            orbs[k].tint, orbs[k].lit = tint, 1.0
            orbs[k].refresh()
        heart = M(BSD_EQ, 38).move_to([cx, cy - 0.1, 0])
        self.play(Create(dial), LaggedStart(*[FadeIn(o, scale=0.6) for o in orbs], lag_ratio=0.1), run_time=1.6)
        self.cue("understanding", ambient=self.amb(*[o.mark for o in orbs[:4]], amp=0.12))
        self.play(Write(heart), run_time=1.6)
        self.settle(ambient=lambda rt: [Throb(orbs[3], rt, amp=0.08)])
        self.wipe()


class _Base(_Scenes, ExplainerScene):
    SCENES = ("curve", "rank", "count", "conjecture", "paper", "statement", "bridge", "forward", "backward", "impact", "close")

    def __init__(self, **kw):
        kw.setdefault("camera_class", PainterCamera)
        super().__init__(**kw)


class Intro(_Base):
    def construct(self):
        self.play_intro()


class Curve(_Base):
    def construct(self):
        self.scene_curve()


class Rank(_Base):
    def construct(self):
        self.scene_rank()


class Count(_Base):
    def construct(self):
        self.scene_count()


class Conjecture(_Base):
    def construct(self):
        self.scene_conjecture()


class Paper(_Base):
    def construct(self):
        self.scene_paper()


class Statement(_Base):
    def construct(self):
        self.scene_statement()


class Bridge(_Base):
    def construct(self):
        self.scene_bridge()


class Forward(_Base):
    def construct(self):
        self.scene_forward()


class Backward(_Base):
    def construct(self):
        self.scene_backward()


class Impact(_Base):
    def construct(self):
        self.scene_impact()


class Close(_Base):
    def construct(self):
        self.scene_close()


class Outro(_Base):
    def construct(self):
        self.play_outro()
