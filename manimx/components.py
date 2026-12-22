"""Small reusable glyphs: chips, pills, arrows, ticks, stamps.

These are the most-copied helpers of the older films, in their most common
form. They are deliberately plain: the *hero visual* of a scene (a heatmap, a
graph, a chart, the real data structure) is film-specific and should carry
the explanation; these only label and connect it.
"""

from __future__ import annotations

import numpy as np
from manim import (
    DOWN,
    RIGHT,
    Arrow,
    Dot,
    Line,
    Mobject,
    RoundedRectangle,
    VGroup,
    VMobject,
)

from .motion import mix
from .palette import BAD, BG, FAINT, GOOD, INK, MUTED, PANEL, THEME
from .text import Text, txt

# what a card's shadow is made of: a warm brown on the warm page, a slate on the white one
SHADE = {"warm": "#8A5A3C", "light": "#4A5568"}.get(THEME, "#000000")


def _tint(color, fill):
    """The fill of a tinted box: the colour at opacity ``fill``. On the warm page a
    film of colour over the paper turns grey, so the box takes a flat tint of the
    cards' cream instead. Returns ``(fill_color, fill_opacity)``."""
    if THEME == "warm":
        return mix(PANEL, color, fill), 1.0
    return color, fill


def soft_shadow(mob, spread=0.22, drop=0.07, steps=9, strength=0.2, radius=0.16):
    """A soft shadow for the card ``mob``: a few faint rounded rectangles, each a
    little larger, slightly below it. Add it *before* the card (``VGroup(soft_shadow(
    panel[0]), panel)``): it is what lifts a card off a light page."""
    g = VGroup()
    for k in range(steps, 0, -1):
        d = spread * k / steps
        g.add(
            RoundedRectangle(
                width=mob.width + 2 * d,
                height=mob.height + 2 * d,
                corner_radius=radius + d,
                stroke_width=0,
                fill_color=SHADE,
                fill_opacity=strength / steps * (1 - 0.6 * (k - 1) / steps),
            ).move_to(mob.get_center() + DOWN * drop)
        )
    return g


def card(mob=None, w=None, h=None, pad=0.32, radius=0.16, shadow=True):
    """A card to put a picture on: the panel colour (cream on the warm page), a
    hairline edge and a soft shadow. Sized to ``mob`` plus ``pad`` and placed behind
    it, or ``w`` x ``h``. It does not contain ``mob``: ``self.play(FadeIn(card(t)),
    FadeIn(t))``. ``c.sheet`` is the card itself (for sizes and edges)."""
    width = (mob.width + 2 * pad) if w is None else w
    height = (mob.height + 2 * pad) if h is None else h
    sheet = RoundedRectangle(
        width=width,
        height=height,
        corner_radius=radius,
        stroke_color=FAINT,
        stroke_width=1.5,
        fill_color=PANEL,
        fill_opacity=1.0,
    )
    if mob is not None:
        sheet.move_to(mob)
    g = VGroup(soft_shadow(sheet, radius=radius), sheet) if shadow else VGroup(sheet)
    g.sheet = sheet
    return g


def chip(
    text,
    color,
    fs=20,
    fill=0.14,
    w=None,
    h=0.56,
    tcolor=None,
    weight="NORMAL",
    radius=0.12,
):
    """A tinted rounded box with a centred label that auto-fits.

    Width hugs the label unless ``w`` is given. ``g.box`` / ``g.label`` expose
    the parts (e.g. ``g.box.animate.set_stroke(BAD)``).
    """
    label = txt(text, fs=fs, color=tcolor or INK, weight=weight)
    width = label.width + 0.5 if w is None else w
    if label.width > width - 0.3:
        label.scale((width - 0.3) / label.width)
    fill_color, fill = _tint(color, fill)
    box = RoundedRectangle(
        width=width,
        height=h,
        corner_radius=radius,
        stroke_color=color,
        stroke_width=2.5,
        fill_color=fill_color,
        fill_opacity=fill,
    )
    label.move_to(box)
    g = VGroup(box, label)
    g.box = box
    g.label = label
    return g


def pill(text, color, fs=22, fill=0.16, weight="BOLD"):
    """A coloured tag (column headers, legends, "HIT" / "MISS" badges)."""
    t = txt(text, fs=fs, color=color, weight=weight)
    fill_color, fill = _tint(color, fill)
    box = RoundedRectangle(
        width=t.width + 0.44,
        height=t.height + 0.26,
        corner_radius=0.13,
        stroke_color=color,
        stroke_width=2,
        fill_color=fill_color,
        fill_opacity=fill,
    )
    box.move_to(t)
    return VGroup(box, t)


def stamp(text, color, fs=40):
    """A tilted rubber stamp: ``stamp("BLOCKED", BAD)``. Land it with ``FadeIn(scale=1.4)``."""
    t = txt(text, fs=fs, color=color, weight="BOLD")
    box = RoundedRectangle(
        width=t.width + 0.5,
        height=t.height + 0.36,
        corner_radius=0.14,
        stroke_color=color,
        stroke_width=5,
        fill_opacity=0,
    )
    t.move_to(box)
    return VGroup(box, t).rotate(-0.16)


def plate(mob, pad_x=0.14, pad_y=0.09, op=0.72):
    """Put a background-coloured plate behind ``mob`` so it reads over wires/grids."""
    bg = RoundedRectangle(
        width=mob.width + 2 * pad_x,
        height=mob.height + 2 * pad_y,
        corner_radius=0.08,
        stroke_width=0,
        fill_color=BG,
        fill_opacity=op,
    ).move_to(mob)
    return VGroup(bg, mob)


def _point(p, which):
    if isinstance(p, Mobject):
        raise TypeError(
            f"arr() {which} must be a point, got a {type(p).__name__}. Pass an edge "
            "point such as box.get_right(): Arrow(mobject, mobject) resolves "
            "endpoints from the raw bezier cloud and comes out diagonal."
        )
    return p


def arr(a, b, color=MUTED, sw=4, buff=0.12, tip=0.2):
    """A straight arrow between two *points* (``box.get_right()``, never ``box``)."""
    return Arrow(
        _point(a, "start"),
        _point(b, "end"),
        buff=buff,
        stroke_width=sw,
        color=color,
        max_tip_length_to_length_ratio=0.35,
        tip_length=tip,
    )


def wire(a, b, color=MUTED, sw=2.0, op=0.85):
    """A plain connecting line (no head), for many-to-many wiring."""
    return Line(
        _point(a, "start"), _point(b, "end"), stroke_width=sw, color=color
    ).set_stroke(opacity=op)


def make_tick(color=GOOD, sw=7, scale=1.0):
    """A hand-drawn check mark."""
    v = VMobject()
    v.set_points_as_corners(
        [
            np.array([-0.2, 0.0, 0]),
            np.array([-0.05, -0.18, 0]),
            np.array([0.24, 0.22, 0]),
        ]
    )
    return v.set_stroke(color=color, width=sw).scale(scale)


def make_cross(color=BAD, sw=7, scale=1.0):
    """A hand-drawn cross."""
    a = Line([-0.18, -0.18, 0], [0.18, 0.18, 0])
    b = Line([-0.18, 0.18, 0], [0.18, -0.18, 0])
    return VGroup(a, b).set_stroke(color=color, width=sw).scale(scale)


def dot_label(text, color, fs=24):
    """A coloured dot followed by a label: legends and key rows."""
    d = Dot(radius=0.08, color=color)
    t = Text(text, font_size=fs, color=INK).next_to(d, RIGHT, buff=0.2)
    return VGroup(d, t)
