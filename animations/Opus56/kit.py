"""kit.py: the pieces of the Opus 5.6 film (after ``from manimx import *``).

Three kinds of picture carry the film:

* **a screen**: one of Anthropic's own clips, played inside the scene (``Reel`` decodes
  the file frame by frame, ``Clip`` is the picture, ``Screen`` gives it a rim and a
  shadow, ``Deck`` is the clock that drives one or two of them in step);
* **a chart drawn from the page's own numbers** (``CostPlot``: score against cost, cost
  on a log scale);
* **five runs** (``Runs``): Anthropic ran each task five times per model, a run that
  passed is a filled dot.

Colour is identity, and it never changes: the new Opus is clay (the page's one accent),
Fable is blue, the previous generation is a neutral, Sonnet is plum.
"""

from __future__ import annotations

import math

import numpy as np
from manimx import *  # noqa: F403
from PIL import Image, ImageDraw

# Manim wraps a Text at the width of the frame *in pixels*: a label that stays on one line
# at 1080p breaks in the 256-pixel frames that time the cues (tools/narration/cue_times.py),
# and the layout asserts then see a taller box. Text is laid out for the film's own frame,
# whatever is rendered. (The same patch is in the RAGWrong, Rattle, Mistral5 and
# SoftwareFactory kits: a candidate for manimx.)
import manimpango  # noqa: E402

if not getattr(manimpango.text2svg, "_film_frame", False):
    _text2svg = manimpango.text2svg

    def _text2svg_for_the_film(settings, size, line_spacing, disable_liga, file_name, start_x, start_y,
                               width, height, text, *rest, **kw):
        return _text2svg(settings, size, line_spacing, disable_liga, file_name, start_x, start_y,
                         max(width, 1920), max(height, 1080), text, *rest, **kw)

    _text2svg_for_the_film._film_frame = True
    manimpango.text2svg = _text2svg_for_the_film

OPUS_C = GOLD  # Opus 5.6: the one accent of the page (clay)
FABLE_C = SKY  # Fable 5.2 (validated against clay for colour-blind eyes, on the page and on a card)
SONNET_C = "#7D2F6B"  # Sonnet 5.6 (plum: passes with clay and blue)
OLD_C = mix(MUTED, PANEL, 0.12)  # the previous generation: a neutral, on purpose
QUIET_C = mix(BG, MUTED, 0.45)  # an outline that must read on the page itself
TRACK_C = mix(PANEL, MUTED, 0.2)  # a guide line on a cream card
GRID_C = mix(PANEL, MUTED, 0.13)
PX = 8.0 / 1080  # one pixel of the 1080p frame, in scene units


def tint(color, k=0.18):
    """A flat tint of ``color`` (opacity 1): mixed from cream, never translucent."""
    return mix(PANEL, color, k)


def deep(color, k=0.4):
    """``color`` darkened with ink: a highlight on this page gets darker, not paler."""
    return mix(color, INK, k)


def lbl(s, fs=20, color=INK, **kw):
    """A label in a line box (rows of labels share a baseline)."""
    return line_txt(s, fs=fs, color=color, **kw)


def dot(color, r=0.1, rim=PANEL, rim_w=2.4):
    """A marked value: a flat dot with a cream rim (it reads on a line and on a neighbour)."""
    return Dot(radius=r, color=color).set_stroke(rim, width=rim_w)


def ring(color, r=0.1, sw=3.0, fill=PANEL):
    """A hollow marker: someone else's value."""
    return Circle(radius=r, stroke_color=color, stroke_width=sw, fill_color=fill, fill_opacity=1.0)


def tag(name, color, fs=24, r=0.085, weight="NORMAL"):
    """A model's name beside the dot of its colour (text stays ink: the mark carries identity)."""
    d = Dot(radius=r, color=color)
    t = lbl(name, fs=fs, weight=weight)
    t.shift([d.get_right()[0] + 0.16 - t.body.get_left()[0], d.get_center()[1] - t.get_center()[1], 0])
    g = VGroup(d, t)
    g.dot, g.label = d, t
    return g


# --------------------------------------------------------------------------------------- #
# A clip inside the scene
# --------------------------------------------------------------------------------------- #
class Reel(Shared):
    """A video file, decoded on demand, one frame at a time (PyAV). Played forward it
    decodes each frame once; a jump seeks to the key frame before the target. Shared:
    Manim copies mobjects, never the file handle."""

    def __init__(self, path):
        import av

        self.path = str(path)
        self.box = av.open(self.path)
        self.stream = self.box.streams.video[0]
        self.stream.thread_type = "AUTO"
        self.fps = float(self.stream.average_rate)
        self.n = int(self.stream.frames)
        self.w, self.h = self.stream.codec_context.width, self.stream.codec_context.height
        self.dur = self.n / self.fps
        self._t0 = self.stream.start_time or 0
        self._frames, self._k, self._img = None, -1, None
        self._kept = {}  # the last few frames decoded, by index: slow playback asks for two neighbours in turn

    def _index(self, f):
        return int(round(float((f.pts - self._t0) * self.stream.time_base) * self.fps))

    def frame(self, k):
        """Frame ``k`` as an (h, w, 3) uint8 array."""
        k = int(min(max(k, 0), self.n - 1))
        if k in self._kept:
            return self._kept[k]
        if self._frames is None or k < self._k or k - self._k > 300:
            self.box.seek(int(k / self.fps / self.stream.time_base) + self._t0, stream=self.stream)
            self._frames, self._k = self.box.decode(self.stream), -1
            self._kept.clear()
        last = None
        for f in self._frames:
            last = f
            if self._index(f) >= k:
                break
        if last is not None:
            self._k, self._img = k, last.to_ndarray(format="rgb24")
            self._kept[k] = self._img
            while len(self._kept) > 3:  # the oldest goes (a dict keeps the order things were put in)
                self._kept.pop(next(iter(self._kept)))
        return self._img


def rounded_mask(w, h, radius):
    """The alpha of a picture with rounded corners (drawn four times too large, then
    reduced, so the corner is smooth)."""
    s = 4
    im = Image.new("L", (w * s, h * s), 0)
    ImageDraw.Draw(im).rounded_rectangle((0, 0, w * s - 1, h * s - 1), radius=radius * s, fill=255)
    return np.asarray(im.resize((w, h), Image.LANCZOS), dtype=np.uint8)


class Clip(ImageMobject):
    """One reel as a picture about ``height`` units tall, with rounded corners. ``show(t)``
    puts the frame of second ``t`` on it; a ``Deck`` does that for it.

    Every frame is reduced once, with a good filter, to the exact number of pixels it
    takes in the render (Manim's own placement only knows bicubic, which aliases when it
    reduces), and the picture sits on whole pixels (``snap``): what reaches the film is
    the clip's own pixels, not a resampling of them."""

    def __init__(self, reel, height, radius=0.14, t=0.0):
        self.reel = reel
        unit = config.frame_height / config.pixel_height  # one pixel of this render, in scene units
        self.px_h = max(2, 2 * round(height / unit / 2))
        self.px_w = max(2, 2 * round(self.px_h * reel.w / reel.h / 2))
        mask = rounded_mask(self.px_w, self.px_h, radius / unit)
        super().__init__(np.dstack([self._fit(reel.frame(int(t * reel.fps))), mask]))
        self.stretch_to_fit_height(self.px_h * unit)
        self.stretch_to_fit_width(self.px_w * unit)
        self.t = float(t)
        self._shown = (int(t * reel.fps), 0)
        self._fits = {}  # frames already reduced to the render's pixels, by index
        self.blend = False  # slower than the clip was made: each picture is a mix of the two frames around it
        # Manim paints once, for a whole ``play``, every mobject that no animation holds and
        # that has no updater: a clip run by a ``Deck`` would stand still until the play is
        # over. An updater, even an empty one, has it painted again on every frame.
        self.add_updater(lambda m: None)

    def _fit(self, rgb):
        return np.asarray(Image.fromarray(rgb).resize((self.px_w, self.px_h), Image.LANCZOS))

    def _fitted(self, k):
        k = int(min(max(k, 0), self.reel.n - 1))
        if k not in self._fits:
            self._fits[k] = self._fit(self.reel.frame(k))
            while len(self._fits) > 3:
                self._fits.pop(next(iter(self._fits)))
        return self._fits[k]

    def show(self, t):
        self.t = float(t)
        if config.dry_run:  # the pass that only times the cues: the clock runs, nothing is decoded
            return
        pos = self.t * self.reel.fps + 1e-6
        k = int(pos)
        # Played slower than it was made, a clip would repeat each frame three or four times, unevenly:
        # it stutters. A mix of the two frames around the moment asked for moves at every frame instead.
        part = round((pos - k) * 16) if self.blend and k + 1 < self.reel.n else 0
        if (k, part) == self._shown:  # at 60 frames a second a 30 fps clip shows each of its frames twice
            return
        if part:
            a, b = self._fitted(k).astype(np.float32), self._fitted(k + 1).astype(np.float32)
            self.pixel_array[:, :, :3] = (a + (b - a) * (part / 16) + 0.5).astype(np.uint8)
        else:
            self.pixel_array[:, :, :3] = self._fitted(k)
        self._shown = (k, part)


def snap(mob, clip):
    """Shift ``mob`` (the screen) by less than a pixel so that ``clip`` starts on a whole pixel."""
    unit = config.frame_height / config.pixel_height
    ul = clip.get_corner(UL)
    px = (ul[0] + config.frame_width / 2) / unit
    py = (config.frame_height / 2 - ul[1]) / unit
    return mob.shift([(round(px) - px) * unit, -(round(py) - py) * unit, 0])


class Screen(Group):
    """A clip with a hairline rim and a soft shadow: a window on the page.
    ``.clip`` is the picture, ``.rim`` its edge (sizes, positions)."""

    def __init__(self, reel, height, radius=0.14, t=0.0, rim=None):
        clip = Clip(reel, height, radius, t)
        edge = RoundedRectangle(width=clip.width, height=clip.height, corner_radius=radius,
                                stroke_color=FAINT if rim is None else rim, stroke_width=1.5, fill_opacity=0)
        shade = soft_shadow(edge, radius=radius)
        super().__init__(shade, clip, edge)
        self.clip, self.rim, self.shade = clip, edge, shade


class Deck(Shared):
    """The clock of one or more clips: they show second ``t`` of their reels, in step.
    ``self.play(deck.run(12.0, 4.0))`` plays up to second 12 in four seconds of film."""

    def __init__(self, *clips, t=0.0):
        self.clips = list(clips)
        self.t = float(t)
        self.refresh()

    def smooth(self, on=True):
        """For a stretch played slower than the clip was made: mix neighbouring frames (see ``Clip.show``)."""
        for c in self.clips:
            c.blend = on
        return self

    def refresh(self):
        for c in self.clips:
            c.show(self.t)

    def at(self, t):
        self.t = float(t)
        self.refresh()
        return self

    def run(self, to, run_time, rate_func=linear):
        return Tween(self, run_time=run_time, rate_func=rate_func, t=float(to))

    def play(self, speed, run_time, stop=None):
        """``run_time`` seconds of film at ``speed``; at ``stop`` the clips stay on that
        frame (they are never slowed down to fill the time)."""
        to = self.t + run_time * speed
        if stop is None or to <= stop:
            return self.run(to, run_time)
        live = max(0.0, (stop - self.t) / speed) / run_time  # the share of the time the clips still move
        return self.run(stop, run_time, rate_func=lambda a: 1.0 if live < 1e-6 else min(1.0, a / live))

    def roll(self, speed=1.0, stop=None):
        """An ``ambient=`` for a wait: the clips keep playing at ``speed`` (not past ``stop``)."""
        return lambda rt: [self.play(speed, rt, stop)]


# --------------------------------------------------------------------------------------- #
class Runs(VGroup):
    """Five runs of one task: a dot per run, filled when the run passed."""

    def __init__(self, n=5, r=0.1, gap=0.13, color=OPUS_C):
        super().__init__()
        self.color = color
        for k in range(n):
            c = Circle(radius=r, stroke_color=mix(BG, MUTED, 0.8), stroke_width=2.8, fill_color=BG, fill_opacity=1.0)
            c.move_to([k * (2 * r + gap), 0, 0])
            self.add(c)

    def win(self, k, run_time=0.35):
        """Runs ``0 .. k-1`` passed: they fill, one after the other."""
        return LaggedStart(*[self[i].animate.set_fill(self.color).set_stroke(self.color) for i in range(k)],
                           lag_ratio=0.35, run_time=run_time * max(k, 1))


# --------------------------------------------------------------------------------------- #
class CostPlot(VGroup):
    """Score against cost, cost on a log scale. Axes drawn by hand (no LaTeX).
    ``.p(cost, score)`` is a point; ``.labels`` are the tick labels (what changes when the
    same axes take another benchmark)."""

    def __init__(self, w, h, x_min, x_max, x_ticks, y_min, y_max, y_ticks, fs=18, y_fmt="{:.0f}", grid=False):
        super().__init__()
        self.w, self.h = w, h
        self.lx0, self.lx1 = math.log10(x_min), math.log10(x_max)
        self.y_min, self.y_max = y_min, y_max
        self.x_axis = Line([0, 0, 0], [w, 0, 0]).set_stroke(MUTED, 2.5)
        self.y_axis = Line([0, 0, 0], [0, h, 0]).set_stroke(MUTED, 2.5)
        self.ticks, self.grid, self.x_labels, self.y_labels = VGroup(), VGroup(), VGroup(), VGroup()
        for v in x_ticks:
            x = self._x(v)
            self.ticks.add(Line([x, 0, 0], [x, -0.1, 0]).set_stroke(MUTED, 2))
            s = f"${v:g}" if v >= 1 else f"${v:.2f}"
            self.x_labels.add(lbl(s, fs=fs, color=MUTED).move_to([x, -0.36, 0]))
        for v in y_ticks:
            y = self._y(v)
            self.ticks.add(Line([0, y, 0], [-0.1, y, 0]).set_stroke(MUTED, 2))
            lab = lbl(y_fmt.format(v), fs=fs, color=MUTED)
            self.y_labels.add(lab.move_to([-0.22 - lab.width / 2, y, 0]))
            if grid and y > 1e-6:
                self.grid.add(Line([0, y, 0], [w, y, 0]).set_stroke(GRID_C, 1.5))
        self.labels = VGroup(self.x_labels, self.y_labels)
        # No grid by default: the values that matter are written beside their dots, and a grid line
        # would run through those numbers.
        self.add(*([self.grid] if grid else []), self.x_axis, self.y_axis, self.ticks, self.labels)

    def _x(self, cost):
        return (math.log10(cost) - self.lx0) / (self.lx1 - self.lx0) * self.w

    def _y(self, score):
        return (score - self.y_min) / (self.y_max - self.y_min) * self.h

    def p(self, cost, score):
        """The point of (cost, score); follows the plot when it moves."""
        return self.x_axis.get_start() + np.array([self._x(cost), self._y(score), 0])

    def line(self, pts, color, sw=4):
        return VMobject().set_points_as_corners([self.p(*q) for q in pts]).set_stroke(color, sw)


def hbar(length, color, h=0.4, radius=0.05):
    """A bar ``length`` long, its left end at the origin, its right end rounded off."""
    w = max(length, 2 * radius + 1e-3)
    r = RoundedRectangle(width=w, height=h, corner_radius=radius, stroke_width=0, fill_color=color, fill_opacity=1.0)
    return r.move_to([w / 2, 0, 0])


class Cells(VGroup):
    """``n`` small squares, row by row: one per item of a long, repetitive job."""

    def __init__(self, n, cols, cell=0.1, gap=0.03, color=TRACK_C):
        super().__init__()
        self.n, self.cols, self.pitch = n, cols, cell + gap
        for k in range(n):
            r, c = divmod(k, cols)
            sq = Square(side_length=cell, stroke_width=0, fill_color=color, fill_opacity=1.0)
            sq.move_to([c * self.pitch, -r * self.pitch, 0])
            self.add(sq)

    def arrive(self, run_time):
        """The squares appear row by row, top to bottom."""
        rows = (self.n + self.cols - 1) // self.cols
        base = [sq.get_fill_opacity() for sq in self]

        def step(_, a):
            for k, sq in enumerate(self):
                r = k // self.cols
                sq.set_fill(opacity=base[k] * float(np.clip(a * (rows + 6) / 6 - r / 6, 0, 1)))

        for sq in self:
            sq.set_fill(opacity=0)
        return UpdateFromAlphaFunc(self, step, run_time=run_time, rate_func=linear)

    def sweep(self, color, run_time, upto=None, skip=(), skip_color=None):
        """The job is done cell after cell: each turns ``color`` as the sweep passes
        (those in ``skip`` turn ``skip_color``)."""
        upto = self.n if upto is None else upto
        skip = set(skip)
        base = [sq.get_fill_color() for sq in self]

        def step(_, a):
            done = int(round(a * upto))
            for k, sq in enumerate(self):
                if k < done:
                    sq.set_fill(skip_color if (k in skip and skip_color is not None) else color, opacity=1.0)
                else:
                    sq.set_fill(base[k], opacity=1.0)

        return UpdateFromAlphaFunc(self, step, run_time=run_time, rate_func=linear)


class Model(VGroup):
    """A model as a cream card with its name: where a request is answered."""

    def __init__(self, name, color, w=2.6, h=0.9, fs=26):
        super().__init__()
        self.box = RoundedRectangle(width=w, height=h, corner_radius=0.16, stroke_color=color, stroke_width=3,
                                    fill_color=PANEL, fill_opacity=1.0)
        self.label = lbl(name, fs=fs, weight="MEDIUM")
        self.label.move_to(self.box)
        self.shade = soft_shadow(self.box, spread=0.16, drop=0.05, radius=0.16)
        # an animation of the box alone lifts it out of this group and above its name: the order is fixed by z
        self.box.set_z_index(1)
        self.label.set_z_index(2)
        self.add(self.shade, self.box, self.label)

    def at(self, x, y):
        """Put the box's centre (not the box and its shadow) at (x, y)."""
        return self.shift(np.array([x, y, 0]) - self.box.get_center())


def topic(text, fs=22, color=OPUS_C, h=0.52):
    """A subject of work, as a small pill: its name in ink, its edge in the colour of what
    happens to it."""
    t = lbl(text, fs=fs)
    box = RoundedRectangle(width=t.body.width + 0.56, height=h, corner_radius=h / 2, stroke_color=color,
                           stroke_width=2.4, fill_color=PANEL, fill_opacity=1.0).set_z_index(1)
    t.shift([box.get_center()[0] - t.body.get_center()[0], box.get_center()[1] - t.get_center()[1], 0]).set_z_index(2)
    g = VGroup(box, t)
    g.box, g.label = box, t
    return g


def elbow(*pts, color=MUTED, sw=3, tip=True):
    """An orthogonal path through ``pts``; with an arrow tip at the end."""
    if not tip:
        return polyline(*pts).set_stroke(color, sw)
    a, b = np.array(pts[-2], dtype=float), np.array(pts[-1], dtype=float)
    d = (b - a) / np.linalg.norm(b - a)
    n = np.array([-d[1], d[0], 0])
    # the line stops inside the head: drawn to the tip, its square end would poke out on both sides of the point
    path = polyline(*pts[:-1], b - d * 0.12).set_stroke(color, sw)
    head = Polygon(b, b - d * 0.2 + n * 0.1, b - d * 0.2 - n * 0.1, stroke_width=0, fill_color=color, fill_opacity=1)
    g = VGroup(path, head)
    g.path, g.head = path, head
    return g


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


def pulse_stroke(mob, run_time, color=None, period=1.1, k=0.5, grow=1.5):
    """A line that is already drawn darkens and thickens a little, and comes back."""
    parts = [m for m in mob.family_members_with_points() if m.get_stroke_width() > 0]
    base = [(m, m.get_stroke_color(), m.get_stroke_width()) for m in parts]
    n = max(1, round(run_time / period))

    def step(_, a):
        v = 0.5 - 0.5 * math.cos(2 * math.pi * n * a)
        for m, c, w in base:
            m.set_stroke(interpolate_color(ManimColor(c), ManimColor(deep(color or c, k)), v), width=w * (1 + (grow - 1) * v))

    return UpdateFromAlphaFunc(VGroup(*parts), step, run_time=run_time, rate_func=linear)
