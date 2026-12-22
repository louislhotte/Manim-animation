"""Rattle: code that comes with a proof. What Anthropic's research language is, and what it changes.

A narrated film in the house look: a view is its title (a question) and its picture, on one flat
warm page; code, formulas, numbers and names count as picture; no sentence on screen, no
subtitles, nothing that glows. The voice carries the explanation; the sources are in the README.

STORYBOARD (narrated: the voice sets the length of every beat)

    view (its title)                  hero visual (fills the frame)                 what moves
    Are tests enough?                 lists of every length, stacked: a square is   a cursor walks one list and steps past its end; the other lists come in
                                      one call at(index) on one list                around it; tests tick single squares; the bound on the index becomes
                                                                                    the clay edge index < length
    What does Rattle add?             the real Vec::at with its contract, a real    the contract slides into the function; calls run by unchecked; the
                                      caller, the caller's real one-line proof      requires clause travels to the call; the proof goes to the checker,
                                                                                    whose lamp turns green; one character more in the loop and it turns
                                                                                    red; then off, when proofs are switched off
    Does it hold on real software?    the real compress of the zlib example: its    a packet goes through compress and the reference decoder and comes
                                      contract, three tabs; two speed bars          back equal; the three versions are opened in turn; the bars cross 1
    What does that change?            the zlib example as squares of 100 lines      six squares turn clay (a person reads them); the rest is painted as
                                                                                    it is checked; a person, an AI model and a hostile author write into it
    What is still trusted?            the chain from source to processor            the contract travels down; proved links turn green, trusted ones clay;
                                                                                    the checker gets its own author (an AI) and its missing reader; the
                                                                                    conclusion is said on this picture

Persistent motif: the contract, always in the one accent, clay (the stair's edge, the requires line,
the contract of compress, the six squares, the token that travels down the chain).
Real data: ``facts.json``, written by ``bake.py`` from a clone of github.com/anthropics/rattle at its
only commit (3237c14, 17 Dec 2026): code and proof are copied from its files, sizes are counts of its
lines, speeds are the table of its benchmark. Nothing of Rattle was built or run for this film.
One thing on screen is not the repository's: in the second view, for the beat on a missing proof, the
"<" of the real loop becomes "<=" (the film's own edit, marked as a changed file; that the build then
fails follows from the guide, it was not tried). seL4: Klein et al., SOSP 2009.

    ./render.sh contract --quick --check     # one scene, 480p, edge scan + contact sheet
    ./render.sh full -q h                    # the film (1080p60)
Pacing knobs: RT_QUICK, RT_DELAY, RT_READ.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

os.environ.setdefault("MX_THEME", "warm")  # the house page: before manimx is imported (render.sh exports it too)

import numpy as np  # noqa: E402
from manimx import *  # noqa: E402

from kit import *  # noqa: E402, F403  (after manimx: the film's own pieces)

HERE = Path(__file__).resolve().parent
VOICE = load_voice(HERE / "narration" / "voice.json", "RT")
FACTS = json.loads((HERE / "facts.json").read_text())
COMMIT = FACTS["repo"]["commit"][:7]
assert COMMIT == "3237c14" and FACTS["repo"]["date"].startswith("2026-12-17")

# ---- the numbers (all from facts.json; the ones that are said are asserted) ---- #
Z = FACTS["zlib"]
READ = sum(Z["read"].values())  # what the zlib README asks a person to read
Z_CODE, Z_PROOF = Z["lines"]["rattle"], Z["lines"]["proofs"] + Z["lines"]["specs"]
Z_ALL = Z_CODE + Z_PROOF
assert (READ, Z_CODE, Z_PROOF, Z_ALL) == (645, 7493, 19976, 27469)
assert 640 <= READ <= 660  # "about six hundred and fifty lines"
assert 26_500 <= Z_ALL - READ < 27_500  # "the other twenty seven thousand lines"
assert 2 < Z_PROOF / Z_CODE < 3  # "outweigh the code here by more than two to one" ...
assert Z["lines"]["proofs"] / Z_CODE < 2  # ... which is said of specifications *and* proofs: proofs alone are 1.8 to 1
assert Z["read_programs"] == 363  # the README asks for these too, for the two command-line programs (README of the film)
C6, DEC = Z["ratios"]["compress6"], Z["ratios"]["decode"]
assert (C6, DEC) == ([1.02, 1.69, 2.1], [0.85, 1.51, 1.56])
assert DEC[0] < 1 and abs(C6[0] - 1) < 0.05  # "decompresses more slowly than libdeflate ... compresses about as fast"
assert 1.45 <= DEC[2] <= 1.6 and 1.9 <= C6[2] <= 2.2  # "about one and a half times as fast ... about twice as fast"
INTEL = Z["ratios_intel"]  # the same table's Intel row: 1.45 and 1.73, hence "on the processor it was tuned for"
assert (INTEL["decode"][2], INTEL["compress6"][2]) == (1.45, 1.73)
INDEX_VALUES = 2**64
assert f"{INDEX_VALUES:,}" == "18,446,744,073,709,551,616"  # "eighteen billion billion": 18.4e18
SEL4 = {"c": 8_700, "proof": 200_000, "py": 20}  # Klein et al., SOSP 2009: abstract, and section 5.2
AT = [s[4:] for s in FACTS["at"]["lines"]]  # the function, without the indent of its impl block
LOOP = [s[8:] for s in FACTS["caller"]["lines"]]
PROOF = FACTS["proof"]["text"]
assert PROOF.startswith("at-requires = λ known. subst (λ n. known.loop-index.index < n) ")
PROOF_ROWS = ["at-requires = λ known.", "    subst (λ n. known.loop-index.index < n)",
              "    known.len.ensures.value known.loop-index-test.is;"]
assert " ".join(r.strip() for r in PROOF_ROWS) == PROOF  # the real line, wrapped: nothing added, nothing dropped
COMPRESS = Z["compress"]["lines"]
MAIN = " ".join(t.strip() for t in FACTS["caller"]["main"]["lines"])
assert MAIN == "fn main() -> u8 ensures { result ≡ 33 }"
MAIN_CLAUSE = FACTS["caller"]["main"]["lines"][1].strip()  # the contract of that program, as its file writes it
assert MAIN_CLAUSE == "ensures { result ≡ 33 }"
Q = FACTS["quotes"]  # the sentences of the repository that the narration reads or leans on

# ---- the script: every line the narrator says (numbers spelled out) ----------- #
VO = {
    "intro": ("Rattle is a programming language that Anthropic published in December 2026. "
              "Anthropic built it for a time when, in its own words, LLMs write most code."),
    "s1a": "Code like that still has to be checked. Today, people read it and tests run it.",
    "s1b": ("Take this small function from Rattle's repository. It returns the element of a list at a given index. "
            "If the index is past the end, it reads memory outside the list."),
    "s1c": ("The same goes for a list of any length. A test tries one call. "
            "The index alone has eighteen billion billion possible values."),
    "s1d": "A proof is an argument that covers every case at once, and a machine can check each of its steps.",
    # "clause" is the guide's word, and it keeps the two keywords apart from "says" ("requires says" ran together)
    "s2a": ("In Rattle, the function states a contract. Its requires clause says what every caller must prove, "
            "which here is that the index is below the length. "
            "Its ensures clause says what the function gives back, which is the element at that index."),
    "s2b": "With that proved, the function does not check the index while the program runs.",
    "s2c": ("The check happens when the program is built. This loop calls the function, "
            "and it only runs while the index is below the length. The proof of the call is one line."),
    "s2d": ("A proof checker called AnTT reads that line and accepts it. "
            "Without a valid proof, the build fails, unless proofs are switched off."),
    "s3a": ("The repository tries this on real software, a zlib compressor. Its contract says that a slow reference decoder, "
            "about five hundred lines long, must get the original data back from the output."),
    "s3b": ("Three versions of the code meet this contract, and its counterpart for decompression. "
            "The first translates an existing verified library. "
            "It decompresses more slowly than libdeflate, the fastest unverified decompressor in the benchmark, "
            "and compresses about as fast."),
    "s3c": ("The second uses a faster algorithm, still all in Rattle. "
            "The third adds hand-written assembly, and the assembly is proved too."),
    "s3d": ("In the repository's preliminary benchmark, on the processor it was tuned for, "
            "that version decompresses whole files about one and a half times as fast as libdeflate, "
            "and at level six it compresses them about twice as fast. The contract never changed."),
    "s4a": ("Each square is one hundred lines of that zlib example. To trust it, the repository says "
            "a person needs to read the contract and the reference decoder, which come to about six hundred and fifty lines."),
    "s4b": "The other twenty seven thousand lines are the fast implementation and its proofs, and a machine checks those.",
    "s4c": ("So it matters less who wrote them. Rattle's threat model says it is designed so that, given a correct trusted base, "
            "you can trust a program without reading its proofs, even if their author is careless or looking for a shortcut. "
            "That author can be an AI model. The same page adds that Rattle does not defend against hostile source code."),
    "s4d": ("The cost is the specifications and proofs, which outweigh the code here by more than two to one. "
            "In 2009, proving the seL4 operating system kernel took about twenty person-years. "
            "Rattle's design is meant to scale with smarter models, which can help write the proofs."),
    "s4e": ("What stays with people is the contract and the definitions it rests on, "
            "which means stating precisely what the program must do."),
    "s5a": ("The proof starts one level below the source, on the compiler's intermediate code. "
            "The source code of the compiler's backend is proved to keep the program's meaning "
            "from there down to the bytes of the executable. So the guarantee is about every run of those bytes, "
            "on a mathematical model of the processor and of Linux."),
    "s5b": ("The repository lists what is still trusted. A person must read the contract, "
            "and a contract can say less than it appears to. The compiler's first stage is trusted, and it has known bugs. "
            "The proof checker is trusted too, and it is new. AI agents wrote its kernel, and no person has read it line by line."),
    "s5c": ("The match between the model and real chips is tested but not proved. "
            "Anthropic calls Rattle a research preview with known holes, and says not to use it in production."),
    # the conclusion is said over the picture it is about, not over a card
    "s5d": "A machine checks the code. A person still reads the contract.",
    "outro": "Thanks for watching.",
}
# The narration reads these sentences of the repository, or leans on them (compared with the files in bake.py).
assert "you can trust a program without reading its proofs, even if their author is careless or looking for a shortcut" in Q["author"]
assert Q["author"].startswith("Given a correct trusted base, Rattle is designed so that")
assert "We don't defend against hostile source code" in Q["hostile"] and "when LLMs write most code" in Q["llms"]
assert "known holes" in Q["holes"] and "Research preview." in Q["preview"] and "production" in Q["production"]
assert "apart from any modules that its Bazel file lists as unproved" in Q["build_fails"]
assert "agent-authored code" in Q["agentic"] and "smarter models can assist with mechanizing the proofs" in Q["models"]

# Expressions this film may not use (the user's rule: no stock phrases of machine-written prose). The check
# also refuses dashes, colons, semicolons and question marks in the voice: it states things, in plain sentences.
BANNED = (
    r"\bdelv", r"\bleverag", r"\bharness", r"\brobust", r"\bseamless", r"\blandscape", r"\bparadigm", r"\becosystem",
    r"\bgame.chang", r"\brevolution", r"\bunlock", r"\bempower", r"\belevat", r"\btapestry", r"\btestament",
    r"\bcrucial", r"\bpivotal", r"\bfundamentally", r"\bremarkabl", r"\barguably", r"\bquietly", r"\bdeeply",
    r"\btruly", r"\bincredibl", r"\bsimply put", r"\bat its core", r"\bin today's", r"\bimagine", r"\bhere's",
    r"\blet's", r"\bdive", r"\bunpack", r"\bjourney", r"\bnavigate", r"\bworth noting", r"\bimportantly",
    r"\binterestingly", r"\bnotably", r"\bmoreover", r"\bfurthermore", r"\bin conclusion", r"\bnot just\b",
    r"\bnot only\b", r"\bisn't just\b", r"\bmore than just\b", r"\bserves as\b", r"\bstands as\b", r"\bthe future of\b",
    r"\bcutting.edge", r"\bstate.of.the.art", r"\bsupercharg", r"\bmagic", r"\bever.evolving", r"\bfast.paced",
)
for _key, _text in VO.items():
    for _pat in BANNED:
        assert not re.search(_pat, _text, re.I), (_key, _pat)
    assert "—" not in _text and "–" not in _text and "--" not in _text, _key
    assert not re.search(r"[:;?!]", _text), (_key, "the voice states things, in plain sentences")

FUNC_C = FUNC  # keywords of the code panels (not lilac: lilac is a proof)
RT_COLORS = {"pub fn": FUNC_C, "unsafe": FUNC_C, "while": FUNC_C, "requires": CONTRACT_C, "ensures": CONTRACT_C}


def sweep(mob, run_time, color=INK, width=0.5, lap=1.5, peak=0.14, z=1.5):
    """A band of tint that crosses ``mob`` from left to right, again and again: it is being
    read. In a code window the band passes behind the text (``z`` 1.5: above the card, under
    its lines, which are drawn at 2); ``z=-1`` puts it behind a text that stands on the page."""
    band = Rectangle(width=width, height=mob.height + 0.02, stroke_width=0, fill_color=color, fill_opacity=0.0)
    x0, x1, y = mob.get_left()[0] + width / 2, mob.get_right()[0] - width / 2, mob.get_center()[1]
    n = max(1, round(run_time / lap))
    band.set_z_index(z)

    def step(b, a):
        u = (a * n) % 1.0 if a < 1 else 1.0
        b.move_to([x0 + (x1 - x0) * u, y, 0])
        b.set_fill(color, opacity=peak * np.sin(np.pi * u))

    return UpdateFromAlphaFunc(band, step, run_time=run_time, rate_func=linear, remover=True)


def wobble(mob, run_time, angle=0.2, period=0.45):
    """A mobject rocks from side to side and comes to rest: its work is careless."""
    n = max(1, round(run_time / period))
    base = mob.copy()

    def step(m, a):
        m.become(base.copy().rotate(angle * np.sin(2 * np.pi * n * a) * (1 - a)))

    return UpdateFromAlphaFunc(mob, step, run_time=run_time, rate_func=linear)


class _Common(NarratedMixin):
    pace = Pace.from_env("RT", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "Rattle"  # the cards: the title, the rule, the byline, and nothing else
    RULE_COLOR = CONTRACT_C
    SCENES = ("gap", "contract", "zlib", "changes", "trusted")
    TRACE_ENV = "RT_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("RT_WPS", 2.6))
    VO_PAD = 0.7

    def section_header(self, label, color=GOLD):
        """The house header, with its rule at one distance from the baseline in every scene:
        the shared one hangs the rule under the ink, so a title with a "p" or a "g" gets it lower."""
        t = line_txt(label, fs=34, color=INK, weight="BOLD")
        house = Text(label, font_size=34, color=INK, weight="BOLD").to_corner(UL, buff=0.5)
        t.shift(house.get_corner(UL) - t.body.get_corner(UL))  # its ink starts where the house puts it
        y = baseline_of(t) - 0.17
        rule = Line([t.body.get_left()[0], y, 0], [t.body.get_right()[0], y, 0]).set_stroke(color=color, width=3)
        return VGroup(t, rule)

    def intro_emblem(self):
        """Lists of four lengths and the edge between what they hold and what they do not:
        the film's picture, small, at the end of the title's rule."""
        s = Stair(range(1, 5), 4, cell=0.12, gap=0.035)
        s.remove(s.row_tags, s.col_tags, s.row_title, s.col_title)
        for c in s.outside():
            c.set_stroke(opacity=0)
        return s, s.edge(sw=3)

    def play_intro(self):
        """The house card with the title only (the title, its rule, the byline, and the film's
        emblem at the end of the rule), held for as long as its line takes to say."""
        header = Text(self.TITLE, font_size=56, color=INK, weight="BOLD")
        line = rule_under(header, color=self.RULE_COLOR)
        byline = Text(BYLINE, font_size=28, color=self.BYLINE_COLOR)
        byline.move_to([line.get_center()[0], line.get_bottom()[1] - 0.55, 0])
        stair, edge = self.intro_emblem()
        VGroup(stair, edge).move_to(line.get_right() + UP * 0.42 + LEFT * 0.42)
        self.voice(VO["intro"], at=1.5)  # the narrator starts once the title is written
        self.play(Write(header), Create(line), run_time=1.6)
        self.play(FadeIn(stair, shift=DOWN * 0.15), run_time=0.6)
        self.play(Create(edge), FadeIn(byline, shift=UP * 0.3), run_time=0.9)
        self.hold(ambient=lambda rt: [glint(stair.inside(), rt, period=2.2)])
        self.play(FadeOut(VGroup(header, line, byline, stair, edge)), run_time=1.0)
        self.card_wait(0.3)

    def play_outro(self):
        self.over_card(VO["outro"])
        super().play_outro()

    # ---- 1 · Are tests enough? One function, every list ----------------------------- #
    def scene_gap(self):
        head = self.header("Are tests enough?", CONTRACT_C)
        stair = Stair(range(1, 8), 13, cell=0.51, gap=0.09, fs=19)
        stair.shift(np.array([-3.1, 1.4, 0]) - stair.cells[0][0].get_center())
        cells, R = stair.cells, 4  # the list shown first has five elements
        mid_x = (cells[0][0].get_center()[0] + cells[0][-1].get_center()[0]) / 2
        low = cells[-1][0].get_bottom()[1]
        ON, OFF = tone(DATA_C, 1.0), tone(DATA_C, 0.0)

        sig = mono_line(AT[0], fs=21, color=PLAIN, t2c={"pub fn": FUNC_C}).set_z_index(2)
        box = RoundedRectangle(width=sig.width + 0.6, height=0.56, corner_radius=0.12, stroke_color=FAINT, stroke_width=1.5,
                               fill_color=CODE_BG, fill_opacity=1.0)
        put(box, 6.6 - box.width, 3.3)
        sig.move_to(box)
        shade = soft_shadow(box, spread=0.16, drop=0.05, radius=0.12)
        assert head.get_right()[0] < box.get_left()[0] - 1.2, "the title runs into the reader beside the code"

        def call(i, color=INK):
            """The call being made, written under its square."""
            return mono_line(f"at({i})", fs=22, color=color).move_to(cells[R][i].get_center() + DOWN * 0.62)

        # One list first, in the middle of the frame, its index numbers right above it. When the
        # lists of other lengths come in, it takes its row among them and the numbers rise to the top.
        ruler = VGroup(stair.col_tags, stair.col_title)
        lift = cells[0][0].get_center()[1] - cells[R][0].get_center()[1]
        ruler.shift(DOWN * lift)
        START = UP * 0.8 + LEFT * 0.5
        VGroup(*cells[R], ruler).shift(START)

        self.voice(VO["s1a"])
        # the function is typed, then the list it works on is laid out
        self.play(FadeIn(shade), FadeIn(box), run_time=0.4)
        self.play(LaggedStart(*[FadeIn(g) for g in sig.body.submobjects], lag_ratio=0.5), run_time=1.2)
        self.play(LaggedStart(*[FadeIn(c, scale=0.6) for c in cells[R]], lag_ratio=0.1), FadeIn(ruler),
                  run_time=self.span("people read it", floor=0.8))
        self.cue("people read it")
        reader = person(INK, s=1.0).next_to(box, LEFT, buff=0.3)
        rt = float(np.clip(self.until("tests run it") - 0.05, 0.4, 1.2))
        self.play(FadeIn(reader, scale=1.3, run_time=0.35), sweep(sig.body, rt, lap=rt, peak=0.2))  # a person, and the code being read
        self.cue("tests run it")
        cur, said = stair.cursor(R, 2), call(2)
        tick = make_tick(OK_C, sw=5, scale=0.6).next_to(said, RIGHT, buff=0.14)
        self.play(FadeIn(cur, scale=1.3), FadeIn(said, shift=UP * 0.06), run_time=0.4)
        self.play(cells[R][2].animate.set_fill(ON, 1.0), Create(tick), run_time=0.4)
        self.hold(ambient=lambda rt: [Throb(tick, rt, amp=0.2)])

        self.voice(VO["s1b"])
        self.cue("Take this small function")
        self.play(glow(box, CONTRACT_C, rt=1.0), FadeOut(tick), FadeOut(reader), cells[R][2].animate.set_fill(OFF, 1.0), run_time=1.0)
        self.cue("It returns", ambient=lambda rt: [sweep(sig.body, rt, lap=1.3, peak=0.18)])

        def go(i, color=INK, rt=0.3):
            """The cursor steps to square ``i``; the call written under it goes with it and
            changes its index on the way (the two never disagree)."""
            nonlocal said
            new = call(i, color)
            self.play(cur.animate.move_to(cells[R][i]).set_stroke(color), ReplacementTransform(said, new), run_time=rt)
            said = new

        step = float(np.clip(self.until("If the index is past") / 5 - 0.06, 0.3, 0.62))
        for i in range(5):
            go(i, rt=step * 0.5)
            self.play(cells[R][i].animate(rate_func=there_and_back).set_fill(ON, 1.0), run_time=step * 0.5)
        for i, phrase in ((5, "If the index is past"), (6, "it reads memory")):
            under = cells[R][i - 1]  # the square the cursor is on while it waits (its fill deepens: nothing swells)
            self.cue(phrase, ambient=lambda rt: [glint([under], rt, period=1.0)])
            go(i, OUT_C, rt=0.4)
            self.play(cells[R][i].animate.set_fill(tone(OUT_C), 1.0).set_stroke(OUT_C, 2.0), run_time=0.35)
        self.cue("outside the list")
        beyond = cells[R][5:]  # everything past the end of this list
        self.play(LaggedStart(*[c.animate.set_stroke(OUT_C, 2.0) for c in beyond[2:]], lag_ratio=0.2), run_time=0.7)
        self.hold(ambient=lambda rt: [glint([cells[R][5], cells[R][6]], rt, period=1.0)])

        # every length: this list takes its row, the index numbers rise, and the other lists come in around it
        self.voice(VO["s1c"])
        self.play(FadeOut(cur), FadeOut(said), *[c.animate.set_fill(opacity=0.0).set_stroke(SLOT_C, 1.6) for c in beyond],
                  run_time=0.4)
        self.play(VGroup(*cells[R]).animate.shift(-START), ruler.animate.shift(-START + UP * lift), run_time=0.6)
        others = [VGroup(stair.rows[r], stair.row_tags[r]) for r in range(len(stair.lengths)) if r != R]
        self.play(LaggedStart(*[FadeIn(o, shift=RIGHT * 0.15) for o in others], lag_ratio=0.12),
                  FadeIn(stair.row_tags[R]), FadeIn(stair.row_title), run_time=self.span("A test tries", floor=1.0))
        self.cue("A test tries")
        tests = [(4, 2), (1, 0), (6, 5), (3, 3)]  # a few squares among all these: each test is one call
        assert all(c < stair.lengths[r] for r, c in tests)
        ticks = VGroup(*[make_tick(MARK_C, sw=6, scale=0.66).move_to(cells[r][c]).set_z_index(2) for r, c in tests])
        for (r, c), t in zip(tests, ticks):
            self.play(cells[r][c].animate.set_fill(ON, 1.0), Create(t), run_time=0.22)
        self.cue("The index alone", ambient=lambda rt: throbs(list(ticks), rt, amp=0.2))
        # the only bound the index has by itself: it is a 64-bit number
        name = mono_line("index <", fs=24, color=INK)
        big = mono_line(f"{INDEX_VALUES:,}", fs=24, color=INK).next_to(name, RIGHT, buff=0.22)
        bound = VGroup(name, big).move_to([mid_x, low - 0.55, 0])
        more = line_txt("…", fs=19, color=MUTED).next_to(stair.col_tags, RIGHT, buff=0.24)
        self.play(FadeIn(name), FadeIn(more), run_time=0.3)
        self.play(LaggedStart(*[FadeIn(g, shift=LEFT * 0.12) for g in reversed(big.body.submobjects)], lag_ratio=0.05),
                  run_time=1.3)
        self.hold(ambient=lambda rt: [sweep(big, rt, color=CONTRACT_C, width=0.9, lap=1.8, peak=0.3, z=-1)])

        # a proof: the edge is drawn while the sentence is said; each list deepens as it passes, and
        # the squares past the ends, which no call can reach any more, go faint
        self.voice(VO["s1d"])
        edge = stair.edge()
        law = mono_line("index < length", fs=24, color=CONTRACT_C).move_to([mid_x, low - 0.55, 0])
        self.play(FadeOut(ticks), *[cells[r][c].animate.set_fill(OFF, 1.0) for r, c in tests], run_time=0.4)
        draw = max(1.2, self.until("and a machine") - 0.5)
        rows_in = [stair.cells[r][:n] for r, n in enumerate(stair.lengths)]
        rows_out = [stair.cells[r][n:] for r, n in enumerate(stair.lengths)]
        gone = mix(BG, FAINT, 0.7)  # still there, as faint as a card's hairline
        self.play(Create(edge, rate_func=linear, run_time=draw),
                  LaggedStart(*[AnimationGroup(*[c.animate.set_fill(ON, 1.0) for c in row]) for row in rows_in],
                              lag_ratio=0.6, run_time=draw),
                  LaggedStart(*[AnimationGroup(*[c.animate.set_stroke(gone, 1.6) for c in row]) for row in rows_out],
                              lag_ratio=0.6, run_time=draw),
                  # the bound of the index is no longer 2^64: it is the length of the list
                  Succession(Wait(draw * 0.35), FadeOut(bound, run_time=0.4), FadeIn(law, shift=UP * 0.08, run_time=0.5)))
        self.cue("a machine can check", ambient=lambda rt: [sweep(law, rt, color=CONTRACT_C, lap=1.2, peak=0.25, z=-1)])
        seen = make_tick(OK_C, sw=6, scale=0.7).next_to(law, RIGHT, buff=0.35)
        self.play(Travel(glow_dot(OK_C, r=0.085).set_z_index(6), edge, run_time=max(0.3, self.span(floor=1.6, cap=3.0) - 0.5), rate_func=linear))
        self.play(Create(seen), run_time=0.45)
        self.settle(ambient=lambda rt: [Travel(glow_dot(OK_C, r=0.085).set_z_index(6), edge, run_time=rt, rate_func=linear)])
        self.wipe()

    # ---- 2 · What does Rattle add? The function, a caller, the caller's proof --------- #
    def scene_contract(self):
        head = self.header("What does Rattle add?", CONTRACT_C)
        PX = -6.6  # the windows start where the title does
        panel = Listing(AT, "vec/src/lib.rt", x0=PX, top=1.55, fs=19, folded=(1, 2), fold=1.0, colors=RT_COLORS)
        stair = Stair(range(1, 7), 8, cell=0.38, gap=0.06, fs=15)
        stair.remove(stair.row_title, stair.col_title)  # the axes were named in scene 1
        LIFT = 0.55  # the stair moves up by this much when the caller comes in
        stair.shift(np.array([3.33, 1.2 - LIFT, 0]) - stair.cells[0][0].get_center())
        for c in stair.outside():
            c.set_stroke(opacity=0)
        cells = stair.cells
        edge = stair.edge(sw=4.5)
        assert panel.right_x() < stair.row_tags.get_left()[0] - 0.15

        self.voice(VO["s2a"])
        self.play(FadeIn(panel), FadeIn(stair), run_time=0.6)
        self.cue("states a contract")
        self.play(Tween(panel, fold=0.0, run_time=0.9))
        band = panel.band(1)
        self.cue("Its requires clause")
        self.play(FadeIn(band), run_time=0.35)
        self.cue("which here is that the index", ambient=lambda rt: [sweep(panel.lines[1], rt, color=CONTRACT_C, lap=1.4, peak=0.22)])
        self.play(Create(edge, rate_func=linear), run_time=0.9)  # the clause, drawn: the edge of scene 1
        self.cue("Its ensures clause", ambient=lambda rt: [glint(stair.inside(), rt, period=1.6)])
        self.play(Transform(band, panel.band(2)), run_time=0.4)
        RR, CC = 4, 4  # the last element of a list of five
        got = cells[RR][CC]  # what comes back: in ink, so that it stands clear of the clay edge beside it
        res = mono_line("result", fs=17, color=INK).next_to(got, RIGHT, buff=0.42)
        lead = Line(got.get_right() + RIGHT * 0.12, res.get_left() + LEFT * 0.08).set_stroke(INK, 2.5)
        self.cue("the element at that index", ambient=lambda rt: [sweep(panel.lines[2], rt, color=CONTRACT_C, lap=1.4, peak=0.22)])
        self.play(got.animate.set_fill(INK, 1.0), run_time=0.4)
        self.play(Create(lead), FadeIn(res, shift=LEFT * 0.06), run_time=0.4)
        self.hold(ambient=lambda rt: [sweep(panel.lines[2], rt, color=CONTRACT_C, lap=1.6, peak=0.22)])

        self.voice(VO["s2b"])
        # "With that proved": the two clauses are read once more
        self.cue("does not check", ambient=lambda rt: [sweep(VGroup(*panel.lines[1:3]), rt, color=CONTRACT_C, lap=1.4, peak=0.2)])
        # the body is all the function does when the program runs: calls go by, one after the other,
        # and none of them stops to look at its index
        runner = stair.cursor(RR, 0)
        self.play(Transform(band, panel.band(4, color=CODE_C, opacity=0.2)), FadeOut(lead), FadeOut(res),
                  got.animate.set_fill(tone(DATA_C), 1.0), FadeIn(runner, scale=1.3), run_time=0.4)
        self.hold(ambient=lambda rt: [run_along(runner, cells[RR][:stair.lengths[RR]], rt, lap=1.0)])

        # the caller
        self.voice(VO["s2c"])
        number = [str(FACTS["proof"]["line"]), "", ""]  # one line of the file, wrapped over three rows
        wide = Listing(PROOF_ROWS, "", 0, 0, fs=17, gutter=number).w  # the two windows of this part are as wide as each other
        loop = Listing(LOOP, "app/src/main.rt", x0=PX, top=2.25, fs=19, colors=RT_COLORS, w=wide)
        want = mono_line("index < length self.now", fs=18, color=CONTRACT_C).set_z_index(2)
        frame = RoundedRectangle(width=want.width + 0.5, height=0.54, corner_radius=0.12, stroke_color=CONTRACT_C,
                                 stroke_width=2.5, fill_color=mix(PANEL, CONTRACT_C, 0.14), fill_opacity=1.0)
        token = glyphs_of(loop.lines[1], "at(index)")
        gx, gy = token.get_center()[0], loop.bottom_y() - 0.5
        frame.move_to([gx, gy, 0])
        want.move_to(frame)
        clause = glyphs_of(panel.lines[1], "index < length self.now")
        self.cue("The check happens")
        self.play(FadeOut(band), FadeOut(runner), run_time=0.35)
        ghost = clause.copy()
        self.add(ghost)
        self.play(FadeOut(panel), VGroup(stair, edge).animate.shift(UP * LIFT), run_time=0.5)
        # the requirement leaves the function, in full view: it is checked where a call is made
        self.play(ReplacementTransform(ghost, want.body), FadeIn(frame), run_time=0.8)
        self.cue("This loop calls", ambient=lambda rt: [sweep(want, rt, color=CONTRACT_C, lap=1.3, peak=0.25)])
        mark = loop.under(1, "at(index)")
        drop = Line([gx, mark.get_center()[1], 0], [gx, frame.get_top()[1], 0]).set_stroke(CONTRACT_C, 2.5).set_z_index(2)
        band = loop.band(1, color=INK, opacity=0.08)
        self.play(FadeIn(loop, shift=UP * 0.1), run_time=0.5)
        self.play(Create(mark), Create(drop), FadeIn(band), run_time=0.5)
        self.cue("it only runs while", ambient=lambda rt: [sweep(loop.lines[1], rt, lap=1.3)])
        self.play(Transform(band, loop.band(0, color=INK, opacity=0.08)), run_time=0.3)
        LR = 5  # the loop walks a list of six elements
        walker = stair.cursor(LR, 0)
        self.play(FadeIn(walker, scale=1.3), run_time=0.3)
        n = stair.lengths[LR]
        per = float(np.clip(self.until("The proof of the call") / (n - 1) - 0.02, 0.22, 0.6))
        for c in range(1, n):
            self.play(walker.animate.move_to(cells[LR][c]), run_time=per * 0.55)
            self.wait(per * 0.45)
        self.cue("The proof of the call")
        proof = Listing(PROOF_ROWS, "app/proofs/Nodes.antt", x0=PX, top=gy - 0.52, fs=17, colors={"at-requires": CONTRACT_C},
                        gutter=number)
        proof.numbers[0].body.set_color(INK)  # one number, for one line: the two rows under it carry a wrap mark
        assert proof.bottom_y() > -3.2 and abs(proof.w - loop.w) < 1e-6
        self.play(FadeIn(proof, shift=UP * 0.1), run_time=0.5)
        self.play(Indicate(proof.numbers[0], color=INK, scale_factor=1.5), run_time=0.8)  # "is one line"
        # what that line uses: what len() returned, and the test of the loop
        ties = VGroup(loop.under(0, "index < self.children.len()"), proof.under(2, "known.len.ensures.value"),
                      proof.under(2, "known.loop-index-test.is"))
        self.play(LaggedStart(*[Create(t) for t in ties], lag_ratio=0.4), run_time=1.0)
        self.hold(ambient=lambda rt: [sweep(VGroup(*proof.lines), rt, color=PROOF_C, lap=1.6, peak=0.16)])

        # the checker
        self.voice(VO["s2d"])
        checker = Checker()
        checker.shift(np.array([4.6, proof.bg.get_center()[1] - 0.2, 0]) - checker.box.get_center())  # clear of the stair above it
        assert checker.box.get_top()[1] < stair.rows.get_bottom()[1] - 0.3 and checker.box.get_bottom()[1] > proof.bottom_y()
        gate = np.array([proof.bg.get_right()[0], checker.box.get_center()[1], 0])
        assert checker.box.get_left()[0] - gate[0] > 0.8
        feed = arr(gate + RIGHT * 0.06, checker.box.get_left(), color=MUTED)
        self.cue("A proof checker")
        self.play(FadeOut(band), FadeOut(ties), FadeIn(checker, shift=LEFT * 0.15), GrowArrow(feed), run_time=0.6)
        text = VGroup(*proof.lines)
        path = Line(gate + RIGHT * 0.06, checker.box.get_left())
        rt = self.span("accepts it", floor=0.8)
        self.play(sweep(text, rt, color=PROOF_C, lap=1.2, peak=0.16), stream(path, PROOF_C, n=4, run_time=rt))
        green, yes = checker.lit(OK_C), checker.mark(True)
        ok = make_tick(OK_C, sw=5, scale=0.55).next_to(frame, RIGHT, buff=0.2)
        self.play(FadeIn(green), Create(yes), Create(ok), walker.animate.set_stroke(OK_C), run_time=0.5)
        self.cue("Without a valid proof", ambient=lambda rt: [Throb(ok, rt, amp=0.2)])
        # A loop that goes one turn too far: "<" becomes "<=". This is the film's own edit of the real
        # line (the dot in the title bar is an editor's mark for a changed file), and it was not built:
        # on the last turn, what the call must prove is false, so no proof of it can exist.
        fs = loop.fs
        lt, rest = glyphs_of(loop.lines[0], "<"), glyphs_of(loop.lines[0], "self.children.len() {")
        eq = mono_line("=", fs=fs, color=OUT_C).set_z_index(2)
        eq.move_to([lt.get_center()[0] + ADV * fs, loop.lines[0].get_center()[1], 0])
        changed = Dot(radius=0.05, color=OUT_C).next_to(loop.label, RIGHT, buff=0.16)
        both = VGroup(lt.copy(), eq.copy())  # where the two characters stand once the line has made room
        self.play(rest.animate.shift(RIGHT * ADV * fs), lt.animate.set_color(OUT_C), FadeIn(eq), FadeIn(changed, scale=2.0),
                  flash(both, color=OUT_C, rt=0.8, buff=0.07), run_time=0.8)
        # the cursor takes that turn and crosses the edge; the proof goes out; the checker refuses
        bad_cell = cells[LR][n]  # the square just past the end of that list
        red, no = checker.lit(OUT_C), checker.mark(False)
        fail = make_cross(OUT_C, sw=5, scale=0.42).move_to(ok)
        gone = Wash(proof)
        self.play(walker.animate.move_to(bad_cell).set_stroke(OUT_C), bad_cell.animate.set_fill(tone(OUT_C), 1.0).set_stroke(OUT_C, 2.0, opacity=1.0),
                  FadeOut(ok), FadeOut(yes), gone.anim(1.0, 0.3, 0.4), run_time=0.4)
        self.play(FadeIn(red), Create(no), Create(fail), run_time=0.4)
        self.cue("unless proofs are switched off", ambient=lambda rt: [pulse(checker.box, OUT_C, rt)])
        # proofs off: the repository's own command for it. Nothing is checked: the checker goes out,
        # lamp and all, what the call had to prove is no longer asked, and the step past the end stays
        assert Q["unproved"].startswith("`rattle build --unproved`")
        flag = mono_line("rattle build --unproved", fs=16, color=PLAIN, t2c={"--unproved": TRUST_C}).set_z_index(2)
        cmd = RoundedRectangle(width=flag.width + 0.5, height=0.5, corner_radius=0.12, stroke_color=FAINT, stroke_width=1.5,
                               fill_color=CODE_BG, fill_opacity=1.0)
        cmd.move_to([checker.box.get_center()[0], checker.box.get_bottom()[1] - 0.5, 0])
        flag.move_to(cmd)
        cmd_shade = soft_shadow(cmd, spread=0.16, drop=0.05, radius=0.12)
        assert cmd.get_right()[0] < 6.72 and cmd.get_bottom()[1] > -3.55 and cmd.get_left()[0] > proof.right_x() + 0.2
        off = Wash(VGroup(checker, feed, frame, want.body, drop, mark))
        self.play(off.anim(1.0, 0.3, 0.7), FadeOut(red), FadeOut(no), FadeOut(green), FadeOut(fail),
                  FadeIn(VGroup(cmd_shade, cmd, flag), shift=UP * 0.08), run_time=0.7)
        # with nothing checked, the program runs: the loop goes through the list and one square past its end
        self.settle(ambient=lambda rt: [run_along(walker, [*cells[LR][:n], bad_cell], rt, lap=max(rt, 1.6), bad=n)])
        self.wipe()

    # ---- 3 · Does it hold on real software? One contract, three programs ------------- #
    def scene_zlib(self):
        head = self.header("Does it hold on real software?", CONTRACT_C)
        V, FS = Z["variants"], 18
        shown = [*COMPRESS, "    …"]  # two more clauses follow (the stream is short, and names its window), then the body
        X0 = -Listing(shown, "", 0, 0, fs=FS).w / 2
        panel = Listing(shown, "zlib/zip/src/lib.rt", x0=X0, top=2.35, fs=FS, colors=RT_COLORS)
        panel.lines[3].body.set_color(MUTED)
        band, mark = panel.band(1, 2), panel.edge_mark(1, 2)
        said_decode = panel.under(2, "twin.decode")
        said_same = panel.under(2, "≡ Some data.now")

        # what the contract says: the reference decoder gets the data back
        y = -1.45
        data, fn, out = tag("data", DATA_C), tag("compress", CODE_C), tag("out", DATA_C)
        ref, back = tag("reference decoder", CONTRACT_C), tag("data", DATA_C)
        flow = VGroup(data, fn, out, ref, back).arrange(RIGHT, buff=0.9).move_to([0, y, 0])
        links = [arr(p.get_right(), q.get_left(), color=MUTED, buff=0.08) for p, q in zip(flow[:-1], flow[1:])]
        size = line_txt("500 lines", fs=19, color=MUTED).next_to(ref, UP, buff=0.12)
        yb = y - 0.85
        same = polyline(data.get_bottom() + DOWN * 0.08, [data.get_center()[0], yb, 0], [back.get_center()[0], yb, 0],
                        back.get_bottom() + DOWN * 0.08).set_stroke(CONTRACT_C, 2.5)
        equal = plate(mono_line("≡", fs=30, color=CONTRACT_C).body, pad_x=0.3, op=1.0)  # by its ink: the sign sits on the line it interrupts
        equal.move_to([(data.get_center()[0] + back.get_center()[0]) / 2, yb, 0])
        hops = [Line(p.get_right() + RIGHT * 0.08, q.get_left() + LEFT * 0.08) for p, q in zip(flow[:-1], flow[1:])]
        stops = [(fn, CODE_C), (out, DATA_C), (ref, CONTRACT_C), (back, DATA_C)]

        def through(rt):
            """The data goes down the pipe: a packet runs along each arrow, never over a
            name, and the outline of the box it enters shows."""
            hop = 0.75 * rt / len(hops)
            run = Succession(*[Travel(glow_dot(CONTRACT_C, r=0.09).set_z_index(6), h, run_time=hop, rate_func=linear) for h in hops])
            lit = [light_up(g.box, c, (k + 1) * hop, min(0.6, rt - (k + 1) * hop), rt) for k, (g, c) in enumerate(stops)]
            return [run, *lit]

        self.voice(VO["s3a"])
        self.play(FadeIn(panel), run_time=0.6)
        self.cue("Its contract says", ambient=lambda rt: [sweep(panel.lines[0], rt, lap=1.6)])
        self.play(FadeIn(band), Create(mark), run_time=0.35)
        self.play(LaggedStart(FadeIn(data), GrowArrow(links[0]), FadeIn(fn), GrowArrow(links[1]), FadeIn(out), lag_ratio=0.3),
                  run_time=0.8)
        self.cue("a slow reference decoder")
        self.play(GrowArrow(links[2]), FadeIn(ref, shift=LEFT * 0.1), Create(said_decode), run_time=0.6)
        self.cue("about five hundred lines", ambient=lambda rt: [sweep(ref, rt, color=CONTRACT_C, lap=1.1, peak=0.3)])
        self.play(FadeIn(size, shift=DOWN * 0.06), run_time=0.4)
        self.cue("must get the original data back", ambient=lambda rt: [sweep(ref, rt, color=CONTRACT_C, lap=1.1, peak=0.3)])
        self.play(GrowArrow(links[3]), FadeIn(back, shift=LEFT * 0.1), Create(said_same), run_time=0.5)
        self.play(*through(1.5))
        self.play(Create(same), FadeIn(equal), run_time=0.6)
        # what went in and what came back show together: they are the same
        self.hold(ambient=lambda rt: [glow(data.box, DATA_C, rt=rt), glow(back.box, DATA_C, rt=rt), Throb(equal, rt, amp=0.2)])

        # the code that compress calls: three versions, timed against libdeflate
        slot = Listing([""], "", x0=X0, top=panel.bottom_y() - 0.2, fs=FS, w=panel.w)
        # the three crates that can stand behind compress are three tabs of one window: all three are
        # on screen, and the film opens them one after the other
        tabs, bodies, x = [], [], X0 + 0.86
        for v in V:
            assert v["path"] == f"rattle/examples/zlib/variants/{v['folder']}/src/lib.rt"
            t = put(mono_line(f"zlib/variants/{v['folder']}", fs=14, color=MUTED), x, slot.top_y - slot.BAR_H / 2)
            x = t.get_right()[0] + 0.6
            tabs.append(t)
            text = v["lines"][4].lstrip()
            m = put(mono_line(text, fs=FS, color=PLAIN), X0 + slot.PAD_X, slot.y_of(0)).set_z_index(2)
            m.text = text
            bodies.append(m)
        assert tabs[-1].get_right()[0] < X0 + panel.w - 0.3

        def tab_line(k):
            """The mark under the open tab."""
            yb = slot.top_y - slot.BAR_H
            return Line([tabs[k].get_left()[0] - 0.08, yb, 0], [tabs[k].get_right()[0] + 0.08, yb, 0]).set_stroke(CODE_C, 4).set_z_index(2)

        open_tab = tab_line(0)
        bars = SpeedBars(("decompress", "compress, level 6"), x0=-2.2, y0=slot.bottom_y() - 0.95, unit=3.3,
                         top=(X0 + panel.w + 2.2) / 3.3, bar_h=0.4, step=0.58)  # the tracks end where the windows do
        base_lab = line_txt("libdeflate", fs=20, color=INK).move_to([bars.base.get_center()[0], bars.ys[0] + 0.62, 0])
        assert bars.ticks.get_bottom()[1] > -3.6 and base_lab.get_top()[1] < slot.bottom_y() - 0.1

        self.voice(VO["s3b"])
        self.cue("Three versions")
        gone = [data, fn, out, ref, back, *links, size, same, equal, said_decode, said_same]
        self.play(*[FadeOut(m) for m in gone], run_time=0.4)
        self.play(FadeIn(slot), run_time=0.4)
        self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.06) for t in tabs], lag_ratio=0.6), run_time=1.1)  # one, two, three
        # "and its counterpart for decompression": the two things that are measured, decompression first
        self.cue("and its counterpart", ambient=lambda rt: [sweep(VGroup(*panel.lines[1:3]), rt, color=CONTRACT_C, lap=1.6, peak=0.2)])
        self.play(FadeIn(bars), FadeIn(base_lab), run_time=0.5)
        self.play(sweep(bars.names[0], 0.8, color=CONTRACT_C, lap=0.8, peak=0.3, z=-1))  # a passing tint, not a move: the chart is one live object
        self.cue("The first translates", ambient=lambda rt: [sweep(VGroup(*panel.lines[1:3]), rt, color=CONTRACT_C, lap=1.6, peak=0.2)])
        self.play(FadeIn(bodies[0], shift=LEFT * 0.25), tabs[0].body.animate.set_color(INK), Create(open_tab), run_time=0.6)
        self.cue("It decompresses more slowly", ambient=lambda rt: [sweep(bodies[0], rt, lap=1.2)])
        self.play(Tween(bars, a=DEC[0], run_time=0.9))
        va, vb = bars.value(0, DEC[0]), bars.value(1, C6[0])
        self.play(FadeIn(va, shift=RIGHT * 0.08), run_time=0.3)
        self.cue("the fastest unverified", ambient=lambda rt: [sweep(bars.bars[0], rt, lap=1.2, peak=0.3)])
        self.play(Indicate(base_lab, color=INK, scale_factor=1.25), run_time=0.8)
        self.cue("compresses about as fast", ambient=lambda rt: [sweep(bars.bars[0], rt, lap=1.2, peak=0.3)])
        self.play(Tween(bars, b=C6[0], run_time=0.9))
        self.play(FadeIn(vb, shift=RIGHT * 0.08), run_time=0.3)
        self.hold(ambient=lambda rt: [sweep(bars.bars[1], rt, lap=1.2, peak=0.3)])

        def swap(k):
            """Version ``k`` takes the place of the one before: its tab opens, its code and its speeds come."""
            nonlocal va, vb
            self.play(FadeOut(bodies[k - 1], shift=LEFT * 0.25), FadeOut(va), FadeOut(vb), run_time=0.3)
            self.play(FadeIn(bodies[k], shift=LEFT * 0.25, run_time=0.4), tabs[k - 1].body.animate(run_time=0.4).set_color(MUTED),
                      tabs[k].body.animate(run_time=0.4).set_color(INK), Transform(open_tab, tab_line(k), run_time=0.4),
                      Tween(bars, a=DEC[k], b=C6[k], run_time=0.8))
            va, vb = bars.value(0, DEC[k]), bars.value(1, C6[k])
            self.play(FadeIn(va, shift=RIGHT * 0.08), FadeIn(vb, shift=RIGHT * 0.08), run_time=0.3)

        self.voice(VO["s3c"])
        self.cue("The second")
        swap(1)
        self.cue("The third", ambient=lambda rt: [sweep(bodies[1], rt, lap=1.2)])
        swap(2)
        self.cue("the assembly is proved too", ambient=lambda rt: [sweep(bodies[2], rt, lap=1.2)])
        asm = glyphs_of(bodies[2], "Kernels::Avx512")
        asm_mark = underline(asm, OK_C).set_z_index(2)
        tick = make_tick(OK_C, sw=6, scale=0.6).move_to([X0 + panel.w - 0.55, slot.y_of(0), 0]).set_z_index(2)
        assert tick.get_left()[0] > bodies[2].get_right()[0] + 0.15
        self.play(Create(asm_mark), Create(tick), run_time=0.6)
        self.hold(ambient=lambda rt: [sweep(asm, rt, color=OK_C, lap=1.2, peak=0.3)])

        self.voice(VO["s3d"])
        # the benchmark: both bars are read, each by a darker band of its own
        self.cue("decompresses whole files", ambient=lambda rt: [sweep(b, rt, lap=1.5, peak=0.3) for b in bars.bars])
        self.play(Indicate(va, color=PANEL, scale_factor=1.3), run_time=0.8)
        self.cue("it compresses them about twice", ambient=lambda rt: [sweep(bars.bars[0], rt, lap=1.2, peak=0.3)])
        self.play(Indicate(vb, color=PANEL, scale_factor=1.3), run_time=0.8)
        self.cue("The contract never changed", ambient=lambda rt: [sweep(bars.bars[1], rt, lap=1.2, peak=0.3)])
        self.play(band.animate(rate_func=there_and_back).set_fill(mix(CODE_BG, CONTRACT_C, 0.45)), run_time=1.1)
        self.settle(ambient=lambda rt: [sweep(VGroup(*panel.lines[1:3]), rt, color=CONTRACT_C, lap=1.8, peak=0.2)])
        self.wipe()

    # ---- 4 · What does that change? Who reads what, and who writes it ---------------- #
    def scene_changes(self):
        head = self.header("What does that change?", CONTRACT_C)
        N, COLS = -(-Z_ALL // 100), 25
        n_read, n_code = round(READ / 100), round(Z_CODE / 100)
        assert (N, n_read, n_code) == (275, 6, 75) and n_code % COLS == 0  # the proofs start on a row of their own
        waffle = Waffle(N, COLS, cell=0.275, gap=0.06)
        waffle.shift(np.array([-6.45, 2.1, 0]) - waffle[0].get_center())
        unit = VGroup(Square(side_length=0.2, stroke_width=0, fill_color=MUTED, fill_opacity=1.0),
                      line_txt("= 100 lines", fs=19, color=MUTED)).arrange(RIGHT, buff=0.16)
        unit.move_to([6.62, 3.3, 0], aligned_edge=RIGHT)
        floor, mid = waffle.get_bottom()[1], waffle.get_center()[0]
        assert waffle.get_right()[0] < 2.0 and floor > -1.45

        # who reads what, on the right: a person, and a machine
        X = 2.55
        reader = person(CONTRACT_C, s=1.25).move_to([X + 0.3, 1.72, 0])
        n1 = put(line_txt(f"{READ:,}", fs=48, color=CONTRACT_C, weight="BOLD"), X + 0.85, 1.72)
        u1 = line_txt("lines", fs=22, color=MUTED).next_to(n1, RIGHT, buff=0.22)
        lamp = Circle(radius=0.2, stroke_width=0, fill_color=OK_C, fill_opacity=1.0).move_to([X + 0.3, 0.38, 0])
        lamp_tick = make_tick(MARK_C, sw=5, scale=0.55).move_to(lamp).set_z_index(2)  # over the lamp, whatever is redrawn
        n2 = put(line_txt(f"{Z_ALL - READ:,}", fs=48, color=INK, weight="BOLD"), X + 0.85, 0.38)
        u2 = line_txt("lines", fs=22, color=MUTED).next_to(n2, RIGHT, buff=0.22)
        align_baselines(n1, u1)
        align_baselines(n2, u2)

        num_right = X + 0.85 + 0.36 + line_txt(f"{Z_PROOF:,}", fs=19).width  # the two numbers end in one column

        def key(color, number, word, y):
            sq = put(Square(side_length=0.2, stroke_width=0, fill_color=color, fill_opacity=1.0), X + 0.85, y)
            num = line_txt(number, fs=19, color=MUTED).move_to([num_right, y, 0], aligned_edge=RIGHT)
            return VGroup(sq, num, put(line_txt(word, fs=19, color=MUTED), num_right + 0.2, y))

        k_code = key(CODE_C, f"{Z_CODE - READ:,}", "code", -0.38)
        k_proof = key(PROOF_C, f"{Z_PROOF:,}", "specs, proofs", -0.78)
        assert max(m.get_right()[0] for m in (u1, u2, k_proof)) < 6.72

        # who writes: a person, an AI model, and someone hostile, under the squares they write into
        ay = floor - 1.35
        writer, model, foe = person(INK, s=1.25), spark(INK, s=1.15), fiend(OUT_C, s=1.25)
        paths = {}
        for m, col in ((writer, 4), (model, 12), (foe, 20)):  # each under the middle of a column of the block
            x = waffle[col].get_center()[0]
            m.move_to([x, ay, 0])
            m.shift(RIGHT * (x - m[0].get_center()[0]))  # by its main shape (the large star of the spark), not by its box
            paths[m] = Line([x, m.get_top()[1] + 0.12, 0], [x, floor - 0.08, 0])
        rails = {m: paths[m].copy().set_stroke(mix(BG, MUTED, 0.45), 2.5) for m in paths}
        QUIET = mix(BG, INK, 0.42)  # an author who has stepped back: a flat tone, not a film over the page

        def writes(m, color, rt):
            """``m`` writes: packets run up into the squares, for ``rt`` seconds."""
            return stream(paths[m], color, n=max(3, round(rt / 0.4)), run_time=rt, r=0.065)

        def reading(rt):
            """The checked squares are being read: what a wait looks like in this scene."""
            return [waffle.scan(n_read, N, rt)]

        self.voice(VO["s4a"])
        rows = [VGroup(*waffle.submobjects[r * COLS:(r + 1) * COLS]) for r in range(N // COLS)]
        self.play(LaggedStart(*[FadeIn(r, shift=DOWN * 0.12) for r in rows], lag_ratio=0.12),
                  run_time=self.span("To trust it", floor=1.4, cap=2.6))
        self.remove(*rows)
        self.add(waffle)
        self.play(FadeIn(unit, shift=DOWN * 0.06), run_time=0.4)
        self.cue("a person needs to read", ambient=lambda rt: [waffle.scan(0, N, rt, k=0.3)])
        self.play(FadeIn(reader, scale=1.3), run_time=0.4)
        # what that person reads, as it is named: the file that states the contract (90 lines, one square),
        # then the reference decoder (555 lines, the next five)
        n_contract = round(Z["read"]["zip/src/lib.rt"] / 100)
        assert n_contract == 1 and n_read - n_contract == 5
        self.cue("the contract", ambient=lambda rt: [Throb(reader, rt, amp=0.1)])
        self.play(waffle.paint(0, n_contract, CONTRACT_C, 0.3))
        self.cue("the reference decoder", ambient=lambda rt: [Throb(reader, rt, amp=0.1)])
        self.play(waffle.paint(n_contract, n_read, CONTRACT_C, float(np.clip(self.until("about six hundred and fifty") - 0.5, 0.6, 1.6))))
        self.cue("about six hundred and fifty", ambient=lambda rt: [waffle.scan(0, n_read, rt, period=1.2, reach=2.0)])
        self.play(FadeIn(n1, shift=UP * 0.1), FadeIn(u1), run_time=0.5)
        self.hold(ambient=lambda rt: [waffle.scan(0, n_read, rt, period=1.2, reach=2.0)])

        self.voice(VO["s4b"])
        self.cue("The other")
        rt = self.span("and a machine", floor=1.8)
        self.play(Succession(waffle.paint(n_read, n_code, CODE_C, rt * 0.3), waffle.paint(n_code, N, PROOF_C, rt * 0.7)),
                  FadeIn(n2, shift=UP * 0.1, run_time=0.6), FadeIn(u2, run_time=0.6),
                  Succession(Wait(rt * 0.25), FadeIn(k_code, run_time=0.4), Wait(rt * 0.3), FadeIn(k_proof, run_time=0.4)))
        self.play(FadeIn(lamp, scale=1.6), Create(lamp_tick), run_time=0.5)
        self.hold(ambient=reading)

        # who wrote them
        self.voice(VO["s4c"])
        self.cue("who wrote them", ambient=reading)
        self.play(FadeIn(writer, shift=UP * 0.1), Create(rails[writer]), run_time=0.5)
        self.cue("you can trust a program", ambient=lambda rt: [writes(writer, INK, rt)])
        self.play(VGroup(lamp, lamp_tick).animate(rate_func=there_and_back).scale(1.4), run_time=0.8)  # the tick keeps its colour
        self.cue("even if their author", ambient=lambda rt: [writes(writer, INK, rt)])
        rt = self.span("That author can be", floor=1.2)
        self.play(wobble(writer, rt), writes(writer, INK, rt))  # careless, and still the lamp is green
        self.cue("That author can be")
        self.play(FadeIn(model, scale=1.4), Create(rails[model]), writer.animate.set_color(QUIET), run_time=0.5)
        self.cue("The same page adds", ambient=lambda rt: [writes(model, INK, rt)])
        # a hostile author is outside the promise: the lamp no longer says anything
        doubt = Circle(radius=0.2, stroke_color=TRUST_C, stroke_width=3.5, fill_color=BG, fill_opacity=1.0).move_to(lamp)
        doubt.set_z_index(3)  # it covers the lamp and its tick
        ask = line_txt("?", fs=24, color=TRUST_C, weight="BOLD").move_to(doubt).set_z_index(4)
        self.play(FadeIn(foe, shift=UP * 0.1), Create(rails[foe]), model.animate.set_color(QUIET), run_time=0.5)
        rt = max(0.8, self.time_left() - 0.6)
        self.play(writes(foe, OUT_C, rt), Succession(Wait(min(0.9, rt * 0.4)), FadeIn(doubt, run_time=0.3), FadeIn(ask, run_time=0.3)))
        self.hold(ambient=lambda rt: [writes(foe, OUT_C, rt)])

        # the cost
        self.voice(VO["s4d"])
        self.cue("The cost is")
        authors = [writer, model, foe, *rails.values(), doubt, ask]
        self.play(*[FadeOut(m) for m in authors], Indicate(k_proof, color=PROOF_C, scale_factor=1.08), run_time=0.6)
        self.cue("In 2009", ambient=lambda rt: [waffle.scan(n_code, N, rt, period=2.2)])
        stats = VGroup()
        for big, small in ((f"{SEL4['c']:,}", "lines of C"), (f"{SEL4['proof']:,}", "lines of proof"),
                           (str(SEL4["py"]), "person-years")):
            stats.add(VGroup(line_txt(big, fs=34, color=INK, weight="BOLD"), line_txt(small, fs=19, color=MUTED))
                      .arrange(DOWN, buff=0.02))
        stats.arrange(RIGHT, buff=0.8)
        was = VGroup(line_txt("seL4", fs=34, color=PROOF_C, weight="BOLD"), line_txt("2009", fs=19, color=MUTED)).arrange(DOWN, buff=0.02)
        sel4 = VGroup(was, stats).arrange(RIGHT, buff=1.0).move_to([mid, ay, 0])
        assert sel4.get_top()[1] < floor - 0.25 and sel4.get_bottom()[1] > -3.6
        assert sel4.get_left()[0] > waffle.get_left()[0] and sel4.get_right()[0] < waffle.get_right()[0]
        self.play(FadeIn(was, shift=UP * 0.08), run_time=0.4)
        # what was proved, then what it took, on its words
        self.play(LaggedStart(*[FadeIn(st, shift=UP * 0.08) for st in stats[:2]], lag_ratio=0.5), run_time=1.0)
        self.cue("took about twenty", ambient=lambda rt: throbs([stats[0][0], stats[1][0]], rt, amp=0.07))
        self.play(FadeIn(stats[2], shift=UP * 0.08), run_time=0.4)
        self.cue("Rattle's design is meant", ambient=lambda rt: [Throb(stats[2][0], rt, amp=0.12)])
        # the proofs, written by a model
        scribe = spark(INK, s=1.15).move_to([mid, ay, 0])
        scribe.shift(RIGHT * (mid - scribe[0].get_center()[0]))  # its large star under its rail
        feed = Line([mid, scribe.get_top()[1] + 0.12, 0], [mid, floor - 0.08, 0])
        rail = feed.copy().set_stroke(mix(BG, MUTED, 0.45), 2.5)
        self.play(FadeOut(sel4), run_time=0.3)
        self.play(FadeIn(scribe, scale=1.4), Create(rail), run_time=0.5)
        self.hold(ambient=lambda rt: [stream(feed, PROOF_C, n=max(3, round(rt / 0.4)), run_time=rt, r=0.065)])

        # what stays with people
        self.voice(VO["s4e"])
        self.cue("What stays with people")
        rest = Wash(VGroup(n2, u2, k_code, k_proof, lamp, scribe, rail))  # the tick stays, pale on a pale lamp
        self.play(waffle.dull(n_read, N, 0.3, 0.8), rest.anim(1.0, 0.3, 0.8))
        self.settle(ambient=lambda rt: [waffle.scan(0, n_read, rt, period=1.2, reach=2.0)])
        self.wipe()

    # ---- 5 · What is still trusted? The chain, and its unproved links ------------------ #
    def scene_trusted(self):
        head = self.header("What is still trusted?", CONTRACT_C)
        X0, W, H = -6.6, 7.4, 0.66
        # five cards, top to bottom. The machine code stands directly on the model that runs it:
        # that pair is what the theorem speaks of, and it is not a step that could be proved or trusted.
        ys = [1.85, 0.65, -0.55, -0.55 - H - 0.08, -0.55 - H - 0.08 - 1.2]
        names = ["Rattle source", "Intermediate code", "Machine code", "Model of the processor", "Real processor"]
        slabs = []
        for k, (name, y) in enumerate(zip(names, ys)):
            box = RoundedRectangle(width=W, height=H, corner_radius=0.12, stroke_color=FAINT, stroke_width=1.5,
                                   fill_color=PANEL, fill_opacity=1.0).move_to([X0 + W / 2, y, 0])
            title = put(line_txt(name, fs=21, color=INK if k < 4 else MUTED, weight="BOLD"), X0 + 0.25, y).set_z_index(9)
            if k == 4:  # outside every proof: the machine itself, drawn on the page with no card
                box = DashedVMobject(box.copy().set_fill(opacity=0), num_dashes=70).set_stroke(MUTED, 2)
                g = VGroup(box, title)
            else:
                g = VGroup(soft_shadow(box, spread=0.14, drop=0.05, radius=0.12), box, title)
            g.box, g.title = box, title
            slabs.append(g)
        right = X0 + W - 0.25

        def aside(mob, y):
            return mob.move_to([right, y, 0], aligned_edge=RIGHT)

        def status(word, color, y, tick=False):
            """One word at the right end of a row: proved (a tick, green), trusted or tested (clay)."""
            t = line_txt(word, fs=19, color=color, weight="BOLD")
            g = VGroup(make_tick(color, sw=5, scale=0.5), t).arrange(RIGHT, buff=0.14) if tick else VGroup(t)
            return aside(g, y).set_z_index(9)  # a tint that passes over its card stays behind its letters

        # the contract of main, in the program of scene 2: the same clay "ensures" as in scenes 2 and 3
        clause = aside(mono_line(MAIN_CLAUSE, fs=17, color=CONTRACT_C), ys[0]).set_z_index(9)
        proved_here = status("proved", OK_C, ys[1], tick=True)  # the contract, on the intermediate code
        elf = aside(mono_line("7f 45 4c 46 02 01 01 …", fs=15, color=MUTED), ys[2]).set_z_index(9)  # how any 64-bit Linux executable begins
        assert clause.get_left()[0] > slabs[0].title.get_right()[0] + 0.2

        JX = X0 + 0.62
        # the three steps between the cards (the repository writes "frontend" and "backend" side by side)
        steps = {0: ("frontend", "trusted", TRUST_C, False), 1: ("backend", "proved", OK_C, True), 3: ("", "tested", TRUST_C, False)}
        assert "the frontend's compilation of Rattle source to MIR is trusted" in Q["frontend"]
        joints = {}
        for k, (step, word, color, tick) in steps.items():
            top, bot = ys[k] - H / 2, ys[k + 1] + H / 2
            line = Line([JX, top, 0], [JX, bot, 0]).set_stroke(color, 4)
            if color == TRUST_C:
                line = DashedVMobject(line, num_dashes=5).set_stroke(color, 4)
            lab = put(line_txt(step or " ", fs=18, color=MUTED), JX + 0.3, (top + bot) / 2).set_z_index(9)
            stat = status(word, color, (top + bot) / 2, tick=tick)
            g = VGroup(line, lab, stat)
            g.line, g.lab, g.stat = line, lab, stat
            joints[k] = g
        rail = [Line([JX, ys[k] - H / 2, 0], [JX, ys[k + 1] + H / 2, 0]) for k in range(2)]
        down = VMobject().set_points_as_corners([q for r in rail for q in (r.get_start(), r.get_end())])

        def token():
            return glow_dot(CONTRACT_C, r=0.1).set_z_index(10)

        # what the theorem covers: a bracket beside those cards, and a tick (the contract runs down them, again and again)
        BX = X0 + W + 0.28
        span_top, span_bot = ys[1] + H / 2, ys[3] - H / 2
        brace = VMobject().set_points_as_corners([[BX - 0.13, span_top, 0], [BX, span_top, 0], [BX, span_bot, 0], [BX - 0.13, span_bot, 0]])
        brace.set_stroke(OK_C, 3)
        claim = make_tick(OK_C, sw=6, scale=0.75).move_to([BX + 0.5, (span_top + span_bot) / 2, 0])

        def run_down(rt):
            """The contract goes down the chain, again and again: what a wait looks like here."""
            n = max(1, round(rt / 1.5))
            return [Succession(*[Travel(token(), down, run_time=rt / n, rate_func=linear) for _ in range(n)])]

        def runs(rt):
            """The bytes are run, again and again: "every run of those bytes"."""
            return [sweep(elf, rt, color=CONTRACT_C, width=0.35, lap=1.0, peak=0.4)]

        link = Line([JX, ys[3] - H / 2, 0], [JX, ys[4] + H / 2, 0])

        def tests(rt):
            """The model is compared with real hardware, test after test (it is fuzzed against it)."""
            return [stream(link, TRUST_C, n=max(2, round(rt / 0.5)), run_time=rt, r=0.05)]

        self.voice(VO["s5a"])
        self.play(FadeIn(slabs[0], shift=DOWN * 0.1), FadeIn(clause), run_time=0.6)
        self.cue("one level below", ambient=lambda rt: [sweep(clause, rt, color=CONTRACT_C, lap=1.4, peak=0.22)])
        grey = joints[0].line.copy().set_stroke(MUTED, 4)
        self.play(Create(grey), FadeIn(joints[0].lab), FadeIn(slabs[1], shift=DOWN * 0.1), run_time=0.7)
        self.play(Travel(token(), rail[0], run_time=0.6), Succession(Wait(0.4), FadeIn(proved_here, shift=LEFT * 0.1, run_time=0.4)))
        self.cue("The source code of the compiler's backend", ambient=lambda rt: [sweep(proved_here, rt, color=OK_C, lap=1.2, peak=0.25)])
        self.play(Create(joints[1].line), FadeIn(joints[1].lab), run_time=0.5)
        self.cue("is proved to keep", ambient=lambda rt: [Throb(joints[1].lab, rt, amp=0.08)])
        self.play(FadeIn(joints[1].stat, shift=LEFT * 0.1, run_time=0.4), Travel(token(), rail[1], run_time=0.7))
        self.cue("down to the bytes", ambient=lambda rt: [Throb(joints[1].stat, rt, amp=0.08)])
        self.play(FadeIn(slabs[2], shift=DOWN * 0.1), FadeIn(elf), run_time=0.5)
        self.cue("So the guarantee", ambient=lambda rt: [sweep(elf, rt, color=INK, width=0.4, lap=1.2)])
        self.play(FadeIn(slabs[3], shift=UP * 0.1), run_time=0.6)  # the model comes in under the bytes it runs
        self.play(Create(brace), run_time=0.7)
        self.play(Create(claim), run_time=0.5)
        self.hold(ambient=runs)

        # what is trusted
        RX = 1.5
        self.voice(VO["s5b"])
        self.play(FadeOut(brace), FadeOut(claim), run_time=0.4)
        self.cue("A person must read", ambient=run_down)
        ring = slabs[0].box.copy().set_fill(opacity=0).set_stroke(TRUST_C, 3).set_z_index(1)
        reader = person(CONTRACT_C, s=1.2).move_to([RX + 0.3, ys[0], 0])  # the reader of scene 4, in the clay of the contract
        tie = Line(slabs[0].box.get_right(), reader.get_left() + LEFT * 0.12).set_stroke(TRUST_C, 2.5)
        self.play(FadeIn(ring), Create(tie), FadeIn(reader, scale=1.3), run_time=0.6)
        self.cue("a contract can say less", ambient=lambda rt: [sweep(clause, rt, color=TRUST_C, lap=1.4, peak=0.22)])
        ask = line_txt("?", fs=30, color=TRUST_C, weight="BOLD").next_to(reader, RIGHT, buff=0.22)
        self.play(FadeIn(ask, scale=1.5), run_time=0.4)
        self.cue("The compiler's first stage", ambient=lambda rt: [Throb(ask, rt, amp=0.2),
                                                                  sweep(clause, rt, color=TRUST_C, lap=1.4, peak=0.22)])
        self.play(FadeOut(grey), FadeIn(joints[0].line), FadeIn(joints[0].stat, shift=LEFT * 0.1), run_time=0.5)
        self.cue("it has known bugs", ambient=lambda rt: [Throb(joints[0].stat, rt, amp=0.08)])
        bugs = VGroup(bug(TRUST_C, 0.95), bug(TRUST_C, 0.95)).arrange(RIGHT, buff=0.2).next_to(joints[0].stat, LEFT, buff=0.3)
        self.play(LaggedStart(*[FadeIn(b, scale=1.8) for b in bugs], lag_ratio=0.4), run_time=0.6)
        self.cue("The proof checker is trusted", ambient=lambda rt: [wobble(b, rt, angle=0.4) for b in bugs])
        checker = Checker(w=2.15, h=0.95)
        checker.remove(checker.lamp)  # no verdict is given here: the question is who checks the checker
        checker.shift(np.array([RX + 2.1, (ys[1] + ys[2]) / 2 - 0.25, 0]) - checker.box.get_center())
        halo = checker.box.copy().set_fill(opacity=0).set_stroke(TRUST_C, 3)
        port = checker.box.get_left() + LEFT * 0.1  # the wires leave the rows and reach the box with the same small gap
        ends = [np.array([X0 + W + 0.1, y, 0]) for y in (ys[1], joints[1].stat.get_center()[1])]
        wires = VGroup(*[Line(e, port).set_stroke(MUTED, 2) for e in ends])
        trusted = line_txt("trusted", fs=19, color=TRUST_C, weight="BOLD").next_to(checker.box, UP, buff=0.14).align_to(checker.box, LEFT)
        self.play(FadeIn(checker, shift=LEFT * 0.12), Create(wires), run_time=0.6)
        self.play(FadeIn(halo), FadeIn(trusted, shift=DOWN * 0.06), run_time=0.4)
        feeds = [Line(e, port) for e in ends]

        def fed(rt):
            """Both proofs go to the checker, again and again."""
            return [stream(f, OK_C, n=max(2, round(rt / 0.6)), run_time=rt, r=0.05) for f in feeds]

        self.cue("AI agents wrote", ambient=fed)
        # who wrote the checker, and who has read it
        mx = checker.box.get_left()[0] + 0.5
        model = spark(INK, s=1.1).move_to([mx, checker.box.get_bottom()[1] - 0.75, 0])
        model.shift(RIGHT * (mx - model[0].get_center()[0]))  # its large star under its rail
        pen = Line([mx, model.get_top()[1] + 0.1, 0], [mx, checker.box.get_bottom()[1] - 0.06, 0])
        pen_rail = pen.copy().set_stroke(mix(BG, MUTED, 0.45), 2.5)

        def written(rt):
            """The model writes the checker: packets go up into it."""
            return [stream(pen, INK, n=max(2, round(rt / 0.45)), run_time=rt, r=0.06)]

        self.play(FadeIn(model, scale=1.4), Create(pen_rail), run_time=0.5)
        self.cue("no person has read", ambient=written)
        nobody = person(mix(BG, MUTED, 0.75), s=1.2).move_to([checker.box.get_right()[0] - 0.5, model[0].get_center()[1], 0])
        slash = Line(nobody.get_corner(UL) + UL * 0.1, nobody.get_corner(DR) + DR * 0.1).set_stroke(TRUST_C, 4)
        self.play(FadeIn(nobody, scale=1.3), run_time=0.35)
        self.play(Create(slash), run_time=0.35)
        self.hold(ambient=written)

        self.voice(VO["s5c"])
        self.cue("The match between")
        self.play(FadeIn(slabs[4], shift=DOWN * 0.1), FadeIn(joints[3].line), run_time=0.6)
        assert "fuzz testing on real hardware" in Q["hardware"]
        self.cue("tested but not proved", ambient=tests)
        self.play(FadeIn(joints[3].stat, shift=LEFT * 0.1), run_time=0.4)
        self.cue("a research preview", ambient=lambda rt: [*tests(rt), Throb(joints[3].stat, rt, amp=0.08)])
        # the name the repository gives the whole project: beside the title, not beside one row
        badge = pill("research preview", TRUST_C, fs=22).move_to([6.62, 3.3, 0], aligned_edge=RIGHT)
        assert Q["preview"].startswith("Research preview.")
        self.play(FadeIn(badge, shift=DOWN * 0.08), run_time=0.5)
        self.cue("with known holes", ambient=lambda rt: [Throb(badge, rt, amp=0.06)])
        # "AnTT and Rattle both have known holes": one on the checker (its overview lists them), one on the
        # card that holds the contract (Rattle's own list is of cases where a contract that builds can be
        # false). That one sits on the top edge, between the card's name and its clause, clear of both.
        assert Q["holes"].startswith("AnTT and Rattle both have known holes")
        gap_x = (slabs[0].title.get_right()[0] + clause.get_left()[0]) / 2
        spots = [checker.box.get_corner(UR) + LEFT * 0.35, np.array([gap_x, slabs[0].box.get_top()[1], 0])]
        holes = VGroup(*[Circle(radius=0.13, stroke_color=TRUST_C, stroke_width=3.5, fill_color=BG, fill_opacity=1.0).move_to(q)
                         for q in spots]).set_z_index(7)
        self.play(LaggedStart(*[FadeIn(h, scale=2.2) for h in holes], lag_ratio=0.35), run_time=0.8)
        self.cue("not to use it in production", ambient=lambda rt: throbs(list(holes), rt, amp=0.2))
        self.play(Indicate(badge, color=TRUST_C, scale_factor=1.15), run_time=0.9)
        self.hold(ambient=lambda rt: throbs(list(holes), rt, amp=0.2))

        # the conclusion, on the picture: what a machine checks, then what a person reads
        self.voice(VO["s5d"])
        self.play(*fed(self.span("A person still", floor=1.2)))
        self.cue("A person still")
        self.play(reader.animate(rate_func=there_and_back).scale(1.3), run_time=0.8)
        self.settle(ambient=lambda rt: [sweep(clause, rt, color=CONTRACT_C, lap=1.3, peak=0.22)])
        self.wipe()


# ---- renderable scenes --------------------------------------------------------- #
class _Scene(_Common, ExplainerScene):
    pass


class Intro(_Scene):
    def construct(self):
        self.play_intro()


class Gap(_Scene):
    def construct(self):
        self.scene_gap()


class Contract(_Scene):
    def construct(self):
        self.scene_contract()


class Zlib(_Scene):
    def construct(self):
        self.scene_zlib()


class Changes(_Scene):
    def construct(self):
        self.scene_changes()


class Trusted(_Scene):
    def construct(self):
        self.scene_trusted()


class Outro(_Scene):
    def construct(self):
        self.play_outro()


class RattleFilm(_Scene):
    def construct(self):
        self.play_all()
