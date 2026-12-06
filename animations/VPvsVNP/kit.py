"""The film's own pieces: the square of numbers, the six picks, tallies, a log chart.

Every part that changes in place (a number in a cell, a product, a tally) is its
own top-level mobject, kept in a plain Python container: a swap is then a
``FadeOut`` of one mobject and a ``FadeIn`` of another, and no parent group is
ever split (``reference/gotchas.md``, "FadeOut of a nested part").
"""

from __future__ import annotations

import math

import numpy as np
from manimx import *

# ---- the film's colour language --------------------------------------------- #
PERM_C = AMBER  # the permanent
DET_C = SKY  # the determinant
PICK_C = GOLD  # the entries of a pick
MINUS_C = LILAC  # a minus sign: the one difference between the two
VAR_C = MINT  # an entry used as a variable (a, b, c ...) in a bigger square
CLAIM_C = GOLD  # the November 2026 claim


def mns(s):
    """A real minus sign."""
    return str(s).replace("-", "−")


def num(v):
    return mns(f"{v:,}")


def swap_anims(old, new, dy=0.16, rt=0.45):
    """``old`` leaves upward, ``new`` arrives from below, in the same spot."""
    return [
        FadeOut(old, shift=UP * dy, run_time=rt * 0.55),
        Succession(Wait(rt * 0.35), FadeIn(new, shift=UP * dy, run_time=rt * 0.65)),
    ]


def burst(pt, color, r0=0.1, r1=0.5, rt=0.6, width=4):
    """A ring that grows and fades at ``pt``: "here, now"."""
    ring = Circle(radius=r0).set_stroke(color, width).set_fill(opacity=0).move_to(pt)
    return Succession(
        FadeIn(ring, run_time=0.04),
        ring.animate(run_time=rt, rate_func=rate_functions.ease_out_cubic).scale(r1 / r0).set_stroke(opacity=0),
        FadeOut(ring, run_time=0.01),
    )


def blink(box, color, width=6, rt=0.6):
    """An outline that lights up and dies down, safe inside a ``Succession`` or a
    ``LaggedStart``: those put a non-introducing animation's mobject on stage when
    the play starts, so the halo is born invisible and only lights on its turn
    (``manimx.glow`` would show every queued halo at once)."""
    halo = box.copy().set_fill(opacity=0).set_stroke(color, width=width, opacity=0)
    halo.set_z_index(box.z_index + 0.5)

    def light(m, a):
        m.set_stroke(opacity=0.95 * (a / 0.25 if a < 0.25 else (1 - a) / 0.75))

    return UpdateFromAlphaFunc(halo, light, run_time=rt, remover=True)


def cell_box(s, fill=PANEL, stroke=FAINT, sw=2.0):
    return RoundedRectangle(width=s, height=s, corner_radius=0.09 * s).set_stroke(stroke, sw).set_fill(fill, 1)


# ============================================================================ #
# the square of numbers
# ============================================================================ #
class NumSquare:
    """An n x n grid of cells; each label is its own mobject (``labels[r][c]``)."""

    def __init__(self, values, center, s=1.0, gap=0.12, fs=40, color=INK, fmt=num):
        self.n = len(values)
        self.s, self.gap, self.fs, self.color, self.fmt = s, gap, fs, color, fmt
        self.values = [list(r) for r in values]
        c = np.array([center[0], center[1], 0.0])
        step = s + gap
        self.pos = [[c + np.array([(j - (self.n - 1) / 2) * step, ((self.n - 1) / 2 - i) * step, 0])
                     for j in range(self.n)] for i in range(self.n)]
        self.boxes = VGroup(*[cell_box(s).move_to(self.pos[i][j]) for i in range(self.n) for j in range(self.n)])
        self.labels = [[self.make_label(i, j, values[i][j]) for j in range(self.n)] for i in range(self.n)]

    def make_label(self, i, j, v, color=None):
        m = line_txt(self.fmt(v) if not isinstance(v, str) else v, fs=self.fs, color=color or self.color)
        return m.move_to(self.pos[i][j]).set_z_index(2)

    def box(self, i, j):
        return self.boxes[i * self.n + j]

    def all_labels(self):
        return [m for row in self.labels for m in row]

    def row_labels(self, i):
        return self.labels[i]

    def group(self):
        return VGroup(self.boxes, *self.all_labels())

    def frame(self):
        return self.boxes

    def set(self, i, j, v, color=None, rt=0.45):
        """Animations that change cell (i, j) to ``v``."""
        old = self.labels[i][j]
        new = self.make_label(i, j, v, color=color)
        self.labels[i][j] = new
        self.values[i][j] = v
        return swap_anims(old, new, rt=rt)

    def ring(self, i, j, color=PICK_C, sw=5, buff=0.04):
        b = self.box(i, j)
        r = RoundedRectangle(width=b.width + 2 * buff, height=b.height + 2 * buff, corner_radius=0.11 * self.s)
        return r.set_stroke(color, sw).set_fill(color, 0.16).move_to(b).set_z_index(1)

    def pick_rings(self, pick, color=PICK_C, sw=5):
        return VGroup(*[self.ring(i, pick[i], color, sw) for i in range(self.n)])

    def width(self):
        return self.n * self.s + (self.n - 1) * self.gap


# ============================================================================ #
# the picture of one pick: a mini grid with its cells lit, its product below
# ============================================================================ #
class Tile:
    """One of the six picks: the mini grid, ``a × b × c`` and the product.

    Parts are separate mobjects: ``grid`` (VGroup of boxes, lit ones gold), ``mult``,
    ``prod``, ``badge`` (a sign: + / −, ``None`` until shown)."""

    def __init__(self, pick, values, center, s=0.4, gap=0.06, prod_fs=38, mult_fs=21):
        self.pick, self.n = pick, len(pick)
        self.center = np.array([center[0], center[1], 0.0])
        self.s, self.gap, self.prod_fs, self.mult_fs = s, gap, prod_fs, mult_fs
        step = s + gap
        n = self.n
        top = self.center + UP * 0.5
        self.cells = []
        boxes = VGroup()
        for i in range(n):
            for j in range(n):
                lit = pick[i] == j
                b = cell_box(s, fill=PICK_C if lit else PANEL, stroke=PICK_C if lit else FAINT, sw=1.5)
                if lit:
                    b.set_fill(PICK_C, 0.9)
                b.move_to(top + np.array([(j - (n - 1) / 2) * step, ((n - 1) / 2 - i) * step, 0]))
                boxes.add(b)
                self.cells.append(b)
        self.grid = boxes
        self.mult_y = self.center[1] - 0.38
        self.prod_y = self.center[1] - 0.84
        self.values = None
        self.mult = None
        self.prod = None
        self.badge = None
        self.sgn = 1
        self.update_values(values)

    def lit(self, i):
        return self.cells[i * self.n + self.pick[i]]

    def product(self):
        return math.prod(self.values[i][self.pick[i]] for i in range(self.n))

    def update_values(self, values):
        """Rebuild ``mult`` / ``prod`` for new matrix values (not added to the scene)."""
        self.values = [list(r) for r in values]
        picked = [self.values[i][self.pick[i]] for i in range(self.n)]
        parts = " × ".join(mns(v) if v >= 0 else f"({mns(v)})" for v in picked)
        self.mult = line_txt(parts, fs=self.mult_fs, color=MUTED).move_to([self.center[0], self.mult_y, 0])
        self.prod = self.make_prod()
        return self.mult, self.prod

    def make_prod(self, color=None, signed=False):
        p = self.product()
        s = num(p)
        if signed:
            s = ("− " if self.sgn < 0 else "+ ") + (num(p) if p >= 0 else f"({num(p)})")
        col = color or (MINUS_C if (signed and self.sgn < 0) else INK)
        m = line_txt(s, fs=self.prod_fs, color=col, weight="BOLD")
        return m.move_to([self.center[0], self.prod_y, 0])

    def parts(self):
        return [m for m in (self.grid, self.mult, self.prod, self.badge) if m is not None]


# ============================================================================ #
# a labelled value under the square: "permanent  75"
# ============================================================================ #
class Tally:
    def __init__(self, label, color, value, x_left, x_right, y, fs=28, vfs=46):
        self.color, self.y, self.x_right, self.vfs = color, y, x_right, vfs
        self.label = line_txt(label, fs=fs, color=color)
        put(self.label, x_left, y)
        self.value = None
        self.v = value
        if value is not None:
            self.value = self.make(value)

    def make(self, v):
        m = line_txt(num(v) if not isinstance(v, str) else v, fs=self.vfs, color=self.color, weight="BOLD")
        align_baselines(self.label, m)
        return m.shift(RIGHT * (self.x_right - m.get_right()[0]))

    def set(self, v, rt=0.45):
        old = self.value
        self.value = self.make(v)
        self.v = v
        if old is None:
            return [FadeIn(self.value, shift=UP * 0.16, run_time=rt)]
        return swap_anims(old, self.value, rt=rt)


# ============================================================================ #
# a chart with a logarithmic y axis
# ============================================================================ #
def pow10(k, fs=18, color=MUTED):
    """ "10^k" without LaTeX: a base and a raised exponent."""
    if k == 0:
        return line_txt("1", fs=fs, color=color)
    b = line_txt("10", fs=fs, color=color)
    e = txt(str(k), fs=fs * 0.68, color=color)
    e.next_to(b.body, RIGHT, buff=0.03).align_to(b.body, UP).shift(UP * fs * 0.004)
    return VGroup(b, e)


def with_sup(text, sup, fs=22, color=INK, tail="", weight="NORMAL"):
    """ "text" followed by a raised ``sup`` (and an optional ``tail``), LaTeX-free."""
    b = line_txt(text, fs=fs, color=color, weight=weight)
    e = txt(sup, fs=fs * 0.68, color=color, weight=weight)
    e.next_to(b.body, RIGHT, buff=0.03).align_to(b.body, UP).shift(UP * fs * 0.004)
    g = VGroup(b, e)
    if tail:
        t = line_txt(tail, fs=fs, color=color, weight=weight)
        t.next_to(e, RIGHT, buff=0.13)
        align_baselines(b, t)
        g.add(t)
    return g


class LogChart:
    """x linear in [x0, x1], y = log10 of the value in [0, ymax]; ``P(x, v)``."""

    def __init__(self, left, bottom, w, h, x0, x1, ymax, xlog=False):
        self.left, self.bottom, self.w, self.h = left, bottom, w, h
        self.x0, self.x1, self.ymax, self.xlog = x0, x1, ymax, xlog

    def X(self, x):
        if self.xlog:
            u = (np.log10(x) - np.log10(self.x0)) / (np.log10(self.x1) - np.log10(self.x0))
        else:
            u = (np.asarray(x, dtype=float) - self.x0) / (self.x1 - self.x0)
        return self.left + u * self.w

    def Ylog(self, lv):
        return self.bottom + np.asarray(lv, dtype=float) / self.ymax * self.h

    def P(self, x, lv):
        return np.array([float(self.X(x)), float(self.Ylog(lv)), 0.0])

    def axes(self, color=MUTED):
        return VGroup(
            Line([self.left, self.bottom, 0], [self.left + self.w + 0.15, self.bottom, 0]),
            Line([self.left, self.bottom, 0], [self.left, self.bottom + self.h + 0.12, 0]),
        ).set_stroke(color, 2)

    def curve(self, xs, lvs, color, width=5, ymax=None):
        ymax = self.ymax if ymax is None else ymax
        pts = [self.P(x, min(lv, ymax)) for x, lv in zip(xs, lvs, strict=True) if lv <= ymax + 1e-9]
        v = VMobject()
        if len(pts) >= 2:
            v.set_points_smoothly(pts) if len(pts) < 6 else v.set_points_as_corners(pts)
        return v.set_stroke(color, width).set_fill(opacity=0)

    def y_ticks(self, ks, fs=18):
        g = VGroup()
        for k in ks:
            y = float(self.Ylog(k))
            g.add(Line([self.left, y, 0], [self.left - 0.08, y, 0]).set_stroke(MUTED, 2))
            lab = pow10(k, fs=fs)
            lab.move_to([self.left - 0.16 - lab.width / 2, y, 0])
            g.add(lab)
        return g

    def x_ticks(self, xs, fs=18, fmt=str):
        g = VGroup()
        for x in xs:
            px = float(self.X(x))
            g.add(Line([px, self.bottom, 0], [px, self.bottom - 0.08, 0]).set_stroke(MUTED, 2))
            g.add(line_txt(fmt(x), fs=fs, color=MUTED).move_to([px, self.bottom - 0.3, 0]))
        return g

    def grid(self, ks, color=FAINT):
        return VGroup(*[Line(self.P(self.x0, k), self.P(self.x1, k)).set_stroke(color, 1.2, opacity=0.6) for k in ks])
