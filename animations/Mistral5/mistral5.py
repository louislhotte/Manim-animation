"""Why is everyone apologizing to Mistral? Mistral 5 Nano and Flash, read from their own weight files.

STORYBOARD (narrated: the voice sets the length of every beat)

    scene        question it answers              hero visual (fills the frame)                what moves                                        takeaway
    1 scoreboard what was there to apologize      the scoreboard: open-weight models, size     Large 4 lands at 1.1T and 24; nine other models    "Beaten by models half its
                 for?                             (log) against Intelligence Index             land; its size and its score tint the board        size."
    2 links      what did Mistral release?        the two torrent names, then the board        the names download, the small one is read part    (the board says it)
                                                                                               by part; Nano and Flash land on the board
    3 experts    where do 422B parameters sit?    the 13 weight files, their table of          files become one bar (96% experts), the bar       "A token wakes up 10 experts
                                                  contents, then a grid of 512 experts         unfolds into 512 cells; a router lights 10        of 512."
    4 shortcut   why is an expert so small, and   the real funnel 5632 > 1536 > 7168 > 1536    a packet through the funnel, which widens into    "Experts no longer wait for
                 what is the shortcut?            > 5632, then the block's wiring              the shared expert; then two packets side by side  attention."
    5 stack      how does it read a million       the real 92-letter layer pattern as a        letters drop into cells; needles in a million-    "At most 2,048 of a million
                 tokens?                          strip, a million-token ribbon, a memory      token ribbon merge into a sliver; a memory of     tokens get attention."
                                                                                               fixed size is rewritten 3 times per token
    6 fineprint  what should the apology not      the board again, the coding-agent bars,      the gap to Kimi, DeepSeek's lead; the licence     "Not bigger. Smaller, and
                 cover?                           the licence text; the 512 grid once more     lines light up on their words                     better."

Persistent motif: the scoreboard (scenes 1, 2, 6) and the 16 x 32 grid of experts (3, 6).
Real data: every number comes from ``facts.json``, written by ``bake.py`` from Mistral's
``params.json``, the headers of the 17 weight files, the two model cards, the licence and
Artificial Analysis as fetched on 19 Dec 2026. What is illustrative (which ten experts,
which positions, the memory's values) says so on screen.

    ./render.sh experts --quick --check      # one scene, 480p, edge scan + contact sheet
    ./render.sh full -q h                    # the film (1080p60)
Pacing knobs: M5_QUICK, M5_DELAY, M5_READ.
"""

from __future__ import annotations

import json
import math
import os
from pathlib import Path

import numpy as np
from manimx import *

# Manim wraps a Text at the width of the frame *in pixels*: the 92-letter layer pattern
# stays on one line at 1080p but breaks in the 256-pixel frames that time the cues
# (tools/narration/cue_times.py). Text is laid out for the film's own frame, whatever
# is being rendered.
import manimpango  # noqa: E402

if not getattr(manimpango.text2svg, "_film_frame", False):
    _text2svg = manimpango.text2svg

    def _text2svg_for_the_film(settings, size, line_spacing, disable_liga, file_name, start_x, start_y,
                               width, height, text, *rest, **kw):
        return _text2svg(settings, size, line_spacing, disable_liga, file_name, start_x, start_y,
                         max(width, 1920), max(height, 1080), text, *rest, **kw)

    _text2svg_for_the_film._film_frame = True
    manimpango.text2svg = _text2svg_for_the_film

HERE = Path(__file__).resolve().parent
VOICE = load_voice(HERE / "narration" / "voice.json", "M5")
FACTS = json.loads((HERE / "facts.json").read_text())
FLASH, NANO, AA = FACTS["models"]["flash"], FACTS["models"]["nano"], FACTS["aa"]
CARD = FACTS["cards"]

# ---- the film's colour language --------------------------------------------- #
MISTRAL_C = AMBER  # Mistral's own models
EXPERT_C = MINT  # routed experts (E)
GDP_C = SKY  # Gated DeltaProduct, the linear attention (M)
ATT_C = LILAC  # sparse attention (*), the shared full-width path
DENSE_C = MUTED  # dense feed-forward (-)
HOT = GOLD  # "this one"
LETTER_C = {"M": GDP_C, "E": EXPERT_C, "*": ATT_C, "-": DENSE_C}

# ---- the numbers (all from facts.json; the ones that are said are asserted) --- #
B = 1e9
F_TEXT = FLASH["text"] / B
F_ROUTED = FLASH["params"]["routed"] / B
F_SHARE = 100 * F_ROUTED / F_TEXT
_p = FLASH["params"]
REST = [
    ("attention", (_p["gdp"] + _p["sparse"]) / B),
    ("embeddings", (_p["embed_in"] + _p["embed_out"]) / B),
    ("shared experts", _p["shared"] / B),
    ("dense layers", _p["dense"] / B),
    ("other", (_p["moe_glue"] + _p["other"]) / B),
]
F_REST = sum(v for _, v in REST)
assert abs(F_ROUTED + F_REST - F_TEXT) < 1e-6
assert f"{F_SHARE:.1f}" == "96.1" and f"{F_ROUTED:.1f}" == "405.9" and f"{F_REST:.1f}" == "16.4"
N_EXP, TOP = FLASH["experts"], FLASH["top"]
assert (N_EXP, TOP, FLASH["letters"]["E"]) == (512, 10, 36)
DIM, LATENT, HIDDEN = FLASH["dim"], FLASH["latent"], FLASH["hidden"]
assert FLASH["per_expert"] == 2 * LATENT * HIDDEN and FLASH["shared_expert"] == 2 * DIM * HIDDEN
CONTEXT, TOPK = FLASH["context"], FLASH["topk"]
assert CONTEXT == 1_048_576 and CONTEXT // TOPK == N_EXP  # one position in 512, like the experts
LARGE4, A_NANO, A_FLASH = AA["large4"], AA["nano"], AA["flash"]
OTHERS = {m["name"]: m for m in AA["others"]}
assert (LARGE4["score"], A_NANO["score"], A_FLASH["score"]) == (24, 33, 37)
assert A_NANO["score"] - LARGE4["score"] == 9 and OTHERS["Kimi K3.1 Pro"]["score"] - A_FLASH["score"] == 6
SMALLER = [n for n, m in OTHERS.items() if m["params_b"] < LARGE4["params_b"]]
HIGHER = [n for n, m in OTHERS.items() if m["score"] > LARGE4["score"]]
assert (len(SMALLER), len(HIGHER), len(OTHERS)) == (7, 6, 9)
CODING = dict(zip(("Mistral 5 Flash", "DeepSeek V4.1 Flash"), map(float, CARD["flash"]["coding"]["total"][:2])))
assert CODING == {"Mistral 5 Flash": 43.1, "DeepSeek V4.1 Flash": 49.0}
GB = {k: FLASH["gb"][k] / B for k in ("expert_weights", "expert_scales", "rest")}
assert abs(sum(GB.values()) - FLASH["bytes"] / B) < 1e-9 and f"{sum(GB.values()):.2f}" == "258.26"
assert LARGE4["verdict"] == "bottom quartile of intelligence"
NANO_FILE = "NemoChonk.2026.Nano.95BA7B.MXFP4"  # the torrent names, as reported on 17 and 18 Dec
FLASH_FILE = "NemoChonk.2026.Flash.422BA24B.MXFP4"
HALF = [n for n, m in OTHERS.items() if m["params_b"] <= 0.55 * LARGE4["params_b"] and m["score"] > LARGE4["score"]]
assert sorted(HALF) == ["DeepSeek V4.1 Flash", "Inkling 2 Small", "Ling 3.2 Flash"]  # "beaten by models half its size"
assert (CARD["flash"]["intelligence"]["total"][0], CARD["nano"]["intelligence"]["total"][0]) == ("40.4", "35.7")
assert f"{FACTS['mistral7b']['params'] / B:.1f}" == "7.2" and FACTS["mistral7b"]["created"].startswith("2023-09")
ACTIVE_PCT = 100 * FLASH["card_active_b"] / FLASH["card_total_b"]
assert f"{ACTIVE_PCT:.1f}" == "5.7"  # "about six percent", "a few percent"
from datetime import date  # noqa: E402
assert (date(2026, 12, 17) - date(2026, 10, 29)).days == 49  # "seven weeks"
AA_NOTE = (f"Artificial Analysis Intelligence Index {AA['version']}, as published on 19 Dec 2026. "
           "Mistral 5 and DeepSeek at max effort, Large 4 at high.")
AA_NOTE2 = (f"Index {AA['version']} (19 Dec 2026), max effort, Large 4 at high. "
            "Mistral's cards print v5.0.2: Flash 40.4, Nano 35.7.")

RNG = np.random.default_rng(5)


# ---- the script: every line the narrator says (numbers spelled out) ----------- #
VO = {
    "intro": "Why is everyone apologizing to Mistral? Start with a scoreboard. Then open the weights.",
    "s1a": ("Start with Large 4, shipped in October: Mistral's biggest model ever, with more than a trillion parameters. "
            "On today's Artificial Analysis index, it scores twenty four: the bottom quartile of large open models."),
    "s1b": ("Now add nine of the leading open-weight models, as the board stands this week. "
            "Most are smaller. Most score higher. "
            "The two best are Chinese, and the very best is also the biggest: Kimi, at two point eight trillion parameters. "
            "But Mistral's biggest model was being beaten by models half its size."),
    "s2a": ("Then, on December seventeenth, Mistral posts two magnet links. No words. Just two file names, "
            "the way it released its first models three years ago."),
    "s2b": ("Read the small one. Ninety five billion parameters. Seven billion active for each token: "
            "about the size of the whole Mistral 7B, three years ago. Four-bit expert weights. "
            "Sixty three gigabytes in all, small enough for a single GPU."),
    "s2c": ("Now put them on the board. Nano scores thirty three: nine points above Large 4, at less than a tenth of its size. "
            "Flash scores thirty seven. Only two open models beat it, and both have more parameters."),
    "s3a": ("How is it built? Open the big one, Flash. Every weight file begins with a table of contents. "
            "We read all thirteen: seventy seven thousand tensors, and not one weight downloaded."),
    "s3b": ("Add up the shapes, and ninety six percent of Flash's language model sits in one place: small networks called experts. "
            "Five hundred and twelve of them, in each of thirty six layers. "
            "Each of their weights is stored in four bits, which is how the whole model fits in two hundred and fifty eight gigabytes."),
    "s3c": ("For every token, a router scores all of them, and runs only ten. One shared expert always runs. "
            "So each token wakes up under two percent of the routed experts. "
            "Add everything that always runs, and that is twenty four billion parameters out of four hundred and twenty two: "
            "about six percent."),
    "s4a": ("Each expert is small on purpose. Flash's working vector holds five thousand six hundred and thirty two numbers. "
            "Before the experts see it, it is squeezed down to fifteen hundred and thirty six."),
    "s4b": ("So one expert costs twenty two million parameters. "
            "The shared expert works at full width, and costs eighty one million."),
    "s4c": ("And here is the shortcut. Usually, experts wait for attention to finish. "
            "Here, the router and the ten experts read the token before attention runs, so both can work at the same time. "
            "Only the shared expert waits."),
    "s5a": "Here is Flash's whole stack, the way Mistral wrote it: one letter per layer, ninety two letters.",
    "s5b": ("E is an expert layer. The star is ordinary attention, and only twelve layers have it. Even that is sparse. "
            "With a million tokens of context, an indexer picks at most two thousand and forty eight of them "
            "for each new token: one in five hundred and twelve."),
    "s5c": ("M marks forty layers of a linear attention called Gated DeltaProduct. "
            "It keeps a memory of fixed size, and rewrites it three times per token. "
            "A longer context does not make that memory bigger."),
    "s6a": ("So, is Mistral owed an apology? For doing more with less, yes. But read the fine print. "
            "Flash is not the best open model: Kimi still leads by six points. "
            "And on coding agents, DeepSeek wins, forty nine to forty three."),
    "s6b": ("The weights are open, but not open source. Run them as a service, or make more than a billion dollars a year in revenue, "
            "and you need a separate licence from Mistral. Mistral did not do it alone: "
            "both models were pretrained with NVIDIA, and parts of the design come from NVIDIA's Nemotron and from DeepSeek. "
            "And both are still previews."),
    "s6c": ("So what changed in seven weeks? Not size: Mistral went smaller. "
            "The files show how each token wakes up only a few percent of the model. "
            "What they cannot show is the training that made those few percent this good."),
    "outro": "Not bigger. Smaller, and better. Thanks for watching.",
}


# ---- small formatters --------------------------------------------------------- #
def size_str(b):
    return f"{b / 1000:g}T" if b >= 1000 else f"{b:g}B"


def lighter(c, k=0.62):
    return mix(MUTED, c, k)


# ---- the scoreboard (the film's first motif) ---------------------------------- #
class Board(VGroup):
    """Open-weight models: total parameters (log) against the Intelligence Index."""

    X0, X1, Y0, Y1 = 28.0, 3600.0, 8.0, 48.0
    XT = ((50, "50B"), (100, "100B"), (200, "200B"), (500, "500B"), (1000, "1T"), (2000, "2T"))
    YT = (10, 20, 30, 40)

    def __init__(self, w=10.4, h=4.4):
        super().__init__()
        self.plot = Rectangle(width=w, height=h, stroke_width=0, fill_opacity=0)
        dl, dr, ul = (self.plot.get_corner(c) for c in (DL, DR, UL))
        grid, labels = VGroup(), VGroup()
        for v in self.YT:
            y = self.at(self.X0, v)[1]
            grid.add(Line([dl[0], y, 0], [dr[0], y, 0]).set_stroke(FAINT, 1.2))
            labels.add(txt(str(v), fs=18, color=MUTED).next_to([dl[0], y, 0], LEFT, buff=0.14))
        for v, s in self.XT:
            x = self.at(v, self.Y0)[0]
            grid.add(Line([x, dl[1], 0], [x, dl[1] + 0.09, 0]).set_stroke(MUTED, 2))
            labels.add(txt(s, fs=18, color=MUTED).next_to([x, dl[1], 0], DOWN, buff=0.14))
        axes = VGroup(Line(dl, dr), Line(dl, ul)).set_stroke(MUTED, 2.5)
        ytitle = txt("Intelligence Index", fs=18, color=MUTED).next_to(ul, UP, buff=0.14).align_to(ul + LEFT * 0.42, LEFT)
        xtitle = txt("total parameters (log scale)", fs=18, color=MUTED).next_to(dl, DOWN, buff=0.5).align_to(dl, LEFT)
        self.chrome = VGroup(grid, axes, labels, ytitle, xtitle)
        self.add(self.plot, self.chrome)

    def at(self, params_b, score):
        dl = self.plot.get_corner(DL)
        fx = (math.log10(params_b) - math.log10(self.X0)) / (math.log10(self.X1) - math.log10(self.X0))
        fy = (score - self.Y0) / (self.Y1 - self.Y0)
        return dl + RIGHT * fx * self.plot.width + UP * fy * self.plot.height

    def mark(self, m, color=MUTED, side=RIGHT, fs=17, bold=False, sub=None, sub_up=False, name=True, r=0.085):
        """A model: its dot, its name beside it and (optionally) a small line of numbers."""
        dot = Dot(self.at(m["params_b"], m["score"]), radius=r, color=color).set_z_index(3)
        g = VGroup(dot)
        g.dot, g.label, g.sub = dot, None, None
        if name:
            g.label = txt(m["name"], fs=fs, color=color if bold else lighter(INK), weight="BOLD" if bold else "NORMAL")
            g.label.next_to(dot, side, buff=0.05 if side is UR else 0.17)
            g.add(g.label)
        if sub:
            g.sub = txt(sub, fs=16, color=MUTED)
            edge = LEFT if side is RIGHT else RIGHT
            g.sub.next_to(g.label, UP if sub_up else DOWN, buff=0.08, aligned_edge=edge)
            g.add(g.sub)
        return g

    def region(self, x0, x1, y0, y1, color=MISTRAL_C, opacity=0.09):
        """A tinted part of the board (everything smaller, everything higher...)."""
        a, b = self.at(x0, y0), self.at(x1, y1)
        r = Rectangle(width=b[0] - a[0], height=b[1] - a[1], stroke_width=0, fill_color=color, fill_opacity=opacity)
        return r.move_to((a + b) / 2).set_z_index(-2)

    def others(self, names=True, only=(), kimi=LEFT):
        """The nine other open-weight models of the Artificial Analysis table."""
        side = {"Ling 3.2 Flash": LEFT, "Tencent Hy4": LEFT, "Qwen4 35B": UR, "Kimi K3.1 Pro": kimi}
        out = {}
        for n, m in OTHERS.items():
            out[n] = self.mark(m, side=side.get(n, RIGHT), name=names or n in only)
        return out


def parts(g):
    """A marked model as loose pieces (a dot, a name): each is animated by itself."""
    return [m for m in (g.dot, g.label, g.sub) if m is not None]


# ---- the grid of experts (the film's second motif) ------------------------------ #
class ExpertGrid(VGroup):
    """One MoE layer: 512 routed experts as 16 rows of 32 cells."""

    def __init__(self, cell=0.18, gap=0.03, rows=16, cols=32, color=EXPERT_C, rest=0.24):
        super().__init__()
        self.rows, self.cols, self.hue, self.rest = rows, cols, color, rest
        pitch = cell + gap
        for r in range(rows):
            for c in range(cols):
                s = Square(side_length=cell, stroke_width=0, fill_color=color, fill_opacity=rest)
                s.move_to([(c - (cols - 1) / 2) * pitch, ((rows - 1) / 2 - r) * pitch, 0])
                self.add(s)
        self.gold = np.zeros(rows * cols)  # 1 = this expert runs for the current token
        self.level = rest  # opacity of an expert that does not run

    def scores(self, seed):
        return np.random.default_rng(seed).random(len(self))

    def paint(self, glow=None):
        for i, s in enumerate(self):
            g = float(self.gold[i])
            base = self.level + (float(glow[i]) if glow is not None else 0.0)
            s.set_fill(mix(self.hue, HOT, g), opacity=min(1.0, base + (1.0 - base) * g))
        return self

    def wave(self, scores, run_time):
        """The router scores every expert: a wave crosses the grid, each cell as
        bright as its score."""
        col = (np.arange(len(self)) % self.cols) / self.cols

        def step(g, a):
            front = a * 1.5 - 0.25
            g.paint((0.12 + 0.6 * scores) * np.exp(-(((col - front) / 0.13) ** 2)))

        return UpdateFromAlphaFunc(self, step, run_time=run_time, rate_func=linear)

    def twinkle(self, run_time, period=1.1):
        """The experts that run keep running: their light breathes."""
        n = max(1, round(run_time / period))

        def step(g, a):
            k = 0.5 - 0.5 * math.cos(2 * math.pi * n * a)
            for i, s in enumerate(g):
                if g.gold[i] > 0.5:
                    s.set_fill(HOT, opacity=1.0 - 0.5 * k)

        return UpdateFromAlphaFunc(self, step, run_time=run_time, rate_func=linear)

    def shimmer(self, run_time):
        """Every expert in turn, softly: "all 512 of them"."""
        return self.wave(np.full(len(self), 0.35), run_time)

    def pick(self, scores, run_time=0.9, k=TOP):
        """Only the ``k`` best run: they turn gold, the ones that ran before go dark."""
        top = np.zeros(len(self))
        top[np.argsort(scores)[-k:]] = 1.0
        was = {}

        def step(g, a):
            if not was:  # the state the grid is in when this animation starts
                was.update(gold=g.gold.copy(), level=g.level)
            g.gold = was["gold"] + (top - was["gold"]) * a
            g.level = was["level"] + (0.13 - was["level"]) * a
            g.paint()

        return UpdateFromAlphaFunc(self, step, run_time=run_time)


class Memory(VGroup):
    """The state of a linear-attention layer: a matrix of fixed size, rewritten as
    tokens go by (its values here are drawn at random: the point is its size)."""

    def __init__(self, n=8, cell=0.2, gap=0.03, color=GDP_C, frames=80):
        super().__init__()
        pitch = cell + gap
        for r in range(n):
            for c in range(n):
                s = Square(side_length=cell, stroke_width=0, fill_color=color, fill_opacity=0.3)
                s.move_to([(c - (n - 1) / 2) * pitch, ((n - 1) / 2 - r) * pitch, 0])
                self.add(s)
        rng = np.random.default_rng(11)
        v = rng.random((frames, n * n))
        for f in range(1, frames):  # each rewrite changes a part of the memory, not all of it
            keep = rng.random(n * n) > 0.35
            v[f, keep] = v[f - 1, keep]
        self.frames = 0.12 + 0.8 * v
        self.k = 0.0
        self.show(0.0)

    def show(self, k):
        self.k = k
        k = k % (len(self.frames) - 1)
        i, f = int(k), k - int(k)
        ops = (1 - f) * self.frames[i] + f * self.frames[i + 1]
        for s, o in zip(self, ops):
            s.set_fill(opacity=float(o))
        return self

    def advance(self, rewrites, run_time):
        """``rewrites`` more rewrites of the memory, from where it is."""
        was = {}

        def step(m, a):
            if not was:
                was["k"] = m.k
            m.show(was["k"] + rewrites * a)

        return UpdateFromAlphaFunc(self, step, run_time=run_time, rate_func=linear)


def sweep(mob, run_time, color=HOT, width=0.55, lap=1.7):
    """A band of light that crosses ``mob`` from left to right, again and again:
    "all of these" (the files being read, the share of the bar being talked about)."""
    band = Rectangle(width=width, height=mob.height + 0.05, stroke_width=0, fill_color=color, fill_opacity=0.0)
    x0, x1, y = mob.get_left()[0] + width / 2, mob.get_right()[0] - width / 2, mob.get_center()[1]
    n = max(1, round(run_time / lap))

    def step(b, a):
        u = (a * n) % 1.0 if a < 1 else 1.0
        b.move_to([x0 + (x1 - x0) * u, y, 0])
        b.set_fill(color, opacity=0.5 * math.sin(math.pi * u))

    return UpdateFromAlphaFunc(band, step, run_time=run_time, rate_func=linear, remover=True)


def blink(mob, run_time, period=0.9):
    """A caret that blinks for ``run_time`` and ends lit."""
    def step(m, a):
        on = a >= 1 or (a * run_time / period) % 1.0 < 0.55
        m.set_fill(opacity=0.9 if on else 0.0)

    return UpdateFromAlphaFunc(mob, step, run_time=run_time, rate_func=linear)


def funnel(a, b, color, fill=0.16):
    """The weight matrix between two vector bars, as the trapezoid that joins them."""
    pts = [a.get_corner(UR), b.get_corner(UL), b.get_corner(DL), a.get_corner(DR)]
    return Polygon(*pts, stroke_color=color, stroke_width=1.5, stroke_opacity=0.7, fill_color=color, fill_opacity=fill)


class _Common(NarratedMixin):
    pace = Pace.from_env("M5", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "Why is everyone apologizing to Mistral?"
    SUBTITLE = "Mistral 5 Nano and Flash, read from their own weight files"
    TAGLINE = "what two magnet links changed in December 2026"
    RECAP = "Not bigger. Smaller, and better."
    RULE_COLOR = MISTRAL_C
    SCENES = ("scoreboard", "links", "experts", "shortcut", "stack", "fineprint")
    TRACE_ENV = "M5_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("M5_WPS", 2.5))
    VO_PAD = 0.7

    def intro_emblem(self):
        """Ten of 512, in small: the film's answer sits on its title card."""
        g = ExpertGrid(cell=0.085, gap=0.022, rows=4, cols=10, rest=0.3)
        g.gold[[3, 17, 26, 38]] = 1.0
        return g.paint()

    def play_intro(self):
        self.over_card(VO["intro"])
        super().play_intro()

    def play_outro(self):
        self.over_card(VO["outro"])
        super().play_outro()

    def dateline(self, text):
        """The day a scene is about, top right (the header owns the top left)."""
        d = txt(text, fs=22, color=MUTED)
        return d.move_to([0, 3.27, 0]).align_to([config.frame_x_radius - 0.5, 0, 0], RIGHT)

    def clear_stage(self, *keep, rt=0.6):
        """Fade everything but ``keep`` (the header, a note): a change of picture
        inside a scene."""
        gone = [m for m in self.mobjects if not any(m is k for k in keep)]
        for m in gone:
            m.clear_updaters()
        if gone:
            self.play(*[FadeOut(m) for m in gone], run_time=rt)
        self._cap = None
        self.hlrect = None

    # ---- 1 · The scoreboard: where Large 4 stands ----------------------------- #
    def scene_scoreboard(self):
        head = self.header("1 · The scoreboard", MISTRAL_C)
        board = Board(w=11.6, h=4.7).move_to([0.45, -0.25, 0])
        note = self.note(AA_NOTE)
        large = board.mark(LARGE4, MISTRAL_C, RIGHT, fs=20, bold=True, sub=f"{size_str(LARGE4['params_b'])} parameters · Oct 2026")
        others = board.others()

        day = self.dateline("as it stands on 19 December 2026")
        self.voice(VO["s1a"])
        self.play(FadeIn(board.chrome), FadeIn(note), FadeIn(day), run_time=0.5)
        self.cue("Large 4")
        # the model travels to its place: along the size axis first, then up to its score
        u, sc = ValueTracker(math.log10(Board.X0 * 1.3)), ValueTracker(Board.Y0)
        text = {"sub": None}
        here = lambda: board.at(10 ** u.get_value(), sc.get_value())
        # while it rides the size axis its name sits above the tick labels; it settles beside the dot as the dot rises
        lift = lambda: UP * 0.6 * (1 - (sc.get_value() - Board.Y0) / (LARGE4["score"] - Board.Y0))
        name_at = lambda: txt(LARGE4["name"], fs=20, color=MISTRAL_C, weight="BOLD").next_to(here(), RIGHT, buff=0.255).shift(lift())

        def sub_at():
            v = 10 ** u.get_value()
            size = f"{v / 1000:.2f}T" if v >= 1000 else f"{v:.0f}B"
            return txt(text["sub"] or f"{size} parameters", fs=16, color=MUTED).next_to(name_at(), DOWN, buff=0.08, aligned_edge=LEFT)

        live = [always_redraw(lambda: Dot(here(), radius=0.085, color=MISTRAL_C).set_z_index(3)),
                always_redraw(name_at), always_redraw(sub_at)]
        self.add(*live)
        self.play(u.animate.set_value(math.log10(LARGE4["params_b"])), run_time=self.span("a trillion", floor=1.2))
        text["sub"] = f"{size_str(LARGE4['params_b'])} parameters · Oct 2026"
        rail = always_redraw(lambda: DashedLine(board.at(Board.X0, sc.get_value()), here(), dash_length=0.1)
                             .set_stroke(MISTRAL_C, 2, opacity=0.8))
        self.add(rail)
        self.play(sc.animate.set_value(LARGE4["score"]), run_time=self.span("twenty four", floor=1.2))
        y24 = board.at(Board.X0, LARGE4["score"])
        guide = DashedLine(y24, large.dot.get_center(), dash_length=0.1).set_stroke(MISTRAL_C, 2, opacity=0.8)
        score = txt(str(LARGE4["score"]), fs=22, color=MISTRAL_C, weight="BOLD").next_to(y24, LEFT, buff=0.14)
        for m in live + [rail]:
            m.clear_updaters()
        self.remove(*live, rail)
        self.add(guide, *parts(large))
        self.play(FadeIn(score, shift=RIGHT * 0.1), Indicate(large.dot, color=MISTRAL_C, scale_factor=2.4), run_time=0.7)
        self.cue("the bottom quartile", ambient=lambda rt: [Throb(large.dot, rt, amp=0.9)])
        v1, v2 = LARGE4["verdict"].split(" of ")
        quote = VGroup(txt(f"“{v1}", fs=19, color=MISTRAL_C, slant=ITALIC), txt(f"of {v2}”", fs=19, color=MISTRAL_C, slant=ITALIC))
        quote.arrange(DOWN, buff=0.08, aligned_edge=LEFT).next_to(large.sub, DOWN, buff=0.18, aligned_edge=LEFT)
        who = txt("Artificial Analysis", fs=16, color=MUTED).next_to(quote, DOWN, buff=0.1, aligned_edge=LEFT)
        self.play(FadeIn(quote, shift=UP * 0.08), FadeIn(who), run_time=0.6)
        self.hold(ambient=lambda rt: [Throb(large.dot, rt, amp=0.9), Throb(quote, rt, amp=0.05)])

        self.voice(VO["s1b"])
        self.cue("Now add")
        rest = [p for o in others.values() for p in parts(o)]
        self.play(LaggedStart(*[FadeIn(p, scale=0.7) for p in rest], lag_ratio=0.08),
                  run_time=self.span("Most are smaller", floor=1.2))
        # its size and its score cut the board in four
        X0, X1, Y0, Y1 = Board.X0, Board.X1, Board.Y0, Board.Y1
        left = board.region(X0, LARGE4["params_b"], Y0, Y1)
        tag1 = pill(f"{len(SMALLER)} of {len(OTHERS)} are smaller", MISTRAL_C, fs=18)
        tag1.next_to(board.at(LARGE4["params_b"], Y1), DL, buff=0.14)
        self.play(FadeIn(left), FadeIn(tag1, shift=LEFT * 0.1),
                  *[Indicate(others[n].dot, color=HOT, scale_factor=1.9) for n in SMALLER], run_time=1.0)
        self.cue("Most score higher")
        above = board.region(X0, X1, LARGE4["score"], Y1)
        tag2 = pill(f"{len(HIGHER)} of {len(OTHERS)} score higher", MISTRAL_C, fs=18)
        tag2.next_to(board.at(X0, Y1), DR, buff=0.14)
        self.play(FadeIn(above), FadeIn(tag2, shift=DOWN * 0.1),
                  *[Indicate(others[n].dot, color=HOT, scale_factor=1.9) for n in HIGHER], run_time=1.0)
        self.cue("The two best")
        best = [others["Kimi K3.1 Pro"], others["DeepSeek V4.1 Flash"]]
        rings = VGroup(*[Circle(radius=0.16, color=HOT, stroke_width=3).move_to(b.dot) for b in best])
        self.play(LaggedStart(*[Create(r) for r in rings], lag_ratio=0.4), run_time=0.9)
        self.cue("Kimi", ambient=lambda rt: throbs([r for r in rings], rt, amp=0.25))
        kimi = others["Kimi K3.1 Pro"]
        big = pill(size_str(OTHERS["Kimi K3.1 Pro"]["params_b"]), HOT, fs=19).next_to(kimi.dot, DOWN, buff=0.28)
        self.play(FadeIn(big, shift=UP * 0.1), kimi.label.animate.set_color(HOT), run_time=0.6)
        self.cue("But Mistral's biggest", ambient=lambda rt: throbs([r for r in rings], rt, amp=0.12))
        half = [others[n] for n in HALF]
        halos = VGroup(*[Circle(radius=0.16, color=MISTRAL_C, stroke_width=3).move_to(o.dot) for o in half])
        self.play(FadeOut(rings), FadeOut(big), kimi.label.animate.set_color(lighter(INK)), run_time=0.4)
        self.play(LaggedStart(*[Create(h) for h in halos], lag_ratio=0.3), *[o.label.animate.set_color(INK) for o in half],
                  self.keep("Beaten by models half its size."), run_time=0.9)
        self.settle(ambient=lambda rt: throbs([h for h in halos], rt, amp=0.12))
        self.wipe()

    # ---- 2 · Two links: the release, then the board again -------------------- #
    def scene_links(self):
        head = self.header("2 · Two links", MISTRAL_C)
        x0 = -6.25
        rows = []
        for name, model, y in ((NANO_FILE, NANO, 1.75), (FLASH_FILE, FLASH, 0.3)):
            t = put(mono(name, fs=30, color=INK, disable_ligatures=True), x0, y)
            track = put(Rectangle(width=9.6, height=0.16, stroke_width=0, fill_color=FAINT, fill_opacity=0.8), x0, y - 0.45)
            v = ValueTracker(0.0)
            total = model["bytes"] / B
            bar = always_redraw(lambda v=v, total=total, track=track: put(
                Rectangle(width=max(0.01, 9.6 * v.get_value() / total), height=0.16, stroke_width=0,
                          fill_color=MISTRAL_C, fill_opacity=1.0), x0, track.get_center()[1]))
            num = live_number(v, fmt="{:.1f} GB", fs=24, color=INK,
                              anchor=lambda m, track=track: put(m, track.get_right()[0] + 0.3, track.get_center()[1]))
            rows.append(dict(name=t, track=track, v=v, total=total, bar=bar, num=num))
        nano, flash = rows
        note = self.note("File names as reported on 17 and 18 Dec 2026. Sizes: the files on Hugging Face. Hardware: the model cards.")

        day = self.dateline("17 December 2026")
        self.voice(VO["s2a"])
        caret = Rectangle(width=0.17, height=0.36, stroke_width=0, fill_color=INK, fill_opacity=0.9)
        caret.move_to(nano["name"][0]).align_to(nano["name"], LEFT)
        self.play(FadeIn(note), FadeIn(day), FadeIn(caret), run_time=0.5)
        self.cue("two magnet links", ambient=lambda rt: [blink(caret, rt)])
        self.remove(caret)
        for r in rows:
            self.play(LaggedStart(*[FadeIn(ch) for ch in r["name"]], lag_ratio=0.06), run_time=0.9)
        self.play(*[FadeIn(r["track"]) for r in rows], run_time=0.3)
        for r in rows:
            self.add(r["bar"], r["num"])
        rt = self.span(floor=2.2)
        first = txt("Mistral 7B and Mixtral went out by torrent too, in 2023", fs=21, color=MUTED)
        put(first, x0, -1.1)
        t_first = max(0.5, self.until("the way it released"))
        self.play(nano["v"].animate(run_time=rt * nano["total"] / flash["total"] + 0.6, rate_func=linear).set_value(nano["total"]),
                  flash["v"].animate(run_time=rt, rate_func=linear).set_value(flash["total"]),
                  Succession(Wait(max(0.05, min(t_first, rt - 0.7))), FadeIn(first, shift=UP * 0.08, run_time=0.6)))
        self.hold()

        # the small one, read part by part
        self.voice(VO["s2b"])
        sizes = []
        for r in rows:
            r["num"].clear_updaters()
            r["bar"].clear_updaters()
            s = pill(f"{r['total']:.1f} GB", MISTRAL_C, fs=20).next_to(r["name"], RIGHT, buff=0.35)
            sizes.append(s)
        self.play(*[FadeOut(r[k]) for r in rows for k in ("track", "bar", "num")], FadeOut(first), run_time=0.4)
        self.play(FadeIn(sizes[0]), FadeIn(sizes[1]), run_time=0.4)
        self.play(flash["name"].animate.shift(DOWN * 1.15).set_opacity(0.4),
                  sizes[1].animate.shift(DOWN * 1.15).set_opacity(0.4), run_time=0.6)

        def part(token, text, level, align, color=HOT):
            i = NANO_FILE.index(token)
            glyphs = nano["name"][i:i + len(token)]
            lab = txt(text, fs=23, color=color)
            y = 1.75 - 0.66 - 0.5 * level
            x = glyphs.get_center()[0]
            lab.move_to([x, y, 0]).align_to(glyphs, align)
            wire = Line([x, glyphs.get_bottom()[1] - 0.07, 0], [x, y + 0.22, 0]).set_stroke(color, 2, opacity=0.8)
            return glyphs, lab, wire

        said = [("95B", f"{NANO['card_total_b']}B parameters", 0, RIGHT, "Ninety five"),
                ("A7B", f"{NANO['card_active_b']}B active per token", 1, LEFT, "Seven billion"),
                ("MXFP4", "4-bit expert weights", 0, LEFT, "Four-bit")]
        last = None
        for token, text, level, align, phrase in said:
            g, lab, wire = part(token, text, level, align)
            self.cue(phrase, ambient=(lambda rt, m=last: [Throb(m, rt, amp=0.07)]) if last is not None else None)
            self.play(g.animate.set_color(HOT), Create(wire), FadeIn(lab, shift=DOWN * 0.08), run_time=0.6)
            last = lab
            if token == "A7B":
                self.cue("Mistral 7B", ambient=lambda rt, m=lab: [Throb(m, rt, amp=0.07)])
                old = txt(f"Mistral 7B (2023): {FACTS['mistral7b']['params'] / B:.1f}B in all", fs=20, color=MUTED).next_to(lab, RIGHT, buff=0.45)
                self.play(FadeIn(old, shift=LEFT * 0.1), run_time=0.5)
                last = old
        self.cue("Sixty three", ambient=lambda rt, m=last: [Throb(m, rt, amp=0.07)])
        self.play(glow(sizes[0][0], HOT, rt=1.0), run_time=1.0)
        self.cue("single GPU")

        def gpus(n, color):
            g = VGroup(*[chip("H100", color, fs=17, w=0.82, h=0.52) for _ in range(n)]).arrange(RIGHT, buff=0.1)
            return g

        g1 = VGroup(line_txt("Nano runs on", fs=24, color=INK), gpus(1, HOT)).arrange(RIGHT, buff=0.3)
        g8 = VGroup(line_txt("Flash needs", fs=24, color=MUTED), gpus(8, MUTED)).arrange(RIGHT, buff=0.3)
        VGroup(g1, g8).arrange(RIGHT, buff=0.8).move_to([0, -2.1, 0])
        alt = txt("or 4 × H200, or 2 × B200 or B300", fs=18, color=MUTED).next_to(g8[1], DOWN, buff=0.16, aligned_edge=RIGHT)
        self.play(FadeIn(g1, shift=UP * 0.12), run_time=0.6)
        self.play(FadeIn(g8, shift=UP * 0.12), FadeIn(alt), run_time=0.6)
        self.hold(ambient=lambda rt: [Throb(g1[1], rt, amp=0.08)])

        # on the board
        self.clear_stage(head, day)
        board = Board(w=11.6, h=4.7).move_to([0.45, -0.25, 0])
        note = self.note(AA_NOTE2)
        large = board.mark(LARGE4, MISTRAL_C, RIGHT, fs=20, bold=True, sub=f"{size_str(LARGE4['params_b'])} · {LARGE4['score']}")
        others = board.others()
        nano_m = board.mark(A_NANO, HOT, RIGHT, fs=20, bold=True, r=0.11,
                            sub=f"{size_str(A_NANO['params_b'])} · {A_NANO['score']}")
        flash_m = board.mark(A_FLASH, HOT, LEFT, fs=20, bold=True, r=0.11, sub_up=True,
                             sub=f"{size_str(A_FLASH['params_b'])} · {A_FLASH['score']}")
        self.voice(VO["s2c"])
        before = [p for o in others.values() for p in parts(o)] + parts(large)
        self.play(FadeIn(board.chrome), FadeIn(note), *[FadeIn(p) for p in before], run_time=1.0)
        self.cue("Nano scores")
        self.play(FadeIn(nano_m.dot, scale=3.0), FadeIn(nano_m.label, shift=RIGHT * 0.1), FadeIn(nano_m.sub), run_time=0.7)
        self.play(ripple(nano_m.dot, color=HOT, buff=0.1, grow=1.8), run_time=0.7)
        self.cue("nine points")
        corner = np.array([nano_m.dot.get_center()[0], large.dot.get_center()[1], 0])
        level = DashedLine(large.dot.get_center(), corner, dash_length=0.1).set_stroke(MISTRAL_C, 2, opacity=0.8)
        rise = Arrow(corner, nano_m.dot.get_center(), buff=0.14, color=HOT, stroke_width=4,
                     max_tip_length_to_length_ratio=0.2)
        plus = txt(f"+{A_NANO['score'] - LARGE4['score']} points", fs=20, color=HOT, weight="BOLD").next_to(rise, LEFT, buff=0.12)
        self.play(Create(level), run_time=0.6)
        self.play(GrowArrow(rise), FadeIn(plus, shift=RIGHT * 0.1), run_time=0.6)
        self.cue("less than a tenth")
        tenth = txt("less than a tenth of the size", fs=19, color=MISTRAL_C).next_to(level, DOWN, buff=0.12)
        self.play(FadeIn(tenth, shift=UP * 0.08), run_time=0.5)
        self.cue("Flash scores")
        self.play(FadeIn(flash_m.dot, scale=3.0), FadeIn(flash_m.label, shift=LEFT * 0.1), FadeIn(flash_m.sub), run_time=0.7)
        self.play(ripple(flash_m.dot, color=HOT, buff=0.1, grow=1.8), run_time=0.7)
        self.cue("Only two")
        best = [others["Kimi K3.1 Pro"], others["DeepSeek V4.1 Flash"]]
        rings = [Circle(radius=0.16, color=MUTED, stroke_width=3).move_to(b.dot) for b in best]
        self.play(*[Create(r) for r in rings], *[b.label.animate.set_color(INK) for b in best], run_time=0.7)
        self.settle(ambient=lambda rt: throbs([nano_m.dot, flash_m.dot], rt, amp=0.3))
        self.wipe()

    # ---- 3 · Ten of 512: where the parameters are ----------------------------- #
    def scene_experts(self):
        head = self.header("3 · Ten of 512", EXPERT_C)
        W, y_bar = 11.6, 2.22
        total_bytes = sum(FLASH["shards"])
        shards, x = VGroup(), -W / 2
        for b in FLASH["shards"]:
            w = (W - 0.06 * 12) * b / total_bytes
            body = Rectangle(width=w, height=0.42, stroke_color=MUTED, stroke_width=1.5, fill_color=PANEL, fill_opacity=1.0)
            body.move_to([x + w / 2, y_bar, 0])
            toc = Rectangle(width=0.09, height=0.42, stroke_width=0, fill_color=FAINT, fill_opacity=1.0).align_to(body, LEFT).set_y(y_bar)
            shards.add(VGroup(body, toc))
            x += w + 0.06
        files = txt(f"{len(FLASH['shards'])} weight files · {FLASH['bytes'] / B:.1f} GB", fs=22, color=INK)
        files.next_to(shards, UP, buff=0.16).align_to(shards, LEFT)
        note = self.note("From the headers of Flash's 13 safetensors files. U8 packs two 4-bit weights in a byte.")

        spec = [(0, f"{k:<42s}{dt:<6s}{shape}") for k, dt, shape in FLASH["toc"]]
        spec.insert(5, (0, "..."))
        panel, lines = code_panel(spec, {"U8": NUM, "BF16": FUNC}, title="headers of files " + " and ".join(map(str, FLASH["toc_files"])) + f" of {len(FLASH['shards'])}",
                                  fs=19, target_w=10.6, target_h=3.5, comment=None)
        panel.move_to([0, -0.95, 0])
        n = ValueTracker(0)
        count = live_number(n, fmt="{:,.0f} tensors read", fs=24, color=HOT, anchor=lambda m: put(m, -W / 2, 1.55))
        zero = txt("weights downloaded: 0", fs=22, color=MUTED)
        zero.move_to([0, 1.55, 0]).align_to(shards, RIGHT)

        self.voice(VO["s3a"])
        self.play(FadeIn(note), run_time=0.4)
        self.cue("Open the big one")
        self.play(LaggedStart(*[FadeIn(s, shift=DOWN * 0.15) for s in shards], lag_ratio=0.08), FadeIn(files), run_time=1.2)
        self.cue("table of contents", ambient=lambda rt: [sweep(shards, rt)])
        self.play(LaggedStart(*[s[1].animate.set_fill(HOT) for s in shards], lag_ratio=0.08),
                  FadeIn(panel, shift=UP * 0.15), run_time=1.2)
        self.cue("We read all thirteen")
        self.add(count)
        self.play(n.animate.set_value(FLASH["tensors"]), FadeIn(zero), run_time=self.span("and not one", floor=1.5), rate_func=linear)
        self.hold(ambient=lambda rt: throbs([s[1] for s in shards], rt, amp=0.3))

        # the shapes, added up
        self.voice(VO["s3b"])
        w_e = W * F_ROUTED / F_TEXT
        bar_e = Rectangle(width=w_e, height=0.42, stroke_width=0, fill_color=EXPERT_C, fill_opacity=0.9)
        bar_e.move_to([-W / 2 + w_e / 2, y_bar, 0])
        bar_r = Rectangle(width=W - w_e - 0.05, height=0.42, stroke_width=0, fill_color=INK, fill_opacity=0.75)
        bar_r.move_to([W / 2 - (W - w_e - 0.05) / 2, y_bar, 0])
        lab_e = txt(f"routed experts · {F_ROUTED:.1f}B · {F_SHARE:.1f}%", fs=22, color=EXPERT_C, weight="BOLD")
        lab_e.next_to(bar_e, UP, buff=0.16).align_to(bar_e, LEFT)
        lab_r = txt(f"everything else · {F_REST:.1f}B", fs=20, color=INK)
        lab_r.next_to(bar_r, UP, buff=0.16).align_to(bar_r, RIGHT)
        detail = txt(" · ".join(f"{k} {v:.1f}B" for k, v in REST), fs=17, color=MUTED)
        detail.move_to([0, 1.72, 0]).align_to(bar_r, RIGHT)
        whole = txt(f"{F_TEXT:.1f}B counted", fs=19, color=INK).move_to([0, 1.72, 0]).align_to(bar_e, LEFT)
        self.cue("Add up")
        count.clear_updaters()
        self.play(FadeOut(panel), FadeOut(count), FadeOut(zero), FadeOut(files), note.animate.set_opacity(0), run_time=0.5)
        self.remove(note)
        note = self.note(f"The language model, as the card counts it ({FLASH['card_total_b']}B). The files also hold a "
                         f"{_p['vision'] / B:.1f}B vision encoder and an {_p['mtp'] / B:.1f}B prediction head.")
        self.add(note)
        self.play(ReplacementTransform(shards, VGroup(bar_e, bar_r)), FadeIn(whole), run_time=self.span("ninety six", floor=0.9))
        self.play(FadeIn(lab_e, shift=UP * 0.08), run_time=0.5)
        self.cue("small networks", ambient=lambda rt: [sweep(bar_e, rt, color=INK, width=0.9)])
        self.play(FadeIn(lab_r, shift=UP * 0.08), FadeIn(detail), run_time=0.6)

        grid = ExpertGrid().move_to([-1.75, -0.7, 0])
        sheets = VGroup(*[
            Rectangle(width=grid.width + 0.16, height=grid.height + 0.16, stroke_color=FAINT, stroke_width=1.5,
                      fill_color=PANEL, fill_opacity=1.0).move_to(grid).shift((UP + RIGHT) * 0.08 * k)
            for k in (3, 2, 1, 0)])
        for depth, s in zip((3, 2, 1, 0), sheets):  # the deepest sheet is drawn first, whatever the order they arrive in
            s.set_z_index(-1 - depth)
        rows_ = [VGroup(*grid[r * grid.cols:(r + 1) * grid.cols]) for r in range(grid.rows)]
        self.cue("Five hundred and twelve")
        self.play(LaggedStart(*[FadeIn(r, shift=DOWN * 0.2) for r in rows_], lag_ratio=0.07), run_time=1.3)
        self.remove(*rows_)
        self.add(grid)
        self.cue("thirty six layers")
        layers = txt(f"× {FLASH['letters']['E']} layers", fs=21, color=MUTED)
        layers.next_to(sheets, RIGHT, buff=0.16).align_to(sheets, UP)
        self.play(LaggedStart(*[FadeIn(s, shift=(UP + RIGHT) * 0.08) for s in reversed(sheets)], lag_ratio=0.3),
                  FadeIn(layers), run_time=0.9)
        # four bits a weight: where the gigabytes are
        xl, xr = 2.75, 6.6
        bits = txt("4 bits per expert weight", fs=24, color=EXPERT_C, weight="BOLD")
        put(bits, xl, 0.45)
        table = VGroup()
        for i, (name, v, c) in enumerate((("expert weights", GB["expert_weights"], EXPERT_C), ("their scales", GB["expert_scales"], INK),
                                          ("everything else", GB["rest"], INK), ("13 files", sum(GB.values()), HOT))):
            y = -0.2 - 0.47 * i - (0.16 if i == 3 else 0)
            a = put(line_txt(name, fs=21, color=c if i in (0, 3) else MUTED), xl, y)
            b = line_txt(f"{v:.2f} GB", fs=21, color=c, weight="BOLD" if i == 3 else "NORMAL")
            b.move_to([0, y, 0]).align_to([xr, 0, 0], RIGHT)
            table.add(VGroup(a, b))
        rule = Line([xl, -0.2 - 0.47 * 2.5 - 0.08, 0], [xr, -0.2 - 0.47 * 2.5 - 0.08, 0]).set_stroke(FAINT, 2)
        self.cue("four bits", ambient=lambda rt: [grid.shimmer(rt)])
        self.play(FadeIn(bits, shift=UP * 0.08), FadeIn(table[0], shift=UP * 0.08), run_time=0.7)
        self.cue("the whole model fits")
        self.play(LaggedStart(FadeIn(table[1]), FadeIn(table[2]), AnimationGroup(Create(rule), FadeIn(table[3])), lag_ratio=0.5),
                  run_time=1.5)
        self.hold(ambient=lambda rt: [Throb(table[3][1], rt, amp=0.08)])
        sizes_ = VGroup(bits, table, rule)

        # one token
        self.voice(VO["s3c"])
        conf = [(0, '"num_experts": 512,'), (0, '"num_experts_per_tok": 10,'), (0, '"num_shared_experts": 1,')]
        cpanel, clines = code_panel(conf, {"512": NUM, "10": NUM, "1,": NUM}, title="params.json · moe",
                                    fs=17, target_w=3.5, target_h=1.4, comment=None)
        cpanel.move_to([4.5, 0.05, 0])
        token = chip("token", ATT_C, fs=18, w=0.95, h=0.5).move_to([-6.12, grid.get_center()[1], 0])
        wire_in = arr(token.get_right(), grid.get_left() + LEFT * 0.02, color=MUTED, buff=0.08)
        shared = Rectangle(width=grid.width, height=0.28, stroke_width=0, fill_color=ATT_C, fill_opacity=0.22)
        shared.next_to(grid, DOWN, buff=0.12)
        shared_t = txt("1 shared expert", fs=17, color=INK).move_to(shared)
        act = ValueTracker(0.0)
        share = txt(f"{TOP} of {N_EXP} routed experts = {100 * TOP / N_EXP:.2f}%", fs=20, color=EXPERT_C, weight="BOLD").move_to([4.5, -1.3, 0])
        big = live_number(act, fmt="{:.1f}B", fs=44, color=HOT, weight="BOLD", anchor=lambda m: m.move_to([4.5, -1.98, 0]))
        of = txt(f"of {FLASH['card_total_b']}B per token = {ACTIVE_PCT:.1f}%", fs=20, color=INK).move_to([4.5, -2.55, 0])
        self.play(FadeOut(sizes_), FadeOut(layers), note.animate.set_opacity(0), run_time=0.3)
        self.remove(note)
        note = self.note("Which ten light up is illustrative. Counts: params.json. Active parameters: the model card (24.1B of 422.1B).")
        self.play(FadeIn(cpanel), FadeIn(token, shift=RIGHT * 0.2), FadeIn(shared), FadeIn(shared_t), FadeIn(note),
                  GrowArrow(wire_in), run_time=0.5)
        self.cue("a router scores")
        s1 = grid.scores(1)
        self.focus(cpanel, clines, [0], rt=0.3)
        self.play(grid.wave(s1, self.span("only ten", floor=1.0)))
        self.focus(cpanel, clines, [1], rt=0.3)
        self.play(grid.pick(s1), run_time=0.8)
        self.cue("One shared")
        self.focus(cpanel, clines, [2], rt=0.3)
        self.play(shared.animate.set_fill(opacity=0.85), run_time=0.5)
        self.cue("under two percent", ambient=lambda rt: [grid.twinkle(rt)])
        self.play(FadeIn(share, shift=UP * 0.08), self.keep("In each layer, a token wakes up 10 experts of 512."), run_time=0.6)
        self.cue("Add everything", ambient=lambda rt: [grid.twinkle(rt)])  # what always runs: the shared experts, and the grey end of the bar
        self.play(Indicate(bar_r, color=HOT, scale_factor=1.25), Indicate(lab_r, color=HOT, scale_factor=1.05),
                  Indicate(shared_t, color=HOT, scale_factor=1.1), run_time=1.0)
        self.cue("twenty four billion", ambient=lambda rt: [grid.twinkle(rt)])
        self.add(big)
        self.play(act.animate.set_value(FLASH["card_active_b"]), run_time=1.0)
        self.cue("about six percent", ambient=lambda rt: [grid.twinkle(rt)])
        self.play(FadeIn(of, shift=UP * 0.08), run_time=0.5)

        def again(rt, seeds=iter(range(2, 40))):
            s = grid.scores(next(seeds))
            lap = max(0.6, rt / max(1, round(rt / 2.2)))
            out = []
            t = 0.0
            while t + lap <= rt + 1e-6:
                out += [grid.wave(s, lap * 0.55), grid.pick(s, lap * 0.3), Wait(lap * 0.15)]
                s = grid.scores(next(seeds))
                t += lap
            return [Succession(*out)]

        self.settle(ambient=again)
        self.wipe()

    # ---- 4 · The shortcut: a small expert, and when it runs ------------------- #
    def scene_shortcut(self):
        head = self.header("4 · The shortcut", EXPERT_C)
        yc, k = 0.55, 3.4 / HIDDEN
        dims = [DIM, LATENT, HIDDEN, LATENT, DIM]
        xs = [-5.5, -2.95, 0.0, 2.95, 5.5]
        bars = VGroup(*[Rectangle(width=0.4, height=d * k, stroke_width=0, fill_color=INK, fill_opacity=0.85).move_to([x, yc, 0])
                        for d, x in zip(dims, xs)])
        nums = VGroup(*[txt(f"{d:,}", fs=24, color=INK, weight="BOLD").next_to(b, UP, buff=0.14) for d, b in zip(dims, bars)])
        cols = [DENSE_C, EXPERT_C, EXPERT_C, DENSE_C]
        fun = VGroup(*[funnel(bars[i], bars[i + 1], cols[i], fill=0.22 if cols[i] is EXPERT_C else 0.14) for i in range(4)])
        names = ["down_proj", "experts[i].w1", "experts[i].w2", "up_proj"]
        shapes = [(LATENT, DIM), (HIDDEN, LATENT), (LATENT, HIDDEN), (DIM, LATENT)]
        labs = VGroup()
        for i in range(4):
            mid = (xs[i] + xs[i + 1]) / 2
            a = mono(names[i], fs=18, color=INK if cols[i] is EXPERT_C else MUTED).move_to([mid, -1.55, 0])
            b = mono(f"{shapes[i][0]} × {shapes[i][1]}", fs=18, color=cols[i] if cols[i] is EXPERT_C else MUTED).move_to([mid, -1.92, 0])
            labs.add(VGroup(a, b))
        note = self.note("Flash's shapes, unpacked, from its weight headers: routed_expert_down_proj, experts.N.w1 and w2, routed_expert_up_proj.")
        path = Line([-6.2, yc, 0], [6.2, yc, 0])

        self.voice(VO["s4a"])
        mini = ExpertGrid(cell=0.13, gap=0.025).move_to([0, 0.45, 0])
        mini.gold[5 * mini.cols + 11] = 1.0
        mini.level = 0.16
        mini.paint()
        one = txt("one expert", fs=22, color=HOT, weight="BOLD").next_to(mini, DOWN, buff=0.25)
        self.play(FadeIn(note), FadeIn(mini), FadeIn(one), run_time=0.5)
        wait = self.until("working vector") - 0.45
        if wait > 0.8:
            self.play(mini.shimmer(wait))
        self.play(FadeOut(mini), FadeOut(one), run_time=0.4)
        self.cue("working vector")
        self.play(GrowFromEdge(bars[0], DOWN), FadeIn(nums[0]), run_time=0.8)
        self.cue("squeezed down", ambient=lambda rt: [Throb(nums[0], rt)])
        self.play(FadeIn(fun[0]), FadeIn(labs[0]), GrowFromEdge(bars[1], LEFT), FadeIn(nums[1]), run_time=0.9)
        self.play(LaggedStart(*[AnimationGroup(FadeIn(fun[i]), FadeIn(labs[i]), GrowFromEdge(bars[i + 1], LEFT), FadeIn(nums[i + 1]))
                                for i in (1, 2, 3)], lag_ratio=0.5), run_time=self.span(floor=1.8, cap=3.2))
        self.hold(ambient=lambda rt: [stream(path, HOT, n=max(3, int(rt * 2)), run_time=rt, r=0.07)])

        self.voice(VO["s4b"])
        def tag(text, color):
            sq = Square(side_length=0.2, stroke_width=0, fill_color=color, fill_opacity=0.9)
            return VGroup(sq, txt(text, fs=22, color=INK, weight="BOLD")).arrange(RIGHT, buff=0.16)

        price = tag(f"one routed expert: {FLASH['per_expert'] / 1e6:.1f}M parameters", EXPERT_C)
        price.move_to([0, -2.62, 0]).align_to(bars, LEFT)
        price2 = tag(f"the shared expert: {FLASH['shared_expert'] / 1e6:.1f}M", ATT_C)
        price2.move_to([0, -2.62, 0]).align_to(bars, RIGHT)
        flow = lambda rt: [stream(path, HOT, n=max(3, int(rt * 2)), run_time=rt, r=0.07)]
        self.cue("twenty two million", ambient=flow)
        self.play(FadeIn(price, shift=UP * 0.08), *[Indicate(labs[i][1], color=HOT, scale_factor=1.15) for i in (1, 2)], run_time=0.8)
        # the shared expert is the same two matrices with no squeeze: the picture widens into it
        self.cue("full width", ambient=flow)
        new_fun = [funnel(bars[0], bars[2], ATT_C, 0.22), funnel(bars[2], bars[4], ATT_C, 0.22)]
        new_labs = VGroup()
        for j, (nm, shp) in enumerate((("shared_experts.w1", (HIDDEN, DIM)), ("shared_experts.w2", (DIM, HIDDEN)))):
            mid = (xs[2 * j] + xs[2 * j + 2]) / 2
            a = mono(nm, fs=18, color=INK).move_to([mid, -1.55, 0])
            b = mono(f"{shp[0]} × {shp[1]}", fs=18, color=ATT_C).move_to([mid, -1.92, 0])
            new_labs.add(VGroup(a, b))
        self.play(*[FadeOut(m) for m in (labs, nums[1], nums[3], fun[0], fun[3])], run_time=0.3)
        self.play(Transform(bars[1], bars[0].copy(), run_time=0.8), Transform(bars[3], bars[4].copy(), run_time=0.8),
                  Transform(fun[1], new_fun[0], run_time=0.8), Transform(fun[2], new_fun[1], run_time=0.8),
                  Succession(Wait(0.35), FadeIn(new_labs, run_time=0.45)))
        self.cue("eighty one")
        self.play(FadeIn(price2, shift=UP * 0.08), run_time=0.6)
        self.hold(ambient=flow)

        # the wiring of one block
        self.clear_stage(head)
        note = self.note("Order of operations: S. Raschka, \"Mistral 5 Architecture Notes\", 18 Dec 2026. Names: Flash's weights.")
        y1, y2 = 1.15, -1.25
        tok = chip("token", ATT_C, fs=22, w=1.25, h=0.74).move_to([-5.95, y1, 0])
        att = chip("attention", GDP_C, fs=24, w=2.5, h=0.86).move_to([-2.25, y1, 0])
        sha = chip("shared expert", ATT_C, fs=24, w=2.9, h=0.86).move_to([1.45, y1, 0])
        plus = VGroup(Circle(radius=0.27, color=INK, stroke_width=2.5), txt("+", fs=28, color=INK)).move_to([4.25, y1, 0])
        out = chip("out", MUTED, fs=22, w=1.0, h=0.74).move_to([6.05, y1, 0])
        rou = chip("router", EXPERT_C, fs=24, w=1.9, h=0.86).move_to([-2.25, y2, 0])
        exp = chip("10 of 512 experts", EXPERT_C, fs=24, w=3.5, h=0.86).move_to([1.45, y2, 0])
        tags = VGroup(
            mono("gate [512, 5632]", fs=17, color=MUTED).next_to(rou, DOWN, buff=0.16),
            mono("experts.0 ... experts.511", fs=17, color=MUTED).next_to(exp, DOWN, buff=0.16),
            mono("shared_experts", fs=17, color=MUTED).next_to(sha, UP, buff=0.16),
        )
        main = VGroup(arr(tok.get_right(), att.get_left()), arr(att.get_right(), sha.get_left()),
                      arr(sha.get_right(), plus.get_left()), arr(plus.get_right(), out.get_left()))
        lower = VGroup(arr(rou.get_right(), exp.get_left(), color=EXPERT_C),
                       VMobject().set_points_as_corners([exp.get_right(), [4.25, y2, 0], plus.get_bottom() + DOWN * 0.08])
                       .set_stroke(EXPERT_C, 4))
        tip = Triangle(fill_color=EXPERT_C, fill_opacity=1, stroke_width=0).scale(0.1).move_to(plus.get_bottom() + DOWN * 0.16)
        lower.add(tip)
        xa, xb = -0.5, -4.4  # where the experts' input leaves the main lane: after attention, or before it
        late = VMobject().set_points_as_corners([[xa, y1, 0], [xa, -0.1, 0], [-2.25, -0.1, 0], rou.get_top() + UP * 0.08])
        late = DashedVMobject(late.set_stroke(MUTED, 3), num_dashes=30)
        early = VMobject().set_points_as_corners([[xb, y1, 0], [xb, y2, 0], rou.get_left() + LEFT * 0.08]).set_stroke(HOT, 4.5)
        early_tip = Triangle(fill_color=HOT, fill_opacity=1, stroke_width=0).scale(0.1).rotate(-PI / 2).move_to(rou.get_left() + LEFT * 0.16)
        early_tag = mono("shortcut_moe_pre_norm", fs=17, color=HOT).next_to([xb, y2, 0], DOWN, buff=0.36).align_to(tok, LEFT)
        P = lambda *pts: polyline(*pts)
        upper = P(tok.get_right(), att.get_center(), sha.get_center(), plus.get_center())
        after = P(tok.get_right(), att.get_center(), [xa, y1, 0], [xa, -0.1, 0], [-2.25, -0.1, 0], rou.get_center(),
                  exp.get_center(), [4.25, y2, 0], plus.get_center())
        before = P(tok.get_right(), [xb, y1, 0], [xb, y2, 0], rou.get_center(), exp.get_center(), [4.25, y2, 0], plus.get_center())
        last = P(plus.get_center(), out.get_center())

        self.voice(VO["s4c"])
        self.play(FadeIn(note), LaggedStart(*[FadeIn(m) for m in (tok, att, sha, plus, out, rou, exp)], lag_ratio=0.1),
                  FadeIn(main), FadeIn(lower), FadeIn(tags), run_time=1.2)
        self.cue("Usually")
        self.play(Create(late), run_time=0.6)
        # one after the other: the experts' packet only leaves once attention is done
        self.play(Travel(glow_dot(GDP_C, r=0.09), P(tok.get_right(), att.get_center(), [xa, y1, 0]), run_time=1.3, rate_func=linear))
        self.play(Travel(glow_dot(GDP_C, r=0.09), P([xa, y1, 0], sha.get_center(), plus.get_center()), run_time=1.6, rate_func=linear),
                  Travel(glow_dot(EXPERT_C, r=0.09), P([xa, y1, 0], [xa, -0.1, 0], [-2.25, -0.1, 0], rou.get_center(),
                                                        exp.get_center(), [4.25, y2, 0], plus.get_center()),
                         run_time=1.6, rate_func=linear))
        self.cue("Here, the router")
        self.play(FadeOut(late), run_time=0.4)
        self.play(Create(early), FadeIn(early_tip), FadeIn(early_tag), run_time=0.8)
        read = P(tok.get_right(), [xb, y1, 0], [xb, y2, 0], rou.get_center(), exp.get_center())
        self.cue("at the same time", ambient=lambda rt: [stream(read, HOT, n=max(3, int(rt * 1.6)), run_time=rt, r=0.07)])

        def both(rt):
            return [Travel(glow_dot(GDP_C, r=0.09), upper, run_time=rt, rate_func=linear),
                    Travel(glow_dot(EXPERT_C, r=0.09), before, run_time=rt, rate_func=linear)]

        self.play(*both(1.25), self.keep("Experts no longer wait for attention."))
        self.play(Travel(glow_dot(HOT, r=0.09), last, run_time=0.35, rate_func=linear))
        self.cue("Only the shared")
        self.play(glow(sha.box, HOT, rt=1.2), run_time=1.2)

        def loop(rt):
            lap = 2.3
            n = max(1, int(rt // lap))
            return [Succession(*[AnimationGroup(*both(lap * 0.75)) for _ in range(n)], Wait(max(0.01, rt - n * lap * 0.75)))]

        self.settle(ambient=loop)
        self.wipe()

    # ---- 5 · A million tokens: the layer pattern ------------------------------- #
    def scene_stack(self):
        head = self.header("5 · A million tokens", GDP_C)
        pat = FLASH["pattern"]
        letters = mono(pat, fs=16, color=INK, disable_ligatures=True).move_to([0, 2.32, 0])
        assert len(letters) == len(pat) == 92
        pitch = (letters[-1].get_center()[0] - letters[0].get_center()[0]) / (len(pat) - 1)
        cells = VGroup()
        for i, c in enumerate(pat):
            s = Rectangle(width=pitch - 0.022, height=0.46, stroke_width=0, fill_color=LETTER_C[c], fill_opacity=0.9)
            s.move_to([letters[0].get_center()[0] + i * pitch, 1.74, 0])
            cells.add(s)
        which = lambda c: VGroup(*[cells[i] for i, ch in enumerate(pat) if ch == c])
        glyphs = lambda c: VGroup(*[letters[i] for i, ch in enumerate(pat) if ch == c])
        n_of = FLASH["letters"]
        legend = {
            "E": dot_label(f"E  expert layer × {n_of['E']}", EXPERT_C, fs=19),
            "*": dot_label(f"*  sparse attention × {n_of['*']}", ATT_C, fs=19),
            "M": dot_label(f"M  Gated DeltaProduct × {n_of['M']}", GDP_C, fs=19),
            "-": dot_label(f"-  dense layer × {n_of['-']}", DENSE_C, fs=19),
        }
        VGroup(*legend.values()).arrange(RIGHT, buff=0.42).move_to([0, 1.12, 0])
        note = self.note("hybrid_layer_pattern of Flash (params.json). Each letter was checked against that layer's tensors.")
        source = mono(f'"hybrid_layer_pattern": {len(pat)} letters', fs=16, color=MUTED)
        source.next_to(letters, UP, buff=0.14).align_to(letters, RIGHT)

        self.voice(VO["s5a"])
        self.play(FadeIn(note), FadeIn(source), run_time=0.4)
        self.play(LaggedStart(*[FadeIn(ch, shift=DOWN * 0.05) for ch in letters], lag_ratio=0.04),
                  run_time=self.span("one letter", floor=1.5))
        self.play(LaggedStart(*[AnimationGroup(GrowFromEdge(cells[i], UP), letters[i].animate.set_color(LETTER_C[pat[i]]))
                                for i in range(len(pat))], lag_ratio=0.03), run_time=self.span(floor=2.0, cap=3.5))
        self.hold()

        # sparse attention
        self.voice(VO["s5b"])
        self.cue("E is")
        rest_c = VGroup(*[cells[i] for i, ch in enumerate(pat) if ch != "E"])
        rest_g = VGroup(*[letters[i] for i, ch in enumerate(pat) if ch != "E"])
        self.play(rest_c.animate.set_fill(opacity=0.22), rest_g.animate.set_opacity(0.45), FadeIn(legend["E"]), run_time=0.6)
        self.cue("The star")
        self.play(which("E").animate.set_fill(opacity=0.22), glyphs("E").animate.set_opacity(0.45),
                  which("*").animate.set_fill(opacity=1.0), glyphs("*").animate.set_opacity(1.0), FadeIn(legend["*"]), run_time=0.7)
        RW = 12.4
        ribbon = Rectangle(width=RW, height=0.42, stroke_color=MUTED, stroke_width=1.5, fill_color=FAINT, fill_opacity=0.45)
        ribbon.move_to([0, -0.35, 0])
        r_lab = txt(f"{CONTEXT:,} tokens of context", fs=21, color=INK).next_to(ribbon, UP, buff=0.14).align_to(ribbon, LEFT)
        newest = txt("new token", fs=19, color=ATT_C).next_to(ribbon, UP, buff=0.14).align_to(ribbon.get_right() + LEFT * 0.34, RIGHT)
        caret = Triangle(fill_color=ATT_C, fill_opacity=1, stroke_width=0).scale(0.09).rotate(PI).next_to(ribbon.get_corner(UR), UP, buff=0.02).shift(LEFT * 0.09)
        self.cue("a million tokens", ambient=lambda rt: throbs(list(which("*")), rt, amp=0.3))
        self.play(GrowFromEdge(ribbon, LEFT), FadeIn(r_lab), run_time=1.0)
        self.play(FadeIn(newest), FadeIn(caret), run_time=0.4)
        self.cue("an indexer picks")
        xs = np.sort(RNG.uniform(-RW / 2 + 0.1, RW / 2 - 0.3, 28))
        needles = VGroup(*[Line([x, -0.35 - 0.34, 0], [x, -0.35 + 0.34, 0]).set_stroke(HOT, 2.5) for x in xs])
        picked = txt(f"at most {TOPK:,} picked", fs=23, color=HOT, weight="BOLD").move_to([-3.4, -1.35, 0])
        drawn = txt("(positions drawn: illustrative)", fs=17, color=MUTED).next_to(picked, DOWN, buff=0.14)
        self.play(LaggedStart(*[Create(nd) for nd in reversed(needles)], lag_ratio=0.06), FadeIn(picked), FadeIn(drawn),
                  run_time=self.span("one in five hundred", floor=1.6, cap=4.0))
        sliver_w = RW / (CONTEXT / TOPK)
        sliver = Rectangle(width=sliver_w, height=0.68, stroke_width=0, fill_color=HOT, fill_opacity=1.0)
        sliver.move_to([RW / 2 - 0.9, -0.35, 0])
        ratio = txt(f"1 in {CONTEXT // TOPK}", fs=40, color=HOT, weight="BOLD").move_to([3.3, -1.45, 0])
        scale = txt("all of them together, to scale", fs=18, color=MUTED).next_to(ratio, DOWN, buff=0.16)
        pointer = arr(ratio.get_top() + UP * 0.05 + RIGHT * 1.0, sliver.get_bottom() + DOWN * 0.04, color=MUTED, sw=3, buff=0.05)
        self.play(*[nd.animate.move_to(sliver).set_stroke(opacity=0.0) for nd in needles], FadeIn(sliver),
                  FadeIn(ratio, shift=UP * 0.1), run_time=1.0)
        self.remove(needles)
        self.play(FadeIn(scale), GrowArrow(pointer), self.keep("At most 2,048 of a million tokens get attention."), run_time=0.7)
        self.hold(ambient=lambda rt: throbs([ratio], rt, amp=0.05))

        # the linear attention
        self.voice(VO["s5c"])
        gone = VGroup(picked, drawn, ratio, scale, pointer, sliver)
        self.cue("M marks")
        self.play(FadeOut(gone), note.animate.set_opacity(0), which("*").animate.set_fill(opacity=0.22), glyphs("*").animate.set_opacity(0.45),
                  which("M").animate.set_fill(opacity=1.0), glyphs("M").animate.set_opacity(1.0),
                  FadeIn(legend["M"]), FadeIn(legend["-"]), run_time=0.8)
        self.remove(note)
        note = self.note("The memory's values are drawn at random. Its fixed size and its three rewrites per token are the model's.")
        self.add(note)
        mem = Memory().move_to([-4.6, -1.85, 0])
        frame = SurroundingRectangle(mem, color=GDP_C, buff=0.08, stroke_width=2.5)
        m_lab = txt("memory: fixed size", fs=21, color=GDP_C, weight="BOLD").next_to(frame, RIGHT, buff=0.35).shift(UP * 0.55)
        tk = ValueTracker(0)
        seen = live_number(tk, fmt="{:,.0f}", fs=40, color=INK, weight="BOLD", anchor=lambda m: put(m, 1.55, -1.5))
        seen_lab = txt("tokens read", fs=20, color=MUTED)
        put(seen_lab, 1.55, -2.1)
        three = VGroup(*[Dot(radius=0.09, color=GDP_C) for _ in range(FLASH["householder"])]).arrange(RIGHT, buff=0.14)
        three.next_to(m_lab, DOWN, buff=0.32).align_to(m_lab, LEFT)
        three_lab = txt("rewrites per token", fs=20, color=INK).next_to(three, RIGHT, buff=0.2)
        self.cue("a memory of fixed size", ambient=lambda rt: throbs(list(which("M")), rt, amp=0.3))
        self.play(FadeIn(mem), Create(frame), FadeIn(m_lab), run_time=0.8)
        self.add(seen)
        self.play(FadeIn(seen_lab), run_time=0.3)
        self.cue("three times", ambient=lambda rt: [mem.advance(3, rt), tk.animate(run_time=rt, rate_func=linear).set_value(1)])
        self.play(FadeIn(three), FadeIn(three_lab), run_time=0.4)
        # a few tokens, slowly: three rewrites each
        for t in range(1, 3):
            self.play(mem.advance(3, 0.7), tk.animate(run_time=0.7, rate_func=linear).set_value(t + 1),
                      LaggedStart(*[Indicate(d, color=HOT, scale_factor=1.6) for d in three], lag_ratio=0.5, run_time=0.7))
        self.cue("A longer context", ambient=lambda rt: [mem.advance(3 * rt, rt)])
        fill = Rectangle(width=RW, height=0.42, stroke_width=0, fill_color=GDP_C, fill_opacity=0.35).move_to(ribbon)
        rt = self.span(floor=2.4)
        self.play(mem.advance(5.5 * rt, rt), tk.animate(run_time=rt, rate_func=rate_functions.ease_in_quad).set_value(CONTEXT),
                  GrowFromEdge(fill, LEFT, run_time=rt, rate_func=rate_functions.ease_in_quad))
        still = txt("The 12 attention layers still keep every token's keys and values.", fs=19, color=MUTED)
        still.move_to([0, -2.9, 0]).align_to(ribbon, RIGHT)
        self.play(FadeIn(still, shift=UP * 0.08), mem.advance(1.6, 0.8), run_time=0.8)
        self.settle(ambient=lambda rt: [mem.advance(2.0 * rt, rt)])
        self.wipe()

    # ---- 6 · The fine print ------------------------------------------------------ #
    def scene_fineprint(self):
        head = self.header("6 · The fine print", MISTRAL_C)
        board = Board(w=7.5, h=3.9).move_to([-2.25, -0.3, 0])
        note = self.note(f"Board: Artificial Analysis index {AA['version']}, 19 Dec 2026. Coding Agent Index v2.1: Mistral's model card.")
        large = board.mark(LARGE4, MISTRAL_C, RIGHT, fs=17, bold=True)
        others = board.others(names=False, only=("Kimi K3.1 Pro", "DeepSeek V4.1 Flash"), kimi=UP)
        nano_m = board.mark(A_NANO, HOT, RIGHT, fs=17, bold=True, r=0.1)
        flash_m = board.mark(A_FLASH, HOT, LEFT, fs=17, bold=True, r=0.1)
        kimi, deep = others["Kimi K3.1 Pro"], others["DeepSeek V4.1 Flash"]
        dots = [p for o in others.values() for p in parts(o)] + parts(large) + parts(nano_m) + parts(flash_m)

        self.voice(VO["s6a"])
        self.play(FadeIn(note), FadeIn(board.chrome), *[FadeIn(p) for p in dots], run_time=0.9)
        self.cue("For doing more", ambient=lambda rt: throbs([nano_m.dot, flash_m.dot], rt, amp=0.8))
        self.play(ripple(nano_m.dot, color=HOT, buff=0.1, grow=1.8), run_time=0.7)
        self.play(ripple(flash_m.dot, color=HOT, buff=0.1, grow=1.8), run_time=0.7)
        self.cue("Flash is not", ambient=lambda rt: throbs([nano_m.dot, flash_m.dot], rt, amp=0.8))
        ring = Circle(radius=0.2, color=INK, stroke_width=3).move_to(flash_m.dot)
        self.play(Create(ring), run_time=0.5)
        self.play(ring.animate.move_to(kimi.dot), run_time=self.span("Kimi still leads", floor=0.8))
        self.cue("Kimi still leads")
        top = np.array([flash_m.dot.get_center()[0], kimi.dot.get_center()[1], 0])
        level = DashedLine(kimi.dot.get_center(), top, dash_length=0.1).set_stroke(INK, 2, opacity=0.8)
        gap = Line(flash_m.dot.get_center() + UP * 0.14, top).set_stroke(INK, 2.5)
        six = txt(f"{OTHERS['Kimi K3.1 Pro']['score'] - A_FLASH['score']} points behind", fs=19, color=INK, weight="BOLD")
        six.next_to(top, UP, buff=0.12).align_to(top + LEFT * 0.05, LEFT)
        self.play(Create(level), kimi.label.animate.set_color(INK), run_time=0.6)
        self.play(Create(gap), FadeIn(six, shift=UP * 0.1), run_time=0.6)
        self.cue("on coding agents")
        title = txt(f"Coding Agent Index {CARD['flash']['coding']['version']}", fs=22, color=INK, weight="BOLD")
        unit = 3.0 / 50
        rows = VGroup()
        for name, color in (("DeepSeek V4.1 Flash", MUTED), ("Mistral 5 Flash", HOT)):
            lab = txt(name, fs=20, color=INK)
            bar = Rectangle(width=CODING[name] * unit, height=0.36, stroke_width=0, fill_color=color, fill_opacity=0.9)
            val = txt(f"{CODING[name]:.1f}", fs=22, color=INK, weight="BOLD")
            bar.next_to(lab, DOWN, buff=0.14, aligned_edge=LEFT)
            val.next_to(bar, RIGHT, buff=0.16)
            rows.add(VGroup(lab, bar, val))
        rows.arrange(DOWN, buff=0.45, aligned_edge=LEFT)
        chart = VGroup(title, rows).arrange(DOWN, buff=0.4, aligned_edge=LEFT).move_to([4.75, -0.2, 0])
        self.play(FadeIn(title), run_time=0.4)
        for row in rows:
            self.play(FadeIn(row[0]), GrowFromEdge(row[1], LEFT), FadeIn(row[2]), run_time=0.7)
        self.hold(ambient=lambda rt: [Throb(rows[0][2], rt, amp=0.12)])

        # the licence, and who made it
        self.clear_stage(head)
        text = [
            "# Mistral 5 Ecosystem Open-Weight License",
            "This license is a modified version of the",
            "MIT license.",
            "2. If (i) the Licensee or any of its",
            "affiliates operates a Model as a Service",
            "business, or (ii) the aggregate revenue of",
            "the Licensee and its affiliates exceeds",
            "1 billion US dollars [...] then the Licensee",
            "must enter into a separate commercial",
            "license with Mistral [...]",
        ]
        panel, lines = code_panel([(0, s) for s in text], {}, title="LICENSE.md", fs=18, target_w=6.4, target_h=4.3)
        panel.move_to([-3.05, -0.35, 0])
        note = self.note("LICENSE.md and the model cards of both repositories on Hugging Face ([...] marks a cut); S. Raschka, 18 Dec 2026.")
        made = txt("Jointly pretrained with NVIDIA", fs=22, color=INK)
        made2 = txt("through the Nemotron Coalition.", fs=22, color=INK)
        card = VGroup(mono("README.md · Model Provenance", fs=16, color=MUTED), made, made2).arrange(DOWN, buff=0.16, aligned_edge=LEFT)
        repos = VGroup(*[mono(FACTS["models"][k]["repo"].split("/")[1], fs=17, color=INK, disable_ligatures=True) for k in ("nano", "flash")])
        repos.arrange(DOWN, buff=0.2, aligned_edge=LEFT)
        lent = VGroup(mono("design, per S. Raschka's notes", fs=16, color=MUTED),
                      txt("latent experts: from NVIDIA's Nemotron", fs=20, color=INK),
                      txt("sparse attention: from DeepSeek", fs=20, color=INK)).arrange(DOWN, buff=0.14, aligned_edge=LEFT)
        right = VGroup(card, lent, repos).arrange(DOWN, buff=0.5, aligned_edge=LEFT).move_to([4.05, -0.3, 0])

        self.voice(VO["s6b"])
        self.play(FadeIn(note), FadeIn(panel, shift=UP * 0.15), run_time=0.7)
        self.focus(panel, lines, [1, 2], rt=0.4)
        for phrase, idx in (("as a service", [3, 4, 5]), ("a billion dollars", [6, 7]), ("separate licence", [8, 9])):
            self.cue(phrase)
            self.focus(panel, lines, idx, rt=0.4)
        self.cue("Mistral did not")
        self.play(FadeIn(card, shift=LEFT * 0.15), run_time=0.6)
        self.cue("pretrained with NVIDIA", ambient=lambda rt: [Throb(VGroup(made, made2), rt, amp=0.04)])
        made.set_color(HOT)
        made2.set_color(HOT)
        self.play(Indicate(made, color=HOT, scale_factor=1.06), Indicate(made2, color=HOT, scale_factor=1.06), run_time=0.7)
        self.cue("parts of the design")
        for m in lent[1:]:
            m.set_color(MUTED)
        self.play(FadeIn(lent, shift=LEFT * 0.15), run_time=0.6)
        for phrase, m in (("NVIDIA's Nemotron", lent[1]), ("from DeepSeek", lent[2])):
            self.cue(phrase)
            m.set_color(INK)
            self.play(Indicate(m, color=HOT, scale_factor=1.06), run_time=0.7)
        self.cue("still previews", ambient=lambda rt: [Throb(lent, rt, amp=0.03)])
        self.play(FadeIn(repos, shift=LEFT * 0.15), run_time=0.5)
        ends = VGroup(*[r[-len("Preview"):] for r in repos])
        self.play(ends.animate.set_color(HOT), run_time=0.5)
        self.hold(ambient=lambda rt: throbs([r[-len("Preview"):] for r in repos], rt, amp=0.08))

        # what changed
        self.clear_stage(head)
        grid = ExpertGrid(cell=0.21, gap=0.035).move_to([0, -0.2, 0])
        note = self.note("One layer of Mistral 5 Flash: 512 routed experts, 10 run per token (which ten: illustrative).")
        self.voice(VO["s6c"])
        self.play(FadeIn(note), FadeIn(grid), run_time=0.9)
        def again(rt, seeds=iter(range(50, 90))):
            n = max(1, int(rt // 2.0))
            lap = rt / n
            out = []
            for _ in range(n):
                sc = grid.scores(next(seeds))
                out += [grid.wave(sc, lap * 0.55), grid.pick(sc, lap * 0.3), Wait(lap * 0.15)]
            return [Succession(*out)]

        s = grid.scores(3)
        self.play(grid.wave(s, self.span("only a few percent", floor=1.5)))
        pct = txt(f"{FLASH['card_active_b']}B of {FLASH['card_total_b']}B: {ACTIVE_PCT:.1f}% per token", fs=22, color=INK).next_to(grid, UP, buff=0.3)
        self.play(grid.pick(s), FadeIn(pct, shift=UP * 0.08), run_time=0.9)
        self.cue("What they cannot show", ambient=again)
        self.play(self.keep("Not bigger. Smaller, and better.", color=HOT), run_time=0.6)

        self.settle(ambient=again)
        self.wipe()


# ---- renderable scenes --------------------------------------------------------- #
class _Scene(_Common, ExplainerScene):
    pass


class Intro(_Scene):
    def construct(self):
        self.play_intro()


class Scoreboard(_Scene):
    def construct(self):
        self.scene_scoreboard()


class Links(_Scene):
    def construct(self):
        self.scene_links()


class Experts(_Scene):
    def construct(self):
        self.scene_experts()


class Shortcut(_Scene):
    def construct(self):
        self.scene_shortcut()


class Stack(_Scene):
    def construct(self):
        self.scene_stack()


class FinePrint(_Scene):
    def construct(self):
        self.scene_fineprint()


class Outro(_Scene):
    def construct(self):
        self.play_outro()


class Mistral5Film(_Scene):
    def construct(self):
        self.play_all()
