"""Opus 5.6 is available. I am impressed.

What Anthropic's new model can do, told from its own announcement (21 December 2026): the
numbers of its benchmark tables and charts, and its own footage, played inside the film.
The thread: Opus 5.6 scores above Fable 5.2, a model of the tier Anthropic places above Opus.

A narrated film in the house look: a view is its title (a question) and its picture, on one
flat warm page. Names, numbers and Anthropic's own footage are picture; sentences are not.
No caption, no source line, no subtitle: the voice carries the explanation, the README the
sources.

STORYBOARD (narrated: the voice sets the length of every beat)

    view (its title)          hero visual (fills the frame)                  what moves
    How much better?          ten benchmarks as rows on one score axis,      the old Opus lands as grey dots; the new one slides out of
                              three dots a row                               them in clay; Fable arrives in blue, behind the clay on
                                                                             every row; one outsider leads on one row
    At what cost?             score against cost per task (log), one dot     Fable's curve climbs to its best; the new Opus appears above
                              per effort level                               it, far to the left; the gap in cost is measured; the same
                                                                             axes then take the general index
    Can it engineer?          two screens, Anthropic's footage: the same     both clips run in step through parts, circuit, board, a
                              circuit board motor by both Opus models        change of requirements, seventy checks; five runs fill
    Can it use a computer?    two screens: a jigsaw solved with the mouse,   the puzzle assembles on one side and stalls on the other;
                              then the Golden Gate Bridge built in Blender   the bridge goes from dawn to night
    What can it make?         one wide screen: a zoom from forest to atom,   each clip plays on the word that names it
                              a pancake commercial, slow motion, four apps
    And Sonnet 5.6?           prices as bars; 1,048 edits as squares; an     the bars halve; the squares fill, 44 stay out on one side;
                              audit as two bars; one screen                  the clip finds two-pixel mismatches
    What will it not do?      a request, the classifier, two models and the  five subjects line up; their request is turned away from the
                              model it would have helped to build            new Opus and answered by the old one
    (no title)                the cost chart again, two curves               the clay curve draws above the blue one

Persistent motif: two models side by side, the same job for both; the new Opus always clay,
Fable always blue, the previous generation a neutral. Five dots are five runs.
Real data: ``facts.json``, written by ``bake.py`` from Anthropic's pages (tables, the rows
behind the charts, the sentences quoted). Every number said or shown is asserted below.
The clips are Anthropic's, in the git-ignored ``data/clips`` (``bake.py --fetch``).

    ./render.sh scores --quick --check      # one scene, 480p, edge scan + contact sheet
    ./render.sh full -q h                   # the film (1080p60)
Pacing knobs: OP_QUICK, OP_DELAY, OP_READ; OP_VOICE=0 ignores the recorded voice.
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
VOICE = load_voice(HERE / "narration" / "voice.json", "OP")
F = json.loads((HERE / "facts.json").read_text())
CLIPS = HERE / "data" / "clips"

# ---- the numbers (all from facts.json; every one that is said or shown is asserted) ---- #
NEW, OLD, FAB = "Opus 5.6", "Opus 5.5", "Fable 5.2"
BY_NAME = {r["name"]: r for r in F["board"]}
# the ten benchmarks where the page lists Fable 5.2: the label on screen, the page's category, its name
ROWS = [
    ("Coding", "Agentic coding", "FrontierCode 2.0 Main"),
    ("Coding, in a terminal", "Agentic coding", "Terminal-Bench 4.1"),
    ("Scientific research", "Agentic scientific research", "Terminal-Bench-Science 0.1"),
    ("General intelligence", "General intelligence", "AA Intelligence Index v5.1"),
    ("Business workflows", "Business workflows", "AutomationBench 1.5"),
    ("Healthcare", "Healthcare", "HealthBench Professional (AA, raw)"),
    ("Visual reasoning", "Visual reasoning", "BenchCAD 2.1 (with tools)"),
    ("Robotics", "Robotics", "RoboDojo Sim"),
    ("Materials science", "Computational materials science", "Internal benchmark"),
    ("Legal work", "Legal work", "Harvey LAB 2.0 (Elo)"),
]


def score(label, model):
    name = next(n for lab, _, n in ROWS if lab == label)
    c = BY_NAME[name]["cells"].get(model)
    return None if c is None else c["value"]


assert len(F["board"]) == 11 and len(ROWS) == 10  # "ten of the benchmarks Anthropic published"
for _lab, _cat, _name in ROWS:
    assert BY_NAME[_name]["category"] == _cat, _name
    assert BY_NAME[_name]["cells"][FAB]["note"] == "" or "effort" in BY_NAME[_name]["cells"][FAB]["note"], _name  # it is Fable's own score
    assert score(_lab, NEW) > score(_lab, FAB), _lab  # "ahead of it on every row"
    assert score(_lab, NEW) > score(_lab, OLD), _lab
# the eleventh row is not on the board: its Fable column holds another model
assert "Mythos" in BY_NAME["CVE Rediscovery"]["cells"][FAB]["note"]
assert (round(score("Robotics", OLD)), round(score("Robotics", NEW))) == (39, 82)  # "from thirty nine percent to eighty two"
assert "RoboDojo Sim" in BY_NAME  # "Robotics, in simulation"
assert F["source"]["fable"]["published"].startswith("Jun") and "sit above our Opus class" in F["quotes"]["tier"]  # "introduced in June ... placed above Opus"
LEADS = {lab: score(lab, NEW) - score(lab, FAB) for lab, _, _ in ROWS if lab != "Legal work"}  # in points (the Elo row apart)
THIN = sorted(LEADS, key=LEADS.get)[:2]  # "some of those leads are small"
assert THIN == ["Materials science", "General intelligence"] and max(LEADS[r] for r in THIN) <= 3.0 and max(LEADS.values()) >= 17
assert (round(score("Visual reasoning", OLD)), round(score("Visual reasoning", NEW))) == (65, 91)  # "from sixty five to ninety one"
# "It does not win everywhere ... Gemini four Neon still leads": the only row, of all eleven, where a listed model is ahead
_ahead = [(r["name"], m) for r in F["board"] for m, c in r["cells"].items()
          if c and m != NEW and c["value"] > r["cells"][NEW]["value"]]
assert _ahead == [("AutomationBench 1.5", "Gemini 4 Neon")], _ahead
NEON = BY_NAME["AutomationBench 1.5"]["cells"]["Gemini 4 Neon"]["value"]

FC = F["charts"]["frontiercode"]["series"]
AA = F["charts"]["aa"]["series"]
EFFORTS = ["Low", "Med", "High", "Xhigh", "Max"]
for _s in ("opus56", "opus55", "fable52"):
    assert [p["effort"] for p in FC[_s]] == EFFORTS and [p["effort"] for p in AA[_s]] == EFFORTS
FC_FAB_BEST = max(FC["fable52"], key=lambda p: p["score"])
FC_NEW_LOW = FC["opus56"][0]
assert round(FC_FAB_BEST["score"]) == 50 and round(FC_FAB_BEST["cost"]) == 14  # "peaks at fifty percent, for fourteen dollars a task"
assert all(a["cost"] < b["cost"] for a, b in zip(FC["fable52"], FC["fable52"][1:]))  # "as you spend more"
assert round(FC_NEW_LOW["score"]) == 56 and f'{FC_NEW_LOW["cost"]:.2f}' == "1.28"  # "fifty six. For one dollar twenty eight"
assert FC_NEW_LOW["score"] > FC_FAB_BEST["score"]  # "already" above Fable's best
FC_RATIO = FC_FAB_BEST["cost"] / FC_NEW_LOW["cost"]
assert round(FC_RATIO) == 11  # "one eleventh of the cost"
AA_FAB_BEST = max(AA["fable52"], key=lambda p: p["score"])
AA_NEW_SAME = next(p for p in AA["opus56"] if p["score"] >= AA_FAB_BEST["score"])  # the cheapest setting that matches it
AA_NEW_BEST = max(AA["opus56"], key=lambda p: p["score"])
assert AA_FAB_BEST["score"] == 62 and AA_NEW_SAME["score"] == 62 and AA_NEW_BEST["score"] == 65  # "sixty two", "matches it", "goes higher"
AA_RATIO = AA_FAB_BEST["cost"] / AA_NEW_SAME["cost"]
assert 7.5 < AA_RATIO < 8.5  # "about an eighth of the cost"
assert "our estimates from Artificial Analysis" in F["quotes"]["aa_costs"]  # "by Anthropic's estimate"
# "A cheaper model": at every effort level, on both charts, a task costs less on the new Opus than on Fable
assert all(a["cost"] < b["cost"] for ch in (FC, AA) for a, b in zip(ch["opus56"], ch["fable52"]))
assert FC_NEW_LOW["cost"] == min(q["cost"] for q in FC["opus56"])  # "on its cheapest setting"
assert FC["opus56"][3]["cost"] > 2 * FC_NEW_LOW["cost"]  # "the expensive ones" (the table's setting against the cheapest)
# "at the top effort settings": on each charted benchmark, the table's score is the chart's at one of its two highest levels
for _row, _chart in (("FrontierCode 2.0 Main", "frontiercode"), ("AA Intelligence Index v5.1", "aa"), ("Internal benchmark", "materials")):
    assert BY_NAME[_row]["cells"][NEW]["value"] in [q["score"] for q in F["charts"][_chart]["series"]["opus56"][3:]], _row
assert FC["fable52"][-1]["score"] < FC_FAB_BEST["score"]  # "then tops out": Fable's dearest setting scores under its best
assert sorted(LEADS.values())[1] <= 3.0 < sorted(LEADS.values())[2]  # "two of those leads are three points or less"
Q = F["quotes"]
assert "Sonnet 5.5" in Q["sonnet_audit"] and "per token" in Q["sonnet_half"]  # "more dependable than Sonnet five point five", "per token"
assert "pretraining research" in Q["block_trained"] and "unpopular" in Q["unpopular"]  # "know less about pretraining research", "had said it would"
# "For the same cost, the old Opus sits far below": the two curves cover the same costs, and the old one's best is under the new one's worst
assert FC["opus55"][-1]["cost"] > FC["opus56"][0]["cost"] and FC["opus55"][0]["cost"] < FC["opus56"][-1]["cost"]
assert max(p["score"] for p in FC["opus55"]) < min(p["score"] for p in FC["opus56"]) - 8
assert "three of five attempts" in Q["circuit_56"] and "never passed all the checks" in Q["circuit_55"]
assert "all five runs in 13–17 minutes" in Q["jigsaw"] and "did not finish any" in Q["jigsaw"]
assert "20-second commercial" in Q["syrup"] and "five different design directions" in Q["bakery"] and "12 everyday controls" in Q["controls"]
assert "half as much per token" in Q["sonnet_half"]
EDITS, MISSED = 1048, 44
assert "all 1,048 edits correct; Sonnet 5.5 missed 44" in Q["sonnet_edits"]
assert "540 pages" in Q["sonnet_audit"] and "94% of planted errors, compared with just 65%" in Q["sonnet_audit"]
assert "two pixels" in Q["sonnet_bugs"]
assert "$4 per million input tokens and $20 per million output tokens" in Q["price"] and "$2 per million input tokens and $10" in Q["price"]
assert "pretraining data, tokenizers, architectures, optimizers, and scaling" in Q["block_what"]
assert "fewer than 0.1% of sessions" in Q["block_share"] and "Opus 5.5" in Q["block_reroute"] and "notice" in Q["block_notice"]
assert "four areas" in F["safeguards_alt"]  # "steps aside in four fields"
FIELDS = ("Cybersecurity", "Biology", "Cryptanalysis", "LLM pretraining research")  # the diagram's own names, in its order
assert all(n in F["safeguards_alt"] for n in FIELDS)
assert "in our apps" in Q["block_apps"] and "false positives" in Q["block_false"] and "unrelated work" in Q["unrelated"]  # "in Anthropic's apps", "some it should not"
assert "limit what they know" in Q["block_trained"]  # "trained to know less about these subjects"
assert "criticism" in Q["block_criticism"] and "unpopular" in Q["unpopular"]  # "public criticism, which Anthropic says it expected"
assert "sped up" in Q["circuit_video"] and "drawings, rules" in Q["circuit_from"]  # "videos of the work, sped up", "from Anthropic's drawings and rules"
assert "Asked to build" in Q["syrup_ask"] and "from scratch" in Q["syrup"]  # "it was asked to ... It built both from scratch"
assert "wrote simulations and used 3D software" in Q["slowmo_how"] and "app prototype" in Q["whiteboard"]

# ---- the script ------------------------------------------------------------------------ #
# As it would be handed to a narrator. Written for the ear: short sentences, contractions, one
# idea a breath. In brackets, a delivery cue where the tone turns; in parentheses, how to say a
# name that is easy to get wrong. Neither is said (``VO`` below is the same text without them),
# and the local voice cannot act on a cue: they are there for a human read, and for
# VOICEOVER.md. Pauses are not written here either. A full stop is 0.6 s; a new line is a beat
# (about 0.85 s), and the film takes its breath there: that is why the lines are short.
SCRIPT = {
    "intro": ("[dry, a little amused] A cheaper model just beat the one above it. [level] Opus five point six is out. "
              "In Anthropic's (an-THROP-ik's) own numbers, it scores above Fable, a model from the tier they placed above Opus. "
              "[pleased] I'm impressed."),
    "k1": "[brisk] Ten benchmarks, straight from Anthropic's table. From coding to robotics. First, the old Opus.",
    "k2": ("[picking up] Now the new one. Robotics, in simulation, jumps from thirty nine percent to eighty two. "
           "Visual reasoning, from sixty five to ninety one."),
    "k3": "[curious] Beating the old Opus is one thing. The real test is Fable five point two.",
    "k3b": "[explaining] The first Fable came out in June as a Mythos (MITH-oss) class model, the tier Anthropic placed above Opus.",
    "k4": "[quietly impressed] And the new Opus is ahead of it. On every row.",
    "k4b": "[level] Two of those leads are three points or less, and the table has no error bars.",
    "k5": "[dry wit] It doesn't win everything. On business workflows, Gemini (JEM-in-eye) four Neon is still in front.",
    "c1": "[leaning in] One catch. Those scores are at the top effort settings, the expensive ones.",
    "c1b": "[practical] So take the coding benchmark, and plot score against cost per task. Each dot is an effort level.",
    "c2": "Fable gets better as you spend more, then tops out. Fifty percent, for fourteen dollars a task.",
    "c3": "[slower] Now Opus five point six, on its cheapest setting.",
    "c3b": "[letting it land] Fifty six percent. For a dollar twenty eight.",
    "c4": "[impressed] Its cheapest setting beats Fable's best. At one eleventh of the cost.",
    "c5": "[aside] Spend the same on the old Opus, and you land far below.",
    "c6": ("[brisk] Similar story on the general intelligence index. Fable's best is sixty two. "
           "The new Opus matches it for about an eighth of the cost, by Anthropic's estimate."),
    "c6b": "[light] Then it keeps going.",
    "e1": ("[warm] Enough charts. Anthropic also published videos of the work, sped up. "
           "First job, a circuit board that's also an electric motor."),
    "e2": ("Each model starts from Anthropic's drawings and rules, with feedback along the way. "
           "It picks the parts, draws the circuit, lays out the board."),
    "e3": "[a beat of trouble] Then the requirements change, and the board has to be reworked.",
    "e4": ("[the verdict] At the end, seventy automated checks, in simulation. The old Opus never passed them all. "
           "The new one passed every check, in three runs out of five."),
    "u1": ("[playful] Now take the code away. A jigsaw puzzle, solved the way you'd solve it. "
           "Look at the screen, move the mouse, one piece at a time."),
    "u2": ("The new Opus finished in all five runs, in thirteen to seventeen minutes. "
           "[dry] In this run, the old one was stopped at twenty four pieces. Out of a hundred and forty four."),
    "u3": "Same rule in Blender, a three D program. Mouse and keyboard, nothing else. The job is the Golden Gate Bridge.",
    "u4a": "[soft] Dawn.",
    "u4b": "Then midday.",
    "u4c": "Sunset.",
    "u4d": "[hushed] And night.",
    "v1": "[wonder] This is one continuous zoom. From above a redwood forest, down to the atoms inside a needle.",
    "v2": ("[matter of fact] Opus isn't an image model, or a video model. So it made this the way a programmer would. "
           "It wrote software that draws it."),
    "v3": "[amused] This one's a pancake commercial. Anthropic asked for a fluid simulator and a renderer. Opus built both from scratch.",
    "v4": ("And slow motion, from simulations it wrote and a three D program. "
           "A water balloon bursting. A match catching fire. Popcorn popping."),
    "v5": ("[brisk] It builds things people can use, too. A garden planner inside a spreadsheet. Five designs for one bakery. "
           "A whiteboard sketch, turned into an app prototype. Twelve interface controls, rethought."),
    "n1": "[lighter] Then there's Sonnet (SON-it) five point six, the everyday model. Per token, it costs half as much as Opus.",
    "n2": ("It's more dependable than Sonnet five point five on high volume work. Take one thousand and forty eight edits to a slide deck. "
           "It got every one right. The previous Sonnet missed forty four."),
    "n3": ("Or an audit. Five hundred and forty pages, with errors planted in them. It found ninety four percent. "
           "The previous Sonnet found sixty five."),
    "n4": "And it checks an app against its design, down to two pixels.",
    "b1": "[serious] Opus five point six steps aside in four fields.",
    "b1b": ("One is research on pretraining large language models. "
            "That means training data, tokenizers (TOH-ken-eye-zers), architectures, optimizers, and scaling."),
    "b2": "A classifier catches those requests. [dry] It also catches some it shouldn't.",
    "b2b": ("In Anthropic's apps, it hands them to Opus five point five, and you get a notice. "
            "Anthropic estimates that's fewer than one session in a thousand."),
    "b3": "It was also trained to know less about pretraining research.",
    "b3b": ("[explaining] One of Anthropic's reasons is that a model good at improving models "
            "could be used to build new ones with no safeguards."),
    "b4": "[flat] The decision has drawn criticism. Anthropic had said it would.",
    "z1": ("[summing up] So. In Anthropic's numbers, a model from the tier above just got beaten from below, "
           "at a fraction of the cost. [warm] I'm impressed."),
    "outro": "Thanks for watching.",
}


def _said(line):
    """A line of the script as it is said: without its delivery cues and its phonetic spellings."""
    text = re.sub(r"\[[^\]]*\]|\([^)]*\)", " ", line)
    return re.sub(r"\s+([.,?!])", r"\1", re.sub(r"\s+", " ", text)).strip()


VO = {key: _said(line) for key, line in SCRIPT.items()}
# No stock phrase, no dash, no digit: the voice reads words. No question the narrator asks only to answer it.
BANNED = ("game changer", "game-changer", "delve", "landscape", "let's dive", "dive in", "not just", "it's worth noting",
          "in today's", "revolution", "unleash", "seamless", "testament", "buckle up", "mind blowing", "mind-blowing",
          "here's the thing", "here's the kicker", "let's break", "imagine a world")
for _key, _text in VO.items():
    assert "—" not in _text and "–" not in _text and "--" not in _text and ";" not in _text and ":" not in _text, _key
    assert not re.search(r"\d", _text), (_key, "numbers are spelled out for the voice")
    assert not any(b in _text.lower() for b in BANNED), _key
    assert "?" not in _text and "[" not in _text and "(" not in _text, _key
assert max(len(x.split()) for t in VO.values() for x in re.split(r"(?<=[.!])\s+", t)) <= 24  # short sentences, for the ear


class _Common(NarratedMixin):
    pace = Pace.from_env("OP", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "Opus 5.6 is available."  # line one of the card; line two below (play_intro)
    TITLE2 = "I am impressed"
    RULE_COLOR = OPUS_C
    SCENES = ("scores", "cost", "engineer", "computer", "pictures", "sonnet", "block", "close")
    TRACE_ENV = "OP_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("OP_WPS", 2.7))
    VO_PAD = 0.6
    END_BREATH = 1.5

    # ---- house furniture ------------------------------------------------------------ #
    def section_header(self, label, color=GOLD):
        """The house header, its rule at one distance from the baseline whatever the
        letters (the shared one hangs it under the ink: a "p" or a "g" pushes it down)."""
        t = line_txt(label, fs=34, color=INK, weight="BOLD")
        house = Text(label, font_size=34, color=INK, weight="BOLD").to_corner(UL, buff=0.5)
        t.shift(house.get_corner(UL) - t.body.get_corner(UL))
        y = baseline_of(t) - 0.17
        rule = Line([t.body.get_left()[0], y, 0], [t.body.get_right()[0], y, 0]).set_stroke(color=color, width=3)
        return VGroup(t, rule)

    def cue(self, phrase, lead=0.3, ambient=None):
        """As the house ``cue``, but an ``ambient`` fills even a short wait: a clip that is
        playing must not stop for half a second."""
        left = self.until(phrase, lead)
        if self.pace.quick:
            left = min(left, 0.12)
        if left > 1.5 / config.frame_rate:
            if ambient is not None:
                self.play(*ambient(left))
            else:
                self.wait(left)

    def hold(self, extra=0.0, floor=0.3, ambient=None):
        left = max(floor, self._cap_need + extra - (self.renderer.time - self._cap_t0))
        if self.pace.quick:
            left = min(left, 0.3)
        if ambient is not None:
            self.play(*ambient(left))
        else:
            self.wait(left)

    def play_intro(self):
        """The title card: the title on two lines, its rule, the byline. The first line of
        the script is said over it."""
        l1 = Text(self.TITLE, font_size=62, color=INK, weight="BOLD")
        l2 = Text(self.TITLE2, font_size=44, color=INK)
        title = VGroup(l1, l2).arrange(DOWN, buff=0.34).move_to(UP * 0.55)
        line = rule_under(title, color=self.RULE_COLOR, pad=0.7)
        byline = Text(BYLINE, font_size=28, color=self.BYLINE_COLOR)
        byline.move_to([line.get_center()[0], line.get_bottom()[1] - 0.55, 0])
        # Until its second line is said the card is closed up: title, rule, byline, a finished card.
        # On "I am impressed" it opens and the second line takes its place.
        homes = [m.get_center().copy() for m in (l1, line, byline)]
        room = l1.get_bottom()[1] - l2.get_bottom()[1]  # what the second line adds to the block
        l1.shift(DOWN * room / 2)
        VGroup(line, byline).shift(UP * room / 2)
        self.voice(VO["intro"], at=1.5)
        self.play(Write(l1), Create(line), run_time=1.4)
        self.play(FadeIn(byline, shift=UP * 0.2), run_time=0.6)
        self.cue("I'm impressed", ambient=lambda rt: [pulse_stroke(line, rt, k=0.25, grow=1.25)])
        self.play(*[m.animate.move_to(q) for m, q in zip((l1, line, byline), homes)], FadeIn(l2, shift=UP * 0.1), run_time=0.6)
        self.hold(extra=1.3, ambient=lambda rt: [pulse_stroke(line, rt, k=0.25, grow=1.25)])
        self.play(FadeOut(VGroup(title, line, byline)), run_time=0.9)
        self.card_wait(0.3)

    def play_outro(self):
        """The house end card, plus one line the house look allows as an exception: the
        footage and the numbers are Anthropic's, and the credit is given where they are shown."""
        self.over_card(VO["outro"])
        self.card_wait(0.5)
        header = Text("Thank you for watching!", font_size=48, color=INK, weight="BOLD")
        line = rule_under(header, color=self.RULE_COLOR)
        byline = Text(BYLINE, font_size=28, color=self.BYLINE_COLOR)
        byline.move_to([line.get_center()[0], line.get_bottom()[1] - 0.55, 0])
        credit = Text("Footage and data: Anthropic", font_size=20, color=MUTED)
        credit.move_to([line.get_center()[0], byline.get_bottom()[1] - 0.5, 0])
        block = VGroup(header, line, byline, credit)
        block.shift(DOWN * block.get_center()[1])  # the card as a whole sits in the middle of the page
        self.play(Write(header), Create(line), run_time=1.6)
        self.read(0.7)
        self.play(FadeIn(byline, shift=UP * 0.3), run_time=1.0)
        self.play(FadeIn(credit), run_time=0.6)
        self.read(1.4)
        self.play(FadeOut(VGroup(header, line, byline, credit)), run_time=1.3)
        self.card_wait(0.5)

    def legend(self, names, y=3.33, right=6.62, fs=22, gap=0.55):
        """The models of a view, top right, on the title's line: each arrives with its marks."""
        tags = [tag(n, c, fs=fs) for n, c in names]
        x = right
        for t in reversed(tags):
            t.shift([x - t.get_right()[0], y - t.dot.get_center()[1], 0])
            x = t.get_left()[0] - gap
        return tags

    # ---- 1 · How much better? --------------------------------------------------------- #
    def board(self):
        """The scoreboard: ten benchmarks as rows on one score axis (20 to 100; the legal
        benchmark is an Elo and has its own), three dots a row. Built once per scene that
        shows it: ``Scores`` brings it in piece by piece, ``Cost`` starts from it."""
        X_LAB, X0, X1 = -3.35, -2.95, 5.75  # labels end here; the axis runs from 20 to 100
        LO, HI = 20.0, 100.0
        ELO_LO, ELO_HI = 1700.0, 2300.0
        PITCH = 0.46
        ys = [1.655 - PITCH * k for k in range(9)] + [-2.785]  # the same room above the first row as under the last

        def x_of(label, v):
            lo, hi = (ELO_LO, ELO_HI) if label == "Legal work" else (LO, HI)
            return X0 + (v - lo) / (hi - lo) * (X1 - X0)

        sheet = card(w=13.24, h=6.12).move_to([0, -0.56, 0])
        labels, tracks = [], VGroup()
        for (lab, _, _), y in zip(ROWS, ys):
            t = lbl(lab, fs=22)
            t.shift([X_LAB - t.body.get_right()[0], y - t.get_center()[1], 0])
            labels.append(t)
            tracks.add(Line([X0, y, 0], [X1, y, 0]).set_stroke(TRACK_C, 2))
        grid, ticks = VGroup(), VGroup()
        for v in (20, 40, 60, 80, 100):
            x = x_of("Coding", v)
            grid.add(Line([x, ys[0] + 0.3, 0], [x, ys[8] - 0.28, 0]).set_stroke(GRID_C, 1.5))
            ticks.add(lbl(str(v), fs=17, color=MUTED).move_to([x, ys[0] + 0.52, 0]))
        for v in (1800, 2000, 2200):
            x = x_of("Legal work", v)
            grid.add(Line([x, ys[9] + 0.26, 0], [x, ys[9] - 0.2, 0]).set_stroke(GRID_C, 1.5))
            ticks.add(lbl(f"{v:,}", fs=16, color=MUTED).move_to([x, ys[9] - 0.36, 0]))
        # the two scales say what they are: percent above, Elo points for the legal benchmark
        pct, elo = lbl("%", fs=17, color=MUTED), lbl("Elo", fs=16, color=MUTED)
        pct.shift([ticks[4].body.get_right()[0] + 0.04 - pct.body.get_left()[0], 0, 0])  # right after "100"
        elo.shift([X1 + 0.25 - elo.body.get_right()[0], 0, 0])  # at the end of its own axis
        align_baselines(ticks[4], pct)
        align_baselines(ticks[7], elo)
        assert elo.body.get_left()[0] > ticks[7].body.get_right()[0] + 0.3
        ticks.add(pct, elo)
        y_rule = (ys[8] + ys[9]) / 2
        rule = Line([-6.2, y_rule, 0], [6.2, y_rule, 0]).set_stroke(GRID_C, 1.5)  # the same inset on both sides of the card
        ink = VGroup(*[t.body for t in ticks])
        assert ink.get_bottom()[1] > sheet.sheet.get_bottom()[1] + 0.12 and ink.get_top()[1] < sheet.sheet.get_top()[1] - 0.12, (ink.get_bottom(), ink.get_top())
        assert min(t.body.get_left()[0] for t in labels) > sheet.sheet.get_left()[0] + 0.3

        def mark(model, color, z, r=0.105):
            return VGroup(*[dot(color, r=r).move_to([x_of(lab, score(lab, model)), y, 0]).set_z_index(z)
                            for (lab, _, _), y in zip(ROWS, ys)])

        # The previous Opus is the smaller dot: where Fable's score is the same to a few tenths (healthcare),
        # Fable's dot covers it whole, instead of leaving a sliver of grey beside it.
        old, fab, new = mark(OLD, OLD_C, 3, r=0.08), mark(FAB, FABLE_C, 4), mark(NEW, OPUS_C, 5)
        # what the new Opus gained on the old one, and its lead over Fable: two bars under the dots
        gains = VGroup(*[Line(o.get_center(), n.get_center()).set_stroke(tint(OPUS_C, 0.42), 7).set_z_index(2)
                         for o, n in zip(old, new)])
        leads = VGroup(*[Line(q.get_center(), n.get_center()).set_stroke(deep(OPUS_C, 0.15), 7).set_z_index(2.5)
                         for q, n in zip(fab, new)])
        legend = self.legend([("Opus 5.5", OLD_C), ("Opus 5.6", OPUS_C), ("Fable 5.2", FABLE_C)])
        return dict(sheet=sheet, labels=labels, tracks=tracks, grid=grid, ticks=ticks, rule=rule, old=old, fab=fab, new=new,
                    gains=gains, leads=leads, legend=legend, ys=ys, x_of=x_of, x1=X1)

    def scene_scores(self):
        self.header("How much better?", OPUS_C)
        bd = self.board()
        sheet, labels, tracks, grid, ticks, rule = bd["sheet"], bd["labels"], bd["tracks"], bd["grid"], bd["ticks"], bd["rule"]
        old, fab, new, gains, leads, ys, x_of, X1 = bd["old"], bd["fab"], bd["new"], bd["gains"], bd["leads"], bd["ys"], bd["x_of"], bd["x1"]
        leg_old, leg_new, leg_fab = bd["legend"]
        room = leg_fab.get_right()[0] - leg_new.get_right()[0]  # until Fable arrives, the two names sit at the right end
        VGroup(leg_old, leg_new).shift(RIGHT * room)

        self.voice(VO["k1"])
        self.play(FadeIn(sheet), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(t, shift=RIGHT * 0.12) for t in labels], lag_ratio=0.08),
                  FadeIn(tracks), FadeIn(grid), FadeIn(ticks), FadeIn(rule), run_time=1.3)
        hi = deep(OPUS_C, 0.25)

        def flash(m):  # a row's name darkens to clay on its word, and comes back
            return UpdateFromAlphaFunc(m, lambda mob, a: mob.set_color(
                interpolate_color(ManimColor(INK), ManimColor(hi), there_and_back(a))), run_time=0.9)

        quiet = lambda rt: [pulse_stroke(tracks, rt, k=0.5, grow=1.0)]  # noqa: E731
        self.cue("From coding", ambient=quiet)
        gap = min(1.5, max(0.3, self.until("to robotics", 0.2)))  # the two names, each on its word
        self.play(flash(labels[0]), Succession(Wait(gap), flash(labels[[r[0] for r in ROWS].index("Robotics")])))
        self.cue("First, the old Opus", ambient=quiet)
        self.play(FadeIn(leg_old, shift=DOWN * 0.08),
                  LaggedStart(*[FadeIn(d, scale=0.3) for d in old], lag_ratio=0.1), run_time=1.1)
        self.hold(ambient=lambda rt: throbs(list(old), rt, amp=0.12))

        # the new one slides out of the old one, on every row
        self.voice(VO["k2"])
        homes = [n.get_center().copy() for n in new]
        for n, o in zip(new, old):
            n.move_to(o)

        def slide(k):
            a_, b_ = old[k].get_center().copy(), homes[k]
            bar = gains[k]

            def step(m, a):
                p = a_ + (b_ - a_) * smooth(a)
                new[k].move_to(p)
                if np.linalg.norm(p - a_) > 1e-3:
                    bar.put_start_and_end_on(a_, p).set_stroke(opacity=1)
                else:
                    bar.set_stroke(opacity=0)

            return UpdateFromAlphaFunc(VGroup(new[k], bar), step, run_time=1.0)

        self.play(FadeIn(leg_new, shift=DOWN * 0.08), LaggedStart(*[slide(k) for k in range(10)], lag_ratio=0.08),
                  run_time=1.3)

        def values(label):
            k = [r[0] for r in ROWS].index(label)
            a = lbl(f"{score(label, OLD):g}", fs=19, weight="BOLD").set_z_index(6)
            b = lbl(f"{score(label, NEW):g}", fs=19, weight="BOLD").set_z_index(6)
            a.shift([old[k].get_left()[0] - 0.12 - a.body.get_right()[0], ys[k] - a.get_center()[1], 0])
            b.shift([new[k].get_right()[0] + 0.12 - b.body.get_left()[0], ys[k] - b.get_center()[1], 0])

            def plate(x0, x1):  # from the far end of the number to the edge of its dot: no stub of the row's line between them
                return Rectangle(width=x1 - x0, height=0.3, stroke_width=0, fill_color=PANEL, fill_opacity=1).move_to(
                    [(x0 + x1) / 2, ys[k], 0]).set_z_index(2.2)

            pa = plate(a.body.get_left()[0] - 0.07, old[k].get_center()[0])
            end = b.body.get_right()[0] + 0.07
            pb = plate(new[k].get_center()[0], X1 + 0.02 if X1 - end < 0.3 else end)  # no orphan end of the row's line either
            return VGroup(pa, a, pb, b), k

        rob, k_rob = values("Robotics")
        vis, k_vis = values("Visual reasoning")
        self.cue("Robotics")
        self.play(FadeIn(rob), labels[k_rob].animate.set_color(deep(OPUS_C, 0.25)), run_time=0.5)
        self.cue("Visual reasoning", ambient=lambda rt: [Throb(new[k_rob], rt, amp=0.25)])
        self.play(FadeIn(vis), labels[k_vis].animate.set_color(deep(OPUS_C, 0.25)), run_time=0.5)
        self.hold(ambient=lambda rt: [Throb(new[k_vis], rt, amp=0.25)])

        # Fable: the tier above, and behind on every row
        self.voice(VO["k3"])
        self.play(FadeOut(rob), FadeOut(vis), labels[k_rob].animate.set_color(INK), labels[k_vis].animate.set_color(INK),
                  run_time=0.4)
        self.cue("Fable five point two", ambient=lambda rt: throbs(list(new), rt, amp=0.14))
        self.play(VGroup(leg_old, leg_new).animate(run_time=0.5).shift(LEFT * room),
                  Succession(Wait(0.3), FadeIn(leg_fab, shift=DOWN * 0.08, run_time=0.5)),
                  LaggedStart(*[FadeIn(d, scale=0.3) for d in fab], lag_ratio=0.1), run_time=1.3)
        self.hold(ambient=lambda rt: throbs(list(fab), rt, amp=0.14))
        self.voice(VO["k3b"])  # who Fable is: its dots keep the eye while it is said
        self.hold(ambient=lambda rt: throbs(list(fab), rt, amp=0.14))

        self.voice(VO["k4"])
        self.cue("ahead of it")
        self.play(LaggedStart(*[AnimationGroup(Create(ld), Indicate(n, color=deep(OPUS_C, 0.18), scale_factor=1.3))
                                for ld, n in zip(leads, new)], lag_ratio=0.16), run_time=2.3)  # fmt: skip
        thin = [[r[0] for r in ROWS].index(lab) for lab in THIN]  # the two smallest leads, in points
        self.hold(ambient=lambda rt: throbs(list(new), rt, amp=0.14))
        self.voice(VO["k4b"])
        self.cue("Two of those leads", ambient=lambda rt: throbs(list(new), rt, amp=0.14))
        self.play(*[labels[k].animate.set_color(deep(OPUS_C, 0.25)) for k in thin], run_time=0.4)
        self.hold(ambient=lambda rt: throbs([new[k] for k in thin] + [fab[k] for k in thin], rt, amp=0.25))

        self.voice(VO["k5"])
        self.play(*[labels[k].animate.set_color(INK) for k in thin], run_time=0.3)
        k_wf = [r[0] for r in ROWS].index("Business workflows")
        neon = ring(INK, r=0.105, sw=3).move_to([x_of("Business workflows", NEON), ys[k_wf], 0]).set_z_index(6)
        neon_name = lbl("Gemini 4 Neon", fs=20).set_z_index(6)
        neon_name.shift([neon.get_right()[0] + 0.14 - neon_name.body.get_left()[0], ys[k_wf] - neon_name.get_center()[1], 0])
        plate_ = RoundedRectangle(width=neon_name.body.width + 0.16, height=0.3, corner_radius=0.06, stroke_width=0,
                                  fill_color=PANEL, fill_opacity=1).move_to(neon_name.body).set_z_index(5.5)
        assert neon_name.body.get_right()[0] < X1 - 0.2
        self.cue("On business workflows", ambient=lambda rt: throbs(list(new), rt, amp=0.14))
        self.play(labels[k_wf].animate.set_color(deep(OPUS_C, 0.25)), run_time=0.4)
        self.cue("Gemini four Neon")
        self.play(FadeIn(neon, scale=0.3), FadeIn(plate_), FadeIn(neon_name, shift=RIGHT * 0.1), run_time=0.6)
        self.settle(ambient=lambda rt: [Throb(neon, rt, amp=0.2)])
        self.wipe()

    # ---- 2 · At what cost? ------------------------------------------------------------ #
    def scene_cost(self):
        self.header("At what cost?", OPUS_C)
        sheet = card(w=13.24, h=6.12).move_to([0, -0.56, 0])
        plot = CostPlot(w=11.0, h=4.4, x_min=0.4, x_max=60, x_ticks=(0.5, 1, 2, 5, 10, 20, 50),
                        y_min=0, y_max=80, y_ticks=(0, 20, 40, 60, 80), fs=18)
        plot.shift(np.array([-5.3, -2.72, 0]) - plot.x_axis.get_start())
        x_name = lbl("cost per task, log scale", fs=17, color=MUTED)
        x_name.shift([plot.x_axis.get_end()[0] - x_name.body.get_right()[0], plot.x_axis.get_start()[1] + 0.26 - x_name.get_center()[1], 0])

        def chart_name(name, unit):
            a = lbl(name, fs=22, weight="MEDIUM")
            b = lbl(unit, fs=19, color=MUTED)
            a.shift([plot.y_axis.get_start()[0] - 0.42 - a.body.get_left()[0], 2.1 - a.get_center()[1], 0])
            b.shift([a.body.get_right()[0] + 0.28 - b.body.get_left()[0], 0, 0])
            align_baselines(a, b)
            return VGroup(a, b)

        name_fc = chart_name("FrontierCode 2.0", "score, %")
        name_aa = chart_name("Intelligence Index", "points")
        assert plot.x_labels.get_bottom()[1] > sheet.sheet.get_bottom()[1] + 0.3
        assert plot.p(60, 80)[1] < name_fc.get_bottom()[1] - 0.1

        def series(data, key, color, z):
            pts = [(q["cost"], q["score"]) for q in data[key]]
            line = plot.line(pts, color, sw=4).set_z_index(z)
            dots = VGroup(*[dot(color, r=0.085, rim_w=2.2).move_to(plot.p(*q)).set_z_index(z + 3) for q in pts])
            return line, dots  # every dot is over every line: a curve never runs across another curve's dot

        fab_l, fab_d = series(FC, "fable52", FABLE_C, 2)
        new_l, new_d = series(FC, "opus56", OPUS_C, 3)
        old_l, old_d = series(FC, "opus55", OLD_C, 1)

        # the scoreboard as the last view left it; its first row, "Coding", is this benchmark:
        # each model at the effort the table reports, which is one of the chart's dots
        bd = self.board()
        assert bd["sheet"].sheet.width == sheet.sheet.width and np.allclose(bd["sheet"].sheet.get_center(), sheet.sheet.get_center())
        leg_old, leg_new, leg_fab = bd["legend"]
        # The two models this view compares go into the plane; the previous Opus leaves with the rows,
        # and comes back with its whole curve when its line is said.
        tops = []  # (the row's dot, where it goes in the plot, which of the chart's dots it is)
        for model, key, dots, row_dots in ((NEW, "opus56", new_d, bd["new"]), (FAB, "fable52", fab_d, bd["fab"])):
            v = score("Coding", model)
            k = next(i for i, q in enumerate(FC[key]) if q["score"] == v)
            d = row_dots[0]
            tops.append((d, dots[k].get_center().copy(), k, dots[k].z_index))
            dots.submobjects[k] = d  # from here on, the row's dot is that dot of the chart
        (new_top, _, k_new, _), (fab_top, _, k_fabtop, _) = tops
        k_best = FC["fable52"].index(FC_FAB_BEST)
        assert k_fabtop == k_best  # the table's Fable score is its best on the chart
        assert any(q["score"] == score("Coding", OLD) for q in FC["opus55"])  # the old Opus's row is on its curve too
        rest = VGroup(*bd["labels"], bd["tracks"], bd["grid"], bd["ticks"], bd["rule"], bd["gains"], bd["leads"], bd["old"][0],
                      *[d for ds in (bd["old"], bd["new"], bd["fab"]) for d in ds[1:]])

        def value(point, text, sub, side, color=INK):
            """A value beside its dot: the score, and under it the cost."""
            a = lbl(text, fs=21, weight="BOLD", color=color)
            b = lbl(sub, fs=18, color=color) if sub else None
            g = VGroup(a, b).arrange(DOWN, buff=-0.02, aligned_edge=RIGHT if side == "left" else LEFT) if b else VGroup(a)
            ink = VGroup(*[m.body for m in g])
            if side == "left":
                g.shift(point + LEFT * 0.2 - ink.get_right())
            elif side == "upleft":  # to the left, standing on the dot's level: clear of a line that passes under the dot
                g.shift(point + LEFT * 0.24 + DOWN * 0.06 - np.array([ink.get_right()[0], ink.get_bottom()[1], 0]))
            elif side == "below":
                g.shift(point + DOWN * 0.2 + RIGHT * 0.2 - np.array([ink.get_left()[0], ink.get_top()[1], 0]))
            elif side == "above":
                g.shift(point + UP * 0.2 - ink.get_bottom())
            elif side == "upright":  # above and to the right: clear of a line that leaves the dot to the right
                g.shift(point + RIGHT * 0.22 + UP * 0.12 - np.array([ink.get_left()[0], ink.get_bottom()[1], 0]))
            else:
                g.shift(point + RIGHT * 0.2 - ink.get_left())
            rows = VGroup()
            for m in g:  # each line on its own cream plate: a grid line never strikes a number through
                plate = RoundedRectangle(width=m.body.width + 0.1, height=m.body.height + 0.08, corner_radius=0.05, stroke_width=0,
                                         fill_color=PANEL, fill_opacity=1.0).move_to(m.body).set_z_index(7.5)
                rows.add(VGroup(plate, m.set_z_index(8)))
            return rows

        # 1. the row of the scoreboard opens into a plane: the same scores, each at its cost
        self.voice(VO["c1"])
        self.play(FadeIn(sheet), FadeIn(rest), FadeIn(VGroup(leg_old, leg_new, leg_fab)),
                  *[FadeIn(d) for d, *_ in tops], run_time=0.7)
        self.cue("at the top effort settings", ambient=lambda rt: throbs(list(bd["new"]), rt, amp=0.14))
        self.play(*[Indicate(d, color=deep(OPUS_C, 0.18), scale_factor=1.3) for d in bd["new"]], run_time=0.8)
        self.hold(ambient=lambda rt: throbs(list(bd["new"]), rt, amp=0.14))
        self.voice(VO["c1b"])
        self.cue("the coding benchmark", ambient=lambda rt: throbs([d for d, *_ in tops], rt, amp=0.2))
        # the rows go first, the plane comes as the two dots travel: never two pictures on top of each other, never an empty card
        arrive = AnimationGroup(FadeIn(name_fc, shift=RIGHT * 0.1), Create(plot.x_axis), Create(plot.y_axis), FadeIn(plot.ticks),
                                FadeIn(plot.labels), run_time=1.0)
        self.play(FadeOut(VGroup(rest, leg_old), run_time=0.45), Succession(Wait(0.35), arrive),
                  *[d.animate(run_time=1.35).move_to(q).scale(0.085 / 0.105) for d, q, *_ in tops])
        for d, _, _, z in tops:
            d.set_z_index(z)
        self.cue("cost per task", ambient=lambda rt: throbs([d for d, *_ in tops], rt, amp=0.2))
        self.play(FadeIn(x_name, shift=LEFT * 0.1), run_time=0.4)
        self.cue("Each dot", ambient=lambda rt: throbs([d for d, *_ in tops], rt, amp=0.2))
        rest = [d for k, d in enumerate(fab_d) if k != k_best]
        self.play(LaggedStart(*[FadeIn(d, scale=0.3) for d in rest], lag_ratio=0.3), run_time=1.1)
        self.hold(ambient=lambda rt: throbs(list(fab_d), rt, amp=0.18))

        # 2. Fable: better with money, up to a point
        self.voice(VO["c2"])
        self.play(Create(fab_l), run_time=self.span("then tops out", floor=1.2), rate_func=linear)
        best = plot.p(FC_FAB_BEST["cost"], FC_FAB_BEST["score"])
        # its level, to compare the other curves with: it stops short of the dot, where the curve itself comes up to it
        level = DashedLine(plot.p(0.4, FC_FAB_BEST["score"]), best + LEFT * 0.6, dash_length=0.09, dashed_ratio=0.5).set_stroke(FABLE_C, 2).set_z_index(2)
        v_fab = value(best, f'{FC_FAB_BEST["score"]:g}%', f'${FC_FAB_BEST["cost"]:.2f}', "below")  # under its own curve: nothing else is near
        self.play(fab_d[k_best].animate.scale(1.5), FadeIn(v_fab[0], shift=UP * 0.05), run_time=0.5)
        self.cue("fourteen dollars", ambient=lambda rt: [Throb(fab_d[k_best], rt, amp=0.18)])
        self.play(FadeIn(v_fab[1], shift=UP * 0.05), run_time=0.4)
        self.play(Create(level), run_time=0.8)
        self.hold(ambient=lambda rt: [Throb(fab_d[k_best], rt, amp=0.18)])

        # 3. the new Opus: above that line from its cheapest setting
        self.voice(VO["c3"])
        low = plot.p(FC_NEW_LOW["cost"], FC_NEW_LOW["score"])
        v_new = value(low, f'{FC_NEW_LOW["score"]:g}%', f'${FC_NEW_LOW["cost"]:.2f}', "upleft")  # over Fable's level, not on it
        assert v_new.get_left()[0] > plot.y_axis.get_start()[0] + 0.15 and k_new != 0
        self.cue("on its cheapest setting", ambient=lambda rt: [Throb(new_top, rt, amp=0.18)])
        self.play(FadeIn(new_d[0].scale(1.5).set_z_index(7), scale=0.3), run_time=0.6)  # over its close neighbour, the next effort level
        self.hold(ambient=lambda rt: [Throb(new_d[0], rt, amp=0.18)])  # the dot, and a breath before its numbers
        self.voice(VO["c3b"])
        self.cue("Fifty six", ambient=lambda rt: [Throb(new_d[0], rt, amp=0.18)])
        self.play(FadeIn(v_new[0], shift=UP * 0.05), run_time=0.4)
        self.cue("a dollar twenty eight", ambient=lambda rt: [Throb(new_d[0], rt, amp=0.18)])
        self.play(FadeIn(v_new[1], shift=UP * 0.05), run_time=0.4)
        others = [d for k, d in enumerate(new_d) if k not in (0, k_new)]
        self.play(Create(new_l), LaggedStart(*[FadeIn(d, scale=0.3) for d in others], lag_ratio=0.5),
                  run_time=self.span(floor=1.2, cap=2.0), rate_func=linear)

        # 4. the same score line, eleven times cheaper
        self.voice(VO["c4"])
        y_b = plot.p(1, 24)[1]
        drop_a = DashedLine(low + DOWN * 0.16, [low[0], y_b, 0], dash_length=0.07, dashed_ratio=0.5).set_stroke(MUTED, 2)
        drop_b = DashedLine(best + DOWN * 0.16, [best[0], y_b, 0], dash_length=0.07, dashed_ratio=0.5).set_stroke(MUTED, 2)
        span_ = DoubleArrow([low[0], y_b, 0], [best[0], y_b, 0], buff=0, stroke_width=3.5, color=INK, tip_length=0.18,
                            max_tip_length_to_length_ratio=0.1)
        times = lbl(f"{FC_RATIO:.0f}×", fs=30, weight="BOLD")
        times.shift(np.array([(low[0] + best[0]) / 2, y_b + 0.36, 0]) - times.body.get_center())
        assert v_fab.get_top()[1] < best[1] - 0.1 and v_fab.get_left()[0] > best[0] + 0.12  # under the line, right of the guide
        rise = Line(plot.p(FC_NEW_LOW["cost"], FC_FAB_BEST["score"]), low).set_stroke(deep(OPUS_C, 0.2), 4).set_z_index(4)
        self.cue("beats Fable's best", ambient=lambda rt: [Throb(new_d[0], rt, amp=0.18)])
        self.play(Create(rise), run_time=0.5)
        self.cue("one eleventh", ambient=lambda rt: [pulse_stroke(rise, rt, k=0.3, grow=1.4)])
        self.play(Create(drop_a), Create(drop_b), run_time=0.5)
        self.play(GrowFromCenter(span_), FadeIn(times, shift=UP * 0.08), run_time=0.6)
        self.hold(ambient=lambda rt: [Throb(times, rt, amp=0.1)])

        # 5. the old Opus: under the new one at every cost
        self.voice(VO["c5"])
        # the bracket, Fable's level and the two values have done their work: three curves, and one distance
        self.play(FadeOut(VGroup(drop_a, drop_b, span_, times, rise, level, v_fab, v_new)), run_time=0.4)
        self.cue("the old Opus")
        self.play(FadeIn(leg_old, shift=DOWN * 0.08, run_time=0.4), Create(old_l),
                  LaggedStart(*[FadeIn(d, scale=0.3) for d in old_d], lag_ratio=0.5), run_time=1.2, rate_func=linear)
        # "for the same cost ... far below": one cost, the two scores, the distance between them
        at = FC["opus55"][1]  # the old Opus at medium effort
        lo_, hi_ = [q for q in FC["opus56"] if q["cost"] <= at["cost"]][-1], [q for q in FC["opus56"] if q["cost"] > at["cost"]][0]
        w_ = (np.log(at["cost"]) - np.log(lo_["cost"])) / (np.log(hi_["cost"]) - np.log(lo_["cost"]))
        above = plot.p(at["cost"], lo_["score"] + w_ * (hi_["score"] - lo_["score"]))  # the new Opus's line at that cost
        assert above[1] - plot.p(at["cost"], at["score"])[1] > 1.0  # "far"
        gap = DoubleArrow(plot.p(at["cost"], at["score"]) + UP * 0.14, above + DOWN * 0.14, buff=0, stroke_width=3, color=INK,
                          tip_length=0.16, max_tip_length_to_length_ratio=0.12).set_z_index(6.8)
        self.cue("far below", ambient=lambda rt: throbs(list(old_d), rt, amp=0.18))
        self.play(GrowFromCenter(gap), run_time=0.5)
        self.hold(ambient=lambda rt: throbs(list(old_d), rt, amp=0.18))

        # 6. the same axes take the general index
        self.voice(VO["c6"])
        self.play(FadeOut(gap), FadeOut(name_fc, shift=LEFT * 0.1),
                  fab_d[k_best].animate.scale(1 / 1.5), new_d[0].animate.scale(1 / 1.5), run_time=0.4)
        moves = [FadeIn(name_aa, shift=LEFT * 0.1)]
        for (line, dots), key, color in (((fab_l, fab_d), "fable52", FABLE_C), ((new_l, new_d), "opus56", OPUS_C),
                                         ((old_l, old_d), "opus55", OLD_C)):
            pts = [(q["cost"], q["score"]) for q in AA[key]]
            moves.append(Transform(line, plot.line(pts, color, sw=4).set_z_index(line.z_index)))
            moves += [d.animate.move_to(plot.p(*q)) for d, q in zip(dots, pts)]
        self.play(*moves, run_time=1.3)
        fab_p = plot.p(AA_FAB_BEST["cost"], AA_FAB_BEST["score"])
        same_p = plot.p(AA_NEW_SAME["cost"], AA_NEW_SAME["score"])
        top_p = plot.p(AA_NEW_BEST["cost"], AA_NEW_BEST["score"])
        k_fab, k_same, k_top = AA["fable52"].index(AA_FAB_BEST), AA["opus56"].index(AA_NEW_SAME), AA["opus56"].index(AA_NEW_BEST)
        v62 = value(fab_p, f'{AA_FAB_BEST["score"]:g}', None, "right")
        v65 = value(top_p, f'{AA_NEW_BEST["score"]:g}', None, "right")
        # the same score at two costs: measured as on the first chart, above the curves this time (below, they are in the way)
        y_t = plot.p(1, 73.0)[1]
        rise_a = DashedLine(same_p + UP * 0.2, [same_p[0], y_t, 0], dash_length=0.07, dashed_ratio=0.5).set_stroke(MUTED, 2)
        rise_b = DashedLine(fab_p + UP * 0.2, [fab_p[0], y_t, 0], dash_length=0.07, dashed_ratio=0.5).set_stroke(MUTED, 2)
        span8 = DoubleArrow([same_p[0], y_t, 0], [fab_p[0], y_t, 0], buff=0, stroke_width=3.5, color=INK, tip_length=0.18,
                            max_tip_length_to_length_ratio=0.1)
        eighth = lbl(f"{AA_RATIO:.0f}×", fs=30, weight="BOLD")
        eighth.shift(np.array([(same_p[0] + fab_p[0]) / 2, y_t + 0.34, 0]) - eighth.body.get_center())
        assert eighth.body.get_top()[1] < plot.p(1, 80)[1] + 0.2 and v62.get_right()[0] < sheet.sheet.get_right()[0] - 0.3
        assert y_t > top_p[1] + 0.085 * 1.5 + 0.2 and eighth.body.get_left()[0] > name_aa.get_right()[0] + 0.5  # clear of the top dot and of the chart's name
        self.cue("sixty two", ambient=lambda rt: throbs(list(fab_d), rt, amp=0.18))
        self.play(fab_d[k_fab].animate.scale(1.5), FadeIn(v62, shift=UP * 0.05), run_time=0.5)
        self.cue("matches it", ambient=lambda rt: [Throb(fab_d[k_fab], rt, amp=0.18)])
        self.play(new_d[k_same].animate.scale(1.5), Create(rise_a), Create(rise_b), run_time=0.7)
        self.cue("an eighth")
        self.play(GrowFromCenter(span8), FadeIn(eighth, shift=UP * 0.08), run_time=0.6)
        self.hold(ambient=lambda rt: [Throb(eighth, rt, amp=0.1)])
        self.voice(VO["c6b"])
        self.play(new_d[k_top].animate.scale(1.5), FadeIn(v65, shift=UP * 0.05), run_time=0.5)
        self.settle(ambient=lambda rt: [Throb(new_d[k_top], rt, amp=0.18)])
        self.wipe()

    # ---- screens: Anthropic's own footage, played in the scene --------------------------- #
    def pair(self, name, t=0.0, h=5.4, y=-0.08, x=3.0):
        """The same job by both models: two screens side by side, in step."""
        a = Screen(Reel(CLIPS / f"{name}_55.mp4"), h, t=t)
        b = Screen(Reel(CLIPS / f"{name}_56.mp4"), h, t=t)
        snap(a.shift(np.array([-x, y, 0]) - a.rim.get_center()), a.clip)
        snap(b.shift(np.array([x, y, 0]) - b.rim.get_center()), b.clip)
        return a, b, Deck(a.clip, b.clip, t=t)

    def under(self, screen, name, color, fs=24, drop=0.42):
        """A model's name under the left corner of its screen, its five runs under the right one."""
        t = tag(name, color, fs=fs)
        t.shift([screen.rim.get_left()[0] + 0.06 - t.get_left()[0], screen.rim.get_bottom()[1] - drop - t.dot.get_center()[1], 0])
        runs = Runs(color=color)
        runs.shift([screen.rim.get_right()[0] - 0.06 - runs.get_right()[0], t.dot.get_center()[1] - runs.get_center()[1], 0])
        assert runs.get_bottom()[1] > -3.65
        return t, runs

    def wide(self, name, t=0.0, h=6.0, y=-0.5):
        """One clip, as wide as the page allows under the title."""
        s = Screen(Reel(CLIPS / f"{name}.mp4"), h, t=t)
        snap(s.shift(np.array([0, y, 0]) - s.rim.get_center()), s.clip)
        assert s.rim.get_bottom()[1] > -3.65 and s.rim.width < 13.4
        return s, Deck(s.clip, t=t)

    def reach(self, deck, t):
        """In a quick pass the waits are cut short: put the clips where the full pace leaves them."""
        if self.pace.quick:
            deck.at(t)

    def roll(self, deck, speed, phrase=None, floor=1.5, stop=None, extra=0.0):
        """The clips play at ``speed`` until the narrator reaches ``phrase`` (or the end of
        the line, and ``extra`` seconds more): the footage keeps its own pace, the line
        decides how much of it is seen."""
        left = self.until(phrase) if phrase else self._cap_need - (self.renderer.time - self._cap_t0)
        rt = max(floor, left + extra)
        if phrase:
            self.span(phrase, floor=floor)  # the narration tools note where this motion ends (place.py, listen.py)
        to = deck.t + rt * speed if stop is None else min(deck.t + rt * speed, stop)
        self.play(deck.play(speed, min(rt, 0.4) if self.pace.quick else rt, stop))
        self.reach(deck, to)

    def cut(self, old, new):
        """A hard cut between screens in the same place (one screen, or a list of them: the
        scene only removes what it was given, so the screens themselves, never a wrapper)."""
        self.remove(*(old if isinstance(old, (list, tuple)) else [old]))
        self.add(*(new if isinstance(new, (list, tuple)) else [new]))

    # ---- 3 · Can it engineer? --------------------------------------------------------- #
    def scene_engineer(self):
        self.header("Can it engineer?", OPUS_C)
        a, b, deck = self.pair("circuit", t=0.4)
        na, ra = self.under(a, "Opus 5.5", OLD_C)
        nb, rb = self.under(b, "Opus 5.6", OPUS_C)

        # The clip is played once, from its first second to its last, close to its own pace:
        # each line is said over the stretch it describes (two drawings to 3.3 s, the schematic
        # to 6.4, the parts on a floor plan to 8.4, the board to 13.2, new requirements to
        # 17.2, the reworked board to 21.8, then the motor and its checks).
        # The narration is longer than the clip: where a stretch is played slower than it was made,
        # neighbouring frames are mixed (``smooth``), so that it still moves at every frame.
        self.voice(VO["e1"])
        self.play(FadeIn(a), FadeIn(b), FadeIn(na, shift=UP * 0.08), FadeIn(nb, shift=UP * 0.08), run_time=0.6)
        deck.smooth()
        self.play(deck.run(7.4, self.span(floor=1.5)))  # the housing the board must fit, a section of it, the schematic
        self.reach(deck, 7.4)

        self.voice(VO["e2"])
        self.play(deck.run(13.1, self.span(floor=6.2)))  # the parts on a floor plan, the traces drawn, the finished board
        self.reach(deck, 13.1)

        self.voice(VO["e3"])
        deck.smooth(False)
        self.play(deck.run(21.7, self.span(floor=6.4)))  # the new requirements, in blue; the reworked board
        self.reach(deck, 21.7)

        # The motor turns and the seventy checks are ticked for as long as the result is told: one
        # speed to the clip's last frame, which is also the scene's (a stopped rotor is a still).
        self.voice(VO["e4"])
        deck.smooth()
        END = a.clip.reel.dur - 0.04
        speed = (END - deck.t) / (max(self.time_left(), 4.0) + self.END_BREATH)
        turn = deck.roll(speed, stop=END)
        self.cue("The old Opus never", ambient=turn)
        self.play(deck.play(speed, 0.5, END), FadeIn(ra, shift=UP * 0.06, run_time=0.5))  # five runs, none passed
        self.cue("The new one", ambient=lambda rt: turn(rt) + throbs(list(ra), rt, amp=0.12))
        self.play(deck.play(speed, 0.4, END), FadeIn(rb, shift=UP * 0.06, run_time=0.4))
        self.cue("three runs", ambient=turn)
        self.play(deck.play(speed, 0.7, END), rb.win(3, run_time=0.23))  # three of five passed, on the words
        self.settle(ambient=lambda rt: turn(rt) + throbs(list(rb)[:3], rt, amp=0.15))
        self.reach(deck, END)

        self.wipe()

    # ---- 4 · Can it use a computer? --------------------------------------------------- #
    def scene_computer(self):
        self.header("Can it use a computer?", OPUS_C)
        a, b, deck = self.pair("jigsaw", t=0.6)
        na, ra = self.under(a, "Opus 5.5", OLD_C)
        nb, rb = self.under(b, "Opus 5.6", OPUS_C)

        self.voice(VO["u1"])
        self.play(FadeIn(a), FadeIn(b), FadeIn(na, shift=UP * 0.08), FadeIn(nb, shift=UP * 0.08), run_time=0.6)
        self.play(deck.run(13.0, self.span(floor=2.5)))  # the picture, the scattered pieces, the first ones placed
        self.reach(deck, 13.0)

        # the whole solve as a time lapse, at one speed, for as long as the line lasts
        self.voice(VO["u2"])
        speed = (47.0 - deck.t) / max(self.time_left(), 4.0)
        solve = deck.roll(speed, stop=47.0)
        self.play(deck.play(speed, 0.4, 47.0), FadeIn(ra, run_time=0.4), FadeIn(rb, run_time=0.4))
        self.cue("all five runs", ambient=solve)
        self.play(deck.play(speed, 1.0, 47.0), rb.win(5, run_time=0.2))
        self.hold(ambient=solve)
        self.reach(deck, 47.0)
        # the last pieces and the finished picture; on the left, 24 / 144 and "stopped by an action limit"
        self.play(deck.run(57.5, 0.4 if self.pace.quick else 3.4))

        # the same rule in a 3D program
        self.voice(VO["u3"])
        c, d, reel = self.pair("bridge", t=0.5)
        self.cut([a, b], [c, d])
        self.play(reel.run(1.3, 0.4), FadeOut(VGroup(ra, rb), run_time=0.4))
        self.play(reel.run(14.4, self.span(floor=3.0)))  # Blender's own window: nodes, panels, the mouse
        self.reach(reel, 14.4)
        # Four lights, four short lines. The new Opus's film cuts at 14.5, 25.5, 36.5 and 43.2 s:
        # each word is said on its cut, and the light plays out before the next word.
        for key, start, stop, rt in (("u4a", 14.55, 25.4, 4.2), ("u4b", 25.55, 36.4, 4.2), ("u4c", 36.55, 43.1, 2.8),
                                     ("u4d", 43.25, 51.6, 3.4)):
            self.voice(VO[key])
            reel.at(start)
            self.play(reel.run(stop, 0.3 if self.pace.quick else rt))
            self.reach(reel, stop)
        self.settle(ambient=reel.roll(1.0, stop=54.4))  # the night goes on to the end of the clip
        self.wipe()

    # ---- 5 · What can it make? -------------------------------------------------------- #
    def scene_pictures(self):
        self.header("What can it make?", OPUS_C)
        red, d_red = self.wide("redwood", t=2.0)
        # the zoom is one shot of 76 seconds: it is fast-forwarded, and never cut
        self.voice(VO["v1"])
        self.play(FadeIn(red), run_time=0.6)
        self.play(d_red.run(30.0, self.span(floor=5.6)))  # 100 metres to one millimetre
        self.reach(d_red, 30.0)
        self.voice(VO["v2"])
        self.play(d_red.run(74.0, 0.4 if self.pace.quick else self.span(floor=9.0) + 1.6))  # cells, molecules, atoms
        self.reach(d_red, 74.0)

        # the commercial at its own speed: a moment of each of its four shots (it cuts at 3.5, 9.5 and 14.3 s)
        self.voice(VO["v3"])
        syr, d_syr = self.wide("syrup", t=1.4)
        self.cut(red, syr)
        for start, stop in ((1.4, 3.4), (5.2, 7.2), (11.0, 13.0), (15.4, 17.6)):
            d_syr.at(start)
            self.play(d_syr.run(stop, 0.2 if self.pace.quick else stop - start))

        # slow motion stays slow: each subject at the clip's own speed, from the word that names it
        self.voice(VO["v4"])
        slo, d_slo = self.wide("slowmo", t=0.9)
        self.cut(syr, slo)
        self.roll(d_slo, 1.0, "A match", stop=8.8)  # the balloon bursts, the water keeps its shape
        d_slo.at(20.4)
        self.roll(d_slo, 1.0, "Popcorn", stop=24.5)  # the match
        d_slo.at(29.0)
        self.roll(d_slo, 1.0, floor=2.4, stop=31.7, extra=0.7)  # the kernel (the clip cuts at 31.8: the line moves on before it)

        # software people can use: four clips, each on the words that name it
        self.voice(VO["v5"])
        shots = (("garden", 7.8, "Five designs"), ("bakery", 0.6, "A whiteboard sketch"),
                 ("whiteboard", 0.3, "Twelve interface controls"), ("controls", 1.0, None))
        last = slo
        for name, start, until in shots:
            scr, deck = self.wide(name, t=start)
            self.cut(last, scr)
            last = scr
            self.roll(deck, 1.5, until, extra=0.0 if until else 1.2)  # screen recordings, a little faster than made
        self.wipe()

    # ---- 6 · And Sonnet 5.6? ---------------------------------------------------------- #
    def scene_sonnet(self):
        self.header("And Sonnet 5.6?", SONNET_C)

        # 1. half the price of Opus: dollars per million tokens, as bars
        U = 0.4  # units per dollar
        X_BAR, X_NAME = -2.6, -6.15
        sheet = card(w=13.24, h=5.3).move_to([0, -0.4, 0])
        rows = []
        for name, color, (p_in, p_out), y in (("Opus 5.6", OPUS_C, (4, 20), 0.95), ("Sonnet 5.6", SONNET_C, (2, 10), -1.75)):
            nm = tag(name, color, fs=28, r=0.1)
            nm.shift([X_NAME - nm.get_left()[0], y - nm.dot.get_center()[1], 0])
            bars, vals, kinds = [], [], []
            for kind, price, dy in (("input", p_in, 0.42), ("output", p_out, -0.42)):
                bar = hbar(price * U, color, h=0.62, radius=0.08).shift([X_BAR, y + dy, 0])
                v = lbl(f"${price}", fs=26, weight="BOLD")
                v.shift([bar.get_right()[0] + 0.2 - v.body.get_left()[0], y + dy - v.get_center()[1], 0])
                k = lbl(kind, fs=18, color=MUTED)
                k.shift([X_BAR - 0.2 - k.body.get_right()[0], y + dy - k.get_center()[1], 0])
                bars.append(bar), vals.append(v), kinds.append(k)
            rows.append((nm, bars, vals, kinds))
        unit = lbl("per million tokens", fs=18, color=MUTED)
        unit.shift([sheet.sheet.get_right()[0] - 0.4 - unit.body.get_right()[0], sheet.sheet.get_top()[1] - 0.4 - unit.get_center()[1], 0])
        assert rows[0][2][1].get_right()[0] < sheet.sheet.get_right()[0] - 0.3
        assert all(k.body.get_left()[0] > r[0].get_right()[0] + 0.3 for r in rows for k in r[3])  # a name stays clear of "input" / "output"
        half_x = X_BAR + 10 * U
        half = DashedLine([half_x, rows[0][1][1].get_top()[1] + 0.12, 0], [half_x, rows[1][1][1].get_top()[1] + 0.02, 0],
                          dash_length=0.08, dashed_ratio=0.5).set_stroke(INK, 2.2).set_z_index(4)

        self.voice(VO["n1"])
        (n_o, b_o, v_o, k_o), (n_s, b_s, v_s, k_s) = rows
        self.play(FadeIn(sheet), FadeIn(unit), run_time=0.5)
        self.play(FadeIn(n_s, shift=RIGHT * 0.1), FadeIn(VGroup(*k_s)), *[GrowFromEdge(b, LEFT) for b in b_s], run_time=0.8)
        self.play(*[FadeIn(v, shift=RIGHT * 0.08) for v in v_s], run_time=0.3)
        # Opus arrives early enough to be read: the comparison is complete as "half the price" is said
        self.cue("half as much", lead=0.85, ambient=lambda rt: throbs(v_s, rt, amp=0.08))
        self.play(FadeIn(n_o, shift=RIGHT * 0.1), FadeIn(VGroup(*k_o)), *[GrowFromEdge(b, LEFT) for b in b_o], run_time=0.7)
        self.play(*[FadeIn(v, shift=RIGHT * 0.08) for v in v_o], Create(half), run_time=0.4)
        self.hold(ambient=lambda rt: throbs(v_s, rt, amp=0.08))

        # 2. 1,048 edits to a slide deck, one square each
        self.voice(VO["n2"])
        prices = VGroup(sheet, unit, half, n_o, n_s, *b_o, *b_s, *v_o, *v_s, *k_o, *k_s)
        rng = np.random.default_rng(56)
        missed = sorted(rng.choice(EDITS, size=MISSED, replace=False).tolist())  # which ones is not published: these are drawn at random
        grids = []
        for name, color, x in (("Sonnet 5.5", OLD_C, -3.47), ("Sonnet 5.6", SONNET_C, 3.47)):  # outer edges on the page's margins
            g = Cells(EDITS, cols=40, cell=0.113, gap=0.03)
            g.shift(np.array([x, -0.12, 0]) - g.get_center())
            c = card(g, pad=0.3)
            nm = tag(name, color, fs=24)
            nm.shift([c.sheet.get_left()[0] + 0.06 - nm.get_left()[0], c.sheet.get_bottom()[1] - 0.42 - nm.dot.get_center()[1], 0])
            grids.append((g, c, nm, color))
        (g_old, c_old, n_old, _), (g_new, c_new, n_new, _) = grids
        assert abs(c_old.sheet.get_left()[0] + 6.62) < 0.02 and c_old.sheet.get_right()[0] < c_new.sheet.get_left()[0] - 0.2
        assert n_old.get_bottom()[1] > -3.65 and c_old.sheet.get_top()[1] < 2.6

        def counter(tracker, c, nm, wrong=()):
            """How many edits are right so far, beside the grid's name (its left edge fixed: the digits change)."""
            def build():
                done = int(round(tracker.get_value()))
                ok = done - sum(1 for k in wrong if k < done)
                m = lbl(f"{ok:,} / {EDITS:,}", fs=24, weight="MEDIUM")
                return m.shift([nm.get_right()[0] + 0.45 - m.body.get_left()[0], nm.dot.get_center()[1] - m.get_center()[1], 0])

            return always_redraw(build)

        t_new, t_old = ValueTracker(0), ValueTracker(0)
        # one view leaves as the next arrives: the page is never empty between two of them
        self.play(FadeOut(prices), FadeIn(c_old), FadeIn(c_new), FadeIn(n_old, shift=UP * 0.08), FadeIn(n_new, shift=UP * 0.08),
                  run_time=0.7)
        rt = self.span("Take", floor=1.0, cap=4.5)  # the squares arrive for as long as the sentence before them lasts
        self.play(g_old.arrive(rt), g_new.arrive(rt))
        k_new, k_old = counter(t_new, c_new, n_new), counter(t_old, c_old, n_old, missed)
        assert k_old.get_right()[0] < c_old.sheet.get_right()[0] - 1.0  # clear of the next card's name
        still = [k_new.copy().clear_updaters(), k_old.copy().clear_updaters()]  # a live number is never faded in itself
        self.cue("one thousand and forty eight edits")
        self.play(*[FadeIn(m, shift=UP * 0.06) for m in still], run_time=0.4)
        self.remove(*still)
        self.add(k_new, k_old)
        # the edits are made while the narrator describes the job: the last one lands on "correct"
        rt = self.span("It got every one right", floor=1.2, cap=3.4) + (0.0 if self.pace.quick else 0.95)
        self.play(g_new.sweep(SONNET_C, rt), t_new.animate(run_time=rt, rate_func=linear).set_value(EDITS))
        self.cue("The previous Sonnet")
        rt = self.span(floor=1.3, cap=1.9)  # all forty four are red before "forty four" is over
        self.play(g_old.sweep(OLD_C, rt, skip=missed, skip_color=BAD), t_old.animate(run_time=rt, rate_func=linear).set_value(EDITS))
        gaps = VGroup(*[g_old[k] for k in missed])
        self.hold(ambient=lambda rt: [pulse_fill(gaps, BAD, rt, k=0.45)])

        # 3. an audit of 540 pages: the share of planted errors found
        self.voice(VO["n3"])
        k_new.clear_updaters(), k_old.clear_updaters()
        grids_ = VGroup(c_old, c_new, g_old, g_new, n_old, n_new, k_new, k_old)
        sheet2 = card(w=13.24, h=4.7).move_to([0, -0.5, 0])
        X0, W = -2.9, 7.9
        measure = lbl("planted errors found", fs=18, color=MUTED)
        measure.shift([X0 - measure.body.get_left()[0], 0.25 + 0.95 / 2 + 0.3 - measure.get_center()[1], 0])  # just over the first track
        found = []
        for name, color, share, y in (("Sonnet 5.6", SONNET_C, 0.94, 0.25), ("Sonnet 5.5", OLD_C, 0.65, -1.45)):
            nm = tag(name, color, fs=28, r=0.1)
            nm.shift([X_NAME - nm.get_left()[0], y - nm.dot.get_center()[1], 0])
            track = hbar(W, TRACK_C, h=0.95, radius=0.1).shift([X0, y, 0])
            bar = hbar(0.21, color, h=0.95, radius=0.1).shift([X0, y, 0]).set_z_index(2)
            v = lbl(f"{share * 100:.0f}%", fs=30, weight="BOLD")  # in ink, beside its track: it reads on any bar
            v.shift([X0 + W + 0.28 - v.body.get_left()[0], y - v.get_center()[1], 0])
            found.append((nm, track, bar, v, W * share, color, y))
        assert max(f[3].body.get_right()[0] for f in found) < sheet2.sheet.get_right()[0] - 0.3

        def fill(f, rt):
            """The bar grows from the left to its share of the track (rebuilt at every length: its round end keeps its shape)."""
            _, _, bar, _, full, color, y = f
            return UpdateFromAlphaFunc(bar, lambda m, a: m.become(
                hbar(max(0.21, full * a), color, h=0.95, radius=0.1).shift([X0, y, 0]).set_z_index(2)), run_time=rt, rate_func=smooth)

        (n6, tr6, b6, v6), (n5, tr5, b5, v5) = [f[:4] for f in found]
        self.play(FadeOut(grids_), FadeIn(sheet2), FadeIn(measure), FadeIn(tr6), FadeIn(tr5), FadeIn(n6, shift=RIGHT * 0.1),
                  FadeIn(n5, shift=RIGHT * 0.1), run_time=0.7)
        self.play(fill(found[0], self.span("ninety four percent", floor=0.9, lead=-0.5)))  # the audit, as long as it is described
        self.play(FadeIn(v6, shift=RIGHT * 0.08), run_time=0.3)
        self.cue("The previous Sonnet", lead=0.1, ambient=lambda rt: [Throb(v6, rt, amp=0.08)])
        self.play(fill(found[1], self.span("sixty five", floor=0.8, lead=-0.3)))
        self.play(FadeIn(v5, shift=RIGHT * 0.08), run_time=0.3)
        self.hold(ambient=lambda rt: [Throb(v6, rt, amp=0.08), Throb(v5, rt, amp=0.08)])

        # 4. Anthropic's clip: an app checked against its design
        self.voice(VO["n4"])
        scr, deck = self.wide("designbugs", t=1.0)
        self.play(FadeOut(VGroup(sheet2, measure, n6, n5, tr6, tr5, b6, b5, v6, v5)), FadeIn(scr), run_time=0.6)
        self.play(deck.run(7.2, self.span(floor=4.8)))  # "11 differences to find"; a card number at 15 px, 17 in the design
        self.reach(deck, 7.2)
        deck.at(41.3)
        self.play(deck.run(43.9, 0.4 if self.pace.quick else 2.6))  # "10 of 11 fixed", at the clip's own speed
        self.wipe()

    # ---- 7 · What will it not do? ----------------------------------------------------- #
    def scene_block(self):
        self.header("What will it not do?", OPUS_C)
        TOP, LOW, MID = 1.25, -1.95, -0.35  # the new model, the old one, and the classifier midway between them
        new = Model("Opus 5.6", OPUS_C, w=2.7, h=1.2, fs=30).at(2.0, TOP)
        old = Model("Opus 5.5", OLD_C, w=2.7, h=1.2, fs=30).at(2.0, LOW)
        ROUTE = INK  # the way a request really takes, the request itself, the notice: ink (clay is the new Opus, nothing else)
        gate = Model("classifier", INK, w=2.3, h=0.9, fs=24).at(-1.6, MID)
        names = ("training data", "tokenizers", "architectures", "optimizers", "scaling")
        pills = [topic(n, fs=24, color=MUTED, h=0.62) for n in names]
        ys = [1.5 - 0.925 * k for k in range(5)]
        for pl, y in zip(pills, ys):
            pl.shift([-6.6 - pl.box.get_left()[0], y - pl.box.get_center()[1], 0])
        BUS = -3.45
        assert max(pl.box.get_right()[0] for pl in pills) < BUS - 0.2
        assert pills[-1].box.get_bottom()[1] > -3.6 and abs(ys[2] - MID) < 1e-6
        feeds = VGroup(*[polyline(pl.box.get_right() + RIGHT * 0.08, [BUS, y, 0], [BUS, MID, 0]).set_stroke(MUTED, 3)
                         for pl, y in zip(pills, ys)])
        entry = elbow([BUS, MID, 0], gate.box.get_left() + LEFT * 0.08, color=MUTED, sw=3)
        TURN = 0.15
        out = gate.box.get_right() + RIGHT * 0.08
        way_new = elbow(out, [TURN, MID, 0], [TURN, TOP, 0], new.box.get_left() + LEFT * 0.08, color=MUTED, sw=3.5)
        way_old = elbow(out, [TURN, MID, 0], [TURN, LOW, 0], old.box.get_left() + LEFT * 0.08, color=ROUTE, sw=4)
        stop = make_cross(BAD, sw=8, scale=0.62).move_to([TURN, (MID + TOP) / 2 + 0.05, 0]).set_z_index(5)
        share = lbl("< 0.1%", fs=34, weight="BOLD")
        of = lbl("of sessions", fs=19, color=MUTED)
        share.shift([TURN - 0.32 - share.body.get_right()[0], -1.3 - share.get_center()[1], 0])
        of.shift([TURN - 0.32 - of.body.get_right()[0], -1.75 - of.get_center()[1], 0])
        note = VGroup(RoundedRectangle(width=0.7, height=0.52, corner_radius=0.09, stroke_color=ROUTE, stroke_width=2.8,
                                       fill_color=PANEL, fill_opacity=1),
                      Line([-0.19, 0.08, 0], [0.19, 0.08, 0]).set_stroke(ROUTE, 2.8),
                      Line([-0.19, -0.09, 0], [0.07, -0.09, 0]).set_stroke(ROUTE, 2.8))
        note.move_to(old.box.get_right() + RIGHT * 0.62).set_z_index(6)  # beside the answer it comes with
        nxt = RoundedRectangle(width=2.2, height=1.1, corner_radius=0.16, stroke_width=0, fill_color=PANEL, fill_opacity=1.0)
        nxt.move_to([5.5, TOP, 0])
        nxt_edge = DashedVMobject(nxt.copy().set_fill(opacity=0).set_stroke(INK, 3), num_dashes=38, dashed_ratio=0.55)
        nxt_name = lbl("a new model", fs=21).move_to(nxt)
        build = DashedLine(new.box.get_right() + RIGHT * 0.1, nxt.get_left() + LEFT * 0.28, dash_length=0.1, dashed_ratio=0.55).set_stroke(INK, 3.5)
        build_head = Triangle(fill_color=INK, fill_opacity=1, stroke_width=0).scale(0.11).rotate(-PI / 2).move_to(nxt.get_left() + LEFT * 0.17)
        assert nxt.get_right()[0] < 6.61 and nxt_name.width < nxt.width - 0.5  # the page's margin on the right; the name's room in its box
        # The four fields where a request goes to an earlier model (the diagram's own names), as a list.
        # The last is this view's: it stays, and becomes the name of what is listed under it.
        x_list = pills[0].box.get_left()[0]  # on the page's left margin, like the title and the pills
        others = [lbl(n, fs=24) for n in FIELDS[:3]]
        field = lbl(FIELDS[3], fs=24)
        for m, y in zip((*others, field), ys):
            m.shift([x_list - m.body.get_left()[0], y - m.get_center()[1], 0])
        field.generate_target()
        field.target.scale(20 / 24).set_color(MUTED)  # a heading now: smaller, and quieter than what it heads
        field.target.shift([x_list - field.target.body.get_left()[0], ys[0] + 0.66 - field.target.get_center()[1], 0])
        assert field.target.get_top()[1] < 2.6 and field.body.get_right()[0] < -2.2  # clear of the card it shares the page with
        # work that is caught by mistake: one more pill, dashed, under the five
        extra = topic("other work", fs=24, color=MUTED, h=0.62)
        y6 = ys[-1] - 0.925
        extra.shift([-6.6 - extra.box.get_left()[0], y6 - extra.box.get_center()[1], 0])
        extra_edge = DashedVMobject(extra.box.copy().set_fill(opacity=0), num_dashes=26, dashed_ratio=0.55).set_z_index(1)
        extra.box.set_stroke(width=0)
        extra_feed = DashedVMobject(polyline(extra.box.get_right() + RIGHT * 0.08, [BUS, y6, 0], [BUS, ys[-1], 0]).set_stroke(MUTED, 3),
                                    num_dashes=14, dashed_ratio=0.55)
        assert extra.box.get_bottom()[1] > -3.62
        # what the model itself knows of the five subjects: five small marks under it
        minis = VGroup(*[RoundedRectangle(width=0.42, height=0.17, corner_radius=0.085, stroke_color=MUTED, stroke_width=2,
                                          fill_color=MUTED, fill_opacity=1.0) for _ in range(5)]).arrange(RIGHT, buff=0.13)
        minis.move_to([new.box.get_center()[0], new.box.get_bottom()[1] - 0.32, 0])
        assert share.get_top()[1] < gate.box.get_bottom()[1] - 0.1 and share.body.get_left()[0] > BUS + 0.3

        # 1. the fields, and what is in this one
        self.voice(VO["b1"])
        home = new.box.get_center().copy()
        new.scale(1.5).at(0, -0.35)
        self.play(FadeIn(new, shift=UP * 0.1), run_time=0.6)
        self.cue("steps aside", ambient=lambda rt: [pulse_stroke(new.box, rt, k=0.3, grow=1.3)])
        new.generate_target()
        new.target.scale(1 / 1.5)
        new.target.shift(home - new.target.box.get_center())
        self.play(MoveToTarget(new, run_time=0.9),
                  LaggedStart(*[FadeIn(m, shift=RIGHT * 0.1) for m in (*others, field)], lag_ratio=0.25, run_time=1.1))
        self.hold(ambient=lambda rt: [pulse_stroke(new.box, rt, k=0.3, grow=1.3)])
        self.voice(VO["b1b"])
        self.cue("research on pretraining", ambient=lambda rt: [pulse_stroke(new.box, rt, k=0.3, grow=1.3)])
        self.play(FadeOut(VGroup(*others), run_time=0.35), Succession(Wait(0.25), MoveToTarget(field, run_time=0.6)))
        for n, pl in zip(("training data", "tokenizers", "architectures", "optimizers", "scaling"), pills):
            self.cue(n, lead=0.25, ambient=lambda rt: [pulse_stroke(new.box, rt, k=0.3, grow=1.3)])
            self.play(FadeIn(pl, shift=RIGHT * 0.12), run_time=0.35)
        self.hold(ambient=lambda rt: [pulse_stroke(VGroup(*[pl.box for pl in pills]), rt, k=0.5, grow=1.3)])

        # 2. the classifier turns such a request away from the new model
        self.voice(VO["b2"])
        self.play(Create(feeds), run_time=0.5)
        self.play(GrowFromPoint(entry, [BUS, MID, 0]), FadeIn(gate, shift=RIGHT * 0.1), run_time=0.5)
        self.play(Create(way_new), run_time=0.5)

        # Requests are packets: they leave a subject, reach the classifier and are gone into it. None is
        # ever parked on a box's edge or on an arrowhead (the ways stop short of both).
        def way_in(box, y):
            return polyline(box.get_right() + RIGHT * 0.12, [BUS, y, 0], [BUS, MID, 0], gate.box.get_left() + LEFT * 0.4)

        ins = [way_in(pl.box, y) for pl, y in zip(pills, ys)]
        stray_in = way_in(extra.box, y6)  # a request that is not about pretraining, caught all the same
        down = polyline(out + RIGHT * 0.06, [TURN, MID, 0], [TURN, LOW, 0], old.box.get_left() + LEFT * 0.4)

        def packet(r=0.085):  # a plain dark dot: on the page itself a cream rim would read as a glow
            return Dot(radius=r, color=ROUTE).set_z_index(7)

        def flow(*paths):
            """Packets along the ways, at an even speed to the end of each (none slows down into an arrowhead)."""
            def go(rt):
                n = max(1, int(rt / 1.2))
                return [LaggedStart(*[Travel(packet(), q, run_time=rt * 0.55, rate_func=linear, fade=0.22) for _ in range(n)],
                                    lag_ratio=0.55, run_time=rt) for q in paths]

            return go

        self.cue("It also catches", ambient=flow(ins[2], ins[0]))
        self.play(FadeIn(extra, shift=RIGHT * 0.12), Create(extra_edge), Create(extra_feed), run_time=0.6)
        self.hold(ambient=flow(stray_in, ins[3]))
        self.voice(VO["b2b"])
        self.cue("it hands them", ambient=flow(stray_in, ins[3]))
        self.play(Create(stop), FadeIn(old, shift=UP * 0.1), run_time=0.5)
        self.play(Create(way_old), run_time=0.6)
        self.play(Travel(packet(0.1), down, run_time=0.9, fade=0.22))
        self.cue("a notice", ambient=flow(down))
        self.play(FadeIn(note, scale=0.5), run_time=0.4)
        self.cue("fewer than one session", ambient=flow(down))
        self.play(FadeIn(share, shift=UP * 0.06), FadeIn(of, shift=UP * 0.06), run_time=0.5)
        self.hold(ambient=flow(down, ins[1]))

        # 3. what the model itself was left without, and one of the reasons given
        self.voice(VO["b3"])
        self.play(LaggedStart(*[FadeIn(m, scale=0.5) for m in minis], lag_ratio=0.15), run_time=0.6)
        self.cue("to know less")
        self.play(LaggedStart(*[m.animate.set_fill(BG).set_stroke(mix(BG, MUTED, 0.75)) for m in minis], lag_ratio=0.2),
                  run_time=0.9)
        self.hold(ambient=lambda rt: [pulse_stroke(minis, rt, k=0.4, grow=1.3)])
        self.voice(VO["b3b"])
        # the arrow is drawn on the words that say what it is for, and reaches its box as the box is named
        self.cue("could be used to build", ambient=lambda rt: [pulse_stroke(new.box, rt, k=0.3, grow=1.3)])
        self.play(Create(build), FadeIn(build_head), run_time=0.7)
        self.cue("new ones with no safeguards", ambient=lambda rt: [pulse_stroke(build, rt, k=0.4, grow=1.4)])
        self.play(FadeIn(nxt), Create(nxt_edge), FadeIn(nxt_name), run_time=0.8)
        self.hold(ambient=lambda rt: [pulse_stroke(build, rt, k=0.4, grow=1.4)])

        # 4. how it was received
        self.voice(VO["b4"])
        self.settle(ambient=lambda rt: [Throb(stop, rt, amp=0.18), *flow(down, ins[4], ins[0])(rt)])  # the rerouting goes on
        self.wipe()

    # ---- the last picture: the chart again, two curves --------------------------------- #
    def scene_close(self):
        sheet = card(w=13.24, h=7.0).move_to([0, 0, 0])
        plot = CostPlot(w=11.0, h=4.9, x_min=0.4, x_max=60, x_ticks=(0.5, 1, 2, 5, 10, 20, 50),
                        y_min=0, y_max=80, y_ticks=(0, 20, 40, 60, 80), fs=18)
        plot.shift(np.array([-5.3, -2.62, 0]) - plot.x_axis.get_start())
        leg_new, leg_fab = self.legend([("Opus 5.6", OPUS_C), ("Fable 5.2", FABLE_C)], y=2.88, right=5.7)  # ends where the axis ends
        lines = {}
        for key, color, z in (("fable52", FABLE_C, 3), ("opus56", OPUS_C, 5)):
            pts = [(q["cost"], q["score"]) for q in FC[key]]
            lines[key] = (plot.line(pts, color, sw=5).set_z_index(z),
                          VGroup(*[dot(color, r=0.1).move_to(plot.p(*q)).set_z_index(z + 0.5) for q in pts]))
        (fab_l, fab_d), (new_l, new_d) = lines["fable52"], lines["opus56"]
        new_d[0].set_z_index(6.5)  # the cheapest setting, which the bracket starts from, over its close neighbour
        low, best = plot.p(FC_NEW_LOW["cost"], FC_NEW_LOW["score"]), plot.p(FC_FAB_BEST["cost"], FC_FAB_BEST["score"])
        y_b = plot.p(1, 26)[1]
        drops = VGroup(DashedLine(low + DOWN * 0.16, [low[0], y_b, 0], dash_length=0.07, dashed_ratio=0.5),
                       DashedLine(best + DOWN * 0.16, [best[0], y_b, 0], dash_length=0.07, dashed_ratio=0.5)).set_stroke(MUTED, 2)
        span_ = DoubleArrow([low[0], y_b, 0], [best[0], y_b, 0], buff=0, stroke_width=3.5, color=INK, tip_length=0.18,
                            max_tip_length_to_length_ratio=0.1)
        times = lbl(f"{FC_RATIO:.0f}×", fs=32, weight="BOLD")
        times.shift(np.array([(low[0] + best[0]) / 2, y_b + 0.38, 0]) - times.body.get_center())
        assert plot.x_labels.get_bottom()[1] > sheet.sheet.get_bottom()[1] + 0.12 and plot.p(1, 80)[1] < leg_new.get_bottom()[1] - 0.1

        self.voice(VO["z1"])
        self.play(FadeIn(sheet), run_time=0.4)
        self.play(Create(plot.x_axis), Create(plot.y_axis), FadeIn(plot.ticks), FadeIn(plot.labels),
                  FadeIn(leg_fab), Create(fab_l), FadeIn(fab_d), run_time=1.0)
        self.cue("beaten from below", ambient=lambda rt: throbs(list(fab_d), rt, amp=0.18))
        self.play(FadeIn(leg_new), Create(new_l), LaggedStart(*[FadeIn(d, scale=0.3) for d in new_d], lag_ratio=0.4),
                  run_time=1.0)
        self.cue("a fraction of the cost")
        self.play(Create(drops), run_time=0.4)
        self.play(GrowFromCenter(span_), FadeIn(times, shift=UP * 0.08), run_time=0.6)
        self.settle(ambient=lambda rt: throbs(list(new_d), rt, amp=0.2))
        self.wipe()


class _Scene(_Common, ExplainerScene):
    pass


class Intro(_Scene):
    def construct(self):
        self.play_intro()


class Scores(_Scene):
    def construct(self):
        self.scene_scores()


class Cost(_Scene):
    def construct(self):
        self.scene_cost()


class Engineer(_Scene):
    def construct(self):
        self.scene_engineer()


class Computer(_Scene):
    def construct(self):
        self.scene_computer()


class Pictures(_Scene):
    def construct(self):
        self.scene_pictures()


class Sonnet(_Scene):
    def construct(self):
        self.scene_sonnet()


class Block(_Scene):
    def construct(self):
        self.scene_block()


class Close(_Scene):
    def construct(self):
        self.scene_close()


class Outro(_Scene):
    def construct(self):
        self.play_outro()
