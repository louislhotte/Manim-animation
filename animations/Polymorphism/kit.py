"""kit.py: the pictures of the polymorphism film.

``ShapeGlyph``  a shape drawn to scale (one unit of its own size is ``u`` scene units),
                with the unit grid inside it that its area counts.
``Editor``      an editor window whose lines sit on a fixed grid of rows, so a line can
                be folded, inserted or left exactly where it is (scene 3). Its lines
                are scene-level mobjects, never parts of the window.
``Cursor``      the loop variable ``s``: a gold tag that points at the shape it holds.
``ClassBox``    an object or a class as Python sees it: a name, then the names it holds
                (scene 4). ``scan`` is the search passing through it.
``Probe``       the name being looked up, travelling from box to box.
``Term``        a REPL or terminal: lines added one by one.
``Words``       a C++ object as memory: one row per 8-byte word (scene 5).
``VTable``      a class's table of method addresses (scene 5).

Colours: each shape class has its own hue (circle sky, square mint, triangle amber,
hexagon lilac), gold marks what the narration is talking about, green a name that is
found, red one that is not there.
"""

from __future__ import annotations

import re

import numpy as np
from manimx import *
from manimx.text import LINE_DOWN, LINE_UP, _Strut

CIRCLE_C, SQUARE_C, TRI_C, HEX_C = SKY, MINT, AMBER, LILAC
HUE = {"Circle": CIRCLE_C, "Square": SQUARE_C, "Triangle": TRI_C, "Hexagon": HEX_C}
TYPE_HUE = {"int": NUM, "str": STR, "list": LILAC}
REF_C = "#CDD4DF"
ADV = 0.0083  # Menlo advances this many units per character per point


def hx(a):
    return f"0x{a:x}"


def mono_line(s, fs=22, color=INK, **kw):
    return line_txt(s, fs=fs, color=color, font=MONO, **kw)


SELF_C = "#E3A1A1"
CLASS_C = {"Circle": CIRCLE_C, "Square": SQUARE_C, "Triangle": TRI_C, "Hexagon": HEX_C}
PY_RULES = [  # lowest priority first: a later rule paints over an earlier one
    (r"\b\d+(\.\d+)?\b", NUM),
    (r"\bself\b", SELF_C),
    (r"\b(print|sqrt|pi)\b", FUNC),
    (r"(?<=\.)\w+(?=\()", FUNC),
    (r"(?<=def )\w+", FUNC),
    (r"\b(Shape|NotImplementedError|SimpleNamespace|Obj|object)\b", "#AAB3C5"),
    *[(rf"\b{k}\b", v) for k, v in CLASS_C.items()],
    (r"\b(class|def|return|for|in|if|elif|raise|from|import|as)\b", KW),
    (r"f?\"[^\"]*\"|'[^']*'", STR),
]
CPP_RULES = [
    (r"\b\d+\b", NUM),
    (r"^(ldr|br)\b", KW),
    (r"\bx\d+\b", NUM),
    *[(rf"\b{k}\b", v) for k, v in CLASS_C.items()],
    (r"\b(area_of|area|perimeter)\b", FUNC),
    (r"\bShape\b", "#AAB3C5"),
    (r"\b(double|return|struct|virtual)\b", KW),
    (r"//.*$", COMMENT),
]
ASM_RULES = [
    (r"\bx\d+\b", NUM),
    (r"^(ldr|br)\b", KW),
    (r"^area_of", FUNC),
    (r"\bShape\b", "#AAB3C5"),
]
RULES = {"py": PY_RULES, "cpp": CPP_RULES, "asm": ASM_RULES}


def colors_of(s, lang="py"):
    """One colour per character of ``s``: a small highlighter for the film's code."""
    out = [PLAIN] * len(s)
    for pat, c in RULES[lang]:
        for m in re.finditer(pat, s):
            for i in range(m.start(), m.end()):
                out[i] = c
    return out


def code_txt(s, fs=18, lang="py", colors=None):
    """A line of code in Menlo, coloured per character, in a box as tall as its line
    (like ``line_txt``: lines placed by their boxes share a baseline). ``.body[i]`` is
    character ``i`` of ``s`` (spaces included)."""
    cols = colors or colors_of(s, lang)
    t = txt("H" + s, fs=fs, color=PLAIN, font=MONO, disable_ligatures=True)
    h = t.submobjects[0]
    assert len(t.submobjects) == len(s) + 1, (s, len(t.submobjects))
    for i, c in enumerate(cols):
        t.submobjects[i + 1].set_color(c)
    cap, base = h.height, h.get_bottom()[1]
    t.remove(h)
    x = t.get_left()[0] if t.submobjects else h.get_left()[0]
    g = VGroup(t, _Strut([x, base - LINE_DOWN * cap, 0], [x, base + LINE_UP * cap, 0]))
    g.body, g.src = t, s
    return g


def chars(line, a, b):
    """Characters ``a`` to ``b`` of a ``code_txt`` line, as copies (scene-level pieces)."""
    return VGroup(*[line.body[i].copy() for i in range(a, b)])


# --------------------------------------------------------------------------------- #
# shapes, drawn to scale
# --------------------------------------------------------------------------------- #
def outline_pts(kind, dims):
    """The shape's outline in its own units, its bounding box's lower-left at (0, 0)."""
    if kind == "Circle":
        r = dims["r"]
        a = np.linspace(0, 2 * np.pi, 160, endpoint=False)
        return np.c_[r + r * np.cos(a), r + r * np.sin(a)]
    if kind == "Square":
        s = dims["side"]
        return np.array([[0, 0], [s, 0], [s, s], [0, s]], float)
    if kind == "Triangle":
        b, h = dims["b"], dims["h"]
        return np.array([[0, 0], [b, 0], [0, h]], float)
    if kind == "Hexagon":
        s = dims["side"]
        a = np.radians(np.arange(6) * 60)
        return np.c_[s + s * np.cos(a), s * np.sqrt(3) / 2 + s * np.sin(a)]
    raise ValueError(kind)


def _chord(poly, axis, c):
    """Where the line ``x = c`` (axis 0) or ``y = c`` (axis 1) crosses a convex polygon:
    its two ends along the other axis, or ``None``."""
    hits = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        if (p[axis] - c) * (q[axis] - c) <= 0 and p[axis] != q[axis]:
            t = (c - p[axis]) / (q[axis] - p[axis])
            hits.append(p[1 - axis] + t * (q[1 - axis] - p[1 - axis]))
    if len(hits) < 2:
        return None
    lo, hi = min(hits), max(hits)
    return (lo, hi) if hi - lo > 1e-6 else None


class ShapeGlyph(VGroup):
    """A shape at ``u`` scene units per unit. ``bottom`` and ``cx`` place it: its
    bounding box's bottom edge and centre. ``fill()`` tints it and draws the unit grid
    inside (its area, in unit squares)."""

    def __init__(self, kind, dims, u, cx, bottom, hue=None):
        super().__init__()
        self.kind, self.hue = kind, hue or HUE[kind]
        pts = outline_pts(kind, dims)
        w, h = pts[:, 0].max(), pts[:, 1].max()
        org = np.array([cx - w * u / 2, bottom])
        self.poly = pts
        world = [np.array([org[0] + x * u, org[1] + y * u, 0]) for x, y in pts]
        self.body = Polygon(*world).set_stroke(self.hue, 4).set_fill(self.hue, 0.08)
        self.body.set_z_index(2)
        grid = VGroup()
        for axis, top in ((0, w), (1, h)):
            k = 1
            while k < top - 1e-9:
                seg = _chord(pts, axis, k)
                if seg:
                    a, b = seg
                    if axis == 0:
                        p, q = (org[0] + k * u, org[1] + a * u), (org[0] + k * u, org[1] + b * u)
                    else:
                        p, q = (org[0] + a * u, org[1] + k * u), (org[0] + b * u, org[1] + k * u)
                    grid.add(Line([*p, 0], [*q, 0]).set_stroke(self.hue, 1.6, opacity=0.55))
                k += 1
        grid.set_z_index(1)
        for ln in grid:
            ln.set_stroke(opacity=0)
        self.grid = grid
        self.add(self.body, grid)
        self._outline = self.body.copy()

    FILL0, FILL1, GRID1 = 0.08, 0.34, 0.55

    def draw(self, rt=0.9):
        """The outline is drawn, then filled lightly (one animation of the glyph)."""
        full = self._outline

        def upd(m, a):
            k = min(1.0, a / 0.75)
            self.body.pointwise_become_partial(full, 0, max(k, 1e-3))
            self.body.set_fill(self.hue, self.FILL0 * max(0.0, (a - 0.6) / 0.4))
            self.body.set_stroke(opacity=1)

        return UpdateFromAlphaFunc(self, upd, run_time=rt)

    def fill(self, rt=0.7):
        """Its area: the tint deepens and the unit grid is drawn inside."""

        def upd(m, a):
            self.body.set_fill(self.hue, self.FILL0 + (self.FILL1 - self.FILL0) * a)
            for ln in self.grid:
                ln.set_stroke(opacity=self.GRID1 * a)

        return UpdateFromAlphaFunc(self, upd, run_time=rt)

    def set_filled(self):
        self.body.set_fill(self.hue, self.FILL1)
        for ln in self.grid:
            ln.set_stroke(opacity=self.GRID1)
        return self


# --------------------------------------------------------------------------------- #
# an editor with a grid of rows
# --------------------------------------------------------------------------------- #
class Editor(VGroup):
    """An editor window: chrome only (body, title bar, three dots, title). Lines are
    built by ``line(text, row, indent)`` and added to the scene on their own; row ``i``
    sits at ``row_y(i)``. Every line shares one baseline grid (``line_txt``)."""

    def __init__(self, x0, top, w, rows, title, fs=17, pitch=None, lang="py", indent=0.44):
        super().__init__()
        self.x0, self.top, self.w, self.fs, self.lang = x0, top, w, fs, lang
        self.pitch = pitch or fs * 0.0215
        self.indent = indent
        h = 0.55 + 0.32 + rows * self.pitch + 0.2
        self.h = h
        self.bg = RoundedRectangle(width=w, height=h, corner_radius=0.16).set_stroke(FAINT, 2).set_fill(CODE_BG, 1)
        self.bg.move_to([x0 + w / 2, top - h / 2, 0])
        bar = RoundedRectangle(width=w, height=0.5, corner_radius=0.16).set_stroke(width=0).set_fill(CODE_BAR, 1)
        bar.move_to([x0 + w / 2, top - 0.25, 0])
        dots = VGroup(*[Dot(radius=0.045, color=c) for c in ("#FF5F57", "#FEBC2E", "#28C840")]).arrange(RIGHT, buff=0.11)
        dots.move_to([x0 + 0.42, top - 0.25, 0])
        self.title = mono_line(title, fs=15, color=MUTED).next_to(dots, RIGHT, buff=0.34).set_y(top - 0.25)
        self.add(self.bg, bar, dots, self.title)
        self.set_z_index(-2)  # the window is drawn under its highlights (-1) and its lines (0)

    def row_y(self, i):
        return self.top - 0.55 - 0.3 - i * self.pitch

    def line(self, text, row, indent=0, fs=None, lang=None):
        m = code_txt(text, fs=fs or self.fs, lang=lang or self.lang)
        m.move_to([self.x0 + 0.38 + indent * self.indent, self.row_y(row), 0], aligned_edge=LEFT)
        m.row, m.ind = row, indent
        return m

    def lines(self, spec, start=0):
        """``spec``: source lines (4 spaces = one indent); blank lines take a row."""
        out = []
        for i, s in enumerate(spec):
            if s.strip():
                out.append(self.line(s.strip(), start + i, (len(s) - len(s.lstrip(" "))) // 4))
        return out

    def bar_for(self, rows, color=GOLD, opacity=0.16, xpad=0.17):
        """A highlight over ``rows`` (a row index or a ``(first, last)`` pair)."""
        a, b = (rows, rows) if isinstance(rows, int) else rows
        y_hi = self.row_y(a) + self.pitch * 0.5
        y_lo = self.row_y(b) - self.pitch * 0.5
        r = RoundedRectangle(width=self.w - 2 * xpad, height=y_hi - y_lo, corner_radius=0.07)
        r.set_stroke(width=0).set_fill(color, opacity).move_to([self.x0 + self.w / 2, (y_hi + y_lo) / 2, 0])
        return r.set_z_index(-1)  # over the window (-2), under the code

    def strip(self, rows, color, x=None):
        """A thin bar in ``color`` down the left margin of ``rows``: "this block"."""
        a, b = rows
        y_hi, y_lo = self.row_y(a) + self.pitch * 0.42, self.row_y(b) - self.pitch * 0.42
        r = RoundedRectangle(width=0.07, height=y_hi - y_lo, corner_radius=0.035).set_stroke(width=0)
        r.set_fill(color, 0.9).move_to([(x or self.x0 + 0.2), (y_hi + y_lo) / 2, 0])
        return r


def token_box(line, sub, color=GOLD, pad=0.05, sw=2.5, op=0.12):
    """A box around the characters ``sub`` of a ``code_txt`` line."""
    i = line.src.index(sub)
    g = VGroup(*line.body[i:i + len(sub)])
    x0, x1 = g.get_left()[0] - pad, g.get_right()[0] + pad
    r = RoundedRectangle(width=x1 - x0, height=line.height * 0.8, corner_radius=0.05)
    r.set_stroke(color, sw).set_fill(color, op).move_to([(x0 + x1) / 2, line.get_y(), 0])
    return r.set_z_index(5)


# --------------------------------------------------------------------------------- #
# the loop variable
# --------------------------------------------------------------------------------- #
class Cursor(VGroup):
    """``s``: a gold tag with a pointer, on the left of the shape it holds."""

    def __init__(self):
        super().__init__()
        lab = mono_line("s", fs=24, color=BG, weight="BOLD")
        box = RoundedRectangle(width=0.46, height=0.42, corner_radius=0.1).set_stroke(GOLD, 2).set_fill(GOLD, 1)
        lab.move_to(box)
        tip = Triangle().set_stroke(width=0).set_fill(GOLD, 1).scale(0.11).rotate(-PI / 2)
        tip.next_to(box, RIGHT, buff=-0.02)
        self.add(box, lab, tip)
        self.set_z_index(8)

    def beside(self, glyph):
        """Where the tag sits for ``glyph``: just left of it, at its middle."""
        g = glyph.body
        return np.array([g.get_left()[0] - 0.42, g.get_center()[1], 0])


# --------------------------------------------------------------------------------- #
# objects and classes, as Python sees them
# --------------------------------------------------------------------------------- #
ROW_H = 0.5
HEAD = 0.62


class ClassBox(VGroup):
    """An object or a class: ``name`` (and what it is, ``kind``) in a header, then one
    row per name it holds. ``value`` rows are ``(name, value)`` pairs."""

    def __init__(self, name, kind, rows, x0, top, w, hue, icon=None, muted=()):
        super().__init__()
        self.x0, self.top, self.w, self.hue = x0, top, w, hue
        h = HEAD + len(rows) * ROW_H + 0.14
        self.h = h
        self.box = RoundedRectangle(width=w, height=h, corner_radius=0.14).set_stroke(hue, 2.5).set_fill(hue, 0.07)
        self.box.move_to([x0 + w / 2, top - h / 2, 0])
        self.name = mono_line(name, fs=23, color=hue, weight="BOLD")
        self.name.move_to([x0 + 0.24, top - HEAD / 2, 0], aligned_edge=LEFT)
        self.kind_lab = line_txt(kind, fs=17, color=MUTED)
        self.kind_lab.move_to([x0 + w - 0.2, top - HEAD / 2, 0], aligned_edge=RIGHT)
        sep = Line([x0 + 0.1, top - HEAD, 0], [x0 + w - 0.1, top - HEAD, 0]).set_stroke(hue, 1.5, opacity=0.45)
        self.add(self.box, self.name, self.kind_lab, sep)
        if icon is not None:
            icon.move_to([self.name.get_right()[0] + 0.3, top - HEAD / 2, 0])
            self.add(icon)
        self.rows = {}
        for i, r in enumerate(rows):
            y = self.row_y(i)
            if isinstance(r, tuple):
                n, v = r
                lab = VGroup(mono_line(n, fs=21, color=INK), mono_line(v, fs=21, color=NUM))
                lab[0].move_to([x0 + 0.3, y, 0], aligned_edge=LEFT)
                lab[1].move_to([x0 + w - 0.3, y, 0], aligned_edge=RIGHT)
                key = n
            else:
                c = MUTED if r in muted else INK
                lab = mono_line(r, fs=21 if r not in muted else 18, color=c)
                lab.move_to([x0 + 0.3, y, 0], aligned_edge=LEFT)
                key = r
            self.rows[key] = lab
            self.add(lab)

    def row_y(self, i):
        return self.top - HEAD - 0.07 - (i + 0.5) * ROW_H

    def row_rect(self, key, color, op=0.2):
        lab = self.rows[key]
        r = RoundedRectangle(width=self.w - 0.16, height=ROW_H - 0.06, corner_radius=0.08)
        r.set_stroke(color, 2).set_fill(color, op).move_to([self.x0 + self.w / 2, lab.get_y(), 0])
        return r.set_z_index(3)

    def left_mid(self):
        return np.array([self.x0, self.top - HEAD / 2, 0])

    def right_mid(self):
        return np.array([self.x0 + self.w, self.top - HEAD / 2, 0])


class Probe(VGroup):
    """The name being looked up: a gold tag that travels from box to box."""

    def __init__(self, name):
        super().__init__()
        t = mono_line(name, fs=20, color=BG, weight="BOLD")
        box = RoundedRectangle(width=t.width + 0.34, height=0.42, corner_radius=0.1).set_stroke(GOLD, 2)
        box.set_fill(GOLD, 1)
        t.move_to(box)
        self.add(box, t)
        self.box = box
        self.set_z_index(9)

    def turn(self, color, rt=0.4):
        """The tag changes colour (found: green), as one animation of the tag."""
        c0, c1 = ManimColor(GOLD), ManimColor(color)

        def upd(m, a):
            c = interpolate_color(c0, c1, a)
            self.box.set_fill(c, 1).set_stroke(c)

        return UpdateFromAlphaFunc(self, upd, run_time=rt)


# --------------------------------------------------------------------------------- #
# a REPL / a terminal
# --------------------------------------------------------------------------------- #
class Term(VGroup):
    """A dark window with a title. Output lines are separate mobjects (``line(i, s)``),
    added to the scene one by one."""

    def __init__(self, x0, top, w, rows, title, fs=19):
        super().__init__()
        self.x0, self.top, self.w, self.fs = x0, top, w, fs
        self.pitch = fs * 0.024
        h = 0.5 + 0.22 + rows * self.pitch + 0.16
        self.h = h
        self.bg = RoundedRectangle(width=w, height=h, corner_radius=0.16).set_stroke(FAINT, 2).set_fill(CODE_BG, 1)
        self.bg.move_to([x0 + w / 2, top - h / 2, 0])
        bar = RoundedRectangle(width=w, height=0.5, corner_radius=0.16).set_stroke(width=0).set_fill(CODE_BAR, 1)
        bar.move_to([x0 + w / 2, top - 0.25, 0])
        self.title = mono_line(title, fs=15, color=MUTED).move_to([x0 + 0.3, top - 0.25, 0], aligned_edge=LEFT)
        self.add(self.bg, bar, self.title)

    def row_y(self, i):
        return self.top - 0.5 - 0.22 - (i + 0.5) * self.pitch + 0.04

    def line(self, i, s, color=INK, fs=None):
        prompt = s.startswith(">>> ")
        m = mono_line(s, fs=fs or self.fs, color=color, t2c={">>>": MUTED} if prompt else {})
        m.move_to([self.x0 + 0.3, self.row_y(i), 0], aligned_edge=LEFT)
        return clamp_width(m, self.w - 0.5, about_edge=LEFT)


# --------------------------------------------------------------------------------- #
# C++: an object as words of memory, and its class's table
# --------------------------------------------------------------------------------- #
WROW = 0.5
VROW = 0.74  # a table row: the method, then its address under it


class Words(VGroup):
    """A C++ object: a header (its name and class, its size), then one row per 8-byte
    word, ``(field, value)``, in memory order."""

    def __init__(self, title, size, words, x0, top, w, hue, icon=None):
        super().__init__()
        self.x0, self.top, self.w, self.hue = x0, top, w, hue
        h = HEAD + len(words) * WROW + 0.14
        self.h = h
        self.box = RoundedRectangle(width=w, height=h, corner_radius=0.14).set_stroke(hue, 2.5).set_fill(hue, 0.07)
        self.box.move_to([x0 + w / 2, top - h / 2, 0])
        self.name = code_txt(title, fs=20, lang="cpp").move_to([x0 + 0.22, top - HEAD / 2, 0], aligned_edge=LEFT)
        self.size_lab = line_txt(f"{size} bytes", fs=17, color=MUTED).move_to([x0 + w - 0.2, top - HEAD / 2, 0],
                                                                              aligned_edge=RIGHT)
        sep = Line([x0 + 0.1, top - HEAD, 0], [x0 + w - 0.1, top - HEAD, 0]).set_stroke(hue, 1.5, opacity=0.45)
        self.add(self.box, self.name, self.size_lab, sep)
        if icon is not None:
            icon.move_to([self.name.get_right()[0] + 0.28, top - HEAD / 2, 0])
            self.add(icon)
        self.rows = []
        for i, (field, value) in enumerate(words):
            y = top - HEAD - 0.07 - (i + 0.5) * WROW
            f = mono_line(field, fs=19, color=MUTED).move_to([x0 + 0.26, y, 0], aligned_edge=LEFT)
            v = mono_line(value, fs=19, color=NUM if value.startswith("0x") else INK)
            v.move_to([x0 + w - 0.42, y, 0], aligned_edge=RIGHT)
            g = VGroup(f, v)
            g.y = y
            self.rows.append(g)
            self.add(g)

    def slot_pt(self, i):
        return np.array([self.x0 + self.w - 0.2, self.rows[i].y, 0])

    def row_rect(self, i, color, op=0.2):
        r = RoundedRectangle(width=self.w - 0.16, height=WROW - 0.06, corner_radius=0.08)
        r.set_stroke(color, 2).set_fill(color, op).move_to([self.x0 + self.w / 2, self.rows[i].y, 0])
        return r.set_z_index(3)


class VTable(VGroup):
    """``vtable for X`` (its name in the binary): a dim row for the two words before the
    methods (offset to top, type info), then one row per method slot: the method, and
    under it the address the slot holds."""

    def __init__(self, title, entries, x0, top, w, hue):
        super().__init__()
        self.x0, self.top, self.w, self.hue = x0, top, w, hue
        h = HEAD + WROW + len(entries) * VROW + 0.14
        self.h = h
        self.box = RoundedRectangle(width=w, height=h, corner_radius=0.14).set_stroke(hue, 2.5).set_fill(PANEL, 1)
        self.box.move_to([x0 + w / 2, top - h / 2, 0])
        self.name = mono_line(title, fs=19, color=hue, weight="BOLD").move_to([x0 + 0.22, top - HEAD / 2, 0],
                                                                             aligned_edge=LEFT)
        sep = Line([x0 + 0.1, top - HEAD, 0], [x0 + w - 0.1, top - HEAD, 0]).set_stroke(hue, 1.5, opacity=0.45)
        self.add(self.box, self.name, sep)
        y = top - HEAD - 0.07 - 0.5 * WROW
        self.head = line_txt("offset, type info", fs=16, color=MUTED).move_to([x0 + 0.3, y, 0], aligned_edge=LEFT)
        self.add(self.head)
        self.rows, self.addrs, self.meths = [], [], []
        for i, (slot, meth, addr) in enumerate(entries):
            y = top - HEAD - 0.07 - WROW - (i + 0.5) * VROW
            s = mono_line(f"[{slot}]", fs=16, color=MUTED).move_to([x0 + 0.18, y + 0.15, 0], aligned_edge=LEFT)
            m = mono_line(meth, fs=17, color=INK).move_to([x0 + 0.66, y + 0.15, 0], aligned_edge=LEFT)
            a = mono_line(addr, fs=17, color=NUM).move_to([x0 + 0.66, y - 0.17, 0], aligned_edge=LEFT)
            assert m.get_right()[0] < x0 + w - 0.12, f"{meth} must fit its table"
            g = VGroup(s, m, a)
            g.y = y
            self.rows.append(g)
            self.meths.append(m)
            self.addrs.append(a)
            self.add(g)

    def entry_pt(self, i):
        return np.array([self.x0 + self.w, self.rows[i].y, 0])

    def row_rect(self, i, color, op=0.2):
        r = RoundedRectangle(width=self.w - 0.16, height=VROW - 0.08, corner_radius=0.08)
        r.set_stroke(color, 2).set_fill(color, op).move_to([self.x0 + self.w / 2, self.rows[i].y, 0])
        return r.set_z_index(3)


# --------------------------------------------------------------------------------- #
# references
# --------------------------------------------------------------------------------- #
class Ref(VGroup):
    """A pointer: a dot where it is held, an orthogonal or straight path, an arrowhead.
    ``path`` is the list of corner points from the dot to the head."""

    def __init__(self, path, color=REF_C, sw=3.2, dot=True):
        super().__init__()
        pts = [np.array(p, float) for p in path]
        curve = VMobject().set_points_as_corners(pts).set_stroke(color, sw).set_fill(opacity=0)
        end, prev = pts[-1], pts[-2]
        u = (end - prev) / (np.linalg.norm(end - prev) or 1)
        base = end - u * 0.2
        nrm = np.array([-u[1], u[0], 0])
        tip = Polygon(end, base + nrm * 0.1, base - nrm * 0.1).set_stroke(color, 1).set_fill(color, 1)
        trimmed = VMobject().set_points_as_corners([*pts[:-1], base + u * 0.04]).set_stroke(color, sw)
        self.curve, self.tip = trimmed, tip
        self.add(trimmed, tip)
        if dot:
            self.dot = Dot(pts[0], radius=0.07, color=color)
            self.add(self.dot)
        self.set_z_index(4)

    def draw(self, rt=0.6):
        parts = [Create(self.curve, run_time=rt * 0.8, rate_func=rate_functions.ease_in_out_sine),
                 FadeIn(self.tip, scale=0.4, run_time=rt * 0.2)]
        if hasattr(self, "dot"):
            parts.insert(0, FadeIn(self.dot, scale=0.5, run_time=0.01))
        return Succession(*parts)

    def shine(self, color=GOLD, rt=0.9):
        c = self.curve.copy().set_stroke(color, 7, opacity=0.95).set_z_index(6)
        return ShowPassingFlash(c, time_width=0.6, run_time=rt)


def flash_box(m, color=GOLD, rt=1.0, buff=0.07, sw=3):
    """A gold outline lights around ``m`` and fades: "this one"."""
    r = SurroundingRectangle(m, buff=buff, corner_radius=0.07).set_stroke(color, sw).set_fill(opacity=0).set_z_index(9)
    return Succession(FadeIn(r, run_time=rt * 0.25), Wait(rt * 0.35), FadeOut(r, run_time=rt * 0.4))


class Dimmer:
    """Scale the opacity of a whole mobject family from its opacities as they are now
    (``Dimmer(m).set(0.3)``; ``anim(0.3, 1, rt)`` lights it back up)."""

    def __init__(self, mob):
        self.mob = mob
        self.base = [(m, m.get_fill_opacity(), m.get_stroke_opacity()) for m in mob.family_members_with_points()]

    def set(self, k):
        for m, f, st in self.base:
            m.set_fill(opacity=f * k, family=False)
            m.set_stroke(opacity=st * k, family=False)
        return self.mob

    def anim(self, k0, k1, rt=0.6):
        return UpdateFromAlphaFunc(self.mob, lambda _, a: self.set(k0 + (k1 - k0) * a), run_time=rt)


def icon(kind, size=0.28, hue=None):
    """A small glyph of a shape (headers, the intro emblem)."""
    c = hue or HUE[kind]
    if kind == "Circle":
        m = Circle(radius=size / 2, color=c)
    elif kind == "Square":
        m = Square(side_length=size * 0.88, color=c)
    elif kind == "Triangle":
        m = Polygon([0, 0, 0], [size, 0, 0], [0, size * 0.75, 0], color=c)
    else:
        m = RegularPolygon(6, color=c).scale(size / 2)
    return m.set_stroke(c, 3).set_fill(c, 0.25)
