"""kit.py: the pieces of the Connector film (after ``from manimx import *``).

One stage carries the film, left to right, in the order a request crosses it:

    the Claude window (its conversation)  =cable=  the connector  --wire--  the app (Jira)

* ``ChatWindow``: a cream window titled Claude, with a socket on its right edge;
* ``Connector``: the connector's card (its name, the host of its server, the key once
  you have signed in) and the cable that ends in a plug;
* ``Board``: the app, a list of tickets;
* ``ToolMenu``: the real list of the tools Atlassian's connector offers (facts.json);
* small glyphs: a key, a lock, Jira's blocker sign, a tick and a cross on round buttons.

Colour is identity and never changes: clay (the page's one accent) is the connector and
whatever belongs to it (its edge, its cable and plug, the key); blue is the app's side;
green is what you allow; red marks a blocker, always with its own shape.
"""

from __future__ import annotations

import numpy as np
from manimx import *  # noqa: F403

# Manim wraps a Text at the width of the frame *in pixels*: a label that stays on one line
# at 1080p breaks in the 256-pixel frames that time the cues (tools/narration/cue_times.py).
# Text is laid out for the film's own frame, whatever is rendered (as in the Rattle, Opus56,
# RAGWrong, Mistral5 and SoftwareFactory kits).
import manimpango  # noqa: E402

if not getattr(manimpango.text2svg, "_film_frame", False):
    _text2svg = manimpango.text2svg

    def _text2svg_for_the_film(settings, size, line_spacing, disable_liga, file_name, start_x, start_y,
                               width, height, text, *rest, **kw):
        return _text2svg(settings, size, line_spacing, disable_liga, file_name, start_x, start_y,
                         max(width, 1920), max(height, 1080), text, *rest, **kw)

    _text2svg_for_the_film._film_frame = True
    manimpango.text2svg = _text2svg_for_the_film

# ---- the film's colour language ---------------------------------------------------- #
CONN_C = GOLD  # the connector: clay, the one accent
APP_C = SKY  # Jira and the app's side
CONF_C = MINT  # Confluence tools
COMPASS_C = "#7D2F6B"  # Compass tools (plum: passes with clay and blue for colour-blind eyes)
SHARED_C = MUTED  # tools for every Atlassian product
YOU_C = GOOD  # what you allow
BLOCK_C = BAD  # a blocker (always with its sign: red is close to clay on this page)
QUIET_C = mix(BG, MUTED, 0.45)  # out of reach
BAR_C = CODE_BAR
SOCKET_C = mix(PANEL, MUTED, 0.38)


def tint(color, k=0.16):
    """A flat tint of ``color`` (opacity 1): mixed from cream, never translucent."""
    return mix(PANEL, color, k)


def deep(color, k=0.4):
    """``color`` darkened with ink: a highlight on this page gets darker, not paler."""
    return mix(color, INK, k)


def lbl(s, fs=20, color=INK, **kw):
    """A label in a line box (rows of labels share a baseline)."""
    return line_txt(s, fs=fs, color=color, **kw)


def code(s, fs=16, color=INK, **kw):
    """Code in Menlo, in a line box."""
    return line_txt(s, fs=fs, color=color, font=MONO, **kw)


def flat(m, color):
    """A shape filled with one flat colour and no outline."""
    return m.set_fill(color, opacity=1.0).set_stroke(width=0)


# ---- glyphs ----------------------------------------------------------------------- #
def key_glyph(color=CONN_C, s=1.0):
    """A key: a ring, a shaft, two teeth. ``s`` scales it (1.0 is about 0.5 wide)."""
    bow = flat(Circle(radius=0.12 * s), color)
    hole = flat(Circle(radius=0.05 * s), PANEL)
    shaft = flat(Rectangle(width=0.34 * s, height=0.065 * s), color)
    shaft.move_to(bow.get_right() + RIGHT * (0.17 - 0.02) * s)
    teeth = VGroup(*[
        flat(Rectangle(width=0.05 * s, height=0.09 * s), color).move_to(
            shaft.get_right() + LEFT * dx * s + DOWN * 0.07 * s)
        for dx in (0.04, 0.13)
    ])
    return VGroup(bow, shaft, teeth, hole)


def lock_glyph(color=MUTED, s=1.0):
    """A padlock: out of reach."""
    body = flat(RoundedRectangle(width=0.22 * s, height=0.17 * s, corner_radius=0.03 * s), color)
    shackle = Arc(radius=0.065 * s, start_angle=0, angle=PI, stroke_color=color, stroke_width=3.0 * s)
    shackle.move_to(body.get_top() + UP * (0.065 * s / 2 - 0.005))
    return VGroup(shackle, body)


def blocker_glyph(r=0.095):
    """Jira's sign for the priority Blocker: a red disc crossed by a bar."""
    disc = flat(Circle(radius=r), BLOCK_C)
    bar = flat(Rectangle(width=r * 1.25, height=r * 0.38), PANEL)
    return VGroup(disc, bar)


def round_button(kind, r=0.16):
    """An approval button: a ring with a tick (``"yes"``) or a cross (``"no"``)."""
    color = YOU_C if kind == "yes" else MUTED
    ring = Circle(radius=r, stroke_color=color, stroke_width=2.2).set_fill(PANEL, opacity=1.0)
    mark = (make_tick(color, sw=3.5, scale=0.32) if kind == "yes" else make_cross(color, sw=3.5, scale=0.22))
    mark.move_to(ring)
    g = VGroup(ring, mark)
    g.ring, g.mark, g.color = ring, mark, color
    return g


def menu_glyph(color=MUTED, w=0.3):
    """Three short lines: a menu."""
    return VGroup(*[
        Line(LEFT * w / 2, RIGHT * w / 2).set_stroke(color, width=3) for _ in range(3)
    ]).arrange(DOWN, buff=0.065)


# ---- the Claude window ------------------------------------------------------------ #
class ChatWindow(VGroup):
    """A cream window titled Claude: the conversation, and all Claude sees. Sockets sit
    on its right edge (``sockets[i]``; one unless ``n_sockets`` says otherwise)."""

    def __init__(self, w=4.9, h=6.0, n_sockets=1, socket_ys=None):
        super().__init__()
        sheet = RoundedRectangle(width=w, height=h, corner_radius=0.16, stroke_color=FAINT, stroke_width=1.5)
        sheet.set_fill(PANEL, opacity=1.0)
        shade = soft_shadow(sheet)
        bar = flat(RoundedRectangle(width=w, height=0.52, corner_radius=0.16), BAR_C).align_to(sheet, UP)
        mend = flat(Rectangle(width=w - 0.04, height=0.18), BAR_C).align_to(bar, DOWN)  # square lower corners
        name = lbl("Claude", fs=20, weight="BOLD")
        name.move_to(bar).align_to(sheet, LEFT).shift(RIGHT * 0.32)
        self.add(shade, sheet, bar, mend, name)
        self.sheet, self.bar, self.name = sheet, bar, name
        ys = socket_ys if socket_ys is not None else [0.0] * n_sockets
        self.sockets = VGroup(*[self._socket().move_to(sheet.get_right() + UP * y) for y in ys])
        self.sockets.set_z_index(1)  # over the window's outline when it is drawn darker
        self.add(self.sockets)

    @staticmethod
    def _socket(h=0.6):
        plate = flat(RoundedRectangle(width=0.22, height=h, corner_radius=0.07), SOCKET_C)
        holes = VGroup(*[
            flat(Rectangle(width=0.11, height=0.05), deep(MUTED, 0.35)).move_to(plate.get_center() + UP * dy)
            for dy in (0.12, -0.12)
        ])
        g = VGroup(plate, holes)
        g.plate = plate
        return g

    @property
    def top(self):
        """The y where the conversation starts (under the title bar)."""
        return self.bar.get_bottom()[1] - 0.28

    @property
    def left(self):
        return self.sheet.get_left()[0] + 0.3

    @property
    def right(self):
        return self.sheet.get_right()[0] - 0.3

    def edge(self, color=INK, width=4):
        """The window's outline, to draw over it: what Claude sees ends here."""
        return self.sheet.copy().set_fill(opacity=0).set_stroke(color, width=width)


def user_msg(text, fs=20):
    """A message from you: a tinted bubble (it sits at the right of the window)."""
    t = lbl(text, fs=fs)
    box = flat(RoundedRectangle(width=t.width + 0.46, height=t.height + 0.14, corner_radius=0.14),
               mix(PANEL, MUTED, 0.16))
    t.move_to(box)
    g = VGroup(box, t)
    g.box, g.text = box, t
    return g


def msg_pill(text, color, fs=17):
    """An MCP message, as a pill: the method asked for, or what comes back."""
    t = code(text, fs=fs, color=deep(color, 0.2))
    box = RoundedRectangle(width=t.width + 0.36, height=0.44, corner_radius=0.13, stroke_color=color, stroke_width=2)
    box.set_fill(tint(color, 0.1), opacity=1.0)
    t.move_to(box)
    return VGroup(box, t)


def typing_dots(color=MUTED, r=0.065):
    """Claude is writing: three dots."""
    return VGroup(*[flat(Circle(radius=r), color) for _ in range(3)]).arrange(RIGHT, buff=0.1)


def bounce(dots, run_time, period=0.9):
    """The three dots rise and fall one after the other, for ``run_time``."""
    base = [d.get_center().copy() for d in dots]
    n = max(1, round(run_time / period))

    def step(_, a):
        for k, (d, p) in enumerate(zip(dots, base)):
            u = (a * n - k * 0.18) % 1.0
            d.move_to(p + UP * 0.09 * max(0.0, np.sin(2 * np.pi * u)))

    return UpdateFromAlphaFunc(Mobject(), step, run_time=run_time, rate_func=linear, remover=True)


class ToolCall(VGroup):
    """A tool call as Claude writes it: the tool's name, then each argument (its name and,
    once filled in, its value), and two buttons for your answer. The values are separate
    pieces (``values``) so they can be filled in after the names."""

    def __init__(self, name, args, w, fs=16):
        super().__init__()
        head = code(name, fs=fs + 1, color=deep(APP_C, 0.15), weight="BOLD")
        rows, keys, values = [], [], []
        for k, v in args:
            kt = code(k, fs=fs, color=MUTED)
            vt = code(v, fs=fs)
            vt.next_to(kt, RIGHT, buff=0.14)
            vt.shift(UP * (baseline_of(kt) - baseline_of(vt)))
            rows.append(VGroup(kt, vt))
            keys.append(kt)
            values.append(vt)
        body = VGroup(head, *rows).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        # an argument whose name is blank continues the value above it (a second line)
        for (k, _), row, above in zip(args, rows, [None] + rows[:-1]):
            if not k.strip() and above is not None:
                row[1].align_to(above[1], LEFT)
        yes, no = round_button("yes", r=0.15), round_button("no", r=0.15)
        buttons = VGroup(no, yes).arrange(RIGHT, buff=0.16)
        box = RoundedRectangle(width=w, height=body.height + 0.32 + buttons.height + 0.12, corner_radius=0.12,
                               stroke_color=tint(APP_C, 0.45), stroke_width=1.5)
        box.set_fill(tint(APP_C, 0.06), opacity=1.0)
        body.move_to(box).align_to(box, LEFT).align_to(box, UP).shift(RIGHT * 0.24 + DOWN * 0.16)
        # your answer: a row of its own, at the bottom right
        buttons.move_to([box.get_right()[0] - 0.2 - buttons.width / 2, box.get_bottom()[1] + 0.14 + buttons.height / 2, 0])
        self.add(box, head, *keys, *values, buttons)
        self.box, self.head, self.keys, self.values = box, head, VGroup(*keys), VGroup(*values)
        self.yes, self.no, self.buttons = yes, no, buttons
        assert body.get_bottom()[1] > buttons.get_top()[1] + 0.04 or body[-1].get_right()[0] < buttons.get_left()[0] - 0.2
        assert max(m.get_right()[0] for m in [head, *rows]) < box.get_right()[0] - 0.12, "an argument leaves the box"


def ticket_row(key, summary, blocker=False, fs=17, key_w=1.12):
    """One ticket: Jira's blocker sign (or room for it), the key, the summary."""
    sign = blocker_glyph() if blocker else flat(Circle(radius=0.095), PANEL).set_fill(opacity=0)
    k = code(key, fs=fs - 1, color=MUTED)
    s = lbl(summary, fs=fs)
    k.next_to(sign, RIGHT, buff=0.16)
    s.move_to(k.get_left() + RIGHT * (key_w + s.width / 2))
    s.shift(UP * (baseline_of(k) - baseline_of(s)))
    g = VGroup(sign, k, s)
    g.sign, g.key, g.summary, g.blocker = sign, k, s, blocker
    return g


class ResultBlock(VGroup):
    """What a tool sends back, as Claude receives it: rows of plain text (key, summary,
    priority), no icons."""

    def __init__(self, rows, w, fs=16):
        super().__init__()
        lines = []
        for k, summary, _ in rows:
            kt = code(k, fs=fs - 1, color=MUTED)
            st = lbl(summary, fs=fs)
            pt = lbl("Blocker", fs=fs - 1, color=MUTED)
            st.move_to(kt.get_left() + RIGHT * (1.12 + st.width / 2))
            st.shift(UP * (baseline_of(kt) - baseline_of(st)))
            lines.append(VGroup(kt, st, pt))
        col = max(ln[1].get_right()[0] for ln in lines) + 0.26
        for ln in lines:  # the priorities line up in a column of their own
            ln[2].move_to([col + ln[2].width / 2, 0, 0])
            ln[2].shift(UP * (baseline_of(ln[0]) - baseline_of(ln[2])))
        lines = VGroup(*lines).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
        box = RoundedRectangle(width=w, height=lines.height + 0.26, corner_radius=0.12,
                               stroke_color=tint(APP_C, 0.45), stroke_width=1.5)
        box.set_fill(PANEL, opacity=1.0)
        lines.move_to(box).align_to(box, LEFT).shift(RIGHT * 0.22)
        self.add(box, lines)
        self.box, self.lines = box, lines
        assert lines.get_right()[0] < box.get_right()[0] - 0.12, "a result row leaves its box"


def settings_strip(w, name="Atlassian"):
    """Claude's settings, the part that lists connectors: a name and its Connect button."""
    head = lbl("Connectors", fs=18, color=MUTED, weight="BOLD")
    nm = lbl(name, fs=21)
    btn = flat(RoundedRectangle(width=1.75, height=0.52, corner_radius=0.26), CONN_C)
    bt = lbl("Connect", fs=19, color=PANEL, weight="BOLD").move_to(btn)
    button = VGroup(btn, bt)
    box = RoundedRectangle(width=w, height=1.45, corner_radius=0.12, stroke_color=FAINT, stroke_width=1.5)
    box.set_fill(mix(PANEL, MUTED, 0.05), opacity=1.0)
    head.move_to(box.get_corner(UL) + RIGHT * (0.24 + head.width / 2) + DOWN * 0.34)
    button.move_to(box.get_corner(DR) + LEFT * (0.22 + button.width / 2) + UP * 0.42)
    nm.move_to([box.get_left()[0] + 0.24 + nm.width / 2, button.get_center()[1], 0])
    g = VGroup(box, head, nm, button)
    g.button, g.btn = button, btn
    return g


# ---- the connector ---------------------------------------------------------------- #
class Connector(VGroup):
    """The connector: a card with the name of the company behind the app and the host of
    its server, and a cable that ends in a plug; once you have signed in, your key rides on the plug.

    ``cable_len`` is the slack between the card and the plug; ``plug_to(x)`` gives the
    shift that puts the plug's tip at ``x`` (the cable stretches, the card stays)."""

    def __init__(self, name="Atlassian", host="mcp.atlassian.com", fs=24, cable_len=0.3,
                 with_key=False, menu_count=None, show_host=True, w=None, pad=0.46):
        super().__init__()
        title = lbl(name, fs=fs, weight="BOLD")
        parts = [title]
        url = code(host, fs=16, color=MUTED) if (host and show_host) else None
        if url is not None:
            parts.append(url)
        body = VGroup(*parts).arrange(DOWN, buff=0.12, aligned_edge=LEFT)
        self.menu = None
        first = title  # the first row: the name, the menu if it is shown, and the key at its right
        if menu_count is not None:
            g = menu_glyph(MUTED, w=0.22)
            n = lbl(str(menu_count), fs=18, color=MUTED)
            self.menu = VGroup(g, n).arrange(RIGHT, buff=0.1)
            self.menu.next_to(title, RIGHT, buff=0.3)
            self.menu.shift(UP * (title.get_center()[1] - self.menu.get_center()[1]))
            first = VGroup(title, self.menu)
        width = max(first.width, url.width if url is not None else 0) + 0.56
        width = max(width, w or 0)
        sheet = RoundedRectangle(width=width, height=max(body.height + pad, 0.92),
                                 corner_radius=0.14, stroke_color=CONN_C, stroke_width=2.5)
        sheet.set_fill(PANEL, opacity=1.0)
        VGroup(body, *([self.menu] if self.menu else [])).move_to(sheet).align_to(sheet, LEFT).shift(RIGHT * 0.28)
        shade = soft_shadow(sheet)
        # the cable and the plug, on the left
        y = sheet.get_center()[1]
        x0 = sheet.get_left()[0]
        jack = flat(RoundedRectangle(width=0.26, height=0.4, corner_radius=0.06), CONN_C)
        jack.move_to([x0 - cable_len - 0.13, y, 0])
        prongs = VGroup(*[
            flat(Rectangle(width=0.2, height=0.05), deep(CONN_C, 0.3)).move_to(
                [jack.get_left()[0] - 0.1, y + dy, 0])
            for dy in (0.12, -0.12)
        ])
        cable = Line([x0, y, 0], [jack.get_right()[0], y, 0]).set_stroke(CONN_C, width=4)
        self.add(shade, cable, sheet, jack, prongs, body)
        if self.menu is not None:
            self.add(self.menu)
        self.sheet, self.cable, self.jack, self.prongs, self.title, self.url = sheet, cable, jack, prongs, title, url
        self.shade, self.body = shade, body
        self.plug = VGroup(jack, prongs)
        self.plug.set_z_index(2)  # over the socket it goes into
        self.key = key_glyph(s=0.95)
        if with_key:
            self.add_key()

    def key_spot(self):
        """Where your key sits: on the plug, Claude's end of the cable (Claude's app holds the
        token and sends it with every call)."""
        return self.jack.get_top() + UP * 0.2

    def add_key(self):
        """Put the key on the plug: it travels with it."""
        self.key.move_to(self.key_spot()).set_z_index(2)
        self.plug.add(self.key)
        self.add(self.key)

    def tip_x(self):
        return self.prongs.get_left()[0]

    def plug_in(self, x, run_time=0.6):
        """The plug travels to ``x`` (its tip), the cable stretching behind it."""
        dx = x - self.tip_x()
        start = self.cable.get_start().copy()
        end0 = self.cable.get_end().copy()
        plug = self.plug
        p0 = plug.get_center().copy()

        def step(_, a):
            plug.move_to(p0 + RIGHT * dx * a)
            self.stretch(start, end0 + RIGHT * dx * a)

        return UpdateFromAlphaFunc(Mobject(), step, run_time=run_time, rate_func=smooth, remover=True)

    def stretch(self, start, end):
        """Redraw the cable from ``start`` to ``end`` (``become``: a Line of length zero cannot
        be put on new ends, it collapses to a point)."""
        self.cable.become(Line(start, end).set_stroke(CONN_C, width=4))

    def cable_path(self):
        """From the plug to the card: the way a message travels between Claude and the server."""
        return Line(self.prongs.get_left(), self.sheet.get_left())


# ---- the app ---------------------------------------------------------------------- #
class Board(VGroup):
    """The app: Jira, a list of tickets. ``rows[i]`` is one ticket; ``tiles[i]`` the tinted
    strip behind it (a highlight), cream at rest."""

    def __init__(self, tickets, title="Jira", fs=17, pitch=0.5, w=None):
        super().__init__()
        head = lbl(title, fs=24, color=deep(APP_C, 0.1), weight="BOLD")
        rows = VGroup(*[ticket_row(k, s, b, fs=fs) for k, s, b in tickets])
        for i, r in enumerate(rows):  # one pitch per row, by the line box (descenders do not count)
            r.shift(RIGHT * -r.get_left()[0] + UP * (-pitch * i - r.get_center()[1]))
        inner_w = max(rows.width + 0.5, head.width + 0.5)
        width = w or inner_w + 0.26
        head.next_to(rows, UP, buff=0.42).align_to(rows, LEFT)
        content = VGroup(head, rows)
        sheet = RoundedRectangle(width=width, height=content.height + 0.62, corner_radius=0.16,
                                 stroke_color=FAINT, stroke_width=1.5)
        sheet.set_fill(PANEL, opacity=1.0)
        sheet.move_to(content).align_to(content, LEFT).shift(LEFT * 0.32)
        tiles = VGroup(*[
            flat(RoundedRectangle(width=width - 0.3, height=pitch - 0.08, corner_radius=0.08), PANEL).move_to(
                [sheet.get_center()[0], r.get_center()[1], 0])
            for r in rows
        ])
        rule = Line([sheet.get_left()[0] + 0.16, head.get_bottom()[1] - 0.16, 0],
                    [sheet.get_right()[0] - 0.16, head.get_bottom()[1] - 0.16, 0]).set_stroke(FAINT, width=1.5)
        shade = soft_shadow(sheet)
        self.add(shade, sheet, tiles, rule, head, rows)
        self.sheet, self.head, self.rows, self.tiles, self.rule = sheet, head, rows, tiles, rule
        assert rows.get_right()[0] < sheet.get_right()[0] - 0.4, "a ticket runs into the board's edge (or its lock)"

    def lock_spot(self, i):
        return [self.sheet.get_right()[0] - 0.32, self.rows[i].get_center()[1], 0]


# ---- the menu --------------------------------------------------------------------- #
def product_of(tool):
    """Which Atlassian product a tool belongs to, read from its name."""
    if "Confluence" in tool or "Cql" in tool:
        return "Confluence"
    if "Compass" in tool:
        return "Compass"
    if "Jira" in tool or "Issue" in tool or "Jql" in tool:
        return "Jira"
    return "Shared"


PRODUCT_C = {"Jira": APP_C, "Confluence": CONF_C, "Compass": COMPASS_C, "Shared": SHARED_C}


class ToolMenu(VGroup):
    """Every tool of the connector, by product, in three columns: Jira; Confluence;
    Compass, then the tools shared by every product. A tool is its name, beside a dot
    of its product's colour. ``items[name]`` is one tool (``.dot``, ``.name``)."""

    def __init__(self, tools, fs=16, pitch=0.3, col_gap=0.5):
        super().__init__()
        by = {p: sorted(t for t in tools if product_of(t) == p) for p in PRODUCT_C}
        self.by = by
        self.items = {}

        def group(p):
            head = lbl(p, fs=20, color=deep(PRODUCT_C[p], 0.1), weight="BOLD")
            head.move_to(ORIGIN, aligned_edge=LEFT)
            rows = []
            for i, t in enumerate(by[p]):
                n = lbl(t, fs=fs)
                n.move_to([0, -0.44 - pitch * i, 0], aligned_edge=LEFT)  # names line up with the head
                d = Dot(radius=0.048, color=PRODUCT_C[p]).move_to(n.get_left() + LEFT * 0.17)  # the dot hangs in the gap
                it = VGroup(d, n)
                it.dot, it.name = d, n
                self.items[t] = it
                rows.append(it)
            col = VGroup(head, *rows)
            col.head, col.rows = head, VGroup(*rows)
            return col

        cols = [group("Jira"), group("Confluence")]
        third = group("Compass")
        shared = group("Shared")
        shared.next_to(third, DOWN, buff=0.34, aligned_edge=LEFT)
        cols.append(VGroup(third, shared))
        self.columns = VGroup(*cols).arrange(RIGHT, buff=col_gap, aligned_edge=UP)
        self.add(self.columns)
        self.groups = {"Jira": cols[0], "Confluence": cols[1], "Compass": third, "Shared": shared}

    def in_order(self):
        """Every tool, column by column, top to bottom (the order they arrive in)."""
        out = []
        for p in ("Jira", "Confluence", "Compass", "Shared"):
            out += [self.items[t] for t in self.by[p]]
        return out
