"""kit.py: what the Birch and Swinnerton-Dyer film draws with.

The film is text-free by request: a scene is its title and its picture, the voice
carries the explanation. So everything here is a picture, or a formula that is one:

  * the page: one flat warm colour (``MX_THEME=warm``: peach paper, cream cards, a clay
    accent), with nothing on it but the scene; ``soft_shadow`` lifts a card off it;
  * ``M`` / ``T``: formulas and labels in STIX Two (Pango markup: no LaTeX);
  * ``Cubic`` + ``Plane``: the real points of a Weierstrass equation, on a plane that
    can zoom; ``Flow``: sliding the curve along itself (translation by a point);
  * ``Lattice``: a Mordell-Weil lattice with its true shape (canonical heights), turning
    when it has three dimensions;
  * ``ModuleGrid``, ``PageShot``: the Lean library as 14,694 cells, a page of the paper;
  * ``orb`` and its emblems: the seven Millennium problems.

Every number comes from ``facts.json`` (``bake.py``).
"""

from __future__ import annotations

import json
import math
import os
from itertools import product
from pathlib import Path

import numpy as np

os.environ.setdefault("MX_FONT", "STIX Two Text")  # read once, when manimx is imported
os.environ.setdefault("MX_THEME", "warm")  # a flat peach page (render.sh exports it too)

import cairo  # noqa: E402
from manim import MarkupText  # noqa: E402
from manimx import *  # noqa: E402
from PIL import Image  # noqa: E402

HERE = Path(__file__).resolve().parent
FACTS = json.loads((HERE / "facts.json").read_text())
CURVES = FACTS["curves"]
SERIF = "STIX Two Text"

# ---- the film's colour language --------------------------------------------- #
CREAM = PANEL  # the lightest tone: cards, the rim of a dot, a highlight passing over a line
EDGE = "#DAC2B1"  # the hairline round a card
SHADE = "#8A5A3C"  # what the shadow of the paper's page is made of (as manimx's soft_shadow)
SLATE = "#647282"
BERRY = "#A8325E"
POINT_C = GOLD  # a rational point: the clay accent of the page
RANK_C = [SLATE, SKY, MINT, LILAC]  # a curve of rank 0, 1, 2, 3: the same colour all film
RANKED = ["r0", "r1", "r2", "r3"]
SOLVED_C = INK  # a problem that is settled
CLAIM_C = GOLD  # a problem a machine claims
LEAN_C = GOOD  # checked by a machine
HALF_C = [SKY, BERRY]  # the two halves of the proof: points to zeros, zeros to points
GRID_C = mix(BG, MUTED, 0.5)  # the dots of a plane modulo p
NO_C = mix(BG, MUTED, 0.45)  # a cell that fails a test


# ``soft_shadow`` (the shadow under a card) and ``own_stroke`` (glyphs that can be written
# on a light page without a pale outline) were born here and now live in manimx.

# ---- text ----------------------------------------------------------------------- #
_WRAPPED: set = set()


def M(markup, fs=36, color=INK):
    """A formula: Pango markup (``<i>``, ``<sup>``, ``<sub>``) in STIX Two, drawn large
    and scaled down like every ``Text`` of the house. Pango's layout is about 24 units
    wide at that size and silently breaks a longer line in two: such a line is laid out
    at half the size instead, where it fits."""
    m = MarkupText(markup, font=SERIF, font_size=96, color=color)
    if m.height > 2.2 and "\n" not in markup:  # one line is at most 1.4 high: this one was broken
        if markup not in _WRAPPED:
            _WRAPPED.add(markup)
            print(f"kit.M: a long line was laid out at half size to keep it on one line: {markup[:60]}")
        m = MarkupText(markup, font=SERIF, font_size=48, color=color).scale(2)
    return own_stroke(m.scale(fs / 96))


def T(s, fs=30, color=INK, **kw):
    return own_stroke(Text(s, font_size=fs, color=color, **kw))


def frac_markup(num, den):
    """A rational number as markup: ``3`` or ``1/4``; long ones keep their ends."""
    def cut(s):
        return s if len(s) <= 9 else f"{s[:4]}…{s[-3:]}"
    num, den = str(num).replace("-", "−"), str(den)
    return cut(num) if den == "1" else f"{cut(num)}/{cut(den)}"


def point_markup(m):
    """The label of a multiple from facts.json: ``(1/4, 7/8)``."""
    return f"({frac_markup(*m['x'])}, {frac_markup(*m['y'])})"


EQ = {  # the five equations, as markup
    "hero": "<i>y</i>² = <i>x</i>³ − <i>x</i> + 1",
    "r0": "<i>y</i>² + <i>y</i> = <i>x</i>³ − <i>x</i>²",
    "r1": "<i>y</i>² + <i>y</i> = <i>x</i>³ − <i>x</i>",
    "r2": "<i>y</i>² + <i>y</i> = <i>x</i>³ + <i>x</i>² − 2<i>x</i>",
    "r3": "<i>y</i>² + <i>y</i> = <i>x</i>³ − 7<i>x</i> + 6",
}
BSD_EQ = "rank <i>E</i>(ℚ) = ord<sub><i>s</i> = 1</sub> <i>L</i>(<i>E</i>, <i>s</i>)"


def _live(m):
    """A no-op updater. ``Tween`` changes plain attributes from a throw-away host, so Manim
    would paint an attribute-driven mobject once per play, into the static background, and
    its motion would only show at the end: an updater keeps it repainted on every frame."""


# ---- the real points of a Weierstrass equation --------------------------------- #
class Cubic:
    """y² + a1 xy + a3 y = x³ + a2 x² + a4 x + a6 over the reals."""

    def __init__(self, a):
        self.a1, self.a2, self.a3, self.a4, self.a6 = a
        a1, a2, a3, a4, a6 = a
        # (2y + a1 x + a3)² = 4x³ + b2 x² + 2 b4 x + b6
        self.g = np.array([4.0, a1 * a1 + 4 * a2, 2 * (2 * a4 + a1 * a3), a3 * a3 + 4 * a6])
        roots = np.roots(self.g)
        self.roots = sorted(float(z.real) for z in roots if abs(z.imag) < 1e-9)

    def y(self, x, sign):
        x = np.asarray(x, dtype=float)
        root = np.sqrt(np.maximum(np.polyval(self.g, x), 0.0))
        return (-(self.a1 * x + self.a3) + sign * root) / 2

    def branch(self, xmax, n=420):
        """The unbounded component, from its lower end round the tip to its upper end."""
        e = self.roots[-1]
        t = np.linspace(-math.sqrt(xmax - e), math.sqrt(xmax - e), n)
        x = e + t * t
        return np.column_stack([x, self.y(x, np.sign(t))])

    def egg(self, n=220):
        """The closed component, when the cubic has three real roots."""
        if len(self.roots) < 3:
            return None
        e1, e2 = self.roots[0], self.roots[1]
        th = np.linspace(0, 2 * math.pi, n)
        x = (e1 + e2) / 2 - (e2 - e1) / 2 * np.cos(th)
        return np.column_stack([x, self.y(x, np.sign(np.sin(th)))])

    def add(self, P, Q):
        """The group law on real points (None is the point at infinity)."""
        if P is None:
            return Q
        if Q is None:
            return P
        (x1, y1), (x2, y2) = P, Q
        if abs(x1 - x2) < 1e-12:
            if abs(y1 + y2 + self.a1 * x2 + self.a3) < 1e-9:
                return None
            d = 2 * y1 + self.a1 * x1 + self.a3
            lam = (3 * x1 * x1 + 2 * self.a2 * x1 + self.a4 - self.a1 * y1) / d
            nu = (-(x1**3) + self.a4 * x1 + 2 * self.a6 - self.a3 * y1) / d
        else:
            lam = (y2 - y1) / (x2 - x1)
            nu = (y1 * x2 - y2 * x1) / (x2 - x1)
        x3 = lam * lam + self.a1 * lam - self.a2 - x1 - x2
        return (x3, -(lam + self.a1) * x3 - nu - self.a3)


class Plane:
    """Maths coordinates -> the screen, with a scale that a ``Tween`` can change
    (``Tween(plane, ux=.., uy=..)``): what is drawn on it follows through updaters."""

    def __init__(self, origin, ux, uy=None):
        self.o = np.array([origin[0], origin[1], 0.0])
        self.ux, self.uy = float(ux), float(ux if uy is None else uy)

    def p(self, x, y):
        return self.o + np.array([x * self.ux, y * self.uy, 0.0])

    def pts(self, xy):
        xy = np.asarray(xy, dtype=float)
        out = np.zeros((len(xy), 3))
        out[:, 0] = self.o[0] + xy[:, 0] * self.ux
        out[:, 1] = self.o[1] + xy[:, 1] * self.uy
        return out


def clip_path(pts, box):
    """The longest run of consecutive points inside ``box`` = (x0, x1, y0, y1)."""
    x0, x1, y0, y1 = box
    inside = (pts[:, 0] >= x0) & (pts[:, 0] <= x1) & (pts[:, 1] >= y0) & (pts[:, 1] <= y1)
    best, start = (0, 0), None
    for i, ok in enumerate([*inside, False]):
        if ok and start is None:
            start = i
        elif not ok and start is not None:
            if i - start > best[1] - best[0]:
                best = (start, i)
            start = None
    return pts[best[0] : best[1]]


def curve_mob(cubic, plane, box, color=INK, width=5.0, xmax=None):
    """The curve on ``plane``, clipped to the screen box, and following the plane."""
    def build():
        reach = (box[1] - plane.o[0]) / plane.ux if xmax is None else xmax
        g = VGroup()
        for part in (cubic.branch(max(reach, cubic.roots[-1] + 0.05)), cubic.egg()):
            if part is None:
                continue
            pts = clip_path(plane.pts(part), box) if part is not None else None
            if pts is not None and len(pts) > 2:
                g.add(VMobject(stroke_color=color, stroke_width=width).set_points_as_corners(pts))
        return g

    m = build()
    m.rebuild = lambda: m.become(build())
    return m


WINDOW = {"hero": (-1.6, 2.4), "r0": (-0.8, 1.75), "r1": (-1.4, 2.05), "r2": (-2.35, 2.25), "r3": (-3.45, 4.2)}


def thumb(name, centre, w, h, color, width=3.4):
    """A small picture of a curve: its real points over ``WINDOW[name]``, stretched to
    fill ``w x h``. Returns (the drawing, its plane)."""
    cub = Cubic(CURVES[name]["a"])
    x0, x1 = WINDOW[name]
    parts = [q[(q[:, 0] >= x0) & (q[:, 0] <= x1)] for q in (cub.branch(x1, 300), cub.egg()) if q is not None]
    ys = np.concatenate([q[:, 1] for q in parts])
    ux, uy = w / (x1 - x0), h / (ys.max() - ys.min())
    pl = Plane((centre[0] - ux * (x0 + x1) / 2, centre[1] - uy * (ys.max() + ys.min()) / 2), ux, uy)
    g = VGroup(*[VMobject(stroke_color=color, stroke_width=width).set_points_as_corners(pl.pts(q)) for q in parts])
    return g, pl


HALO_A = (0.16, 1.0)  # the fill of the two outer discs of a ``halo_dot``


def halo_dot(color=POINT_C, r=0.075):
    """A point worth looking at: a flat dot with a cream rim (it reads on any line it
    sits on) inside one soft ring of its own colour."""
    return VGroup(
        Circle(radius=r * 2.2, stroke_width=0, fill_color=color, fill_opacity=HALO_A[0]),
        Circle(radius=r * 1.36, stroke_width=0, fill_color=CREAM, fill_opacity=HALO_A[1]),
        Circle(radius=r, stroke_width=0, fill_color=color, fill_opacity=1.0),
    ).set_z_index(6)  # above the lines drawn through it later


def pulse_c(color):
    """What runs along a coloured line that is already drawn: the same hue, darker. (On a
    light page a white flash reads as a gap in the line.)"""
    return mix(color, INK, 0.6)


def packets(path, color, n=5, run_time=1.6, r=0.06, lag=0.16):
    """``n`` flat dots chasing each other along ``path`` (``manimx.stream`` without halos)."""
    return LaggedStart(*[Travel(Dot(radius=r, color=color), path, run_time=run_time * 0.55) for _ in range(n)],
                       lag_ratio=lag, run_time=run_time)


def rim_dot(point, color, r=0.075):
    """A plain dot with a cream outline: a marked value on a graph."""
    return Dot(point, radius=r, color=color).set_stroke(CREAM, width=2.6)


# ---- sliding the curve along itself --------------------------------------------- #
class Flow:
    """The real points of the hero curve as a circle: ``v`` in [0, period) is the
    integral of dx / 2y from the point at infinity, so adding points adds their v.
    ``at(v)`` gives the point back; translation by P is v -> v + v(P)."""

    def __init__(self, cubic, n=40001):
        e = cubic.roots[-1]
        f = lambda x: np.polyval(cubic.g, x) / 4  # y² = f(x) for a curve with a1 = a3 = 0
        # x = e + t²: dx / 2y = dt / sqrt(f(e + t²) / t²), smooth through the tip; t = tan(...) covers the line
        s = np.linspace(-1, 1, n)[1:-1]
        t = np.tan(s * math.pi / 2)
        with np.errstate(divide="ignore", invalid="ignore"):
            w = 1 / np.sqrt(np.where(np.abs(t) < 1e-9, np.polyval(np.polyder(cubic.g), e) / 4, f(e + t * t) / (t * t)))
        g = w * (math.pi / 2) / np.cos(s * math.pi / 2) ** 2  # the integrand in s (finite at both ends)
        ds = s[1] - s[0]
        v = np.concatenate([[0.0], np.cumsum((g[1:] + g[:-1]) / 2 * ds)]) + g[0] * ds  # trapezoids, plus the first cell
        self.period = float(v[-1] + g[-1] * ds)
        self.v, self.t, self.e, self.cubic = v, t, e, cubic

    def at(self, v):
        v = np.mod(v, self.period)
        t = np.interp(v, self.v, self.t)
        x = self.e + t * t
        return np.column_stack([x, self.cubic.y(x, np.sign(t))])

    def of(self, x, y):
        """v of a point of the curve."""
        t = math.copysign(math.sqrt(max(x - self.e, 0.0)), y if abs(y) > 1e-12 else 1.0)
        return float(np.interp(t, self.t, self.v))


# ---- a Mordell-Weil lattice, with its true shape ----------------------------------- #
class Lattice(VGroup):
    """The integer combinations of ``basis`` (rows: the generators, in coordinates where
    the canonical height is the squared length), inside a disc. With three generators
    it is drawn in space and turns: ``Tween(lat, angle=..)``."""

    def __init__(self, basis, color, unit=1.0, radius=1.4, reach=4, dot=0.05, tilt=0.42):
        super().__init__()
        B = np.zeros((len(basis), 3))
        if len(basis):
            B[:, : len(basis)] = np.array(basis, dtype=float)[:, ::-1]  # first generator along x
        self.rk, self.unit, self.tilt, self.angle, self.radius = len(basis), unit, tilt, 0.0, radius
        coefs = [c for c in product(range(-reach, reach + 1), repeat=len(basis))] if len(basis) else [()]
        keep = [c for c in coefs if np.linalg.norm(np.array(c) @ B) * unit <= radius + 1e-9] if len(basis) else [()]
        self.coefs = keep
        self.P = np.array([np.array(c) @ B if len(basis) else np.zeros(3) for c in keep]) * unit
        index = {c: i for i, c in enumerate(keep)}
        self.pairs = []
        for c in keep:
            for k in range(len(basis)):
                d = tuple(v + (1 if j == k else 0) for j, v in enumerate(c))
                if d in index:
                    self.pairs.append((index[c], index[d], k))
        self.tint, self.dot_r = color, dot
        self.edges = VGroup(*[Line(ORIGIN, RIGHT, stroke_width=1.1, color=color) for _ in self.pairs])
        self.dots = VGroup()
        for c in keep:
            first = sum(abs(v) for v in c) == 1 and sum(c) == 1  # a generator
            origin = all(v == 0 for v in c)
            d = Dot(radius=dot * (1.5 if origin or first else 1.0),
                    color=INK if origin else (mix(color, INK, 0.4) if first else color))
            self.dots.add(d)
        self.add(self.edges, self.dots)
        self.centre = np.zeros(3)
        self.norms = np.linalg.norm(self.P, axis=1) / max(radius, 1e-9)
        self.grown = 1.0  # 0: only the origin; 1: the whole disc (``Tween(lat, grown=1)``)
        self.add_updater(_live)
        self.refresh()

    def spin(self, dt, speed=0.32):
        self.angle += speed * dt
        self.refresh()

    def place(self, centre):
        self.centre = np.array(centre, dtype=float)
        self.refresh()
        return self

    def screen(self):
        if self.rk < 3:
            return self.P.copy(), np.zeros(len(self.P))
        c, s = math.cos(self.angle), math.sin(self.angle)
        ct, st = math.cos(self.tilt), math.sin(self.tilt)
        x = self.P[:, 0] * c + self.P[:, 1] * s
        y0 = -self.P[:, 0] * s + self.P[:, 1] * c  # depth before the tilt
        z = self.P[:, 2]
        out = np.column_stack([x, z * ct + y0 * st, np.zeros(len(x))])
        return out, y0 * ct - z * st  # depth: larger is further away

    def refresh(self):
        pos, depth = self.screen()
        pos = pos + self.centre
        far = np.clip((depth + self.radius) / (2 * self.radius), 0, 1) if self.rk == 3 else np.zeros(len(pos))
        shown = np.clip((self.grown * 1.12 - self.norms) / 0.12, 0, 1)  # appears as the front passes
        for d, p, f, a in zip(self.dots, pos, far, shown):
            d.move_to(p)
            d.set_fill(opacity=(1.0 - 0.8 * f) * a)
        for ln, (i, j, _) in zip(self.edges, self.pairs):
            ln.put_start_and_end_on(pos[i], pos[j])
            ln.set_stroke(opacity=(0.3 if self.rk < 3 else 0.2) * (1.0 - 0.85 * (far[i] + far[j]) / 2) * min(shown[i], shown[j]))
        return self


def torsion_ring(n, color, radius=0.62, dot=0.06):
    """A finite group of rational points: ``n`` dots round a ring (rank zero)."""
    ring = Circle(radius=radius, stroke_color=color, stroke_width=1.4, stroke_opacity=0.34)
    dots = VGroup(*[Dot(radius=dot * (1.5 if k == 0 else 1.0), color=INK if k == 0 else color)
                    .move_to(radius * np.array([math.sin(TAU * k / n), math.cos(TAU * k / n), 0])) for k in range(n)])
    return VGroup(ring, dots)


# ---- the Lean library: one cell per module ---------------------------------------- #
class ModuleGrid(Layer):
    """``cols x rows`` cells in the box of ``slot``; the first ``done`` share of them
    (in the order of a wave from the top-left corner) is lit."""

    def __init__(self, slot, cols=158, rows=93, color=LEAN_C):
        super().__init__()
        self.slot, self.cols, self.rows, self.lit_c = slot, cols, rows, rgb(color)
        self.base_hex = mix(BG, MUTED, 0.2)
        self.base = rgb(self.base_hex)
        self.done = 0.0
        self.scan = -1.0  # a bright front passing over the cells (0..1), off when negative
        rng = np.random.default_rng(3)
        c, r = np.meshgrid(np.arange(cols), np.arange(rows))
        key = c / cols + 0.75 * r / rows + rng.normal(0, 0.09, size=c.shape)
        self.rank = (np.argsort(np.argsort(key.ravel())) / key.size).reshape(rows, cols)

    def paint(self, camera, pixels):
        if self.alpha <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        x0, y1 = self.slot.get_left()[0], self.slot.get_top()[1]
        cw, ch = self.slot.width / self.cols, self.slot.height / self.rows
        lit = self.rank < self.done
        front = (np.abs(self.rank - self.scan) < 0.035) & ~lit if self.scan >= 0 else np.zeros_like(lit)
        for mask, colour, a in ((~lit & ~front, self.base, 0.95), (front, rgb(mix(self.base_hex, INK, 0.5)), 0.95),
                                (lit, self.lit_c, 0.95)):
            rr, cc = np.nonzero(mask)
            if not len(rr):
                continue
            ctx.new_path()
            for r, c in zip(rr.tolist(), cc.tolist()):
                ctx.rectangle(x0 + c * cw, y1 - (r + 1) * ch, cw * 0.78, ch * 0.78)
            ink(ctx, colour, a * self.alpha)
            ctx.fill()


# ---- a page of the paper ------------------------------------------------------------ #
_SURF: dict = {}


def _surface(path, mode="page"):
    """A picture as a Cairo surface (cached). ``mode="ink"`` turns a scan of black print
    on white into ink on nothing, so a formula cut from the paper sits on the film's page."""
    key = (path, mode)
    if key not in _SURF:
        im = Image.open(path)
        if mode == "ink":
            dark = 255 - np.array(im.convert("L")).astype(np.float32)
            a = np.clip(dark * 1.15, 0, 255) / 255.0
            r, g, b = (float(c) * 255 for c in ManimColor(INK).to_rgb())
            rgba = np.stack([r * a, g * a, b * a, 255 * a], axis=-1).astype(np.uint8)  # premultiplied
        else:
            rgba = np.array(im.convert("RGBA"))
        rgba = np.ascontiguousarray(rgba)
        # Manim's frame is RGBA in memory and tells Cairo it is ARGB32: red and blue are
        # swapped on both sides, so the bytes are handed over as they are.
        _SURF[key] = (cairo.ImageSurface.create_for_data(memoryview(rgba), cairo.FORMAT_ARGB32,
                                                         rgba.shape[1], rgba.shape[0]), rgba)
    return _SURF[key][0]


def shot_size(path):
    with Image.open(path) as im:
        return im.size


class PageShot(Layer):
    """Part of a page image, drawn in the box of ``slot``. ``u0 v0 u1 v1`` choose the
    part (fractions of the page, v from the top): a ``Tween`` on them is a zoom."""

    def __init__(self, slot, path, window=(0.0, 0.0, 1.0, 1.0), dim=0.06, mode="page", shadow=0.2):
        super().__init__()
        self.slot, self.path, self.shade, self.mode, self.shadow = slot, str(path), dim, mode, shadow
        self.u0, self.v0, self.u1, self.v1 = window

    def paint(self, camera, pixels):
        if self.alpha <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        surf = _surface(self.path, self.mode)
        sw, sh = surf.get_width(), surf.get_height()
        x0, x1 = self.slot.get_left()[0], self.slot.get_right()[0]
        y0, y1 = self.slot.get_bottom()[1], self.slot.get_top()[1]
        cw, ch = (self.u1 - self.u0) * sw, (self.v1 - self.v0) * sh
        if self.mode == "page" and self.shadow > 0:  # the sheet lies on the film's page
            for k in range(9, 0, -1):
                d = 0.2 * k / 9
                ctx.new_path()
                ctx.rectangle(x0 - d, y0 - d - 0.06, x1 - x0 + 2 * d, y1 - y0 + 2 * d)
                ink(ctx, SHADE, self.shadow / 9 * (1 - 0.6 * (k - 1) / 9) * self.alpha)
                ctx.fill()
        ctx.save()
        ctx.new_path()
        ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
        ctx.clip()
        ctx.translate(x0, y1)
        ctx.scale((x1 - x0) / cw, -(y1 - y0) / ch)
        ctx.translate(-self.u0 * sw, -self.v0 * sh)
        ctx.set_source_surface(surf, 0, 0)
        ctx.get_source().set_filter(cairo.FILTER_BEST)
        ctx.paint_with_alpha(self.alpha)
        ctx.restore()
        if self.shade > 0.003:  # a white sheet on warm paper: bring it to the cream of the cards
            ctx.new_path()
            ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
            ink(ctx, "#B08968", self.shade * self.alpha)
            ctx.fill()
        if self.mode == "page":  # and give it an edge
            ctx.new_path()
            ctx.rectangle(x0, y0, x1 - x0, y1 - y0)
            ink(ctx, EDGE, self.alpha)
            ctx.set_line_width(0.012)
            ctx.stroke()


def slot_rect(width, height):
    return Rectangle(width=width, height=height, stroke_width=0, fill_opacity=0)


# ---- the seven problems ---------------------------------------------------------------- #
def _path(pts, color, width=2.6, closed=False):
    pts = [np.array([p[0], p[1], 0.0]) for p in pts]
    if closed:
        pts.append(pts[0])
    return VMobject(stroke_color=color, stroke_width=width).set_points_as_corners(pts)


def emblem(kind, color=INK, s=1.0):
    """A small line drawing for each Millennium problem, about 0.8 wide."""
    g = VGroup()
    if kind == "poincare":  # a sphere and a loop on it
        g.add(Circle(radius=0.36, stroke_color=color, stroke_width=2.6))
        g.add(Ellipse(width=0.72, height=0.24, stroke_color=color, stroke_width=1.6).set_stroke(opacity=0.7))
        g.add(Ellipse(width=0.26, height=0.16, stroke_color=color, stroke_width=2.0).move_to([0.1, 0.17, 0]))
    elif kind == "navier":  # a vortex
        th = np.linspace(0.6, 4.2 * math.pi, 160)
        g.add(_path([(0.027 * t * math.cos(t), 0.027 * t * math.sin(t)) for t in th], color))
    elif kind == "riemann":  # zeros on the critical line
        g.add(Line([-0.36, -0.3, 0], [0.36, -0.3, 0], stroke_color=color, stroke_width=1.6).set_stroke(opacity=0.7))
        g.add(Line([0, -0.38, 0], [0, 0.4, 0], stroke_color=color, stroke_width=2.6))
        g.add(*[Dot([0, y, 0], radius=0.045, color=color) for y in (-0.12, 0.05, 0.16, 0.3)])
    elif kind == "bsd":  # the hero curve
        cub = Cubic(CURVES["hero"]["a"])
        pts = cub.branch(2.3, 120)
        g.add(_path([(0.24 * (x - 0.35), 0.105 * y) for x, y in pts], color))
        g.add(Dot([0.24 * (1 - 0.35), 0.105, 0], radius=0.05, color=color))
    elif kind == "yangmills":  # a wave over a gap
        xs = np.linspace(-0.36, 0.36, 80)
        g.add(_path([(x, 0.12 + 0.1 * math.sin(26 * x) * math.exp(-8 * x * x)) for x in xs], color))
        g.add(Line([-0.36, -0.2, 0], [0.36, -0.2, 0], stroke_color=color, stroke_width=2.6))
        g.add(DashedLine([0, -0.2, 0], [0, 0.1, 0], stroke_color=color, stroke_width=1.6, dash_length=0.05))
    elif kind == "hodge":  # a torus
        g.add(Ellipse(width=0.76, height=0.46, stroke_color=color, stroke_width=2.6))
        g.add(ArcBetweenPoints([-0.17, 0.03, 0], [0.17, 0.03, 0], angle=0.9, stroke_color=color, stroke_width=2.2))
        g.add(ArcBetweenPoints([-0.11, -0.01, 0], [0.11, -0.01, 0], angle=-0.9, stroke_color=color, stroke_width=2.2))
    elif kind == "pnp":  # a small graph
        nodes = [(-0.3, -0.22), (0.0, 0.3), (0.3, -0.22), (0.0, -0.02)]
        for i, j in ((0, 1), (1, 2), (2, 0), (0, 3), (1, 3), (2, 3)):
            g.add(Line([*nodes[i], 0], [*nodes[j], 0], stroke_color=color, stroke_width=1.8))
        g.add(*[Dot([*n, 0], radius=0.05, color=color) for n in nodes])
    return g.scale(s)


PROBLEMS = [  # left to right: the order in which they fell, then the three still standing
    ("poincare", "Poincaré"),
    ("navier", "Navier–Stokes"),
    ("riemann", "Riemann"),
    ("bsd", "Birch & Swinnerton-Dyer"),
    ("yangmills", "Yang–Mills"),
    ("hodge", "Hodge"),
    ("pnp", "P vs NP"),
]


class Orb(VGroup):
    """One of the seven problems: a cream disc with its emblem. ``lit`` fills it with
    its ``tint`` and turns the emblem cream."""

    def __init__(self, kind, radius=0.62):
        super().__init__()
        self.kind, self.radius = kind, radius
        self.halo = Circle(radius=radius * 1.2, stroke_width=0, fill_color=INK, fill_opacity=0.0)
        self.disc = Circle(radius=radius, stroke_width=0, fill_color=CREAM, fill_opacity=1.0)
        self.ring = Circle(radius=radius, stroke_color=EDGE, stroke_width=2.4)
        self.mark = emblem(kind, MUTED, s=radius / 0.62)
        self.add(self.halo, self.disc, self.ring, self.mark)
        self.lit, self.tint = 0.0, INK
        self.add_updater(_live)
        self.refresh()

    def refresh(self):
        ink_c = mix(MUTED, CREAM, self.lit)
        self.ring.set_stroke(color=mix(EDGE, self.tint, self.lit), width=2.4)
        self.mark.set_stroke(color=ink_c)
        for m in self.mark:
            if isinstance(m, Dot):
                m.set_fill(ink_c)
        self.halo.set_fill(self.tint, opacity=0.16 * self.lit)
        self.disc.set_fill(mix(CREAM, self.tint, self.lit), opacity=1.0)
        return self

    def light(self, tint, run_time=0.8):
        self.tint = tint
        return Tween(self, run_time=run_time, lit=1.0)


def shockwave(centre, color, r0=0.6, r1=3.4, run_time=1.4, width=6):
    """A ring that bursts out of a point and dies: the flash of an announcement."""
    ring = Circle(radius=r0, stroke_color=color, stroke_width=width).move_to(centre)
    ring.set_fill(opacity=0)
    return Succession(
        FadeIn(ring, run_time=0.08),
        AnimationGroup(ring.animate(rate_func=rate_functions.ease_out_cubic).scale(r1 / r0).set_stroke(opacity=0, width=1),
                       run_time=run_time),
        FadeOut(ring, run_time=0.01),
    )


# ---- charts --------------------------------------------------------------------------- #
def axes_frame(x_range, y_range, w, h, x_ticks=(), y_ticks=(), fs=25, color=MUTED):
    """Plain axes with the labels we choose: returns (axes, labels). ``x_ticks`` and
    ``y_ticks`` are (value, markup) pairs."""
    ax = Axes(x_range=[x_range[0], x_range[1], x_range[1] - x_range[0]],
              y_range=[y_range[0], y_range[1], y_range[1] - y_range[0]], x_length=w, y_length=h,
              axis_config=dict(color=color, stroke_width=2.2, include_tip=False, include_ticks=False))
    labels, ticks = VGroup(), VGroup()
    y_axis_y = ax.c2p(x_range[0], y_range[0])[1]
    for v, s in x_ticks:
        p = ax.c2p(v, y_range[0])
        ticks.add(Line(p, p + DOWN * 0.09, stroke_color=color, stroke_width=2.0))
        labels.add(M(s, fs, color).next_to([p[0], y_axis_y, 0], DOWN, buff=0.2))
    for v, s in y_ticks:
        p = ax.c2p(x_range[0], v)
        ticks.add(Line(p, p + LEFT * 0.09, stroke_color=color, stroke_width=2.0))
        labels.add(M(s, fs, color).next_to(p, LEFT, buff=0.2))
    return ax, VGroup(ticks, labels)


def trace(ax, xs, ys, color, width=4.0):
    return VMobject(stroke_color=color, stroke_width=width).set_points_as_corners([ax.c2p(x, y) for x, y in zip(xs, ys)])


# ---- points that slide along the curve together ---------------------------------------- #
class Slide(VGroup):
    """Marks on the curve at parameters ``vs`` (see ``Flow``), all translated by the same
    ``s``: ``Tween(slide, s=flow.of(1, 1))`` is translation by the point (1, 1). ``rate``
    lets them keep sliding slowly by themselves (v per second)."""

    def __init__(self, flow, plane, box, vs, make, stroke=False):
        super().__init__(*[make() for _ in vs])
        self.flow, self.plane, self.box, self.vs, self.s, self.by_stroke = flow, plane, box, np.asarray(vs, dtype=float), 0.0, stroke
        self.gain, self.rate, self.drift = 1.0, 0.0, 0.0
        self.add_updater(lambda m, dt: m.tick(dt))
        self.refresh()

    def tick(self, dt):
        if self.rate:
            self.drift += self.rate * dt
            self.refresh()

    def refresh(self):
        pts = self.plane.pts(self.flow.at(self.vs + self.s + self.drift))
        x0, x1, y0, y1 = self.box
        for d, q in zip(self, pts):
            d.move_to(q)
            edge = min(q[0] - x0, x1 - q[0], q[1] - y0, y1 - q[1])
            a = float(np.clip(edge / 0.25, 0, 1)) * self.gain
            if self.by_stroke:
                d.set_stroke(opacity=a)
            else:
                d.set_fill(opacity=a)
        return self


class Ring(VGroup):
    """The same marks on a circle: the real points of the curve are a circle group, with
    the point at infinity at the top, and translation by a point is a rotation."""

    def __init__(self, period, centre, radius, vs, make):
        super().__init__(*[make() for _ in vs])
        self.period, self.centre, self.radius, self.vs, self.s = period, np.array(centre, dtype=float), radius, np.asarray(vs, dtype=float), 0.0
        self.rate, self.drift = 0.0, 0.0
        self.add_updater(lambda m, dt: m.tick(dt))
        self.refresh()

    def tick(self, dt):
        if self.rate:
            self.drift += self.rate * dt
            self.refresh()

    def where(self, v):
        a = math.pi / 2 - 2 * math.pi * v / self.period
        return self.centre + self.radius * np.array([math.cos(a), math.sin(a), 0.0])

    def refresh(self):
        for d, v in zip(self, self.vs):
            d.move_to(self.where(v + self.s + self.drift))
        return self


def span_of(line, text, phrase):
    """The glyphs of ``phrase`` inside a one-line ``Text`` of ``text`` (spaces draw nothing)."""
    i = text.index(phrase)
    a = len(text[:i].replace(" ", ""))
    return line[a : a + len(phrase.replace(" ", ""))]


def padlock(color, s=1.0):
    body = RoundedRectangle(width=0.92, height=0.7, corner_radius=0.1, stroke_color=color, stroke_width=4,
                            fill_color=color, fill_opacity=0.18)
    shackle = VMobject(stroke_color=color, stroke_width=5)
    th = np.linspace(0, math.pi, 40)
    pts = [[-0.27, 0.35, 0], *[[0.27 * math.cos(math.pi - t), 0.62 + 0.27 * math.sin(t), 0] for t in th], [0.27, 0.35, 0]]
    shackle.set_points_as_corners([np.array(q, dtype=float) for q in pts])
    hole = Dot([0, 0.02, 0], radius=0.07, color=color)
    return VGroup(shackle, body, hole).scale(s)
