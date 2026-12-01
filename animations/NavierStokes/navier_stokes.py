"""The Fluid That Breaks: OpenAI's Navier-Stokes blow-up, in 3D.

A short film made to be narrated (``voice`` / ``cue``): the picture and the voice
carry it, each scene keeps one caption, its takeaway. It follows one object, the
vortex at the heart of OpenAI's construction (8 September 2026), and is careful
about what the result does and does not settle.

STORYBOARD (question | hero visual | what moves | takeaway)

    1 question   what is being asked?       the Navier-Stokes equation, term by term;
                 a chart of the highest speed in a fluid with two futures; the four
                 answers Clay accepts | each term lights on its word; a smooth curve
                 settles while a second one shoots up to a wall at t = T; the four
                 cards land, the two "can break" ones get "+ f" and the f of the
                 equation glows | "Can a smooth flow reach infinite speed in finite time?"
    2 vortex     what did they build?       the paper's title and Figure 1, then the
                 vortex itself in 3D (tubes, model of the leading flow) | strands grow;
                 bright comets move at the model's own speed (crawl far out, race near
                 the axis); a tracer spirals in, speeds up (live gauge), leaves along
                 the axis; then time runs out: the core contracts (width tau^1/2,
                 height tau^(1/2-h)), heats up, a speed chart shoots up while the
                 core's energy chart falls to 0; a flash at t = 1
                 | "A vortex tightens to a point: infinite speed at t = 1."
    3 force      where is the catch?        the equation solved for f; four term bars
                 and the f bar; the annulus around the core; pulses (rings of arrows
                 a cos(m theta) (e_r + k e_theta)); a chart of the leftover in the
                 ring | the bars climb off the scale while f stays low; the ring
                 glows red as the leftover climbs to infinity; pulse rings grow and
                 die, finer each time; the red curve is replaced by a bounded gold
                 one | "The force stays smooth. The velocity blows up."
    4 machine    who built it, and how is it checked?   10,000 agents as a 100 x 100
                 grid, an hour clock 0 to 88; 600 Lean modules filling in over 17
                 hours; the paper's line against the Lean line | the grid lights and
                 twinkles while the clock runs; modules turn green; "+4" and "+5"
                 light | "The computer checks the Lean. People still check the paper."
    5 status     is it cracked?             the four Clay cards again, the theorem as
                 printed (screenshot), the status chips; then the vortex in miniature
                 with f = 0 | C and D are stamped "claimed"; the chips land on their
                 words; A and B stay open; the 20 November claim lands
                 | "With a force: built. With none: claimed, not yet confirmed."

Persistent motifs: the vortex (scenes 2, 3, 5), the blow-up curve (scenes 1, 2, 3)
and the four Clay cards (scenes 1, 5). Colour is a language: teal = inward spiral,
amber = the axial outflow and "it can break", mint = "always smooth", red = the
leftover that blows up, gold = the smooth force, sky = the AI system.

Sources (README.md): OpenAI, "Finite time blowup for Navier-Stokes" (8 Sep 2026;
Theorem 1.1, Sections 2-3, Figure 1); Fefferman's Clay problem statement (2000);
Bastounis, Circelli & Hansen, arXiv:2610.08144 (6 Oct 2026); press and Wikipedia
for the run (TNW 9 Sep, Scientific American 22 Oct) and the 20 November claim (TNW
21 Nov). The 3D vortex is a model with the paper's geometry and scaling laws
(``flow.py``); the paper's Figure 1 is itself a schematic.

Scenes render alone (``./render.sh vortex --quick --check``) or stitched
(``./render.sh``). Pacing: ``NS_WPS`` (narrator's words per second), ``NS_QUICK``.
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np
from manimx import *

import flow as F
from kit import *  # noqa: F403

ASSETS = HERE / "assets"


NOTES = {
    "question": "Clay Mathematics Institute, Millennium Prize problem statement (C. Fefferman, 2000)",
    "vortex": "Model of the leading flow (the paper's Figure 1 is schematic too). Slenderness exaggerated.",
    "force": "OpenAI 2026, §2–3. Grey bars and red curve: its scaling laws (no constants). Gold: illustrative.",
    "machine": "OpenAI, 8 Sep 2026; TNW, 9 Sep 2026; Lean size: jae-63/navier-stokes-blueprint",
    "lean": "Bastounis, Circelli & Hansen, \"Navier–Stokes lost in translation\", "
    "arXiv:2610.08144 (6 Oct 2026)",
    "status": "OpenAI 2026, Theorem 1.1. Status as of 29 Nov 2026 (Wikipedia; TNW, 21 Nov 2026)",
}


def card(w, h, color=FAINT, fill=PANEL, op=1.0, sw=2.0, r=0.12):
    return RoundedRectangle(width=w, height=h, corner_radius=r).set_stroke(color, sw).set_fill(fill, op)


def readout(fn, place, fs=24, color=INK, weight="NORMAL"):
    """A line of text rebuilt from ``fn()`` every frame and placed by ``place``."""

    def build():
        m = line_txt(fn(), fs=fs, color=color, weight=weight)
        place(m)
        return m

    return always_redraw(build)


def at_left(x, y):
    return lambda m: m.move_to([x + m.width / 2, y, 0])


def paper_image(name, width):
    """A screenshot from the paper on a white sheet with a thin rim."""
    im = ImageMobject(str(ASSETS / name))
    im.set_resampling_algorithm(RESAMPLING_ALGORITHMS["bicubic"])
    im.width = width
    rim = Rectangle(width=im.width + 0.16, height=im.height + 0.16)
    rim.set_stroke(FAINT, 2).set_fill(WHITE, 1).move_to(im)
    return Group(rim, im)


def nu_term(fs, color=INK):
    """"nu Delta u": a math-italic nu (Helvetica's looks like a v), on the same baseline."""
    nu = line_txt("ν", fs=fs * 1.08, color=color, font="Times New Roman", slant=ITALIC)
    du = line_txt("Δu", fs=fs, color=color)
    g = VGroup(nu, du).arrange(RIGHT, buff=0.1)
    align_baselines(du, nu)
    g.body = VGroup(nu.body, du.body)
    return g


def spread_labels(labels, buff=0.18, edge=6.7):
    """Push labels in a row apart so none overlaps the next and the row stays
    inside ``-edge .. edge``: left to right, then right to left from the edge."""
    under = -edge - labels[0].get_left()[0]
    if under > 0:
        labels[0].shift(RIGHT * under)
    for a, b in zip(labels, labels[1:]):
        gap = b.get_left()[0] - a.get_right()[0]
        if gap < buff:
            b.shift(RIGHT * (buff - gap))
    over = labels[-1].get_right()[0] - edge
    if over > 0:
        labels[-1].shift(LEFT * over)
    for a, b in zip(labels[-2::-1], labels[::-1]):
        gap = b.get_left()[0] - a.get_right()[0]
        if gap < buff:
            a.shift(LEFT * (buff - gap))
    return labels


class _Common(NarratedMixin):
    pace = Pace.from_env("NS", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "The Fluid That Breaks"
    SUBTITLE = "OpenAI's Navier–Stokes blow-up, in 3D"
    TAGLINE = "a smooth force, a smooth flow, and infinite speed in finite time"
    RECAP = "With a force: built and Lean-checked. With none: still open."
    RULE_COLOR = SPIN_C
    TRACE_ENV = "NS_TRACE"
    WPS = float(os.environ.get("NS_WPS", 2.6))
    VO_PAD = 0.7
    SCENES = ("question", "vortex", "force", "machine", "status")

    def intro_emblem(self):
        """A small inward spiral around an amber axis."""
        t = np.linspace(0, 5 * np.pi, 220)
        r = 0.42 * np.exp(-t / 9)
        sp = VMobject().set_points_smoothly(np.column_stack([r * np.cos(t), 0.32 * r * np.sin(t), np.zeros_like(t)]))
        sp.set_stroke(SPIN_C, 3)
        ax = Line([0, -0.24, 0], [0, 0.3, 0]).set_stroke(JET_C, 3)
        g = VGroup(sp, ax)
        pad = Rectangle(width=0.5, height=0.1).set_stroke(opacity=0).set_fill(opacity=0)
        return VGroup(g, pad.next_to(g, RIGHT, buff=0))

    def say(self, text, color=INK, fs=None, y=CAPTION_Y + 0.1, weight="MEDIUM"):
        """The caption, a little higher: clear of the source line under it."""
        return super().say(text, color=color, fs=fs, y=y, weight=weight)

    def chapter(self, label, color, note):
        self.header(label, color)
        foot = self.note(note)
        self.play(FadeIn(foot), run_time=0.4)
        return foot

    def reveal(self, live, rt=0.5, **kw):
        """Fade in a redrawn mobject through a still copy."""
        still = live.copy()
        still.clear_updaters()
        self.play(FadeIn(still, **kw), run_time=rt)
        self.remove(still)
        self.add(live)

    # -- the shared pictures ------------------------------------------------------ #
    def equation(self, fs=42):
        """The Navier-Stokes equation as separate terms (each can light up), and
        the incompressibility condition."""
        spec = [("du", "∂u/∂t"), ("+", "+"), ("adv", "(u · ∇) u"), ("=", "="), ("p", "− ∇p"),
                ("+", "+"), ("visc", None), ("+", "+"), ("f", "f")]
        terms = {}
        row = VGroup()
        for key, s in spec:
            m = nu_term(fs) if s is None else line_txt(s, fs=fs, color=INK if key not in "+=" else MUTED)
            row.add(m)
            if key not in ("+", "="):
                terms[key] = m
        row.arrange(RIGHT, buff=0.24)
        div = line_txt("∇ · u = 0", fs=fs, color=INK)
        comma = line_txt(",", fs=fs, color=MUTED)
        full = VGroup(row, comma, div).arrange(RIGHT, buff=0.14)
        div.shift(RIGHT * 0.5)
        terms["div"] = div
        full.terms = terms
        return full

    def clay_cards(self, w=3.05, h=1.2, lift=0.0):
        """The four answers of the Millennium problem (Fefferman 2000). Each card
        keeps a second line: "no force" for A and B; for C and D a slot where the
        force chip lands (``cell.slot``)."""
        out = {}
        g = VGroup()
        spec = [("A", "always smooth", SMOOTH_C), ("B", "always smooth", SMOOTH_C),
                ("C", "can break", BREAK_C), ("D", "can break", BREAK_C)]
        heads = {key: line_txt(f"({key})  {s}", fs=22, color=c, weight="BOLD") for key, s, c in spec}
        w = max(w, max(m.width for m in heads.values()) + 0.5)  # one width for all four
        for key, s, c in spec:
            head = heads[key]
            box = card(w, h, color=c, fill=PANEL, sw=2.5)
            if key in "AB":
                sub = line_txt("no force", fs=19, color=MUTED)
            else:
                sub = line_txt("+ a smooth force f", fs=19, color=AMBER)
            pair = VGroup(head, sub).arrange(DOWN, buff=0.12).move_to(box).shift(UP * lift)
            if key in "CD":
                sub.set_opacity(0)  # the slot travels with its card, unseen
            cell = VGroup(box, head, sub)
            cell.box, cell.head, cell.slot = box, head, sub
            out[key] = cell
        grid = VGroup(VGroup(out["A"], out["B"]).arrange(RIGHT, buff=0.3),
                      VGroup(out["C"], out["D"]).arrange(RIGHT, buff=0.3)).arrange(DOWN, buff=0.3)
        g.add(grid)
        c1 = line_txt("all of space", fs=20, color=MUTED).next_to(out["A"], UP, buff=0.14)
        c2 = line_txt("a periodic box", fs=20, color=MUTED).next_to(out["B"], UP, buff=0.14)
        g.add(c1, c2)
        g.cards = out
        return g

    def force_chip(self, cell):
        return cell.slot.copy().set_opacity(1)


class _Flat(_Common, Scene):
    """Every scene is flat: the 3D vortex projects itself (``kit.View``)."""

    def __init__(self, **kw):
        kw.setdefault("camera_class", PainterCamera)
        super().__init__(**kw)

    # ======================================================================= #
    # 1 · The question
    # ======================================================================= #
    def scene_question(self):
        self.chapter("1 · The question", SKY, NOTES["question"])
        eq = self.equation(fs=54)
        clamp_width(eq, 12.6)
        eq.move_to([0, 0.55, 0])
        T = eq.terms
        names = [("du", "how it speeds up", INK), ("adv", "carried along", SKY), ("p", "pressure", LILAC),
                 ("visc", "friction", MINT), ("f", "outside force", AMBER), ("div", "cannot be squeezed", MUTED)]
        labs, bars = {}, {}
        for key, s, c in names:
            lab = line_txt(s, fs=23, color=c)
            lab.move_to([T[key].get_center()[0], T[key].get_bottom()[1] - 0.45, 0])
            labs[key] = lab
            bars[key] = Line(T[key].get_corner(DL) + DOWN * 0.08, T[key].get_corner(DR) + DOWN * 0.08).set_stroke(c, 3)
        spread_labels([labs[k] for k, _, _ in names], edge=6.7)

        # -- beat 1: the equation, term by term ---------------------------------- #
        vo = (
            'Water, and air at everyday speeds, obey the Navier–Stokes equations. '
            'Each bit of fluid is carried along by the flow, pushed by pressure, '
            'slowed by friction, and moved by any outside force. And the fluid '
            'cannot be squeezed.'
        )
        self.voice(vo)
        self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.1) for m in eq[0]], lag_ratio=0.08), run_time=1.2)
        self.play(FadeIn(eq[1]), FadeIn(eq[2]), run_time=0.4)
        self.play(FadeIn(labs["du"]), Create(bars["du"]), run_time=0.5)
        prev = "du"
        for key, word, c in (("adv", "carried", SKY), ("p", "pressure", LILAC), ("visc", "friction", MINT),
                             ("f", "outside force", AMBER), ("div", "squeezed", INK)):
            # while the narrator gets there, the term just named breathes
            self.cue(word, ambient=lambda rt, k=prev: throbs([VGroup(T[k], labs[k])], rt, amp=0.06))
            self.play(T[key].body.animate.set_color(c), Create(bars[key]), FadeIn(labs[key], shift=UP * 0.08),
                      run_time=0.45)
            prev = key
        self.hold(ambient=lambda rt: throbs([VGroup(T["div"], labs["div"]), VGroup(T["f"], labs["f"])], rt, amp=0.06))

        # -- beat 2: two futures ---------------------------------------------------- #
        ch = Chart(-5.6, -2.45, 10.6, 3.3, x1=1.3, y1=7.0, xlabel="time", ylabel="highest speed in the fluid", fs=21)
        tb = 1.0  # the blow-up time T

        def smooth_y(t):
            return 2.0 + 1.6 * (1 - np.exp(-2.6 * t)) + 0.25 * np.sin(4.5 * t) * (1 - np.exp(-3 * t))

        def blow_y(t):  # creeps up, then shoots to the wall at T
            return 2.0 + 1.2 * t + 0.04 * (1 / np.maximum(1 - t / tb, 1e-6) - 1)

        pr = Holder(a=0.0, b=0.0)

        def sm_curve():
            xs = np.linspace(0, 1.25 * pr.a, 160)
            return ch.poly(xs, smooth_y(xs), SMOOTH_C, 5)

        def bl_curve():
            xs = np.linspace(0, 0.9995 * tb * pr.b, 300)
            return ch.poly(xs, blow_y(xs), BREAK_C, 5)

        smc, blc = always_redraw(sm_curve), always_redraw(bl_curve)
        start = Dot(ch.pts([0], [2.0])[0], radius=0.07, color=INK)
        wall = ch.vline(tb, BREAK_C, "T")
        sm_lab = line_txt("smooth forever", fs=21, color=SMOOTH_C)
        sm_lab.move_to(ch.pts([1.25], [smooth_y(1.25)])[0] + UP * 0.32 + LEFT * 0.6)
        bl_lab = line_txt("blow-up: infinite speed at T", fs=22, color=BREAK_C)
        bl_lab.move_to(ch.pts([0.5], [5.6])[0])
        inf = line_txt("∞", fs=34, color=BREAK_C).next_to(wall[0], UP, buff=0.05).shift(LEFT * 0.2)

        vo = (
            'Start from a smooth flow. Can its speed become infinite in a finite '
            'time? That is a blow-up. For over ninety years, nobody could say whether '
            'it happens.'
        )
        self.voice(vo)
        self.play(FadeOut(VGroup(*labs.values(), *bars.values())), *[T[k].body.animate.set_color(INK) for k in T],
                  run_time=0.4)
        self.play(eq.animate.scale(0.74).move_to([0, 2.2, 0]), run_time=0.7)
        self.play(FadeIn(ch), FadeIn(start, scale=0.5), run_time=0.6)
        self.add(smc, blc)
        self.play(Tween(pr, a=1.0, run_time=self.span("infinite", floor=1.2)))
        self.play(FadeIn(sm_lab), Create(wall[0]), FadeIn(wall[1]), run_time=0.5)
        self.play(Tween(pr, b=1.0, run_time=1.6, rate_func=rate_functions.ease_in_quad))
        self.play(FadeIn(inf, shift=UP * 0.1), run_time=0.3)
        # a probe rides the blow-up curve while the narrator speaks: speed, then the wall
        path = bl_curve()
        probe = glow_dot(BREAK_C, r=0.06).move_to(path.get_start())

        def ride(rt):
            return [Succession(Do(lambda: probe.move_to(path.get_start())),
                               MoveAlongPath(probe, path, run_time=rt, rate_func=rate_functions.ease_in_cubic)),
                    throbs([inf], rt, amp=0.12)[0]]

        self.add(probe)
        self.cue("That is a blow-up", ambient=ride)
        self.play(FadeIn(bl_lab), self.keep("Can a smooth flow reach infinite speed in finite time?"), run_time=0.6)
        self.hold(ambient=ride)

        # -- beat 3: four answers ---------------------------------------------------- #
        grid = self.clay_cards()
        title = line_txt("Clay Millennium Prize: $1,000,000 for any one", fs=21, color=GOLD)
        block = VGroup(title, grid).arrange(DOWN, buff=0.42)
        block.move_to([3.45, -0.75, 0])
        keep_inside(block)
        C = grid.cards
        smc.clear_updaters()
        blc.clear_updaters()
        mini = VGroup(ch.axes, smc, blc, start, wall[0], inf)
        small_text = VGroup(*[m for m in ch if m is not ch.axes], wall[1], sm_lab, bl_lab, probe)
        vo = (
            'The Clay Institute offers a million dollars for a proof of any one of '
            'four answers. Two say the flow always stays smooth. Two say it can '
            'break, and those two allow a stir: an outside force, as long as it is '
            'smooth itself.'
        )
        self.voice(vo)
        self.play(FadeOut(small_text), run_time=0.4)
        self.play(mini.animate.scale(0.52, about_point=[-5.6, -2.45, 0]).shift(UP * 0.4), run_time=0.9)
        m_sm = VGroup(line_txt("smooth", fs=19, color=SMOOTH_C), line_txt("forever", fs=19, color=SMOOTH_C)).arrange(
            DOWN, aligned_edge=RIGHT, buff=0.04)
        m_sm.next_to(smc.get_end(), UP, buff=0.15).align_to(smc, RIGHT)
        m_bl = line_txt("blow-up", fs=19, color=BREAK_C).next_to(blc.get_top(), LEFT, buff=0.25).shift(DOWN * 0.25)
        self.play(FadeIn(m_sm), FadeIn(m_bl), FadeIn(title, shift=DOWN * 0.1), run_time=0.5)
        self.cue("four answers", ambient=lambda rt: [glow(SurroundingRectangle(title, buff=0.1), GOLD, rt=rt)])
        self.play(LaggedStart(*[FadeIn(C[k], shift=UP * 0.1) for k in "ABCD"], lag_ratio=0.15),
                  FadeIn(grid[1:]), run_time=1.0)
        self.cue("always stays smooth")
        self.play(*[glow(C[k].box, SMOOTH_C) for k in "AB"], Indicate(smc, color=SMOOTH_C, scale_factor=1.0),
                  run_time=0.9)
        self.cue("can break")
        self.play(*[glow(C[k].box, BREAK_C) for k in "CD"], Indicate(blc, color=BREAK_C, scale_factor=1.0),
                  run_time=0.9)
        self.cue("a stir")
        chips = VGroup(self.force_chip(C["C"]), self.force_chip(C["D"]))
        fbox = SurroundingRectangle(T["f"].body, buff=0.07, color=AMBER).set_stroke(width=3)
        self.play(FadeIn(chips, shift=UP * 0.08), Create(fbox), T["f"].body.animate.set_color(AMBER), run_time=0.6)
        self.settle(ambient=lambda rt: throbs([chips[0], chips[1]], rt, amp=0.06))
        self.wipe()

    # ======================================================================= #
    # 2 · The flow that breaks
    # ======================================================================= #
    def vortex_stage(self, cx=-2.0, cy=-0.25, scale=0.82, el=15):
        view = View(cx=cx, cy=cy, scale=scale, el=el)
        vx = Vortex(view)
        return view, vx

    def scene_vortex(self):
        foot = self.chapter("2 · The flow that breaks", SPIN_C, "OpenAI, \"Finite time blowup for Navier–Stokes\", 8 Sep 2026")
        view, vx = self.vortex_stage()
        vx.comets = 0.0

        # -- beat 1: the paper, then its flow ----------------------------------------- #
        title = paper_image("paper_title.png", 5.6).move_to([0, 1.55, 0])  # centred, then it makes way
        fig = paper_image("paper_fig1.png", 5.6).next_to(title, DOWN, buff=0.3)
        fig_cap = line_txt("its Figure 1 (schematic)", fs=18, color=MUTED).next_to(fig, DOWN, buff=0.12)
        vo = (
            'On the eighth of September, OpenAI posted a paper of a hundred and '
            'sixty-six pages that builds such a breakdown. It starts from still '
            'fluid that the force alone sets moving. This is the flow at its heart.'
        )
        self.voice(vo)
        self.play(FadeIn(title, shift=UP * 0.25), run_time=self.span("OpenAI posted", floor=0.7))
        self.play(FadeIn(fig, shift=UP * 0.15), FadeIn(fig_cap), run_time=0.7)
        # the figure's three snapshots light in turn: the same core, later and smaller
        snaps = VGroup(*[Rectangle(width=fig[1].width * 0.28, height=fig[1].height * 0.94).move_to(
            [fig[1].get_left()[0] + fig[1].width * fx, fig[1].get_center()[1], 0]) for fx in (0.15, 0.51, 0.87)])
        self.cue("This is the flow", ambient=lambda rt: [Succession(*[glow(b, SPIN_C, width=5, rt=rt / 3)
                                                                      for b in snaps])])
        model_note = self.note(NOTES["vortex"])
        self.play(Group(title, fig, fig_cap).animate.shift(RIGHT * 3.7), run_time=0.6)
        self.add(vx)
        self.play(Tween(vx, grow=1.0, run_time=3.2, rate_func=rate_functions.ease_out_sine),
                  self.then(FadeOut(Group(title, fig, fig_cap), shift=RIGHT * 0.3, run_time=0.8), 1.4),
                  FadeOut(foot), FadeIn(model_note), run_time=3.2)
        self.play(Tween(vx, comets=1.0, run_time=0.8))
        self.hold()

        # -- beat 2: in, faster, then out along the axis ------------------------------ #
        tp, tt = F.TRACER
        rr = np.hypot(tp[:, 0], tp[:, 1])
        i_axis = int(np.argmax(rr < 0.55))
        t_axis = float(tt[i_axis])
        sp0 = float(np.linalg.norm(F.velocity(tp[:1])[0]))

        def tracer_speed():
            p, _ = vx.tracer_point()
            return float(np.linalg.norm(F.velocity(p[None, :])[0])) / sp0

        gx, gy, gw = 2.2, 0.9, 3.3
        g_lab = line_txt("speed of the marked bit of fluid", fs=20, color=MUTED).move_to([gx + 1.7, gy + 0.55, 0])
        g_lab.move_to([gx + g_lab.width / 2, gy + 0.55, 0])
        g_track = card(gw, 0.3, color=FAINT, fill=PANEL, r=0.06).move_to([gx + gw / 2, gy, 0])
        gmax = 4.0

        def g_bar():
            v = min(tracer_speed(), gmax) if vx.tracer >= 0 else 1.0
            w = max(0.02, gw * v / gmax)
            return RoundedRectangle(width=w, height=0.3, corner_radius=0.06).set_stroke(width=0).set_fill(
                SPIN_C, 0.9).move_to([gx + w / 2, gy, 0])

        bar = always_redraw(g_bar)
        val = readout(lambda: f"× {tracer_speed():.1f}" if vx.tracer >= 0 else "× 1.0",
                      at_left(gx + gw + 0.15, gy), fs=24, color=INK, weight="BOLD")
        gauge = VGroup(g_lab, g_track)

        spiral_pt = vx.at([-2.3, -1.4, 0.05])
        c_in = callout("inward spiral", [-5.45, 1.75, 0], spiral_pt, color=SPIN_C, fs=28)
        jet_pt = vx.at([0.12, 0.0, 1.75])
        c_jet = callout("axial stretching", [1.05, 2.55, 0], jet_pt, color=JET_C, fs=28, side=RIGHT)

        vo = (
            'Near the middle, fluid spirals inward and spins faster and faster, like '
            'a skater pulling in their arms. It cannot pile up at the centre, so it '
            'shoots out along the axis, stretching the vortex.'
        )
        self.voice(vo)
        self.cue("spirals inward")
        vx.tracer = 0.0
        self.play(Tween(vx, spiral=1.0, jet=0.3, run_time=0.6), FadeIn(c_in), FadeIn(gauge), run_time=0.6)
        self.add(bar, val)
        self.play(Tween(vx, tracer=t_axis, run_time=self.span("shoots out", floor=2.0), rate_func=linear))
        bar.clear_updaters()
        val.clear_updaters()
        self.play(Tween(vx, spiral=0.3, jet=1.0, run_time=0.6), FadeIn(c_jet), FadeOut(VGroup(gauge, bar, val)),
                  run_time=0.6)
        self.play(Tween(vx, tracer=float(tt[-1]) * 0.995, run_time=self.span(floor=1.2), rate_func=linear))
        self.hold()

        # -- beat 3: time runs out ----------------------------------------------------- #
        clk = Holder(t=0.0)  # film time t; tau = 1 - t
        cx0 = 2.85
        sc = Chart(cx0, 1.3, 3.6, 1.3, x1=1.0, y1=14.0, xlabel="t", ylabel="highest speed")
        ec = Chart(cx0, -2.85, 3.6, 0.95, x1=1.0, y1=1.1, xlabel="t", ylabel="energy of the core")
        wall_s, wall_e = sc.vline(1.0, BREAK_C, None), ec.vline(1.0, BREAK_C, None)
        one = line_txt("t = 1", fs=18, color=BREAK_C).next_to(wall_s[0], UP, buff=0.08)

        def s_curve():
            xs = np.linspace(0, min(clk.t, 0.99999), 260)
            return sc.poly(xs, F.speed(1 - xs), BREAK_C, 4)

        def e_curve():
            xs = np.linspace(0, min(clk.t, 0.99999), 200)
            return ec.poly(xs, F.energy(1 - xs), SPIN_C, 4)

        s_live, e_live = always_redraw(s_curve), always_redraw(e_curve)
        left = readout(lambda: f"time left: 1 − t = {max(1 - clk.t, 0):.3f}", at_left(cx0 + 0.2, 2.3), fs=21, color=INK)
        laws = VGroup(
            mtext([("width ∝ (1 − t)", "b", INK), ("1/2", "^", INK)], base_fs=27),
            mtext([("height ∝ (1 − t)", "b", INK), ("1/2 − h", "^", INK)], base_fs=27),
            mtext([("speed ∝ (1 − t)", "b", INK), ("−1/2 − h", "^", BREAK_C)], base_fs=27),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.13)
        h_note = line_txt("with h fixed, below 1/100", fs=18, color=MUTED)

        def link(m):  # the vortex follows the clock
            tau = max(1 - clk.t, 1e-6)
            vx.tau = tau
            vx.heat = float(np.clip(np.log(F.speed(tau)) / np.log(40.0), 0, 1))
            vx.flow_rate = float(min(1.0 / tau, 9.0))
            vx.streak = 0.32 / max(tau, 0.04) ** 0.5 * 0.5 + 0.16

        driver = Mobject().add_updater(link)

        vo = (
            'Then time runs out. The core shrinks, its width like the square root of '
            'the time left, its height a little more slowly, and its speed keeps '
            'climbing.'
        )
        self.voice(vo)
        self.play(FadeOut(VGroup(c_in, c_jet)), Tween(vx, tracer_a=0.0, spiral=1.0, jet=1.0),
                  run_time=0.6)
        vx.tracer = -1.0
        self.play(FadeIn(sc), FadeIn(wall_s), FadeIn(one), run_time=0.5)
        self.add(s_live, driver)
        self.reveal(left, rt=0.3)
        # the laws sit between the two charts
        laws.move_to([cx0 + laws.width / 2, -0.02, 0])
        h_note.next_to(laws, DOWN, buff=0.1).align_to(laws, LEFT)
        self.play(Tween(clk, t=0.72, run_time=self.span("width", floor=1.0), rate_func=rate_functions.ease_in_sine))
        self.play(FadeIn(laws[0], shift=UP * 0.08), Tween(clk, t=0.8, run_time=0.6, rate_func=linear), run_time=0.6)
        self.cue("height", ambient=lambda rt: [Tween(clk, t=0.86, run_time=rt, rate_func=linear)])
        self.play(FadeIn(laws[1], shift=UP * 0.08), FadeIn(h_note), Tween(clk, t=0.88, run_time=0.6, rate_func=linear),
                  run_time=0.6)
        self.cue("speed keeps", ambient=lambda rt: [Tween(clk, t=0.92, run_time=rt, rate_func=linear)])
        self.play(FadeIn(laws[2], shift=UP * 0.08), Tween(clk, t=0.95, run_time=0.8, rate_func=linear), run_time=0.8)
        self.hold(ambient=lambda rt: [Tween(clk, t=0.97, run_time=rt, rate_func=linear)])

        # -- beat 4: energy falls; t = 1 ------------------------------------------------ #
        vo = (
            "The core's energy, though, falls toward zero: it gets faster, but "
            'smaller. As the clock reaches one, the top speed, squeezed into an ever '
            'smaller spot, becomes unbounded.'
        )
        self.voice(vo)
        self.play(FadeIn(ec), FadeIn(wall_e), run_time=0.5)
        self.add(e_live)
        self.play(Tween(clk, t=0.995, run_time=self.span("clock reaches one", floor=1.5), rate_func=linear))
        self.play(Tween(clk, t=0.99995, run_time=0.7, rate_func=rate_functions.ease_in_quad),
                  Tween(vx, flash=1.0, run_time=0.7), self.keep("A vortex tightens to a point: infinite speed at t = 1."),
                  run_time=0.7)
        self.settle(ambient=lambda rt: [Breathe(vx, rt, attr="flash", lo=0.75, hi=1.0, period=1.6)])
        self.wipe()

    # ======================================================================= #
    # 3 · The catch: a force
    # ======================================================================= #
    def scene_force(self):
        self.chapter("3 · The catch: a force", FORCE_C, NOTES["force"])
        view = View(cx=2.55, cy=-0.75, scale=0.68, el=19)
        vx = Vortex(view)
        vx.grow, vx.comets = 1.0, 1.0
        vx.zs = 1.2
        frame_note = line_txt("seen at the scale of the core, which keeps shrinking", fs=18, color=MUTED)
        frame_note.move_to([2.95, -3.02, 0])

        # equation solved for f
        eq = VGroup(line_txt("f", fs=36, color=FORCE_C, weight="BOLD"), line_txt("=", fs=36, color=MUTED),
                    line_txt("∂u/∂t", fs=36), line_txt("+", fs=36, color=MUTED), line_txt("(u · ∇) u", fs=36),
                    line_txt("+", fs=36, color=MUTED), line_txt("∇p", fs=36), line_txt("−", fs=36, color=MUTED),
                    nu_term(36)).arrange(RIGHT, buff=0.16)
        eq.move_to([-6.6 + eq.width / 2, 2.15, 0])
        under = line_txt("whatever is left over", fs=19, color=FORCE_C).next_to(eq[0], DOWN, buff=0.18)
        under.align_to(eq[0], LEFT)

        # four term bars and the f bar
        clk = Holder(t=0.0)
        bx0, bby, bh, bw, gap = -6.3, -2.35, 2.85, 0.62, 0.42
        consts = (1.0, 0.82, 0.66, 0.9)
        names = ["∂u/∂t", "(u·∇)u", "∇p", "νΔu"]
        base = 0.16

        def term_h(k):
            return min(bh, bh * base * consts[k] * float(F.residual(max(1 - clk.t, 1e-6))))

        def f_h():
            return bh * 0.14 * (1 + 0.25 * np.sin(5 * clk.t)) * min(1.0, clk.t * 6 + 0.4)

        def bars():
            g = VGroup()
            for k in range(4):
                h = max(0.02, term_h(k))
                x = bx0 + k * (bw + gap)
                r = Rectangle(width=bw, height=h).set_stroke(width=0).set_fill(MUTED, 0.85)
                r.move_to([x + bw / 2, bby + h / 2, 0])
                g.add(r)
                if h >= bh - 1e-6:  # off the scale (still finite: t < 1)
                    g.add(Arrow([x + bw / 2, bby + bh + 0.05, 0], [x + bw / 2, bby + bh + 0.45, 0], buff=0,
                                color=INK, stroke_width=4, max_tip_length_to_length_ratio=0.45))
            h = max(0.02, f_h())
            x = bx0 + 4 * (bw + gap) + 0.3
            g.add(Rectangle(width=bw, height=h).set_stroke(width=0).set_fill(FORCE_C, 0.95).move_to(
                [x + bw / 2, bby + h / 2, 0]))
            return g

        bar_live = always_redraw(bars)
        floor_ = Line([bx0 - 0.1, bby, 0], [bx0 + 5 * (bw + gap) + 0.3, bby, 0]).set_stroke(MUTED, 2)
        blabs = VGroup()
        for k, s in enumerate(names):
            blabs.add(line_txt(s, fs=18, color=MUTED).move_to([bx0 + k * (bw + gap) + bw / 2, bby - 0.28, 0]))
        blabs.add(line_txt("f", fs=22, color=FORCE_C, weight="BOLD").move_to(
            [bx0 + 4 * (bw + gap) + 0.3 + bw / 2, bby - 0.28, 0]))
        sum_lab = line_txt("must stay smooth", fs=18, color=FORCE_C).next_to(blabs[-1], DOWN, buff=0.12)
        bar_group = VGroup(floor_, blabs)
        tread = readout(lambda: f"t = {clk.t:.3f}", at_left(-2.15, 1.45), fs=22, color=INK)

        # -- beat 1 --------------------------------------------------------------------- #
        vo = (
            'The catch is in the rules. Put any flow into the equations: whatever '
            'fails to balance is, by definition, the outside force. Each term grows '
            'without bound; their sum must stay smooth.'
        )
        self.voice(vo)
        self.add(vx)
        self.play(FadeIn(vx), FadeIn(frame_note), run_time=0.8)
        self.cue("whatever fails")
        self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.08) for m in eq], lag_ratio=0.06), run_time=0.9)
        self.play(FadeIn(under), glow(SurroundingRectangle(eq[0], buff=0.08), FORCE_C), run_time=0.6)
        self.cue("Each term")
        self.play(FadeIn(bar_group), run_time=0.4)
        self.add(bar_live)
        self.reveal(tread, rt=0.3)
        self.play(Tween(clk, t=0.66, run_time=self.span("their sum", floor=1.5), rate_func=rate_functions.ease_in_sine))
        self.play(FadeIn(sum_lab), Tween(clk, t=0.7, run_time=0.6, rate_func=linear), run_time=0.6)
        self.hold(ambient=lambda rt: [Tween(clk, t=0.76, run_time=rt, rate_func=linear)])

        # -- beat 2: the ring ------------------------------------------------------------- #
        ch = Chart(-6.3, -2.45, 5.3, 2.9, x1=1.15, y1=10.0, xlabel="t", ylabel="leftover in the ring")
        wall = ch.vline(1.0, MUTED, "t = 1")

        def red():
            xs = np.linspace(0, min(clk.t, 0.99999), 240)
            return ch.poly(xs, 0.35 * F.residual(1 - xs), LEFT_C, 4)

        red_live = always_redraw(red)
        ring_pt = vx.at([2.0, -0.9, 0])
        ring_lab = callout("the ring where the core\nmeets the slower swirl", [5.2, 1.75, 0], ring_pt, color=AMBER,
                           fs=21, side=RIGHT)

        def heat(m):
            vx.band_hot = float(np.clip((F.residual(max(1 - clk.t, 1e-6)) - 1) / 30, 0, 1))

        hot_driver = Mobject().add_updater(heat)

        vo = (
            'Inside the core, they cancel. But in the ring where the core meets the '
            'slower swirl outside, they do not, and the leftover grows without bound.'
        )
        self.voice(vo)
        bar_live.clear_updaters()
        tread.clear_updaters()
        self.play(FadeOut(VGroup(bar_live, bar_group, sum_lab, tread)), run_time=0.5)
        self.cue("the ring")
        self.add(hot_driver)
        self.play(Tween(vx, band=1.0, run_time=0.8), FadeIn(ring_lab), FadeIn(ch), FadeIn(wall), run_time=0.8)
        self.add(red_live)
        self.play(Tween(clk, t=0.97, run_time=self.span(floor=2.0), rate_func=linear))
        self.hold(ambient=lambda rt: [Tween(clk, t=0.985, run_time=rt, rate_func=linear)])

        # -- beat 3: pulses ------------------------------------------------------------------ #
        legend_t = line_txt("a pulse: waves that average to zero", fs=21, color=INK)
        out_a = Arrow(ORIGIN, [0.55, 0.2, 0], buff=0, color=PULSE_A, stroke_width=4, max_tip_length_to_length_ratio=0.3)
        in_a = Arrow(ORIGIN, [-0.55, -0.2, 0], buff=0, color=PULSE_A, stroke_width=4, max_tip_length_to_length_ratio=0.3)
        l1 = VGroup(out_a, line_txt("outward: extra spin", fs=19, color=MUTED)).arrange(RIGHT, buff=0.18)
        l2 = VGroup(in_a, line_txt("inward: a deficit", fs=19, color=MUTED)).arrange(RIGHT, buff=0.18)
        l3 = line_txt("both carry spin outward", fs=19, color=GOLD)
        legend = VGroup(legend_t, l1, l2, l3).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        legend.move_to([6.75 - legend.width / 2, 3.3 - legend.height / 2, 0])

        rings = [Ring(1.8, 0.25, PULSE_A, m=6), Ring(2.05, -0.3, PULSE_B, m=8, phase=1.0),
                 Ring(1.9, 0.05, PULSE_A, m=11, phase=0.4), Ring(2.15, 0.35, PULSE_B, m=14, phase=2.0)]
        vx.rings = rings

        def pulse(r, rt):
            """Grow from a tiny nudge, then die away by friction."""
            return Succession(Tween(r, amp=1.0, run_time=rt * 0.55, rate_func=rate_functions.ease_in_quad),
                              Tween(r, amp=0.0, run_time=rt * 0.45, rate_func=rate_functions.ease_out_quad))

        vo = (
            'So the construction adds pulses: rings of waves that average to zero, '
            'but carry spin outward. Each starts from a tiny nudge, feeds on the '
            'shear, and dies by friction, on ever finer scales.'
        )
        self.voice(vo)
        self.play(FadeOut(ring_lab), run_time=0.3)
        self.cue("pulses")
        self.play(pulse(rings[0], 3.2), self.then(FadeIn(legend, shift=LEFT * 0.1, run_time=0.6), 0.4),
                  Tween(vx, band_hot=0.6, spiral=0.4, jet=0.55, run_time=3.2), run_time=3.2)
        self.cue("Each starts", ambient=lambda rt: [pulse(rings[1], rt)])
        span = max(self.span(floor=3.0), 3.0)
        self.play(Succession(pulse(rings[2], span * 0.55), pulse(rings[3], span * 0.45)),
                  Tween(clk, t=0.992, run_time=span, rate_func=linear), run_time=span)
        self.hold(ambient=lambda rt: [pulse(rings[0], rt)])

        # -- beat 4: the force that stays smooth ----------------------------------------------- #
        prog = Holder(u=0.0)

        def gold_y(x):
            return 0.9 + 0.5 * np.sin(2.4 * x) * np.exp(-0.6 * x) + 0.25 * np.exp(-((x - 0.9) / 0.25) ** 2)

        def gold():
            xs = np.linspace(0.02, 0.02 + (1.13 - 0.02) * prog.u, 200)
            env = smooth01(xs / 0.32)  # switched on smoothly, not with a corner
            return ch.poly(xs, gold_y(xs) * env, FORCE_C, 5)

        gold_live = always_redraw(gold)
        g_lab = line_txt("force, after the pulses", fs=19, color=FORCE_C)
        g_lab.move_to(ch.pts([0.33], [3.1])[0])
        r_lab = line_txt("vortex alone", fs=19, color=LEFT_C).move_to(ch.pts([0.6], [9.4])[0])

        vo = (
            'Their push, with a chain of smaller corrections, cancels the leftover. '
            'What remains is a force that is smooth, stays in one bounded region, and '
            'eventually switches off. It never blows up. The velocity does.'
        )
        self.voice(vo)
        self.cue("cancels")
        self.play(FadeOut(frame_note), run_time=0.3)
        self.remove(hot_driver)
        self.add(gold_live)
        red_live.clear_updaters()
        self.play(red_live.animate.set_stroke(opacity=0.35), FadeIn(r_lab),
                  Tween(vx, band_hot=0.0, spiral=1.0, jet=1.0, run_time=1.0),
                  Tween(prog, u=0.82, run_time=self.span("never blows up", floor=1.5)), FadeIn(g_lab),
                  run_time=self.span("never blows up", floor=1.5))
        self.play(Tween(prog, u=1.0, run_time=1.0), run_time=1.0)
        self.cue("The velocity does")
        self.play(Tween(vx, heat=1.0, run_time=0.8), self.keep("The force stays smooth. The velocity blows up."),
                  run_time=0.8)
        vx.flow_rate = 3.0
        self.settle(ambient=lambda rt: [pulse(rings[1], rt)])
        self.wipe()

    # ======================================================================= #
    # 4 · Ten thousand agents
    # ======================================================================= #
    def scene_machine(self):
        foot = self.chapter("4 · The machine", AI_C, NOTES["machine"])
        grid = AgentGrid((-3.7, -0.15), 4.3)
        grid.add_updater(lambda m, dt: setattr(m, "clock", m.clock + dt))
        g_lab = line_txt("≈ 10,000 AI agents", fs=28, color=AI_C, weight="BOLD").move_to([-3.7, 2.45, 0])
        g_sub = line_txt("an internal OpenAI system, not a public model", fs=19, color=MUTED).move_to([-3.7, -2.72, 0])

        hrs = Holder(h=0.0)
        tl_x0, tl_x1, tl_y = 0.9, 6.3, -0.15
        days = VGroup()
        for d in range(5):
            x = tl_x0 + (tl_x1 - tl_x0) * d * 24 / 108
            days.add(Line([x, tl_y - 0.09, 0], [x, tl_y + 0.09, 0]).set_stroke(MUTED, 2))
            days.add(line_txt(f"{d + 1} Sep", fs=18, color=MUTED).move_to([x, tl_y - 0.36, 0]))
        track = Line([tl_x0, tl_y, 0], [tl_x1, tl_y, 0]).set_stroke(FAINT, 6)

        def fill():  # from noon on 1 Sep: 88 hours then end on 5 Sep, as reported
            x0 = tl_x0 + (tl_x1 - tl_x0) * 12 / 108
            x = tl_x0 + (tl_x1 - tl_x0) * (12 + hrs.h) / 108
            return Line([x0, tl_y, 0], [max(x, x0 + 0.01), tl_y, 0]).set_stroke(AI_C, 6)

        fill_live = always_redraw(fill)
        clock = readout(lambda: f"{hrs.h:.0f} h", lambda m: m.move_to([3.6, 1.2, 0]), fs=72, color=INK, weight="BOLD")
        c_lab = line_txt("of search, from 1 to 5 September", fs=20, color=MUTED).move_to([3.6, 0.45, 0])
        stats = VGroup(line_txt("2.7 million messages", fs=24, color=INK),
                       line_txt("130 billion output tokens", fs=24, color=INK),
                       line_txt("one 166-page paper", fs=24, color=GOLD)).arrange(DOWN, aligned_edge=LEFT, buff=0.18)
        stats.move_to([tl_x0 + stats.width / 2, -1.75, 0])

        # -- beat 1 ----------------------------------------------------------------------- #
        vo = (
            'It was built not by a person, nor by the ChatGPT you can use, but by an '
            'internal OpenAI system: about ten thousand AI agents, working for '
            'eighty-eight hours.'
        )
        self.voice(vo)
        self.play(FadeIn(grid), run_time=0.6)
        rt = self.span("internal OpenAI", floor=0.8)
        self.play(Tween(grid, on=0.3, run_time=rt, rate_func=linear), run_time=rt)
        rt = self.span("ten thousand", floor=0.8)
        self.play(FadeIn(g_sub), Tween(grid, on=0.6, run_time=rt, rate_func=linear), run_time=rt)
        self.play(FadeIn(g_lab, shift=DOWN * 0.08), Tween(grid, on=1.0, run_time=1.2,
                  rate_func=rate_functions.ease_in_out_sine), run_time=1.2)
        self.play(FadeIn(track), FadeIn(days), FadeIn(c_lab), run_time=0.5)
        self.add(fill_live)
        self.reveal(clock, rt=0.3)
        self.play(Tween(hrs, h=88.0, run_time=self.span(floor=2.5), rate_func=linear))
        self.play(LaggedStart(*[FadeIn(m, shift=UP * 0.08) for m in stats], lag_ratio=0.3),
                  Tween(grid, done=1.0, run_time=1.0), run_time=1.2)
        self.hold()

        # -- beat 2: Lean -------------------------------------------------------------------- #
        nx, ny, cell = 30, 20, 0.145
        mods = VGroup()
        for j in range(ny):
            for i in range(nx):
                sq = Square(cell * 0.82).set_stroke(width=0).set_fill(FAINT, 1)
                sq.move_to([-3.7 - nx * cell / 2 + (i + 0.5) * cell, -0.15 + ny * cell / 2 - (j + 0.5) * cell, 0])
                mods.add(sq)
        order = np.random.default_rng(9).permutation(len(mods)) / len(mods)
        col = np.tile(np.arange(nx) / (nx - 1), ny)
        lean = Holder(h=0.0)
        chk = Holder(s=-1.0)  # a checking pass sweeping across the modules
        lit_c = mix(LEAN_C, WHITE, 0.6)
        scan_c = mix(FAINT, INK, 0.35)

        def paint_mods(g):
            k = lean.h / 17.0
            for sq, o, c in zip(g, order, col):
                near = abs(c - chk.s) < 0.05
                if o >= k:
                    sq.set_fill(scan_c if near else FAINT, 1)
                else:
                    sq.set_fill(lit_c if near else LEAN_C, 1)

        mods.add_updater(paint_mods)
        m_lab = line_txt("≈ 600 Lean modules", fs=28, color=LEAN_C, weight="BOLD").move_to([-3.7, 2.45, 0])
        m_sub = line_txt("≈ 230,000 lines, on Lean 4 and Mathlib", fs=19, color=MUTED).move_to([-3.7, -2.72, 0])
        lclock = readout(lambda: f"+ {lean.h:.0f} h", lambda m: m.move_to([3.6, 1.2, 0]), fs=72, color=INK,
                         weight="BOLD")
        l_lab = line_txt("to formalise the proof in Lean", fs=20, color=MUTED).move_to([3.6, 0.45, 0])
        checked = VGroup(make_tick(LEAN_C, scale=0.5), line_txt("every step checked by the computer", fs=22,
                                                                color=INK)).arrange(RIGHT, buff=0.2)
        checked.move_to([3.6, -0.6, 0])

        vo = (
            'Seventeen more hours, with GPT-6 Astra, turned the proof into Lean, a '
            'language in which a computer checks every step: about two hundred and '
            'thirty thousand lines.'
        )
        self.voice(vo)
        fill_live.clear_updaters()
        clock.clear_updaters()
        self.play(FadeOut(VGroup(g_lab, g_sub, track, days, c_lab, fill_live, clock, stats)), FadeOut(grid),
                  run_time=0.6)
        self.play(FadeIn(mods), FadeIn(m_lab), run_time=0.6)
        self.cue("into Lean", ambient=lambda rt: [Succession(Do(lambda: setattr(chk, "s", -0.1)),
                                                             Tween(chk, s=1.1, run_time=rt, rate_func=linear))])
        self.play(FadeIn(m_sub), FadeIn(l_lab), run_time=0.5)
        self.reveal(lclock, rt=0.3)
        self.play(Tween(lean, h=17.0, run_time=self.span("checks every step", floor=1.5), rate_func=linear))
        self.play(FadeIn(checked, shift=UP * 0.08), run_time=0.5)
        self.hold(ambient=lambda rt: [Succession(Do(lambda: setattr(chk, "s", -0.1)),
                                                 Tween(chk, s=1.1, run_time=rt, rate_func=linear))])

        # -- beat 3: lost in translation ------------------------------------------------------- #
        foot2 = self.note(NOTES["lean"])
        lw, lh = 6.3, 2.7
        pc = card(lw, lh, color=INK).move_to([-3.3, 0.2, 0])
        lc = card(lw, lh, color=LEAN_C).move_to([3.3, 0.2, 0])
        p_head = line_txt("The paper: Lemma 8.6, eq. (8.19)", fs=22, color=INK, weight="BOLD")
        p_l1 = txt("the output, measured with m derivatives,", fs=23)
        p_l2 = txt("≤  C × the input F, with m + 4 derivatives", fs=23, t2c={"m + 4": GOLD})
        p_form = VGroup(p_l1, p_l2).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        p_note = line_txt("as printed on page 95", fs=19, color=MUTED)
        pg = VGroup(p_head, p_form, p_note).arrange(DOWN, buff=0.3).move_to(pc)
        l_head = line_txt("The Lean code", fs=22, color=LEAN_C, weight="BOLD")
        l_name = mono("norm_derivativeWord_inverse_le", fs=19, color=MUTED)
        l_hyp = VGroup(mono("xJet (w.length", fs=24, color=INK), mono("+ 5", fs=24, color=BAD),
                       mono(")", fs=24, color=INK)).arrange(RIGHT, buff=0.12)
        l_l2 = txt("≤  K × the input F, with m + 5 derivatives", fs=23, t2c={"m + 5": BAD})
        l_note = line_txt("one more: a weaker step", fs=19, color=BAD)
        lg = VGroup(l_head, l_name, l_hyp, l_l2, l_note).arrange(DOWN, buff=0.2).move_to(lc)
        top = line_txt("One lemma, two versions", fs=26, color=INK).move_to([0, 2.3, 0])

        vo = (
            'But Lean checks the Lean, not the paper. In October, three '
            'mathematicians found steps where the two part ways: where the paper uses '
            'four derivatives, the Lean proves a weaker step that needs five. The Lean '
            'still reaches the theorem; it just does not vouch for the paper.'
        )
        self.voice(vo)
        mods.clear_updaters()
        lclock.clear_updaters()
        self.play(FadeOut(VGroup(mods, m_lab, m_sub, l_lab, lclock, checked)), FadeOut(foot),
                  self.then(FadeIn(foot2, run_time=0.4), 0.4), run_time=0.8)
        self.play(FadeIn(top), FadeIn(pc), FadeIn(lc), FadeIn(p_head), FadeIn(l_head), FadeIn(l_name), run_time=0.7)
        self.cue("part ways", ambient=lambda rt: [Succession(glow(pc, INK, rt=rt / 2), glow(lc, LEAN_C, rt=rt / 2))])
        self.play(FadeIn(p_form), FadeIn(p_note), FadeIn(l_hyp), FadeIn(l_l2), run_time=0.6)
        k4 = SurroundingRectangle(p_l2, buff=0.14).set_stroke(GOLD, 3)
        k5 = SurroundingRectangle(VGroup(l_hyp, l_l2), buff=0.14).set_stroke(BAD, 3)
        thm = pill("Theorem 1.1", INK, fs=21, fill=0.08).move_to([0, -2.35, 0])
        a_l = arr(lc.get_bottom() + LEFT * 1.2, thm.get_right() + RIGHT * 0.05, color=LEAN_C, sw=4)
        a_p = DashedLine(pc.get_bottom() + RIGHT * 1.2, thm.get_left() + LEFT * 0.05, dash_length=0.1)
        a_p.set_stroke(MUTED, 3)
        t_l = line_txt("checked by Lean", fs=18, color=LEAN_C).next_to(a_l.get_center(), RIGHT, buff=0.2)
        t_p = line_txt("awaits review", fs=18, color=MUTED).next_to(a_p.get_center(), LEFT, buff=0.2)
        self.cue("four derivatives", ambient=lambda rt: throbs([p_form, VGroup(l_hyp, l_l2)], rt, amp=0.04))
        self.play(Create(k4), run_time=0.6)
        self.cue("needs five", ambient=lambda rt: [glow(k4, GOLD, rt=rt)])
        self.play(Create(k5), FadeIn(l_note), run_time=0.7)
        self.cue("still reaches", ambient=lambda rt: [glow(k5, BAD, rt=rt)])
        self.play(FadeIn(thm), GrowArrow(a_l), FadeIn(t_l), run_time=0.7)
        self.cue("does not vouch", ambient=lambda rt: throbs([thm], rt, amp=0.05))
        self.play(Create(a_p), FadeIn(t_p), self.keep("The computer checks the Lean. People still check the paper."),
                  run_time=0.7)
        self.settle(ambient=lambda rt: throbs([thm], rt, amp=0.05))
        self.wipe()

    # ======================================================================= #
    # 5 · Is it cracked?
    # ======================================================================= #
    def scene_status(self):
        self.chapter("5 · Is it cracked?", GOLD, NOTES["status"])
        grid = self.clay_cards(h=1.4, lift=0.13)
        grid[0].arrange(DOWN, buff=0.5)  # room for the badges between the rows
        grid[1].next_to(grid[0][0][0], UP, buff=0.14)
        grid[2].next_to(grid[0][0][1], UP, buff=0.14)
        grid.move_to([-3.55, -0.85, 0])
        C = grid.cards
        chips = VGroup(self.force_chip(C["C"]), self.force_chip(C["D"]))

        shot = paper_image("paper_cd.png", 11.0).move_to([0, 2.3, 0])
        hi_box = SurroundingRectangle(shot, buff=0.06).set_stroke(GOLD, 3)

        def stamp_(cell, s, c):
            """A badge on the bottom border of a card, at its right end."""
            m = pill(s, c, fs=17, fill=1.0)
            m[0].set_fill(PANEL, 1)
            m.move_to([cell.box.get_right()[0] - m.width / 2 - 0.15, cell.box.get_bottom()[1], 0])
            m.set_z_index(3)
            return m

        claimed = VGroup(stamp_(C["C"], "claimed 8 Sep", GOLD), stamp_(C["D"], "claimed 8 Sep", GOLD))
        status = VGroup(
            line_txt("OpenAI will not claim the prize", fs=21, color=INK),
            line_txt("the theorem is checked in Lean", fs=21, color=INK),
            line_txt("the paper: not yet independently verified", fs=21, color=INK),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        status.move_to([0.75 + status.width / 2, -0.95, 0])
        dots = VGroup(*[Dot(radius=0.05, color=c).next_to(status[i], LEFT, buff=0.16)
                        for i, c in ((0, MUTED), (1, LEAN_C), (2, BAD))])

        # -- beat 1: what is claimed, and how far it is checked ---------------------------- #
        vo = (
            "So, is it cracked? Not officially, not yet. By Clay's rules, one breakdown "
            'statement is enough, but only once it is published and, two years later, '
            'generally accepted. OpenAI will not claim the prize. Lean checks the '
            'theorem, but no one has yet independently verified the paper.'
        )
        self.voice(vo)
        self.play(FadeIn(grid), FadeIn(chips), run_time=0.7)
        self.play(FadeIn(shot, shift=UP * 0.1), run_time=0.6)
        self.cue("one breakdown statement", ambient=lambda rt: throbs([C["C"], C["D"]], rt, amp=0.04))
        self.play(Create(hi_box), *[glow(C[k].box, GOLD) for k in "CD"], FadeIn(claimed, shift=UP * 0.05),
                  run_time=0.9)
        for i, word in ((0, "will not claim"), (1, "Lean checks"), (2, "independently verified")):
            if i == 0:
                self.cue(word, ambient=lambda rt: [glow(hi_box, GOLD, rt=rt)])
            else:
                self.cue(word, ambient=lambda rt, j=i - 1: throbs([VGroup(dots[j], status[j])], rt, amp=0.05))
            self.play(FadeIn(status[i], shift=UP * 0.06), FadeIn(dots[i]), run_time=0.5)
        self.hold(ambient=lambda rt: throbs([VGroup(dots[2], status[2])], rt, amp=0.05))

        # -- beat 2: who got there first --------------------------------------------------- #
        rows_spec = [("15 Aug", "Buckmaster and Alpöge: a forced Euler blow-up", AMBER),
                     ("22 Aug", "their proof checked in Lean", AMBER),
                     ("1–5 Sep", "OpenAI's run: the Navier–Stokes blow-up", AI_C),
                     ("7 Sep", "Buckmaster and Alpöge post their results", AMBER),
                     ("8 Sep", "OpenAI posts its paper", AI_C)]
        rows = VGroup()
        for d, t, c in rows_spec:
            dl = line_txt(d, fs=19, color=c, weight="BOLD")
            tl = line_txt(t, fs=19, color=INK)
            rows.add(VGroup(dl, tl))
        x_date, x_text, y0, dy = 0.75, 2.2, 1.25, 0.58
        for k, r in enumerate(rows):
            r[0].move_to([x_date + r[0].width / 2, y0 - k * dy, 0])
            r[1].move_to([x_text + r[1].width / 2, y0 - k * dy, 0])
        spine = Line([x_text - 0.2, y0 + 0.2, 0], [x_text - 0.2, y0 - 4 * dy - 0.2, 0]).set_stroke(FAINT, 3)
        marks = VGroup(*[Dot([x_text - 0.2, y0 - k * dy, 0], radius=0.06, color=c)
                         for k, (_, _, c) in enumerate(rows_spec)])
        quote = VGroup(line_txt("OpenAI: no user input after 3 July 2026", fs=18, color=MUTED),
                       line_txt("could have influenced the results", fs=18, color=MUTED)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.08)
        quote.move_to([x_text + quote.width / 2, y0 - 4 * dy - 0.85, 0])
        tl_group = VGroup(spine, marks, rows, quote)
        keep_inside(clamp_width(tl_group, 5.8))

        vo = (
            'Credit is disputed, too. Tristan Buckmaster and Levent Alpöge had found '
            'forced blow-ups for the frictionless Euler equations in August. '
            "Buckmaster suspects their work reached OpenAI, possibly through his use "
            "of OpenAI's Codex. OpenAI says nothing users typed after the third of "
            'July could have influenced the run.'
        )
        self.voice(vo)
        self.play(FadeOut(Group(shot, hi_box, status, dots)), FadeIn(spine), run_time=0.6)
        self.cue("found forced blow-ups", ambient=lambda rt: throbs([C["C"]], rt, amp=0.03))
        self.play(LaggedStart(*[AnimationGroup(FadeIn(rows[k], shift=RIGHT * 0.1), FadeIn(marks[k]))
                                for k in (0, 1)], lag_ratio=0.4), run_time=0.9)
        self.cue("suspects their work", ambient=lambda rt: throbs([rows[0], rows[1]], rt, amp=0.03))
        self.play(LaggedStart(*[AnimationGroup(FadeIn(rows[k], shift=RIGHT * 0.1), FadeIn(marks[k]))
                                for k in (2, 3, 4)], lag_ratio=0.4), run_time=1.2)
        self.cue("nothing users typed", ambient=lambda rt: throbs([rows[3], rows[4]], rt, amp=0.03))
        self.play(FadeIn(quote, shift=UP * 0.06), run_time=0.5)
        self.hold(ambient=lambda rt: throbs([quote], rt, amp=0.03))

        # -- beat 3: no force at all --------------------------------------------------------- #
        t = np.linspace(0, 6 * np.pi, 400)
        r = 1.15 * np.exp(-t / 7.5)
        centre = np.array([3.7, -0.3, 0])
        swirl = VMobject().set_points_smoothly(np.column_stack([r * np.cos(t), r * np.sin(t), np.zeros_like(t)]))
        swirl = DashedVMobject(swirl.set_stroke(MUTED, 3), num_dashes=70).shift(centre)
        qmark = line_txt("?", fs=76, color=SMOOTH_C, weight="BOLD").move_to(centre)
        unknown = VGroup(swirl, qmark)
        f0 = line_txt("f = 0", fs=34, color=SMOOTH_C, weight="BOLD").move_to([3.7, 1.1, 0])
        gen = line_txt("(no picture yet: a different construction)", fs=17, color=MUTED)
        gen.move_to(centre + DOWN * 1.55)  # clear of the swirl at every angle (radius 1.15)
        open_tags = VGroup(stamp_(C["A"], "still open", SMOOTH_C), stamp_(C["B"], "still open", SMOOTH_C))
        nov = VGroup(line_txt("20 Nov 2026: Buckmaster and Alpöge claim", fs=21, color=INK),
                     line_txt("a blow-up with no force at all (unverified)", fs=21, color=INK)).arrange(
            DOWN, aligned_edge=LEFT, buff=0.12)
        nov.move_to([0.75 + nov.width / 2, -2.55, 0])

        vo = (
            'And the question most people mean is still open: left alone, with no '
            'force at all, can a fluid blow up? On the twentieth of November, '
            'Buckmaster and Alpöge claimed that it can. No one has confirmed it yet.'
        )
        self.voice(vo)
        self.play(FadeOut(tl_group), run_time=0.5)
        self.play(Create(swirl), FadeIn(f0), run_time=self.span("no force at all", floor=0.8))
        self.play(FadeIn(qmark, scale=0.6), *[glow(C[k].box, SMOOTH_C) for k in "AB"], FadeIn(open_tags),
                  run_time=0.8)
        self.cue("twentieth of November", ambient=lambda rt: [Rotate(swirl, -0.6, about_point=centre, run_time=rt,
                                                                       rate_func=linear)])
        self.play(FadeIn(nov, shift=UP * 0.08), FadeIn(gen), run_time=0.6)
        self.cue("No one has confirmed", ambient=lambda rt: [Rotate(swirl, -0.5, about_point=centre, run_time=rt,
                                                                      rate_func=linear)])
        self.play(self.keep("Forced: built and Lean-checked. Unforced: an open claim."), run_time=0.6)
        self.settle(ambient=lambda rt: [Rotate(swirl, -0.4, about_point=centre, run_time=rt, rate_func=linear),
                                        throbs([qmark], rt, amp=0.08)[0]])
        self.wipe()


class Intro(_Flat):
    def construct(self):
        self.over_card(
            'In September 2026, an AI system built a fluid flow that, pushed by a '
            'smooth, tuned force, breaks down in finite time. Here is that flow, and '
            'what it does and does not settle.'
        )
        self.play_intro()


class Outro(_Flat):
    def construct(self):
        self.play_outro()


class Question(_Flat):
    def construct(self):
        self.scene_question()


class Flow(_Flat):
    def construct(self):
        self.scene_vortex()


class Force(_Flat):
    def construct(self):
        self.scene_force()


class Machine(_Flat):
    def construct(self):
        self.scene_machine()


class Status(_Flat):
    def construct(self):
        self.scene_status()
