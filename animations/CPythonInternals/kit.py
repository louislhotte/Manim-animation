"""kit.py: the pictures of the CPython film.

Small pieces, each drawn the same way in every scene that uses it:

``Cells``       a strip of cells, across or down: bytes, an array's slots, a value
                stack, a hash table's index
``Grid``        many small squares: the pages of a stack, the pools of an arena, the
                blocks of a pool
``Tile``        a named box with a second line (a process and its pid, a state)
``Region``      one region of an address space
``Node``        a node of a syntax tree; ``edge`` joins two
``Listing``     bytecode as ``dis`` prints it, with a bar on the instruction that runs
``FrameBox``    a frame: its local variables and its stack of values
``ObjBox``      an object: its type and address, then whatever it holds
``StepChart``   a value that changes line by line (a reference count)
``TimeBars``    bars on a time axis that are drawn as a clock passes them (threads
                taking turns, requests waiting)
``HBar``        one measured bar with its label and its value

Colours: the process and its threads are sky blue, the kernel amber, objects lilac
(lists), mint (strings, ints) and grey; gold marks what the narration is on.
"""

from __future__ import annotations

import numpy as np
from manimx import *

PROC_C = SKY  # a process, a frame, a thread
KERN_C = AMBER  # the kernel's side
OBJ_C = LILAC  # a container object
VAL_C = MINT  # a value: an int, a string
CODE_C = "#AAB3C5"  # bytecode, bytes
DIM = "#59627A"
HEAD_H = 0.56
ADV = 0.0083  # Menlo: units per character per point


def ms(x):
    """A duration in seconds, as a reader wants it: 2.36 s, 0.11 s."""
    return f"{x:.2f} s"


def ns(x):
    """Nanoseconds as a reader wants them: 8 ns, 241 µs, 5.2 ms."""
    if x < 1e3:
        return f"{x:.0f} ns"
    if x < 1e6:
        return f"{x / 1e3:.0f} µs"
    return f"{x / 1e6:.1f} ms"


def size(kb):
    """Kilobytes as a reader wants them: 64 KB, 16 MB, 466 GB."""
    if kb < 1024:
        return f"{kb:.0f} KB"
    if kb < 1024 * 1024:
        return f"{kb / 1024:.0f} MB"
    return f"{kb / 1024 / 1024:.0f} GB"


def left_at(m, x, y):
    return m.move_to([x, y, 0], aligned_edge=LEFT)


def right_at(m, x, y):
    return m.move_to([x, y, 0], aligned_edge=RIGHT)


def rbox(w, h, color, fill=0.1, sw=2.5, r=0.12):
    return RoundedRectangle(width=w, height=h, corner_radius=min(r, h / 2.2, w / 2.2)).set_stroke(color, sw).set_fill(
        color, fill)


def val(s, color=VAL_C, fs=20, w=None, h=0.44):
    """A value in transit: a small filled chip."""
    t = mono_line(str(s), fs=fs, color=INK)
    b = rbox(max(0.56, t.width + 0.3) if w is None else w, h, color, fill=0.28, sw=2, r=0.1)
    t.move_to(b)
    g = VGroup(b, t)
    g.box, g.label = b, t
    return g


def tag(s, color, fs=17, fill=0.18):
    """A small label on a tab (a count, a state)."""
    return pill(s, color, fs=fs, fill=fill, weight="BOLD")


def swap(old, new, rt=0.5, shift=UP * 0.12):
    """``old`` leaves, then ``new`` arrives in its place (never the two at once)."""
    return AnimationGroup(FadeOut(old, shift=shift, run_time=rt * 0.45),
                          Succession(Wait(rt * 0.4), FadeIn(new, shift=shift, run_time=rt * 0.6)))


# --------------------------------------------------------------------------------- #
# cells and grids
# --------------------------------------------------------------------------------- #
class Cells(VGroup):
    """``n`` cells in a row from ``(x0, y)`` (left edge, middle), or in a column from
    ``(x0, y)`` (left edge, top) with ``down=True``. ``pos(i)`` is a cell's centre."""

    def __init__(self, n, x0, y, w=0.6, h=0.46, gap=0.07, down=False, stroke=FAINT, fill=PANEL, sw=1.5, r=0.06):
        super().__init__()
        self.n, self.x0, self.y, self.w, self.h, self.gap, self.down = n, x0, y, w, h, gap, down
        for i in range(n):
            c = RoundedRectangle(width=w, height=h, corner_radius=r).set_stroke(stroke, sw).set_fill(fill, 1)
            c.move_to(self.pos(i)).set_z_index(1)
            self.add(c)

    def pos(self, i):
        if self.down:
            return np.array([self.x0 + self.w / 2, self.y - self.h / 2 - i * (self.h + self.gap), 0])
        return np.array([self.x0 + self.w / 2 + i * (self.w + self.gap), self.y, 0])

    @property
    def x1(self):
        return self.x0 + (self.w if self.down else self.n * (self.w + self.gap) - self.gap)

    @property
    def bottom(self):
        return self.y - (self.n * (self.h + self.gap) - self.gap if self.down else self.h / 2)

    def text(self, i, s, fs=20, color=INK):
        return mono_line(str(s), fs=fs, color=color).move_to(self.pos(i)).set_z_index(2)

    def tint(self, idx, color, op=0.3):
        """Recolour some cells: one animation per cell (they are siblings, not parents)."""
        return AnimationGroup(*[self[i].animate.set_fill(color, op).set_stroke(color, 2) for i in idx])


class Grid(VGroup):
    """``rows * cols`` small squares, left to right, top to bottom. One mobject: it is
    faded in whole; ``mark(i, ...)`` makes a separate square to put on top of one."""

    def __init__(self, rows, cols, x0, top, cell=0.06, gap=0.014, stroke=FAINT, fill=PANEL, sw=0.8, fill_op=1.0):
        super().__init__()
        self.rows, self.cols, self.x0, self.top, self.cell, self.gap = rows, cols, x0, top, cell, gap
        for i in range(rows * cols):
            self.add(Square(side_length=cell).set_stroke(stroke, sw).set_fill(fill, fill_op).move_to(self.pos(i)))

    def pos(self, i):
        r, c = divmod(i, self.cols)
        p = self.cell + self.gap
        return np.array([self.x0 + self.cell / 2 + c * p, self.top - self.cell / 2 - r * p, 0])

    @property
    def w(self):
        return self.cols * (self.cell + self.gap) - self.gap

    @property
    def h(self):
        return self.rows * (self.cell + self.gap) - self.gap

    def mark(self, i, color, op=1.0, grow=1.0):
        return Square(side_length=self.cell * grow).set_stroke(color, 1).set_fill(color, op).move_to(
            self.pos(i)).set_z_index(3)


# --------------------------------------------------------------------------------- #
# 1 · a process
# --------------------------------------------------------------------------------- #
class Tile(VGroup):
    """A box with a name and a second, smaller line under it. ``rename`` changes the
    name in place (one animation of the tile itself)."""

    def __init__(self, name, sub, x, y, w=1.9, h=1.0, color=PROC_C, fs=20, sub_fs=16):
        super().__init__()
        self.w, self.h, self.hue, self.fs = w, h, color, fs
        self.box = rbox(w, h, color).move_to([x, y, 0])
        self.lift = 0.2 if sub else 0.0  # the name sits above the second line
        self.name_lab = self._name(name)
        self.add(self.box, self.name_lab)
        self.sub = None
        if sub:
            self.sub = mono_line(sub, fs=sub_fs, color=MUTED).move_to(self.box.get_center() + DOWN * 0.2)
            self.add(self.sub)

    def _name(self, name):
        m = mono_line(name, fs=self.fs, color=self.hue, weight="BOLD")
        clamp_width(m, self.w - 0.24)
        return m.move_to(self.box.get_center() + UP * self.lift)

    def rename(self, name, rt=0.7):
        old, new = self.name_lab, self._name(name)
        new.body.set_fill(opacity=0)
        self.add(new)
        self.name_lab = new

        def upd(m, a):
            old.body.set_fill(opacity=1 - min(1.0, a / 0.45))
            new.body.set_fill(opacity=max(0.0, (a - 0.55) / 0.45))

        return Succession(UpdateFromAlphaFunc(self, upd, run_time=rt), Do(lambda: self.remove(old)))


class Region(VGroup):
    """One region of an address space: a band with its name on the left and how much
    of it is mapped on the right. ``fill_to(share)`` gives the part that is in RAM."""

    def __init__(self, name, note, x0, y0, w, h, color, dashed=False, fs=20):
        super().__init__()
        self.x0, self.y0, self.w, self.h, self.hue = x0, y0, w, h, color
        band = rbox(w, h, color, fill=0.0 if dashed else 0.1, sw=2 if dashed else 2.5, r=0.1)
        band.move_to([x0 + w / 2, y0 + h / 2, 0])
        self.band = DashedVMobject(band, num_dashes=46, dashed_ratio=0.55) if dashed else band
        self.name_lab = left_at(line_txt(name, fs=fs, color=color, weight="BOLD"), x0 + 0.18, y0 + h / 2)
        self.note = right_at(mono_line(note, fs=16, color=MUTED), x0 + w - 0.16, y0 + h / 2)
        self.add(self.band, self.name_lab, self.note)

    def in_ram(self, share, min_w=0.05):
        """The share of this region that is resident: a brighter slab from its left."""
        w = max(min_w, (self.w - 0.08) * share)
        return Rectangle(width=w, height=self.h - 0.08).set_stroke(width=0).set_fill(self.hue, 0.45).move_to(
            [self.x0 + 0.04 + w / 2, self.y0 + self.h / 2, 0]).set_z_index(-1)

    @property
    def right(self):
        return np.array([self.x0 + self.w, self.y0 + self.h / 2, 0])

    @property
    def top(self):
        return self.y0 + self.h


# --------------------------------------------------------------------------------- #
# 2 · compiling
# --------------------------------------------------------------------------------- #
class Node(VGroup):
    """A node of the syntax tree: its class, and (smaller) what it holds."""

    def __init__(self, kind, what, x, y, color=LILAC, w=None):
        super().__init__()
        k = line_txt(kind, fs=20, color=color, weight="BOLD")
        parts = [k]
        if what:
            parts.append(mono_line(what, fs=20, color=INK))
        inner = VGroup(*parts).arrange(RIGHT, buff=0.16)
        self.box = rbox((inner.width + 0.44) if w is None else w, 0.56, color, fill=0.12, sw=2.2, r=0.14)
        self.box.move_to([x, y, 0])
        inner.move_to(self.box)
        self.add(self.box, inner)

    @property
    def top(self):
        return self.box.get_top()

    @property
    def foot(self):
        return self.box.get_bottom()


def edge(a, b, label=None, color=MUTED):
    """A branch from node ``a`` down to node ``b``, with the field's name on it."""
    ln = Line(a.foot, b.top).set_stroke(color, 2.2)
    if label is None:
        return ln
    t = plate(line_txt(label, fs=16, color=MUTED), pad_x=0.06, pad_y=0.0, op=1.0).move_to(ln.get_center())
    return VGroup(ln, t)


class Instr(VGroup):
    """One instruction: its name, then what it works on."""

    def __init__(self, op, arg, x0, y, fs=18, color=INK, arg_x=None):
        super().__init__()
        self.op = left_at(mono_line(op, fs=fs, color=color), x0, y)
        self.add(self.op)
        self.arg = None
        if arg:
            ax = self.op.get_right()[0] + 0.25 if arg_x is None else arg_x
            self.arg = left_at(mono_line(arg, fs=fs, color=MUTED), ax, y)
            self.add(self.arg)


# --------------------------------------------------------------------------------- #
# 3 · the loop
# --------------------------------------------------------------------------------- #
class Listing(VGroup):
    """A function's bytecode, as ``dis`` prints it: the source line (where one starts),
    a jump label, the instruction, its argument. ``bar(i)`` is the highlight for row i;
    ``rename(i, name)`` rewrites an instruction in place."""

    def __init__(self, instrs, x0, top, pitch=0.335, fs=17, w=6.1):
        super().__init__()
        self.x0, self.top, self.pitch, self.fs, self.w = x0, top, pitch, fs, w
        self.instrs = instrs
        self.h = len(instrs) * pitch + 0.3
        self.bg = RoundedRectangle(width=w, height=self.h, corner_radius=0.14).set_stroke(FAINT, 2).set_fill(CODE_BG, 1)
        self.bg.move_to([x0 + w / 2, top - self.h / 2, 0]).set_z_index(-2)
        self.add(self.bg)
        self.op_x = x0 + 1.06
        self.arg_x = self.op_x + 33 * ADV * fs + 0.18  # after the longest name there is
        self.ops, self.args = [], []
        for i, ins in enumerate(instrs):
            y = self.row_y(i)
            if ins["starts_line"]:
                self.add(right_at(mono_line(str(ins["line"]), fs=fs - 2, color=DIM), x0 + 0.5, y))
            if ins["label"]:
                self.add(left_at(mono_line(f"L{ins['label']}", fs=fs - 2, color=GOLD), x0 + 0.64, y))
            op = left_at(mono_line(ins["op"], fs=fs, color=INK), self.op_x, y)
            self.ops.append(op)
            self.add(op)
            arg = None
            if ins["arg"]:
                arg = left_at(mono_line(ins["arg"], fs=fs, color=MUTED), self.arg_x, y)
                self.add(arg)
            self.args.append(arg)
        self.index = {ins["offset"]: i for i, ins in enumerate(instrs)}

    def row_y(self, i):
        return self.top - 0.15 - (i + 0.5) * self.pitch

    def bar(self, i, color=GOLD, op=0.2):
        r = RoundedRectangle(width=self.w - 0.3, height=self.pitch - 0.02, corner_radius=0.07)
        r.set_stroke(width=0).set_fill(color, op).move_to([self.x0 + self.w / 2, self.row_y(i), 0]).set_z_index(-1)
        return r

    def rename(self, i, name, color=GOLD, rt=0.6):
        """Instruction ``i`` is rewritten: the old name leaves, the new one arrives."""
        old = self.ops[i]
        new = left_at(mono_line(name, fs=self.fs, color=color), self.op_x, self.row_y(i))
        new.body.set_fill(opacity=0)
        self.add(new)
        self.ops[i] = new

        def upd(m, a):
            old.body.set_fill(opacity=1 - min(1.0, a / 0.45))
            new.body.set_fill(opacity=max(0.0, (a - 0.5) / 0.5))

        return Succession(UpdateFromAlphaFunc(self, upd, run_time=rt), Do(lambda: self.remove(old)))


class FrameBox(VGroup):
    """A frame: on the left its local variables (one slot each), on the right its stack
    of values, drawn bottom up. ``slot(name)`` and ``stack_at(k)`` are where a value
    sits."""

    def __init__(self, func, names, depth, x0, top, w=6.3, row=0.62):
        super().__init__()
        self.x0, self.top, self.w, self.row, self.depth = x0, top, w, row, depth
        rows = max(len(names), depth)
        self.h = HEAD_H + rows * row + 0.5
        self.box = rbox(w, self.h, PROC_C, fill=0.07).move_to([x0 + w / 2, top - self.h / 2, 0])
        self.title = left_at(mono_line(f"frame of {func}", fs=19, color=PROC_C, weight="BOLD"), x0 + 0.22,
                             top - HEAD_H / 2)
        self.add(self.box, self.title)
        y0 = top - HEAD_H - 0.34
        self.locals_lab = left_at(line_txt("local variables", fs=16, color=MUTED), x0 + 0.22, y0 + 0.08)
        self.stack_lab = left_at(line_txt("stack of values", fs=16, color=MUTED), x0 + w - 2.25, y0 + 0.08)
        self.add(self.locals_lab, self.stack_lab)
        self.names, self.slots = {}, {}
        for i, n in enumerate(names):
            y = y0 - 0.36 - i * row
            lab = left_at(mono_line(n, fs=21, color=INK), x0 + 0.3, y)
            slot = RoundedRectangle(width=1.5, height=row - 0.14, corner_radius=0.08).set_stroke(FAINT, 1.5).set_fill(
                PANEL, 1).move_to([x0 + 2.25, y, 0])
            self.names[n], self.slots[n] = lab, slot
            self.add(lab, slot)
        self.cells = []
        for k in range(depth):  # the bottom of the stack is the lowest cell
            y = y0 - 0.36 - (depth - 1 - k) * row
            c = RoundedRectangle(width=1.9, height=row - 0.14, corner_radius=0.08).set_stroke(FAINT, 1.5).set_fill(
                PANEL, 1).move_to([x0 + w - 1.3, y, 0])
            self.cells.append(c)
            self.add(c)

    def slot(self, name):
        return self.slots[name].get_center()

    def stack_at(self, k):
        return self.cells[k].get_center()


# --------------------------------------------------------------------------------- #
# 4, 5 · objects
# --------------------------------------------------------------------------------- #
class ObjBox(VGroup):
    """An object: a header with its type and (optionally) its address, then a body
    ``body_h`` tall for whatever it holds. ``anchor`` is where a reference lands."""

    def __init__(self, kind, addr, x0, top, w, body_h=0.62, color=OBJ_C, fs=19):
        super().__init__()
        self.x0, self.top, self.w, self.hue, self.body_h = x0, top, w, color, body_h
        self.box = self._box(HEAD_H + body_h)
        self.kind = left_at(line_txt(kind, fs=fs, color=color, weight="BOLD"), x0 + 0.18, top - HEAD_H / 2)
        self.add(self.box, self.kind)
        self.addr = None
        if addr is not None:
            self.addr = right_at(mono_line(hx(addr), fs=16, color=MUTED), x0 + w - 0.16, top - HEAD_H / 2)
            self.add(self.addr)
        self.badge = None

    def _box(self, h):
        return rbox(self.w, h, self.hue).move_to([self.x0 + self.w / 2, self.top - h / 2, 0])

    @property
    def h(self):
        return self.box.height

    @property
    def mid_y(self):
        return self.top - HEAD_H - self.body_h / 2

    @property
    def anchor(self):
        return np.array([self.x0, self.top - HEAD_H / 2, 0])

    @property
    def anchor_right(self):
        return np.array([self.x0 + self.w, self.top - HEAD_H / 2, 0])

    def count(self, n, color=GOLD):
        """The reference count, on a tab above the box's left end."""
        b = tag(f"refs {n}", color)
        b.move_to([self.x0 + 0.12 + b.width / 2, self.top + b.height / 2 - 0.04, 0]).set_z_index(7)
        return b

    def show_count(self, n):
        self.badge = self.count(n)
        return FadeIn(self.badge, shift=DOWN * 0.08)

    def set_count(self, n, rt=0.5, color=GOLD):
        old, self.badge = self.badge, self.count(n, color)
        return swap(old, self.badge, rt)


class NameTag(VGroup):
    """A name: a tag with a dot where its reference leaves."""

    def __init__(self, name, x, y, w=1.15, color=PROC_C):
        super().__init__()
        self.box = rbox(w, 0.56, color, fill=0.1, sw=2.2).move_to([x, y, 0])
        self.lab = left_at(mono_line(name, fs=22, color=INK), x - w / 2 + 0.2, y)
        self.dot = Dot([x + w / 2 - 0.22, y, 0], radius=0.07, color=REF_C).set_z_index(6)
        self.add(self.box, self.lab, self.dot)

    @property
    def out(self):
        return self.dot.get_center()


class StepChart(VGroup):
    """A count that changes line by line: ``step(i, v)`` extends it to column ``i``."""

    def __init__(self, cols, x0, x1, y0, y1, vmax=2, title="", xlabel="line"):
        super().__init__()
        self.cols, self.x0, self.x1, self.y0, self.y1, self.vmax = list(cols), x0, x1, y0, y1, vmax
        self.dx = (x1 - x0) / (len(self.cols) - 1)
        self.add(Line([x0 - 0.15, y0, 0], [x1 + 0.15, y0, 0]).set_stroke(FAINT, 2))
        for v in range(vmax + 1):
            if v:
                self.add(DashedLine([x0 - 0.15, self.Y(v), 0], [x1 + 0.15, self.Y(v), 0], dash_length=0.06).set_stroke(
                    FAINT, 1.2))
            self.add(right_at(line_txt(str(v), fs=17, color=MUTED), x0 - 0.3, self.Y(v)))
        for i, c in enumerate(self.cols):
            self.add(line_txt(str(c), fs=17, color=MUTED).move_to([self.X(i), y0 - 0.26, 0]))
        self.add(left_at(line_txt(xlabel, fs=17, color=MUTED), x1 + 0.3, y0 - 0.26))
        if title:
            self.add(left_at(line_txt(title, fs=18, color=MUTED), x0 - 0.45, y1 + 0.34))
        self.last = None

    def X(self, i):
        return self.x0 + i * self.dx

    def Y(self, v):
        return self.y0 + (self.y1 - self.y0) * v / self.vmax

    def step(self, i, v, color, rt=0.5):
        p = np.array([self.X(i), self.Y(v), 0])
        dot = Dot(p, radius=0.075, color=color).set_z_index(3)
        if self.last is None:
            self.last = p
            return FadeIn(dot, scale=0.5, run_time=rt)
        q, self.last = self.last, p
        seg = VMobject().set_points_as_corners([q, [p[0], q[1], 0], p]).set_stroke(color, 4)
        return Succession(Create(seg, run_time=rt * 0.75), FadeIn(dot, scale=0.5, run_time=rt * 0.25))

    def end(self, color=BAD):
        return FadeIn(make_cross(color=color, sw=5, scale=0.55).move_to(self.last).set_z_index(4), scale=1.4)


# --------------------------------------------------------------------------------- #
# 8, 10 · time
# --------------------------------------------------------------------------------- #
class TimeBars(VGroup):
    """Bars on a time axis, drawn as far as ``clock`` has gone (a ``ValueTracker``).
    ``bars`` is ``[(y, t0, t1, color, height), ...]``; ``x_of(t)`` places a time."""

    def __init__(self, bars, x_of, clock, opacity=0.85, min_w=0.012):
        super().__init__()
        self.bars, self.x_of, self.clock, self.min_w = bars, x_of, clock, min_w
        for _, _, _, color, _ in bars:
            self.add(VMobject().set_stroke(width=0).set_fill(color, opacity))
        self.add_updater(lambda m: m.refresh(), call_updater=True)

    def refresh(self):
        now = self.clock.get_value()
        for m, (y, t0, t1, _, h) in zip(self.submobjects, self.bars, strict=True):
            if now <= t0:
                if m.has_points():
                    m.clear_points()
                continue
            a, b = self.x_of(t0), max(self.x_of(min(t1, now)), self.x_of(t0) + self.min_w)
            m.set_points_as_corners([[a, y - h / 2, 0], [b, y - h / 2, 0], [b, y + h / 2, 0], [a, y + h / 2, 0],
                                     [a, y - h / 2, 0]])

    def running(self, now=None):
        """Index of the bar that is being drawn at ``now`` (or ``None``)."""
        now = self.clock.get_value() if now is None else now
        for i, (_, t0, t1, _, _) in enumerate(self.bars):
            if t0 < now <= t1:
                return i
        return None


class HBar(VGroup):
    """A measured bar: a label on its left, the bar, the value at its end. The bar and
    the value are built at full length: ``grow()`` brings them in."""

    def __init__(self, label, value, text, x0, y, unit, color, h=0.36, fs=19, label_w=None):
        super().__init__()
        self.label = right_at(line_txt(label, fs=fs, color=INK), x0 - 0.2, y)
        if label_w:
            clamp_width(self.label, label_w, about_edge=RIGHT)
        w = max(0.03, value * unit)
        self.bar = Rectangle(width=w, height=h).set_stroke(width=0).set_fill(color, 0.9).move_to([x0 + w / 2, y, 0])
        self.value = left_at(mono_line(text, fs=fs, color=color, weight="BOLD"), x0 + w + 0.16, y)
        self.add(self.label, self.bar, self.value)

    def grow(self, rt=0.7):
        return AnimationGroup(FadeIn(self.label, run_time=rt * 0.4),
                              GrowFromEdge(self.bar, LEFT, run_time=rt),
                              Succession(Wait(rt * 0.7), FadeIn(self.value, shift=RIGHT * 0.08, run_time=rt * 0.3)))


def axis(x0, x1, y, ticks, fmt, x_of, fs=16, unit=""):
    """A time axis: a rule, a tick and a number at each of ``ticks``."""
    g = VGroup(Line([x0, y, 0], [x1, y, 0]).set_stroke(FAINT, 2))
    for t in ticks:
        x = x_of(t)
        g.add(Line([x, y, 0], [x, y - 0.08, 0]).set_stroke(FAINT, 2))
        g.add(line_txt(fmt(t), fs=fs, color=MUTED).move_to([x, y - 0.27, 0]))
    if unit:
        g.add(left_at(line_txt(unit, fs=fs, color=MUTED), x1 + 0.18, y - 0.27))
    return g


def padlock(color=GOLD, s=1.0):
    """A small padlock: the lock a thread must hold."""
    body = RoundedRectangle(width=0.3 * s, height=0.22 * s, corner_radius=0.04 * s).set_stroke(color, 2).set_fill(
        color, 1)
    arc = Arc(radius=0.09 * s, start_angle=0, angle=PI).set_stroke(color, 3 * s).move_to(
        body.get_top() + UP * 0.045 * s)
    legs = VGroup(Line(arc.get_start(), arc.get_start() + DOWN * 0.05 * s),
                  Line(arc.get_end(), arc.get_end() + DOWN * 0.05 * s)).set_stroke(color, 3 * s)
    return VGroup(arc, legs, body).set_z_index(8)
