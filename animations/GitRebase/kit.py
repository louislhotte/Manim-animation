"""kit.py: the pictures of the git rebase film.

``Commit``   a commit as the film draws it: a dot in its author's colour with the
             author's initial, its short hash underneath; it can turn into a ghost
             (a dashed ring: the commit still exists, nothing points to it).
``route``    a link between two commits, with rounded elbows (lanes, never diagonals).
``patch_card`` the change a commit made, copied off it: lines added and removed.
``Terminal`` a terminal window: rows scroll, commands are typed, a line can be
             rewritten in place (git's own ``Rebasing (1/3)`` counter), the cursor blinks.
``Roll``     a mono string whose characters turn into new ones (a hash recomputed).
"""

from __future__ import annotations

import re

import numpy as np
from manimx import *

BEN_C, ANA_C, SAM_C = SKY, MINT, LILAC
PERSON_C = {"Ben": BEN_C, "Ana": ANA_C, "Sam": SAM_C}
NEW_C = AMBER  # a new name
BASE_C = GOLD  # where the branch left main; HEAD
GHOST_C = "#4A5366"  # a commit nothing points to
GHOST_INK = "#5D677C"
R = 0.3  # a commit's radius
HASH_FS = 19
HEX = "0123456789abcdef"


def mline(s, fs, color=INK, **kw):
    """A monospaced line of text that keeps its string (``.s``) and style, so it can
    be rebuilt with another string in exactly the same place (``Roll``)."""
    m = line_txt(s, fs=fs, color=color, font=MONO, **kw)
    m.s, m.style = s, dict(fs=fs, color=color, **kw)
    return m


def remake(m, s, **style):
    st = {**m.style, **style}
    new = mline(s, **st)
    new.align_to(m, LEFT)
    new.set_y(m.get_y())
    return new


class Roll(Animation):
    """``line`` (an ``mline``) turns into ``new``: a wave runs left to right, every
    character that changes spins through random hex digits before it lands."""

    def __init__(self, line, new, run_time=1.0, color=None, final_color=None, seed=0, **kw):
        self.new, self.seed = new, seed
        self.color = color
        self.final_color = final_color
        super().__init__(line, run_time=run_time, rate_func=linear, **kw)

    def begin(self):
        self.old = self.mobject.s
        self.left, self.y = self.mobject.get_left()[0], self.mobject.get_y()
        self.base_style = dict(self.mobject.style)
        assert len(self.old) == len(self.new), (self.old, self.new)
        self.cache = {}
        super().begin()

    def _string(self, a):
        n = len(self.new)
        rng = np.random.default_rng(self.seed + int(a * 997))
        out = []
        for i, (o, c) in enumerate(zip(self.old, self.new, strict=True)):
            if o == c:
                out.append(c)
                continue
            # character i starts spinning at a0 and lands at a0 + 0.45
            a0 = 0.55 * i / max(1, n - 1)
            if a < a0:
                out.append(o)
            elif a < a0 + 0.45:
                out.append(HEX[rng.integers(16)])
            else:
                out.append(c)
        return "".join(out)

    def interpolate_mobject(self, alpha):
        s = self._string(alpha)
        if alpha >= 1:
            s = self.new
        color = self.final_color if (alpha >= 1 and self.final_color) else (self.color or self.base_style["color"])
        key = (s, color)
        if key not in self.cache:
            m = mline(s, **{**self.base_style, "color": color})
            m.align_to([self.left, 0, 0], LEFT).set_y(self.y)
            self.cache = {key: m}
        self.mobject.become(self.cache[key])
        self.mobject.s = s
        self.mobject.style = {**self.base_style, "color": color}


def route(*pts, r=0.3):
    """An open path through ``pts`` whose corners are rounded."""
    pts = [np.array([*p[:2], 0.0], dtype=float) for p in pts]
    v = VMobject()
    v.start_new_path(pts[0])
    for i in range(1, len(pts) - 1):
        a, c, b = pts[i - 1], pts[i], pts[i + 1]
        lin, lout = np.linalg.norm(c - a), np.linalg.norm(b - c)
        rr = min(r, lin / 2, lout / 2)
        p1 = c - (c - a) / lin * rr
        p2 = c + (b - c) / lout * rr
        v.add_line_to(p1)
        v.add_quadratic_bezier_curve_to(c, p2)
    v.add_line_to(pts[-1])
    return v


class Commit(VGroup):
    """A commit: dot, author's initial, short hash. ``.at`` is the dot's centre."""

    def __init__(self, sha7, who, at, hash_color=MUTED, hash_up=False):
        super().__init__()
        self.who, self.color = who, PERSON_C[who]
        self.at = np.array([*at[:2], 0.0])
        self.body = Circle(radius=R).set_fill(mix(BG, self.color, 0.32), 1).set_stroke(self.color, 4)
        self.ring = DashedVMobject(Circle(radius=R), num_dashes=12, dashed_ratio=0.55)
        self.ring.set_stroke(GHOST_C, 3, opacity=0)
        self.ini = txt(who[0], fs=21, color=INK, weight="BOLD").move_to(self.body)
        self.hash = mline(sha7, HASH_FS, hash_color)
        self.hash.next_to(self.body, UP if hash_up else DOWN, buff=0.13)
        self.add(self.body, self.ring, self.ini, self.hash)
        self.shift(self.at)
        self.set_z_index(5)

    @property
    def dot(self):
        return VGroup(self.body, self.ini)

    def appear(self, rt=0.45):
        return AnimationGroup(
            GrowFromCenter(self.dot, rate_func=rate_functions.ease_out_back),
            FadeIn(self.hash, shift=UP * 0.08),
            run_time=rt,
        )

    def ghost(self):
        """The commit stays, but no branch points to it any more."""
        return AnimationGroup(
            self.body.animate.set_fill(BG, 1).set_stroke(opacity=0),
            self.ring.animate.set_stroke(opacity=1),
            self.ini.animate.set_color(GHOST_INK),
            self.hash.animate.set_color(GHOST_INK),
        )

    def as_ghost(self):
        self.body.set_fill(BG, 1).set_stroke(opacity=0)
        self.ring.set_stroke(opacity=1)
        self.ini.set_color(GHOST_INK)
        self.hash.set_color(GHOST_INK)
        return self

    def ghost_dim(self, op):
        """A ghost, fainter (``op`` < 1) or back to full strength."""
        return AnimationGroup(
            self.ring.animate.set_stroke(opacity=op),
            self.ini.animate.set_opacity(op),
            self.hash.animate.set_opacity(op),
        )

    def unghost(self):
        return AnimationGroup(
            self.body.animate.set_fill(mix(BG, self.color, 0.32), 1).set_stroke(self.color, opacity=1),
            self.ring.animate.set_stroke(opacity=0),
            self.ini.animate.set_color(INK).set_opacity(1),
            self.hash.animate.set_color(MUTED).set_opacity(1),
        )


def patch_card(stat, color=ANA_C):
    """The change a commit made: lines added and removed, one square per line."""
    add = line_txt(f"+{stat['add']}", fs=20, color=GOOD, weight="BOLD")
    rem = line_txt(f"\u2212{stat['del']}", fs=20, color=BAD, weight="BOLD")
    nums = VGroup(add, rem).arrange(RIGHT, buff=0.16)
    sq = VGroup(*[Square(0.1).set_fill(c, 1).set_stroke(width=0)
                  for c in [GOOD] * stat["add"] + [BAD] * stat["del"]]).arrange(RIGHT, buff=0.035)
    body = VGroup(nums, sq).arrange(DOWN, buff=0.1)
    box = RoundedRectangle(
        width=max(body.width + 0.34, 1.12), height=body.height + 0.24, corner_radius=0.12,
        stroke_color=color, stroke_width=2.5, fill_color=mix(BG, color, 0.14), fill_opacity=1,
    ).move_to(body)
    g = VGroup(box, body)
    g.set_z_index(8)
    return g


def head_tag():
    p = pill("HEAD", BASE_C, fs=16)
    p.set_z_index(9)
    return p


def branch_tag(name, color):
    p = pill(name, color, fs=18)
    p.set_z_index(9)
    return p


class Terminal(VGroup):
    """A terminal window with ``rows`` visible lines of ``cols`` characters."""

    PITCH = 0.37
    BAR = 0.42

    def __init__(self, cols=60, rows=3, fs=18, right=6.76, top=3.65, title="~/shop", pitch=None):
        super().__init__()
        self.fs, self.n = fs, rows
        self.PITCH = pitch or self.PITCH
        self.cw = mono("0" * 40, fs=fs).width / 40
        w = cols * self.cw + 0.6
        h = self.BAR + 0.14 + rows * self.PITCH + 0.14
        bg = RoundedRectangle(width=w, height=h, corner_radius=0.14, stroke_color=FAINT,
                              stroke_width=2, fill_color=CODE_BG, fill_opacity=1)
        bg.move_to([right - w / 2, top - h / 2, 0])
        bar = RoundedRectangle(width=w, height=self.BAR, corner_radius=0.14, stroke_width=0,
                               fill_color=CODE_BAR, fill_opacity=1).align_to(bg, UP).set_x(bg.get_x())
        sq = Rectangle(width=w, height=0.16, stroke_width=0, fill_color=CODE_BAR,
                       fill_opacity=1).align_to(bar, DOWN).set_x(bg.get_x())
        dots = VGroup(*[Dot(radius=0.045, color=c) for c in ("#FF5F57", "#FEBC2E", "#28C840")])
        dots.arrange(RIGHT, buff=0.11).move_to([bg.get_left()[0] + 0.4, bar.get_y(), 0])
        self.title = txt(title, fs=16, color=MUTED, font=MONO).move_to([bg.get_x(), bar.get_y(), 0])
        self.chrome = VGroup(bg, bar, sq, dots, self.title)
        self.add(self.chrome)
        self.x0 = bg.get_left()[0] + 0.3
        self.y0 = bar.get_bottom()[1] - 0.14 - self.PITCH / 2
        self.rows = []
        self.cursor = Rectangle(width=self.cw * 0.95, height=self.cw * 1.75, stroke_width=0,
                                fill_color=INK, fill_opacity=0.0)
        self.add(self.cursor)
        self._blink_t, self.blinking = 0.0, False
        self.cursor.add_updater(self._blink)
        self.set_z_index(10)

    # -- the cursor ---------------------------------------------------------- #
    def _blink(self, m, dt):
        self._blink_t += dt
        if self.blinking:
            on = (self._blink_t % 1.06) < 0.62
            m.set_fill(opacity=0.85 if on else 0.0)

    def park_cursor(self, row=None, n=None):
        """Put the cursor after the ``n`` first characters of ``row`` and let it blink."""
        row = row if row is not None else self.rows[-1]
        n = len(row.s) if n is None else n
        self.cursor.move_to([self.x0 + (n + 0.5) * self.cw, row.get_y(), 0])
        self.blinking = True
        self._blink_t = 0.0

    def hide_cursor(self):
        self.blinking = False
        self.cursor.set_fill(opacity=0)

    # -- rows ---------------------------------------------------------------- #
    # Every change to the window is ONE animation of the window itself (``TermStep``).
    # Manim takes a group apart when an animation group holding its children is added
    # to the scene, or one of its children is removed from the scene; rows added to
    # the window afterwards would then never be drawn.
    def make_row(self, s, color=MUTED, user=None):
        t2c = {}
        if user:
            t2c = {s.split("$")[0] + "$": PERSON_C[user.capitalize()]}
        lead = len(s) - len(s.lstrip(" "))
        if "  " in s.strip():
            # git pads columns with runs of spaces, which Pango draws too wide: each
            # run of text goes at its own column instead
            parts = VGroup()
            for mt in re.finditer(r"\S+(?: \S+)*", s):
                part = mline(mt.group(), self.fs, color)
                part.align_to([(mt.start() - lead) * self.cw, 0, 0], LEFT)
                parts.add(part)
            m = parts
        else:
            m = mline(s.lstrip(" ") or " ", self.fs, color if not user else INK, t2c=t2c)
        m.s = s
        m.lead = lead
        return m

    def _place(self, m, i):
        m.align_to([self.x0 + m.lead * self.cw, 0, 0], LEFT)
        m.set_y(self.y0 - i * self.PITCH)
        m.set_z_index(11)
        return m

    def add_now(self, s, color=MUTED, user=None):
        """Add a row with no animation (a scene that starts mid-story)."""
        m = self.make_row(s, color, user)
        if len(self.rows) == self.n:
            old = self.rows.pop(0)
            self.remove(old)
            for i, r in enumerate(self.rows):
                self._place(r, i)
        self._place(m, len(self.rows))
        self.rows.append(m)
        self.add(m)
        return m

    def _scroll(self):
        """Make room for one more row: the plan of the scroll, applied by ``_roll``."""
        old = self.rows.pop(0) if len(self.rows) == self.n else None
        moves = [(r, r.get_y(), self.y0 - i * self.PITCH) for i, r in enumerate(self.rows)]
        return {"old": old, "old_y": old.get_y() if old else 0.0, "moves": moves}

    def _roll(self, st, a):
        a = rate_functions.smooth(min(1.0, max(0.0, a)))
        for r, y0, y1 in st["moves"]:
            r.set_y(y0 + (y1 - y0) * a)
        if st["old"] is not None:
            st["old"].set_y(st["old_y"] + self.PITCH * a).set_opacity(1 - a)

    def _drop_old(self, st):
        if st["old"] is not None:
            self.remove(st["old"])

    def _new_row(self, s, color=MUTED, user=None):
        m = self.make_row(s, color, user)
        self._place(m, len(self.rows))
        self.rows.append(m)
        self.add(m)
        return m

    def _reveal(self, row, n):
        k = glyph_count(row, n)
        for i, g in enumerate(row.body.submobjects):
            g.set_opacity(1 if i < k else 0)
        self.cursor.move_to([self.x0 + (n + 0.5) * self.cw, row.get_y(), 0])
        self.cursor.set_fill(opacity=0.85)

    def push(self, s, color=MUTED, rt=0.35):
        """A line of output at the bottom: the others scroll up when the window is full."""

        def prepare():
            st = self._scroll()
            st["row"] = self._new_row(s, color)
            st["row"].set_opacity(0)
            return st

        def step(st, a):
            self._roll(st, a)
            st["row"].set_opacity(a)

        return TermStep(self, rt, prepare, step, self._drop_old)

    def command(self, user, cmd, rt=None, start=0):
        """A prompt and a command, typed key by key (keys from ``start`` on)."""
        s = f"{user} $ {cmd}"
        first = len(f"{user} $ ") + start
        rt = rt if rt is not None else 0.045 * (len(s) - first) + 0.1
        scroll = 0.25 if len(self.rows) == self.n else 0.0

        def prepare():
            st = self._scroll()
            st["row"] = self._new_row(s, user=user)
            self.blinking = False
            self._reveal(st["row"], first)
            return st

        def step(st, a):
            f = scroll / (scroll + rt)
            self._roll(st, a / f if f else 1.0)
            ta = max(0.0, (a - f) / (1 - f))
            self._reveal(st["row"], round(first + (len(s) - first) * ta))

        def done(st):
            self._drop_old(st)
            self.park_cursor(st["row"], len(s))

        return TermStep(self, scroll + rt, prepare, step, done)

    def retype(self, row, keep, new_tail, rt=1.2):
        """Delete back to ``keep`` characters, then type ``new_tail``."""
        s_new = row.s[:keep] + new_tail
        cut = 0.35

        def prepare():
            self.blinking = False
            return {"row": row, "swapped": False}

        def step(st, a):
            if a < cut:
                self._reveal(row, round(len(row.s) + (keep - len(row.s)) * a / cut))
                return
            if not st["swapped"]:
                m = self.make_row(s_new, user=row.s.split(" ")[0])
                i = self.rows.index(row)
                self._place(m, i)
                self.remove(row)
                self.rows[i] = m
                self.add(m)
                st["row"], st["swapped"] = m, True
            self._reveal(st["row"], round(keep + (len(s_new) - keep) * (a - cut) / (1 - cut)))

        def done(st):
            self.park_cursor(st["row"], len(s_new))

        return TermStep(self, rt, prepare, step, done)

    def rewrite(self, s, color=MUTED):
        """Rewrite the last row in place, as git does with ``\\r``."""

        def prepare():
            old = self.rows[-1]
            m = self.make_row(s, color)
            self._place(m, len(self.rows) - 1)
            self.remove(old)
            self.rows[-1] = m
            self.add(m)
            return {}

        return TermStep(self, 0.02, prepare, lambda st, a: None)

    def clear(self, rt=0.4):
        """Every row fades away (a new window)."""

        def prepare():
            self.hide_cursor()
            return {"rows": list(self.rows)}

        def step(st, a):
            for r in st["rows"]:
                r.set_opacity(1 - a)

        def done(st):
            for r in st["rows"]:
                self.remove(r)
            self.rows = []

        return TermStep(self, rt, prepare, step, done)


class TermStep(Animation):
    """One change to a ``Terminal``, as a single animation of the terminal itself:
    ``prepare()`` runs when it starts (rows are made then), ``step(state, alpha)`` on
    every frame, ``done(state)`` when it ends."""

    def __init__(self, term, run_time, prepare, step, done=None):
        self.term, self.prepare, self.step, self.done = term, prepare, step, done
        super().__init__(term, run_time=run_time, rate_func=linear,
                         suspend_mobject_updating=False)

    def begin(self):
        self.starting_mobject = Mobject()
        self.state = self.prepare()
        self.interpolate(0)

    def interpolate_mobject(self, alpha):
        self.step(self.state, alpha)

    def finish(self):
        self.interpolate(1)
        if self.done:
            self.done(self.state)


def glyph_count(row, n_chars):
    """How many glyphs of ``row`` its first ``n_chars`` characters make (spaces have none)."""
    s = row.s.lstrip(" ")
    return len(s[:max(0, n_chars - row.lead)].replace(" ", ""))


def fly(m, path, rt, end_scale=0.5):
    """Carry ``m`` along ``path`` while it shrinks to ``end_scale``."""
    start = m.copy()

    def upd(mob, a):
        a2 = rate_functions.smooth(a)
        mob.become(start.copy().scale(1 + (end_scale - 1) * a2).move_to(path.point_from_proportion(a2)))

    return UpdateFromAlphaFunc(m, upd, run_time=rt)
