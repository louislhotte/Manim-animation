"""kit.py: the pieces the Rattle film is drawn with, in the house look (a flat warm page,
cream cards, one clay accent, flat fills, nothing that glows).

``Listing``   an editor window (a cream card) whose lines lay themselves out: a block of
              lines can fold away and open again (the contract sliding into its function)
``Stair``     lists of every length, stacked: row k is a list of k elements, and a
              square is one call ``at(index)`` on it. The stepped edge between the
              squares that exist and the ones past the end is ``index < length``
``Checker``   the proof checker: a card with a lamp that turns green or red
``SpeedBars`` two bars against a baseline at 1 (speeds as multiples of libdeflate's)
``Waffle``    a block of small squares, each worth so many lines, painted by kind
``person``, ``fiend``, ``spark``, ``bug``   who writes or reads (a person, a hostile one, an AI model), and a defect
``tag``       a word in a tinted box, placed by its baseline (a row of them lines up)
``light_up``, ``pulse``   the outline of a box shows at a given moment of a longer play, or again and again
``glint``, ``run_along``  squares deepen in turn; a cursor goes along a row and starts again (the program runs)
``Wash``      fade a group towards the page with flat colours (never a film of colour over the paper)

The film has no sentence on screen: a view is its title and its picture (code, formulas,
numbers and names count as picture). These pieces carry what captions used to say.
"""

from __future__ import annotations

import os

os.environ.setdefault("MX_THEME", "warm")  # the house page: read once, when manimx is imported

import numpy as np  # noqa: E402
from manimx import *  # noqa: E402
from manimx.code import WINDOW_DOTS  # noqa: E402

# Manim wraps a Text at the width of the frame *in pixels*: a 60-character line of
# code stays on one line at 1080p and breaks in the 256-pixel frames that time the
# cues (tools/narration/cue_times.py). Text is laid out for the film's own frame,
# whatever is being rendered.
import manimpango  # noqa: E402

if not getattr(manimpango.text2svg, "_film_frame", False):
    _text2svg = manimpango.text2svg

    def _text2svg_for_the_film(settings, size, line_spacing, disable_liga, file_name, start_x, start_y,
                               width, height, text, *rest, **kw):
        return _text2svg(settings, size, line_spacing, disable_liga, file_name, start_x, start_y,
                         max(width, 1920), max(height, 1080), text, *rest, **kw)

    _text2svg_for_the_film._film_frame = True
    manimpango.text2svg = _text2svg_for_the_film

# ---- the film's colour language ------------------------------------------------ #
# One accent, clay: the contract, and what is trusted because a person has to read it.
# Statuses never rest on their colour (on this page red is close to clay, and green to both
# for many eyes): proved has a tick, refused a cross, trusted and tested their word.
CONTRACT_C = GOLD  # clay on this page
TRUST_C = GOLD  # trusted, not proved: the same accent
DATA_C = MINT  # a list's elements
# Code and proofs sit side by side in scene 4. The page's blue and purple fail the colour-vision
# check of the dataviz skill there (deutan dE 2.2); blue and this plum pass it with clay, all
# pairs, on the page and on a card (worst pair 10.9, and 18.1 for full colour vision).
CODE_C = SKY  # the implementation
PROOF_C = "#7D2F6B"  # proofs
OK_C = GOOD  # proved, accepted
OUT_C = BAD  # past the end, refused
MARK_C = PANEL  # a tick or a cross drawn on a filled disc or square: the cream of the cards
SLOT_C = mix(BG, MUTED, 0.4)  # the outline of an empty square (the cards' hairline is too faint for it on the page)

ADV = 0.0083  # Menlo advances this many units per character per point
REST = 0.62  # how much of its colour a square has when nothing is said about it


def tone(color, k=0.0):
    """The flat fill of a square of ``color``: a tint of it on the page at rest (``k=0``),
    the full colour when it is the one being talked about (``k=1``). A highlight is deeper,
    never paler, and never a film of colour over the paper."""
    return mix(mix(BG, color, REST), color, k)


def alive(mob):
    """A mobject driven by ``Tween`` needs an updater, or Manim paints it once per play."""
    mob.add_updater(lambda _: None)
    return mob


def glyphs_of(line, sub, nth=0):
    """The glyphs of ``sub`` in a line of a ``Listing`` (a space has no glyph)."""
    text, i = line.text, -1
    for _ in range(nth + 1):
        i = text.index(sub, i + 1)
    a = len(text[:i].replace(" ", ""))
    return VGroup(*line.body.submobjects[a : a + len(sub.replace(" ", ""))])


def glint(cells, run_time, period=1.3):
    """Squares deepen one after the other, again and again, for the whole ``run_time``:
    these are the ones being talked about. They end as they began. Each square has a
    ``hue`` (``Stair`` gives it one)."""
    cells = list(cells)
    n, k = max(1, round(run_time / period)), len(cells)

    def step(_, a):
        u = (a * n) % 1.0
        for i, c in enumerate(cells):
            d = abs(u * (k + 3.0) - 1.5 - i)
            c.set_fill(tone(c.hue, 0.0 if a >= 1 else max(0.0, 1.0 - d / 1.6)), 1.0)

    return UpdateFromAlphaFunc(VGroup(*cells), step, run_time=run_time, rate_func=linear)


def light_up(box, color, at, rt, total, width=7):
    """``glow`` for a later moment of a longer play: the outline of ``box`` is absent until
    ``at`` seconds, shows and goes over ``rt``, and stays absent until ``total``.
    (A ``glow`` placed after a ``Wait`` in a ``Succession`` is on stage, fully drawn, from the
    first frame: its outline belongs to a group that the scene adds when the play begins.)"""
    halo = box.copy().set_fill(opacity=0).set_stroke(color, width=width, opacity=0.0)
    halo.set_z_index(box.z_index + 0.5)

    def step(h, a):
        u = (a * total - at) / max(rt, 1e-6)
        k = 0.0 if u <= 0.0 or u >= 1.0 else (u / 0.25 if u < 0.25 else (1.0 - u) / 0.75)
        h.set_stroke(opacity=0.95 * k)

    return UpdateFromAlphaFunc(halo, step, run_time=total, rate_func=linear, remover=True)


def pulse(box, color, run_time, period=0.9, width=6):
    """The outline of ``box`` shows in ``color`` and goes, again and again: a verdict that
    stands (the checker refusing) for as long as the narrator needs."""
    halo = box.copy().set_fill(opacity=0).set_stroke(color, width=width, opacity=0.0)
    halo.set_z_index(box.z_index + 0.5)
    n = max(1, round(run_time / period))

    def step(h, a):
        h.set_stroke(opacity=0.0 if a >= 1 else 0.9 * float(np.sin(np.pi * ((a * n) % 1.0)) ** 2))

    return UpdateFromAlphaFunc(halo, step, run_time=run_time, rate_func=linear, remover=True)


def run_along(cursor, cells, run_time, lap=1.1, bad=None):
    """``cursor`` goes from square to square of ``cells`` and starts again, for the whole
    ``run_time``; the square it is on deepens. It ends on the last square. From square
    ``bad`` on (past the end of the list), the cursor is red and the squares keep their fill."""
    cells = list(cells)
    n, k = max(1, round(run_time / lap)), len(cells)

    def step(_, a):
        i = k - 1 if a >= 1 else min(k - 1, int(((a * n) % 1.0) * k))
        cursor.move_to(cells[i])
        if bad is not None:
            cursor.set_stroke(OUT_C if i >= bad else INK)
        for j, c in enumerate(cells):
            if bad is None or j < bad:
                c.set_fill(tone(c.hue, 1.0 if (j == i and a < 1) else 0.0), 1.0)

    return UpdateFromAlphaFunc(VGroup(cursor, *cells), step, run_time=run_time, rate_func=linear)


class Wash:
    """Fade a whole mobject family towards the page, with flat colours: ``Wash(m).anim(1, 0.3)``
    leaves 30 % of each colour (``k=1``: as it was, ``k=0``: the page). What a dark page does
    with opacity; here a film of colour over the paper would turn grey."""

    def __init__(self, mob, ground=BG):
        self.mob, self.ground = mob, ground
        self.base = [(m, m.get_fill_color(), m.get_stroke_color()) for m in mob.family_members_with_points()]

    def set(self, k):
        for m, f, s in self.base:
            m.set_fill(mix(self.ground, f, k), family=False)
            m.set_stroke(mix(self.ground, s, k), family=False)
        return self.mob

    def anim(self, k0, k1, rt=0.6):
        return UpdateFromAlphaFunc(self.mob, lambda _, a: self.set(k0 + (k1 - k0) * a), run_time=rt)


def person(color=INK, s=1.0):
    """A person: the one who reads, or writes."""
    head = Circle(radius=0.115 * s, stroke_width=0, fill_color=color, fill_opacity=1.0)
    body = AnnularSector(inner_radius=0, outer_radius=0.215 * s, angle=PI, start_angle=0, stroke_width=0,
                         fill_color=color, fill_opacity=1.0)
    body.next_to(head, DOWN, buff=0.035 * s)
    return VGroup(head, body)


def fiend(color=OUT_C, s=1.0):
    """A hostile author: a person with two horns. (Its red is close to the clay of the
    reader on this page: the horns are what tells them apart.)"""
    g = person(color, s)
    head = g[0]
    for side in (-1, 1):
        base = head.get_center() + np.array([side * 0.07 * s, 0.085 * s, 0.0])
        tip = head.get_center() + np.array([side * 0.15 * s, 0.215 * s, 0.0])
        back = head.get_center() + np.array([side * 0.115 * s, 0.03 * s, 0.0])
        g.add(Polygon(base, tip, back, stroke_width=0, fill_color=color, fill_opacity=1.0))
    return g


def spark(color=INK, s=1.0):
    """A four-pointed star and a smaller one: the mark that stands for an AI model."""
    def star(r):
        pts = [np.array([np.cos(k * PI / 4), np.sin(k * PI / 4), 0.0]) * (r if k % 2 == 0 else r * 0.32) for k in range(8)]
        return Polygon(*pts, stroke_width=0, fill_color=color, fill_opacity=1.0)

    big, small = star(0.23 * s), star(0.1 * s)
    small.move_to(big.get_center() + np.array([0.21, 0.19, 0.0]) * s)
    return VGroup(big, small)


def bug(color=TRUST_C, s=1.0):
    """A bug, as programmers draw one: a body, a head, six legs, two feelers."""
    body = Ellipse(width=0.15 * s, height=0.2 * s, stroke_width=0, fill_color=color, fill_opacity=1.0)
    head = Circle(radius=0.048 * s, stroke_width=0, fill_color=color, fill_opacity=1.0).move_to([0, 0.125 * s, 0])
    lines = VGroup()
    for y, tilt in ((0.055, 0.045), (0.0, 0.0), (-0.055, -0.045)):
        for side in (-1, 1):
            lines.add(Line([side * 0.06 * s, y * s, 0], [side * 0.145 * s, (y + tilt) * s, 0]))
    for side in (-1, 1):
        lines.add(Line([side * 0.02 * s, 0.16 * s, 0], [side * 0.065 * s, 0.215 * s, 0]))
    lines.set_stroke(color, 2.4 * s)
    return VGroup(lines, body, head)


def underline(mob, color=CONTRACT_C, sw=3, drop=0.07):
    a, b = mob.get_corner(DL) + DOWN * drop, mob.get_corner(DR) + DOWN * drop
    return Line(a, b).set_stroke(color, sw)


def tag(text, color, fs=21, h=0.62, fill=0.16):
    """A tinted rounded box around one word. Unlike ``chip``, the label is placed by its
    line and not by its ink, so a row of tags shares one baseline whatever its letters
    ("compress" has no tall letter and one that hangs: centred by its ink, it rides high)."""
    label = line_txt(text, fs=fs, color=INK)
    box = RoundedRectangle(width=label.width + 0.5, height=h, corner_radius=0.12, stroke_color=color, stroke_width=2.5,
                           fill_color=mix(PANEL, color, fill), fill_opacity=1.0)
    label.move_to(box).set_z_index(2)  # above a tint that passes over its box
    g = VGroup(box, label)
    g.box, g.label = box, label
    return g


class Listing(VGroup):
    """Real code in an editor window: a cream card with a soft shadow. ``folded`` rows close
    up as ``fold`` goes from 0 to 1 and open again as it comes back (``Tween(listing,
    fold=0.0)``). The text is drawn above what marks it (``band``, a passing tint), so a
    mark never greys a letter."""

    BAR_H, PAD_X, PAD_TOP, PAD_BOT = 0.44, 0.38, 0.14, 0.2
    TEXT_Z, MARK_Z = 2, 1

    def __init__(self, rows, title, x0, top, fs=18, w=None, folded=(), colors=None, fold=0.0, gutter=None):
        super().__init__()
        self.fs, self.x0, self.top_y, self.fold = fs, x0, top, float(fold)
        self.folded = set(folded)
        self.pitch = mono_line("H", fs=fs).height
        self.lines = []
        for s in rows:
            body = s.lstrip(" ")
            m = mono_line(body, fs=fs, color=PLAIN, t2c=safe_t2c(body, colors or {})).set_z_index(self.TEXT_Z)
            m.lead, m.text = len(s) - len(body), body
            self.lines.append(m)
        # line numbers, as an editor shows them: a row that continues the line above has a
        # wrap mark instead, so a line wrapped over three rows is still seen to be one line
        self.numbers, self.wraps = [], []
        for i, n in enumerate(gutter or []):
            self.numbers.append(mono_line(n, fs=fs - 3, color=MUTED).set_z_index(self.TEXT_Z) if n else None)
            if not n:
                self.wraps.append((i, self._wrap_mark()))
        self.gut_w = 0.62 if gutter else 0.0
        self.rule = Line(ORIGIN, DOWN).set_stroke(FAINT, 2).set_z_index(self.TEXT_Z) if gutter else None
        text_w = max(m.width + m.lead * ADV * fs for m in self.lines)
        self.w = w or text_w + 2 * self.PAD_X + self.gut_w
        self.bg = RoundedRectangle(width=self.w, height=1.0, corner_radius=0.14)
        self.shadow = soft_shadow(self.bg, radius=0.14)
        self.bar = RoundedRectangle(width=self.w, height=self.BAR_H, corner_radius=0.14, stroke_width=0,
                                    fill_color=CODE_BAR, fill_opacity=1.0)
        self.bar.move_to([x0 + self.w / 2, top - self.BAR_H / 2, 0])
        self.dots = VGroup(*[Dot(radius=0.045, color=c) for c in WINDOW_DOTS]).arrange(RIGHT, buff=0.11)
        self.dots.move_to([x0 + 0.42, top - self.BAR_H / 2, 0])
        self.label = self.name_tag(title)
        self.add(self.shadow, self.bg, self.bar, self.dots, self.label, *self.lines,
                 *[n for n in self.numbers if n is not None], *[m for _, m in self.wraps])
        if self.rule is not None:
            self.add(self.rule)
        self.refresh()
        alive(self)

    def _wrap_mark(self):
        """What an editor puts before a row that continues the line above: a hooked arrow."""
        a = 0.065
        hook = VMobject().set_points_as_corners([[0, a, 0], [0, -a, 0], [1.9 * a, -a, 0]])
        tip = VMobject().set_points_as_corners([[1.9 * a - 0.055, -a + 0.055, 0], [1.9 * a, -a, 0], [1.9 * a - 0.055, -a - 0.055, 0]])
        return VGroup(hook, tip).set_stroke(MUTED, 2).set_fill(opacity=0).set_z_index(self.TEXT_Z)

    def name_tag(self, title):
        """The file's path, in the window's title bar."""
        t = clamp_width(mono_line(title, fs=14, color=MUTED), self.w - 1.3)
        return t.move_to([self.x0 + 0.86, self.top_y - self.BAR_H / 2, 0], aligned_edge=LEFT)

    def _share(self, k):
        return (1.0 - self.fold) if k in self.folded else 1.0

    def y_of(self, i):
        """The middle of row ``i``, with the fold as it is now."""
        above = sum(self._share(k) for k in range(i))
        return self.top_y - self.BAR_H - self.PAD_TOP - (above + self._share(i) / 2) * self.pitch

    def height_now(self):
        n = sum(self._share(k) for k in range(len(self.lines)))
        return self.BAR_H + self.PAD_TOP + n * self.pitch + self.PAD_BOT

    def refresh(self):
        h = self.height_now()
        box = RoundedRectangle(width=self.w, height=h, corner_radius=0.14, stroke_color=FAINT, stroke_width=1.5,
                               fill_color=CODE_BG, fill_opacity=1.0)
        self.bg.become(box.move_to([self.x0 + self.w / 2, self.top_y - h / 2, 0]))
        self.shadow.become(soft_shadow(self.bg, radius=0.14))
        for i, m in enumerate(self.lines):
            m.move_to([self.x0 + self.PAD_X + self.gut_w + m.lead * ADV * self.fs, self.y_of(i), 0], aligned_edge=LEFT)
            if i in self.folded:  # gone before the gap has closed, back once it has opened
                m.body.set_opacity(float(np.clip(1.0 - 1.7 * self.fold, 0.0, 1.0)))
        gx = self.x0 + self.PAD_X + self.gut_w - 0.3
        for i, n in enumerate(self.numbers):
            if n is not None:
                n.move_to([gx, self.y_of(i), 0], aligned_edge=RIGHT)
        for i, mark in self.wraps:
            mark.move_to([gx - 0.09, self.y_of(i), 0])
        if self.rule is not None:
            x, k = self.x0 + self.PAD_X + self.gut_w - 0.15, len(self.lines) - 1
            self.rule.put_start_and_end_on([x, self.y_of(0) + self.pitch / 2 - 0.03, 0], [x, self.y_of(k) - self.pitch / 2 + 0.03, 0])
        return self

    def band(self, i, j=None, color=CONTRACT_C, opacity=0.2):
        """A bar of flat tint behind rows ``i`` to ``j`` (``opacity``: how much of the colour)."""
        j = i if j is None else j
        hi, lo = self.y_of(i) + self.pitch / 2, self.y_of(j) - self.pitch / 2
        r = RoundedRectangle(width=self.w - 0.22, height=hi - lo, corner_radius=0.07, stroke_width=0,
                             fill_color=mix(CODE_BG, color, opacity), fill_opacity=1.0)
        return r.move_to([self.x0 + self.w / 2, (hi + lo) / 2, 0]).set_z_index(self.MARK_Z)

    def edge_mark(self, i, j=None, color=CONTRACT_C):
        """A thick stroke down the left edge of rows ``i`` to ``j``: "these lines"."""
        j = i if j is None else j
        hi, lo = self.y_of(i) + self.pitch / 2 - 0.04, self.y_of(j) - self.pitch / 2 + 0.04
        x = self.x0 + 0.15
        return Line([x, hi, 0], [x, lo, 0]).set_stroke(color, 5).set_z_index(self.TEXT_Z)

    def under(self, i, sub, color=CONTRACT_C, sw=3, nth=0):
        """A line under the glyphs of ``sub`` in row ``i``, at one height for the whole row
        (hung from the row, not from the ink: a word with a "p" would get it lower)."""
        g = glyphs_of(self.lines[i], sub, nth)
        y = self.y_of(i) - 0.48 * self.pitch
        return Line([g.get_left()[0], y, 0], [g.get_right()[0], y, 0]).set_stroke(color, sw).set_z_index(self.TEXT_Z)

    def bottom_y(self):
        return self.top_y - self.height_now()

    def right_x(self):
        return self.x0 + self.w


class Stair(VGroup):
    """Lists of every length, one per row: row ``r`` has ``lengths[r]`` elements, then
    the squares past its end. ``cells[r][c]`` is the call ``at(c)`` on that list."""

    def __init__(self, lengths, cols, cell=0.4, gap=0.07, fs=17):
        super().__init__()
        self.lengths, self.cols, self.cell, self.gap = list(lengths), cols, cell, gap
        self.pitch = cell + gap
        self.cells, self.rows = [], VGroup()
        for r, n in enumerate(self.lengths):
            row = []
            for c in range(cols):
                s = Square(side_length=cell)
                if c < n:
                    s.set_stroke(width=0).set_fill(tone(DATA_C), 1.0)
                    s.hue = DATA_C
                else:
                    s.set_stroke(SLOT_C, 1.6).set_fill(tone(OUT_C), 0.0)
                    s.hue = OUT_C
                s.move_to([c * self.pitch, -r * self.pitch, 0])
                row.append(s)
            self.cells.append(row)
            self.rows.add(VGroup(*row))
        self.row_tags = VGroup(*[
            line_txt(str(n), fs=fs, color=MUTED).move_to([-self.pitch * 0.95, -r * self.pitch, 0])
            for r, n in enumerate(self.lengths)])
        self.col_tags = VGroup(*[
            line_txt(str(c), fs=fs, color=MUTED).move_to([c * self.pitch, self.pitch * 0.92, 0]) for c in range(cols)])
        mid_x, mid_y = (cols - 1) / 2 * self.pitch, -(len(self.lengths) - 1) / 2 * self.pitch
        self.col_title = line_txt("index", fs=fs, color=MUTED).move_to([mid_x, self.pitch * 1.72, 0])
        self.row_title = line_txt("length", fs=fs, color=MUTED).rotate(PI / 2)
        self.row_title.move_to([-self.pitch * 1.85, mid_y, 0])
        self.add(self.rows, self.row_tags, self.col_tags, self.row_title, self.col_title)

    def inside(self):
        return [self.cells[r][c] for r, n in enumerate(self.lengths) for c in range(min(n, self.cols))]

    def outside(self):
        return [self.cells[r][c] for r, n in enumerate(self.lengths) for c in range(n, self.cols)]

    def edge(self, color=CONTRACT_C, sw=5):
        """The stepped line between the squares a list has and the ones past its end:
        ``index < length``, drawn from the top row down."""
        half = self.pitch / 2
        pts = []
        for r, n in enumerate(self.lengths):
            a = self.cells[r][n - 1].get_center()
            x, y = a[0] + half, a[1]
            pts += [[x, y + half, 0], [x, y - half, 0]]
        v = VMobject().set_points_as_corners([np.array(p) for p in pts])
        return v.set_stroke(color, sw).set_fill(opacity=0).set_z_index(5)  # in front of a cursor that reaches it

    def cursor(self, r, c, color=INK):
        """The square being asked for: a ring just inside its border, so that it touches
        neither its neighbours nor the edge, which runs in the gutter."""
        s = Square(side_length=self.cell - 0.035).set_stroke(color, 3.5).set_fill(opacity=0)
        return s.move_to(self.cells[r][c]).set_z_index(4)


class Checker(VGroup):
    """The proof checker: it reads a proof and its lamp says accepted or refused."""

    def __init__(self, name="AnTT", sub="proof checker", w=2.9, h=1.0):
        super().__init__()
        self.box = RoundedRectangle(width=w, height=h, corner_radius=0.16, stroke_color=MUTED, stroke_width=2,
                                    fill_color=PANEL, fill_opacity=1.0)
        self.shadow = soft_shadow(self.box, radius=0.16)
        self.title = line_txt(name, fs=25, color=INK, weight="BOLD")
        self.sub = line_txt(sub, fs=17, color=MUTED)
        text = VGroup(self.title, self.sub).arrange(DOWN, buff=0.0, aligned_edge=LEFT)
        text.move_to(self.box).align_to(self.box, LEFT).shift(RIGHT * 0.3)
        self.lamp = Circle(radius=0.15, stroke_color=MUTED, stroke_width=2.5, fill_color=mix(PANEL, MUTED, 0.22), fill_opacity=1.0)
        self.lamp.move_to(self.box).align_to(self.box, RIGHT).shift(LEFT * 0.34)
        self.add(self.shadow, self.box, self.title, self.sub, self.lamp)

    def lit(self, color):
        """The lamp, lit: a copy to fade in over the lamp (a nested part is never recoloured)."""
        return self.lamp.copy().set_fill(color, 1.0).set_stroke(color, 2.5).set_z_index(self.lamp.z_index + 1)

    def mark(self, ok):
        """The verdict on the lit lamp: a tick or a cross, in cream."""
        m = make_tick(MARK_C, sw=6, scale=0.52) if ok else make_cross(MARK_C, sw=6, scale=0.5)
        return m.move_to(self.lamp).set_z_index(self.lamp.z_index + 2)


class SpeedBars(VGroup):
    """Speeds as multiples of a baseline: one bar per row, growing from the left;
    a dashed line marks 1 (the library everything is compared with)."""

    def __init__(self, names, x0, y0, unit=3.3, top=2.3, bar_h=0.44, step=0.86, color=CODE_C):
        super().__init__()
        self.x0, self.unit, self.bar_h, self.hue = x0, unit, bar_h, color
        self.ys = [y0 - k * step for k in range(len(names))]
        self.a, self.b = 0.0, 0.0  # the two speeds, tweened
        self.names = VGroup(*[line_txt(n, fs=21, color=INK) for n in names])
        for t, y in zip(self.names, self.ys):
            t.move_to([x0 - 0.3, y, 0], aligned_edge=RIGHT)
        self.tracks = VGroup(*[
            Rectangle(width=unit * top, height=bar_h, stroke_width=0, fill_color=mix(BG, MUTED, 0.14), fill_opacity=1.0)
            .move_to([x0 + unit * top / 2, y, 0]) for y in self.ys])
        self.bars = VGroup(*[Rectangle(width=0.02, height=bar_h, stroke_width=0, fill_color=color, fill_opacity=1.0)
                             for _ in self.ys])
        lo, hi = self.ys[-1] - bar_h / 2 - 0.2, self.ys[0] + bar_h / 2 + 0.2
        self.base = DashedLine([x0 + unit, lo, 0], [x0 + unit, hi, 0], dash_length=0.09).set_stroke(INK, 2.5)
        self.base.set_z_index(3)
        self.ticks = VGroup()
        for v in (0, 0.5, 1, 1.5, 2):
            x = x0 + unit * v
            self.ticks.add(Line([x, lo, 0], [x, lo - 0.08, 0]).set_stroke(MUTED, 2))
            self.ticks.add(line_txt(f"{v:g}×", fs=16, color=MUTED).move_to([x, lo - 0.3, 0]))
        self.add(self.tracks, self.bars, self.ticks, self.names, self.base)
        self.refresh()
        alive(self)

    def refresh(self):
        for bar, y, v in zip(self.bars, self.ys, (self.a, self.b)):
            w = max(0.02, self.unit * v)
            bar.become(Rectangle(width=w, height=self.bar_h, stroke_width=0, fill_color=self.hue,
                                 fill_opacity=1.0 if v > 1e-3 else 0.0).move_to([self.x0 + w / 2, y, 0]))
        return self

    def value(self, k, v, fs=22):
        """The value of bar ``k``, written inside the end of its bar, in the cream of the
        cards: every value stands on its own bar, on its own side of the dashed line."""
        label = line_txt(f"{v:.2f}×", fs=fs, color=PANEL, weight="BOLD")
        end, line_x = self.x0 + self.unit * v, self.x0 + self.unit
        right = end - 0.16
        if right - 0.16 < line_x < end:  # the dashed line runs between the value and the bar's end: give it room
            right = line_x - 0.16
        label.move_to([right, self.ys[k], 0], aligned_edge=RIGHT)
        assert label.get_left()[0] > self.x0 + 0.1, "the bar is too short for its value"
        assert not (label.get_left()[0] - 0.1 < line_x < label.get_right()[0] + 0.1), "the value stands on the dashed line"
        return label.set_z_index(2)


class Waffle(VGroup):
    """``n`` small squares in rows of ``cols``, read like a page. A square is blank until
    it is ``paint``ed; every fill is a flat colour."""

    def __init__(self, n, cols, cell=0.22, gap=0.05):
        super().__init__()
        self.cols, self.pitch = cols, cell + gap
        for i in range(n):
            s = Square(side_length=cell, stroke_width=0, fill_color=mix(BG, MUTED, 0.28), fill_opacity=1.0)
            s.move_to([(i % cols) * self.pitch, -(i // cols) * self.pitch, 0])
            self.add(s)

    # Parts of the block are never animated as groups of their own: a new group of squares
    # that are already on stage would be re-added to the scene and split this one.
    def paint(self, i0, i1, color, run_time):
        """Squares ``i0`` to ``i1 - 1`` take ``color``, one after the other."""
        cells = self.submobjects[i0:i1]

        def step(_, a):
            k = a * len(cells)
            for j, c in enumerate(cells):
                if j < k:
                    c.set_fill(color, 1.0)

        return UpdateFromAlphaFunc(self, step, run_time=run_time, rate_func=linear)

    def scan(self, i0, i1, run_time, period=2.6, reach=9.0, k=0.45):
        """A darker front runs through squares ``i0`` to ``i1 - 1`` in reading order, again
        and again: they are being read. Each square ends in its own colour."""
        cells, was = self.submobjects[i0:i1], []
        n = max(1, round(run_time / period))

        def step(_, a):
            if not was:
                was.extend(c.get_fill_color() for c in cells)
            front = ((a * n) % 1.0) * (len(cells) + 2 * reach) - reach
            for j, (c, base) in enumerate(zip(cells, was)):
                near = 0.0 if a >= 1 else max(0.0, 1.0 - abs(j - front) / reach)
                c.set_fill(mix(base, INK, k * near))

        return UpdateFromAlphaFunc(self, step, run_time=run_time, rate_func=linear)

    def dull(self, i0, i1, to, run_time):
        """Squares ``i0`` to ``i1 - 1`` keep ``to`` of their colour and give the rest to the page."""
        cells, was = self.submobjects[i0:i1], []

        def step(_, a):
            if not was:
                was.extend(c.get_fill_color() for c in cells)
            for c, base in zip(cells, was):
                c.set_fill(mix(base, mix(BG, base, to), a))

        return UpdateFromAlphaFunc(self, step, run_time=run_time)
