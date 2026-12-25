"""kit.py: the pieces of the RAG film (after ``from manimx import *``).

The film draws one thing over and over: a research paper as its paragraphs. A paragraph is
a flat tile whose width is its length in tokens; the paper is its tiles, row by row under its
headings (``Skeleton``), or the same paragraphs set as lines on a page (``Page``). The
evidence (the paragraphs people marked as holding the answer) is always clay, what a
retriever puts in the prompt is always blue, the agent is always plum, tokens are a deep
warm grey.
"""

from __future__ import annotations

import math

import numpy as np
from manimx import *  # noqa: F403

# Manim wraps a Text at the width of the frame *in pixels*: a question that stays on one line
# at 1080p breaks in the 256-pixel frames that time the cues (tools/narration/cue_times.py),
# and the layout asserts then see a taller box. Text is laid out for the film's own frame,
# whatever is rendered. (The same patch is in the Rattle, Mistral5 and SoftwareFactory kits:
# a candidate for manimx.)
import manimpango  # noqa: E402

if not getattr(manimpango.text2svg, "_film_frame", False):
    _text2svg = manimpango.text2svg

    def _text2svg_for_the_film(settings, size, line_spacing, disable_liga, file_name, start_x, start_y,
                               width, height, text, *rest, **kw):
        return _text2svg(settings, size, line_spacing, disable_liga, file_name, start_x, start_y,
                         max(width, 1920), max(height, 1080), text, *rest, **kw)

    _text2svg_for_the_film._film_frame = True
    manimpango.text2svg = _text2svg_for_the_film

EVID_C = GOLD  # the evidence: the one accent of the page (clay)
PICK_C = SKY  # what a retriever puts in the prompt, and recall
AGENT_C = "#7D2F6B"  # the agent and its model calls (plum: passes with clay and blue for colour-blind eyes)
TOK_C = mix(INK, MUTED, 0.35)  # tokens: what the model reads
TILE_C = mix(PANEL, MUTED, 0.42)  # a paragraph at rest, on a cream card
HEAD_C = mix(PANEL, INK, 0.75)  # a heading drawn as a mark (on the page view, and glued to a paragraph)
LINE_C = mix(PANEL, MUTED, 0.45)  # a line of text on the page
QUIET_C = mix(BG, MUTED, 0.4)  # an outline that must read on the page itself


def tint(color, k=0.18):
    """A flat tint of ``color`` (opacity 1): mixed from cream, never translucent."""
    return mix(PANEL, color, k)


def deep(color, k=0.4):
    """``color`` darkened with ink: a highlight on this page gets darker, not paler."""
    return mix(color, INK, k)


def lbl(s, fs=20, color=INK, **kw):
    """A label in a line box (rows of labels share a baseline)."""
    return line_txt(s, fs=fs, color=color, **kw)


def tile(w, h=0.3, color=TILE_C):
    return RoundedRectangle(width=max(w, 0.1), height=h, corner_radius=min(0.06, h / 3), stroke_width=0,
                            fill_color=color, fill_opacity=1.0)


# --------------------------------------------------------------------------------------- #
class Skeleton(VGroup):
    """A paper as its structure: one row per section (its heading on the left, its
    paragraphs as tiles on the right, each as wide as its tokens).

    ``.tiles[i]`` is paragraph ``i`` (the paper's own numbering, abstract = 0),
    ``.heads[s]`` the heading of section ``s``, ``.rows[s]`` its tiles, ``.sec_of[i]``
    the section of paragraph ``i``. Built at the origin; move it as one group."""

    def __init__(self, ex, tiles_w=5.4, head_w=2.3, row_h=0.56, tile_h=0.3, fs=20, gap=0.08, names=True,
                 leaf_only=True):
        super().__init__()
        secs = ex["sections"]
        toks = ex["tokens"]
        widest = max(sum(toks[i] for i in s["paragraphs"]) + gap / 1e9 for s in secs)
        n_most = max(len(s["paragraphs"]) for s in secs)
        self.scale_ = (tiles_w - gap * (n_most - 1)) / widest  # units per token
        self.tiles = [None] * len(toks)
        self.heads, self.rows, self.sec_of, self.row_y = [], [], {}, []
        x_tiles = head_w + 0.3
        for s_i, s in enumerate(secs):
            y = -s_i * row_h
            self.row_y.append(y)
            path = s["path"]
            name = path[-1] if leaf_only else " > ".join(path)
            indent = 0.28 * (len(path) - 1)
            h = lbl(name, fs=fs, color=INK)
            h.shift([indent - h.get_left()[0], y - h.get_center()[1], 0])
            if not names:
                h.set_opacity(0)
            self.heads.append(h)
            row = VGroup()
            x = x_tiles
            for i in s["paragraphs"]:
                t = tile(toks[i] * self.scale_, tile_h)
                t.move_to([x + t.width / 2, y, 0])
                x += t.width + gap
                self.tiles[i] = t
                self.sec_of[i] = s_i
                row.add(t)
            self.rows.append(row)
        self.add(*self.heads, *self.rows)
        self.head_w, self.x_tiles = head_w, x_tiles

    def caps(self, idx=None):
        """For every paragraph (or those in ``idx``), its heading glued on: a dark cap on the
        tile's left end, the mark of "this chunk carries its heading path"."""
        idx = range(len(self.tiles)) if idx is None else idx
        return VGroup(*[cap(self.tiles[i]) for i in idx])


def cap(t, w=0.07):
    """A heading glued onto a paragraph: a dark strip over the left end of its tile."""
    c = Rectangle(width=w, height=t.height, stroke_width=0, fill_color=HEAD_C, fill_opacity=1.0)
    return c.move_to(t.get_left() + RIGHT * w / 2).set_z_index(t.z_index + 1)

    def tile_group(self, idx):
        return VGroup(*[self.tiles[i] for i in idx])


class Page(VGroup):
    """The same paper set as a page in two columns, like a paper: each paragraph is a few
    lines of text (one line per ``per_line`` tokens, the last one shorter), a heading is a
    short dark line, sections are a little apart. ``.paras[i]`` holds the lines of
    paragraph ``i``."""

    def __init__(self, ex, w=1.3, per_line=40, lh=0.075, gap=0.045, head_gap=0.06, col_gap=0.22):
        super().__init__()
        toks = ex["tokens"]
        self.paras = [None] * len(toks)
        self.heads = VGroup()
        y = 0.0
        for s in ex["sections"]:
            hw = min(w * 0.55, 0.25 + 0.045 * len(s["path"][-1]))
            head = Rectangle(width=hw, height=lh * 0.9, stroke_width=0, fill_color=HEAD_C, fill_opacity=1)
            head.move_to([hw / 2, y, 0])
            self.heads.add(head)
            y -= lh + gap + head_gap * 0.4
            for i in s["paragraphs"]:
                n = max(1, math.ceil(toks[i] / per_line))
                last = (toks[i] - (n - 1) * per_line) / per_line
                lines = VGroup()
                for k in range(n):
                    lw = w * (max(0.18, last) if k == n - 1 else 1.0)
                    ln = Rectangle(width=lw, height=lh * 0.62, stroke_width=0, fill_color=LINE_C, fill_opacity=1)
                    ln.move_to([lw / 2, y, 0])
                    lines.add(ln)
                    y -= lh + gap * 0.35
                y -= gap * 0.9
                self.paras[i] = lines
            y -= head_gap
        self.add(self.heads, *[p for p in self.paras if p is not None])
        # the second column starts with the section that begins nearest half way down
        half = y / 2
        firsts = [(abs(h.get_center()[1] - half), k) for k, h in enumerate(self.heads)]
        _, k0 = min(firsts)
        top = self.heads[0].get_center()[1]
        lift = top - self.heads[k0].get_center()[1]
        for k, s in enumerate(ex["sections"]):
            if k >= k0:
                self.heads[k].shift([w + col_gap, lift, 0])
                for i in s["paragraphs"]:
                    self.paras[i].shift([w + col_gap, lift, 0])


# --------------------------------------------------------------------------------------- #
def hbar(value, unit, color, h=0.4):
    """A bar ``value * unit`` long, its left end at the origin."""
    r = Rectangle(width=max(value * unit, 1e-3), height=h, stroke_width=0, fill_color=color, fill_opacity=1.0)
    return r.move_to([r.width / 2, 0, 0])


def grow_bar(bar, x0, run_time=0.9):
    """A bar grows from its left end."""
    return GrowFromEdge(bar, LEFT, run_time=run_time)


def query_pill(text, fs=20, color=INK, max_w=None):
    """The question, written in a search box: a cream pill, a magnifier, the text (on two
    lines, broken at the space nearest the middle, when it would be wider than ``max_w``)."""
    t = lbl(text, fs=fs, color=color)
    if max_w is not None and t.width + 0.9 > max_w:
        words = text.split()
        cut = min(range(1, len(words)), key=lambda k: abs(len(" ".join(words[:k])) - len(text) / 2))
        t = VGroup(lbl(" ".join(words[:cut]), fs=fs, color=color), lbl(" ".join(words[cut:]), fs=fs, color=color))
        t.arrange(DOWN, aligned_edge=LEFT, buff=0.0)
    glass = VGroup(Circle(radius=0.09, stroke_color=MUTED, stroke_width=2.6),
                   Line([0.06, -0.06, 0], [0.16, -0.16, 0]).set_stroke(MUTED, 2.6))
    glass.next_to(t, LEFT, buff=0.2)
    body = VGroup(glass, t)
    h = max(0.56, body.height + 0.22)
    box = RoundedRectangle(width=body.width + 0.5, height=h, corner_radius=min(0.28, h / 2), stroke_color=QUIET_C,
                           stroke_width=1.6, fill_color=PANEL, fill_opacity=1.0).move_to(body)
    g = VGroup(soft_shadow(box, spread=0.12, drop=0.04, radius=min(0.28, h / 2)), box, body)
    g.box, g.text = box, t
    return g


def blank_query(w=1.2, h=0.34, color=AGENT_C):
    """A query the agent wrote: a small pill with a line in it (its words are not shown:
    no agent was run for this film)."""
    box = RoundedRectangle(width=w, height=h, corner_radius=h / 2, stroke_color=color, stroke_width=2,
                           fill_color=tint(color, 0.12), fill_opacity=1.0)
    line = Line(box.get_left() + RIGHT * 0.2, box.get_right() + LEFT * 0.3).set_stroke(tint(color, 0.55), 3)
    g = VGroup(box, line)
    g.box = box
    return g


class Model(VGroup):
    """A model call: a cream card with the name of the step it does."""

    def __init__(self, name, color=AGENT_C, w=None, h=0.62, fs=20):
        super().__init__()
        t = lbl(name, fs=fs, color=INK)
        width = w or t.width + 0.6
        self.box = RoundedRectangle(width=width, height=h, corner_radius=0.14, stroke_color=color, stroke_width=2.5,
                                    fill_color=PANEL, fill_opacity=1.0)
        t.move_to(self.box)
        self.shade = soft_shadow(self.box, spread=0.14, drop=0.05, radius=0.14)
        self.label = t
        self.add(self.shade, self.box, t)

    def at(self, x, y):
        """Put the box's centre (not the box and its shadow) at (x, y)."""
        return self.shift(np.array([x, y, 0]) - self.box.get_center())


def outline(mob, color=PICK_C, buff=0.05, sw=3.0, radius=0.07):
    """A ring just around ``mob`` (a tile, a row): what is in the prompt."""
    r = RoundedRectangle(width=mob.width + 2 * buff, height=mob.height + 2 * buff, corner_radius=radius,
                         stroke_color=color, stroke_width=sw, fill_opacity=0)
    return r.move_to(mob)


def pulse_fill(mobs, color, run_time, period=1.1, k=0.35):
    """The fill of ``mobs`` deepens and comes back, again and again (a wait that means
    "these"): it never swells into its neighbours."""
    mobs = list(mobs)
    base = [m.get_fill_color() for m in mobs]
    n = max(1, round(run_time / period))

    def step(_, a):
        v = 0.5 - 0.5 * math.cos(2 * math.pi * n * a)
        for m, c in zip(mobs, base):
            m.set_fill(interpolate_color(ManimColor(c), ManimColor(deep(color, k)), v), opacity=1.0)

    return UpdateFromAlphaFunc(VGroup(*mobs), step, run_time=run_time, rate_func=linear)


def sweep_band(mob, run_time, color=PICK_C, width=0.6, lap=1.6, peak=0.55, z=None):
    """It is being read: a wave of ``color`` runs through ``mob`` (left to right, or bottom
    to top for something tall), again and again, on the letters or strokes themselves.
    Nothing translucent is laid over the page; every part is back to its colour at the end."""
    parts = [m for m in mob.family_members_with_points()]
    if not parts:
        return Wait(run_time)
    axis = 0 if mob.width >= mob.height else 1
    lo, hi = mob.get_left()[0], mob.get_right()[0]
    if axis == 1:
        lo, hi = mob.get_bottom()[1], mob.get_top()[1]
    span = max(hi - lo, 1e-3)
    base = [(m, m.get_fill_color(), m.get_fill_opacity(), m.get_stroke_color(), m.get_stroke_width()) for m in parts]
    n = max(1, round(run_time / lap))
    target = ManimColor(color)

    def step(_, a):
        c = lo - width + (span + 2 * width) * ((a * n) % 1.0) if a < 1 else lo - 9.0
        for m, fc, fo, sc, sw in base:
            v = max(0.0, 1 - abs(m.get_center()[axis] - c) / width) * peak
            if fo > 0:
                m.set_fill(interpolate_color(ManimColor(fc), target, v), opacity=fo)
            if sw > 0:
                m.set_stroke(interpolate_color(ManimColor(sc), target, v))

    return UpdateFromAlphaFunc(VGroup(*parts), step, run_time=run_time, rate_func=linear)


def bracket(mob, color=PICK_C, buff=0.14, arm=0.14, sw=3):
    """A right-hand bracket round ``mob`` (the slots of a prompt, taken as one)."""
    x = mob.get_right()[0] + buff
    t, b = mob.get_top()[1], mob.get_bottom()[1]
    return VMobject().set_points_as_corners([[x - arm, t, 0], [x, t, 0], [x, b, 0], [x - arm, b, 0]]).set_stroke(color, sw)


def elbow(*pts, color=MUTED, sw=3, tip=True):
    """An orthogonal path through ``pts``; with an arrow tip at the end."""
    path = polyline(*pts).set_stroke(color, sw)
    if not tip:
        return path
    a, b = np.array(pts[-2], dtype=float), np.array(pts[-1], dtype=float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0], 0])
    head = Polygon(b, b - d * 0.2 + n * 0.1, b - d * 0.2 - n * 0.1, stroke_width=0, fill_color=color, fill_opacity=1)
    return VGroup(path, head)


def read_cursor(bar, run_time, lap=1.4, color=PANEL, width=4):
    """A thin cream line crossing a dark bar from left to right, again and again: the model
    reads every token of it."""
    h = bar.height
    line = Line(UP * h / 2, DOWN * h / 2).set_stroke(color, width).set_z_index(bar.z_index + 2)
    x0, x1, y = bar.get_left()[0] + 0.04, bar.get_right()[0] - 0.04, bar.get_center()[1]
    n = max(1, round(run_time / lap))

    def step(m, a):
        u = (a * n) % 1.0 if a < 1 else 1.0
        m.move_to([x0 + (x1 - x0) * u, y, 0])
        m.set_stroke(opacity=math.sin(math.pi * u))

    return UpdateFromAlphaFunc(line, step, run_time=run_time, rate_func=linear, remover=True)


def scan_rows(rows, run_time, color=INK, lap=2.4, k=0.25):
    """Row after row of tiles deepens a little and settles: the paper is read top to
    bottom, section by section. Every tile is back to its own colour at the end."""
    tiles = [(r, t, t.get_fill_color()) for r, row in enumerate(rows) for t in row]
    n_rows = max(1, len(rows))
    laps = max(1, round(run_time / lap))

    def step(_, a):
        pos = (a * laps % 1.0) * (n_rows + 1) - 0.5 if a < 1 else -9.0
        for r, t, c in tiles:
            v = max(0.0, 1 - abs(pos - r))
            t.set_fill(interpolate_color(ManimColor(c), ManimColor(mix(c, color, k)), v), opacity=1.0)

    return UpdateFromAlphaFunc(VGroup(*[t for _, t, _ in tiles]), step, run_time=run_time, rate_func=linear)


class Waffle(VGroup):
    """``n`` small squares, one per question, row by row."""

    def __init__(self, n, cols, cell=0.14, gap=0.04, color=TILE_C):
        super().__init__()
        for k in range(n):
            r, c = divmod(k, cols)
            sq = Square(side_length=cell, stroke_width=0, fill_color=color, fill_opacity=1.0)
            sq.move_to([c * (cell + gap), -r * (cell + gap), 0])
            self.add(sq)


class Plot(VGroup):
    """Axes drawn by hand (no LaTeX): x in tokens, y in recall. ``.p(tokens, recall)``."""

    def __init__(self, w=9.6, h=5.0, x_max=5000, x_step=1000, fs=18):
        super().__init__()
        self.w, self.h, self.x_max = w, h, x_max
        self.x_axis = Line([0, 0, 0], [w, 0, 0]).set_stroke(MUTED, 2.5)
        self.y_axis = Line([0, 0, 0], [0, h, 0]).set_stroke(MUTED, 2.5)
        self.x_ticks, self.x_labels = VGroup(), VGroup()
        for v in range(0, x_max + 1, x_step):
            x = v / x_max * w
            self.x_ticks.add(Line([x, 0, 0], [x, -0.1, 0]).set_stroke(MUTED, 2))
            self.x_labels.add(lbl(f"{v:,}", fs=fs, color=MUTED).move_to([x, -0.36, 0]))
        self.y_ticks, self.y_labels, self.grid = VGroup(), VGroup(), VGroup()
        for v in (0, 25, 50, 75, 100):
            y = v / 100 * h
            self.y_ticks.add(Line([0, y, 0], [-0.1, y, 0]).set_stroke(MUTED, 2))
            lab = lbl(f"{v}%", fs=fs, color=MUTED)
            self.y_labels.add(lab.move_to([-0.2 - lab.width / 2, y, 0]))
            if v:
                self.grid.add(DashedLine([0, y, 0], [w, y, 0], dash_length=0.05, dashed_ratio=0.4).set_stroke(FAINT, 1.5))
        self.x_name = lbl("tokens per question", fs=fs + 1, color=MUTED)
        self.x_name.move_to([w - self.x_name.width / 2, -0.78, 0])
        self.y_name = lbl("recall", fs=fs + 1, color=MUTED)
        self.y_name.move_to([0, h + 0.36, 0])
        self.add(self.grid, self.x_axis, self.y_axis, self.x_ticks, self.y_ticks, self.x_labels, self.y_labels,
                 self.x_name, self.y_name)
        self.origin = np.array([0.0, 0.0, 0.0])

    def p(self, tokens, recall):
        """The point of (tokens, recall); follows the plot when it moves."""
        o = self.x_axis.get_start()
        return o + np.array([tokens / self.x_max * self.w, recall * self.h, 0])

    def curve(self, pts, color, sw=4):
        return VMobject().set_points_smoothly([self.p(*q) for q in pts]).set_stroke(color, sw)

    def polyline(self, pts, color, sw=4):
        return VMobject().set_points_as_corners([self.p(*q) for q in pts]).set_stroke(color, sw)


def dot(color, r=0.09, rim=PANEL):
    """A marked value: a flat dot with a cream rim (it reads on a line and on the page)."""
    return Dot(radius=r, color=color).set_stroke(rim, width=2.6)


def doc_glyph(h=0.42, color=INK):
    """A small page with a folded corner (the whole paper, as a mark)."""
    w = h * 0.76
    f = h * 0.26
    body = Polygon([0, 0, 0], [w - f, 0, 0], [w, -f, 0], [w, -h, 0], [0, -h, 0], stroke_color=color, stroke_width=2.2,
                   fill_color=PANEL, fill_opacity=1)
    fold = VMobject().set_points_as_corners([[w - f, 0, 0], [w - f, -f, 0], [w, -f, 0]]).set_stroke(color, 2.2)
    lines = VGroup(*[Line([0.07, -f - 0.05 - k * 0.07, 0], [w - 0.07 - (0.06 if k == 2 else 0), -f - 0.05 - k * 0.07, 0])
                     .set_stroke(LINE_C, 2) for k in range(3)])
    return VGroup(body, fold, lines).move_to(ORIGIN)
