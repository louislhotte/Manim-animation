"""kit.py: the pieces of the Muse film (after ``from manimx import *``).

The film borrows the look of the Lean French Law film (Remotion, ~/docs/editorai-film):
a near-white paper with white sheets, a night that the lights go out into, Didot for the
name, Charter for the titles, one blue for Muse. The pieces:

* ``Phone``: a phone with a chat on it (its header names the app);
* ``VMWindow``: Muse's own computer, a white window with three panes (a browser, a
  terminal, files) and a clock in its title bar;
* ``key_glyph``: a real key (solid ink) and a stand-in key (a dashed outline);
* ``sunflower``: points spread evenly over a disc (the people of the last view);
* ``task_card``: the six errands of the cold open.

Colour is identity: blue is Muse and what it does, amber is Sentinel, green is a yes,
red a no. On the night the same roles take lighter inks (``N`` variants).
"""

from __future__ import annotations

import math

import numpy as np
from manimx import *  # noqa: F403

# Manim wraps a Text at the width of the frame *in pixels*: a label that stays on one line
# at 1080p breaks in the 256-pixel frames that time the cues (tools/narration/cue_times.py).
# Text is laid out for the film's own frame, whatever is rendered (as in the other kits).
import manimpango  # noqa: E402

if not getattr(manimpango.text2svg, "_film_frame", False):
    _text2svg = manimpango.text2svg

    def _text2svg_for_the_film(settings, size, line_spacing, disable_liga, file_name, start_x, start_y,
                               width, height, text, *rest, **kw):
        return _text2svg(settings, size, line_spacing, disable_liga, file_name, start_x, start_y,
                         max(width, 1920), max(height, 1080), text, *rest, **kw)

    _text2svg_for_the_film._film_frame = True
    manimpango.text2svg = _text2svg_for_the_film

# ---- colour: the Lean French Law paper and night ----------------------------------- #
PAPER = "#F7F7F4"  # the page
SHEET = "#FFFFFF"  # a card on it
P_INK = "#1D232B"
P_MUTED = "#5D6670"
P_FAINT = "#98A1A9"
P_RULE = "#D9DCD6"
P_PANEL = "#EEF0EC"
NIGHT = "#0B0E12"
N_INK = "#F3F5F7"
N_MUTED = "#9AA4AF"
N_FAINT = "#3A424C"

MUSE_C = "#1A5FD6"  # Muse: the one blue
MUSE_N = "#6AA5FF"  # Muse on the night
GUARD_C = "#B35C00"  # Sentinel
GUARD_N = "#F0A43A"
OK_C = "#0E7C66"  # a yes
NO_C = "#B42318"  # a no
OPENAI_N = "#C9CFD6"  # the other models' bars on the night (no brand colour)
OTHER_N = "#7D8792"

CODE_BG_C = "#14181D"
CODE_INK = "#E6E8EA"
CODE_MUTED = "#8B95A0"
CODE_BLUE = "#7CB7E0"
CODE_GREEN = "#3CCB9F"
CODE_AMBER = "#F0A43A"
CODE_VIOLET = "#A48AFB"

DISPLAY = "Didot"
SERIF = "Charter"  # Iowan Old Style is not visible to Pango; Charter is the next face of the Lean film's stack
SANS = "Helvetica Neue"

SHADE_C = "#2A3038"


def tint(color, k=0.12, base=SHEET):
    """A flat tint of ``color``: mixed from white, never translucent."""
    return mix(base, color, k)


def deep(color, k=0.35):
    return mix(color, P_INK, k)


def serif(s, fs=36, color=P_INK, **kw):
    return txt(s, fs=fs, color=color, font=SERIF, **kw)


def didot(s, fs=96, color=P_INK, **kw):
    return txt(s, fs=fs, color=color, font=DISPLAY, **kw)


def sans(s, fs=20, color=P_INK, weight="NORMAL", **kw):
    return txt(s, fs=fs, color=color, weight=weight, font=SANS, **kw)


def code(s, fs=16, color=CODE_INK, **kw):
    return mono(s, fs=fs, color=color, **kw)


def shadow(mob, spread=0.2, drop=0.08, steps=8, strength=0.16, radius=0.16):
    """A soft shadow under a white sheet on the paper."""
    g = VGroup()
    for k in range(steps, 0, -1):
        d = spread * k / steps
        g.add(
            RoundedRectangle(
                width=mob.width + 2 * d, height=mob.height + 2 * d, corner_radius=radius + d,
                stroke_width=0, fill_color=SHADE_C,
                fill_opacity=strength / steps * (1 - 0.6 * (k - 1) / steps),
            ).move_to(mob.get_center() + DOWN * drop)
        )
    return g


def sheet(w, h, radius=0.16, fill=SHEET, edge=P_RULE, lift=True):
    """A white sheet with a hairline edge and a soft shadow; ``g.body`` is the sheet."""
    body = RoundedRectangle(width=w, height=h, corner_radius=radius, stroke_color=edge,
                            stroke_width=1.4, fill_color=fill, fill_opacity=1)
    g = VGroup(shadow(body, radius=radius), body) if lift else VGroup(body)
    g.body = body
    return g


def muse_dot(r=0.12, color=MUSE_C, rim=SHEET):
    """Muse itself: a blue disc with a white rim (it reads on any line it crosses)."""
    return VGroup(
        Circle(radius=r * 1.32, stroke_width=0, fill_color=rim, fill_opacity=1),
        Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=1),
    )


# ---- the phone --------------------------------------------------------------------- #
class Phone(VGroup):
    """A phone: an ink body, a white screen, a header that names the app (a dot for
    Muse), and a chat that fills from the top (``say``)."""

    def __init__(self, app="Muse", w=3.0, h=5.65, dot=True):
        super().__init__()
        self.w, self.h = w, h
        self.case = RoundedRectangle(width=w, height=h, corner_radius=0.38, stroke_width=0,
                                     fill_color=P_INK, fill_opacity=1)
        self.screen = RoundedRectangle(width=w - 0.16, height=h - 0.16, corner_radius=0.31,
                                       stroke_width=0, fill_color=SHEET, fill_opacity=1)
        self.notch = RoundedRectangle(width=0.62, height=0.13, corner_radius=0.065, stroke_width=0,
                                      fill_color=P_INK, fill_opacity=1).move_to(UP * (h / 2 - 0.2))
        top = h / 2 - 0.62
        self.bar = Line(LEFT * (w / 2 - 0.08), RIGHT * (w / 2 - 0.08)).set_stroke(P_RULE, 1.2).shift(UP * (top - 0.25))
        self.title = sans(app, fs=20, color=P_INK, weight="BOLD")
        parts = [self.title]
        self.avatar = None
        if dot:
            self.avatar = muse_dot(0.085)
            parts.insert(0, self.avatar)
        self.head = VGroup(*parts).arrange(RIGHT, buff=0.14).move_to(UP * top)
        self.add(shadow(self.case, radius=0.38, spread=0.24, strength=0.2), self.case, self.screen,
                 self.notch, self.bar, self.head)
        self.chat = VGroup()
        self.add(self.chat)
        self._next = top - 0.5  # y of the next bubble's top, in the phone's own frame
        self._origin = self.get_center().copy()

    def rename(self, app):
        new = sans(app, fs=19, color=P_INK, weight="BOLD").move_to(self.title, aligned_edge=LEFT)
        return new

    def bubble(self, lines, me=False, color=None, fs=17):
        """A chat bubble (``me``: the user, blue, to the right), placed under the last one."""
        ink = SHEET if me else P_INK
        body = VGroup(*[sans(s, fs=fs, color=ink) for s in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.09)
        box = RoundedRectangle(width=body.width + 0.36, height=body.height + 0.3, corner_radius=0.2,
                               stroke_width=0, fill_color=color or (MUSE_C if me else P_PANEL), fill_opacity=1)
        body.move_to(box)
        b = VGroup(box, body)
        b.box, b.body = box, body
        x = self.w / 2 - 0.2 - box.width / 2 if me else -self.w / 2 + 0.2 + box.width / 2
        # placed in the phone's own frame (its case's centre), wherever the phone is now
        b.move_to(self.case.get_center() + np.array([x, self._next - box.height / 2, 0]))
        self._next -= box.height + 0.16
        return b

    def card_at(self, mob):
        """Put a card (a confirmation) under the last bubble, on the left."""
        mob.move_to(self.case.get_center() + np.array([-self.w / 2 + 0.2 + mob.width / 2,
                                                       self._next - mob.height / 2, 0]))
        self._next -= mob.height + 0.16
        return mob


def chat_card(lines, accent=OK_C, w=2.4, fs=16, tick=True):
    """A confirmation card in a chat: a coloured edge, a tick, its lines."""
    body = VGroup(*[sans(s, fs=fs, color=P_INK, weight="BOLD" if i == 0 else "NORMAL")
                    for i, s in enumerate(lines)]).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
    h = body.height + 0.34
    box = RoundedRectangle(width=w, height=h, corner_radius=0.14, stroke_color=accent, stroke_width=2,
                           fill_color=tint(accent, 0.08), fill_opacity=1)
    body.move_to(box).align_to(box, LEFT).shift(RIGHT * (0.5 if tick else 0.18))
    g = VGroup(box, body)
    if tick:
        disc = Circle(radius=0.15, stroke_width=0, fill_color=accent, fill_opacity=1)
        disc.move_to(box.get_left() + RIGHT * 0.27 + UP * (h / 2 - 0.28))
        mark = make_tick(SHEET, sw=4, scale=0.32).move_to(disc)
        g.add(disc, mark)
        g.disc, g.mark = disc, mark
    g.box, g.body = box, body
    return g


# ---- Muse's own computer --------------------------------------------------------- #
TERM_STEP = 0.265  # the terminal's line pitch
TERM_ROWS = 6  # lines it shows


class VMWindow(VGroup):
    """Muse's computer: a white window titled "Muse Secure VM", with a browser on top, a
    terminal and a file list under it. Parts: ``frame``, ``bar``, ``clock_anchor``,
    ``browser`` (``url``, ``page``), ``term``, ``files``."""

    def __init__(self, w=8.7, h=5.85):
        super().__init__()
        self.w, self.h = w, h
        self.frame = sheet(w, h, radius=0.2)
        body = self.frame.body
        bar_h = 0.46
        top = h / 2
        self.bar = VGroup()
        cut = Rectangle(width=w, height=bar_h).move_to(UP * (top - bar_h / 2))
        # the strip takes the sheet's rounded top corners
        strip = Intersection(body.copy(), cut, stroke_width=0, fill_color=P_PANEL, fill_opacity=1)
        lights = VGroup(*[Circle(radius=0.065, stroke_width=0, fill_color=c, fill_opacity=1)
                          for c in ("#D7DBD6", "#D7DBD6", "#D7DBD6")]).arrange(RIGHT, buff=0.12)
        lights.move_to(strip).align_to(strip, LEFT).shift(RIGHT * 0.24)
        name = sans("Muse Secure VM", fs=15, color=P_MUTED, weight="BOLD")
        name.move_to(strip)
        edge = Line(strip.get_corner(DL), strip.get_corner(DR)).set_stroke(P_RULE, 1.2)
        self.bar.add(strip, edge, lights, name)
        self.name = name
        self.strip = strip
        outline = body.copy().set_fill(opacity=0).set_stroke(P_RULE, 1.4)
        self.add(self.frame, self.bar, outline)
        self.outline = outline

        inner_top = top - bar_h - 0.18
        m = 0.22
        # browser: the top pane
        bw, bh = w - 2 * m, 2.72
        self.browser = VGroup()
        bframe = RoundedRectangle(width=bw, height=bh, corner_radius=0.12, stroke_color=P_RULE,
                                  stroke_width=1.2, fill_color=SHEET, fill_opacity=1)
        bframe.move_to(UP * (inner_top - bh / 2))
        urlbox = RoundedRectangle(width=bw - 0.36, height=0.36, corner_radius=0.18, stroke_width=0,
                                  fill_color=P_PANEL, fill_opacity=1)
        urlbox.move_to(bframe.get_top() + DOWN * 0.3)
        lock = VGroup(
            RoundedRectangle(width=0.13, height=0.1, corner_radius=0.02, stroke_width=0, fill_color=P_MUTED,
                             fill_opacity=1),
            Arc(radius=0.045, start_angle=0, angle=PI, stroke_color=P_MUTED, stroke_width=1.6).shift(UP * 0.06),
        ).move_to(urlbox.get_left() + RIGHT * 0.22)
        self.browser.add(bframe, urlbox, lock)
        self.browser.frame, self.browser.urlbox, self.browser.lock = bframe, urlbox, lock

        # terminal: bottom left
        th = h - bar_h - 0.18 - bh - 0.2 - m - 0.02
        tw = 5.05
        tframe = RoundedRectangle(width=tw, height=th, corner_radius=0.12, stroke_width=0, fill_color=CODE_BG_C,
                                  fill_opacity=1)
        tframe.move_to(np.array([-w / 2 + m + tw / 2, bframe.get_bottom()[1] - 0.2 - th / 2, 0]))
        tlabel = code("terminal", fs=12, color=CODE_MUTED).move_to(tframe.get_corner(UR) + np.array([-0.5, -0.17, 0]))
        self.term = VGroup(tframe, tlabel)
        self.term.frame = tframe
        # files: bottom right
        fw = w - 2 * m - tw - 0.2
        fframe = RoundedRectangle(width=fw, height=th, corner_radius=0.12, stroke_color=P_RULE, stroke_width=1.2,
                                  fill_color=SHEET, fill_opacity=1)
        fframe.move_to(np.array([w / 2 - m - fw / 2, tframe.get_center()[1], 0]))
        flabel = sans("files", fs=12, color=P_FAINT).move_to(fframe.get_corner(UR) + np.array([-0.3, -0.17, 0]))
        self.files = VGroup(fframe, flabel)
        self.files.frame = fframe
        self.panes = VGroup(self.browser, self.term, self.files)
        self.add(self.panes)
        self.file_rows = []

    # -- where things go (computed from the parts: the window moves) ------------------- #
    @property
    def clock_anchor(self):
        return self.strip.get_right() + LEFT * 0.3

    @property
    def url_anchor(self):
        return self.browser.lock.get_right() + RIGHT * 0.12

    @property
    def page_area(self):
        f = self.browser.frame
        return f.get_top()[1] - 0.6, f.get_bottom()[1] + 0.14

    # -- contents ------------------------------------------------------------------ #
    def url(self, s):
        return mono(s, fs=15, color=P_INK).move_to(self.url_anchor, aligned_edge=LEFT)

    def term_line(self, i, s, color=CODE_INK, t2c=None):
        f = self.term.frame
        indent = len(s) - len(s.lstrip(" "))
        line = code(s.lstrip(" "), fs=14, color=color, **({"t2c": t2c} if t2c else {}))
        line.move_to(f.get_corner(UL) + np.array([0.22, -0.36 - TERM_STEP * i, 0]), aligned_edge=UL)
        if indent:  # a Text is placed by its ink: leading spaces vanish, so the indent is a shift
            line.shift(RIGHT * code("m" * (indent + 1), fs=14).width * indent / (indent + 1))
        return clamp_width(line, f.width - 0.4)

    def file_row(self, i, name, color=P_INK):
        f = self.files.frame
        icon = VGroup(
            RoundedRectangle(width=0.16, height=0.2, corner_radius=0.03, stroke_color=P_FAINT, stroke_width=1.3,
                             fill_color=SHEET, fill_opacity=1),
        )
        label = mono(name, fs=13, color=color)
        row = VGroup(icon, label).arrange(RIGHT, buff=0.12)
        row.move_to(f.get_corner(UL) + np.array([0.2, -0.32 - 0.3 * i, 0]), aligned_edge=LEFT)
        row.shift(DOWN * 0)  # aligned by its left edge, its centre on the row
        row.set_y(f.get_top()[1] - 0.4 - 0.3 * i)
        return row


def field(label, w, h=0.44):
    """A form field: its label above, an empty box (``g.box``); fill with ``g.value(s)``."""
    lab = line_txt(label, fs=13, color=P_MUTED, font=SANS)  # a line box: every label on one baseline
    box = RoundedRectangle(width=w, height=h, corner_radius=0.07, stroke_color=P_RULE, stroke_width=1.4,
                           fill_color=SHEET, fill_opacity=1)
    lab.next_to(box, UP, buff=0.02).align_to(box, LEFT)
    g = VGroup(lab, box)
    g.box, g.lab = box, lab

    def value(s, color=P_INK, fs=16, font=SANS):
        t = txt(s, fs=fs, color=color, font=font)
        t.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.14)
        return t

    g.value = value
    return g


def button(label, color=MUSE_C, w=None, h=0.44, fs=15):
    t = sans(label, fs=fs, color=SHEET, weight="BOLD")
    box = RoundedRectangle(width=w or t.width + 0.5, height=h, corner_radius=0.1, stroke_width=0,
                           fill_color=color, fill_opacity=1)
    t.move_to(box)
    g = VGroup(box, t)
    g.box, g.label = box, t
    return g


# ---- keys -------------------------------------------------------------------------- #
def key_glyph(real=True, color=P_INK, s=1.0):
    """A key: a ring, a shaft and two teeth. Real: solid ink. Stand-in: a dashed outline."""
    if real:
        ring = Annulus(inner_radius=0.07 * s, outer_radius=0.15 * s, stroke_width=0, fill_color=color, fill_opacity=1)
        shaft = Rectangle(width=0.34 * s, height=0.075 * s, stroke_width=0, fill_color=color, fill_opacity=1)
        shaft.next_to(ring, RIGHT, buff=-0.02 * s)
        t1 = Rectangle(width=0.06 * s, height=0.11 * s, stroke_width=0, fill_color=color, fill_opacity=1)
        t2 = t1.copy()
        t1.move_to(shaft.get_right() + LEFT * 0.05 * s + DOWN * 0.08 * s)
        t2.move_to(shaft.get_right() + LEFT * 0.15 * s + DOWN * 0.07 * s)
        return VGroup(ring, shaft, t1, t2)
    ring = Circle(radius=0.12 * s, stroke_color=color, stroke_width=2.4)
    shaft = Line(ring.get_right(), ring.get_right() + RIGHT * 0.32 * s).set_stroke(color, 2.4)
    t1 = Line(shaft.get_end() + LEFT * 0.04 * s, shaft.get_end() + LEFT * 0.04 * s + DOWN * 0.11 * s).set_stroke(color, 2.4)
    t2 = Line(shaft.get_end() + LEFT * 0.14 * s, shaft.get_end() + LEFT * 0.14 * s + DOWN * 0.09 * s).set_stroke(color, 2.4)
    g = VGroup(DashedVMobject(ring, num_dashes=9, dashed_ratio=0.55), shaft, t1, t2)
    return g


def envelope(color=MUSE_C, w=0.5, h=0.34, fill=SHEET):
    body = Rectangle(width=w, height=h, stroke_color=color, stroke_width=2.2, fill_color=fill, fill_opacity=1)
    flap = VMobject().set_points_as_corners([body.get_corner(UL), body.get_center() + DOWN * 0.03,
                                             body.get_corner(UR)]).set_stroke(color, 2.2)
    return VGroup(body, flap)


# ---- the cold open's errands ------------------------------------------------------- #
def task_card(kind, w=4.4, h=2.75):
    """One of six errands Meta lists among Muse's work, as a white card."""
    s = sheet(w, h, radius=0.18)
    b = s.body
    g = VGroup(s)

    def at(m, dx, dy):
        m.move_to(b.get_corner(UL) + np.array([dx, -dy, 0]), aligned_edge=UL)
        return m

    if kind == "table":
        g.add(at(sans("Bistro Lucia", fs=17, color=P_MUTED), 0.35, 0.32))
        g.add(at(serif("Table for 6", fs=44), 0.32, 0.72))
        g.add(at(mono("Sat · 8:00 PM", fs=20, color=MUSE_C), 0.36, 1.62))
        g.add(at(sans("Confirmed", fs=15, color=OK_C, weight="BOLD"), 0.36, 2.1))
    elif kind == "flight":
        g.add(at(sans("Boarding pass", fs=17, color=P_MUTED), 0.35, 0.32))
        row = VGroup(serif("SFO", fs=44), Arrow(LEFT * 0.4, RIGHT * 0.4, buff=0, color=P_INK, stroke_width=3,
                                                  max_tip_length_to_length_ratio=0.25),
                     serif("JFK", fs=44)).arrange(RIGHT, buff=0.25)
        g.add(at(row, 0.35, 0.75))
        g.add(at(mono("Gate B12 · 7:05 AM", fs=18, color=MUSE_C), 0.38, 1.85))
    elif kind == "groceries":
        g.add(at(sans("Groceries", fs=17, color=P_MUTED), 0.35, 0.32))
        items = ["Basil", "Mozzarella", "Tomatoes", "Lemons"]
        rows = VGroup()
        for i, it in enumerate(items):
            boxm = RoundedRectangle(width=0.22, height=0.22, corner_radius=0.04, stroke_color=MUSE_C, stroke_width=2,
                                    fill_color=MUSE_C if i < 3 else SHEET, fill_opacity=1)
            row = VGroup(boxm, sans(it, fs=19)).arrange(RIGHT, buff=0.18)
            if i < 3:
                row.add(make_tick(SHEET, sw=3, scale=0.22).move_to(boxm))
            rows.add(row)
        rows.arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        g.add(at(rows, 0.4, 0.72))
    elif kind == "calendar":
        g.add(at(sans("This week", fs=17, color=P_MUTED), 0.35, 0.32))
        days = "MTWTFSS"
        cw = (w - 0.7) / 7
        grid = VGroup()
        for i, d in enumerate(days):
            col = VGroup(sans(d, fs=14, color=P_MUTED))
            grid.add(col.move_to(b.get_corner(UL) + np.array([0.35 + cw * (i + 0.5), -0.78, 0])))
        g.add(grid)
        for i in range(8):
            ln = Line(LEFT * (w / 2 - 0.35), RIGHT * (w / 2 - 0.35)).set_stroke(P_RULE, 1)
            ln.move_to(b.get_corner(UL) + np.array([w / 2, -1.02 - i * 0.2, 0]))
            g.add(ln)
        blocks = [(0, 0, 2, MUSE_C), (2, 3, 2, OK_C), (4, 1, 3, MUSE_C), (5, 4, 2, GUARD_C), (1, 5, 1, P_MUTED)]
        for day, row, rows, c in blocks:
            r = RoundedRectangle(width=cw - 0.08, height=0.2 * rows - 0.05, corner_radius=0.04, stroke_width=0,
                                 fill_color=tint(c, 0.75), fill_opacity=1)
            r.move_to(b.get_corner(UL) + np.array([0.35 + cw * (day + 0.5), -1.04 - 0.2 * row - 0.1 * rows, 0]))
            g.add(r)
    elif kind == "invite":
        g.add(at(sans("New message", fs=17, color=P_MUTED), 0.35, 0.32))
        g.add(at(sans("To: 5 guests", fs=18, color=P_MUTED), 0.36, 0.72))
        g.add(at(serif("Mom's birthday!", fs=36), 0.33, 1.08))
        for i, ww in enumerate((3.4, 3.0, 2.2)):
            bar = RoundedRectangle(width=ww, height=0.1, corner_radius=0.05, stroke_width=0, fill_color=P_RULE,
                                   fill_opacity=1)
            g.add(at(bar, 0.38, 1.85 + 0.24 * i))
    elif kind == "bill":
        g.add(at(sans("Internet bill", fs=17, color=P_MUTED), 0.35, 0.32))
        old = serif("$84", fs=44, color=P_FAINT)
        strike = Line(old.get_left(), old.get_right()).set_stroke(P_FAINT, 3)
        new = serif("$61", fs=56, color=OK_C)
        row = VGroup(VGroup(old, strike), Arrow(LEFT * 0.4, RIGHT * 0.4, buff=0, color=P_INK, stroke_width=3,
                                                 max_tip_length_to_length_ratio=0.25), new).arrange(RIGHT, buff=0.3)
        g.add(at(row, 0.36, 0.85))
        g.add(at(sans("Lowered", fs=15, color=OK_C, weight="BOLD"), 0.38, 2.1))
    return g


# ---- the people of the last view --------------------------------------------------- #
GOLDEN = math.pi * (3 - math.sqrt(5))


def sunflower(n, radius):
    """``n`` points spread evenly over a disc of ``radius`` (Vogel's spiral), centre first."""
    k = np.arange(n)
    r = radius * np.sqrt((k + 0.5) / n)
    a = k * GOLDEN
    return np.stack([r * np.cos(a), r * np.sin(a), np.zeros(n)], axis=1)
