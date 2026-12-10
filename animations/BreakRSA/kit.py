"""kit.py: the pictures of the "Did Anthropic Break RSA?" film.

``Ring``        a clock with n hours (arithmetic modulo n): a dot hops around it, one
                multiplication per hop, leaving chords behind (RSA's lock, scene 1).
``digit_block`` a real number as a wall of Menlo digits, ``cols`` to a row.
``TLSTable``    the measured handshakes: site, key exchange, certificate (scenes 2, 6).
``Plot``        a plain chart frame (no LaTeX): ``X(v)``, ``Y(v)``, ticks, labels.
``lattice``     a small 2D lattice with two basis vectors (the post-quantum maths).
``QuoteCard``   a verbatim quotation, line by line, whose phrases can be lit up.
``Ladder``      bars of "bits of security" on one axis (scene 5).
"""

from __future__ import annotations

import numpy as np
from manimx import *

PUB_C = SKY  # public numbers, RSA
SEC_C = GOLD  # secrets: the primes, the private key
MSG_C = AMBER  # the message
EC_C = LILAC  # elliptic curves
PQ_C = MINT  # post-quantum: ML-KEM, lattices
WARN_C = BAD


# ---- arithmetic modulo n, drawn ---------------------------------------------------- #
class Ring(VGroup):
    """A clock face with ``n`` hours; hour ``x`` sits at angle 90° - 360° x / n."""

    def __init__(self, n, center, radius, color=FAINT, ticks=8):
        super().__init__()
        self.n, self.c, self.r = n, np.array([*center[:2], 0.0], dtype=float), radius
        self.face = Circle(radius=radius, color=color).move_to(self.c).set_stroke(color, 3)
        self.marks = VGroup()
        for k in range(ticks):
            a = np.pi / 2 - 2 * np.pi * k / ticks
            u = np.array([np.cos(a), np.sin(a), 0])
            self.marks.add(Line(self.c + u * (radius - 0.09), self.c + u * (radius + 0.09)).set_stroke(MUTED, 2))
        self.zero = line_txt("0", fs=20, color=MUTED).move_to(self.c + UP * (radius - 0.32))
        self.add(self.face, self.marks, self.zero)

    def at(self, x, inset=0.0):
        a = np.pi / 2 - 2 * np.pi * (x % self.n) / self.n
        return self.c + (self.r - inset) * np.array([np.cos(a), np.sin(a), 0])

    def label_at(self, x, text, color, fs=22, out=0.42):
        """A label just outside hour ``x``."""
        a = np.pi / 2 - 2 * np.pi * (x % self.n) / self.n
        u = np.array([np.cos(a), np.sin(a), 0])
        lab = line_txt(text, fs=fs, color=color, weight="BOLD")
        lab.move_to(self.c + u * (self.r + out + 0.12 * abs(u[0]) * len(text)))
        return lab


class Hops(VGroup):
    """A dot that hops through the points ``pts`` as ``t`` runs from 0 to len(pts) - 1,
    drawing the chords it has crossed (the last ``trail`` of them, or all of them when
    ``trail`` is None). One hop = one multiplication on a ring, one addition on a curve."""

    def __init__(self, pts, color, trail=None, r=0.09):
        super().__init__()
        self.pts = [np.array(p, dtype=float) for p in pts]
        self.trail = trail
        self.t = ValueTracker(0.0)
        self.hue = color
        self.dot = glow_dot(color, r=r)
        self.lines = VMobject()
        self.add(self.lines, self.dot)
        self.add_updater(lambda m: m.refresh())
        self.refresh()

    def refresh(self):
        pts = self.pts
        t = float(np.clip(self.t.get_value(), 0, len(pts) - 1))
        i = int(np.floor(t))
        f = t - i
        moving = f > 1e-9 and i + 1 < len(pts)
        p = pts[i] + (pts[i + 1] - pts[i]) * rate_functions.ease_in_out_sine(f) if moving else pts[i]
        self.dot.move_to(p)
        lo = 0 if self.trail is None else max(0, i - self.trail)
        segs = VGroup()
        for k in range(lo, i):
            a = 0.85 if self.trail is None else 0.15 + 0.7 * (k - lo + 1) / max(1, i - lo)
            segs.add(Line(pts[k], pts[k + 1]).set_stroke(self.hue, 2.2, opacity=a))
        if moving:
            segs.add(Line(pts[i], p).set_stroke(self.hue, 2.2, opacity=0.85))
        self.lines.become(segs if len(segs) else VMobject())
        return self


def sup_line(parts, fs=24, color=INK):
    """A formula from (text, is_superscript) pieces, without LaTeX:
    ``sup_line([("y", 0), ("2", 1), ("= x", 0), ("3", 1), ("+ 7", 0)])``. Base pieces
    share one baseline (``line_txt`` boxes, centred on one y), whatever their
    descenders; an exponent sits half a capital above it."""
    g, y0, cap = VGroup(), 0.0, None
    prev_sup = False
    for item in parts:
        s, sup = item[0], item[1]
        c = item[2] if len(item) > 2 else color
        m = line_txt(s, fs=round(fs * 0.62) if sup else fs, color=c)
        if cap is None and not sup:
            cap = m.height / 1.84  # a line box is 1.84 capitals tall
        if len(g):
            m.next_to(g, RIGHT, buff=0.03 if sup else (0.14 if prev_sup else 0.1))
        m.set_y(y0 + (0.62 * cap if sup else 0.0))
        g.add(m)
        prev_sup = bool(sup)
    return g


def power(base, exp, rest="", fs=28, base_c=INK, exp_c=INK, rest_c=INK, gap=0.16):
    """``base`` to the power ``exp``, then ``rest`` ("65", "17", "on the clock = 2790"),
    without LaTeX, on one baseline."""
    parts = [(base, 0, base_c), (exp, 1, exp_c)]
    if rest:
        parts.append((rest, 0, rest_c))
    return sup_line(parts, fs=fs)


def padlock(color, open_=False, w=0.5):
    """A padlock: a body and a shackle; ``open_`` lifts and swings the shackle."""
    sw = 3 * w / 0.5
    body = RoundedRectangle(width=w, height=w * 0.78, corner_radius=w * 0.14)
    body.set_stroke(color, sw).set_fill(color, 0.25)
    r, leg = w * 0.3, w * 0.16
    arc = Arc(radius=r, start_angle=0, angle=PI).set_stroke(color, sw)
    legs = VGroup(Line([r, 0, 0], [r, -leg, 0]), Line([-r, 0, 0], [-r, -leg, 0])).set_stroke(color, sw)
    shackle = VGroup(arc, legs)
    shackle.move_to(body.get_top() + UP * (shackle.height / 2 - 0.01))
    if open_:
        shackle.shift(UP * w * 0.22)
        shackle.rotate(0.45, about_point=shackle.get_corner(DR))
    return VGroup(shackle, body)


# ---- numbers as walls of digits ------------------------------------------------------ #
def digit_block(digits, cols, fs=18, color=INK, frame=None):
    """``digits`` in rows of ``cols`` Menlo characters (the last row shorter, left
    aligned). ``frame`` = a colour draws a thin rounded box around the wall."""
    rows = [digits[i:i + cols] for i in range(0, len(digits), cols)]
    lines = VGroup(*[mono(r, fs=fs, color=color) for r in rows])
    lines.arrange(DOWN, aligned_edge=LEFT, buff=0.1)
    g = VGroup(lines)
    g.rows = lines
    if frame is not None:
        box = SurroundingRectangle(lines, buff=0.18, corner_radius=0.1).set_stroke(frame, 2, opacity=0.8)
        box.set_fill(frame, opacity=0.06)
        g.add_to_back(box)
        g.box = box
    return g


# ---- the measured handshakes -------------------------------------------------------------- #
class TLSTable(VGroup):
    """One row per site: name, key exchange (X25519 lilac, MLKEM768 mint), certificate
    key (RSA sky, EC lilac) and, optionally, the key of the authority that signed it."""

    COLS = {"site": -6.6, "kex": -3.35, "cert": -0.4, "ca": 1.65}

    def __init__(self, rows, top=1.95, pitch=0.355, fs=21, with_ca=False):
        super().__init__()
        self.pitch = pitch
        heads = [("site", "site"), ("kex", "key exchange"), ("cert", "certificate")]
        if with_ca:
            heads.append(("ca", "signed by"))
        self.heads = VGroup()
        for key, label in heads:
            h = line_txt(label, fs=20, color=MUTED, weight="BOLD")
            put(h, self.COLS[key], top + 0.5)
            self.heads.add(h)
        self.rule = Line([self.COLS["site"], top + 0.27, 0], [self.right_edge(with_ca), top + 0.27, 0])
        self.rule.set_stroke(FAINT, 2)
        self.rows, self.site, self.kex, self.cert, self.ca = VGroup(), [], [], [], []
        self.ec_part, self.pq_part = {}, {}
        for i, r in enumerate(rows):
            y = top - i * pitch
            site = line_txt(r["label"], fs=fs, color=INK)
            put(site, self.COLS["site"], y)
            g = r["group"]
            kex = line_txt(g, fs=fs - 1, color=INK, font=MONO, disable_ligatures=True)
            kex.body.set_color(EC_C)
            if g.startswith("X25519MLKEM"):
                kex.body[6:].set_color(PQ_C)
                self.ec_part[i] = kex.body[:6]
                self.pq_part[i] = kex.body[6:]
            else:
                self.ec_part[i] = kex.body
            put(kex, self.COLS["kex"], y)
            cert = line_txt(r["leaf"], fs=fs - 1, color=PUB_C if r["leaf"].startswith("RSA") else EC_C, font=MONO)
            put(cert, self.COLS["cert"], y)
            row = VGroup(site, kex, cert)
            if with_ca:
                ca_key = r["cas"][0]
                ca = line_txt(ca_key, fs=fs - 1, color=PUB_C if ca_key.startswith("RSA") else EC_C, font=MONO)
                put(ca, self.COLS["ca"], y)
                row.add(ca)
                self.ca.append(ca)
            self.site.append(site)
            self.kex.append(kex)
            self.cert.append(cert)
            self.rows.add(row)
        self.add(self.heads, self.rule, self.rows)

    def right_edge(self, with_ca):
        return (self.COLS["ca"] + 1.55) if with_ca else (self.COLS["cert"] + 1.65)

    def column_box(self, key, color):
        """A soft band behind one column (its header and its cells)."""
        cells = {"site": self.site, "kex": self.kex, "cert": self.cert, "ca": self.ca}[key]
        idx = {"site": 0, "kex": 1, "cert": 2, "ca": 3}[key]
        g = VGroup(self.heads[idx], *cells)
        box = SurroundingRectangle(g, buff=0.12, corner_radius=0.1).set_stroke(color, 2, opacity=0.9)
        box.set_fill(color, opacity=0.07)
        return box


# ---- a chart frame without LaTeX -------------------------------------------------------- #
class Plot(VGroup):
    """Axes from (x0, y0) to (x1, y1) in scene units, for values in [vx0, vx1] x
    [vy0, vy1]. Ticks are added with ``xtick`` / ``ytick``."""

    def __init__(self, box, vx, vy, color=FAINT):
        super().__init__()
        (self.x0, self.y0, self.x1, self.y1), (self.vx0, self.vx1), (self.vy0, self.vy1) = box, vx, vy
        self.xaxis = Line([self.x0, self.y0, 0], [self.x1, self.y0, 0]).set_stroke(MUTED, 2)
        self.yaxis = Line([self.x0, self.y0, 0], [self.x0, self.y1, 0]).set_stroke(MUTED, 2)
        self.ticks = VGroup()
        self.add(self.xaxis, self.yaxis, self.ticks)

    def X(self, v):
        return self.x0 + (v - self.vx0) / (self.vx1 - self.vx0) * (self.x1 - self.x0)

    def Y(self, v):
        return self.y0 + (v - self.vy0) / (self.vy1 - self.vy0) * (self.y1 - self.y0)

    def P(self, vx, vy):
        return np.array([self.X(vx), self.Y(vy), 0])

    def xtick(self, v, label, fs=18):
        x = self.X(v)
        m = Line([x, self.y0, 0], [x, self.y0 - 0.1, 0]).set_stroke(MUTED, 2)
        t = line_txt(label, fs=fs, color=MUTED).next_to([x, self.y0 - 0.1, 0], DOWN, buff=0.06)
        self.ticks.add(m, t)

    def ytick(self, v, label, fs=18, grid=True):
        y = self.Y(v)
        m = Line([self.x0 - 0.1, y, 0], [self.x0, y, 0]).set_stroke(MUTED, 2)
        t = line_txt(label, fs=fs, color=MUTED).next_to([self.x0 - 0.12, y, 0], LEFT, buff=0.08)
        self.ticks.add(m, t)
        if grid:
            self.ticks.add(DashedLine([self.x0, y, 0], [self.x1, y, 0], dash_length=0.06).set_stroke(FAINT, 1.5))


def lattice(center, n=8, b1=(0.62, 0.12), b2=(0.22, 0.55), color=PQ_C, r=0.05, half=(2.1, 1.3)):
    """A patch of a 2D lattice: every integer combination of two basis vectors,
    with the two vectors drawn as arrows from the middle point."""
    c = np.array([*center[:2], 0.0], dtype=float)
    b1, b2 = np.array([*b1, 0.0]), np.array([*b2, 0.0])
    dots = VGroup(*[Dot(c + i * b1 + j * b2, radius=r, color=color)
                    for i in range(-n, n + 1) for j in range(-n, n + 1)])
    keep = VGroup(*[d for d in dots if abs(d.get_center()[0] - c[0]) < half[0] and abs(d.get_center()[1] - c[1]) < half[1]])
    v1 = Arrow(c, c + b1, buff=0, stroke_width=4, color=INK, tip_length=0.14, max_tip_length_to_length_ratio=0.4)
    v2 = Arrow(c, c + b2, buff=0, stroke_width=4, color=INK, tip_length=0.14, max_tip_length_to_length_ratio=0.4)
    return VGroup(keep, v1, v2)


# ---- quotations ---------------------------------------------------------------------------- #
class QuoteCard(VGroup):
    """A verbatim quotation (one Text per line, ligatures off so characters can be
    indexed) in a panel, with its source under it."""

    def __init__(self, lines, source=None, width=None, fs=22, color=INK, frame=MUTED, pad=0.6):
        super().__init__()
        self.texts = VGroup(*[txt(s, fs=fs, color=color, disable_ligatures=True) for s in lines])
        self.texts.arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        self.strings = list(lines)
        self.marks = []  # highlights made by mark(): they leave with the card (gone())
        body = VGroup(self.texts)
        if source:
            self.src = txt(source, fs=18, color=MUTED, slant=ITALIC)
            self.src.next_to(self.texts, DOWN, buff=0.26, aligned_edge=LEFT)
            body.add(self.src)
        body.set_z_index(2)  # over the highlight bands (z 1), which sit over the panel
        w = max(body.width + 0.7, width or 0)
        self.box = RoundedRectangle(width=w, height=body.height + pad, corner_radius=0.14)
        self.box.set_stroke(frame, 2, opacity=0.8).set_fill(PANEL, opacity=0.95)
        self.box.move_to(body)
        self.bar = Line(self.box.get_corner(UL) + RIGHT * 0.12 + DOWN * 0.18,
                        self.box.get_corner(DL) + RIGHT * 0.12 + UP * 0.18).set_stroke(frame, 4)
        self.add(self.box, self.bar, body)

    def chars(self, phrase):
        """The characters of ``phrase`` (which must sit on one line)."""
        for t, s in zip(self.texts, self.strings):
            i = s.find(phrase)
            if i >= 0:
                # ligatures off: one submobject per character, spaces included (zero width)
                assert len(t.submobjects) == len(s), (s, len(t.submobjects))
                return VGroup(*t.submobjects[i:i + len(phrase)])
        raise ValueError(phrase)

    def mark(self, phrase, color):
        """A highlight behind ``phrase``: a tinted band (fade it in)."""
        g = self.chars(phrase)
        band = SurroundingRectangle(g, buff=0.06, corner_radius=0.05).set_stroke(width=0)
        band.set_fill(color, opacity=0.24)
        band.set_z_index(1)
        under = Line(g.get_corner(DL) + DOWN * 0.06, g.get_corner(DR) + DOWN * 0.06).set_stroke(color, 3)
        m = VGroup(band, under)
        self.marks.append(m)
        return m

    def gone(self, rt=0.4):
        """The card and its highlights, faded out together."""
        return [FadeOut(self, run_time=rt), *[FadeOut(m, run_time=rt) for m in self.marks]]


# ---- bits of security ----------------------------------------------------------------------- #
class Ladder(VGroup):
    """Horizontal bars on a shared "bits of security" axis."""

    def __init__(self, items, x0=-3.2, x1=5.6, top=1.4, pitch=0.95, vmax=200, h=0.5):
        super().__init__()
        self.x0, self.x1, self.vmax, self.h = x0, x1, vmax, h
        self.bars, self.labels, self.values, self.y = VGroup(), VGroup(), VGroup(), {}
        for i, (name, bits, color) in enumerate(items):
            y = top - i * pitch
            self.y[name] = y
            lab = line_txt(name, fs=24, color=color, weight="BOLD")
            lab.move_to([x0 - 0.3, y, 0], aligned_edge=RIGHT)
            bar = self.bar(bits, y, color)
            val = line_txt(f"{bits:g} bits", fs=22, color=INK).next_to(bar, RIGHT, buff=0.15)
            self.labels.add(lab)
            self.bars.add(bar)
            self.values.add(val)
        ybot = top - (len(items) - 1) * pitch - 0.6
        self.axis = Line([x0, ybot, 0], [x1, ybot, 0]).set_stroke(MUTED, 2)
        self.ticks = VGroup()
        for v in range(0, vmax + 1, 50):
            x = self.X(v)
            self.ticks.add(Line([x, ybot, 0], [x, ybot - 0.1, 0]).set_stroke(MUTED, 2))
            self.ticks.add(line_txt(str(v), fs=18, color=MUTED).next_to([x, ybot - 0.1, 0], DOWN, buff=0.06))
        self.ybot = ybot
        self.add(self.axis, self.ticks, self.labels, self.bars, self.values)

    def X(self, v):
        return self.x0 + v / self.vmax * (self.x1 - self.x0)

    def bar(self, bits, y, color, dashed=False):
        w = max(1e-3, self.X(bits) - self.x0)
        r = Rectangle(width=w, height=self.h).move_to([self.x0 + w / 2, y, 0])
        if dashed:
            r = DashedVMobject(r, num_dashes=40).set_stroke(color, 2.5)
            return r
        return r.set_stroke(color, 2.5).set_fill(color, opacity=0.35)
