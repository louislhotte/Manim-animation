"""Pieces of a memory or systems diagram that several films draw the same way.

They were born in the films about Python's memory (``animations/StackHeap``,
``animations/Polymorphism``, which still carry their own copies) and moved here
when a third film needed them (``animations/CPythonInternals``):

``mono_line``   a line of Menlo in a line-high box (rows of code, addresses, bytes)
``hx``          an address as it is written: ``0x104f7ac30``
``Ref``         a reference: a curve that leaves a slot and lands, with an arrowhead,
                on what it refers to
``Term``        a terminal window: the command, then lines of output added one by one
``Dimmer``      scale the opacity of a whole family, and bring it back
``flash``       a gold outline lights around each mobject and fades: "this one"
"""

from __future__ import annotations

import numpy as np
from manim import (
    LEFT,
    RIGHT,
    AnimationGroup,
    Create,
    CubicBezier,
    Dot,
    FadeIn,
    FadeOut,
    Polygon,
    RoundedRectangle,
    ShowPassingFlash,
    Succession,
    SurroundingRectangle,
    UpdateFromAlphaFunc,
    VGroup,
    VMobject,
    Wait,
    rate_functions,
)

from .palette import CODE_BG, FAINT, GOLD, INK, MONO, MUTED
from .text import clamp_width, line_txt

REF_C = "#CDD4DF"  # a reference: light grey, whatever it points to


def hx(a):
    return f"0x{a:x}"


def mono_line(s, fs=22, color=INK, **kw):
    """Menlo in a box as tall as its line: rows share a baseline (``line_txt``)."""
    return line_txt(s, fs=fs, color=color, font=MONO, **kw)


def curve_length(c, n=24):
    pts = np.array([c.point_from_proportion(t) for t in np.linspace(0, 1, n)])
    return float(np.sum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))


def _bezier(p, q, bend):
    """Leave ``p`` and reach ``q`` horizontally, in the direction of travel."""
    p, q = np.array(p, float), np.array(q, float)
    d = max(0.35, abs(q[0] - p[0]) * 0.5) if bend is None else bend
    k = 1.0 if q[0] >= p[0] else -1.0
    return [p, p + RIGHT * d * k, q - RIGHT * d * k, q]


class Ref(VGroup):
    """A reference: a smooth curve from ``p`` (the slot that holds it) to ``q`` (the
    object), leaving and arriving horizontally, with an arrowhead at ``q``.
    ``path=[...]`` gives an orthogonal route instead; ``dot=True`` draws the slot's
    own dot at ``p``."""

    def __init__(self, p, q, color=REF_C, bend=None, path=None, sw=3.2, dot=False, tip_len=0.2):
        super().__init__()
        if path is not None:
            pts = [np.array(x, float) for x in path]
            curve = VMobject().set_points_as_corners(pts)
            end_dir = pts[-1] - pts[-2]
            p = pts[0]
        else:
            a, b, c, d = _bezier(p, q, bend)
            curve = CubicBezier(a, b, c, d)
            end_dir = d - c
        curve.set_stroke(color, sw).set_fill(opacity=0)
        end = curve.get_end()
        u = end_dir / (np.linalg.norm(end_dir) or 1)
        base = end - u * tip_len
        nrm = np.array([-u[1], u[0], 0])
        tip = Polygon(end, base + nrm * tip_len / 2, base - nrm * tip_len / 2)
        tip.set_stroke(color, 1).set_fill(color, 1)
        # stop the line under the tip, so the tip's point stays sharp
        curve.pointwise_become_partial(
            curve, 0, 1 - min(0.5, (tip_len * 0.6) / max(curve_length(curve), 0.01))
        )
        self.curve, self.tip, self.slot = curve, tip, None
        self.add(curve, tip)
        if dot:
            self.slot = Dot(np.array(p, float), radius=0.07, color=color)
            self.add(self.slot)
        self.set_z_index(4)

    def draw(self, rt=0.6):
        parts = [
            Create(self.curve, run_time=rt * 0.8, rate_func=rate_functions.ease_in_out_sine),
            FadeIn(self.tip, scale=0.4, run_time=rt * 0.2),
        ]
        if self.slot is not None:
            parts.insert(0, FadeIn(self.slot, scale=0.5, run_time=0.01))
        return Succession(*parts)

    def vanish(self, rt=0.5):
        return FadeOut(self, run_time=rt)

    def shine(self, color=GOLD, rt=0.9):
        """Light runs along the reference: it is the one being talked about."""
        c = self.curve.copy().set_stroke(color, 6, opacity=0.9).set_z_index(5)
        return Succession(ShowPassingFlash(c, time_width=0.6, run_time=rt))


def flash(*mobs, color=GOLD, rt=1.0, buff=0.07, sw=3):
    """A gold outline lights around each of ``mobs`` and fades: "this one"."""
    rings = [
        SurroundingRectangle(m, buff=buff, corner_radius=0.07)
        .set_stroke(color, sw)
        .set_fill(opacity=0)
        .set_z_index(9)
        for m in mobs
    ]
    return AnimationGroup(
        *[
            Succession(
                FadeIn(r, run_time=rt * 0.25), Wait(rt * 0.35), FadeOut(r, run_time=rt * 0.4)
            )
            for r in rings
        ]
    )


class Dimmer:
    """Scale the opacity of a whole mobject family, from its opacities as they are now:
    ``Dimmer(m).set(0.3)``; ``anim(0.3, 1, rt)`` lights it back up (one animation of
    ``m`` itself). Strokes and fills keep their own proportions."""

    def __init__(self, mob):
        self.mob = mob
        self.base = [
            (m, m.get_fill_opacity(), m.get_stroke_opacity())
            for m in mob.family_members_with_points()
        ]

    def set(self, k):
        for m, f, st in self.base:
            m.set_fill(opacity=f * k, family=False)
            m.set_stroke(opacity=st * k, family=False)
        return self.mob

    def anim(self, k0, k1, rt=0.6):
        return UpdateFromAlphaFunc(
            self.mob, lambda _, a: self.set(k0 + (k1 - k0) * a), run_time=rt
        )


class Term(VGroup):
    """A terminal: a dark window with the command. Output lines are separate mobjects
    (``line(i, s)``): added to the scene one by one, never into this group."""

    ADV = 0.0083  # Menlo advances this many units per character per point

    def __init__(self, command, x0, top, w, rows=2, fs=18, prompt="$ "):
        super().__init__()
        self.x0, self.top, self.w, self.fs = x0, top, w, fs
        self.pitch = fs * 0.0215
        h = 0.2 + (rows + 1) * self.pitch + 0.18
        self.bg = RoundedRectangle(width=w, height=h, corner_radius=0.14)
        self.bg.set_stroke(FAINT, 2).set_fill(CODE_BG, 1).move_to([x0 + w / 2, top - h / 2, 0])
        self.prompt = mono_line(f"{prompt}{command}", fs=fs, color=MUTED)
        self.prompt.move_to([x0 + 0.25, top - 0.2 - self.pitch / 2, 0], aligned_edge=LEFT)
        self.add(self.bg, self.prompt)

    def line(self, i, s, color=INK, fs=None):
        """Output row ``i``. Leading spaces are kept as a shift (Pango would drop them)."""
        fs = fs or self.fs
        lead = len(s) - len(s.lstrip(" "))
        m = mono_line(s.lstrip(" "), fs=fs, color=color)
        m.move_to(
            [self.x0 + 0.25 + lead * self.ADV * fs, self.prompt.get_y() - (i + 1) * self.pitch, 0],
            aligned_edge=LEFT,
        )
        return clamp_width(m, self.w - 0.4, about_edge=LEFT)
