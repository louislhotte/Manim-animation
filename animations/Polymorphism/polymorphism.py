"""Polymorphism: one call, many forms.

A short film made to be narrated (``voice`` / ``cue``): the code and the objects carry
it, each scene keeps one caption, its takeaway. Every value, line of code, address and
instruction on screen comes from small real programs: Python 3.14 runs them and clang
compiles the C++ (``data/bake.py``, which asserts the story).

STORYBOARD (question | hero visual | what moves | takeaway)

    1 plus      what is polymorphism?       three REPL rows: 2 + 3, "2" + "3", [2] + [3],
                each value in its type's colour, with its type under it
                | each result is built the way its type builds it (the ints fuse, the
                strings and lists line up); the three plus signs light; each row turns
                into the call Python makes: int.__add__(2, 3), str.__add__, list.__add__
                | "One sign. Each type brings its own code."
    2 loop      and with your own classes?  shapes.py beside the shapes it makes, drawn
                to scale on a unit grid (Circle(1), Square(2), Triangle(4, 3))
                | the loop's s points at each shape in turn; the highlight jumps from
                print(s.area()) to that class's own return line; the shape fills with
                its unit squares and its area prints: 3.14159..., 4, 6.0
                | "One call, s.area(), runs each shape's own method."
    3 grow      why does it matter?         the same file and grid
                | the three classes fold, a Hexagon class is typed in, a hexagon joins;
                the loop's two lines never move ("unchanged") and the loop runs four
                shapes; then kinds_hex.py, the same loop without classes, grows a branch
                | "New kinds plug in. The code that uses them stays the same."
    4 lookup    how does Python find it?    the object c, its class Circle, Shape,
                object, as boxes of the names they hold; a REPL; class Shape's source
                | a gold tag carries the name through the boxes: area (c, Circle: found),
                describe (c, Circle, Shape: found), then self.area() inside describe
                starts again at c and finds Circle's
                | "Python looks in the object, then its class, then the parents."
    5 vtable    and compiled code?          a circle and a square as 16 bytes of memory,
                each pointing to its class's table of method addresses; area_of and the
                three instructions clang made of it
                | the tables fill with addresses; each pointer is drawn into its table;
                the three instructions step through for the circle (x8, x1, then the
                jump), then again for the square
                | "A virtual call reads the object's table, then jumps."

Persistent motif: the shapes (circle sky, square mint, triangle amber, hexagon lilac)
and the one call ``s.area()``: run in 2, run again in 3, looked up in 4, compiled in 5.

Data: ``data/film.json`` (``/opt/homebrew/bin/python3.14 -I data/bake.py``). C++
addresses change from run to run (ASLR); the film shows one run's and the narration
quotes none. Scenes render alone (``./render.sh plus --quick --check``) or stitched
(``./render.sh --stitch``). Pacing: ``PM_VOICE=0`` (pace for a reader at ``PM_WPS``),
``PM_QUICK``.
"""

from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np
from manimx import *

from kit import *  # noqa: F403

F = json.loads((HERE / "data" / "film.json").read_text())
VOICE = load_voice(HERE / "narration" / "voice.json", "PM")
PY = F["python"]
CPP = F["cpp"]
CLANG = "Apple clang " + re.search(r"version (\d+)", CPP["compiler"]).group(1)

NOTES = {
    "plus": f"Python {PY}: each result is what the expression returns, as the REPL prints it",
    "loop": f"shapes.py excerpt (class Shape, the constructors and the list not shown), run with Python {PY}",
    "grow": f"shapes_hex.py and kinds_hex.py, Python {PY}: both print the same four areas",
    "lookup": f"shapes.py, Python {PY}. Each class box lists the methods its class defines",
    "vtable": f"{CLANG}, -O2, arm64 (macOS): one run's addresses. area_of.cpp is compiled on its own",
}

# ---- the narration (one entry per beat) ------------------------------------------ #
INTRO_VO = ("Polymorphism means many forms. In code, it means that one call can run different code, "
            "depending on the object it is given.")
VO = {
    "plus": [
        "In Python, two plus three is five.",
        "Put the same digits in quotes, and plus glues two strings together.",
        "Between two lists, it joins the lists.",
        "So the plus sign doesn't decide what happens. Python first asks the type of the value on its left, "
        "and runs that type's own add method.",
    ],
    "loop": [
        "Your own classes can work the same way. Here are three shapes, and each class has its own area method.",
        "This loop doesn't know which shape it holds. It just calls s dot area.",
        "For the circle, that runs the circle's code: pi. For the square: four. For the triangle: six.",
        "One call, three different methods. That is polymorphism.",
    ],
    "grow": [
        "Now add a hexagon: one new class, with its own area.",
        "The loop doesn't change by a single line, and it handles the hexagon too.",
        "Without polymorphism, the loop would ask every shape what kind it is, "
        "and each new kind would mean one more branch.",
    ],
    "lookup": [
        "So how does a call like c dot area find the right code? The circle is an object with its own attributes. "
        "It refers to its class, Circle, and Circle to its parent, Shape.",
        "Python looks for area in the object first, then in its class. Circle has one, so the search stops there.",
        "Now describe. It isn't in the object, or in Circle, so Python moves on to the parent, Shape, "
        "and finds it there.",
        "Inside describe, self dot area starts the search from the circle again. "
        "Code written once, in Shape, runs the circle's own area.",
    ],
    "vtable": [
        "In C++, the compiler does the name search ahead of time. For each class, it writes a table: "
        "the address of each of its virtual methods.",
        "Each object of such a class starts with a pointer into its class's table. This circle takes sixteen bytes: "
        "that pointer, then its radius.",
        "A call to area compiles to three instructions: load the table's address from the object, "
        "load the entry for area, and jump there.",
        "Which table is decided at run time: hand it the square, and the same three instructions "
        "land in the square's code.",
    ],
}

# ---- layout ------------------------------------------------------------------------ #
ED_X0, ED_TOP, ED_W, ED_PITCH, ED_FS = -6.75, 2.55, 6.65, 0.345, 16
U = 0.66  # scene units per unit of a shape's own size: every shape is drawn to scale
CELLS = {"Circle": (2.15, 1.1), "Square": (5.25, 1.1), "Triangle": (2.15, -1.95), "Hexagon": (5.25, -1.95)}
CALLS = {"Circle": "Circle(1)", "Square": "Square(2)", "Triangle": "Triangle(4, 3)", "Hexagon": "Hexagon(1)"}
ROWS2 = {"Circle": (0, 2), "Square": (3, 5), "Triangle": (6, 8)}  # each class's rows in shapes.py's excerpt
LOOP_ROWS = (10, 11)


class _Common(NarratedMixin):
    pace = Pace.from_env("PM", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "Polymorphism"
    SUBTITLE = "One call, many forms"
    TAGLINE = f"small real programs, in Python {PY} and C++"
    RECAP = "One call, many forms: each object brings its own code."
    RULE_COLOR = GOLD
    TRACE_ENV = "PM_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("PM_WPS", 2.6))
    VO_PAD = 0.6
    SCENES = ("plus", "loop", "grow", "lookup", "vtable")

    # ---- shared pieces ---------------------------------------------------------- #
    def intro_emblem(self):
        return VGroup(icon("Circle", 0.3), icon("Square", 0.3), icon("Triangle", 0.34)).arrange(RIGHT, buff=0.16)

    def say(self, text, color=INK, fs=None, y=CAPTION_Y + 0.12, weight="MEDIUM"):
        """The caption, a little higher: clear of the source line under it."""
        return super().say(text, color=color, fs=fs, y=y, weight=weight)

    def chapter(self, label, color, note):
        h = self.section_header(label, color)
        foot = self.note(note)
        self.foot = foot
        self.play(FadeIn(h, shift=DOWN * 0.2), FadeIn(foot), run_time=0.5)
        return h

    def amb(self, *mobs, amp=0.05):
        return lambda rt: throbs(list(mobs), rt, amp=amp)

    def mark(self, ed, rows, color=GOLD, rt=0.3, opacity=0.16):
        """Move the one code highlight to ``rows`` of editor ``ed`` (an animation)."""
        new = ed.bar_for(rows, color, opacity=opacity)
        if self.hlrect is None:
            self.hlrect = new
            return FadeIn(new, run_time=rt)
        return Transform(self.hlrect, new, run_time=rt)

    # ---- scenes 2 and 3: shapes.py beside its shapes ------------------------------ #
    def shapes_editor(self):
        S = F["shapes"]
        ed = Editor(ED_X0, ED_TOP, ED_W, 12, "shapes.py", fs=ED_FS, pitch=ED_PITCH)
        lines = {}
        for name, (a, _) in ROWS2.items():
            c = S["classes"][name]
            lines[name] = [ed.line(c["text"], a), ed.line(c["area_def"], a + 1, 1), ed.line(c["area_body"], a + 2, 2)]
        loop = [ed.line(S["loop"][0], LOOP_ROWS[0]), ed.line(S["loop"][1], LOOP_ROWS[1], 1)]
        strips = {n: ed.strip(r, HUE[n]) for n, r in ROWS2.items()}
        return ed, lines, loop, strips

    def cell(self, name):
        """A shape in its cell: the glyph, its constructor call, and where its area goes."""
        cx, base = CELLS[name]
        g = ShapeGlyph(name, F["shapes"]["dims"][name], U, cx, base)
        lab = code_txt(CALLS[name], fs=19).move_to([cx, base - 0.33, 0])
        return g, lab

    def value(self, name, text):
        cx, base = CELLS[name]
        return mono_line(text, fs=19, color=INK).move_to([cx, base - 0.7, 0])

    # ====================================================================== #
    # 1 · One sign, three meanings
    # ====================================================================== #
    def scene_plus(self):
        P, vo = F["plus"], VO["plus"]
        self.chapter("1 · One sign, three meanings", GOLD, NOTES["plus"])
        fs, ys = 44, [1.65, -0.1, -1.85]
        # every row is laid out twice: as typed (centred), and as the call it really is
        rows = []
        for r, y in zip(P["rows"], ys, strict=True):
            hue = TYPE_HUE[r["type"]]
            nl, nr = len(r["left"]), len(r["right"])
            e = r["expr"]
            cols = [hue] * nl + [INK] * 3 + [hue] * nr
            ex = code_txt(e, fs=fs, colors=cols)
            t = r["type"]
            call = r["explicit"]
            ccol = [hue] * len(t) + [FUNC] * 8 + [PLAIN] + [hue] * nl + [PLAIN] * 2 + [hue] * nr + [PLAIN]
            cl = code_txt(call, fs=fs, colors=ccol)
            res = code_txt(r["result"], fs=fs, colors=[hue] * len(r["result"]))
            rows.append({"r": r, "y": y, "hue": hue, "ex": ex, "call": cl, "res": res, "nl": nl, "nr": nr})
        w_res = max(x["res"].width for x in rows)
        for k, w in enumerate((max(x["ex"].width for x in rows), max(x["call"].width for x in rows))):
            x0 = -(1.0 + w + 1.55 + w_res) / 2  # the prompt, the code, the arrow, the result: centred
            for row in rows:
                row["lay" + str(k)] = {"prompt": x0, "expr": x0 + 1.0, "arrow": (x0 + 1.0 + w + 0.45, x0 + 1.0 + w + 1.25),
                                       "res": x0 + 1.0 + w + 1.55}
        for row in rows:
            y, L = row["y"], row["lay0"]
            row["prompt"] = mono_line(">>>", fs=28, color=MUTED).move_to([L["prompt"], y, 0], aligned_edge=LEFT)
            row["ex"].move_to([L["expr"], y, 0], aligned_edge=LEFT)
            row["call"].move_to([row["lay1"]["expr"], y, 0], aligned_edge=LEFT)
            nl, nr, ex = row["nl"], row["nr"], row["ex"]
            row["left"], row["plus"], row["right"] = chars(ex, 0, nl), chars(ex, nl + 1, nl + 2), chars(ex, nl + 3, nl + 3 + nr)
            ty = y - 0.66
            row["tagL"] = line_txt(row["r"]["type"], fs=20, color=row["hue"]).move_to([row["left"].get_x(), ty, 0])
            row["tagR"] = line_txt(row["r"]["type"], fs=20, color=row["hue"]).move_to([row["right"].get_x(), ty, 0])
            row["arrow"] = arr([L["arrow"][0], y, 0], [L["arrow"][1], y, 0], color=MUTED, sw=3, buff=0.0, tip=0.16)
            row["res"].move_to([L["res"], y, 0], aligned_edge=LEFT)
            row["tagRes"] = line_txt(row["r"]["type"], fs=20, color=row["hue"]).move_to([row["res"].get_x(), ty, 0])

        def type_in(row, rt=0.55):
            pieces = [row["left"], row["plus"], row["right"]]
            return Succession(FadeIn(row["prompt"], run_time=0.12),
                              LaggedStart(*[FadeIn(p, shift=UP * 0.08) for p in pieces], lag_ratio=0.35, run_time=rt),
                              AnimationGroup(FadeIn(row["tagL"], shift=UP * 0.06), FadeIn(row["tagR"], shift=UP * 0.06),
                                             run_time=0.25))

        def build(row, fuse):
            """The result, built from copies of the operands: an int is a new number (they
            fuse), a str or a list is the two side by side."""
            a, b = row["left"].copy(), row["right"].copy()
            res = row["res"]
            if fuse:
                ta, tb = res.get_center() + LEFT * 0.05, res.get_center() + RIGHT * 0.05
            else:
                ta = res.get_left() + RIGHT * a.width / 2
                tb = res.get_right() + LEFT * b.width / 2
            return Succession(
                GrowArrow(row["arrow"], run_time=0.25),
                AnimationGroup(a.animate.move_to(ta).set_opacity(0), b.animate.move_to(tb).set_opacity(0),
                               run_time=0.5, rate_func=rate_functions.ease_in_out_sine),
                AnimationGroup(FadeIn(res, scale=1.15), FadeIn(row["tagRes"], shift=UP * 0.06), run_time=0.35),
                Do(lambda: self.remove(a, b)),
            )

        # beat 0: 2 + 3
        self.voice(vo[0])
        self.cue("two plus three")
        self.play(type_in(rows[0]))
        self.cue("five", ambient=self.amb(rows[0]["plus"], amp=0.12))
        self.play(build(rows[0], True))
        self.hold(ambient=self.amb(rows[0]["res"], amp=0.06))

        # beat 1: "2" + "3"
        self.voice(vo[1])
        self.cue("Put the same")
        self.play(type_in(rows[1]))
        self.cue("in quotes")
        quotes = [VGroup(p[0], p[-1]) for p in (rows[1]["left"], rows[1]["right"])]
        self.play(*[flash_box(q, color=STR, rt=0.9, buff=0.05) for q in quotes], run_time=0.9)
        self.cue("glues")
        self.play(build(rows[1], False))
        self.hold(ambient=self.amb(rows[1]["res"], amp=0.05))

        # beat 2: [2] + [3]
        self.voice(vo[2])
        self.cue("Between two lists")
        self.play(type_in(rows[2]))
        self.cue("joins")
        self.play(build(rows[2], False))
        self.hold(ambient=self.amb(rows[2]["res"], amp=0.05))

        # beat 3: the plus doesn't decide; the left value's type does: type(x).__add__(x, y)
        self.voice(vo[3])
        self.cue("plus sign", ambient=lambda rt: throbs([r["res"] for r in rows], rt, amp=0.07))
        self.play(*[flash_box(r["plus"], rt=1.1, buff=0.08) for r in rows], run_time=1.1)
        self.cue("type of the value")
        self.play(*[flash_box(VGroup(r["left"], r["tagL"]), color=r["hue"], rt=1.1, buff=0.08) for r in rows],
                  run_time=1.1)
        self.play(self.keep("One sign. Each type brings its own code."), run_time=0.6)
        self.cue("own add method")
        anims = []
        for row in rows:
            cl, L1 = row["call"], row["lay1"]
            t, nl, nr = len(row["r"]["type"]), row["nl"], row["nr"]
            prefix = chars(cl, 0, t)
            rest = VGroup(*[cl.body[i].copy() for i in range(t, len(row["r"]["explicit"]))
                            if not (t + 9 <= i < t + 9 + nl or t + 11 + nl <= i < t + 11 + nl + nr)])
            tl, tr = chars(cl, t + 9, t + 9 + nl), chars(cl, t + 11 + nl, t + 11 + nl + nr)
            dx = L1["res"] - row["lay0"]["res"]
            anims += [
                row["prompt"].animate.move_to([L1["prompt"], row["y"], 0], aligned_edge=LEFT),
                ReplacementTransform(row["left"], tl), ReplacementTransform(row["right"], tr),
                FadeOut(row["plus"], scale=0.5), ReplacementTransform(row["tagL"], prefix),
                FadeOut(row["tagR"], shift=DOWN * 0.1),
                Succession(Wait(0.35), FadeIn(rest, shift=LEFT * 0.05, run_time=0.55)),
                row["arrow"].animate.shift(RIGHT * dx), row["res"].animate.shift(RIGHT * dx),
                row["tagRes"].animate.shift(RIGHT * dx),
            ]
            row["prefix"] = prefix
        self.play(*anims, run_time=1.1)
        self.hold(extra=2.2, floor=2.4, ambient=lambda rt: throbs([r["prefix"] for r in rows], rt, amp=0.08))
        self.wipe()

    # ====================================================================== #
    # 2 · Your own forms
    # ====================================================================== #
    def scene_loop(self):
        S, vo = F["shapes"], VO["loop"]
        self.chapter("2 · Your own forms", SKY, NOTES["loop"])
        ed, lines, loop, strips = self.shapes_editor()
        cells = {n: self.cell(n) for n in ROWS2}
        cur = Cursor()
        out = dict(zip(ROWS2, S["output"], strict=True))

        self.play(FadeIn(ed), run_time=0.5)
        self.voice(vo[0])
        self.cue("Your own classes")
        self.play(LaggedStart(*[FadeIn(m, shift=RIGHT * 0.1) for n in ROWS2 for m in lines[n]],
                              *[FadeIn(m, shift=RIGHT * 0.1) for m in loop], lag_ratio=0.12), run_time=1.2)
        self.cue("three shapes")
        self.play(LaggedStart(*[AnimationGroup(cells[n][0].draw(0.9), FadeIn(cells[n][1]))
                                for n in ROWS2], lag_ratio=0.3), run_time=1.3)
        self.cue("own area method")
        self.play(*[FadeIn(strips[n], scale=0.6) for n in ROWS2],
                  *[flash_box(lines[n][1], color=HUE[n], rt=1.1, buff=0.05) for n in ROWS2], run_time=1.1)
        self.hold(ambient=lambda rt: throbs([cells[n][0] for n in ROWS2], rt, amp=0.03))

        # the loop, and s
        self.voice(vo[1])
        self.cue("This loop")
        cur.move_to([loop[0].get_right()[0] + 0.5, loop[0].get_y(), 0])
        self.play(self.mark(ed, LOOP_ROWS), FadeIn(cur, shift=LEFT * 0.1), run_time=0.5)
        self.cue("which shape", ambient=self.amb(cur, amp=0.08))
        self.play(Wiggle(cur, scale_value=1.15, rotation_angle=0.05 * TAU), run_time=0.8)
        self.cue("calls s dot area")
        tb = token_box(loop[1], "s.area()")
        self.play(FadeIn(tb, scale=1.1), self.mark(ed, LOOP_ROWS[1]), run_time=0.5)
        self.hold(ambient=self.amb(tb, amp=0.04))

        # one call, three methods
        self.voice(vo[2])
        vals = {}
        for name, first, said in (("Circle", "For the circle", "pi."), ("Square", "For the square", "four."),
                                  ("Triangle", "For the triangle", "six.")):
            g, _ = cells[name]
            a, b = ROWS2[name]
            self.cue(first)
            self.play(cur.animate.move_to(cur.beside(g)), self.mark(ed, LOOP_ROWS[1]), run_time=0.35)
            if name == "Circle":
                self.cue("circle's code")
            self.play(self.mark(ed, b, HUE[name], opacity=0.22), g.fill(0.5), run_time=0.5)
            self.cue(said)
            vals[name] = self.value(name, out[name])
            self.play(FadeIn(vals[name], shift=UP * 0.1), run_time=0.3)
        self.hold(ambient=lambda rt: throbs(list(vals.values()), rt, amp=0.04))

        # one call, three methods
        self.voice(vo[3])
        self.cue("One call")
        self.play(self.mark(ed, LOOP_ROWS[1]), cur.animate.move_to([loop[0].get_right()[0] + 0.5, loop[0].get_y(), 0]),
                  glow(tb, GOLD, rt=0.6), run_time=0.6)
        self.cue("three different methods")
        bars = [ed.bar_for(ROWS2[n][1], HUE[n], opacity=0.22) for n in ROWS2]
        self.play(FadeOut(self.hlrect), *[FadeIn(b) for b in bars], *[glow(cells[n][0].body, HUE[n], rt=1.0) for n in ROWS2],
                  run_time=1.0)
        self.hlrect = None
        self.play(self.keep("One call, s.area(), runs each shape's own method."), run_time=0.6)
        self.settle(ambient=lambda rt: throbs([cells[n][0] for n in ROWS2], rt, amp=0.03))
        self.wipe()

    # ====================================================================== #
    # 3 · One more shape
    # ====================================================================== #
    def scene_grow(self):
        S, vo = F["shapes"], VO["grow"]
        self.chapter("3 · One more shape", LILAC, NOTES["grow"])
        ed, lines, loop, strips = self.shapes_editor()
        cells = {n: self.cell(n) for n in CELLS}
        out = dict(zip(CELLS, S["output_hex"], strict=True))
        vals = {n: self.value(n, out[n]) for n in CELLS}
        for n in ROWS2:
            cells[n][0].set_filled()
        cur = Cursor().move_to([loop[0].get_right()[0] + 0.5, loop[0].get_y(), 0])
        self.play(FadeIn(ed), *[FadeIn(m) for n in ROWS2 for m in lines[n]], *[FadeIn(m) for m in loop],
                  *[FadeIn(strips[n]) for n in ROWS2],
                  *[FadeIn(VGroup(cells[n][0], cells[n][1], vals[n])) for n in ROWS2], FadeIn(cur), run_time=0.8)

        # fold the three classes (to make room), then type the hexagon in
        folds, moves = [], []
        for k, n in enumerate(ROWS2):
            a, _ = ROWS2[n]
            head, body = lines[n][0], VGroup(*lines[n][1:])
            dy = ed.row_y(k) - ed.row_y(a)
            moves += [FadeOut(body, shift=UP * 0.1), head.animate.shift(UP * dy),
                      strips[n].animate.become(ed.strip((k, k), HUE[n]))]
            pill = RoundedRectangle(width=0.44, height=0.24, corner_radius=0.08).set_stroke(FAINT, 1.5).set_fill(CODE_BAR, 1)
            dots = VGroup(*[Dot(radius=0.025, color=MUTED) for _ in range(3)]).arrange(RIGHT, buff=0.06).move_to(pill)
            fold = VGroup(pill, dots).move_to([head.get_right()[0] + 0.38, ed.row_y(k), 0])
            folds.append(fold)
        self.play(*moves, run_time=0.8)
        self.play(*[FadeIn(f, scale=0.7) for f in folds], run_time=0.35)
        self.voice(vo[0])
        self.cue("a hexagon")
        hx_g, hx_lab = cells["Hexagon"]
        self.play(hx_g.draw(0.9), FadeIn(hx_lab), run_time=0.9)
        self.cue("one new class")
        c = S["classes"]["Hexagon"]
        hex_lines = [ed.line(c["text"], 4), ed.line(c["area_def"], 5, 1), ed.line(c["area_body"], 6, 2)]
        added = ed.bar_for((4, 6), GOOD, opacity=0.13)
        hex_strip = ed.strip((4, 6), HEX_C)
        self.play(FadeIn(added), FadeIn(hex_strip, scale=0.6),
                  LaggedStart(*[FadeIn(m, shift=RIGHT * 0.12) for m in hex_lines], lag_ratio=0.3), run_time=0.7)
        self.cue("its own area")
        self.play(flash_box(hex_lines[2], color=HEX_C, rt=1.0, buff=0.05), run_time=1.0)
        self.hold(ambient=self.amb(hx_g, amp=0.04))

        # the loop has not moved, and runs four shapes
        self.voice(vo[1])
        self.cue("The loop")
        self.play(self.mark(ed, LOOP_ROWS), run_time=0.4)
        self.cue("doesn't change")
        same = line_txt("unchanged", fs=18, color=GOOD, weight="BOLD")
        same.move_to([ED_X0 + ED_W - 0.35, (ed.row_y(LOOP_ROWS[0]) + ed.row_y(LOOP_ROWS[1])) / 2, 0], aligned_edge=RIGHT)
        tick = make_tick(scale=0.32).next_to(same, LEFT, buff=0.15)
        self.play(Transform(self.hlrect, ed.bar_for(LOOP_ROWS, GOOD, opacity=0.16)), FadeIn(same, shift=LEFT * 0.1),
                  FadeIn(tick, scale=0.6), run_time=0.6)
        self.cue("handles the hexagon")
        fold_row = {"Circle": 0, "Square": 1, "Triangle": 2}
        for n in ROWS2:
            self.play(cur.animate.move_to(cur.beside(cells[n][0])), self.mark(ed, fold_row[n], HUE[n], rt=0.22),
                      glow(cells[n][0].body, HUE[n], rt=0.32), run_time=0.32)
        self.play(cur.animate.move_to(cur.beside(hx_g)), self.mark(ed, 6, HEX_C, opacity=0.22), run_time=0.4)
        self.play(hx_g.fill(0.6), run_time=0.6)
        self.play(FadeIn(vals["Hexagon"], shift=UP * 0.1), run_time=0.4)
        self.hold(ambient=self.amb(vals["Hexagon"], amp=0.05))

        # the same loop without polymorphism
        self.voice(vo[2])
        self.cue("Without polymorphism")
        K = S["kinds_loop"]
        ked = Editor(0.3, ED_TOP, 6.45, 9, "kinds.py", fs=ED_FS, pitch=ED_PITCH)
        klines = ked.lines(K[:7])
        grid = VGroup(*[m for n in CELLS for m in (cells[n][0], cells[n][1])], *vals.values(), cur)
        self.play(FadeOut(grid, run_time=0.35), Succession(Wait(0.3), FadeIn(ked, shift=LEFT * 0.15, run_time=0.45)),
                  FadeOut(self.hlrect, run_time=0.3))
        self.hlrect = None
        self.play(LaggedStart(*[FadeIn(m, shift=RIGHT * 0.08) for m in klines], lag_ratio=0.12), run_time=0.9)
        self.cue("what kind it is")
        asks = [token_box(m, "s.kind", color=AMBER) for m in klines if "s.kind" in m.src]
        self.play(LaggedStart(*[FadeIn(b, scale=1.1) for b in asks], lag_ratio=0.25), run_time=0.8)
        self.cue("one more branch")
        new = [ked.line(K[7].strip(), 7, 1), ked.line(K[8].strip(), 8, 2)]
        changed = ked.bar_for((7, 8), AMBER, opacity=0.16)
        tb = token_box(new[0], "s.kind", color=AMBER)
        title2 = mono_line("kinds_hex.py", fs=15, color=MUTED).move_to(ked.title, aligned_edge=LEFT)
        self.play(FadeIn(changed), LaggedStart(*[FadeIn(m, shift=RIGHT * 0.1) for m in new], lag_ratio=0.3),
                  Transform(ked.title, title2), run_time=0.7)
        self.play(FadeIn(tb, scale=1.1), run_time=0.3)
        lab = line_txt("the loop itself changes", fs=19, color=AMBER, weight="BOLD")
        lab.next_to(ked, DOWN, buff=0.25).align_to(ked, LEFT).shift(RIGHT * 0.1)
        self.play(FadeIn(lab, shift=UP * 0.1), self.keep("New kinds plug in. The code that uses them stays the same."),
                  run_time=0.6)
        self.hold(extra=1.8, floor=2.2, ambient=lambda rt: throbs([*asks, tb, same], rt, amp=0.05))
        self.wipe()

    # ====================================================================== #
    # 4 · How Python finds the method
    # ====================================================================== #
    def scene_lookup(self):
        L, vo = F["lookup"], VO["lookup"]
        self.chapter("4 · How Python finds the method", SKY, NOTES["lookup"])
        top = 2.2
        (iv_name, iv_val), = L["instance"].items()
        obj = ClassBox("c", "instance", [(iv_name, iv_val)], -6.55, top, 2.2, CIRCLE_C, icon=icon("Circle", 0.26))
        circ = ClassBox("Circle", "class", L["methods"]["Circle"], -3.6, top, 2.6, CIRCLE_C)
        shp = ClassBox("Shape", "class", L["methods"]["Shape"], -0.25, top, 3.0, "#AAB3C5")
        more = f"{L['object_names'] - 1} more names"
        base = ClassBox("object", "class", ["__init__", more], 3.5, top, 2.9, MUTED, muted=(more,))
        boxes = {"c": obj, "Circle": circ, "Shape": shp, "object": base}
        links = []
        for (a, b), word in zip(((obj, circ), (circ, shp), (shp, base)), ("class", "parent", "parent"), strict=True):
            y = a.top - HEAD / 2
            ar = arr(a.right_mid(), b.left_mid(), color=REF_C, sw=3, buff=0.05, tip=0.16)
            lab = line_txt(word, fs=16, color=MUTED).move_to([(a.x0 + a.w + b.x0) / 2, y + 0.24, 0])
            links.append(VGroup(ar, lab))
        term = Term(-6.55, 0.2, 4.9, 5, f"python{PY[:4]}", fs=18)
        sed = Editor(-1.25, 0.2, 7.65, 6, "shapes.py: class Shape", fs=17, pitch=0.33)
        slines = sed.lines(L["shape_src"])
        repl = L["repl"]

        def scan(name, path, start, rt_step=0.5):
            """The probe visits each box of ``path`` in turn: red where the name is not
            there, green (and it stays) where it is found."""
            p = Probe(name).move_to(start)
            seq = [FadeIn(p, scale=0.6, run_time=0.2)]
            found = None
            for where, hit in path:
                b = boxes[where]
                at = np.array([b.x0 + b.w / 2, b.top + 0.3, 0])
                seq.append(p.animate(run_time=rt_step, rate_func=rate_functions.ease_in_out_sine).move_to(at))
                if hit:
                    found = b.row_rect(name, GOOD, 0.22)
                    seq.append(AnimationGroup(FadeIn(found, run_time=0.3), glow(b.box, GOOD, rt=0.6)))
                else:
                    seq.append(glow(b.box, BAD, rt=0.45))
            return p, found, seq

        self.play(FadeIn(term), FadeIn(sed), *[FadeIn(m) for m in slines], run_time=0.6)
        self.voice(vo[0])
        self.cue("how does a call")
        l0 = term.line(0, repl[0][0])
        self.play(FadeIn(l0, shift=RIGHT * 0.1), run_time=0.4)
        self.cue("The circle is", ambient=self.amb(l0, amp=0.06))
        self.play(FadeIn(obj, shift=DOWN * 0.1), run_time=0.6)
        self.cue("own attributes")
        self.play(flash_box(obj.rows[iv_name], color=CIRCLE_C, rt=1.0), run_time=1.0)
        self.cue("refers to its class")
        self.play(GrowArrow(links[0][0]), FadeIn(links[0][1]), Succession(Wait(0.2), FadeIn(circ, shift=LEFT * 0.1,
                                                                                           run_time=0.5)), run_time=0.7)
        self.cue("its parent")
        self.play(GrowArrow(links[1][0]), FadeIn(links[1][1]), Succession(Wait(0.2), FadeIn(shp, shift=LEFT * 0.1,
                                                                                          run_time=0.5)), run_time=0.7)
        self.play(GrowArrow(links[2][0]), FadeIn(links[2][1]), FadeIn(base, shift=LEFT * 0.1), run_time=0.6)
        chain = [lk[0] for lk in links]
        self.hold(ambient=lambda rt: [Succession(*[ShowPassingFlash(a.copy().set_stroke(GOLD, 6), time_width=0.7,
                                                                     run_time=rt / 3) for a in chain])])

        # c.area(): c, then Circle
        self.voice(vo[1])
        self.cue("looks for area")
        l1 = term.line(1, repl[1][0])
        self.play(FadeIn(l1, shift=RIGHT * 0.1), run_time=0.4)
        start = l1.get_right() + RIGHT * 0.6
        p, f_area, seq = scan("area", L["area_path"], start)
        self.play(seq[0], run_time=0.2)
        self.cue("in the object first")
        self.play(seq[1], run_time=0.55)
        self.play(seq[2], run_time=0.45)
        self.cue("then in its class")
        self.play(seq[3], run_time=0.55)
        self.cue("Circle has one")
        self.play(seq[4], p.turn(GOOD), run_time=0.6)
        self.cue("stops there")
        shadow = shp.row_rect("area", MUTED, 0.06)
        note = line_txt("never reached", fs=16, color=MUTED).move_to(
            [shp.x0 + shp.w - 0.2, shp.rows["area"].get_y(), 0], aligned_edge=RIGHT)
        r1 = term.line(2, repl[1][1], color=INK)
        self.play(FadeIn(shadow), FadeIn(note, shift=LEFT * 0.1), FadeIn(r1, shift=RIGHT * 0.1), run_time=0.6)
        self.hold(ambient=self.amb(f_area, r1, amp=0.06))

        # c.describe(): c, Circle, then Shape
        self.voice(vo[2])
        self.cue("Now describe")
        l3 = term.line(3, repl[2][0])
        self.play(FadeOut(p, run_time=0.3), FadeOut(f_area, run_time=0.3), FadeIn(l3, shift=RIGHT * 0.1, run_time=0.4))
        p2, f_desc, seq = scan("describe", L["describe_path"], l3.get_right() + RIGHT * 0.85)
        self.play(seq[0], run_time=0.2)
        self.cue("isn't in the object")
        self.play(seq[1], run_time=0.5)
        self.play(seq[2], run_time=0.45)
        self.cue("or in Circle")
        self.play(seq[3], run_time=0.5)
        self.play(seq[4], run_time=0.45)
        self.cue("moves on to the parent")
        self.play(seq[5], run_time=0.6)
        self.cue("finds it there")
        self.play(seq[6], p2.turn(GOOD), run_time=0.6)
        self.hold(ambient=self.amb(f_desc, p2, amp=0.06))

        # inside describe: self.area() starts again at c
        self.voice(vo[3])
        self.cue("Inside describe")
        ret = slines[-1]
        self.play(self.mark(sed, 5), FadeOut(p2), run_time=0.4)
        self.cue("self dot area")
        tb = token_box(ret, "self.area()")
        self.play(FadeIn(tb, scale=1.1), run_time=0.4)
        self.cue("starts the search")
        p3, f2, seq = scan("area", L["area_path"], tb.get_top() + UP * 0.3, rt_step=0.45)
        self.play(seq[0])
        self.play(seq[1], run_time=0.45)
        self.play(seq[2], run_time=0.35)
        self.play(seq[3], run_time=0.45)
        self.play(seq[4], p3.turn(GOOD), run_time=0.5)
        self.cue("Code written once")
        self.play(self.keep("Python looks in the object, then its class, then the parents."),
                  glow(sed.bg, "#AAB3C5", rt=1.0), glow(shp.box, "#AAB3C5", rt=1.0), run_time=1.0)
        self.cue("circle's own area")
        r3 = term.line(4, repl[2][1], color=INK)
        self.play(FadeIn(r3, shift=RIGHT * 0.1), glow(circ.box, CIRCLE_C, rt=0.9), run_time=0.9)
        self.settle(ambient=self.amb(r3, f2, amp=0.03))
        self.wipe()

    # ====================================================================== #
    # 5 · In compiled code: a table
    # ====================================================================== #
    def scene_vtable(self):
        C, vo = CPP, VO["vtable"]
        self.chapter("5 · In C++: a table of methods", AMBER, NOTES["vtable"])
        circle, square = C["objects"]["circle"], C["objects"]["square"]
        hdr = C["shape_h"].split("\n")
        i0 = hdr.index("struct Shape {")
        shape_h = hdr[i0:hdr.index("};", i0) + 1]
        src = [ln for ln in C["area_of_src"].split("\n") if ln.strip() and not ln.startswith("#")]
        asm = [f"{op:<5} {args}" for op, args in C["asm"]]
        spec = (["// shape.h", *shape_h, "// area_of.cpp", *src, "// objdump -d (clang -O2, arm64)", *asm])
        ced = Editor(-6.75, 2.45, 5.4, len(spec), "shape.h, area_of.cpp", fs=16, pitch=0.32, lang="cpp")
        clines = ced.lines(spec)
        R_AREA, R_RET, R_ASM = 2, 1 + len(shape_h) + 2, 3 + len(shape_h) + len(src)  # rows of the story
        row_of = {m.row: m for m in clines}
        alines = [row_of[R_ASM - 1]] + [row_of[R_ASM + i] for i in range(3)]
        ann_x = -4.25

        def ann(i, label, value, color=NUM):
            s_ = f"// {label}{value}"
            cols_ = [COMMENT] * (3 + len(label)) + [color] * len(value)
            m = code_txt(s_, fs=16, colors=cols_).move_to([ann_x, ced.row_y(R_ASM + i), 0], aligned_edge=LEFT)
            assert m.get_right()[0] < ced.x0 + ced.w - 0.12, f"{s_} must fit the panel"
            return m

        cols = {"circle": -1.12, "square": 2.85}
        cw = 3.6
        mem, tabs, refs, addr, xreg = {}, {}, {}, {}, {}
        for key, o in (("circle", circle), ("square", square)):
            x0 = cols[key]
            var = "c" if key == "circle" else "q"
            hue = HUE[o["class"]]
            val = f"{o['value']:.1f}"
            field = "r" if key == "circle" else "side"
            mem[key] = Words(f"{o['class']} {var}", o["size"], [("vptr", hx(o["vptr"])), (field, val)], x0, 2.45, cw,
                             hue, icon=icon(o["class"], 0.24))
            addr[key] = line_txt(f"at {hx(o['addr'])}", fs=16, color=MUTED).move_to(
                [x0 + 0.12, mem[key].top - mem[key].h - 0.2, 0], aligned_edge=LEFT)
            xreg[key] = line_txt(f"x0 = {hx(o['addr'])}  (s)", fs=16, color=GOLD).move_to(
                addr[key], aligned_edge=LEFT)
            tabs[key] = VTable(f"vtable for {o['class']}", [(i, n, hx(a)) for i, (n, a) in
                                                           enumerate(zip(o["entry_names"], o["entries"], strict=True))],
                               x0, 0.25, cw, hue)
            for m in tabs[key].rows[1]:  # perimeter's slot: not in play
                m.set_opacity(0.45)
            p0, e0 = mem[key].slot_pt(0), tabs[key].entry_pt(0)
            lane = x0 + cw + 0.16
            refs[key] = Ref([p0, [lane, p0[1], 0], [lane, e0[1], 0], e0 + RIGHT * 0.01])

        # the tables
        upto = [m for m in clines if m.row < R_ASM - 1]  # the code; its disassembly comes with the call
        self.play(FadeIn(ced), *[FadeIn(m) for m in upto], run_time=0.6)
        self.voice(vo[0])
        self.cue("name search", ambient=self.amb(row_of[R_AREA], amp=0.05))
        self.play(flash_box(row_of[R_AREA], color=AMBER, rt=1.0, buff=0.05),
                  flash_box(token_box(row_of[R_RET], "s.area()"), color=AMBER, rt=1.0, buff=0.02), run_time=1.0)
        self.cue("For each class")
        frames = [VGroup(*tabs[k].submobjects[:3]) for k in tabs]  # the box, its name, the rule under it
        self.play(*[FadeIn(f, shift=UP * 0.1) for f in frames], run_time=0.6)
        self.cue("the address of each")
        rests = [VGroup(*tabs[k].submobjects[3:]) for k in tabs]
        self.play(LaggedStart(*[FadeIn(r, shift=LEFT * 0.08) for r in rests], lag_ratio=0.3), run_time=0.9)
        self.hold(ambient=lambda rt: throbs([a for k in tabs for a in tabs[k].addrs], rt, amp=0.08))

        # the objects
        self.voice(vo[1])
        self.cue("Each object")
        self.play(*[FadeIn(mem[k], shift=DOWN * 0.1) for k in mem], *[FadeIn(addr[k]) for k in mem], run_time=0.6)
        self.play(*[refs[k].draw(0.8) for k in refs], run_time=0.8)
        self.cue("This circle")
        self.play(glow(mem["circle"].box, CIRCLE_C, rt=0.9), run_time=0.9)
        self.cue("sixteen bytes")
        self.play(flash_box(mem["circle"].size_lab, rt=1.0), run_time=1.0)
        self.cue("that pointer")
        rr0 = mem["circle"].row_rect(0, GOLD, 0.15)
        self.play(FadeIn(rr0), refs["circle"].shine(), run_time=0.9)
        self.cue("its radius")
        rr1 = mem["circle"].row_rect(1, CIRCLE_C, 0.15)
        self.play(FadeOut(rr0), FadeIn(rr1), run_time=0.6)
        self.hold(ambient=self.amb(mem["circle"].rows[1], rr1, amp=0.06))

        def run(key, quick=False):
            """The three instructions for ``key``'s object: x8 gets the table, x1 its
            first entry, then the jump."""
            o, m, t, ref = C["objects"][key], mem[key], tabs[key], refs[key]
            steps = []
            a1 = ann(0, "x8 = ", hx(o["vptr"]))
            a2 = ann(1, "x1 = ", hx(o["entries"][0]))
            a3 = ann(2, "→ ", o["entry_names"][0], GOOD)
            r_ptr, r_ent = m.row_rect(0, GOLD, 0.15), t.row_rect(0, GOLD, 0.15)
            hit = t.row_rect(0, GOOD, 0.22)
            steps.append((ced.bar_for(R_ASM, AMBER, 0.2), [FadeIn(a1, shift=LEFT * 0.08), FadeIn(r_ptr), ref.shine()]))
            steps.append((ced.bar_for(R_ASM + 1, AMBER, 0.2), [FadeIn(a2, shift=LEFT * 0.08), FadeOut(r_ptr),
                                                                FadeIn(r_ent)]))
            steps.append((ced.bar_for(R_ASM + 2, GOOD, 0.2), [FadeIn(a3, shift=LEFT * 0.08), FadeOut(r_ent), FadeIn(hit),
                                                               glow(t.meths[0], GOOD, rt=0.8)]))
            return steps, [a1, a2, a3], hit

        # the call: three instructions
        self.voice(vo[2])
        self.cue("A call to area", ambient=self.amb(row_of[R_RET], rr1, amp=0.06))
        self.play(self.mark(ced, R_RET, AMBER, opacity=0.2), FadeOut(rr1), run_time=0.4)
        self.cue("three instructions")
        self.play(LaggedStart(*[FadeIn(m, shift=RIGHT * 0.08) for m in alines], lag_ratio=0.2), run_time=0.7)
        self.play(FadeOut(addr["circle"], run_time=0.25), Succession(Wait(0.2), FadeIn(xreg["circle"], run_time=0.4)))
        steps, anns, hit = run("circle")
        bar = None
        for phrase, (b, anims) in zip(("load the table's address", "load the entry", "jump there"),
                                      steps, strict=True):
            self.cue(phrase)
            first = bar is None
            bar = b if first else bar
            self.play(FadeIn(b) if first else Transform(bar, b), *anims, run_time=0.8)
        self.hold(ambient=self.amb(hit, amp=0.03))

        # the square: the same three instructions, another table
        self.voice(vo[3])
        self.cue("Which table", ambient=self.amb(hit, amp=0.03))
        self.play(glow(tabs["circle"].box, CIRCLE_C, rt=0.7), glow(tabs["square"].box, SQUARE_C, rt=0.7), run_time=0.7)
        self.cue("hand it the square")
        self.play(FadeOut(VGroup(*anns), shift=RIGHT * 0.05), FadeOut(hit), FadeOut(bar), FadeOut(xreg["circle"]),
                  Succession(Wait(0.2), FadeIn(addr["circle"], run_time=0.3)), FadeOut(addr["square"], run_time=0.25),
                  Succession(Wait(0.2), FadeIn(xreg["square"], run_time=0.4)), glow(mem["square"].box, SQUARE_C, rt=0.8),
                  run_time=0.8)
        self.cue("same three instructions")
        self.play(self.keep("A virtual call reads the object's table, then jumps."), run_time=0.5)
        steps, anns, hit = run("square")
        bar = None
        for i, (b, anims) in enumerate(steps):
            if i == 2:
                self.cue("square's code")
            first = bar is None
            bar = b if first else bar
            self.play(FadeIn(b) if first else Transform(bar, b), *anims, run_time=0.6)
        self.settle(ambient=self.amb(hit, tabs["square"].meths[0], amp=0.03))
        self.wipe()


class _Flat(_Common, Scene):
    pass


class Intro(_Flat):
    def construct(self):
        self.over_card(INTRO_VO)
        self.play_intro()


class Plus(_Flat):
    def construct(self):
        self.scene_plus()


class Loop(_Flat):
    def construct(self):
        self.scene_loop()


class Grow(_Flat):
    def construct(self):
        self.scene_grow()


class Lookup(_Flat):
    def construct(self):
        self.scene_lookup()


class Vtable(_Flat):
    def construct(self):
        self.scene_vtable()


class Outro(_Flat):
    def construct(self):
        self.play_outro()


class PolymorphismFilm(_Flat):
    def construct(self):
        self.play_all()
