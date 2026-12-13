"""kit.py: the parts of the Software Factories film.

* ``Shot``: a screenshot of the shop drawn by Cairo inside a slot (a rectangle that
  ordinary Manim animations move, scale and fade), with a second picture to cross to
  (``mix``), a window into the picture (``u0 v0 u1 v1``: zooming without a camera) and
  rounded corners. The pictures are real: ``data/factory/shots.mjs`` took them in a
  headless Chrome from the shop and the patches of the recorded runs.
* ``Browser``: a window around a shot of the whole page; ``at(x, y)`` turns the page's
  CSS pixels into frame points, so a cursor lands on the element Chrome reported.
* ``Cursor``, ``Suite`` (the forty checks as a grid), ``Backlog`` (the twenty tickets),
  ``Screen`` (one screen of the wall), ``Strips`` (what every station is doing, drawn at
  the clock's time), log cards, the trains.
"""

from __future__ import annotations

import math
from pathlib import Path

import cairo
import numpy as np
from manimx import *
from PIL import Image

HERE = Path(__file__).resolve().parent
SHOT_DIR = HERE / "data" / "shots"

# Manim hands Pango the frame's width in pixels as the width to wrap text at. A line of
# code that fits the film's 1920 pixels therefore wraps in a 480p check render, and in
# the 256-pixel frames that time the cues (tools/narration/cue_times.py), where the
# layout assertions of this film then fail. Text is laid out for the film's own frame,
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

# ---- the film's colours --------------------------------------------------------------- #
PAGE = "#F7F4EC"  # the shop's paper
CHROME = "#1B222E"  # a window's title bar
RUN_C = LILAC  # a check is running
READ_C = SKY  # the station reads code
EDIT_C = AMBER  # the station changes code
GATE_C = GOLD  # the factory's gate
MAIN_C = GOOD  # on the main branch; a check that passes
FAIL_C = BAD  # a check that fails
PAGE_W, PAGE_H = 960, 640  # the browser's viewport, in CSS pixels

# ---- pictures ---------------------------------------------------------------------------- #
_SURFACES: dict = {}
_PIXELS: list = []  # a Cairo surface does not own its pixels: they are kept alive here


def surface(name):
    """The picture ``data/shots/<name>.png`` as a Cairo surface (cached)."""
    if name not in _SURFACES:
        rgba = np.ascontiguousarray(np.array(Image.open(SHOT_DIR / f"{name}.png").convert("RGBA")))
        # Manim's frame is RGBA in memory and tells Cairo it is ARGB32: red and blue are
        # swapped for Cairo on both sides, so the bytes are handed over as they are.
        _PIXELS.append(rgba)
        _SURFACES[name] = cairo.ImageSurface.create_for_data(
            memoryview(rgba), cairo.FORMAT_ARGB32, rgba.shape[1], rgba.shape[0]
        )
    return _SURFACES[name]


def shot_size(name):
    s = surface(name)
    return s.get_width(), s.get_height()


def _rounded(ctx, x0, y0, x1, y1, radii):
    """A rectangle (frame units, y up) with its own radius at each corner: tl, tr, br, bl."""
    tl, tr, br, bl = radii
    ctx.new_path()
    ctx.move_to(x0 + bl, y0)
    ctx.line_to(x1 - br, y0)
    if br:
        ctx.arc(x1 - br, y0 + br, br, -math.pi / 2, 0)
    ctx.line_to(x1, y1 - tr)
    if tr:
        ctx.arc(x1 - tr, y1 - tr, tr, 0, math.pi / 2)
    ctx.line_to(x0 + tl, y1)
    if tl:
        ctx.arc(x0 + tl, y1 - tl, tl, math.pi / 2, math.pi)
    ctx.line_to(x0, y0 + bl)
    if bl:
        ctx.arc(x0 + bl, y0 + bl, bl, math.pi, 3 * math.pi / 2)
    ctx.close_path()


class Shot(Layer):
    """A picture drawn inside ``slot``'s bounding box, whatever is done to the slot.

    ``a`` is the picture shown, ``b`` the one it crosses to as ``mix`` goes from 0 to 1.
    ``u0, v0, u1, v1`` choose the part of the picture that fills the slot (fractions,
    v from the top). ``dim`` darkens it towards the background.
    """

    def __init__(self, slot, a, b=None, radii=(0, 0, 0, 0), z=None):
        super().__init__()
        self.slot = slot
        self.a, self.b = a, b
        self.mix = 0.0
        self.dim = 0.0
        self.u0, self.v0, self.u1, self.v1 = 0.0, 0.0, 1.0, 1.0
        self.radii = radii
        if z is not None:
            self.set_z_index(z)

    def window(self, x, y, w, h=None):
        """Show only the part of a whole-page picture at (x, y), ``w`` CSS pixels wide,
        with the slot's own proportions: returns the four numbers for a ``Tween``."""
        h = w * self.slot.height / self.slot.width if h is None else h
        return dict(u0=x / PAGE_W, v0=y / PAGE_H, u1=(x + w) / PAGE_W, v1=(y + h) / PAGE_H)

    def _draw(self, ctx, name, x0, y1, w, h, alpha):
        surf = surface(name)
        sw, sh = surf.get_width(), surf.get_height()
        cw, ch = (self.u1 - self.u0) * sw, (self.v1 - self.v0) * sh
        ctx.save()
        ctx.translate(x0, y1)
        ctx.scale(w / cw, -h / ch)  # the frame's y points up, a picture's rows go down
        ctx.translate(-self.u0 * sw, -self.v0 * sh)
        ctx.set_source_surface(surf, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_BEST)
        ctx.paint_with_alpha(alpha)
        ctx.restore()

    def paint(self, camera, pixels):
        if self.alpha <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        x0, x1 = self.slot.get_left()[0], self.slot.get_right()[0]
        y0, y1 = self.slot.get_bottom()[1], self.slot.get_top()[1]
        scale = (x1 - x0) / self.slot.base_w if getattr(self.slot, "base_w", 0) else 1.0
        ctx.save()
        _rounded(ctx, x0, y0, x1, y1, [r * scale for r in self.radii])
        ctx.clip()
        if self.mix < 0.997 or self.b is None:
            self._draw(ctx, self.a, x0, y1, x1 - x0, y1 - y0, self.alpha)
        if self.b is not None and self.mix > 0.003:
            self._draw(ctx, self.b, x0, y1, x1 - x0, y1 - y0, self.alpha * self.mix)
        if self.dim > 0.003:
            ink(ctx, BG, self.dim * self.alpha)
            ctx.paint()
        ctx.restore()


def slot_rect(width, height):
    """The rectangle a shot fills: invisible, it only says where the picture is."""
    r = Rectangle(width=width, height=height, stroke_width=0, fill_opacity=0)
    r.base_w = width
    return r


class Browser(Group):
    """A browser window showing a whole-page shot (960 x 640 CSS pixels)."""

    BAR = 0.34

    def __init__(self, name, width=8.4, url="sprout.test"):
        super().__init__()
        h = width * PAGE_H / PAGE_W
        self.back = RoundedRectangle(width=width, height=h + self.BAR, corner_radius=0.1)
        self.back.set_fill(CHROME, 1.0).set_stroke(width=0)
        self.slot = slot_rect(width, h).align_to(self.back, DOWN)
        bar_y = self.back.get_top()[1] - self.BAR / 2
        self.dots = VGroup(*[Dot(radius=0.05, color=c) for c in ("#FF5F57", "#FEBC2E", "#28C840")]).arrange(RIGHT, buff=0.1)
        self.dots.move_to([self.back.get_left()[0] + 0.36, bar_y, 0])
        self.url = mono(url, fs=16, color=MUTED).move_to([0, bar_y, 0])
        self.shot = Shot(self.slot, name, radii=(0, 0, 0.1, 0.1))
        self.rim = self.back.copy().set_fill(opacity=0).set_stroke(FAINT, 2)
        self.add(self.back, self.slot, self.dots, self.url, self.shot, self.rim)

    def at(self, x, y):
        """The frame point of the page's CSS pixel (x, y)."""
        ul = self.slot.get_corner(UL)
        return ul + RIGHT * (x / PAGE_W * self.slot.width) + DOWN * (y / PAGE_H * self.slot.height)

    def mid(self, rect):
        return self.at(rect["x"] + rect["width"] / 2, rect["y"] + rect["height"] / 2)

    def outline(self, rect, color=GOLD, pad=4, width=3.5, radius=0.08):
        """A highlight around a CSS rectangle of the page."""
        k = self.slot.width / PAGE_W
        box = RoundedRectangle(width=(rect["width"] + 2 * pad) * k, height=(rect["height"] + 2 * pad) * k,
                               corner_radius=min(radius, (rect["height"] + 2 * pad) * k / 2))
        box.set_stroke(color, width).set_fill(opacity=0).move_to(self.mid(rect))
        return box

    def swap(self, name, rt=0.12):
        """The page changes to another picture (a click repaints a page at once)."""
        def start():
            self.shot.b, self.shot.mix = name, 0.0

        def end():
            self.shot.a, self.shot.b, self.shot.mix = name, None, 0.0

        return Succession(Do(start), Tween(self.shot, run_time=rt, mix=1.0), Do(end))


class Cursor(VGroup):
    """A mouse pointer; its tip is the hot spot."""

    def __init__(self, scale=0.42):
        pts = [(0, 0), (0, -1.0), (0.26, -0.77), (0.45, -1.2), (0.61, -1.12), (0.42, -0.7), (0.76, -0.7)]
        arrow = Polygon(*[np.array([x, y, 0.0]) * scale for x, y in pts])
        arrow.set_fill("#FFFFFF", 1.0).set_stroke("#10141C", 2.5)
        super().__init__(arrow)
        self.arrow = arrow
        self.set_z_index(30)

    def tip(self):
        return self.arrow.get_vertices()[0]

    def park(self, point):
        return self.shift(np.array(point) - self.tip())

    def to(self, point, rt=0.7):
        return self.animate(run_time=rt, rate_func=smooth).shift(np.array(point) - self.tip())

    def click(self, point=None, color="#FFFFFF"):
        """A press: a ring leaves the tip. Play it alone or next to what the click causes."""
        p = self.tip() if point is None else np.array(point)
        ring = Circle(radius=0.1, color=color).set_stroke(color, 4).set_fill(color, 0.25).move_to(p)
        ring.set_z_index(29)
        return Succession(
            FadeIn(ring, run_time=0.06),
            AnimationGroup(ring.animate(rate_func=rate_functions.ease_out_cubic).scale(3.2).set_stroke(opacity=0).set_fill(opacity=0),
                           run_time=0.42),
            FadeOut(ring, run_time=0.01),
        )


# ---- the forty checks -------------------------------------------------------------------- #


class Suite(VGroup):
    """The check suite as a grid: one cell per check, in the runner's order. Green passes,
    red fails; a failing check carries the number of its ticket."""

    def __init__(self, checks, ticket_of, cell=0.46, gap=0.08, cols=10, fs=16):
        super().__init__()
        self.ids = [c[0] for c in checks]
        self.ticket_of = ticket_of
        self.cells, self.tags, self.ok = {}, {}, {}
        for k, cid in enumerate(self.ids):
            box = RoundedRectangle(width=cell, height=cell, corner_radius=0.07, stroke_width=0)
            box.move_to([(k % cols) * (cell + gap), -(k // cols) * (cell + gap), 0])
            self.cells[cid] = box
            self.add(box)
        for cid, n in ticket_of.items():
            tag = mono(f"{n:02d}", fs=fs, color=INK, weight="BOLD").move_to(self.cells[cid])
            tag.set_z_index(1)  # over its cell, whatever order the scene adds them in
            self.tags[cid] = tag
            self.add(tag)
        self.cell_size = cell
        for cid in self.ids:
            self.paint(cid, cid not in ticket_of)
        self.center()

    def paint(self, cid, ok):
        """Set a cell's state at once."""
        self.ok[cid] = ok
        self.cells[cid].set_fill(MAIN_C if ok else FAIL_C, 0.9 if not ok else 0.5)
        if cid in self.tags:
            self.tags[cid].set_fill(INK if not ok else BG, 1.0 if not ok else 0.75)
        return self

    def flip(self, cid, ok=True, rt=0.35):
        """A cell changes state, as an animation."""
        self.ok[cid] = ok
        box = self.cells[cid]
        anims = [box.animate(run_time=rt).set_fill(MAIN_C if ok else FAIL_C, 0.5 if ok else 0.9)]
        if cid in self.tags:
            anims.append(self.tags[cid].animate(run_time=rt).set_fill(BG if ok else INK, 0.75 if ok else 1.0))
        return AnimationGroup(*anims)

    def count(self):
        return sum(self.ok.values())

    def of(self, n):
        cid = next(c for c, k in self.ticket_of.items() if k == n)
        return self.cells[cid]


class Backlog(VGroup):
    """The tickets, one row each: number, title."""

    def __init__(self, tickets, fs=16, pitch=0.272, width=4.7):
        super().__init__()
        self.rows = {}
        for i, (n, t) in enumerate(sorted(tickets.items())):
            num = mono(f"#{n:02d}", fs=fs, color=FAIL_C, weight="BOLD")
            title = line_txt(t["title"], fs=fs, color=INK)
            clamp_width(title, width - 0.75, about_edge=LEFT)
            row = VGroup(num, title)
            put(num, 0.0, -i * pitch)
            put(title, 0.68, -i * pitch)
            row.num, row.title = num, title
            self.rows[n] = row
            self.add(row)
        self.center()


def ticket_card(n, title, body=None, width=4.6, color=FAIL_C, body_fs=17, foot=None):
    """A ticket as a card: its number, its title, (optionally) what the customer wrote,
    and a last row for its fields (``foot``: a mobject, kept at the card's left)."""
    num = mono(f"#{n:02d}", fs=20, color=color, weight="BOLD")
    head = txt(title, fs=22, color=INK, weight="BOLD")
    clamp_width(head, width - 1.3)
    top = VGroup(num, head).arrange(RIGHT, buff=0.22)
    parts = [top]
    if body:
        lines = VGroup(*[line_txt(s, fs=body_fs, color=MUTED) for s in body]).arrange(DOWN, aligned_edge=LEFT, buff=0.02)
        parts.append(lines)
    if foot is not None:
        parts.append(foot)
    inner = VGroup(*parts).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
    box = RoundedRectangle(width=max(width, inner.width + 0.5), height=inner.height + 0.44, corner_radius=0.12)
    box.set_fill(PANEL, 1.0).set_stroke(color, 2.5)
    inner.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.25)
    card = VGroup(box, inner)
    card.box, card.top, card.foot = box, top, foot
    card.words = parts[1] if body else None
    return card


# ---- a station's work, drawn at the clock's time ------------------------------------------ #

KIND_C = {"check": RUN_C, "read": READ_C, "edit": EDIT_C, "gate": GATE_C, "fix": EDIT_C, "main": MAIN_C,
          "think": "#2A3242", "wait": "#232A37", "fail": FAIL_C, "pass": MAIN_C}


def station_segments(st, until=None, lanes=False):
    """What a station did, as ``(t0, t1, kind)`` segments in drawing order: the time it
    was at work (thinking, or waiting for a tool), its reads, its edits, its check runs
    (each ending on a red or green cap), the gate, the wait for a train, the merge."""
    segs = []
    for turn in st.turns:
        segs.append((turn["t0"], turn["t"], "think" if turn["kind"] == "fix" else "fix"))
    for tool in st.tools:
        if tool.kind == "read":
            segs.append((tool.t0, tool.t1, "read"))
    for tool in st.tools:
        if tool.kind == "check":
            segs.append((tool.t0, tool.t1, "check"))
            segs.append((max(tool.t0, tool.t1 - 0.001), tool.t1, "pass" if tool.passed else "fail"))
        elif tool.kind == "edit":
            segs.append((tool.t0, tool.t0, "edit"))
    for t0, t1, _ in st.gates:
        segs.append((t0, t1, "gate"))
    if st.merged:
        # a change waits from the moment its gate has passed: first for the factory to commit
        # it and queue it, then for a train, which takes it to main or refuses it (it then
        # goes back to its station, and is queued again later)
        ends = sorted([st.merged["t"]] + ([st.refused["t"]] if st.refused else []))
        for q in st.queued:
            passed = max((t1 for _, t1, _ in st.gates if t1 <= q), default=q)
            segs.append((passed, next(e for e in ends if e >= q), "wait"))
        segs.append((st.merged["t"], until if until is not None else st.merged["t"], "main"))
    return segs


class Strips(Layer):
    """Rows of coloured segments on a shared time axis, drawn up to ``clock.t``.

    Each row is ``(slot, segments)``: the slot is a rectangle whose width is the axis
    (0 .. ``span`` seconds) and whose height is the row's; ordinary animations move it.
    A segment shorter than ``nib`` frame units is drawn ``nib`` wide: an edit, a
    verdict or a merge is an instant, and must still be seen."""

    def __init__(self, clock, rows, span, nib=0.035, z=3):
        super().__init__()
        self.clock, self.rows, self.span, self.nib = clock, rows, span, nib
        self.set_z_index(z)

    def paint(self, camera, pixels):
        if self.alpha <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        now = self.clock.t
        colors = getattr(self, "paint_colors", KIND_C)
        for slot, segs in self.rows:
            x0, x1 = slot.get_left()[0], slot.get_right()[0]
            y0, y1 = slot.get_bottom()[1], slot.get_top()[1]
            k = (x1 - x0) / self.span
            ctx.save()
            ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
            ctx.clip()
            for t0, t1, kind in segs:
                if now <= t0:
                    continue
                a, b = x0 + t0 * k, x0 + min(t1, now) * k
                if kind in ("edit", "pass", "fail") or b - a < self.nib:
                    a, b = (b - self.nib, b) if kind in ("pass", "fail") else (a, a + self.nib)
                ink(ctx, colors[kind], self.alpha)
                ctx.rectangle(a, y0, b - a, y1 - y0)
                ctx.fill()
            ctx.restore()


class Digits(Layer):
    """Text that changes while a play runs (a clock, a count), drawn by Cairo on a
    fixed baseline, in Menlo. Manim decides which mobjects a play repaints when the
    play starts: a ``Text`` swapped in by an updater is not among them, and the old one
    stays. A painter is asked for its picture on every frame.

    ``fn()`` gives the text; ``(x, y)`` is the left end of the baseline."""

    ADVANCE = 0.0083  # Menlo's advance per character, per point of font size

    def __init__(self, fn, x, y, fs=26, color=INK, bold=True, z=6):
        super().__init__()
        self.fn, self.at_x, self.at_y, self.fs, self.hue, self.bold = fn, x, y, fs, color, bold
        self.set_z_index(z)

    def beside(self, label, buff=0.2):
        """Put the text after a ``line_txt`` label, on its baseline."""
        self.at_x, self.at_y = label.get_right()[0] + buff, baseline_of(label)
        return self

    def right(self, text=None):
        """Where the text ends (for a given text, or the current one)."""
        return self.at_x + len(text if text is not None else self.fn()) * self.ADVANCE * self.fs

    def paint(self, camera, pixels):
        if self.alpha <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        ctx.save()
        ctx.select_font_face("Menlo", cairo.FONT_SLANT_NORMAL,
                             cairo.FONT_WEIGHT_BOLD if self.bold else cairo.FONT_WEIGHT_NORMAL)
        ctx.translate(self.at_x, self.at_y)
        ctx.scale(1, -1)  # the frame's y points up; text is drawn y down
        ctx.set_font_size(self.fs * self.ADVANCE / 0.602)
        ink(ctx, self.hue, self.alpha)
        ctx.move_to(0, 0)
        ctx.show_text(self.fn())
        ctx.restore()


def ticker():
    """A point with an updater, drawn first: with it on stage Manim repaints every
    mobject on every frame of a play, so what updaters recolour is seen when it
    happens and not at the start of the next play."""
    dot = Dot(radius=0.001, fill_opacity=0, stroke_width=0).move_to([0, 0, 0])
    dot.set_z_index(-50)
    dot.add_updater(lambda m: None)
    return dot


def clock_text(seconds):
    """47.3 -> '0:47.3'."""
    return f"{int(seconds // 60)}:{seconds % 60:04.1f}"


# ---- a screen of the wall -------------------------------------------------------------------- #

PHASE_C = {"idle": FAINT, "work": READ_C, "gate": GATE_C, "wait": GATE_C, "back": EDIT_C, "main": MAIN_C}


class Screen(Group):
    """One ticket's screen: its number and name, the part of the shop where its bug
    shows (before; after, once its station's check has passed), a strip of what its
    station is doing, and a border in the colour of where the change is."""

    TITLE = 0.3
    STRIP = 0.07

    def __init__(self, n, short, width=2.5, aspect=2.08, fs=16):
        super().__init__()
        self.n = n
        h = width / aspect
        self.slot = slot_rect(width, h)
        self.shot = Shot(self.slot, f"{n:02d}-before", f"{n:02d}-after", radii=(0, 0, 0.06, 0.06))
        self.num = mono(f"#{n:02d}", fs=fs, color=MUTED, weight="BOLD")
        self.name = line_txt(short, fs=fs, color=INK)
        bar_y = self.slot.get_top()[1] + self.TITLE / 2
        put(self.num, self.slot.get_left()[0] + 0.06, bar_y)
        put(self.name, self.num.get_right()[0] + 0.14, bar_y)
        self.led = Dot(radius=0.055, color=FAINT).move_to([self.slot.get_right()[0] - 0.12, bar_y, 0])
        self.back = RoundedRectangle(width=width, height=h + self.TITLE, corner_radius=0.06)
        self.back.set_fill(PANEL, 1.0).set_stroke(width=0)
        self.back.move_to([0, (self.slot.get_bottom()[1] + self.slot.get_top()[1] + self.TITLE) / 2, 0])
        self.rim = self.back.copy().set_fill(opacity=0).set_stroke(FAINT, 2.5)
        self.track = Rectangle(width=width, height=self.STRIP, stroke_width=0, fill_opacity=0)
        self.track.move_to(self.slot.get_bottom() + UP * self.STRIP / 2)
        self.track.base_w = width
        self.phase = "idle"
        self.add(self.back, self.slot, self.shot, self.num, self.name, self.led, self.track, self.rim)

    def tint(self, phase):
        """Recolour at once (called by the wall's updater when the phase changes)."""
        if phase == self.phase:
            return
        self.phase = phase
        c = PHASE_C[phase]
        self.rim.set_stroke(c, 2.5 if phase in ("idle",) else 3.5)
        self.led.set_fill(c, 1.0).set_stroke(c)
        self.num.set_fill(c if phase != "idle" else MUTED)


def phase_at(st, t):
    """Where a ticket is at time ``t`` of its run."""
    if st.merged and t >= st.merged["t"]:
        return "main"
    if st.conflict and st.conflict["t"] <= t and (not st.resolved or t < st.resolved["t"]):
        return "back"
    if st.gates and t >= st.gates[0][0]:
        return "gate" if any(t0 <= t < t1 for t0, t1, _ in st.gates) else "wait"  # both gold
    if t >= st.dispatch:
        return "work"
    return "idle"


# ---- log cards, quotations -------------------------------------------------------------------- #


def log_card(when, rows, color, width, pad=0.1, gutter=0.95):
    """One step of a station's log: when, a stripe in the step's colour, its lines."""
    body = VGroup(*rows).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
    h = body.height + 2 * pad
    box = RoundedRectangle(width=width, height=h, corner_radius=0.09).set_fill(PANEL, 1.0).set_stroke(FAINT, 1.5)
    stripe = Rectangle(width=0.07, height=h - 0.14, stroke_width=0, fill_color=color, fill_opacity=1.0)
    stripe.move_to(box.get_left() + RIGHT * 0.1)
    stamp = mono(when, fs=16, color=MUTED)
    put(stamp, box.get_left()[0] + 0.26, box.get_center()[1])
    body.move_to(box).align_to(box, LEFT).shift(RIGHT * gutter)
    card = VGroup(box, stripe, stamp, body)
    card.box, card.body, card.rows = box, body, rows
    return card


def quote_card(lines, who, color, width, fs=19, pad=0.4):
    """Somebody's own words, with their name."""
    text = VGroup(*[line_txt(s, fs=fs, color=INK) for s in lines]).arrange(DOWN, aligned_edge=LEFT, buff=0.03)
    name = line_txt(who, fs=16, color=color)
    inner = VGroup(text, name).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
    box = RoundedRectangle(width=width, height=inner.height + pad, corner_radius=0.1).set_fill(PANEL, 1.0).set_stroke(color, 2)
    bar = Rectangle(width=0.07, height=inner.height + pad - 0.3, stroke_width=0, fill_color=color, fill_opacity=1)
    bar.move_to(box.get_left() + RIGHT * 0.16)
    inner.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.36)
    card = VGroup(box, bar, inner)
    card.box = box
    return card


def legend(items, fs=16, buff=0.42):
    """A row of colour keys: ``[(label, colour), ...]``."""
    row = VGroup()
    for label, c in items:
        sw = RoundedRectangle(width=0.26, height=0.16, corner_radius=0.04).set_fill(c, 1.0).set_stroke(width=0)
        t = line_txt(label, fs=fs, color=MUTED)
        row.add(VGroup(sw, t).arrange(RIGHT, buff=0.1))
    return row.arrange(RIGHT, buff=buff)
