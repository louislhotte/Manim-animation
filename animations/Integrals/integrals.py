"""Seeing Integrals: An integral is area, built one thin slice at a time.

STORYBOARD

    scene      question it answers            hero visual                         what moves                                   takeaway caption
    1 slices   how do you measure a curve?     y = x^2 with Riemann rectangles     4, 8, 16, 64 slices; the sum counts up       "Thinner slices, closer answer."
    2 squeeze  how close is close?            lower and upper sums on one curve,  the two sums close on 8/3; then a log     "Halve the slice: the midpoint error
                                              then a log-log error chart          chart of left vs midpoint error               shrinks four times."
    3 running  what does the area do?         the curve beside its area A(x)      a marker slides; A(x) is traced; its          "The slope of the area is the height
                                                                                  tangent slope equals the curve's height       of the curve."
    4 gallery  does it work for any curve?    sin on [0,pi], sin on [0,2pi]       same slices on four functions: signed         "Slices do not care whether we know
                                              (signed), e^(-x^2), 1/x             area, a curve with no closed form             a formula."
    5 volume   what is the next dimension?    z = x^2 + y^2 as columns            n x n columns: 4, 16, 64, 256; the sum        "Slices of area become columns of volume."
                                                                                  closes on 32/3
    6 revolve  and a solid of revolution?     y = x^2 spun round the x-axis as    discs thin out, volume sum closes on 32pi/5   "Add up thin discs: V = pi * integral f^2."
                                              stacked discs

Persistent motif: the curve y = x^2 on [0, 2] (scenes 1 to 3, and the profile of the discs in 6).
Data: every number is computed in code and asserted (exact: 8/3, 2, 0, sqrt(pi)*erf(3), 1, 32/3, 32*pi/5).

Mixed 2D and 3D: ``./render.sh full`` stitches the scenes (see render.sh).
Pacing knobs: IN_QUICK, IN_DELAY, IN_READ.
"""

from __future__ import annotations

import math
import os
from pathlib import Path

import numpy as np
from manimx import *

HERE = Path(__file__).resolve().parent
VOICE = load_voice(HERE / "narration" / "voice.json", "IN")

CURVE_C = SKY
AREA_C = MINT
HOT_C = AMBER
NEG_C = LILAC

F = lambda x: x**2
A = lambda x: x**3 / 3  # exact running area
EXACT = A(2) - A(0)


# ---- the numbers (computed, asserted) --------------------------------------- #
def riemann(f, a, b, n, mode="left"):
    dx = (b - a) / n
    off = {"left": 0.0, "right": 1.0, "mid": 0.5}[mode]
    return float(sum(f(a + (i + off) * dx) for i in range(n)) * dx)


SUMS = {n: riemann(F, 0, 2, n) for n in (4, 8, 16, 64)}
UPPER = {n: riemann(F, 0, 2, n, "right") for n in (4, 8, 16, 64)}
assert abs(EXACT - 8 / 3) < 1e-12
assert SUMS[4] < SUMS[8] < SUMS[16] < SUMS[64] < EXACT < UPPER[64] < UPPER[16] < UPPER[8] < UPPER[4]

ERR_N = [4, 8, 16, 32, 64, 128, 256]
ERR_LEFT = [EXACT - riemann(F, 0, 2, n) for n in ERR_N]
ERR_MID = [abs(EXACT - riemann(F, 0, 2, n, "mid")) for n in ERR_N]
for i in range(len(ERR_N) - 1):  # left halves, midpoint quarters
    assert abs(ERR_LEFT[i] / ERR_LEFT[i + 1] - 2) < 0.1
    assert abs(ERR_MID[i] / ERR_MID[i + 1] - 4) < 0.01

GALLERY = [  # name, f, a, b, exact, exact label
    ("sin x on [0, π]", math.sin, 0.0, math.pi, 2.0, "exact: 2"),
    ("sin x on [0, 2π]", math.sin, 0.0, 2 * math.pi, 0.0, "exact: 0  (up and down cancel)"),
    ("e^(−x²) on [−3, 3]", lambda x: math.exp(-x * x), -3.0, 3.0,
     math.sqrt(math.pi) * math.erf(3), "no closed form antiderivative"),
    ("1 / x on [1, e]", lambda x: 1 / x, 1.0, math.e, 1.0, "exact: 1  (ln e)"),
]
GAL_N = 60
for _, f, a, b, ex, _ in GALLERY:
    assert abs(riemann(f, a, b, GAL_N, "mid") - ex) < 6e-4, (a, b)

VOL_EXACT = 32 / 3  # double integral of x^2 + y^2 over [0, 2]^2
G = lambda x, y: x * x + y * y


def vol_sum(n):
    d = 2 / n
    return float(sum(G(i * d, j * d) for i in range(n) for j in range(n)) * d * d)


VOL = {n: vol_sum(n) for n in (2, 4, 8, 16)}
assert VOL[2] < VOL[4] < VOL[8] < VOL[16] < VOL_EXACT and VOL_EXACT - VOL[16] < 1.1 and abs((VOL_EXACT - VOL[8]) / (VOL_EXACT - VOL[16]) - 2) < 0.2

REV_EXACT = 32 * math.pi / 5  # pi * integral of x^4 over [0, 2]
REV_N = (4, 8, 16, 32)
REV = {n: math.pi * riemann(lambda x: x**4, 0, 2, n) for n in REV_N}
assert all(REV[a] < REV[b] < REV_EXACT for a, b in zip(REV_N, REV_N[1:]))


# ---- drawing helpers --------------------------------------------------------- #
def make_axes(w, h, xrange=(0, 2.5, 0.5), yrange=(0, 4.5, 1.0), xlab=None, ylab=None):
    ax = Axes(x_range=list(xrange), y_range=list(yrange), x_length=w, y_length=h,
              axis_config=dict(color=MUTED, stroke_width=2.5, include_tip=False,
                               include_ticks=True, tick_size=0.07))
    labels = VGroup()
    for v in (xlab if xlab is not None else np.arange(xrange[0], xrange[1] + 1e-9, 1.0)):
        s = f"{v:g}" if not isinstance(v, str) else v
        x = v if not isinstance(v, str) else 0
        labels.add(Text(s, font_size=22, color=MUTED).next_to(ax.c2p(x, yrange[0] if yrange[0] > 0 else 0), DOWN, buff=0.15))
    for v in (ylab if ylab is not None else range(1, int(yrange[1]) + 1)):
        labels.add(Text(f"{v:g}", font_size=22, color=MUTED).next_to(ax.c2p(xrange[0], v), LEFT, buff=0.15))
    return ax, labels


def slices(ax, f, a, b, n, mode="left", colors=(AREA_C, NEG_C), opacity=0.75, outline=False):
    """Rectangles under f: left / right / mid sample, coloured by sign."""
    dx = (b - a) / n
    off = {"left": 0.0, "right": 1.0, "mid": 0.5}[mode]
    out = VGroup()
    sw = 1.6 if n <= 16 else (0.6 if n <= 64 else 0.0)
    for i in range(n):
        x0 = a + i * dx
        h = f(a + (i + off) * dx)
        pts = [ax.c2p(x0, 0), ax.c2p(x0 + dx, 0), ax.c2p(x0 + dx, h), ax.c2p(x0, h)]
        c = colors[0] if h >= 0 else colors[1]
        if outline:
            r = Polygon(*pts, stroke_color=c, stroke_width=3, fill_opacity=0)
        else:
            r = Polygon(*pts, stroke_color=BG, stroke_width=sw, fill_color=c, fill_opacity=opacity)
        out.add(r)
    return out


def box3(ax, x0, x1, y0, y1, h, color):
    """A shaded column for a camera sitting on the +x, -y side: top, +x face, -y face."""
    P = lambda x, y, z: ax.c2p(x, y, z)
    faces = [
        ([P(x0, y0, h), P(x1, y0, h), P(x1, y1, h), P(x0, y1, h)], 1.0),   # top
        ([P(x1, y0, 0), P(x1, y1, 0), P(x1, y1, h), P(x1, y0, h)], 0.62),  # +x
        ([P(x0, y0, 0), P(x1, y0, 0), P(x1, y0, h), P(x0, y0, h)], 0.38),  # -y
    ]
    g = VGroup()
    for pts, k in faces:
        g.add(Polygon(*pts, fill_color=interpolate_color(ManimColor(BG), ManimColor(color), k), fill_opacity=1.0,
                      stroke_color=BG, stroke_width=0.8, shade_in_3d=True))
    return g


# ---- the script: every line the narrator says (numbers spelled out) ---------- #
VO = {
    "intro": "An integral measures the area under a curve. Let us build one, from thin slices to the limit.",
    "s1a": "How do you measure the area under a curve? Cut it into thin rectangles, and add them up.",
    "s1b": ("Four rectangles give one point seven five. Eight give two point one nine. "
            "Sixteen, two point four three. Sixty four, two point six zero."),
    "s1c": "Thinner slices, closer answer. The true area is eight thirds, two point six six seven.",
    "s2a": ("Take the left edge of every slice and you undershoot. Take the right edge and you overshoot. "
            "The answer is trapped in between."),
    "s2b": "Make the slices thinner, and the two sums squeeze together on the same number.",
    "s2c": "How fast do they close in? Halve the width of the slices, and a left edge sum halves its error.",
    "s2d": "Sample the middle of each slice instead, and the error drops four times. Same work, a far better answer.",
    "s3a": "Here is the curve on the left. On the right, we will plot the area collected so far.",
    "s3b": ("As the marker moves right, the area behind it grows. And look at the slope of that area: "
            "at every point, it equals the height of the curve."),
    "s3c": ("Height of the curve, slope of the area: the same number. "
            "That link is the fundamental theorem of calculus."),
    "s4a": "The same slices work on any curve. The sine wave, from zero to pi, has an area of exactly two.",
    "s4b": "Run it to two pi, and the part below the axis counts as negative. The two halves cancel to zero.",
    "s4c": ("Even the bell curve, exponential of minus x squared, has no closed form antiderivative. "
            "The slices still give a number: about one point seven seven two, almost the square root of pi."),
    "s4d": ("And one over x, from one to Euler's number, gives exactly one. "
            "That is the natural logarithm. Slices do not care whether we know a formula."),
    "s5a": "Give the surface a second input, and slices of area become columns of volume.",
    "s5b": ("Here the height is x squared plus y squared. Two by two columns give four. "
            "Four by four, seven. Eight by eight, eight point seven five. Sixteen by sixteen, nine point six nine."),
    "s5c": "The exact volume is thirty two thirds, ten point six seven. Thinner columns, closer volume: a double integral.",
    "s6a": "Now spin the curve around the x axis. It sweeps out a solid.",
    "s6b": "Cut the solid into thin discs. Each disc has a volume of pi, times its height squared, times its thickness.",
    "s6c": ("Four discs give nine point six two. Eight, fourteen point three five. "
            "Sixteen, seventeen point one. Thirty two, eighteen point five seven."),
    "s6d": "The exact volume is thirty two pi over five, twenty point one one. Add up thin discs, and it is an integral again.",
    "outro": "Area, volume, a solid of revolution: the same idea every time. Add up infinitely many thin slices.",
}


class _Common(NarratedMixin):
    pace = Pace.from_env("IN", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "Seeing Integrals"
    SUBTITLE = "An integral is area, built one thin slice at a time"
    TAGLINE = "from area under a curve to volume in 3D"
    RECAP = "Add up infinitely many thin slices."
    TRACE_ENV = "IN_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("IN_WPS", 2.6))
    VO_PAD = 0.7

    def play_intro(self):
        self.over_card(VO["intro"])
        super().play_intro()

    def play_outro(self):
        self.over_card(VO["outro"])
        super().play_outro()


class _Scenes2D(_Common):
    # ---- 1 · slices ------------------------------------------------------ #
    def scene_slices(self):
        self.header("1 · Slices", HOT_C)
        ax, labs = make_axes(8.2, 4.2)
        VGroup(ax, labs).move_to(LEFT * 1.9 + DOWN * 0.1)
        curve = ax.plot(F, x_range=[0, 2.1], color=CURVE_C, stroke_width=5)
        fname = Text("y = x²", font_size=30, color=CURVE_C).next_to(ax.c2p(2.1, F(2.1)), RIGHT, buff=0.2)

        tr = ValueTracker(0)
        title = Text("Σ f(x) · Δx", font_size=30, color=MUTED).move_to(RIGHT * 4.6 + UP * 1.2)
        count = Text("4 slices  ·  Δx = 0.5", font_size=30, color=INK).move_to(RIGHT * 4.6 + DOWN * 0.9)
        num = live_number(tr, fmt="{:.3f}", fs=64, color=AREA_C,
                          anchor=lambda m: m.move_to(RIGHT * 4.6 + UP * 0.1))
        target = Text(f"exact: {EXACT:.3f}", font_size=28, color=GOOD).move_to(RIGHT * 4.6 + DOWN * 1.7)
        keep_inside(count)

        self.play(self.tell("Add up thin rectangles", VO["s1a"]),
                  Create(ax, run_time=1.2), FadeIn(labs, run_time=1.2))
        self.play(Create(curve), FadeIn(fname), run_time=1.2)
        self.cue("Cut it")
        cur = slices(ax, F, 0, 2, 4)
        self.add(num)
        self.play(FadeIn(title), FadeIn(count), LaggedStart(*[GrowFromEdge(r, DOWN) for r in cur], lag_ratio=0.15),
                  tr.animate.set_value(SUMS[4]), run_time=1.6)
        self.hold()

        self.voice(VO["s1b"])
        for n, ph in ((8, "Eight give"), (16, "Sixteen"), (64, "Sixty")):
            self.cue(ph)
            nxt = slices(ax, F, 0, 2, n)
            new_count = Text(f"{n} slices  ·  Δx = {2 / n:.3g}", font_size=30, color=INK).move_to(count)
            self.play(ReplacementTransform(cur, nxt), Transform(count, new_count),
                      tr.animate.set_value(SUMS[n]), run_time=1.4)
            cur = nxt
        self.hold()

        self.play(self.tell("Thinner slices, closer answer.", VO["s1c"]))
        self.cue("The true area")
        self.play(FadeIn(target, shift=UP * 0.15), run_time=0.6)
        self.settle()
        self.wipe()

    # ---- 2 · squeeze ----------------------------------------------------- #
    def scene_squeeze(self):
        self.header("2 · The squeeze", AREA_C)
        ax, labs = make_axes(7.4, 4.0)
        VGroup(ax, labs).move_to(LEFT * 2.8 + DOWN * 0.1)
        curve = ax.plot(F, x_range=[0, 2.1], color=CURVE_C, stroke_width=5)

        lo_t, hi_t = ValueTracker(SUMS[4]), ValueTracker(UPPER[4])
        lo_lab = Text("lower sum (left edges)", font_size=26, color=AREA_C).move_to(RIGHT * 4.5 + UP * 2.0)
        hi_lab = Text("upper sum (right edges)", font_size=26, color=HOT_C).move_to(RIGHT * 4.5 + DOWN * 0.6)
        lo = live_number(lo_t, fmt="{:.3f}", fs=52, color=AREA_C, anchor=lambda m: m.move_to(RIGHT * 4.5 + UP * 1.3))
        hi = live_number(hi_t, fmt="{:.3f}", fs=52, color=HOT_C, anchor=lambda m: m.move_to(RIGHT * 4.5 + DOWN * 1.35))
        ex = Text(f"exact: {EXACT:.3f}", font_size=28, color=GOOD).move_to(RIGHT * 4.5 + UP * 0.35)

        low = slices(ax, F, 0, 2, 4, "left")
        up = slices(ax, F, 0, 2, 4, "right", outline=True)
        self.play(self.tell("Trapped between two sums", VO["s2a"]),
                  Create(ax, run_time=1.0), FadeIn(labs, run_time=1.0), Create(curve, run_time=1.0))
        self.cue("Take the left")
        self.add(lo)
        self.play(FadeIn(lo_lab), LaggedStart(*[GrowFromEdge(r, DOWN) for r in low], lag_ratio=0.1), run_time=1.4)
        self.cue("Take the right")
        self.add(hi)
        self.play(FadeIn(hi_lab), LaggedStart(*[Create(r) for r in up], lag_ratio=0.1), run_time=1.4)
        self.cue("trapped")
        self.play(FadeIn(ex), Indicate(ex, color=GOOD), run_time=1.0)
        self.hold()

        self.play(self.tell("Thinner slices squeeze the gap shut", VO["s2b"]))
        for n in (8, 16, 64):
            nl, nu = slices(ax, F, 0, 2, n, "left"), slices(ax, F, 0, 2, n, "right", outline=True)
            self.play(ReplacementTransform(low, nl), ReplacementTransform(up, nu),
                      lo_t.animate.set_value(SUMS[n]), hi_t.animate.set_value(UPPER[n]), run_time=1.3)
            low, up = nl, nu
        self.hold()
        self.clear_cap()
        self.wipe()

        # how fast? error of left vs midpoint on a log-log chart (real, computed)
        self.header("2 · The squeeze", AREA_C)
        cax = Axes(x_range=[2, 8, 1], y_range=[0, 6, 1], x_length=8.2, y_length=4.1,
                   axis_config=dict(color=MUTED, stroke_width=2.5, include_tip=False, tick_size=0.07))
        cax.move_to(LEFT * 1.9 + DOWN * 0.1)
        cl = VGroup(*[Text(str(n), font_size=20, color=MUTED).next_to(cax.c2p(math.log2(n), 0), DOWN, buff=0.15)
                      for n in ERR_N])
        cl.add(*[Text(f"1e{e}", font_size=20, color=MUTED).next_to(cax.c2p(2, e + 6), LEFT, buff=0.15)
                 for e in (-5, -4, -3, -2, -1)])
        xt = Text("number of slices n", font_size=24, color=MUTED).next_to(cax, DOWN, buff=0.55)
        yt = Text("error", font_size=24, color=MUTED).next_to(cax, UP, buff=0.2).align_to(cax, LEFT)

        def series(errs, color):
            pts = [cax.c2p(math.log2(n), math.log10(e) + 6) for n, e in zip(ERR_N, errs)]
            line = VMobject(stroke_color=color, stroke_width=5).set_points_as_corners(pts)
            dots = VGroup(*[Dot(p, radius=0.08, color=color) for p in pts])
            return line, dots

        l1, d1 = series(ERR_LEFT, HOT_C)
        l2, d2 = series(ERR_MID, AREA_C)
        t1 = Text("left edges:\nerror ÷ 2 per doubling", font_size=28, color=HOT_C).move_to(RIGHT * 4.9 + UP * 1.2)
        t2 = Text("midpoints:\nerror ÷ 4 per doubling", font_size=28, color=AREA_C).move_to(RIGHT * 4.9 + DOWN * 0.7)
        keep_inside(t1), keep_inside(t2)
        self.play(self.tell("How fast does the error shrink?", VO["s2c"]),
                  FadeIn(cax, run_time=1.0), FadeIn(cl, run_time=1.0), FadeIn(xt, run_time=1.0), FadeIn(yt, run_time=1.0))
        self.cue("Halve")
        self.play(Create(l1), FadeIn(d1), FadeIn(t1), run_time=self.span("a left edge", floor=1.2))
        self.hold()
        self.play(self.tell("Midpoints: error ÷ 4 per doubling", VO["s2d"]))
        self.cue("Sample the middle")
        self.play(Create(l2), FadeIn(d2), FadeIn(t2), run_time=self.span("far better", floor=1.2))
        self.add(self.cite("Errors computed in code against the exact 8/3"))
        self.settle()
        self.wipe()

    # ---- 3 · running ----------------------------------------------------- #
    def scene_running(self):
        self.header("3 · Running area", AREA_C)
        axl, ll = make_axes(5.6, 3.8)
        axr, lr = make_axes(5.6, 3.8, yrange=(0, 3.0, 1.0))
        VGroup(axl, ll).move_to(LEFT * 3.5 + DOWN * 0.1)
        VGroup(axr, lr).move_to(RIGHT * 3.5 + DOWN * 0.1)
        curve = axl.plot(F, x_range=[0, 2.1], color=CURVE_C, stroke_width=5)
        t1 = Text("height  f(x) = x²", font_size=26, color=CURVE_C).next_to(axl, UP, buff=0.25)
        t2 = Text("area so far  A(x)", font_size=26, color=AREA_C).next_to(axr, UP, buff=0.25)

        x = ValueTracker(0.0)
        fx = ValueTracker(0.0)
        fx.add_updater(lambda m: m.set_value(F(x.get_value())))
        area = always_redraw(lambda: axl.get_area(curve, x_range=[0, max(x.get_value(), 1e-3)],
                                                  color=AREA_C, opacity=0.7))
        trace = always_redraw(lambda: axr.plot(A, x_range=[0, max(x.get_value(), 1e-3)],
                                               color=AREA_C, stroke_width=5))
        mark = always_redraw(lambda: DashedLine(axl.c2p(x.get_value(), 0),
                                                axl.c2p(x.get_value(), F(x.get_value())),
                                                color=HOT_C, stroke_width=3))
        dot = always_redraw(lambda: Dot(axr.c2p(x.get_value(), A(x.get_value())), color=HOT_C, radius=0.1))

        def tangent():
            xv = x.get_value()
            p = axr.c2p(xv, A(xv))
            q = axr.c2p(xv + 1, A(xv) + F(xv))
            u = (q - p) / np.linalg.norm(q - p)
            return Line(p - u * 0.7, p + u * 0.7, color=HOT_C, stroke_width=4)

        tan = always_redraw(tangent)
        read_h = live_number(fx, fmt="height f(x) = {:.2f}", fs=28, color=HOT_C,
                             anchor=lambda m: m.move_to(LEFT * 3.5 + DOWN * 2.55))
        read_s = live_number(fx, fmt="slope of A = {:.2f}", fs=28, color=HOT_C,
                             anchor=lambda m: m.move_to(RIGHT * 3.5 + DOWN * 2.55))

        self.play(self.tell("Height of the curve, area behind it", VO["s3a"]),
                  Create(axl, run_time=1.0), FadeIn(ll, run_time=1.0), Create(axr, run_time=1.0), FadeIn(lr, run_time=1.0))
        self.play(Create(curve), FadeIn(t1), run_time=1.0)
        self.cue("On the right")
        self.play(FadeIn(t2), run_time=0.6)
        self.hold()

        self.play(self.tell("The slope of the area is the height of the curve", VO["s3b"]))
        self.add(fx, area, trace, mark, dot, tan, read_h, read_s)
        self.play(x.animate.set_value(2.0), run_time=7.5, rate_func=linear)
        self.hold()

        self.play(self.tell("The fundamental theorem of calculus", VO["s3c"]))
        self.cue("the same number")
        self.play(Indicate(read_h, color=HOT_C), Indicate(read_s, color=HOT_C), run_time=1.2)
        self.settle()
        self.wipe()

    # ---- 4 · gallery ----------------------------------------------------- #
    def scene_gallery(self):
        self.header("4 · Any curve", NEG_C)
        box = Rectangle(width=8.2, height=4.2).move_to(LEFT * 2.5 + DOWN * 0.1)  # layout only
        lines = [("s4a", "Slices work on any curve", "sine wave"), ("s4b", "Below the axis, area counts negative", "Run it"),
                 ("s4c", "Even with no formula, the slices give a number", "The slices still"),
                 ("s4d", "Slices do not care whether we know a formula", "That is the natural")]
        cur = None
        for k, (name, f, a, b, ex, exlab) in enumerate(GALLERY):
            xs = np.linspace(a, b, 400)
            ys = [f(v) for v in xs]
            ymin, ymax = min(0, min(ys)), max(ys)
            pad = (ymax - ymin) * 0.12
            xr = (a - (b - a) * 0.04, b + (b - a) * 0.04)
            ax = Axes(x_range=[xr[0], xr[1], (b - a) / 4], y_range=[ymin - pad, ymax + pad, (ymax - ymin) / 2],
                      x_length=8.0, y_length=4.0,
                      axis_config=dict(color=MUTED, stroke_width=2.5, include_tip=False, include_ticks=False))
            ax.move_to(box)
            curve = ax.plot(f, x_range=[a, b], color=CURVE_C, stroke_width=5)
            bars = slices(ax, f, a, b, GAL_N, "mid", opacity=0.8)
            val = riemann(f, a, b, GAL_N, "mid")
            vtxt = f"{0.0 if abs(val) < 5e-4 else val:.3f}"
            ttl = Text(name, font_size=34, color=CURVE_C).move_to(RIGHT * 4.6 + UP * 1.5)
            keep_inside(ttl)
            num = Text(vtxt, font_size=72, color=AREA_C).move_to(RIGHT * 4.6 + UP * 0.2)
            sub = Text(f"{GAL_N} slices", font_size=26, color=MUTED).move_to(RIGHT * 4.6 + DOWN * 0.8)
            exl = Text(exlab, font_size=26, color=GOOD).move_to(RIGHT * 4.6 + DOWN * 1.5)
            keep_inside(exl)
            key, cap, phrase = lines[k]
            if cur is not None:
                self.play(FadeOut(cur, shift=LEFT * 0.3), run_time=0.5)
            self.play(self.tell(cap, VO[key]), Create(ax, run_time=1.0), Create(curve, run_time=1.0), FadeIn(ttl, run_time=1.0))
            self.cue(phrase if k != 3 else "gives exactly", lead=0.2)
            self.play(LaggedStart(*[GrowFromEdge(r, DOWN) for r in bars], lag_ratio=0.02),
                      FadeIn(num), FadeIn(sub), run_time=1.4)
            self.play(FadeIn(exl, shift=UP * 0.15), run_time=0.5)
            cur = VGroup(ax, curve, bars, ttl, num, sub, exl)
            self.hold()
        self.add(self.cite("Midpoint sums computed in code; exact values from known antiderivatives and erf"))
        self.settle()
        self.wipe()


class _Scenes3D(_Common):
    def hud_pair(self, pairs):
        out = VGroup()
        for t, c, fs, pos in pairs:
            m = Text(t, font_size=fs, color=c).move_to(pos)
            keep_inside(m)
            self.pin(m)
            out.add(m)
        return out

    # ---- 5 · volume ------------------------------------------------------ #
    def scene_volume(self):
        self.header("5 · Volume", HOT_C)
        self.set_camera_orientation(phi=62 * DEGREES, theta=-48 * DEGREES, zoom=1.0)
        ax = ThreeDAxes(x_range=[0, 2.4, 1], y_range=[0, 2.4, 1], z_range=[0, 8.4, 2],
                        x_length=4.6, y_length=4.6, z_length=3.8,
                        axis_config=dict(color=MUTED, stroke_width=2.5, include_tip=False))
        ax.shift(RIGHT * 0.2 + DOWN * 0.6)
        surf = Surface(lambda u, v: ax.c2p(u, v, G(u, v)), u_range=[0, 2], v_range=[0, 2], resolution=(16, 16))
        surf.set_style(fill_opacity=0.0, stroke_color=CURVE_C, stroke_width=1.6)
        title = self.hud_pair([("z = x² + y²", CURVE_C, 34, RIGHT * 4.8 + UP * 2.4)])

        self.play(self.tell("Two inputs: columns of volume", VO["s5a"]), Create(ax, run_time=1.2))
        self.play(Create(surf), FadeIn(title), run_time=1.8)
        self.hold()

        self.voice(VO["s5b"])
        cols = hud = None
        for n, ph in ((2, "Two by two"), (4, "Four by four"), (8, "Eight by eight"), (16, "Sixteen by")):
            self.cue(ph)
            d = 2 / n
            new = VGroup(*[box3(ax, i * d, (i + 1) * d, j * d, (j + 1) * d, G(i * d, j * d), AREA_C)
                           for i in range(n) for j in range(n)])
            nh = self.hud_pair([
                (f"{n} × {n} = {n * n} columns", INK, 30, RIGHT * 4.8 + UP * 0.9),
                (f"{VOL[n]:.2f}", AREA_C, 70, RIGHT * 4.8 + DOWN * 0.2),
                (f"exact: 32/3 = {VOL_EXACT:.2f}", GOOD, 28, RIGHT * 4.8 + DOWN * 1.2),
            ])
            if cols is None:
                self.play(LaggedStart(*[FadeIn(c) for c in new], lag_ratio=0.04, run_time=1.6), FadeIn(nh), run_time=1.6)
            else:
                self.play(FadeOut(cols), FadeIn(new), FadeOut(hud), FadeIn(nh), run_time=0.9)
            cols, hud = new, nh
        self.hold()
        self.play(self.tell("A double integral", VO["s5c"]))
        self.hud(self.cite("Left-corner column sums computed in code; exact 32/3"))
        self.settle()
        self.wipe()

    # ---- 6 · revolve ----------------------------------------------------- #
    def scene_revolve(self):
        self.header("6 · Solids of revolution", NEG_C)
        self.set_camera_orientation(phi=68 * DEGREES, theta=-78 * DEGREES, zoom=1.0)
        ax = ThreeDAxes(x_range=[0, 2.4, 1], y_range=[-4.4, 4.4, 2], z_range=[-4.4, 4.4, 2],
                        x_length=7.0, y_length=3.8, z_length=3.8,
                        axis_config=dict(color=MUTED, stroke_width=2.5, include_tip=False))
        ax.shift(LEFT * 1.5 + DOWN * 0.2)
        P = ax.c2p
        prof = ParametricFunction(lambda t: P(t, F(t), 0), t_range=[0, 2], color=CURVE_C, stroke_width=6)
        title = self.hud_pair([("spin y = x² around the x-axis", CURVE_C, 30, RIGHT * 4.6 + UP * 2.4)])
        solid = Surface(lambda u, v: P(u, F(u) * math.cos(v), F(u) * math.sin(v)),
                        u_range=[0, 2], v_range=[0, TAU], resolution=(24, 40))
        solid.set_style(fill_opacity=0.0, stroke_color=CURVE_C, stroke_width=0.8)

        self.play(self.tell("Spin the curve to sweep out a solid", VO["s6a"]), Create(ax, run_time=1.0))
        self.play(Create(prof), FadeIn(title), run_time=1.0)
        self.cue("sweeps")
        self.play(Create(solid), run_time=2.0)
        self.hold()

        def disc(x0, x1, r):
            side = Surface(lambda u, v: P(u, r * math.cos(v), r * math.sin(v)), u_range=[x0, x1],
                           v_range=[0, TAU], resolution=(1, 32))
            side.set_style(fill_opacity=1.0, stroke_width=0.3, stroke_color=BG)
            side.set_fill_by_checkerboard(interpolate_color(ManimColor(BG), ManimColor(AREA_C), 0.6),
                                          interpolate_color(ManimColor(BG), ManimColor(AREA_C), 0.72))
            side.set_stroke(color=BG, width=0.3)
            cap = Polygon(*[P(x1, r * math.cos(t), r * math.sin(t)) for t in np.linspace(0, TAU, 40)],
                          fill_color=interpolate_color(ManimColor(BG), ManimColor(AREA_C), 0.95), fill_opacity=1.0,
                          stroke_color=BG, stroke_width=0.6, shade_in_3d=True)
            return VGroup(side, cap)

        def discs(n):
            d = 2 / n
            return VGroup(*[disc(i * d, (i + 1) * d, F(i * d)) for i in range(n)])

        def panel(n):
            return self.hud_pair([
                (f"{n} discs  ·  thickness {2 / n:.3g}", INK, 28, RIGHT * 4.6 + UP * 1.1),
                (f"{REV[n]:.2f}", AREA_C, 70, RIGHT * 4.6 + DOWN * 0.1),
                (f"exact: 32π/5 = {REV_EXACT:.2f}", GOOD, 28, RIGHT * 4.6 + DOWN * 1.1),
            ])

        self.play(self.tell("Thin discs: π · f(x)² · Δx each", VO["s6b"]))
        self.cue("Cut the solid")
        cur, hud = discs(REV_N[0]), panel(REV_N[0])
        self.play(FadeOut(solid), LaggedStart(*[FadeIn(c) for c in cur], lag_ratio=0.15), FadeIn(hud), run_time=1.8)
        self.hold()

        self.voice(VO["s6c"])
        for n, ph in zip(REV_N[1:], ("Eight,", "Sixteen,", "Thirty two,")):
            self.cue(ph)
            new, nh = discs(n), panel(n)
            self.play(FadeOut(cur), FadeIn(new), FadeOut(hud), FadeIn(nh), run_time=0.9)
            cur, hud = new, nh
        self.hold()
        self.play(self.tell("V = π ∫ f(x)² dx", VO["s6d"]))
        self.hud(self.cite("Left-edge disc sums computed in code; exact 32π/5"))
        self.settle()
        self.wipe()


class _Base(_Scenes2D, ExplainerScene):
    SCENES = ("slices", "squeeze", "running", "gallery")


class _Base3D(_Scenes3D, Explainer3DScene):
    SCENES = ("volume", "revolve")


class Intro(_Base):
    def construct(self):
        self.play_intro()


class Slices(_Base):
    def construct(self):
        self.scene_slices()


class Squeeze(_Base):
    def construct(self):
        self.scene_squeeze()


class Running(_Base):
    def construct(self):
        self.scene_running()


class Gallery(_Base):
    def construct(self):
        self.scene_gallery()


class Volume(_Base3D):
    def construct(self):
        self.scene_volume()


class Revolve(_Base3D):
    def construct(self):
        self.scene_revolve()


class Outro(_Base):
    def construct(self):
        self.play_outro()
