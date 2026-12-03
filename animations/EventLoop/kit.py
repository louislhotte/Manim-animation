"""kit.py: the pictures of the event loop film.

``Timeline``  a time axis in milliseconds with one row per actor (the thread, each
              request). Bars are drawn up to ``now`` (a ValueTracker): sweeping ``now``
              draws the measured run as it happened. Work bars are drawn wider than
              life (they last a fraction of a millisecond).
``Box``       a titled region of the loop diagram (call stack, the operating system,
              a queue).
``Wheel``     the event loop itself: a ring with an arrow, that turns once per callback.
``waitbar``   a wait in progress: a chip whose bar fills as a clock runs.
``Grid``      a thousand cells, each lit when its request is answered (scene 5).
"""

from __future__ import annotations

import numpy as np
from manimx import *

THREAD_C = GOLD  # the one thread, working
REQ_C = {"r1": MINT, "r2": LILAC, "r3": AMBER, "slow": BAD}
WAIT_FILL = 0.2
MIN_W = 0.07  # a work bar's width: a fraction of a millisecond would be invisible


class Timeline:
    """Rows of bars on a shared millisecond axis, drawn up to ``self.now``."""

    def __init__(self, t_max, rows, x0=-4.1, x1=6.45, top=2.0, pitch=0.44, ticks=None,
                 axis_y=None, label_fs=20):
        self.t_max, self.x0, self.x1 = t_max, x0, x1
        self.k = (x1 - x0) / t_max
        self.now = ValueTracker(0.0)
        self.y, self.color = {}, {}
        self.labels = VGroup()
        y = top
        for key, label, color in rows:
            if key is None:  # a gap between two groups of rows
                y -= label
                continue
            self.y[key], self.color[key] = y, color
            lab = line_txt(label, fs=label_fs, color=color)
            lab.move_to([x0 - 0.25, y, 0], aligned_edge=RIGHT)
            self.labels.add(lab)
            y -= pitch
        self.pitch = pitch
        ay = axis_y if axis_y is not None else y + pitch - 0.45
        line = Line([x0, ay, 0], [x1, ay, 0]).set_stroke(FAINT, 2)
        marks = VGroup()
        for t in ticks or []:
            x = self.X(t)
            marks.add(Line([x, ay, 0], [x, ay - 0.1, 0]).set_stroke(FAINT, 2))
            lab = line_txt(f"{t:g} ms" if t == ticks[-1] else f"{t:g}", fs=18, color=MUTED)
            lab.next_to([x, ay - 0.12, 0], DOWN, buff=0.06)
            marks.add(lab)
        self.axis = VGroup(line, marks)
        self.axis_y = ay
        self.head = Line([x0, top + 0.3, 0], [x0, ay, 0]).set_stroke(INK, 2, opacity=0.55)
        self.head.add_updater(lambda m: m.set_x(self.X(self.now.get_value())))
        self.head.set_z_index(6)

    def X(self, t):
        return self.x0 + t * self.k

    def bar(self, key, a, b, kind, color=None, h=0.34):
        """A bar from ``a`` to ``b`` ms on row ``key``: ``work`` (the thread runs a
        callback), ``wait`` (a request waits for its database), ``queued`` (ready, or
        sent, but the thread is busy), ``blocked`` (the thread is stuck)."""
        color = color or self.color[key]
        y = self.y[key]
        style = {
            "work": dict(fill=THREAD_C, fo=1.0, stroke=THREAD_C, so=1.0),
            "wait": dict(fill=color, fo=WAIT_FILL, stroke=color, so=0.9),
            "queued": dict(fill=MUTED, fo=0.22, stroke=MUTED, so=0.7),
            "blocked": dict(fill=BAD, fo=0.35, stroke=BAD, so=0.9),
            "busy": dict(fill=BAD, fo=0.85, stroke=BAD, so=1.0),
        }[kind]
        tl = self

        def shape(w):
            r = Rectangle(width=max(w, 1e-3), height=h)
            r.set_fill(style["fill"], style["fo"]).set_stroke(style["stroke"], 2, opacity=style["so"])
            r.move_to([tl.X(a) + w / 2, y, 0])
            return r

        m = shape(MIN_W)
        m.set_z_index(3 if kind == "work" else 2)

        def upd(mob):
            t = tl.now.get_value()
            if t < a:
                mob.set_opacity(0)
                return
            w = tl.X(min(t, b)) - tl.X(a)
            if kind == "work":
                w = max(w, MIN_W)
            new = shape(max(w, 0.0005))
            mob.become(new)

        m.add_updater(upd, call_updater=True)  # right now: not one frame of the final state
        return m

    def done(self, key, t, label=None, color=None, side=RIGHT):
        """A dot at the moment a request is answered, with its time."""
        color = color or self.color[key]
        d = Dot([self.X(t), self.y[key], 0], radius=0.09, color=color).set_z_index(5)
        lab = line_txt(label if label is not None else f"{t:.0f} ms", fs=18, color=color)
        lab.next_to(d, side, buff=0.12)
        g = VGroup(d, lab)
        tl = self

        def upd(mob):
            mob.set_opacity(1 if tl.now.get_value() >= t else 0)

        g.add_updater(upd, call_updater=True)
        return g

    def appear_at(self, mob, t):
        """``mob`` shows once the playhead reaches ``t``."""
        tl = self
        mob.add_updater(lambda m: m.set_opacity(1 if tl.now.get_value() >= t else 0), call_updater=True)
        return mob

    def sweep(self, t, rt):
        return self.now.animate(rate_func=linear, run_time=rt).set_value(t)


class Box(VGroup):
    """A titled region: its frame, and its title above the top-left corner."""

    def __init__(self, title, x0, x1, y0, y1, color=FAINT, title_color=MUTED, fs=19):
        super().__init__()
        self.frame = RoundedRectangle(width=x1 - x0, height=y1 - y0, corner_radius=0.12)
        self.frame.set_stroke(color, 2).set_fill(PANEL, 0.55).move_to([(x0 + x1) / 2, (y0 + y1) / 2, 0])
        self.title = line_txt(title, fs=fs, color=title_color)
        self.title.next_to(self.frame, UP, buff=0.08).align_to(self.frame, LEFT).shift(RIGHT * 0.05)
        self.add(self.frame, self.title)
        self.x0, self.x1, self.y0, self.y1 = x0, x1, y0, y1


class Wheel(VGroup):
    """The event loop: a ring and its arrowhead. ``turn()`` is one lap."""

    def __init__(self, center, r=0.42, color=GOLD):
        super().__init__()
        arc = Arc(radius=r, start_angle=PI / 2 + 0.35, angle=2 * PI - 0.7, color=color)
        arc.set_stroke(color, 6)
        tip = Triangle(color=color).set_fill(color, 1).set_stroke(width=0).scale(0.13)
        end = arc.get_end()
        tip.move_to(end).rotate(-PI / 2 + 0.35 - 0.1)
        hub = Dot(radius=0.07, color=color)
        self.add(arc, tip, hub)
        self.move_to(center)
        self.set_z_index(6)

    def turn(self, laps=1.0, rt=0.6):
        return Rotate(self, angle=-TAU * laps, about_point=self.get_center(), run_time=rt,
                      rate_func=smooth)


def req_chip(text, key, fs=19, w=None):
    c = chip(text, REQ_C.get(key, GOLD), fs=fs, w=w, h=0.46, fill=0.18)
    c.set_z_index(8)
    return c


def waitbar(text, key, clock, t0, t1, w=1.5):
    """A chip for a wait in progress, with a bar under it that fills from ``t0`` to
    ``t1`` on ``clock`` (the film knows when the reply came; the thread does not)."""
    c = req_chip(text, key, w=w)
    color = REQ_C[key]
    track = Line(LEFT * w / 2, RIGHT * w / 2).set_stroke(FAINT, 4).next_to(c, DOWN, buff=0.07)
    bar = Line(LEFT * w / 2, RIGHT * w / 2).set_stroke(color, 4).move_to(track)

    def upd(m):
        f = float(np.clip((clock.get_value() - t0) / (t1 - t0), 0, 1))
        left = track.get_left()  # the chip moves: follow its track, wherever it is
        m.put_start_and_end_on(left, left + RIGHT * max(w * f, 1e-3))
        m.set_stroke(opacity=1 if f > 0 else 0)

    bar.add_updater(upd, call_updater=True)
    g = VGroup(c, track, bar)
    g.chip, g.bar = c, bar
    g.set_z_index(8)
    return g


class Grid(VGroup):
    """``n`` cells in rows; cell ``i`` lights when ``now`` passes ``times[i]``."""

    def __init__(self, times, now, cols=50, cell=0.2, gap=0.04, colors=(MINT, LILAC, AMBER)):
        super().__init__()
        self.times = np.array(times)
        for i in range(len(times)):
            sq = Square(cell).set_stroke(width=0).set_fill(FAINT, 0.55)
            sq.move_to([(i % cols) * (cell + gap), -(i // cols) * (cell + gap), 0])
            self.add(sq)
        self.colors = [colors[i % len(colors)] for i in range(len(times))]
        self.lit = np.zeros(len(times), dtype=bool)
        self.now = now

        def upd(m):
            t = m.now.get_value()
            on = m.times <= t
            for i in np.nonzero(on != m.lit)[0]:
                m[i].set_fill(m.colors[i] if on[i] else FAINT, 1 if on[i] else 0.55)
            m.lit = on

        self.add_updater(upd)
