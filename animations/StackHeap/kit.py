"""kit.py: the pictures of the stack and heap film.

``StackFrame``  one frame on the call stack: its function, the line it is on, and one
                slot per local name. CPython gives a frame a slot for every local when
                the call starts: a slot is empty (the name is unbound) until a line
                assigns it, and ``del`` empties it again.
``HeapObj``     an object on the heap: its type and address in a header, then its
                body (a list's item slots, a string's characters, a function's
                defaults). Lists wear their reference count.
``Ref``         a reference: a dot where it is held, a curve, an arrowhead on the
                object it points to.
``Term``        a terminal under the code: the command, then what the program printed.
``ByteRow``     eight bytes of memory as hex cells, with what they mean beside them.
``Tower``       a tall stack of frames seen from far away, grown by a ValueTracker
                (scene 4).

Colours: frames are sky blue, each type has its own hue (lists lilac, strings mint,
functions amber, tuples and ints grey), references are light grey, and gold marks what
the narration is talking about.
"""

from __future__ import annotations

import numpy as np
from manimx import *

FRAME_C = SKY
TYPE_C = {"list": LILAC, "str": MINT, "function": AMBER, "tuple": "#AAB3C5", "int": "#AAB3C5"}
REF_C = "#CDD4DF"
DIM = "#59627A"  # an unbound name
FREE_C = "#5D677C"
HEAD_H = 0.62  # a frame's or an object's header
ROW_H = 0.6  # one slot
FRAME_W = 2.6
NAME_FS = 24
ADDR_FS = 16


def hx(a):
    return f"0x{a:x}"


def mono_line(s, fs=NAME_FS, color=INK, **kw):
    return line_txt(s, fs=fs, color=color, font=MONO, **kw)


def slot_dot(color=REF_C):
    return Dot(radius=0.075, color=color).set_z_index(6)


def empty_slot(color=DIM):
    return Circle(radius=0.075, color=color).set_stroke(color, 2).set_fill(opacity=0).set_z_index(6)


# --------------------------------------------------------------------------------- #
# the stack
# --------------------------------------------------------------------------------- #
class StackFrame(VGroup):
    """A frame: header ``func · line n``, then one row per local name.

    ``x0`` is its left edge, ``top`` its top edge. Each row has a hollow ring (the slot
    is empty) and a dot (it holds a reference); ``bind`` / ``unbind`` swap them and light
    or dim the name. Every change is one animation of the frame itself: animating one
    of its parts would split the frame in the scene (``reference/gotchas.md``).
    """

    def __init__(self, func, line, names=(), x0=-1.95, top=2.1, w=FRAME_W):
        super().__init__()
        self.func, self.w, self.x0, self.top = func, w, x0, top
        self.names = list(names)
        h = HEAD_H + (len(names) * ROW_H + 0.12 if names else 0)
        self.box = RoundedRectangle(width=w, height=h, corner_radius=0.12)
        self.box.set_stroke(FRAME_C, 2.5).set_fill(FRAME_C, 0.09)
        self.box.move_to([x0 + w / 2, top - h / 2, 0])
        self.title = mono_line(func, fs=20, color=FRAME_C, weight="BOLD")
        self.title.move_to([x0 + 0.2, top - HEAD_H / 2, 0], aligned_edge=LEFT)
        self.line_no = line
        self.line_lab = self._line_label(line)
        self.add(self.box, self.title, self.line_lab)
        self.rows, self.rings, self.dots, self.held = {}, {}, {}, {}
        if names:
            sep = Line([x0 + 0.08, top - HEAD_H, 0], [x0 + w - 0.08, top - HEAD_H, 0])
            sep.set_stroke(FRAME_C, 1.5, opacity=0.45)
            self.add(sep)
        for i, n in enumerate(names):
            y = top - HEAD_H - (i + 0.5) * ROW_H - 0.06
            lab = mono_line(n, fs=NAME_FS, color=DIM)
            lab.move_to([x0 + 0.25, y, 0], aligned_edge=LEFT)
            ring = empty_slot().move_to([x0 + w - 0.3, y, 0])
            dot = slot_dot().move_to(ring).set_fill(opacity=0)
            self.rows[n], self.rings[n], self.dots[n] = lab, ring, dot
            self.add(lab, ring, dot)
        self.h = h

    def _line_label(self, line):
        lab = line_txt(f"line {line}", fs=18, color=MUTED)
        lab.move_to([self.x0 + self.w - 0.2, self.top - HEAD_H / 2, 0], aligned_edge=RIGHT)
        return lab

    @property
    def foot(self):
        return self.top - self.h

    def slot_at(self, name):
        return self.rings[name].get_center()

    def goto(self, line, rt=0.35):
        """The frame moves on to ``line``: the old number leaves, the new one arrives."""
        old, new = self.line_lab, self._line_label(line)
        new.body.set_fill(opacity=0)
        self.add(new)
        self.line_lab, self.line_no = new, line
        y0 = new.get_y()

        def upd(m, a):
            a1, a2 = min(1, a / 0.5), max(0, (a - 0.4) / 0.6)
            old.body.set_fill(opacity=1 - a1)
            old.set_y(y0 + 0.14 * a1)
            new.body.set_fill(opacity=a2)
            new.set_y(y0 - 0.14 * (1 - a2))

        def done(m):
            m.remove(old)

        return Succession(UpdateFromAlphaFunc(self, upd, run_time=rt), Do(lambda: done(self)))

    def _swap(self, name, on, rt):
        lab, ring, dot = self.rows[name], self.rings[name], self.dots[name]
        c0, c1 = (DIM, INK) if on else (INK, DIM)
        c0, c1 = ManimColor(c0), ManimColor(c1)

        def upd(m, a):
            k = a if on else 1 - a
            lab.body.set_color(interpolate_color(c0, c1, a))
            ring.set_stroke(opacity=1 - k)
            dot.set_fill(opacity=k)

        return UpdateFromAlphaFunc(self, upd, run_time=rt)

    def bind(self, name, target_pt, rt=0.6, color=REF_C, bend=None, path=None):
        """``name = ...``: the slot fills, the name lights, and a reference is drawn to
        ``target_pt``. Returns ``(animation, ref)``."""
        ref = Ref(self.slot_at(name), target_pt, color=color, bend=bend, path=path)
        self.held[name] = ref
        return AnimationGroup(self._swap(name, True, rt * 0.4), ref.draw(rt)), ref

    def unbind(self, name, rt=0.5):
        """``del name``: the reference goes, the slot empties, the name dims."""
        ref = self.held.pop(name)
        return AnimationGroup(ref.vanish(rt), self._swap(name, False, rt))


class CompactFrame(VGroup):
    """A frame drawn on one line, ``func  name  o``: for a deep stack (scene 4)."""

    def __init__(self, func, name, x0, top, w=FRAME_W, color=FRAME_C):
        super().__init__()
        self.x0, self.top, self.w = x0, top, w
        self.box = RoundedRectangle(width=w, height=HEAD_H, corner_radius=0.1)
        self.box.set_stroke(color, 2.5).set_fill(color, 0.1).move_to([x0 + w / 2, top - HEAD_H / 2, 0])
        self.row_y = top - HEAD_H / 2
        self.title = mono_line(func, fs=20, color=color, weight="BOLD").move_to([x0 + 0.2, self.row_y, 0],
                                                                               aligned_edge=LEFT)
        self.name_lab = mono_line(name, fs=NAME_FS, color=INK).move_to([x0 + w - 0.75, self.row_y, 0],
                                                                       aligned_edge=RIGHT)
        self.dot = slot_dot().move_to([x0 + w - 0.3, self.row_y, 0])
        self.add(self.box, self.title, self.name_lab, self.dot)

    def slot_pt(self):
        return self.dot.get_center()


def frame_stack(specs, x0=-1.95, top=2.1, gap=0.14, w=FRAME_W):
    """Frames from the oldest (top) to the newest (bottom), as a traceback prints them:
    ``specs`` is ``[(func, line, names), ...]``."""
    out, y = [], top
    for func, line, names in specs:
        f = StackFrame(func, line, names, x0=x0, top=y, w=w)
        out.append(f)
        y = f.foot - gap
    return out


# --------------------------------------------------------------------------------- #
# the heap
# --------------------------------------------------------------------------------- #
class HeapObj(VGroup):
    """An object: header ``type  0xaddress``, then its body.

    ``kind`` "list" / "tuple": ``slots`` item slots, one per row (``slot_pt(i)`` is where
    a reference leaves, at the right edge); "str" / "int": ``value``; "function":
    ``value`` (its name) and a ``__defaults__`` slot.
    """

    def __init__(self, kind, addr, x0, top, w=2.3, value=None, slots=0, room=None, show_addr=True,
                 addr_color=MUTED, slot_side=RIGHT, defaults_label="__defaults__", kind_fs=20, addr_below=False,
                 body_fs=18):
        super().__init__()
        self.kind, self.x0, self.top, self.w = kind, x0, top, w
        self.side = 1 if slot_side is RIGHT or np.allclose(slot_side, RIGHT) else -1
        self.hue = TYPE_C[kind]  # not ``color``: that is a Manim property (it repaints)
        self.nslots = slots
        self.room = room if room is not None else slots
        self.addr = addr
        body_h = self._body_h()
        self.head_h = HEAD_H + (0.36 if addr_below else 0)  # the address on a second header line
        h = self.head_h + body_h
        self.box = self._box(h)
        self.kind_lab = line_txt(kind, fs=kind_fs, color=self.hue, weight="BOLD")
        self.kind_lab.move_to([x0 + 0.2, top - HEAD_H / 2, 0], aligned_edge=LEFT)
        self.addr_lab = None
        if show_addr and addr is not None:
            self.addr_lab = mono_line(hx(addr), fs=ADDR_FS, color=addr_color)
            if addr_below:
                self.addr_lab.move_to([x0 + 0.2, top - HEAD_H + 0.06, 0], aligned_edge=LEFT)
            else:
                self.addr_lab.move_to([x0 + w - 0.18, top - HEAD_H / 2, 0], aligned_edge=RIGHT)
        self.add(self.box, self.kind_lab)
        if self.addr_lab is not None:
            self.add(self.addr_lab)
        self.idx, self.slot_dots, self.value_lab = [], [], None
        if kind in ("list", "tuple"):
            for i in range(slots):
                self._add_slot_parts(i)
        elif kind in ("str", "int"):
            s = f'"{value}"' if kind == "str" else str(value)
            self.value_lab = mono_line(s, fs=NAME_FS, color=INK)
            self.value_lab.move_to([x0 + 0.22, top - HEAD_H - body_h / 2 + 0.02, 0], aligned_edge=LEFT)
            self.add(self.value_lab)
        elif kind == "function":
            self.value_lab = mono_line(defaults_label, fs=body_fs, color=INK)
            y = top - self.head_h - body_h / 2
            if self.side > 0:
                self.value_lab.move_to([x0 + 0.22, y, 0], aligned_edge=LEFT)
                d = slot_dot().move_to([x0 + w - 0.3, y, 0])
            else:  # the reference leaves on the left: the label moves right of the dot
                d = slot_dot().move_to([x0 + 0.3, y, 0])
                self.value_lab.move_to([x0 + 0.55, y, 0], aligned_edge=LEFT)
            self.slot_dots.append(d)
            self.add(self.value_lab, d)
        self.refs_badge = None

    # geometry -------------------------------------------------------------------- #
    def _body_h(self):
        if self.kind in ("list", "tuple"):
            return max(self.nslots, 1 if self.kind == "tuple" else 0) * ROW_H + (0.1 if self.nslots else 0.12)
        return 0.6

    def _box(self, h):
        b = RoundedRectangle(width=self.w, height=h, corner_radius=0.12)
        b.set_stroke(self.hue, 2.5).set_fill(self.hue, 0.1)
        b.move_to([self.x0 + self.w / 2, self.top - h / 2, 0])
        return b

    def row_y(self, i):
        return self.top - HEAD_H - (i + 0.5) * ROW_H - 0.04

    def _add_slot_parts(self, i):
        y = self.row_y(i)
        lab = mono_line(f"[{i}]", fs=17, color=MUTED)
        if self.side > 0:  # the index on the left, the reference leaves on the right
            lab.move_to([self.x0 + 0.22, y, 0], aligned_edge=LEFT)
            d = slot_dot().move_to([self.x0 + self.w - 0.3, y, 0])
        else:
            lab.move_to([self.x0 + self.w - 0.22, y, 0], aligned_edge=RIGHT)
            d = slot_dot().move_to([self.x0 + 0.3, y, 0])
        self.idx.append(lab)
        self.slot_dots.append(d)
        self.add(lab, d)
        return lab, d

    @property
    def h(self):
        return self.box.height

    def anchor(self, dy=0.0):
        """Where a reference to this object lands: the left end of its header."""
        return np.array([self.x0, self.top - HEAD_H / 2 + dy, 0])

    def anchor_right(self, dy=0.0):
        return np.array([self.x0 + self.w, self.top - HEAD_H / 2 + dy, 0])

    def anchor_top(self, dx=0.5):
        return np.array([self.x0 + dx, self.top, 0])

    def slot_pt(self, i):
        return self.slot_dots[i].get_center()

    # changes ------------------------------------------------------------------------ #
    def grow_slot(self, rt=0.5):
        """``append``: the list grows one row, as one animation of the object."""
        self.nslots += 1
        h0 = self.box.height
        h1 = HEAD_H + self._body_h()
        lab, d = self._add_slot_parts(self.nslots - 1)
        lab.body.set_fill(opacity=0)
        d.set_fill(opacity=0)
        obj = self

        def upd(m, a):
            k = rate_functions.smooth(min(1, a / 0.7))
            obj.box.become(obj._box(h0 + (h1 - h0) * k))
            f = max(0, (a - 0.45) / 0.55)
            lab.body.set_fill(opacity=f)
            d.set_fill(opacity=f)

        return UpdateFromAlphaFunc(self, upd, run_time=rt)

    def badge(self, n, color=GOLD):
        """The reference count, on a tab above the box's right end."""
        b = pill(f"refs {n}", color, fs=17, fill=0.2, weight="BOLD")
        b.move_to([self.x0 + 0.12 + b.width / 2, self.top + b.height / 2 - 0.04, 0]).set_z_index(7)
        return b

    def show_refs(self, n):
        self.refs_badge = self.badge(n)
        return FadeIn(self.refs_badge, shift=DOWN * 0.08)

    def set_refs(self, n, rt=0.5, color=GOLD):
        """The count changes: the old tab leaves upwards, then the new one drops in.
        Returns the animation (top-level mobjects only)."""
        old = self.refs_badge
        new = self.badge(n, color=color)
        self.refs_badge = new
        return AnimationGroup(FadeOut(old, shift=UP * 0.15, run_time=rt * 0.45),
                              Succession(Wait(rt * 0.4), FadeIn(new, shift=DOWN * 0.12, run_time=rt * 0.6)))


# --------------------------------------------------------------------------------- #
# references
# --------------------------------------------------------------------------------- #
def _bezier(p, q, bend):
    """Leave ``p`` and reach ``q`` horizontally, in the direction of travel."""
    p, q = np.array(p, float), np.array(q, float)
    d = max(0.35, abs(q[0] - p[0]) * 0.5) if bend is None else bend
    k = 1.0 if q[0] >= p[0] else -1.0
    return [p, p + RIGHT * d * k, q - RIGHT * d * k, q]


class Ref(VGroup):
    """A reference: a smooth curve from ``p`` (the slot that holds it) to ``q`` (the
    object), leaving and arriving horizontally, with an arrowhead at ``q``.
    ``path=[...]`` gives an orthogonal route instead (a list that refers to itself)."""

    def __init__(self, p, q, color=REF_C, bend=None, path=None, sw=3.2):
        super().__init__()
        if path is not None:
            curve = VMobject().set_points_as_corners([np.array(x, float) for x in path])
            end_dir = np.array(path[-1], float) - np.array(path[-2], float)
        else:
            a, b, c, d = _bezier(p, q, bend)
            curve = CubicBezier(a, b, c, d)
            end_dir = d - c
        curve.set_stroke(color, sw).set_fill(opacity=0)
        end = curve.get_end()
        u = end_dir / (np.linalg.norm(end_dir) or 1)
        tip_len = 0.2
        base = end - u * tip_len
        nrm = np.array([-u[1], u[0], 0])
        tip = Polygon(end, base + nrm * 0.1, base - nrm * 0.1).set_stroke(color, 1).set_fill(color, 1)
        # stop the line under the tip, so the tip's point stays sharp
        curve.pointwise_become_partial(curve, 0, 1 - min(0.5, (tip_len * 0.6) / max(curve_length(curve), 0.01)))
        self.curve, self.tip = curve, tip
        self.add(curve, tip)
        self.set_z_index(4)

    def draw(self, rt=0.6):
        return Succession(Create(self.curve, run_time=rt * 0.8, rate_func=rate_functions.ease_in_out_sine),
                          FadeIn(self.tip, scale=0.4, run_time=rt * 0.2))

    def vanish(self, rt=0.5):
        return FadeOut(self, run_time=rt)


def curve_length(c, n=24):
    pts = np.array([c.point_from_proportion(t) for t in np.linspace(0, 1, n)])
    return float(np.sum(np.linalg.norm(np.diff(pts, axis=0), axis=1)))


# --------------------------------------------------------------------------------- #
# the terminal and the memory dump
# --------------------------------------------------------------------------------- #
class Term(VGroup):
    """A terminal: a dark window with the command. Output lines are separate mobjects
    (``line(i, s)``): added to the scene one by one, never into this group."""

    ADV = 0.0083  # Menlo advances this many units per character per point

    def __init__(self, command, x0, top, w, rows=2, fs=18):
        super().__init__()
        self.x0, self.top, self.w, self.fs = x0, top, w, fs
        self.pitch = fs * 0.0215
        h = 0.2 + (rows + 1) * self.pitch + 0.18
        self.bg = RoundedRectangle(width=w, height=h, corner_radius=0.14)
        self.bg.set_stroke(FAINT, 2).set_fill(CODE_BG, 1).move_to([x0 + w / 2, top - h / 2, 0])
        self.prompt = mono_line(f"$ {command}", fs=fs, color=MUTED)
        self.prompt.move_to([x0 + 0.25, top - 0.2 - self.pitch / 2, 0], aligned_edge=LEFT)
        self.add(self.bg, self.prompt)

    def line(self, i, s, color=INK, fs=None):
        """Output row ``i``. Leading spaces are kept as a shift (Pango would drop them)."""
        fs = fs or self.fs
        lead = len(s) - len(s.lstrip(" "))
        m = mono_line(s.lstrip(" "), fs=fs, color=color)
        m.move_to([self.x0 + 0.25 + lead * self.ADV * fs, self.prompt.get_y() - (i + 1) * self.pitch, 0],
                  aligned_edge=LEFT)
        return clamp_width(m, self.w - 0.4, about_edge=LEFT)


class ByteRow(VGroup):
    """Eight bytes of memory: an offset, eight hex cells, and (later) their meaning."""

    CELL_W, CELL_H, GAP = 0.6, 0.46, 0.07

    def __init__(self, offset, data, x0, y, fs=23):
        super().__init__()
        self.off = mono_line(f"+{offset}", fs=18, color=MUTED).move_to([x0, y, 0], aligned_edge=LEFT)
        self.cells, self.digits = VGroup(), VGroup()
        cx = x0 + 0.68
        for k, b in enumerate(data):
            r = RoundedRectangle(width=self.CELL_W, height=self.CELL_H, corner_radius=0.06)
            r.set_stroke(FAINT, 1.5).set_fill(PANEL, 1).set_z_index(1)
            r.move_to([cx + self.CELL_W / 2 + k * (self.CELL_W + self.GAP), y, 0])
            d = mono_line(f"{b:02x}", fs=fs, color=INK if b else MUTED).move_to(r).set_z_index(2)
            self.cells.add(r)
            self.digits.add(d)
        self.add(self.off, self.cells, self.digits)
        self.cells_right = self.cells[-1].get_right()[0]
        self.row_y = y

    def tint(self, color, op=0.3):
        return AnimationGroup(*[c.animate.set_fill(color, op).set_stroke(color, 2) for c in self.cells])


# --------------------------------------------------------------------------------- #
# a deep stack, from far away
# --------------------------------------------------------------------------------- #
class Tower(VGroup):
    """``depth`` frames drawn as slices of one column: from ``top`` down, ``unit`` per
    frame. Grows with ``depth`` (a ValueTracker)."""

    def __init__(self, count, x0, top, w, unit, color=FRAME_C):
        super().__init__()  # not ``depth``: a Manim attribute
        self.count, self.x0, self.top, self.w, self.unit, self.hue = count, x0, top, w, unit, color
        self.body = Rectangle(width=w, height=0.01)
        self.add(self.body)
        self.add_updater(lambda m: m._refresh(), call_updater=True)

    def _refresh(self):
        d = max(self.count.get_value(), 0.0)
        h = max(d * self.unit, 0.004)
        new = Rectangle(width=self.w, height=h).set_stroke(self.hue, 2.5).set_fill(self.hue, 0.22)
        new.move_to([self.x0 + self.w / 2, self.top - h / 2, 0])
        self.body.become(new)

    def bottom(self):
        return self.top - max(self.count.get_value(), 0.0) * self.unit


class Dimmer:
    """Scale the opacity of a whole mobject family, from its opacities as they are now:
    ``Dimmer(m).set(0.3)``; ``anim(0.3, 1, rt)`` lights it back up (one animation of
    ``m`` itself). Strokes and fills keep their own proportions."""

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


class CountChart(VGroup):
    """The reference count at one address, line by line: a step chart drawn as the
    program runs. ``lines`` are the program lines on the x axis; ``step(i, value)``
    returns the animation that extends the line to column ``i``."""

    def __init__(self, lines, x0, x1, y0, y1, top=2, title=""):
        super().__init__()
        self.cols = list(lines)
        self.x0, self.x1, self.y0, self.y1, self.vmax = x0, x1, y0, y1, top
        self.dx = (x1 - x0) / (len(self.cols) - 1)
        axis = Line([x0 - 0.15, y0, 0], [x1 + 0.15, y0, 0]).set_stroke(FAINT, 2)
        self.add(axis)
        for v in range(top + 1):
            y = self.Y(v)
            if v:
                self.add(DashedLine([x0 - 0.15, y, 0], [x1 + 0.15, y, 0], dash_length=0.06).set_stroke(FAINT, 1.2))
            self.add(line_txt(str(v), fs=16, color=MUTED).move_to([x0 - 0.3, y, 0], aligned_edge=RIGHT))
        for i, ln in enumerate(self.cols):
            self.add(line_txt(f"{ln}", fs=16, color=MUTED).move_to([self.X(i), y0 - 0.24, 0]))
        lab = line_txt("line", fs=16, color=MUTED).move_to([x1 + 0.3, y0 - 0.24, 0], aligned_edge=LEFT)
        self.add(lab)
        if title:
            self.add(line_txt(title, fs=17, color=MUTED).move_to([x0 - 0.45, y1 + 0.28, 0], aligned_edge=LEFT))
        self.last = None

    def X(self, i):
        return self.x0 + i * self.dx

    def Y(self, v):
        return self.y0 + (self.y1 - self.y0) * v / self.vmax

    def step(self, i, v, color, rt=0.5, start=False):
        """The count is ``v`` from column ``i`` on: a riser, then a dot."""
        p = np.array([self.X(i), self.Y(v), 0])
        dot = Dot(p, radius=0.07, color=color).set_z_index(3)
        if start or self.last is None:
            self.last = (p, color)
            return FadeIn(dot, scale=0.5, run_time=rt)
        q, c0 = self.last
        seg = VMobject().set_points_as_corners([q, [p[0], q[1], 0], p]).set_stroke(color, 4)
        self.last = (p, color)
        return Succession(Create(seg, run_time=rt * 0.75), FadeIn(dot, scale=0.5, run_time=rt * 0.25))

    def end(self, color=BAD):
        """The object is freed here: a cross on the last point."""
        p, _ = self.last
        self.last = None
        return FadeIn(make_cross(color=color, sw=5, scale=0.55).move_to(p).set_z_index(4), scale=1.4)
