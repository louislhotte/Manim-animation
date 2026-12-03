"""AlphaFold: from a string of letters to the shape of a protein.

A short film made to be narrated (``voice`` / ``cue``): the picture and the voice carry
it, each scene keeps one caption, its takeaway. It follows one real protein all the
way through: CASP14 target T1049, the tip of a fimbria that the bacterium Proteus
mirabilis uses to build biofilms in the urinary tract. Its fold had never been seen
before 2020, and AlphaFold2 predicted it blind.

STORYBOARD (question | hero visual | what moves | takeaway)

    1 chain     what is a protein?        the 134 letters of T1049, then the same chain
                as beads; four real amino acids in ball and stick (G, S, K, W); the
                fold | letters fly onto a laid-out chain; the backbone, then the side
                chains, light up; the chain folds (a path drawn for the film, real 3.8 A
                links) into the crystal structure and turns into a cartoon, helices
                then strands light on their words; the camera of the molecule closes
                in on the zinc held by His 48, 50 and 93
                | "The sequence sets the shape. The shape does the job."
    2 problem   why was it hard?          the chain thrashing through random shapes
                beside 3 x 3 x ... = 3^134 ~ 10^64; then a grid of 1,110 squares, one
                gold | the count builds term by term; the chain settles, turns grey
                (measured) and drops into the gold square; the other 1,109 fill in
                | "1 structure measured for every 1,110 proteins known."
    3 inside    how does AlphaFold do it? the real alignment of T1049 (293 rows); its
                columns 48, 50, 93; the pair map; 48 blocks; the residue triangles
                | rows drop in; the three columns turn gold and the rows sort into
                198 / 28 / 6 / 60; the mini pocket glows; the film's coevolution map
                turns into the close-pairs map of AlphaFold's model while 48 layers
                light; 134 triangles leave one point and land in eight steps, the
                cartoon appears | "From relatives, to pairs, to a shape."
    4 test      did it work?              the letters CASP gave out; AlphaFold's model
                over the crystal; the 111 groups' scores; a carbon atom, to scale
                | the timeline of CASP14; the crystal fades in under the model, the
                tail turns amber; 111 dots land on the 0-100 axis, the gold one alone
                at 93.1; two bars grow against the carbon atom
                | "Blind test: 93 out of 100. The next best: 71."
    5 impact    what changed?             the grid of scene 2; the model, turning
                | the 1,109 squares turn blue in a wave (214 million); the Nobel; the
                model breathes ("proteins move")
                | "From a string of letters to a shape, in minutes."

Persistent motif: T1049 itself (its letters, its chain, its cartoon, its zinc pocket,
its alignment, its distance map, its triangles, its blind test) and the grid of
1,110 squares (scenes 2 and 5). Colour is a language: helix lilac, strand gold, loop
grey-blue; AlphaFold sky blue, the measured structure light grey, amber where the
prediction is off; histidine gold in the alignment.

Data (``data/bake.py`` -> ``data/protein.npz``, ``data/facts.json``): PDB 6Y4F, AlphaFold2's
CASP14 model T1049TS427_1, CASP14's official table for T1049-D1, the ColabFold MMseqs2
alignment, RCSB and EMBL-EBI counts. Sources in README.md.

Scenes render alone (``./render.sh chain --quick --check``) or stitched
(``./render.sh``). Pacing: ``AF_VOICE=0`` (pace for a reader at ``AF_WPS``), ``AF_QUICK``.
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np
from manimx import *

import fold as FO
from kit import *  # noqa: F403

D = np.load(HERE / "data" / "protein.npz")
F = json.loads((HERE / "data" / "facts.json").read_text())
SEQ = F["sequence"]
N = F["n_res"]
SS = F["ss_crystal"]
HIS = F["zinc_histidines"]  # 48, 50, 93 (1-based)
ZN = np.array(F["atoms"]["zinc"])

NOTES = {
    "chain": "PDB 6Y4F, Jiang et al. 2020 (their His 72/74/117 = 48/50/93 here). Folding path drawn for the film",
    "problem": "Levinthal (1969). RCSB PDB entries released by 28 Jul 2022. AlphaFold DB, EMBL-EBI, Jul 2022",
    "inside": "Alignment: ColabFold MMseqs2 (2026). Clue map computed for the film. Jumper et al. 2021; steps drawn",
    "test": "CASP14 target T1049-D1, official results (predictioncenter.org). Jumper et al., Nature 2021",
    "impact": "AlphaFold DB, EMBL-EBI (28 Jul 2022). Nobel Prize in Chemistry 2024 (nobelprize.org)",
}

VOICE = load_voice(HERE / "narration" / "voice.json", "AF")
LOUPE_YAW, LOUPE_PITCH = -92.0, 32.0  # looking at the zinc from outside the protein
SNAKE_ROW = 27


def class_colors(seq=SEQ):
    return np.array([rgbt(CLASS_C[aa_class(a)]) for a in seq])


def ss_colors(ss=SS):
    return np.array([rgbt(HELIX_C if s == "H" else STRAND_C if s == "E" else LOOP_C) for s in ss])


def his_actor(i, model=False, glow=0.0):
    """The side chain of histidine ``i`` (1-based) as ball and stick, from CA out."""
    key = "histidines_model" if model else "histidines"
    e = F["atoms"][key][str(i)]
    keep = [k for k, a in enumerate(e["atoms"]) if a not in ("N", "C", "O")]
    xyz = np.array(e["xyz"])[keep]
    elem = [e["elem"][k] for k in keep]
    act = Atoms(xyz, elem, ball=0.85, stick=0.22, anchor=xyz[0])
    act.rad[0] = 0.0  # CA itself sits on the cartoon
    act.glow = glow
    return act


def zinc_actor():
    a = Atoms(ZN[None, :], ["ZN"], ball=1.0, anchor=ZN)
    return a


def label(text, color=INK, fs=22, weight="MEDIUM"):
    m = line_txt(text, fs=fs, color=color, weight=weight)
    m.set_z_index(15)
    return m


class _Common(NarratedMixin):
    pace = Pace.from_env("AF", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "AlphaFold"
    SUBTITLE = "From a string of letters to the shape of a protein"
    TAGLINE = "one real protein, predicted blind in 2020"
    RECAP = "From a string of letters to a shape, in minutes."
    RULE_COLOR = AF_C
    TRACE_ENV = "AF_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("AF_WPS", 2.6))
    VO_PAD = 0.7
    SCENES = ("protein", "problem", "inside", "test", "impact")

    def intro_emblem(self):
        """A short helix ribbon next to a strand arrow."""
        t = np.linspace(0, 3 * TAU, 160)
        h = VMobject().set_points_smoothly(np.column_stack([0.11 * np.cos(t) + t / (3 * TAU) * 0.5 - 0.25,
                                                             0.11 * np.sin(t), 0 * t]))
        h.set_stroke(HELIX_C, 4)
        a = Arrow([-0.25, -0.24, 0], [0.32, -0.24, 0], buff=0, stroke_width=6, color=STRAND_C,
                  max_tip_length_to_length_ratio=0.35)
        g = VGroup(h, a)
        pad = Rectangle(width=0.6, height=0.1).set_stroke(opacity=0).set_fill(opacity=0)
        return VGroup(g, pad.next_to(g, RIGHT, buff=0))

    def say(self, text, color=INK, fs=None, y=CAPTION_Y + 0.12, weight="MEDIUM"):
        """The caption, a little higher: clear of the source line under it."""
        return super().say(text, color=color, fs=fs, y=y, weight=weight)

    def open_world(self):
        self.world = World()
        self.ticker = Ticker(self.world)
        self.add(self.ticker)
        return self.world

    def chapter(self, label_, color, note):
        """The section header and the source line, together."""
        h = self.pin(self.section_header(label_, color))
        foot = self.note(note)
        self.play(FadeIn(h, shift=DOWN * 0.2), FadeIn(foot), run_time=0.5)
        return foot

    def spin(self, view, rate=5.0):
        s = Spin(view, rate)
        self.add(s)
        return s

    def mol(self, view, *actors, z=2):
        m = Mol(view, *actors, z=z)
        self.add(m)
        return m

    def wipe(self, rt=None):
        if getattr(self, "ticker", None) is not None:
            self.remove(self.ticker)
            self.ticker = None
        super().wipe(rt)

    # ====================================================================== #
    # 1 · A chain that folds
    # ====================================================================== #
    def scene_protein(self):
        self.open_world()
        self.chapter("1 · A chain that folds", HELIX_C, NOTES["chain"])

        # the letters, as a text: 5 rows of 27
        cols, gx, gy = SNAKE_ROW, 0.405, 0.6
        rows = (N + cols - 1) // cols
        letters = VGroup()
        for i, a in enumerate(SEQ):
            r, c = divmod(i, cols)
            m = Text(a, font=MONO, font_size=28, color=CLASS_C[aa_class(a)], weight="BOLD")
            m.move_to([(c - (cols - 1) / 2) * gx, 1.25 - r * gy, 0])
            letters.add(m)
        nums = VGroup(*[line_txt(str(r * cols + 1), fs=16, color=MUTED) for r in range(rows)])
        for r, m in enumerate(nums):
            m.next_to(letters[r * cols], LEFT, buff=0.3)
        tag = label("T1049 · part of MrpH, the tip of a Proteus mirabilis fimbria", MUTED, fs=20)
        tag.move_to([0, 2.15, 0])

        vo = ("This is part of a real protein, from a bacterium that causes urinary infections: "
              "a chain of 134 amino acids, written as letters.")
        self.voice(vo)
        self.play(FadeIn(tag), LaggedStart(*[FadeIn(m, shift=DOWN * 0.08) for m in letters], lag_ratio=0.012),
                  FadeIn(nums), run_time=self.span("134", floor=2.0))
        count = label("134 amino acids", INK, fs=26, weight="BOLD")
        count.move_to([0, -2.05, 0])
        self.play(FadeIn(count, shift=UP * 0.1), run_time=0.5)
        wave = lambda rt: [LaggedStart(*[Indicate(m, scale_factor=1.3, color=INK) for m in letters],  # noqa: E731
                                       lag_ratio=0.02, run_time=rt)]
        self.cue("letters", lead=0.0, ambient=wave)
        self.hold(ambient=wave)

        # twenty kinds: the letters become beads on a chain laid out the same way,
        # then four of them, as they really are in the crystal
        snake = FO.snake(N, cols)
        view = View(cx=0, cy=-0.05, scale=0.112)
        chain = Chain(snake, SS, colors=class_colors(), cartoon=0.0, beads=1.0, tube=0.26, bead_r=1.25)
        chain.alpha = 0.0
        mol = self.mol(view, chain)
        target = view.project(snake)[0]
        flights = [m.animate.move_to([*target[i], 0]).set_opacity(0) for i, m in enumerate(letters)]
        vo = ("There are twenty kinds. All share the same backbone; each has its own side chain, "
              "small or large, oily or charged.")
        self.voice(vo)
        self.play(LaggedStart(*flights, lag_ratio=0.004), Tween(chain, alpha=1.0, run_time=1.1),
                  FadeOut(nums), FadeOut(count), FadeOut(tag), run_time=1.2)
        self.remove(letters)
        show = F["showcase"]  # letter -> residue (1-based)
        picks = [("G", "glycine", "tiny"), ("S", "serine", "small, polar"), ("K", "lysine", "long, charged"),
                 ("W", "tryptophan", "large, oily")]
        xs = [-4.9, -1.65, 1.65, 4.9]
        aa_views, bb_acts, sc_acts, names = [], [], [], VGroup()
        for (letter, name, kind), x in zip(picks, xs):
            e = F["atoms"]["showcase"][letter]
            xyz, elem, an = np.array(e["xyz"]), e["elem"], e["atoms"]
            k = {a: j for j, a in enumerate(an)}
            Nn, CA, C = xyz[k["N"]], xyz[k["CA"]], xyz[k["C"]]
            e1 = (C - Nn) / np.linalg.norm(C - Nn)  # backbone along x
            up = xyz[k["CB"]] - CA if "CB" in k else CA - (Nn + C) / 2
            up = up - (up @ e1) * e1
            e2 = up / np.linalg.norm(up)
            Rm = np.stack([e1, e2, np.cross(e1, e2)])
            loc = (xyz - CA) @ Rm.T
            bbi = [k[a] for a in ("N", "CA", "C", "O")]
            sci = [k["CA"]] + [j for j, a in enumerate(an) if a not in ("N", "CA", "C", "O")]
            bb = Atoms(loc[bbi], [elem[j] for j in bbi], ball=0.9, stick=0.2, anchor=np.zeros(3))
            sc = Atoms(loc[sci], [elem[j] for j in sci], ball=0.9, stick=0.2, anchor=np.zeros(3))
            sc.rad[0] = 0.0
            if len(sci) == 1:
                sc.alpha = 0.0
            for a_ in (bb, sc):
                a_.grow = 0.0
            v = View(cx=x, cy=0.55, scale=0.30, yaw=-25, pitch=12, pivot=(0, 1.6, 0))
            self.mol(v, bb, sc, z=3)
            self.spin(v, 14.0)
            aa_views.append(v)
            bb_acts.append(bb)
            sc_acts.append(sc)
            nm = label(f"{name} · {letter}", CLASS_C[aa_class(letter)], fs=22, weight="BOLD")
            kd = label(kind, MUTED, fs=18)
            names.add(VGroup(nm, kd).arrange(DOWN, buff=0.12).move_to([x, -0.95, 0]))
        picked = [show[c] - 1 for c, _, _ in picks]
        self.play(Tween(view, scale=0.04, cy=-2.5), ArrTween(chain, "hi", 1.0, idx=picked),
                  *[Tween(a_, grow=1.0) for a_ in bb_acts + sc_acts],
                  LaggedStart(*[FadeIn(n_) for n_ in names], lag_ratio=0.15), run_time=self.span("backbone", floor=0.9))
        bb_tag = label("backbone", MUTED, fs=20).move_to([-6.05, 0.3, 0])
        sc_tag = label("side chain", MUTED, fs=20).move_to([-6.05, 1.3, 0])
        self.cue("backbone")
        self.play(*[Tween(a_, glow=1.0, run_time=0.5) for a_ in bb_acts], FadeIn(bb_tag), run_time=0.5)
        self.cue("side chain")
        self.play(*[Tween(a_, glow=0.0) for a_ in bb_acts], *[Tween(a_, glow=1.0) for a_ in sc_acts],
                  FadeIn(sc_tag), run_time=0.5)
        self.hold(ambient=lambda rt: [Tween(chain, beads=1.1, rate_func=there_and_back, run_time=rt)])

        # the fold: the same chain, from laid out to the crystal's shape
        vo = ("In the cell, the chain folds into one precise shape: "
              "coils called helices, and strands that pair into sheets.")
        self.voice(vo)
        aa_layers = [m for m in self.mobjects if isinstance(m, Mol) and m is not mol]
        spins = [m for m in self.mobjects if isinstance(m, Spin)]
        self.play(*[FadeOut(m) for m in aa_layers], FadeOut(names), FadeOut(bb_tag), FadeOut(sc_tag),
                  Tween(view, scale=0.112, cy=-0.05, run_time=1.0), ArrTween(chain, "hi", 0.0), run_time=1.0)
        for s_ in spins:
            self.remove(s_)
        start = np.full(N, 0.32)
        start[np.array([c == "H" for c in SS])] = 0.0
        folding = FO.Folding(snake, D["ca_xtal"], start=start, dur=0.62)
        folding.path()

        def set_fold(t):
            chain.ca = folding.at(t)
            want = 0.112 + (0.13 - 0.112) * t
            view.scale = 1.0
            q, _, k = view.project(chain.ca)
            dx = np.abs(q[:, 0] - view.cx).max() + 0.25
            up = (q[:, 1] - view.cy).max() + 0.25
            down = (view.cy - q[:, 1]).max() + 0.25
            fit = min(6.3 / dx, (2.45 - view.cy) / up, (view.cy + 2.75) / down)
            view.scale = min(want, fit)

        self.cue("folds", lead=0.5)
        spin = self.spin(view, 0.0)
        self.play(Drive(set_fold, rate_func=smooth), Tween(view, cy=-0.05, pitch=8),
                  Tween(spin, rate=7.0), Tween(chain, beads=0.55, tube=0.3),
                  run_time=self.span("coils", floor=2.5))
        self.play(Tween(chain, cartoon=1.0, beads=0.0, tube=0.34), ArrTween(chain, "col", ss_colors()), run_time=0.9)
        helix = [i for i, c in enumerate(SS) if c == "H"]
        strands = [i for i, c in enumerate(SS) if c == "E"]
        self.cue("helices", lead=0.2)
        self.play(ArrTween(chain, "hi", 1.0, idx=helix, run_time=0.5))
        self.play(ArrTween(chain, "hi", 0.0, idx=helix, run_time=0.6))
        self.cue("strands", lead=0.2)
        self.play(ArrTween(chain, "hi", 1.0, idx=strands, run_time=0.5))
        self.cue("sheets")
        self.play(ArrTween(chain, "hi", 0.0, idx=strands, run_time=0.7))
        self.hold()

        # the shape does the job: the zinc between three histidines
        vo = ("And the shape does the work. This one grips a zinc ion between three histidines, "
              "and needs it to help the bacteria build a biofilm.")
        self.voice(vo)
        self.play(self.keep("The sequence sets the shape. The shape does the job."))
        # a loupe on the pocket: the whole protein moves left, the close-up opens on the right
        lv = View(cx=3.55, cy=-0.05, scale=0.36, pitch=LOUPE_PITCH, yaw=LOUPE_YAW, pivot=tuple(ZN))
        lchain = Chain(D["ca_xtal"], SS, colors=ss_colors(), cartoon=1.0)
        fade = np.full(N, 0.55)
        fade[np.array(HIS) - 1] = 0.0
        lchain.fade = fade
        hisx = [his_actor(i) for i in HIS]
        zn = zinc_actor()
        for a_ in hisx + [zn]:
            a_.grow = 0.0
        loupe = Mol(lv, lchain, *hisx, zn, z=3)
        R_L = 2.35
        loupe.clip = (lv.cx, lv.cy, R_L)
        loupe.alpha = 0.0
        wld = self.world
        sync = Live(lambda: setattr(lv, "spin", 12.0 * np.sin(wld.t * 0.5)))  # a gentle rocking
        self.add(loupe, sync)
        ring = Circle(radius=R_L).move_to([lv.cx, lv.cy, 0]).set_stroke(ZINC_C, 2.5).set_z_index(4)
        dot_r = 0.42
        spot = Circle(radius=dot_r).set_stroke(ZINC_C, 2.5).set_z_index(4)
        follow(spot, lambda: view.point(ZN))

        def lens_line():
            c = view.point(ZN)
            d = np.array([lv.cx, lv.cy, 0]) - c
            u = d / (np.linalg.norm(d) + 1e-9)
            return Line(c + u * dot_r, np.array([lv.cx, lv.cy, 0]) - u * R_L).set_stroke(ZINC_C, 2).set_z_index(4)

        link = always_redraw(lens_line)
        self.cue("This one", lead=0.4)
        self.play(Tween(view, cx=-3.45, scale=0.118), run_time=0.9)
        self.play(Create(spot), Create(ring), Tween(loupe, alpha=1.0), run_time=0.7)
        self.add(link)
        self.cue("zinc", lead=0.3)
        self.play(Tween(zn, grow=1.0, glow=1.0), run_time=0.5)
        his_mid = np.mean([np.array(F["atoms"]["histidines"][str(i)]["xyz"]).mean(0) for i in HIS], axis=0)

        def zn_spot():  # opposite the histidines, so the label never sits on them
            q, h = lv.point(ZN), lv.point(his_mid)
            d = q - h
            return q + d / (np.linalg.norm(d) + 1e-9) * 0.6

        zn_tag = follow(plate(label("zinc ion", ZINC_C, fs=24, weight="BOLD"), op=0.7).set_z_index(15), zn_spot)
        self.play(FadeIn(zn_tag), run_time=0.3)
        self.cue("histidines", lead=0.5)
        tags = VGroup()
        for i in HIS:
            tip = np.array(F["atoms"]["histidines"][str(i)]["xyz"]).mean(0)

            def where(p=tip):
                q = lv.point(p)
                c = np.array([lv.cx, lv.cy, 0])
                d = q - lv.point(ZN)
                return q + d / (np.linalg.norm(d) + 1e-9) * 0.85

            tags.add(follow(plate(label(f"His {i}", INK, fs=22, weight="BOLD"), op=0.7).set_z_index(15), where))
        self.play(*[Tween(a_, grow=1.0) for a_ in hisx], LaggedStart(*[FadeIn(t_) for t_ in tags], lag_ratio=0.2),
                  run_time=0.9)
        self.hold(ambient=lambda rt: [Breathe(zn, rt, attr="glow", lo=0.5, hi=1.0, period=1.6)])
        self.settle()
        self.wipe()

    # ====================================================================== #
    # 2 · Why it was hard
    # ====================================================================== #
    def scene_problem(self):
        w = self.open_world()
        self.chapter("2 · Why it was hard", AMBER, NOTES["problem"])
        view = View(cx=-3.3, cy=-0.1, scale=0.085, pitch=8)
        chain = Chain(D["ca_xtal"], SS, colors=ss_colors(), cartoon=1.0, beads=0.0)
        mol = self.mol(view, chain)
        self.spin(view, 5.0)
        thr = FO.Thrash(D["ca_xtal"], amp=0.0, seed=11, speed=0.3)
        amp = Holder(a=0.0)
        live = Live(lambda: setattr(chain, "ca", thr.at(w.t, amp.a)))

        vo = ("But the letters do not show the shape. If each amino acid could bend just three ways, "
              "this chain could take ten to the sixty-four shapes.")
        self.voice(vo)
        self.play(FadeIn(mol), run_time=0.6)
        self.add(live)
        grey = np.tile(rgbt("#AEB7C7"), (N, 1))
        self.play(Tween(chain, cartoon=0.0, beads=0.42, tube=0.3), ArrTween(chain, "col", grey),
                  Tween(amp, a=0.3), Tween(view, scale=0.066), run_time=1.6)
        # the count, term by term
        fs = 40
        threes = VGroup(*[Text(s, font_size=fs, color=INK if s == "3" else MUTED)
                          for s in ("3", "×", "3", "×", "3", "×", "…", "×", "3")]).arrange(RIGHT, buff=0.16)
        threes.move_to([3.5, 1.1, 0])
        brace = Brace(threes, DOWN, buff=0.12, color=MUTED)
        times = label("one 3 for each of the 134 amino acids", MUTED, fs=20).next_to(brace, DOWN, buff=0.12)
        self.cue("bend just three", lead=0.4)
        self.play(LaggedStart(*[FadeIn(m, shift=RIGHT * 0.1) for m in threes], lag_ratio=0.12), run_time=1.2)
        self.play(GrowFromCenter(brace), FadeIn(times), run_time=0.6)
        pow3 = mtext([("= 3", "b", INK), ("134", "^", INK)], base_fs=48)
        approx = mtext([("≈ 10", "b", AMBER), ("64", "^", AMBER)], base_fs=64)
        res = VGroup(pow3, approx).arrange(RIGHT, buff=0.4).move_to([3.5, -1.35, 0])
        self.play(FadeIn(pow3), run_time=0.6)
        self.cue("ten to the", lead=0.4)
        self.play(FadeIn(approx, scale=1.15), Tween(amp, a=0.36), run_time=0.7)
        shapes = label("possible shapes", AMBER, fs=22).next_to(approx, DOWN, buff=0.2)
        self.play(FadeIn(shapes), run_time=0.4)
        self.hold()

        # measured: one in a thousand
        vo = ("So shapes are measured, often with crystals and X-rays, over months of work. "
              "For every structure measured, more than a thousand proteins were known only as letters.")
        self.voice(vo)
        cols, rows = 37, 30
        cell = 0.148
        grid = Grid(cols, rows, x0=0.95, y_top=2.32, cell=cell)
        grid.shown, grid.gold, grid.alpha = 1.0, 1.0, 1.0
        self.add(Live(lambda: setattr(grid, "phase", 1.6 * w.t)))
        self.play(FadeOut(VGroup(threes, brace, times, res, shapes)), Tween(amp, a=0.0, run_time=1.6),
                  ArrTween(chain, "col", np.tile(rgbt(XTAL_C), (N, 1)), run_time=1.6), Tween(view, scale=0.1),
                  Tween(chain, cartoon=1.0, beads=0.0, tube=0.34, run_time=1.6), run_time=1.6)
        self.remove(live)
        chain.ca = D["ca_xtal"].copy()
        xray = label("measured by X-ray crystallography", XTAL_C, fs=22).move_to([-3.3, -2.45, 0])
        self.play(FadeIn(xray), run_time=0.5)
        self.cue("For every", lead=0.6)
        # the grid lays itself out, and the protein drops into its first square
        gc = grid.corner(0) + np.array([(cell - grid.gap) / 2, -(cell - grid.gap) / 2, 0])
        self.add(grid)
        grid.shown, grid.gold = 0.0, 0.0
        self.play(Tween(grid, shown=float(grid.n), rate_func=linear), FadeOut(xray), run_time=0.9)
        self.play(Tween(view, cx=float(gc[0]), cy=float(gc[1]), scale=0.0032), Tween(grid, gold=1.0), run_time=0.9)
        self.remove(mol)
        k1 = label("1 square = 193,368 (counts of July 2022)", MUTED, fs=20)
        gold_key = VGroup(Square(0.22).set_fill(GOLD, 1).set_stroke(width=0),
                          label("measured: 193,368 structures", GOLD, fs=22)).arrange(RIGHT, buff=0.18)
        dim_key = VGroup(Square(0.22).set_fill("#2A3142", 1).set_stroke(MUTED, 1.5),
                         label("known proteins in all: 214 million", INK, fs=22)).arrange(RIGHT, buff=0.18)
        keys = VGroup(gold_key, dim_key, k1).arrange(DOWN, aligned_edge=LEFT, buff=0.32).move_to([-3.6, 0.2, 0])
        self.play(FadeIn(gold_key), run_time=0.4)
        self.cue("more than a thousand", lead=0.5)
        self.play(FadeIn(dim_key), FadeIn(k1), Indicate(VGroup(dim_key[0]), color=INK), Tween(grid, shim=1.0),
                  run_time=0.8)
        self.play(self.keep("1 structure measured for every 1,110 proteins known."))
        self.hold(ambient=lambda rt: [Breathe(grid, rt, attr="gold", lo=0.55, hi=1.0, period=1.4)])
        self.settle()
        self.wipe()

    # ====================================================================== #
    # 3 · Inside AlphaFold
    # ====================================================================== #
    def scene_inside(self):
        self.open_world()
        self.chapter("3 · Inside AlphaFold", AF_C, NOTES["inside"])
        X = D["msa_raw"]
        x0, top, wd, ht = -6.55, 2.25, 6.9, 4.75
        ali = Alignment(X, x0, top, wd, ht)
        ali.reveal = 0.0
        self.add(ali)
        q_frame = Rectangle(width=wd + 0.06, height=ht / X.shape[0] * 1.0 + 0.05).set_stroke(GOLD, 2)
        q_frame.move_to([x0 + wd / 2, ali.row_y(0), 0]).set_z_index(5)
        ticks = VGroup()
        for c in (1, 134):
            t_ = label(str(c), MUTED, fs=16).move_to([ali.col_x(c - 1), top + 0.2, 0])
            ticks.add(t_)
        qtag = label("T1049", GOLD, fs=18).next_to(q_frame, RIGHT, buff=0.12)

        vo = ("AlphaFold starts from the protein's relatives. One search today finds 292 related sequences, "
              "lined up letter by letter.")
        self.voice(vo)
        self.play(Tween(ali, reveal=1.0), Create(q_frame), FadeIn(qtag), FadeIn(ticks), run_time=0.8)
        rel = label("292 relatives", INK, fs=26, weight="BOLD").move_to([3.6, 1.6, 0])
        self.play(Tween(ali, reveal=float(X.shape[0]), rate_func=linear), run_time=self.span("lined up", floor=1.6))
        self.play(FadeIn(rel), run_time=0.4)
        self.hold(ambient=lambda rt: [Tween(ali, sweep=float(X.shape[1] + 3), rate_func=linear, run_time=rt)])
        ali.sweep = -10.0

        # the three histidines: together or not at all
        z = F["zinc_columns"]
        vo = ("Look at positions 48, 50 and 93. In 198 relatives, all three are histidines; in 28, none is. "
              "They change together: a clue that they touch. They hold the zinc.")
        self.voice(vo)
        self.cue("positions", lead=0.4)
        cols = [h - 1 for h in HIS]
        ali.focus = cols
        ctags = VGroup(label("48 · 50", GOLD, fs=18).move_to([(ali.col_x(47) + ali.col_x(49)) / 2, top + 0.2, 0]),
                       label("93", GOLD, fs=18).move_to([ali.col_x(92), top + 0.2, 0]))
        self.play(Tween(ali, dim=1.0, hcol=1.0), FadeOut(ticks), FadeIn(ctags), FadeOut(qtag), run_time=0.9)
        order = D["msa_zinc_order"]
        group = D["msa_zinc_group"]
        slot = np.empty(len(order))
        slot[order] = np.arange(len(order))
        scan = lambda rt: [Breathe(ali, rt, attr="glow", period=1.2),  # noqa: E731
                           Tween(ali, scan=float(X.shape[0] + 8), rate_func=linear, run_time=rt)]
        ali.scan = -8.0
        self.cue("198", lead=0.5, ambient=scan)
        ali.scan = -10.0
        self.play(ArrTween(ali, "slot", slot, run_time=1.4), q_frame.animate.set_opacity(0), run_time=1.4)
        # brackets beside the sorted rows
        rh = ht / X.shape[0]

        def span_of(g):
            idx = np.flatnonzero(group == g)
            return idx.min(), idx.max()

        brackets = VGroup()
        xr = x0 + wd + 0.22
        for g, txt_, col in ((0, f"{z['all_his']}: H H H", GOLD), (1, f"{z['no_his']}: none", INK),
                             (2, f"{z['mixed']}: mixed", MUTED), (3, f"{z['gap']}: a gap", MUTED)):
            a_, b_ = span_of(g)
            if g == 0:
                a_ = 1  # the query sits on top of its group: count relatives only
            y0, y1 = top - a_ * rh, top - (b_ + 1) * rh
            br = Line([xr, y0 - 0.01, 0], [xr, y1 + 0.01, 0]).set_stroke(col, 3)
            t_ = label(txt_, col, fs=20 if g < 2 else 17, weight="BOLD" if g < 2 else "NORMAL")
            t_.move_to([xr + 0.2 + t_.width / 2, (y0 + y1) / 2, 0])
            brackets.add(VGroup(br, t_))
        brackets[2][1].shift(DOWN * 0.1)
        brackets[1][1].shift(UP * 0.04)
        self.play(FadeIn(brackets[0]), run_time=0.4)
        ali.scan = -8.0
        self.cue("28", lead=0.3, ambient=scan)
        ali.scan = -10.0
        self.play(FadeIn(brackets[1]), FadeIn(brackets[2]), FadeIn(brackets[3]), run_time=0.5)
        # the pocket, small, on the right
        pv = View(cx=4.9, cy=-0.75, scale=0.3, pitch=LOUPE_PITCH, yaw=LOUPE_YAW, pivot=tuple(ZN))
        pchain = Chain(D["ca_xtal"], SS, colors=ss_colors(), cartoon=1.0)
        fade = np.ones(N) * 0.6
        fade[np.array(HIS) - 1] = 0.0
        pchain.fade = fade
        phis = [his_actor(i) for i in HIS]
        pzn = zinc_actor()
        pzn.glow = 0.0
        pm = Mol(pv, pchain, *phis, pzn, z=2)
        pm.clip = (pv.cx, pv.cy, 1.65)
        pm.alpha = 0.0
        self.add(pm)
        pring = Circle(radius=1.65).move_to([pv.cx, pv.cy, 0]).set_stroke(ZINC_C, 2.5).set_z_index(4)
        wld = self.world
        self.add(Live(lambda: setattr(pv, "spin", 12.0 * np.sin(wld.t * 0.5))))
        self.play(FadeOut(rel), run_time=0.3)
        ali.scan = -8.0
        self.cue("touch", lead=0.5, ambient=scan)
        ali.scan = -10.0
        self.play(Tween(pm, alpha=1.0), Create(pring), run_time=0.8)
        self.cue("hold the zinc", lead=0.3)
        ztag = label("the zinc pocket", ZINC_C, fs=20).next_to(pring, UP, buff=0.18)
        self.play(Tween(pzn, glow=1.0), *[Tween(a_, glow=0.8) for a_ in phis], FadeIn(ztag), run_time=0.6)
        self.hold(ambient=lambda rt: [Breathe(pzn, rt, attr="glow", lo=0.4, hi=1.0, period=1.5)])

        # the pair table, refined by 48 blocks
        vo = ("Clues like this fill a table of every pair of amino acids. "
              "Forty-eight layers of the network refine that table, until it says which pairs sit close.")
        self.voice(vo)
        side, mx0, mtop = 4.5, -0.75, 2.25
        pmap = PairMap(clue_colors(D["coevo"]), dist_colors(D["dmap_model"]), x0=mx0, y_top=mtop, side=side)
        pmap.alpha = 0.0
        self.add(pmap)
        self.play(FadeOut(pm), FadeOut(pring), FadeOut(brackets), FadeOut(ctags), FadeOut(ztag), Tween(ali, dim=0.0, hcol=0.0),
                  Tween(ali, x0=-6.55, w=2.5, y_top=1.55, h=3.1), q_frame.animate.set_opacity(0), run_time=0.9)
        self.remove(q_frame)
        frame_ = Square(side).move_to([mx0 + side / 2, mtop - side / 2, 0]).set_stroke(FAINT, 2)
        mlab = VGroup(label("clues computed from the alignment", MUTED, fs=18),
                      label("bright: the two positions change together", MUTED, fs=16)).arrange(DOWN, buff=0.08)
        mlab.next_to(frame_, DOWN, buff=0.14)
        self.play(Tween(pmap, alpha=1.0), FadeIn(mlab), Create(frame_), run_time=0.8)
        # the cell for His 48 and His 93
        i, j = HIS[0] - 1, HIS[2] - 1
        cpt = pmap.cell(i, j)
        cross = VGroup(
            DashedLine([mx0, cpt[1], 0], cpt, dash_length=0.06).set_stroke(GOLD, 1.5),
            DashedLine([cpt[0], mtop, 0], cpt, dash_length=0.06).set_stroke(GOLD, 1.5),
            Square(0.14).move_to(cpt).set_stroke(GOLD, 2.5),
        ).set_z_index(6)
        ci = label("His 48", GOLD, fs=16).next_to([mx0, cpt[1], 0], LEFT, buff=0.08)
        cj = label("His 93", GOLD, fs=16).next_to([cpt[0], mtop, 0], UP, buff=0.06)
        self.cue("every pair", lead=0.3)
        self.play(Create(cross), FadeIn(ci), FadeIn(cj), run_time=0.7)
        # the 48 blocks: a column of bars that light one after the other
        bars = VGroup(*[Rectangle(width=1.0, height=0.05).set_fill(FAINT, 1).set_stroke(width=0) for _ in range(48)])
        bars.arrange(UP, buff=0.034).move_to([-2.45, -0.05, 0])
        btag = label("48 layers", AF_C, fs=22, weight="BOLD").next_to(bars, UP, buff=0.2)
        a1 = arr([-3.95, -0.05, 0], [-3.05, -0.05, 0], color=MUTED)
        a2 = arr([-1.85, -0.05, 0], [mx0 - 0.25, -0.05, 0], color=MUTED)
        self.play(FadeIn(bars), FadeIn(btag), GrowArrow(a1), GrowArrow(a2), run_time=0.5)
        prog = Holder(k=0.0)

        def light():
            k = prog.k
            for n_, b in enumerate(bars):
                b.set_fill(AF_C if n_ < k else FAINT, 1)
            pmap.mix = float(np.clip(k / 48, 0, 1))

        bars.add_updater(lambda m: light())
        self.cue("Forty-eight", lead=0.3)
        self.play(Tween(prog, k=48.0, rate_func=linear), run_time=self.span("sit close", floor=2.0, lead=0.0))
        bars.clear_updaters()
        # the colour key of the map
        key = VGroup(*[Rectangle(width=0.22, height=0.06).set_fill(rgb_to_color(dist_colors(np.array([d]))[0]), 1)
                       .set_stroke(width=0) for d in np.linspace(0, 32, 40)]).arrange(DOWN, buff=0)
        key.next_to(frame_, RIGHT, buff=0.3).align_to(frame_, UP)
        kn = label("near", INK, fs=16).next_to(key, RIGHT, buff=0.12).align_to(key, UP)
        kf = label("32 Å", MUTED, fs=16).next_to(key, RIGHT, buff=0.12).align_to(key, DOWN)
        mlab2 = VGroup(label("which pairs sit close, in AlphaFold2's model", MUTED, fs=18),
                       label("bright: close together in 3D", MUTED, fs=16)).arrange(DOWN, buff=0.08)
        mlab2.next_to(frame_, DOWN, buff=0.14)
        self.play(FadeIn(key), FadeIn(kn), FadeIn(kf), FadeOut(mlab, run_time=0.3), self.then(FadeIn(mlab2), 0.35),
                  run_time=0.8)
        self.hold()

        # the triangles
        vo = ("Then each amino acid becomes a triangle, its three backbone atoms. "
              "All start at one point, and eight steps move them into place.")
        self.voice(vo)
        ramp = [mix(SKY, MINT, x) for x in np.linspace(0, 1, 45)] + [mix(MINT, GOLD, x) for x in np.linspace(0, 1, 45)] \
            + [mix(GOLD, AMBER, x) for x in np.linspace(0, 1, N - 90)]
        tcol = np.array([rgbt(c.to_hex()) for c in ramp])
        fr = Frames(D["n_model"], D["ca_model"], D["c_model"], tcol, size=2.0)
        fr.alpha = 0.0
        tv = View(cx=3.3, cy=-0.2, scale=0.105, pitch=10, yaw=-15)
        tchain = Chain(D["ca_model"], F["ss_model"], colors=np.tile(rgbt(AF_C), (N, 1)), cartoon=1.0)
        tchain.alpha = 0.0
        self.mol(tv, tchain, fr)
        self.spin(tv, 5.0)
        self.play(FadeOut(VGroup(bars, btag, a1, a2, cross, ci, cj, mlab2, key, kn, kf)), Tween(ali, alpha=0.0),
                  Tween(pmap, x0=-6.45, y_top=1.75, side=3.4), frame_.animate.scale(3.4 / side).move_to(
                      [-6.45 + 1.7, 1.75 - 1.7, 0]), run_time=0.9)
        self.remove(ali)
        stag = label("the map", MUTED, fs=18).next_to(frame_, DOWN, buff=0.15)
        a3 = arr([-2.75, 0.05, 0], [-0.75, 0.05, 0], color=MUTED)
        pt = label("134 triangles, one point", MUTED, fs=18).move_to([3.3, -2.45, 0])
        self.play(FadeIn(stag), GrowArrow(a3), Tween(fr, alpha=1.0), FadeIn(pt), run_time=0.6)
        step = Holder(k=0.0)
        stxt = always_redraw(lambda: label(f"step {max(1, min(8, int(np.ceil(step.k - 1e-6))))} of 8", AF_C, fs=22,
                                           weight="BOLD").move_to([3.3, 2.15, 0]))
        rng = np.random.default_rng(5)
        late = rng.uniform(0, 0.35, N)

        def move():
            k = step.k / 8
            p = np.clip(k - late * (1 - k), 0, 1)
            fr.prog[:] = 1 - (1 - p) ** 1.6
            fr.jitter = 0.25 * (1 - k)

        drv = Live(move)
        self.add(drv)
        self.cue("eight steps", lead=0.4, ambient=lambda rt: [Breathe(fr, rt, attr="size", lo=2.0, hi=5.0, period=1.1)])
        fr.size = 2.0
        self.add(stxt)
        self.play(FadeOut(pt), run_time=0.3)
        rt8 = self.span(None, floor=3.6)
        self.play(Succession(*[Tween(step, k=float(s_), rate_func=smooth, run_time=rt8 / 8) for s_ in range(1, 9)]),
                  run_time=rt8)
        self.remove(drv)
        fr.prog[:] = 1.0
        fr.jitter = 0.0
        self.play(Tween(tchain, alpha=1.0), Tween(fr, alpha=0.0), FadeOut(stxt), run_time=1.0)
        self.play(self.keep("From relatives, to pairs, to a shape."))
        self.settle()
        self.wipe()

    # ====================================================================== #
    # 4 · The blind test
    # ====================================================================== #
    def scene_test(self):
        self.open_world()
        self.chapter("4 · The blind test", GOOD, NOTES["test"])
        view = View(cx=-2.6, cy=-0.25, scale=0.125, pitch=10, yaw=-15)
        af = Chain(D["ca_model"], F["ss_model"], colors=np.tile(rgbt(AF_C), (N, 1)), cartoon=1.0)
        xt = Chain(D["ca_xtal"], SS, colors=np.tile(rgbt(XTAL_C), (N, 1)), cartoon=1.0)
        af.alpha, xt.alpha = 0.0, 0.0
        mol = self.mol(view, xt, af)
        self.spin(view, 5.0)

        # what CASP handed out: the letters, and nothing else
        cols_, gx, gy = 27, 0.205, 0.36
        letters = VGroup()
        for i, a_ in enumerate(SEQ):
            r, c = divmod(i, cols_)
            m = Text(a_, font=MONO, font_size=17, color=CLASS_C[aa_class(a_)], weight="BOLD")
            m.move_to([-3.75 + (c - (cols_ - 1) / 2) * gx, 0.55 - r * gy, 0])
            letters.add(m)
        ltag = label("what the groups were given", MUTED, fs=18).next_to(letters, UP, buff=0.3)

        vo = ("In 2020, a blind contest called CASP released this sequence, and 111 groups sent in predictions. "
              "The real structure stayed secret, and its fold had never been seen before.")
        self.voice(vo)
        self.play(LaggedStart(*[FadeIn(m) for m in letters], lag_ratio=0.006), FadeIn(ltag), run_time=0.9)
        # the timeline of the target
        x_a, x_b, y = 1.0, 6.2, 1.25
        frac = 21 / 71  # 9 Jun -> 30 Jun, of 9 Jun -> 19 Aug
        x_m = x_a + (x_b - x_a) * frac
        line = Line([x_a, y, 0], [x_b, y, 0]).set_stroke(MUTED, 3)
        d1 = Dot([x_a, y, 0], 0.08, color=INK)
        dm = Dot([x_m, y, 0], 0.08, color=GOOD)
        d2 = Dot([x_b, y, 0], 0.08, color=XTAL_C)
        t1 = VGroup(label("9 Jun 2020", INK, fs=20, weight="BOLD"), label("sequence released", MUTED, fs=18))
        t1.arrange(DOWN, buff=0.1, aligned_edge=LEFT).next_to(d1, UP, buff=0.2).align_to(d1, LEFT)
        tm = VGroup(label("30 Jun", GOOD, fs=20, weight="BOLD"), label("predictions closed", MUTED, fs=18))
        tm.arrange(DOWN, buff=0.1, aligned_edge=LEFT).next_to(dm, DOWN, buff=0.2).align_to(dm, LEFT).shift(LEFT * 0.08)
        t2 = VGroup(label("19 Aug 2020", XTAL_C, fs=20, weight="BOLD"), label("structure released", MUTED, fs=18))
        t2.arrange(DOWN, buff=0.1, aligned_edge=RIGHT).next_to(d2, UP, buff=0.2).align_to(d2, RIGHT)
        wave = lambda rt: [LaggedStart(*[Indicate(m, scale_factor=1.35, color=INK) for m in letters],  # noqa: E731
                                       lag_ratio=0.03, run_time=rt)]
        self.cue("CASP", lead=0.3, ambient=wave)
        self.play(Create(line), FadeIn(d1), FadeIn(t1), run_time=0.7)
        # 111 groups
        dots = VGroup(*[Dot(radius=0.06, color=MUTED) for _ in range(111)])
        dots.arrange_in_grid(rows=6, buff=0.095).move_to([(x_a + x_b) / 2, -0.75, 0])
        dots[0].set_color(AF_C)
        teams = label("111 groups, people and programs", INK, fs=22).next_to(dots, DOWN, buff=0.22)
        self.cue("111", lead=0.4, ambient=wave)
        self.play(LaggedStart(*[FadeIn(d_, scale=0.5) for d_ in dots], lag_ratio=0.01), FadeIn(teams), FadeIn(dm),
                  FadeIn(tm), run_time=1.2)
        self.cue("stayed secret", lead=0.3, ambient=wave)
        self.play(FadeIn(d2), FadeIn(t2), run_time=0.6)
        new = label("a fold never seen before: no template to copy", AMBER, fs=20)
        new.move_to([-3.75, -1.7, 0])
        self.cue("never been seen", lead=0.3, ambient=wave)
        self.play(FadeIn(new), run_time=0.5)
        self.hold(ambient=wave)

        # the answer, laid over the crystal
        vo = ("Here is AlphaFold's answer, laid over the crystal. "
              "Apart from the loose tail, their backbones are typically 0.9 ångströms apart.")
        self.voice(vo)

        def key(col, text):
            sw = RoundedRectangle(width=0.5, height=0.14, corner_radius=0.05).set_fill(col, 1).set_stroke(width=0)
            return VGroup(sw, label(text, col, fs=20, weight="BOLD")).arrange(RIGHT, buff=0.18)

        legend = VGroup(key(AF_C, "AlphaFold2's prediction, June 2020"), key(XTAL_C, "crystal structure, X-ray"))
        legend.arrange(DOWN, aligned_edge=LEFT, buff=0.22).move_to([1.3, 1.95, 0], aligned_edge=LEFT)
        assert legend.get_right()[0] < 6.7, legend.get_right()
        self.play(FadeOut(VGroup(line, d1, dm, d2, t1, tm, t2, dots, teams, new, letters, ltag)), Tween(af, alpha=1.0),
                  FadeIn(legend.submobjects[0]), run_time=0.8)
        self.play(Tween(xt, alpha=1.0), Tween(af, alpha=0.88), FadeIn(legend.submobjects[1]),
                  run_time=self.span("crystal", floor=0.8))
        tail = [i - 1 for i in F["tail_residues"]]
        amber = np.tile(rgbt(OFF_C), (len(tail), 1))
        self.cue("loose tail", lead=0.3)
        self.play(ArrTween(af, "col", amber, idx=tail), ArrTween(xt, "col", amber * 0.8, idx=tail),
                  ArrTween(af, "hi", 0.6, idx=tail), run_time=0.6)
        stat = VGroup(
            label(f"{F['rmsd_without_tail']:.2f} Å", AF_C, fs=40, weight="BOLD"),
            label(f"backbone RMSD over the other {N - len(tail)} residues", MUTED, fs=18),
            label(f"tail (amber): the last {len(tail)} residues", OFF_C, fs=18),
            label("1 Å = a ten-billionth of a metre", MUTED, fs=16),
        ).arrange(DOWN, buff=0.15, aligned_edge=LEFT).move_to([1.3, -0.25, 0], aligned_edge=LEFT)
        self.cue("typically", lead=0.3)
        self.play(FadeIn(stat), run_time=0.6)
        self.hold()

        # the score: 111 groups, ranked
        vo = "CASP scored it 93 out of 100. The next best group scored 71."
        self.voice(vo)
        gd = np.sort(D["gdts"])[::-1]
        bx0, bx1, by0, bh = 0.75, 6.45, -1.0, 2.4  # baseline at by0, 100 points = bh
        x1 = bx0 + 0.36  # AlphaFold2's bar stands apart, wider
        bw = (bx1 - x1) / (len(gd) - 1)
        Y_ = lambda v: by0 + bh * v / 100  # noqa: E731
        bars = VGroup()
        for k, v in enumerate(gd):
            w_ = 0.18 if k == 0 else bw * 0.78
            xc = bx0 + 0.15 if k == 0 else x1 + (k - 0.5) * bw
            r_ = Rectangle(width=w_, height=max(0.01, bh * v / 100))
            r_.set_fill(GOLD if k == 0 else "#69738A", 1).set_stroke(width=0)
            r_.move_to([xc, by0 + bh * v / 200, 0])
            bars.add(r_)
        base = Line([bx0, by0, 0], [bx1, by0, 0]).set_stroke(MUTED, 2)
        yt = VGroup()
        for v in (0, 50, 100):
            yt.add(Line([bx0 - 0.08, Y_(v), 0], [bx0, Y_(v), 0]).set_stroke(MUTED, 2))
            yt.add(label(str(v), MUTED, fs=16).next_to([bx0 - 0.08, Y_(v), 0], LEFT, buff=0.08))
        axl = VGroup(label("111 groups, ranked by their score on this protein", MUTED, fs=17),
                     label("GDT: how much of the chain lands near the real one, out of 100", MUTED, fs=15))
        axl.arrange(DOWN, buff=0.08).next_to(base, DOWN, buff=0.16)
        for r_ in bars:
            r_.stretch(0.001, 1, about_edge=DOWN)
        self.play(FadeOut(stat, run_time=0.4), legend.animate.scale(0.8).move_to([-6.2, 2.15, 0], aligned_edge=LEFT),
                  Tween(view, cx=-3.6, scale=0.095), Create(base), FadeIn(yt), FadeIn(axl),
                  LaggedStart(*[r_.animate.stretch(1000, 1, about_edge=DOWN) for r_ in bars], lag_ratio=0.006),
                  run_time=self.span("93", floor=1.0))
        a_lab = VGroup(label("AlphaFold2", GOLD, fs=20, weight="BOLD"), label("93.1", GOLD, fs=26, weight="BOLD"))
        a_lab.arrange(RIGHT, buff=0.14, aligned_edge=DOWN).next_to(bars[0], UP, buff=0.14).align_to(bars[0], LEFT)
        self.play(FadeIn(a_lab, shift=DOWN * 0.1), Indicate(bars[0], color=GOLD, scale_factor=1.0), run_time=0.6)
        n_lab = VGroup(label("next best", INK, fs=18), label("71.3", INK, fs=22, weight="BOLD"))
        n_lab.arrange(RIGHT, buff=0.12, aligned_edge=DOWN).move_to([bx0 + 1.95, Y_(71.27) + 0.34, 0])
        n_line = Line([bars[1].get_center()[0], Y_(71.27) + 0.05, 0], [n_lab.get_left()[0] - 0.08, Y_(71.27) + 0.3, 0])
        n_line.set_stroke(MUTED, 1.5)
        self.cue("71", lead=0.3)
        self.play(FadeIn(n_lab), Create(n_line), bars[1].animate.set_fill(INK, 1), run_time=0.5)
        self.play(self.keep("Blind test: 93 out of 100. The next best: 71."))
        self._cap = None  # the takeaway stays up through the last beat
        self.hold(ambient=lambda rt: [Indicate(bars[0], color=WHITE, scale_factor=1.0, run_time=rt)])

        # the whole contest, against a carbon atom: three lengths, side by side, to scale
        vo = ("Across the whole contest, its typical error was under one ångström, "
              "less than the width of a carbon atom.")
        self.voice(vo)
        chart = VGroup(base, yt, axl, bars, a_lab, n_lab, n_line)
        self.play(chart.animate.scale(0.66, about_point=[bx1, Y_(100), 0]), run_time=0.8)
        U, ly, gap = 0.8, -1.8, 0.9  # frame units per angstrom; the line the three sit on
        x = 0.6
        carbon = VGroup(Circle(radius=0.7 * U).set_fill("#4A5263", 1).set_stroke(INK, 1.5),
                        Circle(radius=0.48 * U).set_fill("#5E687C", 1).set_stroke(width=0).shift([-0.1 * U, 0.12 * U, 0]),
                        Circle(radius=0.22 * U).set_fill("#7A859B", 1).set_stroke(width=0).shift([-0.2 * U, 0.24 * U, 0]))
        carbon.move_to([x + 0.7 * U, ly, 0])
        x += 1.4 * U + gap
        bar_af = RoundedRectangle(width=0.96 * U, height=0.3, corner_radius=0.08).set_fill(AF_C, 1).set_stroke(width=0)
        bar_af.move_to([x + 0.48 * U, ly, 0])
        x += 0.96 * U + gap
        bar_nb = RoundedRectangle(width=2.8 * U, height=0.3, corner_radius=0.08).set_fill("#69738A", 1).set_stroke(width=0)
        bar_nb.move_to([x + 1.4 * U, ly, 0])
        labs = VGroup()
        for m, top_, bot_, col in ((carbon, "carbon atom", "1.4 Å, the paper's figure", INK),
                                   (bar_af, "AlphaFold2", "0.96 Å", AF_C), (bar_nb, "next best", "2.8 Å", INK)):
            g = VGroup(label(top_, col, fs=17, weight="BOLD"), label(bot_, col, fs=15)).arrange(DOWN, buff=0.08)
            g.move_to([m.get_center()[0], ly - 0.9, 0])
            labs.add(g)
        head = label("median backbone error, CASP14 (95 % of each chain), to scale", MUTED, fs=15)
        head.move_to([3.45, ly + 0.72, 0])
        assert head.get_right()[0] < 6.7, head.get_right()
        for m in (bar_af, bar_nb):
            m.stretch(0.001, 0, about_edge=LEFT)
        self.play(FadeIn(head), run_time=0.4)
        self.cue("under one", lead=0.3)
        self.play(bar_af.animate.stretch(1000, 0, about_edge=LEFT), bar_nb.animate.stretch(1000, 0, about_edge=LEFT),
                  FadeIn(labs[1]), FadeIn(labs[2]), run_time=0.8)
        self.cue("carbon atom", lead=0.4)
        self.play(FadeIn(carbon, scale=0.8), FadeIn(labs[0]), run_time=0.6)
        self.settle()
        self.wipe()

    # ====================================================================== #
    # 5 · What changed
    # ====================================================================== #
    def scene_impact(self):
        self.open_world()
        self.chapter("5 · What changed", GOLD, NOTES["impact"])
        cols, rows, cell = 37, 30, 0.148
        grid = Grid(cols, rows, x0=0.95, y_top=2.32, cell=cell)
        grid.alpha = 0.0
        self.add(grid)
        wld = self.world
        self.add(Live(lambda: setattr(grid, "phase", 1.6 * wld.t)))
        count = Holder(v=0.0)
        num = always_redraw(lambda: label(f"{count.v:,.0f}", AF_C, fs=40, weight="BOLD").move_to([-3.6, 0.9, 0]))
        what = label("predicted structures, AlphaFold DB", INK, fs=22).move_to([-3.6, 0.25, 0])

        vo = "By 2022, its database held over 200 million predicted structures: nearly every known protein."
        self.voice(vo)
        meas = label("193,368 measured (gold)", GOLD, fs=20).move_to([-3.6, -0.4, 0])
        self.play(Tween(grid, alpha=1.0), FadeIn(meas), run_time=0.7)
        self.cue("200 million", lead=0.6)
        self.add(num)
        self.play(FadeIn(what), run_time=0.3)
        self.play(Tween(grid, lit=1.0, rate_func=smooth), Tween(count, v=214684311.0, rate_func=smooth),
                  run_time=self.span("known protein", floor=2.0, lead=0.0))
        self.hold()

        # the Nobel
        vo = "In 2024, Demis Hassabis and John Jumper won a share of the Nobel Prize in Chemistry for it."
        self.voice(vo)
        self.play(FadeOut(VGroup(what, meas)), num.animate.set_opacity(0), Tween(grid, alpha=0.35), run_time=0.6)
        self.remove(num)
        medal = VGroup(Circle(radius=0.95).set_fill(GOLD, 1).set_stroke("#B8912F", 6),
                       Circle(radius=0.72).set_stroke("#B8912F", 2),
                       txt("2024", fs=30, color=BG, weight="BOLD"))
        medal.move_to([-3.6, 0.85, 0])
        prize = label("Nobel Prize in Chemistry", GOLD, fs=26, weight="BOLD").move_to([-3.6, -0.55, 0])
        who = label("Demis Hassabis · John Jumper", INK, fs=24).move_to([-3.6, -1.1, 0])
        why = label("for protein structure prediction", MUTED, fs=18).move_to([-3.6, -1.55, 0])
        baker = label("shared with David Baker, for protein design", MUTED, fs=16).move_to([-3.6, -1.95, 0])
        self.play(FadeIn(medal, scale=0.8), FadeIn(prize), run_time=0.8)
        self.cue("Demis", lead=0.3)
        self.play(FadeIn(who), FadeIn(why), FadeIn(baker), run_time=0.6)
        grid.shim = 1.0
        self.hold(ambient=lambda rt: [Throb(medal, rt, period=1.6, amp=0.05)])

        # the last word: the protein itself
        vo = ("A prediction still needs checking, and proteins move. "
              "But a first look at a shape now takes minutes, not months.")
        self.voice(vo)
        view = View(cx=0, cy=-0.1, scale=0.13, pitch=10, yaw=-20)
        chain = Chain(D["ca_model"], F["ss_model"], colors=np.tile(rgbt(AF_C), (N, 1)), cartoon=1.0)
        mol = Mol(view, chain)
        mol.alpha = 0.0
        self.add(mol)
        self.spin(view, 6.0)
        self.play(FadeOut(VGroup(medal, prize, who, why, baker)), Tween(grid, alpha=0.0), Tween(mol, alpha=1.0),
                  run_time=1.0)
        self.remove(grid)
        w = self.world
        thr = FO.Thrash(D["ca_model"], amp=0.0, seed=3, speed=0.5)
        amp = Holder(a=0.0)
        live = Live(lambda: setattr(chain, "ca", thr.at(w.t, amp.a)))
        self.add(live)
        self.cue("proteins move", lead=0.3)
        self.play(Tween(amp, a=0.07), run_time=0.8)
        self.cue("But", lead=0.2)
        self.play(Tween(amp, a=0.0), run_time=1.0)
        self.play(self.keep("From a string of letters to a shape, in minutes."))
        self.settle()
        self.wipe()


class _Flat(_Common, Scene):
    """A flat scene whose painters draw straight onto the frame."""

    def __init__(self, **kw):
        kw.setdefault("camera_class", PainterCamera)
        super().__init__(**kw)


class Intro(_Flat):
    def construct(self):
        self.over_card("AlphaFold predicts the shape of a protein from its sequence. Here is how it works.")
        self.play_intro()


class Protein(_Flat):
    def construct(self):
        self.scene_protein()


class Problem(_Flat):
    def construct(self):
        self.scene_problem()


class Inside(_Flat):
    def construct(self):
        self.scene_inside()


class Test(_Flat):
    def construct(self):
        self.scene_test()


class Impact(_Flat):
    def construct(self):
        self.scene_impact()


class Outro(_Flat):
    def construct(self):
        self.play_outro()


class AlphaFoldFilm(_Flat):
    def construct(self):
        self.play_all()
