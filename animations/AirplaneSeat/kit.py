"""Pictures for the lost-boarding-pass film: the plane, its boarding, the queue.

Everything that moves in the hundreds is a painter (``manimx.Layer``) that draws the
state at ``clock.t``:

* ``Cabin``: a wide-body airliner seen from above, its 300 seats, and one simulated
  flight boarding into it (``Schedule``: who walks where, when). The scene only runs
  the clock; tween ``reveal`` / ``mark`` / ``people`` / ``chain`` for the rest.
* ``Crowd``: the 300 passengers as stick figures in a serpentine queue at the gate.
* ``Figures``: a few big stick figures (close-ups).

Both views can zoom (``z``, ``ox``, ``oy``: frame = world * z + offset), driven by
``ZoomTo``, a pure zoom about the one screen point the two views share.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path

os.environ.setdefault("MX_THEME", "light")  # before manimx: the film is on white

import cairo
import numpy as np
from manimx import *  # noqa: F403

HERE = Path(__file__).resolve().parent
DATA = json.loads((HERE / "data" / "flights.json").read_text())
N = DATA["n"]
SEAT_MAP = DATA["seat_map"]  # passenger -> physical seat (row * 10 + column)
LETTERS = "ABCDEFGHJK"  # airlines skip I

# ---- the film's colour language --------------------------------------------- #
FIRST_C = BAD  # passenger 1, and their seat
YOU_C = SKY  # you, and your seat
BUMP_C = AMBER  # a passenger who found their seat taken, and the chain
PAX_C = "#55637C"  # everyone else
SEAT_C = "#E6EAF0"
SEAT_EDGE = "#B4BECB"
BACK_C = "#C9D1DC"
SKIN = "#EEF1F5"
SKIN_EDGE = "#97A2B2"
FLOOR = "#FBFCFD"
WING = "#E3E8EE"
WING_EDGE = "#A3AEBD"
ENGINE = "#D3DAE3"
GLASS = "#3E4A5E"
BELT = "#C9D0DA"


def seat_name(phys):
    r, c = divmod(phys, 10)
    return f"{r + 1}{LETTERS[c]}"


# --------------------------------------------------------------------------- #
# zooming a painter
# --------------------------------------------------------------------------- #
class ZoomTo(Animation):
    """Move a painter's view (``z``, ``ox``, ``oy``) to another one as a pure zoom
    about the screen point both views share, at a steady rate (log of the scale)."""

    def __init__(self, painter, z, ox, oy, run_time=3.0, rate_func=smooth):
        self.p = painter
        self.end = (float(z), float(ox), float(oy))
        super().__init__(
            Mobject(), run_time=run_time, rate_func=rate_func, remover=True,
            suspend_mobject_updating=False,
        )

    def begin(self):
        p = self.p
        self.start = (float(p.z), float(p.ox), float(p.oy))
        z0, ox0, oy0 = self.start
        z1, ox1, oy1 = self.end
        if abs(z1 - z0) < 1e-9:
            self.fixed = None
        else:  # the world point that sits at the same screen point in both views
            wx, wy = (ox1 - ox0) / (z0 - z1), (oy1 - oy0) / (z0 - z1)
            self.fixed = (wx, wy, z0 * wx + ox0, z0 * wy + oy0)
        self.starting_mobject = Mobject()
        self.interpolate(0)

    def interpolate_mobject(self, alpha):
        a = self.rate_func(alpha)
        z0, ox0, oy0 = self.start
        z1, ox1, oy1 = self.end
        p = self.p
        if self.fixed is None:
            p.ox, p.oy = ox0 + (ox1 - ox0) * a, oy0 + (oy1 - oy0) * a
            return
        z = math.exp(math.log(z0) + (math.log(z1) - math.log(z0)) * a)
        wx, wy, sx, sy = self.fixed
        p.z, p.ox, p.oy = z, sx - z * wx, sy - z * wy


class _View:
    """Shared by the painters: world <-> frame."""

    z = 1.0
    ox = 0.0
    oy = 0.0

    def to_frame(self, x, y):
        return np.array([x * self.z + self.ox, y * self.z + self.oy, 0.0])

    def view_of(self, x, y, z, at=(0.0, 0.0)):
        """The view that puts world point (x, y) at frame point ``at``, scaled ``z``."""
        return z, at[0] - z * x, at[1] - z * y

    def _enter(self, ctx):
        ctx.translate(self.ox, self.oy)
        ctx.scale(self.z, self.z)


# --------------------------------------------------------------------------- #
# the aircraft
# --------------------------------------------------------------------------- #
class Plane:
    """Geometry of a 300-seat wide-body (30 rows, 3-4-3), nose to the right, in
    world units. Rows count from the nose, columns A..K from the top (left side)."""

    ROWS, COLS = 30, 10
    PITCH = 0.285
    SL, SW = 0.215, 0.235  # seat depth (along x) and width (across)
    X0 = 4.0  # x of row 1
    MID = 15  # first row behind the mid-cabin galley
    MID_GAP = 0.42
    COL_Y = (1.51, 1.25, 0.99, 0.39, 0.13, -0.13, -0.39, -0.99, -1.25, -1.51)
    AISLE_Y = (0.69, -0.69)
    WALL = 1.72  # inner wall
    SKIN_Y = 1.84  # outer skin
    DOOR_X = 4.55  # front door (top side) and front galley
    BRIDGE_Y = 3.05  # far end of the jet bridge

    @classmethod
    def row_x(cls, r):
        return cls.X0 - r * cls.PITCH - (cls.MID_GAP if r >= cls.MID else 0.0)

    @classmethod
    def mid_x(cls):
        return 0.5 * (cls.row_x(cls.MID - 1) + cls.row_x(cls.MID))

    @classmethod
    def seat_xy(cls, phys):
        r, c = divmod(phys, cls.COLS)
        return cls.row_x(r), cls.COL_Y[c]

    @classmethod
    def aisle_of(cls, phys):
        return 0 if phys % cls.COLS <= 4 else 1


# ---- airframe drawing (world units, ctx already in the view) ---------------- #
def _poly(ctx, pts):
    ctx.move_to(*pts[0])
    for p in pts[1:]:
        ctx.line_to(*p)
    ctx.close_path()


def _rrect(ctx, x, y, w, h, r):
    r = min(r, w / 2, h / 2)
    ctx.new_sub_path()
    ctx.arc(x + w - r, y + r, r, -math.pi / 2, 0)
    ctx.arc(x + w - r, y + h - r, r, 0, math.pi / 2)
    ctx.arc(x + r, y + h - r, r, math.pi / 2, math.pi)
    ctx.arc(x + r, y + r, r, math.pi, 3 * math.pi / 2)
    ctx.close_path()


def _fill_stroke(ctx, fill, edge, lw, a):
    ink(ctx, fill, a)
    ctx.fill_preserve()
    ink(ctx, edge, a)
    ctx.set_line_width(lw)
    ctx.stroke()


def _wing(ctx, s, a, lw):
    """One wing (s = +1 top, -1 bottom), with two engines."""
    pts = [(1.85, 1.5 * s), (-1.2, 2.95 * s), (-1.55, 3.06 * s), (-1.94, 3.02 * s),
           (-1.3, 2.22 * s), (-0.95, 1.5 * s)]
    _poly(ctx, pts)
    _fill_stroke(ctx, WING, WING_EDGE, lw, a)
    # flap lines
    ink(ctx, WING_EDGE, 0.55 * a)
    ctx.set_line_width(lw * 0.7)
    ctx.move_to(-0.78, 1.85 * s)
    ctx.line_to(-1.36, 2.55 * s)
    ctx.stroke()
    for y in (2.06, 2.66):  # engines hang ahead of the leading edge
        le = 1.85 - (1.85 + 1.2) * (y - 1.5) / (2.95 - 1.5)
        _rrect(ctx, le - 0.38, y * s - 0.13, 0.86, 0.26, 0.11)
        _fill_stroke(ctx, ENGINE, WING_EDGE, lw, a)
        ink(ctx, WING_EDGE, a)
        ctx.set_line_width(lw * 1.6)
        ctx.move_to(le + 0.47, y * s - 0.1)
        ctx.line_to(le + 0.47, y * s + 0.1)
        ctx.stroke()


def _tailplane(ctx, s, a, lw):
    pts = [(-4.85, 0.6 * s), (-5.85, 2.32 * s), (-6.1, 2.4 * s), (-6.36, 2.32 * s),
           (-6.15, 0.6 * s)]
    _poly(ctx, pts)
    _fill_stroke(ctx, WING, WING_EDGE, lw, a)


def _fuselage_path(ctx):
    S = Plane.SKIN_Y
    ctx.move_to(-4.95, S)
    ctx.line_to(5.05, S)
    ctx.curve_to(5.9, S, 6.6, 1.02, 6.62, 0.0)
    ctx.curve_to(6.6, -1.02, 5.9, -S, 5.05, -S)
    ctx.line_to(-4.95, -S)
    ctx.curve_to(-5.85, -S, -6.42, -0.62, -6.72, -0.2)
    ctx.curve_to(-6.78, -0.1, -6.78, 0.1, -6.72, 0.2)
    ctx.curve_to(-6.42, 0.62, -5.85, S, -4.95, S)
    ctx.close_path()


def draw_airframe(ctx, a, detail=True, lw=0.022):
    """Wings, tail, fuselage, cabin floor, galleys, windows, cockpit, fin."""
    for s in (1, -1):
        _wing(ctx, s, a, lw)
        _tailplane(ctx, s, a, lw)
    if detail:  # the jet bridge at the front door
        _rrect(ctx, Plane.DOOR_X - 0.24, Plane.SKIN_Y - 0.06, 0.48,
               Plane.BRIDGE_Y - Plane.SKIN_Y + 0.06, 0.06)
        _fill_stroke(ctx, "#E7EBF0", "#B3BDCA", lw, a)
    _fuselage_path(ctx)
    _fill_stroke(ctx, SKIN, SKIN_EDGE, lw * 1.2, a)
    # the cabin floor (a cutaway: we see inside)
    W = Plane.WALL
    x_back, x_front = Plane.row_x(29) - 0.32, Plane.DOOR_X + 0.42
    _rrect(ctx, x_back, -W, x_front - x_back, 2 * W, 0.16)
    _fill_stroke(ctx, FLOOR, "#C3CBD6", lw * 0.8, a)
    # galleys and lavatories (front, middle)
    for gx in (Plane.DOOR_X + 0.22, Plane.mid_x()):
        for s in (1, -1):
            if gx > 4 and s == 1:
                continue  # the door
            _rrect(ctx, gx - 0.13, s * 1.32 - 0.25, 0.26, 0.5, 0.04)
            _fill_stroke(ctx, "#E1E6ED", "#C3CBD6", lw * 0.7, a)
        _rrect(ctx, gx - 0.12, -0.3, 0.24, 0.6, 0.04)
        _fill_stroke(ctx, "#E1E6ED", "#C3CBD6", lw * 0.7, a)
    if detail:
        # windows along both sides, one per row
        ink(ctx, "#AEB9C7", a)
        ctx.set_line_width(lw * 1.3)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for r in range(Plane.ROWS):
            x = Plane.row_x(r)
            for s in (1, -1):
                ctx.move_to(x - 0.05, s * 1.785)
                ctx.line_to(x + 0.05, s * 1.785)
            ctx.stroke()
        # doors: front left open (the bridge), the others closed
        for dx, s in ((Plane.DOOR_X, -1), (Plane.mid_x(), 1), (Plane.mid_x(), -1)):
            ink(ctx, "#8995A8", a)
            ctx.set_line_width(lw * 1.8)
            ctx.move_to(dx - 0.17, s * Plane.SKIN_Y)
            ctx.line_to(dx + 0.17, s * Plane.SKIN_Y)
            ctx.stroke()
        ink(ctx, FLOOR, a)  # the open door: a gap in the skin
        ctx.rectangle(Plane.DOOR_X - 0.2, Plane.WALL - 0.02, 0.4, 0.2)
        ctx.fill()
    # cockpit windows
    ink(ctx, GLASS, a)
    for s in (1, -1):
        _poly(ctx, [(6.12, 0.05 * s), (6.42, 0.05 * s), (6.33, 0.42 * s), (6.02, 0.5 * s)])
        ctx.fill()
    # the fin, seen from above: a blade on the centreline
    _poly(ctx, [(-5.05, 0.0), (-5.6, 0.07), (-6.66, 0.05), (-6.7, 0.0), (-6.66, -0.05),
                (-5.6, -0.07)])
    _fill_stroke(ctx, "#D5DBE4", WING_EDGE, lw, a)


def draw_seat(ctx, x, y, a, fill=SEAT_C, edge=SEAT_EDGE, lw=0.012):
    sl, sw = Plane.SL, Plane.SW
    _rrect(ctx, x - sl / 2, y - sw / 2, sl, sw, 0.04)
    _fill_stroke(ctx, fill, edge, lw, a)
    _rrect(ctx, x - sl / 2, y - sw / 2, 0.065, sw, 0.03)  # the backrest (tail side)
    ink(ctx, BACK_C, a)
    ctx.fill()


_LIGHT = {}


def _light(color):
    """``color`` mixed halfway to white (cached: painters call it per person)."""
    if color not in _LIGHT:
        r, g, b = rgb(color)
        _LIGHT[color] = (r + (1 - r) * 0.42, g + (1 - g) * 0.42, b + (1 - b) * 0.42)
    return _LIGHT[color]


def draw_person(ctx, x, y, color, a, hx=1.0, hy=0.0, scale=1.0):
    """A passenger seen from above: light shoulders, a dark head, facing (hx, hy)."""
    ang = math.atan2(hy, hx)
    ctx.save()
    ctx.translate(x, y)
    ctx.rotate(ang)
    ctx.scale(scale, scale)
    _rrect(ctx, -0.06, -0.1, 0.1, 0.2, 0.045)  # shoulders, across the heading
    ink(ctx, _light(color), a)
    ctx.fill()
    ctx.arc(0.0, 0, 0.054, 0, math.tau)  # the head, over them
    ink(ctx, color, a)
    ctx.fill_preserve()
    ink(ctx, "#FFFFFF", a * 0.9)
    ctx.set_line_width(0.014)
    ctx.stroke()
    ctx.restore()


# --------------------------------------------------------------------------- #
# one flight, in time
# --------------------------------------------------------------------------- #
class Schedule(Shared):
    """When each passenger enters, where they walk, when they sit. Time unit: one
    passenger enters per ``gap``. A bumped passenger walks to their own row, stops
    (``pause``), then walks to the seat they picked, crossing between aisles at a
    galley. Entries are delayed where needed so nobody reaches their seat before the
    person sitting in it does."""

    def __init__(self, flight, gap=1.0, speed=0.85, pause=2.6, first_pause=1.6,
                 you_wait=None):
        self.flight = flight
        seat = flight["seat"]
        self.final = [SEAT_MAP[s] for s in seat]  # physical seat each passenger takes
        self.own = list(SEAT_MAP)
        chooser = {p: s for p, _, s in flight["bumped"]}
        self.bumped = [p for p, _, _ in flight["bumped"] if p > 0]
        self.free_when = {p: m for p, m, _ in flight["bumped"]}
        self.speed, self.pause = speed, pause
        self.enter = np.zeros(N)
        self.paths = [None] * N
        self.sit = np.zeros(N)
        self.at_own = np.full(N, np.nan)  # when a bumped passenger finds their seat taken
        self.leave_own = np.full(N, np.nan)
        sat_in = {}  # physical seat -> time somebody sat in it
        t_prev = -gap
        for p in range(N):
            own = self.own[p]
            if p == 0:
                legs = self._route_in(self.final[0], linger=first_pause)
            elif p in chooser:
                legs = self._route_in(own)
            else:
                legs = self._route_in(own)
            t0 = t_prev + gap
            if p == N - 1 and you_wait is not None:  # you board once everyone is seated
                t0 = max(t0, max(self.sit[: N - 1]) + you_wait)
            if p > 0 and p in chooser:  # arrive after the person in our seat sat down
                arrive = self._duration(legs[:-1])
                need = sat_in[own] + 0.8
                t0 = max(t0, need - arrive)
            if p in chooser and p > 0:
                wpts, tts = self._timed(legs[:-1], t0)
                self.at_own[p] = tts[-1]
                tts = list(tts)
                wpts = list(wpts)
                # step towards the seat, look, step back
                ax, ay = wpts[-1]
                sx, sy = Plane.seat_xy(own)
                peek = (ax, ay + 0.35 * (sy - ay))
                wpts += [peek, peek, (ax, ay)]
                tts += [tts[-1] + 0.5, tts[-1] + 0.5 + pause, tts[-1] + 1.0 + pause]
                self.leave_own[p] = tts[-1]
                more = self._route_between(own, self.final[p])
                w2, t2 = self._timed(more, tts[-1])
                wpts += list(w2[1:])
                tts += list(t2[1:])
            else:
                wpts, tts = self._timed(legs, t0)
            self.enter[p] = t0
            self.paths[p] = (np.array(wpts), np.array(tts))
            self.sit[p] = tts[-1]
            sat_in[self.final[p]] = tts[-1]
            t_prev = t0
        self.end = float(self.sit.max())
        self.chain = [(p, m, SEAT_MAP[s]) for p, m, s in flight["bumped"]]

    # ---- routes ------------------------------------------------------------- #
    def _route_in(self, phys, linger=0.0):
        """Jet bridge -> door -> aisle -> row -> seat; ``linger`` stops in the galley."""
        P = Plane
        ay = P.AISLE_Y[P.aisle_of(phys)]
        x, y = P.seat_xy(phys)
        legs = [(P.DOOR_X, P.BRIDGE_Y - 0.15), (P.DOOR_X, P.WALL - 0.1), (P.DOOR_X, ay)]
        if linger:
            legs.append(("wait", linger))
        legs += [(x, ay), (x, y)]
        return legs

    def _route_between(self, a, b):
        """From seat ``a``'s row in its aisle to seat ``b``."""
        P = Plane
        xa, _ = P.seat_xy(a)
        xb, yb = P.seat_xy(b)
        aa, ab = P.AISLE_Y[P.aisle_of(a)], P.AISLE_Y[P.aisle_of(b)]
        legs = [(xa, aa)]
        if aa != ab:  # cross at the nearer galley
            gx = min((P.DOOR_X - 0.1, P.mid_x()), key=lambda g: abs(g - xa) + abs(g - xb))
            legs += [(gx, aa), (gx, ab)]
        legs += [(xb, ab), (xb, yb)]
        return legs

    def _duration(self, legs):
        return self._timed(legs, 0.0)[1][-1]

    def _timed(self, legs, t0):
        pts, ts = [], []
        t = t0
        for leg in legs:
            if leg[0] == "wait":
                pts.append(pts[-1])
                t += leg[1]
                ts.append(t)
                continue
            if pts:
                t += math.dist(pts[-1], leg) / self.speed
            pts.append(tuple(leg))
            ts.append(t)
        return pts, ts

    # ---- state at time t ------------------------------------------------------ #
    def where(self, p, t):
        """(x, y, heading x, heading y), or None before the passenger enters."""
        pts, ts = self.paths[p]
        if t < ts[0]:
            return None
        if t >= ts[-1]:
            x, y = pts[-1]
            return x, y, 1.0, 0.0
        i = int(np.searchsorted(ts, t, side="right")) - 1
        t0, t1 = ts[i], ts[i + 1]
        (x0, y0), (x1, y1) = pts[i], pts[i + 1]
        u = 0.0 if t1 <= t0 else (t - t0) / (t1 - t0)
        dx, dy = x1 - x0, y1 - y0
        if abs(dx) + abs(dy) < 1e-9:  # standing: face the next leg
            j = i + 1
            while j + 1 < len(pts) and math.dist(pts[j], pts[j + 1]) < 1e-9:
                j += 1
            if j + 1 < len(pts):
                dx, dy = pts[j + 1][0] - pts[j][0], pts[j + 1][1] - pts[j][1]
            else:
                dx, dy = 1.0, 0.0
        n = math.hypot(dx, dy) or 1.0
        return x0 + (x1 - x0) * u, y0 + (y1 - y0) * u, dx / n, dy / n

    def boarded(self, t):
        """How many passengers have entered the plane by ``t``."""
        return int(np.searchsorted(self.enter, t, side="right"))

    def seated(self, t):
        return int((self.sit <= t).sum())


class Cabin(_View, Layer):
    """The plane and one flight boarding into it, drawn at ``clock.t``.

    ``reveal`` 0..1   the seats appear, row by row from the nose
    ``mark``   0..1   passenger 1's seat (red) and yours (blue) are ringed
    ``people`` 0..1   the passengers are drawn
    ``chain``  0..1   the chain of picks is drawn (arrows from seat to seat)
    ``glow``   0..1   the seats still free pulse (the last one, at the end)
    ``hush``   0..1   everyone but the chain fades back
    """

    def __init__(self, clock, sched, wall=None, z=1.0, ox=0.0, oy=0.0, detail=True):
        super().__init__()
        self.clock, self.sched = clock, sched
        self.wall = wall or clock  # what pulses use: it runs during waits too
        self.z, self.ox, self.oy = float(z), float(ox), float(oy)
        self.reveal = 1.0
        self.mark = 0.0
        self.people = 1.0
        self.chain = 1.0
        self.glow = 0.0
        self.hush = 0.0
        self.frame_a = 1.0  # the airframe's own opacity
        self.halo = 0.0  # 0..1: a ring pulses around the seat you ended up in
        self.detail = detail
        self.focus_seats = []  # (phys, colour, strength): extra rings drawn by the scene

    def colour_of(self, p, t):
        s = self.sched
        if p == 0:
            return FIRST_C
        if p == N - 1:
            return YOU_C
        if p in s.bumped and t >= s.at_own[p]:
            return BUMP_C
        return PAX_C

    def paint(self, camera, pixels):
        a = float(self.alpha)
        if a < 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        self._enter(ctx)
        t = float(self.clock.t)
        s = self.sched
        lw = 0.022 if self.z > 0.5 else 0.03
        lod = self.z < 0.45  # a small plane: plain seats, plain dots
        draw_airframe(ctx, a * self.frame_a, detail=self.detail and self.z > 0.45, lw=lw)
        # seats
        occupied = {}
        for p in range(N):
            if s.sit[p] <= t:
                occupied[s.final[p]] = p
        rv = self.reveal * (Plane.ROWS + 4)
        for phys in range(Plane.ROWS * Plane.COLS):
            r = phys // Plane.COLS
            ra = float(np.clip(rv - r, 0, 1))
            if ra <= 0:
                continue
            x, y = Plane.seat_xy(phys)
            if lod:
                ctx.rectangle(x - Plane.SL / 2, y - Plane.SW / 2, Plane.SL, Plane.SW)
                ink(ctx, "#D5DCE5", a * ra)
                ctx.fill()
            else:
                draw_seat(ctx, x, y, a * ra)
        # rings on the two seats that matter
        rings = []
        if self.mark > 0.003:
            rings += [(SEAT_MAP[0], FIRST_C, self.mark), (SEAT_MAP[N - 1], YOU_C, self.mark)]
        rings += self.focus_seats
        for phys, col, k in rings:
            x, y = Plane.seat_xy(phys)
            _rrect(ctx, x - Plane.SL / 2 - 0.045, y - Plane.SW / 2 - 0.045,
                   Plane.SL + 0.09, Plane.SW + 0.09, 0.07)
            ink(ctx, col, a * k)
            ctx.set_line_width(0.04 if self.z > 0.5 else 0.07)
            ctx.stroke()
        if self.halo > 0.003 and s.sit[N - 1] <= t:
            seat_you = s.final[N - 1]
            col = YOU_C if seat_you == SEAT_MAP[N - 1] else FIRST_C
            pulse = 0.5 + 0.5 * math.sin(float(self.wall.t) * 3.2)
            x, y = Plane.seat_xy(seat_you)
            ctx.arc(x, y, (0.24 + 0.16 * pulse) * (1.0 if self.z > 0.5 else 2.0), 0, math.tau)
            ink(ctx, col, a * self.halo * (0.3 + 0.25 * pulse))
            ctx.fill()
        # the seats still free, pulsing
        if self.glow > 0.003:
            pulse = 0.5 + 0.5 * math.sin(float(self.wall.t) * 3.2)
            for phys in range(Plane.ROWS * Plane.COLS):
                if phys in occupied:
                    continue
                col = FIRST_C if phys == SEAT_MAP[0] else YOU_C if phys == SEAT_MAP[N - 1] \
                    else MUTED
                x, y = Plane.seat_xy(phys)
                rad = (0.2 + 0.1 * pulse) * (1.0 if self.z > 0.5 else 2.4)
                ctx.arc(x, y, rad, 0, math.tau)
                ink(ctx, col, a * self.glow * (0.25 + 0.2 * pulse))
                ctx.fill()
        pa = a * self.people
        if pa > 0.003:
            # seated passengers
            for phys, p in occupied.items():
                x, y = Plane.seat_xy(phys)
                col = self.colour_of(p, t)
                k = 1.0 - 0.6 * self.hush if col == PAX_C else 1.0
                if lod:
                    ctx.arc(x, y, 0.1, 0, math.tau)
                    ink(ctx, col, pa * k)
                    ctx.fill()
                else:
                    draw_person(ctx, x + 0.012, y, col, pa * k)
        # the chain: an arrow from each seat to the seat its owner's chooser took
        if self.chain > 0.003:
            self._draw_chain(ctx, t, a * self.chain)
        if pa > 0.003:
            # walking passengers, and a ring where one finds their seat taken
            for p in range(N):
                if s.sit[p] <= t or s.enter[p] > t:
                    continue
                w = s.where(p, t)
                if w is None:
                    continue
                x, y, hx, hy = w
                if lod:
                    ctx.arc(x, y, 0.12, 0, math.tau)
                    ink(ctx, self.colour_of(p, t), pa)
                    ctx.fill()
                else:
                    draw_person(ctx, x, y, self.colour_of(p, t), pa, hx, hy, scale=1.12)
            for p in s.bumped:
                dt = t - s.at_own[p]
                if 0 <= dt <= 3.2:
                    x, y = Plane.seat_xy(s.own[p])
                    k = dt / 3.2
                    ctx.arc(x, y, 0.16 + 0.42 * k, 0, math.tau)
                    ink(ctx, BUMP_C, pa * (1 - k) * 0.9)
                    ctx.set_line_width(0.035)
                    ctx.stroke()

    def _draw_chain(self, ctx, t, a):
        s = self.sched
        for p, _m, dest in s.chain:
            src = SEAT_MAP[p]
            if p == 0:  # passenger 1 walks in from the door: draw it once they sit
                t0, t1 = s.sit[0] - 1.2, s.sit[0]
            else:
                t0, t1 = s.leave_own[p], s.sit[p]
            u = float(np.clip((t - t0) / max(t1 - t0, 1e-6), 0, 1))
            if u <= 0:
                continue
            x0, y0 = Plane.seat_xy(src)
            x1, y1 = Plane.seat_xy(dest)
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            dx, dy = x1 - x0, y1 - y0
            d = math.hypot(dx, dy) or 1.0
            bend = min(0.9, 0.22 * d)
            cx, cy = mx - dy / d * bend, my + dx / d * bend
            pts = [_qbez((x0, y0), (cx, cy), (x1, y1), k * u) for k in np.linspace(0, 1, 40)]
            ink(ctx, FIRST_C if p == 0 else YOU_C if p == N - 1 else BUMP_C, a * 0.95)
            ctx.set_line_width(0.045 if self.z > 0.5 else 0.075)
            ctx.set_line_cap(cairo.LINE_CAP_ROUND)
            ctx.move_to(*pts[0])
            for q in pts[1:]:
                ctx.line_to(*q)
            ctx.stroke()
            if u >= 1.0:  # the head
                ex, ey = pts[-1]
                px, py = pts[-4]
                ang = math.atan2(ey - py, ex - px)
                hl = 0.17 if self.z > 0.5 else 0.3
                ctx.move_to(ex, ey)
                ctx.line_to(ex - hl * math.cos(ang - 0.42), ey - hl * math.sin(ang - 0.42))
                ctx.line_to(ex - hl * math.cos(ang + 0.42), ey - hl * math.sin(ang + 0.42))
                ctx.close_path()
                ctx.fill()

    # ---- for labels that ride on the picture ------------------------------- #
    def seat_frame(self, phys):
        return self.to_frame(*Plane.seat_xy(phys))

    def person_frame(self, p):
        w = self.sched.where(p, float(self.clock.t))
        if w is None:
            return self.to_frame(Plane.DOOR_X, Plane.BRIDGE_Y)
        return self.to_frame(w[0], w[1])

    def free_seats(self, t=None):
        t = self.clock.t if t is None else t
        taken = {self.sched.final[p] for p in range(N) if self.sched.sit[p] <= t}
        return [s for s in range(Plane.ROWS * Plane.COLS) if s not in taken]


def _qbez(a, c, b, u):
    return ((1 - u) ** 2 * a[0] + 2 * (1 - u) * u * c[0] + u * u * b[0],
            (1 - u) ** 2 * a[1] + 2 * (1 - u) * u * c[1] + u * u * b[1])


# --------------------------------------------------------------------------- #
# stick figures
# --------------------------------------------------------------------------- #
def stickman(ctx, x, y, h, color, a=1.0, face=1, phase=0.0, amp=0.0, shrug=0.0,
             bob=0.0, lw=None):
    """A side-view stick figure, feet at (x, y), ``h`` tall. ``amp`` 0..1 swings the
    legs and arms (walking, ``phase`` in radians); ``shrug`` 0..1 raises both arms."""
    lw = lw or h * 0.07
    r = h * 0.125
    y = y + bob
    hip = (x, y + h * 0.43)
    neck = (x, y + h * 0.72)
    head = (x + face * h * 0.012, y + h * 0.72 + r * 1.08)
    leg = h * 0.45
    sw = amp * 0.52 * math.sin(phase)
    ctx.set_line_cap(cairo.LINE_CAP_ROUND)
    ctx.set_line_join(cairo.LINE_JOIN_ROUND)
    ink(ctx, color, a)
    ctx.set_line_width(lw)
    for k in (1, -1):  # legs
        ang = k * (0.2 + 0.0 * amp) * (1 - amp) + k * sw
        ctx.move_to(*hip)
        ctx.line_to(hip[0] + face * leg * math.sin(ang), hip[1] - leg * math.cos(ang))
    ctx.move_to(*hip)  # body
    ctx.line_to(*neck)
    sh = (x, y + h * 0.66)
    arm = h * 0.33
    for k in (1, -1):  # arms: hanging, swinging, or raised in a shrug
        hang = k * 0.28 - k * sw * 0.8
        up = k * 2.2
        ang = hang + (up - hang) * shrug
        ex = sh[0] + face * arm * math.sin(ang)
        ey = sh[1] - arm * math.cos(ang)
        if shrug > 0:  # elbows: the forearm turns up
            mx = sh[0] + face * arm * 0.55 * math.sin(hang + (k * 1.4 - hang) * shrug)
            my = sh[1] - arm * 0.55 * math.cos(hang + (k * 1.4 - hang) * shrug)
            ctx.move_to(*sh)
            ctx.line_to(mx, my)
            ctx.line_to(mx + face * k * arm * 0.2 * shrug, my + arm * 0.42 * shrug +
                        (ey - my) * (1 - shrug))
        else:
            ctx.move_to(*sh)
            ctx.line_to(ex, ey)
    ctx.stroke()
    ctx.arc(head[0], head[1], r, 0, math.tau)
    ctx.fill()


def suitcase(ctx, x, y, h, face, a):
    """A rolling bag behind a stick figure."""
    bx = x - face * h * 0.34
    w, hh = h * 0.2, h * 0.3
    _rrect(ctx, bx - w / 2, y + h * 0.035, w, hh, h * 0.03)
    _fill_stroke(ctx, "#AEB8C6", "#8B97A9", h * 0.025, a)
    ink(ctx, "#8B97A9", a)
    ctx.set_line_width(h * 0.03)
    ctx.move_to(bx, y + h * 0.035 + hh)
    ctx.line_to(bx + face * h * 0.06, y + h * 0.48)
    ctx.stroke()


class Ticker(Mobject):
    """Advances ``clock`` by the frame time on every frame: waits move."""

    def __init__(self, clock):
        super().__init__()
        self.points = np.zeros((1, 3))
        self.clock = clock
        self.add_updater(lambda m, dt: m.clock.set(m.clock.t + dt))


class Crowd(_View, Layer):
    """The 300 passengers in a serpentine queue (10 lanes), the gate at the front of
    the top lane. ``advance`` moves the whole queue forward along its path (people
    who reach the gate go through it); ``walk`` 0..1 is how much they stride."""

    LANES = 10
    XL, XR = -6.2, 5.5
    Y0, LS = 1.92, 0.53  # feet of lane 0, lane spacing
    H = 0.44

    def __init__(self, clock, n=N, seed=4):
        super().__init__()
        self.clock = clock
        self.n = n
        L, T = self.XR - self.XL, math.pi * self.LS / 2
        self.L, self.T = L, T
        self.sp = (self.LANES * L + (self.LANES - 1) * T) / (n - 1)
        rng = np.random.default_rng(seed)
        self.hgt = rng.uniform(0.92, 1.07, n)
        self.phi = rng.uniform(0, math.tau, n)
        self.bag = rng.random(n) < 0.22
        self.bag[0] = False
        self.advance = 0.0
        self.walk = 0.0
        self.shrug = 0.0  # passenger 1's arms
        self.gate = 1.0
        self.belts = 1.0
        self.tint = None  # optional per-person colour (an array of hex strings)
        self.others = 1.0  # opacity of everyone not in the front lane (a close-up)
        self.hide_first = 0.0

    def place(self, s):
        """(x, y, face) for queue position ``s`` (0 = the front, at the gate)."""
        L, T, LS = self.L, self.T, self.LS
        if s < 0:
            return self.XR - s, self.Y0, 1
        k = min(int(s // (L + T)), self.LANES - 1)
        r = s - k * (L + T)
        y = self.Y0 - k * LS
        if r <= L or k == self.LANES - 1:
            r = min(r, L)
            return (self.XR - r, y, 1) if k % 2 == 0 else (self.XL + r, y, -1)
        th = (r - L) / T * math.pi
        R = LS / 2
        cy = y - R
        if k % 2 == 0:  # turn on the left
            return self.XL - R * math.sin(th), cy + R * math.cos(th), 1 if th < math.pi / 2 else -1
        return self.XR + R * math.sin(th), cy + R * math.cos(th), -1 if th < math.pi / 2 else 1

    def pos(self, i):
        x, y, f = self.place(i * self.sp - self.advance)
        return x, y, f

    def colour(self, i):
        if self.tint is not None:
            return self.tint[i]
        if i == 0:
            return FIRST_C
        if i == self.n - 1:
            return YOU_C
        return "#3E4859"

    def paint(self, camera, pixels):
        a = float(self.alpha)
        if a < 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        self._enter(ctx)
        t = float(self.clock.t)
        if self.belts > 0.003:
            self._belts(ctx, a * self.belts)
        if self.gate > 0.003:
            self._gate(ctx, a * self.gate)
        for i in range(self.n - 1, -1, -1):
            s = i * self.sp - self.advance
            if s < -0.45:
                continue
            fade = float(np.clip(1 + s / 0.45, 0, 1)) if s < 0 else 1.0
            if i == 0:
                fade *= 1 - self.hide_first
            x, y, f = self.place(s)
            if y < self.Y0 - 0.05:
                fade *= self.others
            h = self.H * self.hgt[i]
            phase = (s * 9.0) + self.phi[i]
            bob = 0.006 * math.sin(1.7 * t + self.phi[i]) * (1 - self.walk)
            if self.bag[i]:
                suitcase(ctx, x, y, h, f, a * fade)
            stickman(ctx, x, y, h, self.colour(i), a * fade, face=f, phase=phase,
                     amp=self.walk, shrug=self.shrug if i == 0 else 0.0, bob=bob)

    def _belts(self, ctx, a):
        """A rope at waist height along each lane, behind its people, on posts."""
        ink(ctx, BELT, a)
        ctx.set_line_cap(cairo.LINE_CAP_ROUND)
        for k in range(self.LANES):
            y = self.Y0 - k * self.LS
            x0, x1 = self.XL - 0.2, self.XR + 0.25
            ctx.set_line_width(0.02)
            ctx.move_to(x0, y + 0.2)
            ctx.line_to(x1, y + 0.2)
            ctx.stroke()
            ctx.set_line_width(0.028)
            for px in np.linspace(x0, x1, 7):  # posts
                ctx.move_to(px, y + 0.005)
                ctx.line_to(px, y + 0.215)
                ctx.stroke()

    def _gate(self, ctx, a):
        gx = self.XR + 0.62
        y0 = self.Y0 - 0.06
        _rrect(ctx, gx - 0.2, y0, 0.4, 0.66, 0.05)
        _fill_stroke(ctx, "#E7EBF0", "#7F8B9E", 0.025, a)
        _rrect(ctx, gx - 0.13, y0, 0.26, 0.56, 0.03)
        ink(ctx, "#3E4A5E", a)
        ctx.fill()


class Figures(_View, Layer):
    """A few big stick figures: rows of (x, y, h, colour) in ``self.rows``; tween
    their ``amp`` / ``shrug`` arrays, ``phase`` follows the clock."""

    def __init__(self, clock, rows):
        super().__init__()
        self.clock = clock
        self.rows = [list(r) for r in rows]
        n = len(rows)
        self.amp = np.zeros(n)
        self.shrug = np.zeros(n)
        self.face = np.ones(n)
        self.vis = np.ones(n)
        self.think = 0.0  # added to everyone's shrug: tween it with Breathe

    def paint(self, camera, pixels):
        a = float(self.alpha)
        if a < 0.003:
            return
        ctx = camera.get_cairo_context(pixels)
        self._enter(ctx)
        t = float(self.clock.t)
        for i, (x, y, h, col) in enumerate(self.rows):
            if self.vis[i] < 0.003:
                continue
            stickman(ctx, x, y, h, col, a * self.vis[i], face=int(self.face[i]),
                     phase=t * 6.0, amp=float(self.amp[i]),
                     shrug=min(1.0, float(self.shrug[i]) + float(self.think)),
                     bob=0.012 * h * math.sin(1.6 * t + i))
