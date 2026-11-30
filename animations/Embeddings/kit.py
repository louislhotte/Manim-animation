"""kit.py: the pictures of the Embeddings film.

One picture carries the film: **the map**, a cloud of points in space, each point a
word (scenes 1 and 2) or a page (scenes 3 and 4). It is a painter (``Space``): it
draws hundreds of points with depth on every frame, from plain numbers the scene
tweens (the view, and per-point arrays: brightness, colour, presence). What has to
be read sits on top as ordinary mobjects that follow a point (``Tag``, ``Link``).

Colour is an identity and holds in every scene: a pale blue point is a word or a
page; **gold is a direction that means something**; amber is the question; mint
is what a search returns. The three family hues are only ever shown with the
words that name them (validated as a set on the film's background with the
dataviz skill's ``validate_palette.js --pairs all``).
"""

from __future__ import annotations

import math

import cairo
import numpy as np
from manimx import *

STAR = "#C9D7F2"  # a point of the map: a word, a page
STEP_C = GOLD  # a direction that means something
ASK_C = AMBER  # the question
HIT_C = MINT  # what the search returns
FAM_A, FAM_B, FAM_C = "#3987E5", "#D95926", "#199E70"  # three families, never more at once
POS_C, NEG_C, ZERO_C = "#F2B84B", "#4F8FF7", "#232A38"  # a number above zero, below, at zero
SHEET = "#10141C"

C_STAR, C_STEP, C_ASK, C_HIT = rgb(STAR), rgb(STEP_C), rgb(ASK_C), rgb(HIT_C)
C_WHITE, C_MUTED, C_FAINT = (1.0, 1.0, 1.0), rgb(MUTED), rgb(FAINT)


# --------------------------------------------------------------------------- #
# small maths, small Cairo
# --------------------------------------------------------------------------- #
def ease(t):
    """Smooth 0..1 (numbers or arrays)."""
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def blend(c1, c2, t):
    """Two ``rgb()`` tuples, mixed."""
    t = min(1.0, max(0.0, float(t)))
    return tuple(a + (b - a) * t for a, b in zip(c1, c2, strict=True))


def lamp(ctx, x, y, r, color, a, stops=((0.0, 1.0), (0.4, 0.3), (1.0, 0.0))):
    """Light that falls off from a point, added to what is under it. Cairo sees
    Manim's frame as BGRA, hence the order of the channels."""
    if a <= 0.003 or r <= 0:
        return
    cr, cg, cb = color
    grad = cairo.RadialGradient(x, y, 0, x, y, r)
    for off, k in stops:
        grad.add_color_stop_rgba(off, cb, cg, cr, min(1.0, a * k))
    ctx.set_operator(cairo.OPERATOR_ADD)
    ctx.set_source(grad)
    ctx.arc(x, y, r, 0, math.tau)
    ctx.fill()
    ctx.set_operator(cairo.OPERATOR_OVER)


# --------------------------------------------------------------------------- #
# time
# --------------------------------------------------------------------------- #
class World(Shared):
    """The film's clock: seconds that never stop."""

    def __init__(self):
        self.t = 0.0


class Ticker(Mobject):
    """Runs ``world.t``. Its updater takes ``dt``, so Manim renders every wait of the
    scene as motion (the points shimmer) instead of repeating one frame."""

    def __init__(self, world):
        super().__init__()
        self.world = world
        self.add_updater(lambda m, dt: m.tick(dt))

    def tick(self, dt):
        self.world.t += dt


class ArrTween(Animation):
    """Tween some entries of a NumPy array attribute: ``ArrTween(space, "lum", 0.3,
    idx=ids, lag=0.5)``. With ``lag`` the entries start one after the other (in the
    order of ``idx``), so a wave across a family is one line."""

    def __init__(self, obj, attr, to, idx=None, lag=0.0, run_time=0.6, rate_func=linear):
        self.obj, self.attr, self.to, self.lag = obj, attr, to, float(lag)
        self.idx = slice(None) if idx is None else np.asarray(idx, dtype=int)
        super().__init__(Mobject(), run_time=run_time, rate_func=rate_func, remover=True,
                         suspend_mobject_updating=False)  # fmt: skip

    def begin(self):
        arr = getattr(self.obj, self.attr)
        self.start = arr[self.idx].copy()
        self.goal = np.broadcast_to(np.asarray(self.to, dtype=float), self.start.shape).copy()
        n = len(self.start)
        self.delay = np.linspace(0.0, self.lag, n) if n > 1 else np.zeros(n)
        self.starting_mobject = Mobject()
        self.interpolate(0)

    def interpolate_mobject(self, alpha):
        a = ease((self.rate_func(alpha) - self.delay) / max(1e-6, 1.0 - self.lag))
        if self.start.ndim == 2:
            a = a[:, None]
        getattr(self.obj, self.attr)[self.idx] = self.start + (self.goal - self.start) * a


# --------------------------------------------------------------------------- #
# the map
# --------------------------------------------------------------------------- #
class Space(Layer):
    """A cloud of points in space, seen from a camera the scene turns by hand.

    The view (plain numbers, tween them):

    ``yaw, pitch``   the angles of the camera, in radians
    ``zoom``         how close it is; ``lx, ly, lz`` the point it looks at
    ``cx, cy``       where that point sits on the frame; ``unit`` frame units per unit
    ``persp``        1 = perspective, 0 = a flat projection
    ``haze``         brightness of the whole cloud; ``blur`` 0..1: out of focus
    ``form``         0 = every point at a random place, 1 = at home (the drift of
                     scene 1 is this number)

    Per point (arrays, tween them with ``ArrTween``):

    ``on``           presence, 0..1          ``lum``   brightness (1 = normal, 2 = hero)
    ``tint``         colour, one row each    ``big``   size
    ``move``         0..1 towards ``alt``, another place for the point (the radar)
    """

    def __init__(self, world, xyz, at=(0.0, 0.0), unit=1.6, dot=0.038, seed=7, reach=1.6):
        super().__init__()
        self.world = world
        self.home = np.asarray(xyz, dtype=float).copy()
        self.num = len(self.home)
        rng = np.random.default_rng(seed)
        d = rng.normal(size=(self.num, 3))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        self.src = d * (reach * 0.92) * rng.uniform(0.2, 1.0, size=(self.num, 1)) ** (1 / 3)
        self.lag = rng.uniform(0.0, 1.0, self.num)
        self.phase = rng.uniform(0.0, math.tau, self.num)
        self.rate = rng.uniform(1.4, 3.2, self.num)
        self.alt = self.home.copy()
        self.move = np.zeros(self.num)
        self.on = np.ones(self.num)
        self.lum = np.ones(self.num)
        self.big = np.ones(self.num)
        self.tint = np.tile(np.array(C_STAR), (self.num, 1))
        self.yaw, self.pitch, self.zoom = 0.0, 0.0, 1.0
        self.lx, self.ly, self.lz = 0.0, 0.0, 0.0
        self.cx, self.cy, self.unit = float(at[0]), float(at[1]), float(unit)
        self.persp, self.cam = 1.0, 6.0
        self.haze, self.blur, self.form = 1.0, 0.0, 1.0
        self.dot, self.reach = dot, reach
        # (x0, y0, x1, y1): points fade out beyond this box, so that a close view never
        # runs under the header, the caption or the frame's edge
        self.wx0, self.wy0, self.wx1, self.wy1 = -6.5, -2.7, 6.5, 3.2
        self.feather = 0.6
        self.set_z_index(1)

    # ---- geometry --------------------------------------------------------------- #
    def spots(self):
        """Where every point is now, in the map's own coordinates."""
        P = self.home
        if self.form < 0.999:
            s = ease((self.form * 1.45 - 0.45 * self.lag))
            off = (self.src - P) * (1 - s)[:, None]
            ang = 1.5 * (1 - s)  # they come in on a curve, not on a ruler
            c, sn = np.cos(ang), np.sin(ang)
            off = np.column_stack([off[:, 0] * c + off[:, 2] * sn, off[:, 1], -off[:, 0] * sn + off[:, 2] * c])
            P = P + off
        if self.move.any():
            P = P + (self.alt - P) * ease(self.move)[:, None]
        return P

    def turn(self):
        """The camera's rotation: map coordinates -> (right, up, towards the viewer)."""
        cy, sy = math.cos(self.yaw), math.sin(self.yaw)
        cp, sp = math.cos(self.pitch), math.sin(self.pitch)
        ry = np.array([[cy, 0.0, sy], [0.0, 1.0, 0.0], [-sy, 0.0, cy]])
        rx = np.array([[1.0, 0.0, 0.0], [0.0, cp, -sp], [0.0, sp, cp]])
        return rx @ ry

    def project(self, P):
        """Map points -> (x, y on the frame, depth towards the viewer, size factor)."""
        v = (np.atleast_2d(P) - np.array([self.lx, self.ly, self.lz])) @ self.turn().T
        f = self.cam / (self.cam - self.persp * v[:, 2])
        k = self.unit * self.zoom
        return self.cx + k * f * v[:, 0], self.cy + k * f * v[:, 1], v[:, 2], f

    def place(self, p):
        """One map point -> its place on the frame."""
        x, y, _, _ = self.project(np.asarray(p, dtype=float))
        return np.array([x[0], y[0], 0.0])

    def at(self, i):
        """Where point ``i`` is on the frame, now."""
        return self.place(self.spots()[i])

    def lift(self, dx, dy):
        """A step on the frame -> the same step in map coordinates, at the depth of
        the point the camera looks at."""
        return self.turn().T @ np.array([dx, dy, 0.0]) / (self.unit * self.zoom)

    def look_at(self, p):
        """The view, as keyword arguments for ``Tween``: look at map point ``p``."""
        return {"lx": float(p[0]), "ly": float(p[1]), "lz": float(p[2])}

    # ---- the picture -------------------------------------------------------------- #
    def paint(self, camera, pixels):
        a0 = float(self.alpha) * float(self.haze)
        if a0 <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        t = self.world.t
        sx, sy, z, f = self.project(self.spots())
        x0, y0, x1, y1 = self.wx0, self.wy0, self.wx1, self.wy1
        out = np.hypot(np.maximum(0, np.maximum(x0 - sx, sx - x1)), np.maximum(0, np.maximum(y0 - sy, sy - y1)))
        edge = 1.0 - ease(out / self.feather)
        tw = 0.5 + 0.5 * np.sin(t * self.rate + self.phase)
        near = np.clip(0.5 + 0.5 * z / self.reach, 0.0, 1.0)
        soft = 1.0 + 2.0 * float(self.blur)
        rad = self.dot * f * self.big * self.zoom**0.3 * (0.7 + 0.3 * self.on) * soft
        alp = a0 * self.on * edge * (0.34 + 0.66 * near) * (0.78 + 0.22 * tw) / soft**1.25
        for i in np.argsort(z):
            a = float(alp[i])
            if a < 0.012:
                continue
            L = float(self.lum[i])
            col = tuple(self.tint[i])
            x, y, r = float(sx[i]), float(sy[i]), float(rad[i])
            if L > 1.05:  # a hero: it lights what is around it
                lamp(ctx, x, y, r * (4.5 + 2.2 * (L - 1)), col, min(0.6, 0.34 * (L - 1)) * a)
            k = min(1.0, L)
            ink(ctx, col, 0.11 * a * k)
            ctx.arc(x, y, r * 2.3, 0, math.tau)
            ctx.fill()
            ink(ctx, blend(col, C_WHITE, 0.25 + 0.3 * min(1.0, max(0.0, L - 0.6))), min(1.0, a * (0.42 + 0.7 * k)))
            ctx.arc(x, y, r * (1.0 + 0.16 * min(1.0, max(0.0, L - 1))), 0, math.tau)
            ctx.fill()


class Burst(Layer):
    """Three hundred directions leaving one point of the map: the picture of a space
    nobody can draw. ``grow`` 0..1 lengthens them; ``keep`` 1 -> 0 folds them away
    until three are left: the three a drawing can show."""

    def __init__(self, space, origin, n=300, length=0.95, seed=11):
        super().__init__()
        self.space, self.origin, self.length = space, np.asarray(origin, dtype=float), length
        rng = np.random.default_rng(seed)
        d = rng.normal(size=(n, 3))
        d /= np.linalg.norm(d, axis=1, keepdims=True)
        d[:3] = np.eye(3)  # the three that stay
        self.dirs = d
        self.size = rng.uniform(0.55, 1.0, n)
        self.size[:3] = 1.15
        self.grow, self.keep = 0.0, 1.0
        self.set_z_index(0.5)

    def paint(self, camera, pixels):
        a = float(self.alpha)
        g = float(self.grow)
        if a <= 0.003 or g <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        keep = float(self.keep)
        tips = self.origin + self.dirs * (self.size * self.length * ease(g))[:, None]
        tx, ty, tz, _ = self.space.project(tips)
        ox, oy, _, _ = self.space.project(self.origin)
        for i in np.argsort(tz):
            main = i < 3
            k = 1.0 if main else keep
            if k <= 0.01:
                continue
            x = ox[0] + (tx[i] - ox[0]) * (1.0 if main else 0.25 + 0.75 * keep)
            y = oy[0] + (ty[i] - oy[0]) * (1.0 if main else 0.25 + 0.75 * keep)
            depth = float(np.clip(0.5 + 0.5 * tz[i] / self.length, 0.0, 1.0))
            ink(ctx, C_STEP if main else C_STAR, a * k * ((0.55 + 0.45 * (1 - keep)) if main else 0.16 + 0.3 * depth))
            ctx.set_line_width(0.03 if main else 0.012)
            ctx.move_to(ox[0], oy[0])
            ctx.line_to(x, y)
            ctx.stroke()
            ctx.arc(x, y, 0.035 if main else 0.014, 0, math.tau)
            ctx.fill()


class Rays(Layer):
    """A line from one point to every other one: the question is compared with every
    page. ``reach`` 0..1 sends the lines out, ``a`` (one entry per point) dims them."""

    def __init__(self, space, source, hue=ASK_C):
        super().__init__()
        self.space, self.source, self.hue = space, source, rgb(hue)
        self.a = np.ones(space.num)
        self.reach = 0.0
        self.offset = np.random.default_rng(5).uniform(0.0, 1.0, space.num)
        self.set_z_index(0.6)

    def paint(self, camera, pixels):
        al, g = float(self.alpha), ease(float(self.reach))
        if al <= 0.003 or g <= 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        ctx.set_line_width(0.014)
        sx, sy, _, _ = self.space.project(self.space.spots())
        o = self.source()
        for i in range(self.space.num):
            a = al * float(self.a[i]) * float(self.space.on[i])
            if a < 0.01:
                continue
            ink(ctx, self.hue, 0.42 * a)
            ctx.move_to(o[0], o[1])
            ctx.line_to(o[0] + (sx[i] - o[0]) * g, o[1] + (sy[i] - o[1]) * g)
            ctx.stroke()
            u = (self.space.world.t / 1.1 + self.offset[i]) % 1.0  # a pulse runs out to the page
            if u < g:
                ink(ctx, blend(self.hue, C_WHITE, 0.4), a * math.sin(math.pi * u) ** 0.6)
                ctx.arc(o[0] + (sx[i] - o[0]) * u, o[1] + (sy[i] - o[1]) * u, 0.035, 0, math.tau)
                ctx.fill()


def flow(path, color, n=5, run_time=1.6, r=0.06, z=6.5):
    """Packets that run along ``path`` for ``run_time`` seconds, above the sheets and
    cards (``manimx.stream`` leaves them at z-index 0): this step is being taken."""
    dots = [glow_dot(color, r=r).set_z_index(z) for _ in range(max(1, n))]
    return LaggedStart(*[Travel(d, path, run_time=1.0) for d in dots], lag_ratio=0.5, run_time=run_time)


class Pulse(Animation):
    """Some points of a map brighten and settle, one after the other, for the whole
    ``run_time``: the ones being talked about. It leaves them as it found them."""

    def __init__(self, space, ids, run_time, amp=1.0, period=1.3, lag=0.5):
        self.space, self.ids, self.amp, self.lag = space, np.asarray(ids, dtype=int), amp, lag
        self.cycles = max(1, round(run_time / period))
        super().__init__(Mobject(), run_time=run_time, rate_func=linear, remover=True,
                         suspend_mobject_updating=False)  # fmt: skip

    def begin(self):
        self.base = self.space.lum[self.ids].copy()
        self.starting_mobject = Mobject()
        self.interpolate(0)

    def interpolate_mobject(self, alpha):
        k = np.linspace(0.0, self.lag, len(self.ids))
        wave = 0.5 - 0.5 * np.cos(math.tau * np.clip(self.cycles * alpha * (1 + self.lag) - k, 0, self.cycles))
        self.space.lum[self.ids] = self.base + (0.0 if alpha >= 1 else self.amp) * wave


class Sonar(Animation):
    """Rings leave a point and fade, for the whole ``run_time``: "this one", or
    "measured from here". ``at`` is a point or a function that returns one."""

    def __init__(self, at, color, run_time, r1=0.6, r0=0.1, period=1.25, sw=3.0, z=4.5):
        self.at_fn = at if callable(at) else (lambda p=np.asarray(at, dtype=float): p)
        self.hue, self.r0, self.r1, self.sw = color, r0, r1, sw
        self.cycles = max(1, round(run_time / period))
        ring = Circle(radius=r0, color=color, stroke_width=sw, fill_opacity=0).set_z_index(z)
        ring.move_to(self.at_fn()).set_stroke(opacity=0)
        super().__init__(ring, run_time=run_time, rate_func=linear, remover=True)

    def interpolate_mobject(self, alpha):
        ph = 1.0 if alpha >= 1 else (alpha * self.cycles) % 1.0
        r = self.r0 + (self.r1 - self.r0) * (1 - (1 - ph) ** 2)
        ring = Circle(radius=r, color=self.hue, stroke_width=self.sw, fill_opacity=0).move_to(self.at_fn())
        self.mobject.become(ring.set_stroke(opacity=0.9 * (1 - ph) ** 1.4))


# --------------------------------------------------------------------------- #
# what is read: labels and lines that follow a point
# --------------------------------------------------------------------------- #
class Tag(VGroup):
    """A word beside a point of the map. It follows ``anchor()`` on every frame and
    its opacity is the plain number ``alpha`` (tween it): a label never has to be
    faded in while its point is moving."""

    SIDES = {"r": RIGHT, "l": LEFT, "u": UP, "d": DOWN}

    def __init__(self, text, anchor, side="r", gap=0.16, fs=20, color=INK, weight="MEDIUM",
                 backed=True, z=6, back=0.62):  # fmt: skip
        super().__init__()
        self.body = txt(text, fs=fs, color=color, weight=weight)
        self.pad = RoundedRectangle(
            width=self.body.width + 0.2, height=self.body.height + 0.14, corner_radius=0.07,
            stroke_width=0, fill_color=BG, fill_opacity=0.0,
        ).move_to(self.body)  # fmt: skip
        self.add(self.pad, self.body)
        self.anchor_fn, self.side, self.gap, self.backed, self.back = anchor, self.SIDES[side], gap, backed, back
        self.alpha = 0.0
        self.set_z_index(z)
        self.follow()
        self.add_updater(lambda m: m.follow())

    def follow(self):
        d = self.side
        reach = self.width / 2 if abs(d[0]) > 0 else self.height / 2
        self.move_to(np.asarray(self.anchor_fn(), dtype=float) + d * (self.gap + reach))
        a = float(self.alpha)
        self.body.set_fill(opacity=a)
        self.pad.set_fill(opacity=self.back * a if self.backed else 0.0)
        return self


class Link(VMobject):
    """A straight line between two anchors, redrawn on every frame. ``alpha`` is its
    opacity, ``grow`` 0..1 draws it from the first anchor."""

    def __init__(self, a, b, color=STEP_C, sw=2.4, gaps=(0.1, 0.1), z=4):
        super().__init__()
        self.a_fn, self.b_fn, self.hue, self.sw, self.gaps = a, b, color, sw, gaps
        self.alpha, self.grow = 0.0, 1.0
        self.set_z_index(z)
        self.follow()
        self.add_updater(lambda m: m.follow())

    def follow(self):
        a, b = np.asarray(self.a_fn(), dtype=float), np.asarray(self.b_fn(), dtype=float)
        d = b - a
        n = float(np.linalg.norm(d))
        if n > self.gaps[0] + self.gaps[1] + 0.02:
            u = d / n
            a, b = a + u * self.gaps[0], b - u * self.gaps[1]
        self.set_points_as_corners([a, a + (b - a) * max(0.001, float(self.grow))])
        self.set_stroke(self.hue, width=self.sw, opacity=float(self.alpha))
        return self


def alive(m):
    """An updater that does nothing: a mobject driven only by ``Tween`` is then
    repainted on every frame of a play instead of being baked into the background."""
    m.add_updater(lambda _: None)
    return m


def show(*tags, rt=0.5, to=1.0, lag=0.0):
    """Tags (or links) appear, one after the other when ``lag`` is given."""
    anims = [Tween(t, alpha=to, run_time=rt) for t in tags]
    return LaggedStart(*anims, lag_ratio=lag) if lag else AnimationGroup(*anims)


def hide(*tags, rt=0.4):
    return AnimationGroup(*[Tween(t, alpha=0.0, run_time=rt) for t in tags])


def spread(space, ids, k=3, gap=0.9):
    """``k`` points of ``ids`` to hang a label on: near the viewer, and at least
    ``gap`` apart on the frame."""
    sx, sy, z, _ = space.project(space.spots()[ids])
    chosen = []
    for j in np.argsort(-z):
        if all(math.hypot(sx[j] - sx[c], sy[j] - sy[c]) >= gap for c in chosen):
            chosen.append(int(j))
        if len(chosen) == k:
            break
    return [int(ids[j]) for j in chosen]


# --------------------------------------------------------------------------- #
# a vector, drawn: one cell per number
# --------------------------------------------------------------------------- #
def cell_hue(v, span):
    """Below zero cool, above zero warm, near zero dark."""
    t = float(np.clip(abs(v) / span, 0.0, 1.0)) ** 0.75
    return mix(ZERO_C, POS_C if v >= 0 else NEG_C, t)


def vec_grid(values, cols=30, cell=0.21, gap=0.045, span=None, radius=0.035):
    """A vector as a grid of cells, read row by row. ``g.cols`` are its columns."""
    values = np.asarray(values, dtype=float)
    span = span or float(np.quantile(np.abs(values), 0.97))
    rows = math.ceil(len(values) / cols)
    g = VGroup()
    for k, v in enumerate(values):
        r, c = divmod(k, cols)
        s = RoundedRectangle(width=cell, height=cell, corner_radius=radius, stroke_width=0)
        s.set_fill(cell_hue(v, span), opacity=1.0)
        s.move_to([(c - (cols - 1) / 2) * (cell + gap), ((rows - 1) / 2 - r) * (cell + gap), 0])
        g.add(s)
    g.cols = [VGroup(*[g[r * cols + c] for r in range(rows) if r * cols + c < len(values)]) for c in range(cols)]
    return g


def letter_tiles(word, size=1.0, fs=50, gap=0.1, color=INK, stroke=FAINT, codes=True):
    """A word as a computer holds it: one tile per letter, each with its character
    code. ``g.tiles[i]`` / ``g.glyphs[i]`` / ``g.codes[i]``."""
    # one Text for the whole word keeps the letters on their baseline; the leading x
    # is a ruler: the middle of its height goes to the middle of the tiles
    line = Text("x" + word, font_size=fs, color=color, font=MONO, weight="BOLD", disable_ligatures=True)
    mid = line[0].get_center()[1]
    h = size * (1.22 if codes else 1.0)
    g = VGroup()
    g.tiles, g.glyphs, g.codes = [], [], []
    for k, ch in enumerate(word):
        box = RoundedRectangle(width=size, height=h, corner_radius=0.14 * size, stroke_color=stroke,
                               stroke_width=2.4, fill_color=PANEL, fill_opacity=1.0)  # fmt: skip
        box.move_to([k * (size + gap), 0, 0])
        glyph = line[k + 1]
        glyph.shift([box.get_center()[0] - glyph.get_center()[0], -mid + (0.13 * size if codes else 0), 0])
        tile = VGroup(box, glyph)
        if codes:
            code = mono(str(ord(ch)), fs=max(16, fs * 0.34), color=MUTED)
            code.move_to([box.get_center()[0], -h / 2 + 0.2 * size, 0])
            g.codes.append(code)
            tile.add(code)
        g.tiles.append(box)
        g.glyphs.append(glyph)
        g.add(tile)
    return g.move_to(ORIGIN)


def star(color=STAR, r=0.075, core=INK):
    """A point of the map as a mobject: for the few that leave the cloud to be read."""
    return VGroup(
        Circle(radius=r * 2.7, stroke_width=0, fill_color=color, fill_opacity=0.13),
        Circle(radius=r * 1.75, stroke_width=0, fill_color=color, fill_opacity=0.24),
        Circle(radius=r, stroke_width=0, fill_color=mix(color, core, 0.45), fill_opacity=1.0),
    )


def step_arrow(a, b, color=STEP_C, sw=5.5, buff=0.13, tip=0.22):
    """The step from one word to another (points on the frame)."""
    return arr(np.asarray(a, dtype=float), np.asarray(b, dtype=float), color=color, sw=sw, buff=buff, tip=tip)


class Sheet:
    """A flat view: data coordinates -> a place on the frame, same scale both ways
    (a direction on the sheet is a direction in the data)."""

    def __init__(self, points, box, pad=0.0):
        """Fit ``points`` (data xy) into ``box`` = (x0, y0, x1, y1) on the frame."""
        pts = np.asarray(list(points), dtype=float)
        lo, hi = pts.min(0), pts.max(0)
        x0, y0, x1, y1 = box
        self.k = min((x1 - x0 - 2 * pad) / (hi[0] - lo[0]), (y1 - y0 - 2 * pad) / (hi[1] - lo[1]))
        self.mid = (lo + hi) / 2
        self.c = np.array([(x0 + x1) / 2, (y0 + y1) / 2])

    def p(self, xy):
        q = self.c + self.k * (np.asarray(xy, dtype=float)[:2] - self.mid)
        return np.array([q[0], q[1], 0.0])

    def v(self, dxy):
        """A step in the data -> the same step on the frame."""
        return np.array([self.k * dxy[0], self.k * dxy[1], 0.0])


def word_dot(word, at, side="r", fs=24, color=STAR, r=0.07, ink=INK, weight="MEDIUM", gap=0.2):
    """A word of a flat view: its point and its name. ``g.dot`` / ``g.label``."""
    dot = star(color, r=r).move_to(at)
    label = txt(word, fs=fs, color=ink, weight=weight)
    label.next_to(dot[2], {"r": RIGHT, "l": LEFT, "u": UP, "d": DOWN}[side], buff=gap)
    g = VGroup(dot, label)
    g.dot, g.label = dot, label
    return g


# --------------------------------------------------------------------------- #
# pages, a search bar, results
# --------------------------------------------------------------------------- #
def page_card(title, w=5.75, h=1.0, hue=FAINT, fs=21):
    """A page of the handbook: its title and a hint of text. ``g.box`` / ``g.title``."""
    box = RoundedRectangle(width=w, height=h, corner_radius=0.14, stroke_color=hue, stroke_width=2.2,
                           fill_color=PANEL, fill_opacity=1.0)  # fmt: skip
    title = line_txt(title, fs=fs, color=INK, weight="MEDIUM")
    put(title, box.get_left()[0] + 0.3, box.get_top()[1] - 0.34)
    lines = VGroup(*[
        RoundedRectangle(width=k * (w - 0.6), height=0.085, corner_radius=0.04, stroke_width=0).set_fill(FAINT, 0.9)
        for k in (0.86, 0.6)
    ]).arrange(DOWN, buff=0.1, aligned_edge=LEFT)  # fmt: skip
    put(lines, box.get_left()[0] + 0.3, box.get_bottom()[1] + 0.27)
    g = VGroup(box, title, lines)
    g.box, g.title = box, title
    return g


def search_bar(text, w=5.75, fs=24, hue=ASK_C):
    """The question, as it is typed. ``g.box`` / ``g.words`` (a ``line_txt`` whose
    ``.body`` has one glyph per character)."""
    box = RoundedRectangle(width=w, height=0.72, corner_radius=0.36, stroke_color=hue, stroke_width=2.6,
                           fill_color=PANEL, fill_opacity=1.0)  # fmt: skip
    lens = Circle(radius=0.105, color=hue, stroke_width=3.2).move_to(box.get_left() + RIGHT * 0.42 + UP * 0.03)
    grip = Line(lens.get_center() + (DR * 0.105) * 0.72, lens.get_center() + DR * 0.2).set_stroke(hue, width=3.2)
    words = line_txt(text, fs=fs, color=INK, weight="MEDIUM", disable_ligatures=True)
    put(words, box.get_left()[0] + 0.78, box.get_center()[1])
    g = VGroup(box, VGroup(lens, grip), words)
    g.box, g.words = box, words
    return g


def result_row(rank, title, score, w=5.75, h=1.08, top=False, unit=4.2, fs=20):
    """One answer of the search: rank, title, similarity as a bar and a number.
    ``g.box`` / ``g.title`` (``.body``: one glyph per character) / ``g.bar`` / ``g.slot()``
    (where a chip goes, at the right of the score line)."""
    hue = HIT_C if top else FAINT
    box = RoundedRectangle(width=w, height=h, corner_radius=0.14, stroke_color=hue, stroke_width=2.6 if top else 2.2,
                           fill_color=PANEL, fill_opacity=1.0)  # fmt: skip
    x0, yt, yb = box.get_left()[0], box.get_top()[1] - 0.34, box.get_bottom()[1] + 0.3
    num_ = put(line_txt(str(rank), fs=27, color=HIT_C if top else MUTED, font=MONO, weight="BOLD"), x0 + 0.26, box.get_center()[1])
    name = put(line_txt(title, fs=fs, color=INK, weight="MEDIUM", disable_ligatures=True), x0 + 0.72, yt)
    bar = RoundedRectangle(width=max(0.05, unit * score), height=0.17, corner_radius=0.06, stroke_width=0)
    bar.set_fill(HIT_C if top else MUTED, 0.95 if top else 0.6)
    put(bar, x0 + 0.72, yb)
    value = put(line_txt(f"{score:.2f}", fs=19, color=INK if top else MUTED, font=MONO), bar.get_right()[0] + 0.14, yb)
    g = VGroup(box, num_, name, bar, value)
    g.box, g.title, g.bar, g.value = box, name, bar, value
    g.slot = lambda: np.array([box.get_right()[0] - 0.22, bar.get_center()[1], 0.0])  # where a chip goes
    return g


def word_marks(line, text, words, hue, pad=0.045):
    """Soft boxes behind the given ``words`` of a ``line_txt`` made with
    ``disable_ligatures=True`` (one glyph per character, spaces included)."""
    import re

    marks = VGroup()
    for m in re.finditer(r"[A-Za-z0-9']+", text):
        if m.group().lower() in words:
            glyphs = VGroup(*line.body[m.start() : m.end()])
            box = RoundedRectangle(width=glyphs.width + 2 * pad + 0.06, height=line.height * 0.82, corner_radius=0.07,
                                   stroke_color=hue, stroke_width=1.6, fill_color=hue, fill_opacity=0.22)  # fmt: skip
            box.move_to([glyphs.get_center()[0], line.get_center()[1], 0])
            marks.add(box)
    return marks


def chip_at(text, hue, right, fs=18):
    """A small tag whose right edge sits at ``right``."""
    c = pill(text, hue, fs=fs, weight="MEDIUM")
    return c.shift([right[0] - c.get_right()[0], right[1] - c.get_center()[1], 0])


def radar_spots(space, centre, sims, radius):
    """Every point on a ring whose radius is its distance from ``centre`` (a map
    point): ``radius * (1 - similarity)`` frame units, at the centre's own depth. A
    ring is then a level of similarity. Only the radius means something; the angle
    keeps the order in which the points lie around the centre on the map, evenly
    spread, so that neighbours stay neighbours and nothing piles up on one side."""
    turn = space.turn()
    v = (space.spots() - centre) @ turn.T
    sims = np.asarray(sims, dtype=float)
    theta = np.arctan2(v[:, 1], v[:, 0])
    live = np.flatnonzero((np.hypot(v[:, 0], v[:, 1]) > 1e-9) & (space.on > 0.5))
    order = live[np.argsort(theta[live])]
    even = np.linspace(-np.pi, np.pi, len(order), endpoint=False)
    even += np.angle(np.exp(1j * (theta[order] - even)).mean())  # turned to stay close to where they were
    theta[order] = even
    r = radius * (1.0 - sims) / (space.unit * space.zoom)
    flat = np.column_stack([np.cos(theta) * r, np.sin(theta) * r, np.zeros(len(r))])
    flat[np.hypot(v[:, 0], v[:, 1]) <= 1e-9] = 0.0
    return centre + flat @ turn
