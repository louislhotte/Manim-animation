"""Everyone Is Using RAG Wrong (And It's Costing Them 10x).

Structure first, top k second, agents only when the first two fail: what retrieval for a
language model costs, measured on 800 real questions about research papers.

A narrated film in the house look: a view is its title (a question) and its picture, on one
flat warm page. Numbers, names, the question being asked and the paper's own headings are
picture; sentences are not. No caption, no source line, no subtitle: the voice carries the
explanation, the README carries the sources.

STORYBOARD (narrated: the voice sets the length of every beat)

    view (its title)                  hero visual (fills the frame)                 what moves
    Who wins on recall?               the paper as a page, and a leaderboard of     the page goes into the prompt whole; recall bars grow, the whole
                                      recall with a second column, tokens           paper on top; the token bars grow, thirteen copies of the top 3 fit
                                                                                    in the whole paper's bar, the evidence is a clay sliver of it
    What does an agent pay?           the agent's graph (rewrite, five searches,    the graph lights hop by hop; each model call adds its tokens to the
                                      rerank, answer) over two rows of model        agent's row (6.2x, then 10.4x with the retry, next to the whole
                                      calls: one search, the agent                  paper's mark); the fan collapses to one search, evidence second
    What does the paper already       the paper's skeleton: headings, and their     the page opens into the skeleton; the filter picks Methodology, the
    give you?                         paragraphs as tiles; three prompt slots;      evidence is under Corpora; every tile takes its heading, the top 3
                                      recall bars; 800 questions as squares         fly into the slots (evidence second); 358 squares of 800 turn blue
    What does recall cost?            recall against tokens: the four ranks of     the leaderboard drops onto the recall axis, the token axis spreads
                                      the leaderboard, the curves of four           it; the curves are traced; the agent's cost is a plum line, nineteen
                                      retrievers, the agent's line                 paragraphs meet it at ninety percent; the curve of spread questions
    When does an agent earn it?       two papers side by side: evidence in one     the top 5 ring their tiles; one paper is done, in the other the
                                      section, evidence in two                      agent's hop goes from what was found to what was missed
    Which comes first?                the three steps in a row: the skeleton, the  each lights on its word; the agent is on a branch that only opens
                                      three slots, the agent                       on a miss

Persistent motif: the paper (1806.04511) and its question "what dataset was used for training?",
the evidence always clay; what goes into the prompt always blue; the agent always plum.
Real data: ``facts.json``, written by ``bake.py`` from QASPER v0.3 (dev split), with the
BAAI/bge-small-en-v1.5 embedder run locally (``embed.py``) and the o200k tokenizer. Every
number on screen or in the voice is read from it and asserted below. No agent was run: its cost
is counted from the pipeline the script describes (bake.py, ``SUB, PER, FINAL``).

    ./render.sh cheat --quick --check       # one scene, 480p, edge scan + contact sheet
    ./render.sh full -q h                   # the film (1080p60)
Pacing knobs: RG_QUICK, RG_DELAY, RG_READ; RG_VOICE=0 ignores the recorded voice.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

os.environ.setdefault("MX_THEME", "warm")  # the house page: before manimx is imported (render.sh exports it too)

import numpy as np  # noqa: E402
from manimx import *  # noqa: E402, F403

from kit import *  # noqa: E402, F403  (after manimx: the film's own pieces)

HERE = Path(__file__).resolve().parent
VOICE = load_voice(HERE / "narration" / "voice.json", "RG")
FACTS = json.loads((HERE / "facts.json").read_text())

# ---- the numbers (all from facts.json; every one that is said is asserted) ------------ #
F = FACTS
CURVE = {m: {c["k"]: (c["tokens"], c["recall"]) for c in F["curves"][m]} for m in F["curves"]}
H = CURVE["headings"]  # embeddings, each chunk with its heading path: the film's baseline
DOC = F["doc_tokens"]
N_Q = F["source"]["questions_kept"]
assert N_Q == 800 and F["source"]["papers_with_questions"] == 272
assert round(DOC) == 4790 and 4750 <= DOC <= 4850  # "about forty eight hundred tokens"
assert round(H[3][0]) == 360 and abs(H[3][1] - 0.5057) < 1e-4  # "three hundred and sixty", "half"
assert 0.49 < H[3][1] < 0.52  # "the best three paragraphs find half"
RATIO_DOC = DOC / H[3][0]
assert 13 <= RATIO_DOC < 13.5  # "thirteen times more"
assert 0.04 <= F["evidence_share"] < 0.045  # "about four percent of what the model reads"
A = F["agent"]
assert (A["sub"], A["per"], A["final"]) == (5, 3, 3)  # "five sub-searches", "three paragraphs", "fifteen", "its three"
assert 6.0 <= A["ratio"] < 6.5 and 10.0 <= A["ratio_retry"] < 10.6  # "about six times", "ten times with a single retry"
assert A["calls"] == [1, 3, 5]
EX = F["examples"]["one"]
EX2 = F["examples"]["two"]
assert EX["question"] == "what dataset was used for training?" and EX["gold"] == [16]
assert EX["rank"]["headings"].index(16) == 1  # "a single search already ranks second", "the evidence comes second"
assert EX["top_heading"] == ["Methodology"]  # "the best match is Methodology"
assert [s["path"] for s in EX["sections"] if 16 in s["paragraphs"]] == [["Corpora"]]  # "the evidence is under Corpora"
assert abs(CURVE["filter"][3][1] - 0.352) < 1e-3  # "thirty five percent"
BEST_FILTER = max(("filter", "filter-best-paragraph", "filter-section-text"), key=lambda m: CURVE[m][3][1])
assert BEST_FILTER == "filter-best-paragraph" and round(CURVE[BEST_FILTER][3][1] * 100) == 44  # "the best of three ... forty four"
assert round(CURVE["dense"][3][1] * 100) == 46 and CURVE[BEST_FILTER][3][1] < CURVE["dense"][3][1]  # "less than no filter ... forty six"
assert all(340 < CURVE[m][3][0] < 375 for m in ("headings", "dense", "filter"))  # "about the same three hundred and sixty tokens"
assert abs(F["all_found"]["3"] - 0.4475) < 1e-4 and F["all_found_rows"].count("1") == 358  # "almost half"
assert round(A["total"]) == 2301  # "about twenty three hundred tokens"
assert 0.78 <= A["total_retry"] / (DOC + F["question_tokens"]) < 0.82  # "with one retry ... four fifths of the whole paper"
# "No other line finds more for the same tokens": at every token level, the heading-aware curve is on top
_grid = np.linspace(120, 4200, 200)
_top = np.interp(_grid, *zip(*[H[k] for k in range(1, 61)]))
for _m in ("dense", "bm25", "filter", "filter-best-paragraph", "filter-section-text"):
    assert np.all(_top >= np.interp(_grid, *zip(*[CURVE[_m][k] for k in range(1, 61)])) - 1e-9), _m
SH = F["shapes"]
assert SH["one"]["questions"] / N_Q == 0.8  # "eighty percent of these questions need just one"
assert [round(SH[s]["recall5"] * 100) for s in ("one", "one-section", "sections")] == [67, 46, 38]  # "sixty seven", "forty six", "thirty eight"
assert EX2["gold"] == [14, 23] and EX2["golds"] == [[14, 23]]  # one annotator: two paragraphs, in two sections
assert 14 in EX2["rank"]["headings"][:5] and 23 not in EX2["rank"]["headings"][:5]  # five paragraphs find one of the two
# the curve flattens: the recall a paragraph adds shrinks as k grows (averaged over steps of five, up to
# fifty paragraphs; past that the steps are a few tenths of a percent and wobble)
_gain = [H[k + 5][1] - H[k][1] for k in range(1, 51, 5)]
assert all(a > b for a, b in zip(_gain, _gain[1:])), _gain

# ---- the script: every line the narrator says (numbers spelled out) ------------------- #
VO = {
    "intro": "If your RAG benchmark only grades recall, I have a cheat code for you.",
    "c1": "Dump the entire PDF into the prompt. Zero false negatives. Mathematically unbeatable.",
    "c2": ("Here is the test. Eight hundred real questions about research papers, where people marked the paragraphs "
           "that hold each answer. Recall is the share of those paragraphs that reach the prompt. "
           "The whole paper gets all of them. The top three paragraphs of a search get about half."),
    "c3": ("Now turn on the meter. The whole paper costs about forty eight hundred tokens a question. "
           "Three paragraphs cost three hundred and sixty. That is about thirteen times more, on average."),
    "c4": "And only four percent of what the model reads is evidence. The rest is noise, and your bill catches fire.",
    "c5": "Everyone is arguing about RAG like recall is a scoreboard, when on its own, it is a loophole.",
    "a1": "The fix everyone is selling is agentic search. Rewrite the query. Fan out five sub-searches. Rerank. Retry.",
    "a2": ("Sometimes that helps. But count what it reads. Five searches of three paragraphs put fifteen "
           "in front of a model that reranks them, before the answer reads its three."),
    "a3": ("That is about six times the tokens of a single search, and ten times with one retry. "
           "Three model calls in a row instead of one, and five with the retry."),
    "a4": "All that, for a paragraph that a single search, one that knows the headings, already ranks second.",
    "s1": ("Before you build a committee of search agents, try being boring. Start with the structure. "
           "Sections and headings, the skeleton the author already gave you."),
    "s2": ("The tempting move is to filter. Match the question to the headings, and read the best section first. "
           "Here, the best match is Methodology. The evidence is under Corpora."),
    "s3": ("Across all eight hundred questions, that filter finds thirty five percent of the evidence with three paragraphs. "
           "The best of three filters we tried finds forty four, still less than no filter at all, at forty six."),
    "s4": ("So do not filter on the structure. Carry it. Glue each paragraph's headings onto it before you embed it, "
           "then pull a tight top k. Here, the evidence comes second."),
    "s5": ("With the headings, three paragraphs find fifty one percent of the evidence, against forty six without them, "
           "for about the same three hundred and sixty tokens."),
    "s6": "No loops. No hidden fan out. One call, and a predictable latency.",
    "s7": ("And for almost half of the questions, those three paragraphs already hold every piece of the evidence. "
           "There is nothing left for a smarter search to find."),
    "r1": "So how do you actually judge a retriever? Stop plotting recall in isolation.",
    "r2": "Plot it against what each question costs, in tokens. That is your bill.",
    "r3": "The whole paper sits in the top right corner. High recall, terrible economics.",
    "r4": ("Top k with headings traces the frontier. No other line finds more for the same tokens, "
           "and the more paragraphs you add, the less each one buys."),
    "r5": ("The agent sits in the middle, at about twenty three hundred tokens, six times a top three. "
           "We did not run it, so its recall could land anywhere on this line. "
           "With one retry, it costs four fifths of the whole paper."),
    "r6": "That curve is for the average question. It sags when the question gets genuinely messy.",
    "b1": "Where does a fixed top k actually break? When the answer needs more than one paragraph.",
    "b2": ("Give it five paragraphs. Eighty percent of these questions need just one, and five paragraphs find it "
           "sixty seven percent of the time. When the answer needs several paragraphs from one section, they find "
           "forty six percent. From several sections, thirty eight."),
    "b3": "That is when you have to piece together claims from different places, and invent the search terms as you go.",
    "b4": "That is where an agent has room to earn its keep. Not as step one. As a fallback.",
    "z1": ("So the rule is simple. Structure first, carried into every chunk. Top k second. "
           "And agents only when one search is not enough."),
    "outro": "Please like and subscribe.",
}
for _key, _text in VO.items():
    assert "—" not in _text and "–" not in _text and "--" not in _text, _key
    assert not re.search(r"\d", _text), (_key, "numbers are spelled out for the voice")

TOP3 = EX["rank"]["headings"][:3]  # the three paragraphs one search puts in the prompt
GOLD_I = EX["gold"][0]


class _Common(NarratedMixin):
    pace = Pace.from_env("RG", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "Everyone Is Using RAG Wrong"  # line one of the card; line two below (play_intro)
    TITLE2 = "(And It's Costing Them 10x)"
    RULE_COLOR = EVID_C
    SCENES = ("cheat", "agent", "structure", "curve", "boundary", "rule")
    TRACE_ENV = "RG_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("RG_WPS", 2.8))
    VO_PAD = 0.7
    END_BREATH = 2.0  # a scene's finished picture stays a little longer than the house's 1.3 s: these are dense charts

    # ---- house furniture ------------------------------------------------------------ #
    def section_header(self, label, color=GOLD):
        """The house header, its rule at one distance from the baseline whatever the
        letters (the shared one hangs it under the ink: a "p" or a "y" pushes it down)."""
        t = line_txt(label, fs=34, color=INK, weight="BOLD")
        house = Text(label, font_size=34, color=INK, weight="BOLD").to_corner(UL, buff=0.5)
        t.shift(house.get_corner(UL) - t.body.get_corner(UL))
        y = baseline_of(t) - 0.17
        rule = Line([t.body.get_left()[0], y, 0], [t.body.get_right()[0], y, 0]).set_stroke(color=color, width=3)
        return VGroup(t, rule)

    def play_intro(self):
        """The title card: the title on two lines, its rule, the byline. The first line of
        the script is said over it."""
        l1 = Text(self.TITLE, font_size=60, color=INK, weight="BOLD")
        l2 = Text(self.TITLE2, font_size=40, color=INK)
        title = VGroup(l1, l2).arrange(DOWN, buff=0.32).move_to(UP * 0.55)
        line = rule_under(title, color=self.RULE_COLOR, pad=0.7)
        byline = Text(BYLINE, font_size=28, color=self.BYLINE_COLOR)
        byline.move_to([line.get_center()[0], line.get_bottom()[1] - 0.55, 0])
        self.voice(VO["intro"], at=1.6)
        self.play(Write(l1), Create(line), run_time=1.4)
        self.play(FadeIn(l2, shift=UP * 0.1), FadeIn(byline, shift=UP * 0.2), run_time=0.8)
        self.hold(ambient=lambda rt: [sweep_band(l2, rt, color=EVID_C, lap=2.0, peak=0.2)])
        self.play(FadeOut(VGroup(title, line, byline)), run_time=0.9)
        self.card_wait(0.3)

    def play_outro(self):
        self.over_card(VO["outro"])
        super().play_outro()

    def ask(self, y=2.2, x=-6.6):
        """The film's question, in its search box, under the title."""
        q = query_pill(EX["question"], fs=21)
        return put(q, x, y)

    # ---- 1 · Who wins on recall? ------------------------------------------------------ #
    def scene_cheat(self):
        self.header("Who wins on recall?", PICK_C)
        q = self.ask()
        page = Page(EX)
        page.scale_to_fit_height(4.35)
        put(page, -6.45, -1.05)
        sheet = card(page, pad=0.26)
        ev = page.paras[GOLD_I]

        # the leaderboard: recall, and later what it costs
        rows = [("whole paper", 1.0, DOC), ("top 10", H[10][1], H[10][0]), ("top 5", H[5][1], H[5][0]),
                ("top 3", H[3][1], H[3][0])]
        X_LAB, X_REC, X_TOK = -3.0, -0.6, 2.65
        U_REC, U_TOK = 2.75, 3.0 / DOC
        ys = [0.8 - 1.17 * r for r in range(4)]
        BH = 0.6
        labels = [put(lbl(name, fs=26), X_LAB, y) for (name, _, _), y in zip(rows, ys)]
        rec = [hbar(v, U_REC, PICK_C, h=BH).shift([X_REC, y, 0]) for (_, v, _), y in zip(rows, ys)]
        tok = [hbar(t, U_TOK, TOK_C, h=BH).shift([X_TOK, y, 0]) for (_, _, t), y in zip(rows, ys)]
        head_rec = put(lbl("recall", fs=22, color=MUTED), X_REC, 1.72)
        head_tok = put(lbl("tokens per question", fs=22, color=MUTED), X_TOK, 1.72)
        head_q = put(lbl(f"{N_Q} questions", fs=22, color=MUTED), X_LAB, 1.72)

        def rec_val(k, color=PANEL):
            v = lbl(f"{rows[k][1] * 100:.0f}%", fs=23, color=color, weight="BOLD").set_z_index(3)
            return v.move_to([rec[k].get_right()[0] - 0.14 - v.width / 2, ys[k], 0])

        def tok_val(k):
            v = lbl(f"{rows[k][2]:,.0f}", fs=23, color=INK, weight="BOLD").set_z_index(3)
            return v.move_to([tok[k].get_right()[0] + 0.16 + v.width / 2, ys[k], 0])

        assert rec[0].get_right()[0] < X_TOK - 0.35 and tok_val(0).get_right()[0] < 6.72
        assert labels[0].get_right()[0] < X_REC - 0.2, labels[0].get_right()
        assert sheet.get_right()[0] < X_LAB - 0.45, sheet.get_right()
        assert q.get_right()[0] < 6.7 and sheet.sheet.get_top()[1] < q.box.get_bottom()[1] - 0.3, (sheet.sheet.get_top(), q.box.get_bottom())
        assert ys[-1] - BH / 2 > -3.55

        # the paper is the whole picture at first, then makes room for the leaderboard
        home = page.get_center().copy()
        doc = VGroup(sheet, page)
        doc.shift(RIGHT * (-0.3 - page.get_center()[0]))
        self.voice(VO["c1"])
        self.play(FadeIn(q, shift=DOWN * 0.1), FadeIn(sheet), run_time=0.5)
        lines = [ln for p in page.paras if p is not None for ln in p]
        self.play(FadeIn(page.heads), LaggedStart(*[FadeIn(ln, shift=RIGHT * 0.05) for ln in lines], lag_ratio=0.02),
                  run_time=1.2)
        ring = outline(page, PICK_C, buff=0.12, sw=3.5, radius=0.12)
        self.play(Create(ring), run_time=0.7)
        self.cue("Zero false negatives")
        tick = make_tick(GOOD, sw=6, scale=0.5)
        tick.move_to([sheet.sheet.get_right()[0] + 0.32, ev.get_center()[1], 0])
        self.play(*[ln.animate.set_fill(EVID_C) for ln in ev], run_time=0.5)
        self.play(Create(tick), run_time=0.4)
        self.hold(ambient=lambda rt: [pulse_fill(ev, EVID_C, rt)])

        self.voice(VO["c2"])
        self.cue("Here is the test", ambient=lambda rt: [pulse_fill(ev, EVID_C, rt)])
        self.play(VGroup(doc, ring).animate.shift(home - page.get_center()), FadeOut(tick), run_time=0.9)
        self.cue("Eight hundred", ambient=lambda rt: [pulse_fill(ev, EVID_C, rt)])
        self.play(FadeIn(head_q, shift=DOWN * 0.08), run_time=0.5)
        self.play(FadeIn(head_rec), LaggedStart(*[FadeIn(m, shift=RIGHT * 0.1) for m in labels], lag_ratio=0.15),
                  run_time=0.9)
        self.cue("The whole paper gets", ambient=lambda rt: [sweep_band(VGroup(*labels), rt, lap=1.6)])
        self.play(GrowFromEdge(rec[0], LEFT), run_time=0.8)
        vals0 = rec_val(0)
        self.play(FadeIn(vals0), run_time=0.3)
        self.cue("The top three paragraphs", ambient=lambda rt: [pulse_fill([rec[0]], PICK_C, rt, k=0.3)])
        vals = [rec_val(k) for k in (1, 2, 3)]
        self.play(LaggedStart(*[GrowFromEdge(rec[k], LEFT) for k in (3, 2, 1)], lag_ratio=0.25), run_time=1.0)
        self.play(*[FadeIn(v) for v in vals], run_time=0.3)
        self.hold(ambient=lambda rt: [pulse_fill([rec[3]], PICK_C, rt, k=0.3)])

        self.voice(VO["c3"])
        self.cue("turn on the meter")
        self.play(FadeIn(head_tok, shift=LEFT * 0.1), run_time=0.4)
        self.cue("The whole paper costs")
        self.play(GrowFromEdge(tok[0], LEFT), run_time=self.span("a question", floor=0.9, cap=1.8), rate_func=linear)
        self.play(FadeIn(tok_val(0)), run_time=0.3)
        self.cue("Three paragraphs cost")
        self.play(LaggedStart(*[GrowFromEdge(tok[k], LEFT) for k in (3, 2, 1)], lag_ratio=0.25), run_time=0.9)
        self.play(*[FadeIn(tok_val(k)) for k in (1, 2, 3)], run_time=0.3)
        # thirteen of the top 3 fit in the whole paper's bar
        self.cue("thirteen times")
        step = H[3][0] * U_TOK
        x0, y0 = tok[0].get_left()[0], ys[0]
        notches = VGroup(*[Line([x0 + j * step, y0 - 0.23, 0], [x0 + j * step, y0 + 0.23, 0]).set_stroke(PANEL, 2.5)
                           for j in range(1, int(RATIO_DOC) + 1)]).set_z_index(2)  # above the bar, whatever redraws it
        ghost = tok[3].copy()
        self.play(ghost.animate.move_to([x0 + step / 2, y0, 0]), run_time=0.5)
        self.play(LaggedStart(*[Create(n) for n in notches], lag_ratio=0.5), FadeOut(ghost), run_time=1.3)
        self.hold(ambient=lambda rt: [read_cursor(tok[0], rt)])  # every token of it is read

        self.voice(VO["c4"])
        share = F["evidence_share"]
        sliver = Rectangle(width=DOC * share * U_TOK, height=0.46, stroke_width=0, fill_color=EVID_C, fill_opacity=1.0)
        sliver.move_to([x0 + 0.5 * DOC * U_TOK, y0, 0]).set_z_index(3)
        pct = lbl(f"{share * 100:.0f}%", fs=21, color=EVID_C, weight="BOLD").next_to(sliver, DOWN, buff=0.06)
        assert pct.body.get_bottom()[1] > tok[1].get_top()[1] + 0.08
        self.cue("only four percent")
        self.play(FadeIn(sliver, scale=1.6), FadeIn(pct, shift=DOWN * 0.08), run_time=0.6)
        self.cue("your bill catches fire", ambient=lambda rt: [Throb(sliver, rt, amp=0.12)])
        self.play(read_cursor(tok[0], self.span(floor=1.2, cap=2.4), lap=0.8))
        self.hold(ambient=lambda rt: [Throb(sliver, rt, amp=0.12)])

        self.voice(VO["c5"])
        self.cue("like recall is a scoreboard", ambient=lambda rt: [Throb(sliver, rt, amp=0.12)])
        self.play(*[Indicate(r, color=deep(PICK_C, 0.4), scale_factor=1.03) for r in rec], run_time=0.9)
        self.cue("it is a loophole")
        cross = make_cross(BAD, sw=7, scale=0.5).move_to([X_REC + 0.7, ys[0], 0]).set_z_index(4)  # on the 100 % bar itself
        self.play(rec[0].animate.set_fill(tint(PICK_C, 0.3)), Transform(vals0, rec_val(0, deep(PICK_C, 0.2))), Create(cross),
                  run_time=0.6)
        self.settle(ambient=lambda rt: [Throb(cross, rt, amp=0.15)])
        self.wipe()


    # ---- 2 · What does an agent pay? ------------------------------------------------- #
    def scene_agent(self):
        self.header("What does an agent pay?", AGENT_C)
        q = self.ask()
        YG = 0.32  # the graph's middle line
        PAGE_TILE = mix(BG, MUTED, 0.45)  # a paragraph drawn on the page itself (not on a card)
        rewrite = Model("rewrite", fs=22, h=0.7).at(-5.45, YG)
        subs_y = [YG + 1.0 - 0.5 * j for j in range(SUBS)]
        subs = [blank_query(w=1.05, h=0.32).move_to([-3.35, y, 0]) for y in subs_y]
        found = [VGroup(*[tile(0.5, 0.27, PAGE_TILE).move_to([-2.2 + 0.6 * t, y, 0]) for t in range(PER)]) for y in subs_y]
        rerank = Model("rerank", fs=22, h=0.7).at(1.2, YG)
        best = VGroup(*[tile(0.5, 0.27, PICK_C).move_to([2.65 + 0.6 * t, YG, 0]) for t in range(FINAL)])
        answer = Model("answer", fs=22, h=0.7).at(5.55, YG)
        fan = [Line(rewrite.box.get_right() + RIGHT * 0.06, s.get_left() + LEFT * 0.06).set_stroke(MUTED, 2.5) for s in subs]
        into = [Line(f.get_right() + RIGHT * 0.08, rerank.box.get_left() + LEFT * 0.06).set_stroke(MUTED, 2.5) for f in found]
        a_q = arr([rewrite.box.get_center()[0], q.box.get_bottom()[1] - 0.04, 0], rewrite.box.get_top(), color=MUTED, sw=3, buff=0.06)
        a_best = arr(rerank.box.get_right(), best.get_left(), color=MUTED, sw=3, buff=0.1)
        a_ans = arr(best.get_right(), answer.box.get_left(), color=MUTED, sw=3, buff=0.1)
        assert abs(a_best.get_start()[1] - a_best.get_end()[1]) < 1e-6 and abs(a_ans.get_start()[1] - a_ans.get_end()[1]) < 1e-6
        lane = YG - 1.38
        loop = elbow(rerank.box.get_bottom() + DOWN * 0.04, [rerank.box.get_center()[0], lane, 0], [rewrite.box.get_center()[0], lane, 0],
                     rewrite.box.get_bottom() + DOWN * 0.04, color=AGENT_C, sw=3)
        assert subs[-1].get_bottom()[1] > lane + 0.15 and a_q.get_start()[1] > rewrite.box.get_top()[1]
        assert answer.box.get_right()[0] < 6.7

        # the meter: one row per pipeline, one segment per model call, as long as what it reads
        Y1, Y2, X0 = -2.05, -2.85, -3.75
        U = 9.3 / DOC
        BH = 0.5
        name1 = put(lbl("single search", fs=22), -6.6, Y1)
        name2 = put(lbl("agent", fs=22), -6.6, Y2)
        head_tok = put(lbl("tokens per question", fs=21, color=MUTED), X0, Y1 + 0.62)
        assert head_tok.get_top()[1] < lane - 0.12
        GAP = 0.07

        def seg(tokens, color, y, x):
            return hbar(tokens, U, color, h=BH).shift([x, y, 0])

        base = seg(A["baseline"], PICK_C, Y1, X0)
        calls = []
        x = X0
        for key in ("rewrite", "rerank", "answer"):
            s = seg(A[key], AGENT_C, Y2, x)
            calls.append(s)
            x = s.get_right()[0] + GAP
        # the retry: the rewrite and the rerank once more, before the answer
        r_rew = A["sub"] * F["question_tokens"] + F["question_tokens"]
        retry = [seg(r_rew, AGENT_C, Y2, calls[1].get_right()[0] + GAP)]
        retry.append(seg(A["retry"] - r_rew, AGENT_C, Y2, retry[0].get_right()[0] + GAP))
        moved = retry[1].get_right()[0] + GAP - calls[2].get_left()[0]
        whole_x = X0 + DOC * U
        whole = DashedLine([whole_x, Y1 + 0.45, 0], [whole_x, Y2 - 0.35, 0], dash_length=0.09).set_stroke(TOK_C, 3.5)
        page_mark = doc_glyph(0.5, TOK_C).move_to([whole_x, Y1 + 0.78, 0])
        page_name = lbl("whole paper", fs=20, color=TOK_C)
        page_name.move_to([whole_x - 0.4 - page_name.width / 2, page_mark.get_center()[1], 0])
        assert whole_x + 0.3 < 6.72 and page_name.get_left()[0] > rerank.box.get_right()[0] + 0.5  # clear of the retry lane
        assert page_name.get_left()[0] > head_tok.get_right()[0] + 0.4

        def call_name(s, name):
            """The model call a segment stands for, written under it."""
            return lbl(name, fs=17, color=MUTED).move_to([s.get_center()[0], Y2 - 0.47, 0])

        names = [call_name(s, n) for s, n in zip(calls, ("rewrite", "rerank", "answer"))]
        names_retry = [call_name(s, n) for s, n in zip(retry, ("rewrite", "rerank"))]
        assert names[1].get_left()[0] > names[0].get_right()[0] + 0.1 and names[0].get_bottom()[1] > -3.62

        def times(v, row_right, y):
            t = lbl(f"{v:.1f}×", fs=24, color=INK, weight="BOLD")
            return t.move_to([row_right + 0.2 + t.width / 2, y, 0])

        one = lbl("1×", fs=24, color=INK, weight="BOLD")
        one.move_to([base.get_right()[0] + 0.2 + one.width / 2, Y1, 0])
        x6 = times(A["ratio"], calls[2].get_right()[0], Y2)
        x10 = times(A["ratio_retry"], calls[2].get_right()[0] + moved, Y2)
        assert x10.get_right()[0] < whole_x - 0.15

        self.voice(VO["a1"])
        self.play(FadeIn(q, shift=DOWN * 0.1), run_time=0.4)
        self.cue("agentic search")
        self.play(FadeIn(rewrite, shift=DOWN * 0.1), GrowArrow(a_q), run_time=0.6)
        self.cue("Rewrite the query", ambient=lambda rt: [sweep_band(q.text, rt, lap=1.4)])
        self.play(Indicate(rewrite.box, color=deep(AGENT_C, 0.3), scale_factor=1.06), run_time=0.6)
        self.cue("Fan out")
        self.play(LaggedStart(*[AnimationGroup(Create(f), FadeIn(s, shift=RIGHT * 0.1)) for f, s in zip(fan, subs)],
                              lag_ratio=0.18), run_time=0.9)
        self.play(LaggedStart(*[FadeIn(f, shift=RIGHT * 0.1) for f in found], lag_ratio=0.12), run_time=0.6)
        self.cue("Rerank")
        self.play(*[Create(i) for i in into], FadeIn(rerank, shift=LEFT * 0.1), run_time=0.6)
        self.play(GrowArrow(a_best), FadeIn(best, shift=RIGHT * 0.1), GrowArrow(a_ans), FadeIn(answer, shift=LEFT * 0.1),
                  run_time=0.6)
        self.cue("Retry")
        self.play(Create(loop), run_time=0.7)
        self.hold(ambient=lambda rt: [Travel(glow_dot(AGENT_C, r=0.08).set_z_index(5), loop[0], run_time=rt, rate_func=linear)])

        self.voice(VO["a2"])
        self.cue("count what it reads")
        self.play(FadeIn(name1), FadeIn(name2), FadeIn(head_tok), FadeIn(page_mark), FadeIn(page_name), Create(whole), run_time=0.6)
        self.play(GrowFromEdge(base, LEFT), FadeIn(one), run_time=0.6)
        self.cue("Five searches")
        self.play(GrowFromEdge(calls[0], LEFT), FadeIn(names[0]), Indicate(rewrite.box, color=deep(AGENT_C, 0.3), scale_factor=1.05),
                  run_time=0.5)
        self.play(*[pulse_fill(f, PICK_C, 1.0, period=1.0, k=0.5) for f in found], run_time=1.0)
        self.cue("in front of a model")
        flying = VGroup(*[t.copy() for f in found for t in f])
        self.play(*[t.animate.move_to(rerank.box.get_center()).scale(0.3).set_opacity(0) for t in flying],
                  GrowFromEdge(calls[1], LEFT), FadeIn(names[1]), run_time=self.span("before the answer", floor=1.0, cap=2.2),
                  rate_func=linear)
        self.remove(flying)
        self.cue("reads its three")
        self.play(GrowFromEdge(calls[2], LEFT), FadeIn(names[2]), Indicate(answer.box, color=deep(AGENT_C, 0.3), scale_factor=1.05),
                  run_time=0.6)
        self.hold(ambient=lambda rt: [pulse_fill(calls, AGENT_C, rt, k=0.3)])

        self.voice(VO["a3"])
        self.cue("about six times")
        self.play(FadeIn(x6, shift=LEFT * 0.1), run_time=0.4)
        self.cue("ten times with one retry")
        self.play(Travel(glow_dot(AGENT_C, r=0.09).set_z_index(5), loop[0], run_time=0.8, rate_func=linear))
        self.play(FadeOut(x6), run_time=0.25)
        self.play(calls[2].animate.shift(RIGHT * moved), names[2].animate.shift(RIGHT * moved), run_time=0.5)
        self.play(GrowFromEdge(retry[0], LEFT), FadeIn(names_retry[0]), run_time=0.25)
        self.play(GrowFromEdge(retry[1], LEFT), FadeIn(names_retry[1]), run_time=0.7)
        self.play(FadeIn(x10, shift=LEFT * 0.1), run_time=0.4)
        # the calls one after the other: one for the single search, three for the agent, then the retry's two
        self.cue("Three model calls in a row")
        self.play(Indicate(base, color=deep(PICK_C, 0.45), scale_factor=1.1), run_time=0.5)
        for s in calls:
            self.play(Indicate(s, color=deep(AGENT_C, 0.45), scale_factor=1.08), run_time=0.55)
        self.cue("and five with the retry", ambient=lambda rt: [pulse_fill(calls, AGENT_C, rt, k=0.3)])
        for s in retry:
            self.play(Indicate(s, color=deep(AGENT_C, 0.45), scale_factor=1.08), run_time=0.55)
        self.hold(ambient=lambda rt: [Throb(x10, rt, amp=0.1)])

        # a single search: the fan folds into one line, and the evidence comes second
        self.voice(VO["a4"])
        w = [EX["tokens"][i] * 0.0125 for i in TOP3]
        mine = VGroup(*[tile(wi, 0.42, EVID_C if i == GOLD_I else PICK_C) for wi, i in zip(w, TOP3)]).arrange(RIGHT, buff=0.16)
        put(mine, -2.6, YG)
        glued = VGroup(*[cap(t, w=0.09) for t in mine])  # each carries its headings: the search knows them
        ranks = VGroup(*[lbl(str(k + 1), fs=20, color=MUTED).next_to(t, DOWN, buff=0.14) for k, t in enumerate(mine)])
        align_baselines(*ranks)
        one_line = arr(rewrite.box.get_right(), np.array([mine.get_left()[0], rewrite.box.get_center()[1], 0]), color=PICK_C, sw=3.5, buff=0.1)
        gone = [*subs, *found, *fan, *into, rerank, best, a_best, a_ans, answer, loop]
        search_y = rewrite.box.get_center()[1]
        self.cue("a single search")
        self.play(*[FadeOut(m) for m in gone], rewrite.animate.set_opacity(0.0), run_time=0.6)
        search = Model("search", color=PICK_C, fs=22, h=0.7).at(rewrite.box.get_center()[0], search_y)
        self.play(FadeIn(search), GrowArrow(one_line), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(VGroup(t, c), shift=RIGHT * 0.1) for t, c in zip(mine, glued)], lag_ratio=0.3), FadeIn(ranks),
                  run_time=0.7)
        self.cue("ranks second")
        tick = make_tick(GOOD, sw=6, scale=0.5).next_to(mine[1], UP, buff=0.16)
        self.play(Indicate(mine[1], color=deep(EVID_C, 0.3), scale_factor=1.25), Create(tick), run_time=0.7)
        self.settle(ambient=lambda rt: [pulse_fill([mine[1]], EVID_C, rt, k=0.3)])
        self.wipe()

    # ---- 3 · What does the paper already give you? ------------------------------------ #
    def scene_structure(self):
        self.header("What does the paper already give you?", PICK_C)
        q = self.ask()
        sk = Skeleton(EX, tiles_w=4.7, head_w=2.55, row_h=0.535, tile_h=0.32, fs=21)
        put(sk, -6.4, 0)
        sk.shift(UP * (1.28 - sk.heads[0].get_center()[1]))
        sheet = card(sk, pad=0.24)
        assert sheet.sheet.get_bottom()[1] > -3.62 and sheet.sheet.get_top()[1] < q.box.get_bottom()[1] - 0.2
        page = Page(EX)
        page.scale_to_fit_height(4.35)
        put(page, -6.45, -1.05)
        page_sheet = card(page, pad=0.26)
        washed_tile = mix(PANEL, TILE_C, 0.5)
        washed_ink = mix(PANEL, INK, 0.4)

        # the prompt: three slots, numbered, and the one model call they feed
        SX = 2.55
        slot_y = [1.2, 0.58, -0.04]
        slots = VGroup(*[RoundedRectangle(width=1.8, height=0.44, corner_radius=0.08, stroke_color=QUIET_C, stroke_width=2,
                                          fill_color=PANEL, fill_opacity=1.0).move_to([SX + 0.3 + 0.9, y, 0])
                         for y in slot_y])
        nums = VGroup(*[lbl(str(k + 1), fs=21, color=MUTED).move_to([SX, y, 0]) for k, y in enumerate(slot_y)])
        # the three slots taken as one prompt: a bracket, and the one model call it feeds
        brace = bracket(slots, PICK_C, buff=0.12, arm=0.12, sw=3)
        call = Model("answer", color=PICK_C, fs=20)
        call.at(brace.get_right()[0] + 0.45 + call.box.width / 2, slot_y[1])
        to_call = arr(np.array([brace.get_right()[0], slot_y[1], 0]), call.box.get_left(), color=PICK_C, sw=3, buff=0.06)
        assert call.box.get_right()[0] < 6.72 and sheet.sheet.get_right()[0] < SX - 0.3

        def into_slots(idx):
            """Copies of tiles ``idx`` fly into the slots, left-aligned, in rank order."""
            got = []
            for k, i in enumerate(idx):
                t = sk.tiles[i].copy()
                t.generate_target()
                t.target.move_to([slots[k].get_left()[0] + 0.1 + t.width / 2, slot_y[k], 0])
                t.target.set_fill(EVID_C if i == GOLD_I else PICK_C)  # in the prompt: blue
                got.append(t)
            return got

        # recall with three paragraphs, four ways, across the 800 questions
        meths = [("heading filter", CURVE["filter"][3][1], mix(PICK_C, PANEL, 0.45)),
                 ("best filter", CURVE[BEST_FILTER][3][1], mix(PICK_C, PANEL, 0.3)),
                 ("no filter", CURVE["dense"][3][1], mix(PICK_C, PANEL, 0.15)), ("with headings", H[3][1], deep(PICK_C, 0.15))]
        BY = [-1.2, -1.8, -2.4, -3.0]
        BX, BU = SX + 1.75, 3.1
        head_rec = put(lbl("recall, top 3", fs=20, color=MUTED), BX, BY[0] + 0.55)
        m_names = [put(lbl(n, fs=21), SX - 0.15, y) for (n, _, _), y in zip(meths, BY)]
        m_bars = [hbar(v, BU, c, h=0.42).shift([BX, y, 0]) for (_, v, c), y in zip(meths, BY)]
        m_vals = [lbl(f"{v * 100:.0f}%", fs=21, color=INK, weight="BOLD") for _, v, _ in meths]
        for b, v, y in zip(m_bars, m_vals, BY):
            v.move_to([b.get_right()[0] + 0.12 + v.width / 2, y, 0])
        assert max(v.get_right()[0] for v in m_vals) < 6.72 and m_names[0].get_right()[0] < BX - 0.1
        assert head_rec.get_top()[1] < slots.get_bottom()[1] - 0.2 and to_call.get_length() > 0.25
        assert call.box.get_right()[0] < 6.72

        self.voice(VO["s1"])
        self.play(FadeIn(q, shift=DOWN * 0.1), FadeIn(page_sheet), FadeIn(page), run_time=0.6)
        self.cue("Start with the structure", ambient=lambda rt: [sweep_band(page, rt, lap=1.8, peak=0.1)])
        # the page opens: each paragraph's lines become its tile, under its heading
        self.play(ReplacementTransform(page_sheet, sheet),
                  *[ReplacementTransform(page.paras[i], sk.tiles[i]) for i in range(len(sk.tiles))],
                  FadeOut(page.heads), run_time=1.0)
        self.cue("Sections and headings")
        self.play(LaggedStart(*[FadeIn(h, shift=RIGHT * 0.1) for h in sk.heads], lag_ratio=0.12), run_time=1.2)
        self.hold(ambient=lambda rt: [scan_rows(sk.rows, rt)])  # each heading over its own paragraphs, row by row

        self.voice(VO["s2"])
        meth = [s["path"] for s in EX["sections"]].index(["Methodology"])
        corp = [s["path"] for s in EX["sections"]].index(["Corpora"])
        self.cue("Match the question", ambient=lambda rt: [sweep_band(q.text, rt, lap=1.4)])
        self.play(sweep_band(VGroup(*sk.heads), 1.0, color=PICK_C, lap=1.0, peak=0.25), run_time=1.0)
        others = [s for s in range(len(sk.rows)) if s != meth]
        self.cue("read the best section first")
        self.play(*[sk.rows[s].animate.set_fill(washed_tile) for s in others],
                  *[sk.heads[s].animate.set_color(washed_ink) for s in others], run_time=0.7)
        self.cue("the best match is Methodology")
        m_ring = outline(sk.heads[meth].body, PICK_C, buff=0.1, sw=3)
        self.play(Create(m_ring), FadeIn(slots), FadeIn(nums), Create(brace), run_time=0.6)
        f_top = EX["rank"]["filter"][:3]
        assert all(i in EX["sections"][meth]["paragraphs"] for i in f_top)
        got = into_slots(f_top)
        self.play(*[MoveToTarget(t) for t in got], run_time=0.8)
        self.cue("The evidence is under Corpora")
        ev = sk.tiles[GOLD_I]
        self.play(ev.animate.set_fill(EVID_C), sk.heads[corp].animate.set_color(INK), run_time=0.5)
        miss = make_cross(BAD, sw=6, scale=0.42).move_to([brace.get_right()[0] + 0.35, slot_y[1], 0])  # the prompt, as a whole
        self.play(Create(miss), run_time=0.4)
        self.hold(ambient=lambda rt: [pulse_fill([ev], EVID_C, rt, k=0.3)])

        self.voice(VO["s3"])
        self.cue("that filter finds")
        self.play(FadeIn(head_rec), FadeIn(m_names[0]), GrowFromEdge(m_bars[0], LEFT), run_time=0.8)
        self.play(FadeIn(m_vals[0]), run_time=0.3)
        self.cue("The best of three filters", ambient=lambda rt: [pulse_fill([m_bars[0]], PICK_C, rt, k=0.25)])
        self.play(FadeIn(m_names[1]), GrowFromEdge(m_bars[1], LEFT), run_time=0.7)
        self.play(FadeIn(m_vals[1]), run_time=0.3)
        self.cue("no filter at all", ambient=lambda rt: [pulse_fill([m_bars[1]], PICK_C, rt, k=0.25)])
        self.play(FadeIn(m_names[2]), GrowFromEdge(m_bars[2], LEFT), run_time=0.7)
        self.play(FadeIn(m_vals[2]), run_time=0.3)
        self.hold(ambient=lambda rt: [pulse_fill([m_bars[2]], PICK_C, rt, k=0.25)])

        self.voice(VO["s4"])
        self.cue("Carry it")
        self.play(*[FadeOut(t) for t in got], FadeOut(miss), FadeOut(m_ring),
                  *[sk.rows[s].animate.set_fill(TILE_C) for s in others],
                  *[sk.heads[s].animate.set_color(INK) for s in others], ev.animate.set_fill(EVID_C), run_time=0.6)
        self.cue("Glue each paragraph's headings")
        # every tile takes its heading: a copy of the heading flies into a dark cap on each of its paragraphs
        under = VGroup()
        glue = []
        for s, row in enumerate(sk.rows):
            caps_s = sk.caps(EX["sections"][s]["paragraphs"])
            under.add(caps_s)
            glue.append(ReplacementTransform(sk.heads[s].body.copy(), caps_s))
        self.play(LaggedStart(*glue, lag_ratio=0.12), run_time=self.span("then pull a tight", floor=1.0, cap=2.2))
        self.cue("a tight top k")
        rings = VGroup(*[outline(sk.tiles[i], PICK_C, buff=0.035, sw=3) for i in TOP3])
        self.play(LaggedStart(*[Create(r) for r in rings], lag_ratio=0.3), run_time=0.7)
        got = into_slots(TOP3)
        got_caps = VGroup(*[cap(t, w=0.07) for t in [g.target for g in got]])
        self.play(*[MoveToTarget(t) for t in got], run_time=0.8)
        self.add(got_caps)  # in the prompt too, each paragraph keeps its heading
        self.cue("the evidence comes second")
        tick = make_tick(GOOD, sw=6, scale=0.45).move_to([slots.get_right()[0] - 0.3, slot_y[1], 0])
        self.play(Indicate(got[1], color=deep(EVID_C, 0.3), scale_factor=1.2), Create(tick), run_time=0.7)
        self.hold(ambient=lambda rt: [pulse_fill([got[1]], EVID_C, rt, k=0.3)])

        self.voice(VO["s5"])
        self.cue("fifty one percent")
        self.play(FadeIn(m_names[3]), GrowFromEdge(m_bars[3], LEFT), run_time=0.7)
        self.play(FadeIn(m_vals[3]), run_time=0.3)
        self.cue("against forty six", ambient=lambda rt: [pulse_fill([m_bars[3]], PICK_C, rt, k=0.3)])
        self.play(Indicate(m_bars[2], color=deep(PICK_C, 0.2), scale_factor=1.05), run_time=0.7)
        self.hold(ambient=lambda rt: [pulse_fill([m_bars[3]], PICK_C, rt, k=0.3)])

        self.voice(VO["s6"])
        self.cue("One call")
        self.play(GrowArrow(to_call), FadeIn(call, shift=UP * 0.1), run_time=0.6)
        down = Line(to_call.get_start(), to_call.get_end())
        self.hold(ambient=lambda rt: [Travel(glow_dot(PICK_C, r=0.08).set_z_index(5), down, run_time=rt, rate_func=linear)])

        # 800 questions: a square each; blue where three paragraphs hold all of the evidence
        self.voice(VO["s7"])
        waf = Waffle(N_Q, 40, cell=0.15, gap=0.035)
        waf.move_to(sheet.sheet.get_center() + DOWN * 0.2)
        assert waf.width < sheet.sheet.width - 0.3 and waf.height < sheet.sheet.height - 0.7
        n_all = F["all_found_rows"].count("1")
        blue = list(waf[:n_all])  # counted, not placed: the questions are one square each, those found first
        w_head = put(lbl(f"{N_Q} questions", fs=21, color=MUTED), waf.get_left()[0], waf.get_top()[1] + 0.36)
        w_count = lbl(f"{n_all}", fs=21, color=deep(PICK_C, 0.15), weight="BOLD")
        w_count.move_to([waf.get_right()[0] - w_count.width / 2, w_head.get_center()[1], 0])
        self.cue("for almost half")
        self.play(FadeOut(VGroup(*sk.heads, *sk.rows, under, rings)), run_time=0.5)
        self.play(FadeIn(w_head), LaggedStart(*[FadeIn(s, scale=0.5) for s in waf], lag_ratio=0.002), run_time=1.0)
        self.cue("already hold every piece")
        self.play(LaggedStart(*[s.animate.set_fill(PICK_C) for s in blue], lag_ratio=0.004), FadeIn(w_count), run_time=1.4)
        self.settle(ambient=lambda rt: [pulse_fill(blue, PICK_C, rt, period=1.6, k=0.25)])
        self.wipe()

    # ---- 4 · What does recall cost? -------------------------------------------------- #
    def scene_curve(self):
        self.header("What does recall cost?", PICK_C)
        pl = Plot(w=9.4, h=4.6, x_max=5000, fs=19)
        pl.shift(np.array([-4.3, -2.45, 0]) - pl.x_axis.get_start())
        P = pl.p
        assert pl.x_name.get_bottom()[1] > -3.65 and pl.y_name.get_top()[1] < 2.75
        q_t = F["question_tokens"]  # every prompt also holds the question: the agent's count has it, so do these
        board = [("whole paper", DOC + q_t, 1.0)] + [(f"top {k}", H[k][0] + q_t, H[k][1]) for k in (10, 5, 3)]
        dots = [dot(TOK_C if n == "whole paper" else PICK_C, r=0.1).move_to(P(0, r)).set_z_index(4) for n, _, r in board]
        names = [lbl(n, fs=20).next_to(d, RIGHT, buff=0.16).set_z_index(4) for d, (n, _, _) in zip(dots, board)]

        def curve(m, color, sw, upto=60):
            pts = [(CURVE[m][k][0] + q_t, CURVE[m][k][1]) for k in range(1, upto + 1)]
            return pl.polyline([(0, 0)] + pts, color, sw).set_z_index(2)

        c_head = curve("headings", PICK_C, 5)
        c_plain = curve("dense", mix(PICK_C, BG, 0.45), 3)
        c_filt = curve("filter", mix(MUTED, BG, 0.2), 3)
        whole = dots[0]

        self.voice(VO["r1"])
        self.play(Create(pl.y_axis), FadeIn(pl.y_ticks), FadeIn(pl.y_labels), FadeIn(pl.y_name), run_time=0.7)
        self.cue("Stop plotting recall")
        self.play(LaggedStart(*[AnimationGroup(FadeIn(d, scale=0.5), FadeIn(n, shift=LEFT * 0.1)) for d, n in zip(dots, names)],
                              lag_ratio=0.2), run_time=1.0)
        self.hold(ambient=lambda rt: throbs(dots, rt, amp=0.12))

        self.voice(VO["r2"])
        self.cue("Plot it against what")
        self.play(Create(pl.x_axis), FadeIn(pl.x_ticks), FadeIn(pl.x_labels), FadeIn(pl.x_name), FadeIn(pl.grid), run_time=0.8)
        moves = []
        for d, n, (_, t, r) in zip(dots, names, board):
            to = n.copy().next_to(P(t, r), RIGHT, buff=0.2).shift(UP * 0.16) if t < 3000 else n.copy().next_to(P(t, r), UP, buff=0.2)
            moves += [d.animate.move_to(P(t, r)), n.animate.move_to(to)]  # names sit just above their row, off the gridline
        self.play(*moves, run_time=self.span("That is your bill", floor=1.2, cap=2.4))
        self.cue("your bill", ambient=lambda rt: [sweep_band(pl.x_name, rt, lap=1.5, peak=0.2)])
        self.play(Indicate(pl.x_name, color=INK, scale_factor=1.1), run_time=0.8)
        self.hold(ambient=lambda rt: [sweep_band(pl.x_labels, rt, lap=2.0, peak=0.12)])

        self.voice(VO["r3"])
        self.cue("top right corner")
        self.play(Indicate(whole, color=deep(TOK_C, 0.3), scale_factor=1.6), run_time=0.8)
        self.hold(ambient=lambda rt: [Throb(whole, rt, amp=0.25)])

        self.voice(VO["r4"])
        self.cue("traces the frontier")
        top_names = VGroup(*names[1:])
        self.play(FadeOut(top_names), Create(c_head, rate_func=linear), run_time=1.6)
        legend_rows = [("with headings", c_head), ("no filter", c_plain), ("heading filter", c_filt)]
        leg = VGroup()
        for k, (n, c) in enumerate(legend_rows):
            sw = Line([0, 0, 0], [0.5, 0, 0]).set_stroke(c.get_stroke_color(), c.get_stroke_width())
            t = lbl(n, fs=19, color=INK).next_to(sw, RIGHT, buff=0.16)
            leg.add(VGroup(sw, t).move_to([0, -0.42 * k, 0], aligned_edge=LEFT))
        # right of everything the agent will draw, its rows between the gridlines (25 % and 50 %)
        for k, row in enumerate(leg):
            row.move_to(P(A["total_retry"] + 250, 0) + UP * (pl.h * 0.375 + 0.42 - 0.42 * k), aligned_edge=LEFT)
        assert leg.get_right()[0] < 6.72 and leg.get_left()[0] > P(A["total_retry"], 0)[0] + 0.3
        self.cue("No other line")
        self.play(LaggedStart(Create(c_plain), Create(c_filt), lag_ratio=0.3), FadeIn(leg), run_time=1.2)
        self.cue("the more paragraphs you add")
        # one step per paragraph added: across, its tokens; up, the recall it buys. The rises shrink.
        steps = VGroup()
        for k in range(1, 30):
            (t0, r0), (t1, r1) = H[k], H[k + 1]
            steps.add(VMobject().set_points_as_corners([P(t0 + q_t, r0), P(t1 + q_t, r0), P(t1 + q_t, r1)])
                      .set_stroke(deep(PICK_C, 0.5), 3.5).set_z_index(3))
        self.play(LaggedStart(*[Create(s) for s in steps], lag_ratio=0.6), run_time=self.span(floor=1.6, cap=3.0), rate_func=linear)
        self.hold(ambient=lambda rt: [sweep_band(steps, rt, color=PANEL, lap=1.8, peak=0.6)])

        self.voice(VO["r5"])
        ax, ax2 = A["total"], A["total_retry"]
        line = DashedLine(P(ax, 0), P(ax, 1.0), dash_length=0.1).set_stroke(AGENT_C, 4).set_z_index(3)
        line2 = DashedLine(P(ax2, 0), P(ax2, 1.0), dash_length=0.1).set_stroke(AGENT_C, 4).set_z_index(3)
        tag1 = lbl("agent", fs=20, color=AGENT_C, weight="BOLD").next_to(line, UP, buff=0.04)
        tag2 = lbl("agent + retry", fs=20, color=AGENT_C, weight="BOLD")
        tag2.move_to([line2.get_center()[0] - 0.08 - tag2.width / 2, tag1.get_center()[1], 0])  # ends at its line: clear of "whole paper"
        assert tag2.get_right()[0] < names[0].body.get_left()[0] - 0.15 and tag2.body.get_top()[1] < 2.62, (
            tag2.get_right(), names[0].body.get_left(), tag2.body.get_top())
        assert tag2.get_left()[0] > tag1.get_right()[0] + 0.3
        self.cue("The agent sits in the middle")
        self.play(FadeOut(steps), Create(line), FadeIn(tag1, shift=DOWN * 0.08), run_time=0.8)  # its tokens, whatever it finds
        self.cue("six times a top three", ambient=lambda rt: [sweep_band(line, rt, color=AGENT_C, lap=1.2, peak=0.2)])
        self.play(Indicate(dots[3], color=deep(PICK_C, 0.4), scale_factor=1.6), run_time=0.7)
        rider = dot(AGENT_C, r=0.11).move_to(P(ax, 0.5)).set_z_index(6)
        self.cue("could land anywhere")
        self.play(FadeIn(rider, scale=0.5), run_time=0.3)
        self.play(rider.animate(rate_func=there_and_back).move_to(P(ax, 0.06)), run_time=0.9)
        self.play(rider.animate(rate_func=there_and_back).move_to(P(ax, 0.97)), run_time=self.span("With one retry", floor=0.9, cap=1.8))
        self.cue("With one retry")
        ghost = line.copy()
        self.play(FadeOut(rider), ghost.animate.move_to(line2), line.animate.set_stroke(mix(AGENT_C, BG, 0.55)),
                  tag1.animate.set_color(mix(AGENT_C, BG, 0.45)), FadeIn(tag2, shift=RIGHT * 0.2), run_time=0.9)
        self.remove(ghost)
        self.add(line2)
        self.cue("four fifths of the whole paper", ambient=lambda rt: [sweep_band(line2, rt, color=AGENT_C, lap=1.2, peak=0.2)])
        self.play(Indicate(whole, color=deep(TOK_C, 0.3), scale_factor=1.6), run_time=0.7)
        self.hold(ambient=lambda rt: [Throb(whole, rt, amp=0.2)])

        self.voice(VO["r6"])
        spread = [(c["tokens"] + q_t, c["recall"]) for c in F["curve_sections"]]
        c_many = DashedVMobject(pl.polyline([(0, 0)] + spread, deep(PICK_C, 0.25), 4), num_dashes=70).set_z_index(2)
        sw = DashedLine([0, 0, 0], [0.5, 0, 0], dash_length=0.08).set_stroke(deep(PICK_C, 0.25), 4)
        row = VGroup(sw, lbl("answer in several sections", fs=19).next_to(sw, RIGHT, buff=0.16))
        all_q = VGroup(leg[0][0].copy(), lbl("all questions", fs=19).next_to(leg[0][0], RIGHT, buff=0.16))
        # the legend now compares questions, not retrievers: it moves to the empty lower right
        for k, r_ in enumerate((all_q, row)):
            r_.move_to(P(1900, 0) + UP * (pl.h * 0.375 + 0.21 - 0.42 * k), aligned_edge=LEFT)
        assert row.get_right()[0] < 6.72
        self.cue("the average question", ambient=lambda rt: [Throb(whole, rt, amp=0.2)])
        self.play(FadeOut(VGroup(c_plain, c_filt, leg, line, line2, tag1, tag2)), FadeIn(all_q),
                  Indicate(c_head, color=deep(PICK_C, 0.3), scale_factor=1.0), run_time=0.8)
        self.cue("It sags")
        self.play(Create(c_many, rate_func=linear), FadeIn(row), run_time=1.4)
        self.settle(ambient=lambda rt: [sweep_band(row, rt, lap=1.6, peak=0.15)])
        self.wipe()

    # ---- 5 · When does an agent earn it? --------------------------------------------- #
    def scene_boundary(self):
        self.header("When does an agent earn it?", AGENT_C)

        def side(ex, x_left, head_w, named, fs):
            sk = Skeleton(ex, tiles_w=2.6, head_w=head_w, row_h=0.28, tile_h=0.18, fs=fs)
            for s, h in enumerate(sk.heads):
                if ex["sections"][s]["path"][-1] not in named:  # only the sections that hold evidence are named
                    bar = Rectangle(width=0.25 + 0.03 * len(ex["sections"][s]["path"][-1]), height=0.07, stroke_width=0,
                                    fill_color=mix(PANEL, INK, 0.35), fill_opacity=1)
                    bar.move_to(h.body.get_left() + RIGHT * bar.width / 2)
                    bar.set_y(h.get_center()[1])
                    h.become(bar)
                    h.body = bar
            put(sk, x_left, 0)
            sk.shift(UP * (1.08 - sk.heads[0].get_center()[1]))
            sh = card(sk, pad=0.3)
            for i in ex["gold"]:
                sk.tiles[i].set_fill(EVID_C)
            rings = VGroup(*[outline(sk.tiles[i], PICK_C, buff=0.03, sw=2.6) for i in ex["rank"]["headings"][:5]])
            q = query_pill(ex["question"], fs=16, max_w=sh.sheet.width)
            q.shift(np.array([sh.sheet.get_left()[0], sh.sheet.get_top()[1] + 0.2, 0]) - q.box.get_corner(DL))
            return sk, sh, rings, q

        NER, FSA = "Named-Entity Recognition in Twitter", "Fine-grained Sentiment Analysis"
        L, Lsh, Lr, Lq = side(EX, -6.3, 1.25, {"Corpora"}, 17)
        R, Rsh, Rr, Rq = side(EX2, -1.2, 3.55, {NER, FSA}, 16)
        assert all(R.heads[s].get_right()[0] < R.rows[s].get_left()[0] - 0.12 for s in range(len(R.rows)))
        assert Lsh.sheet.get_right()[0] < Rsh.sheet.get_left()[0] - 0.3 and Rsh.sheet.get_right()[0] < 6.72
        assert Rq.box.width <= Rsh.sheet.width + 1e-6 and Lq.box.width <= Lsh.sheet.width + 1e-6  # each question fits its card
        assert max(Lq.get_top()[1], Rq.get_top()[1]) < 2.62

        # recall of five paragraphs, by what the answer needs
        rows = [("one paragraph", SH["one"]), ("several, one section", SH["one-section"]), ("several sections", SH["sections"])]
        BY = [-2.1, -2.72, -3.34]
        BX, BU = -3.75, 4.0
        assert min(Lsh.sheet.get_bottom()[1], Rsh.sheet.get_bottom()[1]) > BY[0] + 0.21 + 0.25
        r_names = [put(lbl(n, fs=21), -6.5, y) for (n, _), y in zip(rows, BY)]
        r_bars = [hbar(d["recall5"], BU, PICK_C, h=0.42).shift([BX, y, 0]) for (_, d), y in zip(rows, BY)]
        r_vals, r_counts = [], []
        for b, (_, d), y in zip(r_bars, rows, BY):
            v = lbl(f"{d['recall5'] * 100:.0f}%", fs=21, color=INK, weight="BOLD")
            v.move_to([b.get_right()[0] + 0.14 + v.width / 2, y, 0])
            c = lbl(f"{d['questions']} questions", fs=19, color=MUTED)
            c.move_to([BX + BU * 0.67 + 1.25 + c.width / 2, y, 0])  # one column, clear of the longest bar's value
            r_vals.append(v)
            r_counts.append(c)
        assert r_names[1].get_right()[0] < BX - 0.15 and max(c.get_right()[0] for c in r_counts) < 6.72
        assert all(v.get_right()[0] < c.get_left()[0] - 0.2 for v, c in zip(r_vals, r_counts))

        got_i, miss_i = 14, 23
        a, b = R.tiles[got_i], R.tiles[miss_i]
        # the agent's hop: from what was found, a new query (plum) goes out round the right of the paper and
        # comes back into the paragraph the first search missed
        lane_x = Rsh.sheet.get_right()[0] - 0.12
        assert lane_x > max(r.get_right()[0] for r in R.rows) + 0.1
        half_gap = (0.28 - 0.18) / 2  # the free lane between two rows of tiles
        # a trail without an arrowhead (a head would sit on the tiles below): the moving query shows the way
        hop = VGroup(elbow(a.get_top(), [a.get_center()[0], a.get_top()[1] + half_gap, 0], [lane_x, a.get_top()[1] + half_gap, 0],
                           [lane_x, b.get_bottom()[1] - half_gap, 0], [b.get_center()[0], b.get_bottom()[1] - half_gap, 0],
                           b.get_bottom(), color=AGENT_C, sw=3, tip=False))

        probe = blank_query(w=0.62, h=0.22).set_z_index(6)

        self.voice(VO["b1"])
        self.play(FadeIn(Lq), FadeIn(Lsh), FadeIn(L), run_time=0.6)
        self.play(FadeIn(Rq), FadeIn(Rsh), FadeIn(R), run_time=0.6)
        self.cue("When the answer needs", ambient=lambda rt: [pulse_fill([L.tiles[GOLD_I]], EVID_C, rt, k=0.3)])
        self.play(Indicate(VGroup(a, b), color=deep(EVID_C, 0.3), scale_factor=1.15), run_time=0.8)
        self.hold(ambient=lambda rt: [pulse_fill([a, b], EVID_C, rt, k=0.3)])

        self.voice(VO["b2"])
        self.cue("Give it five paragraphs")
        self.play(LaggedStart(*[Create(r) for r in [*Lr, *Rr]], lag_ratio=0.08), run_time=1.0)
        self.cue("Eighty percent")
        self.play(FadeIn(r_names[0]), FadeIn(r_counts[0]), run_time=0.5)
        self.cue("sixty seven percent", ambient=lambda rt: [sweep_band(r_counts[0], rt, lap=1.4)])
        self.play(GrowFromEdge(r_bars[0], LEFT), Indicate(L.tiles[GOLD_I], color=deep(EVID_C, 0.3), scale_factor=1.3), run_time=0.7)
        self.play(FadeIn(r_vals[0]), run_time=0.3)
        self.cue("from one section", ambient=lambda rt: [pulse_fill([r_bars[0]], PICK_C, rt, k=0.25)])
        self.play(FadeIn(r_names[1]), FadeIn(r_counts[1]), GrowFromEdge(r_bars[1], LEFT), run_time=0.7)
        self.play(FadeIn(r_vals[1]), run_time=0.3)
        self.cue("From several sections", ambient=lambda rt: [pulse_fill([r_bars[1]], PICK_C, rt, k=0.25)])
        hole = DashedVMobject(outline(b, EVID_C, buff=0.06, sw=3), num_dashes=16)
        self.play(FadeIn(r_names[2]), FadeIn(r_counts[2]), GrowFromEdge(r_bars[2], LEFT), Create(hole), run_time=0.7)
        self.play(FadeIn(r_vals[2]), run_time=0.3)
        self.hold(ambient=lambda rt: [pulse_fill([b], EVID_C, rt, k=0.35)])

        self.voice(VO["b3"])
        self.cue("piece together claims")
        self.play(Indicate(a, color=deep(EVID_C, 0.3), scale_factor=1.3), run_time=0.6)
        self.play(Indicate(b, color=deep(EVID_C, 0.3), scale_factor=1.3), run_time=0.6)
        self.cue("invent the search terms")
        probe.move_to(a)
        self.play(FadeIn(probe, scale=0.4), run_time=0.4)
        rt_hop = self.span(floor=1.2, cap=2.4)
        self.play(MoveAlongPath(probe, hop[0]), Create(hop), run_time=rt_hop, rate_func=linear)
        self.hold(ambient=lambda rt: [Throb(probe, rt, amp=0.12)])

        self.voice(VO["b4"])
        self.cue("earn its keep")
        found = outline(b, AGENT_C, buff=0.04, sw=3.2)
        self.play(FadeOut(hole), FadeOut(probe, scale=0.5), Create(found), Indicate(b, color=deep(EVID_C, 0.3), scale_factor=1.3),
                  run_time=0.7)
        self.cue("As a fallback", ambient=lambda rt: [sweep_band(hop, rt, color=deep(AGENT_C, 0.3), lap=1.6)])
        self.play(Indicate(hop, color=deep(AGENT_C, 0.3), scale_factor=1.0), run_time=0.6)
        self.settle(ambient=lambda rt: [pulse_fill([b], EVID_C, rt, k=0.3)])
        self.wipe()

    # ---- 6 · Which comes first? ------------------------------------------------------ #
    def scene_rule(self):
        self.header("Which comes first?", EVID_C)
        sk = Skeleton(EX, tiles_w=3.3, head_w=0.6, row_h=0.42, tile_h=0.26, fs=17, names=False)
        heads = VGroup(*[Rectangle(width=0.7, height=0.1, stroke_width=0, fill_color=mix(PANEL, INK, 0.75), fill_opacity=1)
                         .move_to([0.35, sk.row_y[s], 0]) for s in range(len(sk.rows))])
        assert heads.get_right()[0] < sk.x_tiles - 0.15
        unders = sk.caps()  # every paragraph carries its heading
        st1 = VGroup(heads, *sk.rows, unders)
        st1.move_to([-4.35, -0.65, 0])
        c1 = card(st1, pad=0.3)
        # the three slots, filled
        ws = [EX["tokens"][i] * 0.011 for i in TOP3]
        st2 = VGroup()
        for k, (w, i) in enumerate(zip(ws, TOP3)):
            slot = RoundedRectangle(width=2.9, height=0.56, corner_radius=0.1, stroke_color=QUIET_C, stroke_width=2,
                                    fill_color=PANEL, fill_opacity=1.0).move_to([0, -0.8 * k, 0])
            t = tile(w, 0.38, PICK_C).move_to([slot.get_left()[0] + 0.14 + w / 2, -0.8 * k, 0])
            st2.add(VGroup(slot, t))
        st2.move_to([0.75, -0.65, 0])
        # the agent, small: a rewrite fanning out
        rw = Model("agent", fs=24, h=0.76).at(3.75, -0.65)
        mini = VGroup(*[blank_query(w=0.85, h=0.3).move_to([5.75, 0.15 - 0.4 * j, 0]) for j in range(SUBS)])
        mfan = VGroup(*[Line(rw.box.get_right() + RIGHT * 0.05, m.get_left() + LEFT * 0.05).set_stroke(AGENT_C, 2.5) for m in mini])
        st3 = VGroup(rw, mfan, mini)
        assert mini.get_right()[0] < 6.7 and c1.sheet.get_left()[0] > -6.75 and c1.sheet.get_right()[0] < st2.get_left()[0] - 0.8
        assert st2.get_right()[0] < rw.box.get_left()[0] - 0.7
        a12 = arr(c1.sheet.get_right(), st2.get_left(), color=MUTED, sw=4, buff=0.15)
        a23 = DashedLine(st2.get_right() + RIGHT * 0.15, rw.box.get_left() + LEFT * 0.16, dash_length=0.1).set_stroke(AGENT_C, 4)
        head23 = Triangle(fill_color=AGENT_C, fill_opacity=1, stroke_width=0).scale(0.11).rotate(-PI / 2)
        head23.move_to(rw.box.get_left() + LEFT * 0.12)
        nums = VGroup()
        for k, m in enumerate((c1.sheet, st2, rw.box)):
            c = Circle(radius=0.3, stroke_width=0, fill_color=[PICK_C, PICK_C, AGENT_C][k], fill_opacity=1)
            t = lbl(str(k + 1), fs=26, color=PANEL, weight="BOLD").move_to(c)
            nums.add(VGroup(c, t).move_to([m.get_center()[0], 2.05, 0]))
        assert nums.get_bottom()[1] > c1.sheet.get_top()[1] + 0.2
        miss = make_cross(BAD, sw=6, scale=0.42).move_to(a23.get_start() + RIGHT * 0.25)  # on the branch: it opens on a miss

        self.voice(VO["z1"])
        self.cue("Structure first")
        self.play(FadeIn(nums[0], scale=0.6), FadeIn(c1), FadeIn(st1), run_time=0.7)
        self.cue("Top k second")
        self.play(GrowArrow(a12), FadeIn(nums[1], scale=0.6), LaggedStart(*[FadeIn(s, shift=RIGHT * 0.15) for s in st2], lag_ratio=0.2),
                  run_time=0.8)
        self.cue("only when one search")
        self.play(Create(miss), run_time=0.4)
        self.play(Create(a23), FadeIn(head23), FadeIn(nums[2], scale=0.6), FadeIn(st3, shift=LEFT * 0.1), run_time=0.8)
        track = Line(a23.get_start(), a23.get_end())  # a dashed line has no path of its own: the dot runs along this one
        self.settle(ambient=lambda rt: [Travel(glow_dot(AGENT_C, r=0.07).set_z_index(5), track, run_time=rt, rate_func=linear)])
        # the rule stays on screen a little longer: it is what the film leaves behind
        if not self.pace.quick:
            self.play(*throbs(list(nums), 2.5, amp=0.08), run_time=2.5)
        self.wipe()


SUBS, PER, FINAL = A["sub"], A["per"], A["final"]


class _Scene(_Common, ExplainerScene):
    pass


class Intro(_Scene):
    def construct(self):
        self.play_intro()


class Cheat(_Scene):
    def construct(self):
        self.scene_cheat()


class Outro(_Scene):
    def construct(self):
        self.play_outro()


class Agent(_Scene):
    def construct(self):
        self.scene_agent()


class Structure(_Scene):
    def construct(self):
        self.scene_structure()


class Curve(_Scene):
    def construct(self):
        self.scene_curve()


class Boundary(_Scene):
    def construct(self):
        self.scene_boundary()


class Rule(_Scene):
    def construct(self):
        self.scene_rule()
