"""The Lost Boarding Pass: 300 passengers, one random seat, will yours be free?

The puzzle: 300 passengers board one by one. Passenger 1 has lost their boarding
pass and sits in a seat chosen at random. Everyone else takes their own seat if it
is free, and a free seat chosen at random if it is not. You board last. What is
the chance that your seat is free? (Exactly 1/2, for any number of seats.)

STORYBOARD (narrated: one short caption per beat, the voice and the picture carry it;
the narrator's lines are the second argument of every ``tell``)

    scene      question                    hero visual (fills the frame)                 what moves                                       takeaway
    1 queue    who, and what rule?         300 stick figures in a serpentine queue       zoom out from passenger 1, the pass falls,       you are last of 300
                                                                                         you light up, the queue walks
    2 flight   what happens on board?      the plane from above, 300 seats               one simulated flight boards seat by seat; the    one mistake bumps three people,
                                                                                         chain of bumped passengers draws itself          then you
    3 twelve   what is left for you?       12 planes boarding at once                    12 flights; the last free seat glows             always 4B or 26J, never another
    4 coin     why one half?               a bumped passenger and the free seats; the    each pick: 4B, 26J, or pass it on; the strips    4B and 26J are equally likely
                                           staircase of free seats of flight 2           shrink but stay symmetric; a coin flips          at every pick: a fair coin
    5 million  is it really 50%?           running share of a million flights (log x)    the line settles on 50%; exact 1/2 per size     1/2, and the 300 never mattered
    6 chaos    who pays for the mistake?   chance of being bumped, per place in line     299 bars grow, simulated dots land on them      ~5.3 bumped, mostly at the back

Motif: the two seats that matter, 4B (passenger 1's, red) and 26J (yours, blue),
in every scene: ringed in the plane, glowing in the twelve, at both ends of every
strip, the two faces of the coin, the two halves of every exact-answer bar.

Data: ``data/bake.py`` (seeded, asserted): the seat map, the followed flight (the
first seed whose chain shows every case; the film says it is one simulated flight),
twelve unchosen flights, a million flights (``sim.chains``, cross-checked against
seat-by-seat flights), the exact fraction for six plane sizes, and the exact chance
of being bumped for the k-th to board, 1 / (302 - k).

Voice: Kokoro ``af_heart`` through ``tools/narration`` (README, "The voice"). The film
follows ``narration/voice.json`` (each beat as long as its line, each cue on its word);
``AS_VOICE=0`` paces it by word count instead.

Render: ``./render.sh <scene> --quick --check`` per scene, ``./render.sh --stitch -q h``.
Pacing knobs: AS_QUICK, AS_DELAY, AS_READ.
"""

from __future__ import annotations

import math
import os
import sys
from pathlib import Path

os.environ.setdefault("MX_THEME", "light")  # before manimx: the film is on white
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np  # noqa: E402
from manimx import *  # noqa: E402, F403

from kit import *  # noqa: E402, F403

HERO = DATA["hero"]
TWELVE = DATA["twelve"]
MIL = DATA["million"]
EX = DATA["exact"]
S_FIRST = SEAT_MAP[0]  # 4B
S_YOU = SEAT_MAP[N - 1]  # 26J
assert seat_name(S_FIRST) == "4B" and seat_name(S_YOU) == "26J"
CHAIN = [(p + 1, m, s + 1) for p, m, s in HERO["bumped"]]  # passenger numbers, 1-based
assert [c[0] for c in CHAIN] == [1, 64, 153, 251, 300] and CHAIN[3][2] == 300
assert [c[1] for c in CHAIN] == [300, 237, 148, 50, 1]  # free seats at each pick (narrated)
VOICE = load_voice(HERE / "narration" / "voice.json", "AS")
INTRO_VO = "300 passengers, one lost boarding pass. Will your seat be free?"


def num(n):
    return f"{n:,}"


class Readout(VGroup):
    """A value that follows ``fn()``: redrawn (in place, by ``anchor``) when it changes."""

    def __init__(self, fn, anchor, fs=30, color=INK, weight="BOLD"):
        super().__init__()
        self.fn, self.anchor, self.fs, self.hue, self.wt = fn, anchor, fs, color, weight
        self.v = None
        self.refresh()
        self.add_updater(lambda m: m.refresh())

    def refresh(self):
        v = self.fn()
        if v == self.v:
            return
        self.v = v
        for old in list(self.submobjects):
            old.set_opacity(0)
            self.remove(old)
        t = line_txt(v, self.fs, self.hue, weight=self.wt)
        self.anchor(t)
        self.add(t)


class _Common(NarratedMixin):
    pace = Pace.from_env("AS", read=2.8, delay=1.0, anim_slow=1.0, end_hold=1.6)
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("AS_WPS", 2.6))
    VO_PAD = 0.6
    TITLE = "The Lost Boarding Pass"
    SUBTITLE = "300 passengers, one random seat: will yours be free?"
    TAGLINE = "a probability puzzle, simulated a million times"
    RECAP = "One lost pass, two seats that matter, one fair coin."
    RULE_COLOR = AMBER
    BYLINE_COLOR = YOU_C
    TRACE_ENV = "AS_TRACE"
    SCENES = ("queue", "flight", "twelve", "coin", "million", "chaos")

    def setup(self):
        super().setup()
        self.wall = Clock(0.0)  # runs on every frame: idle motion, pulses
        self.ticker = Ticker(self.wall)
        self.add(self.ticker)

    def wipe(self, rt=None):
        self.remove(self.ticker)
        super().wipe(rt)
        self.add(self.ticker)

    def say(self, text, color=INK, fs=None, y=CAPTION_Y, weight="MEDIUM"):
        """The caption, on a white plate: it stays readable over a picture."""
        t = super().say(text, color=color, fs=fs, y=y, weight=weight)
        return plate(t, pad_x=0.2, pad_y=0.08, op=0.88)

    def intro_emblem(self):
        a = seat_glyph(FIRST_C, 0.34)
        b = seat_glyph(YOU_C, 0.34)
        return VGroup(a, b).arrange(RIGHT, buff=0.16)

    # ---- shared pieces ------------------------------------------------------ #
    def head(self, label, color):
        h = self.section_header(label, color)
        self.play(FadeIn(h, shift=DOWN * 0.2), run_time=0.5)
        return h

    def tag(self, text, color, where, dy=0.3, fs=20):
        """A label that rides on a moving point (``where()`` -> frame point);
        ``dy`` may be a function (a seated passenger's tag moves under them, out of
        the way of the next one who comes to that seat)."""
        t = txt(text, fs, color, weight="BOLD")
        g = plate(t, pad_x=0.08, pad_y=0.04, op=0.85)
        g.set_z_index(6)
        off = dy if callable(dy) else (lambda: dy)
        g.add_updater(lambda m: m.move_to(where() + UP * off()))
        return g

    def counter(self, label, fn, color=INK):
        """Top right: a small label over a number that follows ``fn()``."""
        lab = line_txt(label, 19, MUTED)
        lab.move_to([0, 3.42, 0]).to_edge(RIGHT, buff=0.5)
        right = lab.get_right()[0]
        val = Readout(fn, lambda m: m.move_to([right - m.width / 2, 2.98, 0]), fs=30, color=color)
        return VGroup(lab, val)

    # ====================================================================== #
    # 1 · The queue
    # ====================================================================== #
    def scene_queue(self):
        h = self.head("1 · The queue", FIRST_C)
        crowd = Crowd(self.wall)
        x0, y0, _ = crowd.pos(0)
        Z = 5.0
        crowd.z, crowd.ox, crowd.oy = crowd.view_of(x0, y0 + 0.22, Z, at=(-1.6, -0.1))
        crowd.others = 0.3
        hand = crowd.to_frame(x0 + 0.07, y0 + 0.16)
        bp = boarding_pass().scale(0.62)
        bp.move_to(hand + RIGHT * 0.32 + UP * 0.05).rotate(0.12)
        self.play(FadeIn(crowd), FadeIn(bp),
                  self.tell("Passenger 1, first in line to board.",
                            "This is passenger 1, first in line."),
                  run_time=1.0)
        self.hold()

        # the pass slips out of their hand and flutters away
        start = bp.get_center().copy()

        def fall(m, a):
            m.become(m.saved_state)
            m.rotate(0.12 + 2.6 * a + 0.35 * math.sin(7 * a))
            m.move_to(start + np.array([-2.3 * a + 0.35 * math.sin(9 * a), -3.3 * a * a - 0.4 * a, 0]))
            m.set_opacity(1 - max(0.0, (a - 0.65) / 0.35))

        bp.save_state()
        self.play(UpdateFromAlphaFunc(bp, fall, run_time=2.2, rate_func=linear),
                  self.tell("Their boarding pass, for seat 4B, is gone.",
                            "Their boarding pass, for seat 4B, is gone."))
        self.remove(bp)
        self.hold()

        q = txt("?", 80, FIRST_C, weight="BOLD")
        q.move_to(crowd.to_frame(x0, y0 + 0.66))
        self.play(Tween(crowd, shrug=1.0, run_time=0.6), FadeIn(q, scale=0.5, shift=UP * 0.2),
                  self.tell("So they sit in any of the 300 seats, at random.",
                            "So they sit in any seat, at random. Maybe even 4B."))
        self.hold(ambient=lambda rt: [Throb(q, rt, amp=0.08)])

        # pull back: the whole queue
        self.play(FadeOut(q, run_time=0.4), Tween(crowd, shrug=0.0, run_time=0.6),
                  ZoomTo(crowd, 1.0, 0.0, -0.05, run_time=3.4),
                  Tween(crowd, others=1.0, run_time=2.0),
                  self.tell("Behind them: 299 passengers who know their seats.",
                            "Behind them, 299 passengers who know their seats."))
        count = self.counter("passengers", lambda: "300")
        self.play(FadeIn(count, shift=DOWN * 0.1), run_time=0.5)
        self.hold()

        xl, yl, _ = crowd.pos(N - 1)
        you_pt = crowd.to_frame(xl, yl + 0.22)
        ring = Circle(radius=0.36, color=YOU_C).set_stroke(YOU_C, 4).move_to(you_pt)
        you = txt("you", 24, YOU_C, weight="BOLD").next_to(ring, RIGHT, buff=0.1)
        keep_inside(you)
        self.play(self.tell("You are the last of the 300 to board.",
                            "And at the very back: you."))
        self.cue("you.")
        self.play(Create(ring), FadeIn(you, shift=LEFT * 0.1), run_time=0.8)
        self.hold(ambient=lambda rt: [Throb(ring, rt, amp=0.1)])

        self.play(self.tell("Your seat is taken? Pick a free one at random.",
                            "Each takes their own seat, or a free one at random if theirs is taken."))
        self.hold(ambient=lambda rt: [Throb(ring, rt, amp=0.1)])

        # the queue starts to move, until the question has been asked
        self.play(FadeOut(ring), FadeOut(you),
                  self.tell("When you board, is your seat still free?",
                            "When you board, what is the chance your seat is free?"),
                  run_time=0.5)
        walk = max(4.4, self.time_left(0.4))
        self.play(Tween(crowd, walk=1.0, run_time=0.8),
                  Tween(crowd, advance=crowd.sp * 10 * walk / 4.4, run_time=walk, rate_func=linear))
        self.wipe()

    # ====================================================================== #
    # 2 · One flight
    # ====================================================================== #
    def scene_flight(self):
        h = self.head("2 · One flight", BUMP_C)
        sched = Schedule(HERO, you_wait=6.0)
        clock = Clock(-0.4)
        cab = Cabin(clock, sched, wall=self.wall, oy=0.2)
        cab.reveal, cab.mark = 0.0, 0.0
        self.add(cab)
        cab.set_opacity(0)
        self.play(cab.animate.set_opacity(1), run_time=0.6)
        self.play(Tween(cab, reveal=1.0, run_time=2.4, rate_func=linear),
                  self.tell("One simulated flight: 300 seats, 30 rows of 10.",
                            "One simulated flight: 300 seats."))
        self.hold()

        # the two seats that matter
        c1 = self.callout("4B · passenger 1's seat", FIRST_C, cab.seat_frame(S_FIRST), up=True)
        c2 = self.callout("26J · your seat", YOU_C, cab.seat_frame(S_YOU), up=False)
        on = self.counter("boarded, of 300", lambda: f"{sched.boarded(clock.t)}")
        self.play(Tween(cab, mark=1.0, run_time=0.8), FadeIn(on),
                  self.tell("Two seats matter: 4B and 26J.",
                            "Watch two: 4B, passenger 1's seat, and 26J, yours."))
        self.cue("4B")
        self.play(FadeIn(c1), run_time=0.5)
        self.cue("26J")
        self.play(FadeIn(c2), run_time=0.5)
        t1 = self.tag("#1", FIRST_C, lambda: cab.person_frame(0))
        self.add(t1)
        self.hold(ambient=lambda rt: [clock.run(2.0, rt)])  # passenger 1 steps in

        # passenger 1 walks in and sits on "8A"; then 2 to 63 board while it is said
        self.play(self.tell("Passenger 1 sits in 8A: passenger 64's seat.",
                            "Passenger 1 sits at random, in 8A: passenger 64's seat."))
        self.play(clock.run(sched.sit[0] + 0.2, self.span("8A", floor=1.2)))
        self.play(clock.run(9.0, self.span(floor=0.6)))

        p64, p153, p251, you = 63, 152, 250, N - 1
        tg = {}
        for p, col in ((p64, BUMP_C), (p153, BUMP_C), (p251, BUMP_C)):
            tg[p] = self.tag(f"#{p + 1}", col, lambda p=p: cab.person_frame(p),
                             dy=lambda p=p: 0.3 if sched.sit[p] > clock.t else -0.3)
        self.play(self.tell("Passengers 2 to 63 find their seats free.",
                            "Passengers 2 to 63 find their seats free."))
        self.play(clock.run(sched.at_own[p64] - 0.2, self.span(floor=2.4)))

        def bumped(p, caption, vo, arrives, picks):
            """One bumped passenger: the queue runs on until they find their seat taken
            (on the word ``arrives``), and they sit in the seat they pick on ``picks``."""
            self.play(self.tell(caption, vo))
            if arrives:  # fast forward to them: passengers board until the word
                self.play(clock.run(sched.at_own[p] - 0.2, self.span(arrives, floor=2.2)))
            self.add(tg[p])
            self.play(clock.run(sched.sit[p] - 0.4, self.span(picks, floor=2.4)))
            self.play(clock.run(sched.sit[p] + 1.0, self.span(floor=0.8)))

        bumped(p64, "64 finds 8A taken, and picks at random: 25A.",
               "64 finds 8A taken, and picks at random: 25A.",
               None, "25A.")
        bumped(p153, "25A is 153's. So 153 is bumped, and picks 13H.",
               "That is 153's seat. So 153 is bumped, and picks 13H.",
               "So 153", "13H.")
        bumped(p251, "13H is 251's. And 251 picks 26J: your seat.",
               "13H is 251's. And 251 picks 26J: your seat.",
               "And 251", "26J")

        glow_at = float(max(sched.sit[: N - 1]))
        self.play(self.tell("When you board, one seat is left: 4B.",
                            "Everyone else sits. When you board, one seat is left: 4B."))
        self.play(clock.run(glow_at, self.span("When you board", floor=1.6)))
        self.play(clock.run(sched.enter[you] + 0.5, self.span("one seat", floor=0.8)))
        ty = self.tag("you", YOU_C, lambda: cab.person_frame(you))
        self.add(ty)
        self.play(clock.run(sched.at_own[you], self.span(floor=2.0)),
                  Tween(cab, glow=1.0, run_time=0.6))
        self.play(self.tell("26J is taken, so you sit in 4B.",
                            "26J is taken, so you sit in 4B. You lose."))
        self.play(clock.run(sched.sit[you] + 0.4, self.span("You lose", floor=2.4)),
                  Tween(cab, glow=0.0, run_time=1.0))
        self.hold(ambient=lambda rt: [Throb(ty, rt, amp=0.14), Tween(cab, halo=1.0, run_time=0.6)])
        self.play(Tween(cab, hush=1.0, run_time=1.0),
                  self.tell("One lost pass: three people bumped, then you.",
                            "One lost pass, three strangers bumped, then you."))
        self.settle(ambient=lambda rt: throbs([tg[p64], tg[p153], tg[p251], ty], rt, amp=0.1))
        self.wipe()

    def callout(self, text, color, at, up=True):
        """A label above (or below) the plane with a leader to a seat's column."""
        t = txt(text, 22, color, weight="BOLD")
        y = 2.68 if up else -2.42
        t.move_to([at[0], y, 0])
        if up:  # clear of the jet bridge
            t.shift(LEFT * max(0.0, t.get_right()[0] - (Plane.DOOR_X - 0.45)))
        keep_inside(t)
        skin = (Plane.SKIN_Y + 0.08) * (1 if up else -1) + 0.2
        a = t.get_bottom() + DOWN * 0.08 if up else t.get_top() + UP * 0.08
        line = Line([at[0], a[1], 0], [at[0], skin, 0]).set_stroke(color, 3)
        dot = Dot([at[0], skin, 0], radius=0.045, color=color)
        return VGroup(t, line, dot)

    # ====================================================================== #
    # 3 · Twelve flights
    # ====================================================================== #
    def scene_twelve(self):
        h = self.head("3 · Twelve more flights", MUTED)
        clock = Clock(-0.5)
        Z = 0.225
        xs, ys = (-4.95, -1.65, 1.65, 4.95), (1.72, -0.12, -1.96)
        cabs, scheds = [], []
        for i, f in enumerate(TWELVE):
            s = Schedule(f, you_wait=3.0)
            x, y = xs[i % 4], ys[i // 4]
            c = Cabin(clock, s, wall=self.wall, z=Z, ox=x, oy=y, detail=False)
            c.mark = 1.0
            cabs.append(c)
            scheds.append(s)
        for c in cabs:
            c.set_opacity(0)
            self.add(c)
        self.play(*[c.animate.set_opacity(1) for c in cabs],
                  self.tell("Twelve more flights, boarding at once.",
                            "Twelve more flights, all at once. Which seat is free when you board?"),
                  run_time=0.8)

        ends = [float(max(s.sit[: N - 1])) for s in scheds]

        def auto_glow(_m):
            for c, s, e in zip(cabs, scheds, ends):
                c.glow = 1.0 if e <= clock.t < s.sit[N - 1] else 0.0

        glow_host = Mobject()
        glow_host.add_updater(auto_glow)
        self.add(glow_host)
        self.play(clock.run(300.0, self.span(floor=4.5)))
        # while it is said, each plane's last free seat glows until you sit in it
        self.play(self.tell("Always 4B or 26J. Never any other seat.",
                            "Always 4B or 26J. Never any other seat."))
        self.play(clock.run(max(ends) + 0.5, self.span("Never", floor=2.4)))
        self.play(clock.run(max(s.sit[N - 1] for s in scheds) + 0.5, self.span(floor=2.0)))
        self.remove(glow_host)

        labels = VGroup()
        wins = 0
        for i, f in enumerate(TWELVE):
            won = f["won"]
            wins += won
            lab = txt("you got 26J" if won else "you got 4B", 18, YOU_C if won else FIRST_C,
                      weight="BOLD")
            lab.move_to([xs[i % 4], ys[i // 4] - 0.86, 0])
            labels.add(lab)
        self.play(LaggedStart(*[FadeIn(l, shift=UP * 0.1) for l in labels], lag_ratio=0.08),
                  *[Tween(c, halo=1.0, run_time=0.8) for c in cabs], run_time=1.2)
        self.play(self.tell("Every other seat's owner boarded before you.",
                            "Any other seat's owner boarded before you: they sat in it, or found it taken."))
        self.hold(ambient=lambda rt: [blink(labels, rt, low=0.45)])
        assert wins == 4
        tally = self.counter("your seat free", lambda: f"{wins} of 12", color=YOU_C)
        self.play(FadeIn(tally),
                  self.tell("4 of 12 went your way: too few to judge.",
                            "You got your seat 4 times in 12: too few to judge."))
        self.settle(ambient=lambda rt: [Throb(tally, rt, amp=0.06)])
        self.wipe()

    # ====================================================================== #
    # 4 · The coin
    # ====================================================================== #
    def scene_coin(self):
        h = self.head("4 · Why one half", BUMP_C)
        b = CHAIN[2]  # passenger 153: 148 free seats
        who, m = b[0], b[1]
        assert (who, m) == (153, 148)
        fig = Figures(self.wall, [(-5.15, -1.55, 2.6, BUMP_C)])
        fig.shrug[0] = 0.0
        name = txt(f"#{who}", 26, BUMP_C, weight="BOLD").move_to([-5.15, -1.92, 0])
        q = txt("?", 64, BUMP_C, weight="BOLD").move_to([-5.0, 1.55, 0])

        # the three kinds of free seat
        red = seat_glyph(FIRST_C, 0.46)
        blue = seat_glyph(YOU_C, 0.46)
        grey = VGroup(*[seat_glyph(MUTED, 0.13, fill=0.45) for _ in range(m - 2)])
        grey.arrange_in_grid(rows=6, buff=0.04)
        gx = -1.15  # centre of the seat column
        red.move_to([gx, 2.0, 0])
        grey.move_to([gx, 0.18, 0])
        blue.move_to([gx, -1.62, 0])
        tx = grey.get_right()[0] + 0.45

        def two(title, line, col, y):
            t1 = txt(title, 24, col, weight="BOLD")
            t2 = txt(line, 20, INK)
            g = VGroup(t1, t2).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
            g.move_to([tx + g.width / 2, y, 0])
            return clamp_width(g, 6.55 - tx)

        r_txt = two(f"4B, passenger 1's seat · 1 in {m}", "The chain stops: you will get your seat.",
                    FIRST_C, 2.0)
        g_txt = two(f"{m - 2} other seats · {m - 2} in {m}", "That seat's owner is bumped next.",
                    INK, 0.18)
        b_txt = two(f"26J, your seat · 1 in {m}", "The chain stops too, and you lose your seat.",
                    YOU_C, -1.62)
        for g in (r_txt, g_txt, b_txt):
            keep_inside(g)
        src = np.array([-4.25, 0.05, 0])
        arrows = VGroup(
            arr(src, red.get_left() + LEFT * 0.08, color=FIRST_C, sw=4),
            arr(src, grey.get_left() + LEFT * 0.08, color=MUTED, sw=4),
            arr(src, blue.get_left() + LEFT * 0.08, color=YOU_C, sw=4),
        )
        self.add(fig)
        fig.set_opacity(0)
        think = lambda rt: [Throb(q, rt, amp=0.08),  # noqa: E731
                            Breathe(fig, rt, attr="think", period=1.6, hi=0.55)]
        self.play(fig.animate.set_opacity(1), FadeIn(name), FadeIn(q, scale=0.6),
                  self.tell(f"Passenger {who}: bumped, with {m} seats free.",
                            f"Back to {who}, bumped, with {m} free seats."),
                  run_time=0.8)
        self.cue(f"{m} free", ambient=think)
        self.play(LaggedStart(FadeIn(red), FadeIn(grey, lag_ratio=0.004), FadeIn(blue),
                              lag_ratio=0.25), Create(arrows, lag_ratio=0.2), run_time=1.6)
        self.hold(ambient=think)
        self.play(FadeIn(r_txt, shift=LEFT * 0.1),
                  self.tell("4B ends the chain. 26J ends it too: you lose.",
                            "If they pick 4B, the chain stops: everyone after, you included, "
                            "finds their seat. If they pick 26J, you lose."))
        self.cue("If they pick 26J", ambient=lambda rt: [Throb(red, rt, amp=0.08)])
        self.play(FadeIn(b_txt, shift=LEFT * 0.1), run_time=0.5)
        self.hold(ambient=lambda rt: [Throb(blue, rt, amp=0.08)])
        self.play(FadeIn(g_txt, shift=LEFT * 0.1),
                  self.tell("Any other seat: its owner is bumped next.",
                            "Any other seat bumps its owner next: here, 13H, passenger 251's."))
        # what 153 really picked: 13H, passenger 251's
        pick = grey[37]
        hi = pick.copy().set_stroke(BUMP_C, 3).set_fill(BUMP_C, 0.9)
        hi_lab = plate(txt("13H, passenger 251's", 18, BUMP_C, weight="BOLD"), op=0.9)
        hi_lab.next_to(hi, UP, buff=0.12)
        self.cue("here, 13H", ambient=think)
        self.play(FadeIn(hi, scale=1.6), FadeIn(hi_lab, shift=DOWN * 0.05), run_time=0.6)
        self.hold(ambient=lambda rt: [Throb(hi, rt, amp=0.3), *think(rt)])
        self.play(*[FadeOut(x) for x in (name, q, red, grey, blue, r_txt, g_txt, b_txt,
                                         arrows, hi, hi_lab)], fig.animate.set_opacity(0),
                  self.tell("The free seats at every pick of our flight.",
                            "These are the free seats at every pick of our flight."), run_time=0.6)
        self.remove(fig)

        # the staircase: every pick of flight 2, seat by seat
        X0, W = -4.25, 10.75 / N
        rows = []
        ys = [1.95, 1.05, 0.15, -0.75, -1.65]
        for i, (p, mm, dest) in enumerate(CHAIN):
            seats = [0] + list(range(p, N))  # owners 1..300 as indices 0..299: free seats
            assert len(seats) == mm, (p, mm)
            y = ys[i]
            ticks = VGroup()
            for s_ in seats:
                col = FIRST_C if s_ == 0 else YOU_C if s_ == N - 1 else "#C3CAD4"
                r = Rectangle(width=W * 0.72, height=0.36, stroke_width=0, fill_color=col,
                              fill_opacity=1).move_to([X0 + (s_ + 0.5) * W, y, 0])
                if s_ in (0, N - 1):  # the two seats that matter: wide enough to see
                    r = Rectangle(width=W * 2.6, height=0.42, stroke_width=0, fill_color=col,
                                  fill_opacity=1)
                    if s_ == 0:
                        r.move_to([X0 + 0.86 * W - 1.3 * W, y, 0])
                    else:
                        r.move_to([X0 + (N - 0.86) * W + 1.3 * W, y, 0])
                ticks.add(r)
            text = "you · 1 left: 4B" if p == N else f"#{p} · {mm} free"
            lab = line_txt(text, 20, YOU_C if p == N else BUMP_C if p > 1
                           else FIRST_C, weight="BOLD")
            put(lab, -6.75, y)
            odds = VGroup()
            if mm > 1:
                o1 = txt(f"1/{mm}", 17, FIRST_C, weight="BOLD")
                o1.next_to(ticks[0], DOWN, buff=0.08).align_to(ticks[0].get_right() + RIGHT * 0.1, LEFT)
                o2 = txt(f"1/{mm}", 17, YOU_C, weight="BOLD")
                o2.next_to(ticks[-1], DOWN, buff=0.08).align_to(ticks[-1].get_left() + LEFT * 0.1, RIGHT)
                odds.add(o1, o2)
            chosen = dest - 1
            k = seats.index(chosen)
            rows.append((lab, ticks, odds, ticks[k], chosen, y))
        axis = txt("seats, in their owners' boarding order", 18, MUTED)
        axis.move_to([X0 + axis.width / 2, ys[0] + 0.5, 0])
        arrow_ = arr(axis.get_right() + RIGHT * 0.05, axis.get_right() + RIGHT * 0.75,
                     color=MUTED, sw=2.5, buff=0.0, tip=0.14)
        self.play(FadeIn(axis), FadeIn(arrow_), run_time=0.5)
        drops = []

        def show(i):
            lab, ticks, odds, ch, chosen, y = rows[i]
            self.play(FadeIn(lab, shift=RIGHT * 0.1),
                      LaggedStart(*[FadeIn(t) for t in ticks], lag_ratio=0.6 / max(len(ticks), 1)),
                      FadeIn(odds), run_time=0.9)
            hl = ch.copy().set_fill(BUMP_C if chosen not in (0,) else FIRST_C, 1)
            if chosen == N - 1:
                hl = ch.copy().set_fill(YOU_C, 1)
            if chosen not in (0, N - 1):
                hl.stretch(2.4, 0)
            hl.stretch(1.25, 1)
            hl.set_stroke(INK, 1.5)
            self.play(FadeIn(hl, scale=1.8), run_time=0.35)
            drops.append(hl)
            if i + 2 < len(rows):
                nxt = rows[i + 1][5]
                d = Line(hl.get_bottom(), [hl.get_center()[0], nxt + 0.2, 0]).set_stroke(BUMP_C, 3)
                self.play(Create(d), run_time=0.3)
                drops.append(d)

        show(0)
        self.hold(ambient=lambda rt: [blink(VGroup(rows[0][1][0], rows[0][1][-1]), rt)])
        self.play(self.tell("4B and 26J stay free while the chain runs.",
                            "The strips shrink, but 4B and 26J stay free: taking either ends the chain."))
        for i in range(1, len(rows)):
            show(i)
        ends = VGroup(*[r[1][0] for r in rows], *[r[1][-1] for r in rows[:4]])
        self.hold(ambient=lambda rt: [blink(ends, rt)])

        # the odds at every pick: the same for the two ends
        self.play(self.tell("At every pick, the two are equally likely.",
                            "And at every pick, the two are equally likely: 1 in 300 each, then 1 in 237."))
        for i, phrase in ((0, "1 in 300"), (1, "1 in 237")):
            self.cue(phrase, ambient=lambda rt: [blink(ends, rt)])
            self.play(*throbs(list(rows[i][2]), 1.0, amp=0.3))
        all_odds = VGroup(*[r[2] for r in rows])
        self.hold(ambient=lambda rt: [blink(all_odds, rt, low=0.4)])

        # the two columns that never go away
        top, bot = rows[0][1], rows[-1][1]
        cols = VGroup(
            DashedLine(top[0].get_top() + UP * 0.12, bot[0].get_bottom() + DOWN * 0.12,
                       dash_length=0.08).set_stroke(FIRST_C, 2.5),
            DashedLine(top[-1].get_top() + UP * 0.12,
                       [top[-1].get_center()[0], rows[3][1][-1].get_bottom()[1] - 0.12, 0],
                       dash_length=0.08).set_stroke(YOU_C, 2.5),
        )
        self.play(Create(cols),
                  self.tell("You end up in 26J or 4B: a coin toss.",
                            "So the chain is as likely to end on 4B as on 26J. "
                            "You get your seat, or 4B: a coin toss."),
                  run_time=0.8)
        coin = Coin(r=0.72).move_to([-1.6, -1.15, 0])
        self.cue("You get", ambient=lambda rt: [blink(ends, rt)])
        self.play(FadeIn(coin, scale=0.6), run_time=0.4)
        self.play(coin.flip(9, run_time=max(2.4, self.span("a coin toss"))))
        half = txt("50 / 50", 34, INK, weight="BOLD").next_to(coin, RIGHT, buff=0.35)
        self.play(FadeIn(half, shift=UP * 0.1), run_time=0.5)
        self.hold(extra=1.2, ambient=lambda rt: [coin.flip(max(1, round(rt / 1.2)) * 2,
                                                          run_time=rt, ease=False)])
        self.wipe()

    # ====================================================================== #
    # 5 · A million flights
    # ====================================================================== #
    def scene_million(self):
        h = self.head("5 · A million flights", YOU_C)
        grid = np.array(MIL["grid"], dtype=float)
        run = np.array(MIL["running"])
        X0, X1, Y0, Y1 = -5.6, 1.6, -2.1, 2.0
        lx = lambda f: X0 + (X1 - X0) * math.log10(f) / 6  # noqa: E731
        ly = lambda v: Y0 + (Y1 - Y0) * v  # noqa: E731
        axes = VGroup(Line([X0, Y0, 0], [X1, Y0, 0]), Line([X0, Y0, 0], [X0, Y1, 0]))
        axes.set_stroke(MUTED, 2)
        half = DashedLine([X0, ly(0.5), 0], [X1, ly(0.5), 0], dash_length=0.1).set_stroke(MUTED, 2)
        xt = VGroup()
        for e, s in enumerate(("1", "10", "100", "1k", "10k", "100k", "1M")):
            x = X0 + (X1 - X0) * e / 6
            xt.add(Line([x, Y0, 0], [x, Y0 - 0.08, 0]).set_stroke(MUTED, 2))
            xt.add(txt(s, 18, MUTED).move_to([x, Y0 - 0.3, 0]))
        xlab = txt("flights simulated (log scale)", 19, MUTED).move_to([(X0 + X1) / 2, Y0 - 0.68, 0])
        yt = VGroup()
        for v, s in ((0, "0%"), (0.5, "50%"), (1, "100%")):
            yt.add(txt(s, 18, MUTED).next_to([X0, ly(v), 0], LEFT, buff=0.15))
        ylab = txt("your seat free", 19, YOU_C, weight="BOLD").move_to([X0 + 1.1, Y1 + 0.25, 0])
        self.play(Create(axes), FadeIn(xt), FadeIn(yt), FadeIn(xlab), FadeIn(ylab), Create(half),
                  self.tell("A million simulated flights of 300.",
                            "Is it really one half? A million simulated flights."), run_time=1.0)
        u = ValueTracker(0.0)  # log10 of flights so far

        def curve():
            k = int(np.searchsorted(np.log10(grid), u.get_value(), side="right"))
            k = max(k, 2)
            pts = [[lx(f), ly(v), 0] for f, v in zip(grid[:k], run[:k])]
            c = VMobject().set_points_as_corners(pts).set_stroke(YOU_C, 3)
            return c

        line = always_redraw(curve)
        tip = always_redraw(lambda: Dot(line.get_end(), radius=0.06, color=YOU_C))
        def at():  # the last point of the grid reached: a real count and its real share
            return max(int(np.searchsorted(np.log10(grid), u.get_value() + 1e-9, side="right")) - 1, 0)

        cnt = Readout(lambda: f"{num(int(grid[at()]))} flights",
                      lambda m: m.move_to([2.2 + m.width / 2, 2.2, 0]), fs=24)
        share = Readout(lambda: "{:.2f}%".format(100 * run[at()]),
                        lambda m: m.move_to([2.2 + m.width / 2, 1.62, 0]), fs=40, color=YOU_C)
        self.add(line, tip, cnt, share)
        self.play(u.animate.set_value(6.0), run_time=max(5.6, self.span(floor=0.5)),
                  rate_func=lambda a: a ** 0.8)
        wins = MIL["wins"]
        assert wins == 500_161 and f"{100 * MIL['share']:.2f}" == "50.02"
        self.play(self.tell(f"Your seat was free in {num(wins)}: 50.02%.",
                            "Your seat was free in 50.02 percent of them."))
        self.hold(ambient=lambda rt: [Throb(share, rt, amp=0.05)])

        # exact, any plane size
        rows = VGroup()
        for n, p in zip(EX["sizes"], EX["p"]):
            assert p == "1/2"
            lab = line_txt(f"{num(n)} seats", 20, INK)
            bar = VGroup(
                Rectangle(width=1.0, height=0.3, stroke_width=0, fill_color=YOU_C, fill_opacity=1),
                Rectangle(width=1.0, height=0.3, stroke_width=0, fill_color=FIRST_C, fill_opacity=1),
            ).arrange(RIGHT, buff=0.03)
            fr = line_txt(p, 22, INK, weight="BOLD")
            rows.add(VGroup(lab, bar, fr))
        for i, r in enumerate(rows):
            y = 0.75 - i * 0.52
            put(r[0], 2.15, y)
            r[1].move_to([4.95, y, 0])
            put(r[2], 6.15, y)
        head2 = txt("exact answer", 19, MUTED).move_to([4.95, 1.15, 0])
        self.play(FadeIn(head2), LaggedStart(*[FadeIn(r, shift=LEFT * 0.1) for r in rows],
                                             lag_ratio=0.15),
                  self.tell("Exactly 1/2, for a plane of any size.",
                            "Exactly one half, for a plane of any size. The 300 never mattered."),
                  run_time=1.4)
        self.settle(ambient=lambda rt: throbs([r[1] for r in rows], rt, amp=0.05))
        self.wipe()

    # ====================================================================== #
    # 6 · The chaos
    # ====================================================================== #
    def scene_chaos(self):
        h = self.head("6 · The chaos", BUMP_C)
        pb = np.array(EX["p_bumped"])  # passengers 2 .. 300
        freq = np.array(MIL["bumps"][1:]) / MIL["flights"]
        X0, X1, Y0, Y1 = -5.3, 5.2, -2.1, 2.05
        W = (X1 - X0) / (N - 1)
        ly = lambda v: Y0 + (Y1 - Y0) * v / 0.5  # noqa: E731
        axes = VGroup(Line([X0, Y0, 0], [X1 + 0.1, Y0, 0]), Line([X0, Y0, 0], [X0, Y1, 0]))
        axes.set_stroke(MUTED, 2)
        yt = VGroup()
        for v, s in ((0, "0%"), (0.25, "25%"), (0.5, "50%")):
            yt.add(txt(s, 18, MUTED).next_to([X0, ly(v), 0], LEFT, buff=0.15))
            if v:
                yt.add(DashedLine([X0, ly(v), 0], [X1, ly(v), 0], dash_length=0.08)
                       .set_stroke(FAINT, 1.5))
        ylab = txt("chance their own seat is taken", 19, BUMP_C, weight="BOLD").move_to([X0 + 1.55, Y1 + 0.28, 0])
        xt = VGroup()
        for k in (2, 100, 200, 300):
            x = X0 + (k - 2 + 0.5) * W
            xt.add(Line([x, Y0, 0], [x, Y0 - 0.08, 0]).set_stroke(MUTED, 2))
            xt.add(txt(f"#{k}", 18, MUTED).move_to([x, Y0 - 0.3, 0]))
        xlab = txt("place in the queue", 19, MUTED).move_to([(X0 + X1) / 2, Y0 - 0.66, 0])
        bars = VGroup()
        for i, p in enumerate(pb):
            col = YOU_C if i == N - 2 else BUMP_C
            hgt = max(ly(p) - Y0, 0.01)
            bars.add(Rectangle(width=W * 0.8, height=hgt, stroke_width=0, fill_color=col,
                               fill_opacity=0.85).move_to([X0 + (i + 0.5) * W, Y0 + hgt / 2, 0]))
        dots = VGroup(*[Dot([X0 + (i + 0.5) * W, ly(f), 0], radius=0.022, color=INK)
                        for i, f in enumerate(freq)])
        self.play(Create(axes), FadeIn(yt), FadeIn(ylab), FadeIn(xt), FadeIn(xlab),
                  self.tell("Each passenger's chance of being bumped.",
                            "Who pays for the mistake? Each passenger's chance of finding their seat taken."), run_time=0.9)
        self.play(LaggedStart(*[GrowFromEdge(b, DOWN) for b in bars], lag_ratio=0.01),
                  run_time=max(3.0, self.span(floor=0.5)))
        self.hold()
        legend = VGroup(
            Rectangle(width=0.22, height=0.22, stroke_width=0, fill_color=BUMP_C, fill_opacity=0.85),
            txt("exact", 18, MUTED),
            Dot(radius=0.05, color=INK),
            txt("a million simulated flights", 18, MUTED),
        ).arrange(RIGHT, buff=0.14)
        legend[2].shift(RIGHT * 0.25)
        legend[3].shift(RIGHT * 0.25)
        legend.move_to([0.9, Y1 + 0.3, 0])
        self.play(self.tell("The dots: a million simulated flights.",
                            "The dots, from a million flights, land on the exact chances."))
        self.play(LaggedStart(*[FadeIn(d) for d in dots], lag_ratio=0.004), FadeIn(legend),
                  run_time=max(1.6, self.span("land on", floor=0.5)))
        self.hold(ambient=lambda rt: [blink(dots, rt, low=0.35)])

        def note(k, text, col, dx=0.0, dy=0.45):
            """A label near the top of passenger k's bar, with a leader to it."""
            i = k - 2
            top = np.array([X0 + (i + 0.5) * W, ly(pb[i]), 0])
            t = txt(text, 19, col, weight="BOLD")
            t.move_to(top + UP * dy + RIGHT * dx)
            keep_inside(t)
            (x0, y0, _), (x1, y1, _) = t.get_corner(DL), t.get_corner(UR)
            near = np.array([min(max(top[0], x0 - 0.06), x1 + 0.06),
                             min(max(top[1], y0 - 0.06), y1 + 0.06), 0])
            lead = Line(near, top + (near - top) * 0.06 / max(np.linalg.norm(near - top), 1e-6))
            lead.set_stroke(col, 2)
            return VGroup(t, lead)

        last20 = pb[-20:].sum() / pb.sum()  # passengers 281 .. 300
        assert 0.5 < last20 < 0.502, last20
        odds = {k: round(1 / pb[k - 2]) for k in (2, 200, 299, 300)}
        assert odds == {2: 300, 200: 102, 299: 3, 300: 2}
        n2 = note(2, f"#2: 1 in {odds[2]}", BUMP_C, dx=0.95, dy=0.4)
        n200 = note(200, f"#200: 1 in {odds[200]}", BUMP_C, dx=-0.6, dy=0.55)
        n299 = note(299, f"#299: 1 in {odds[299]}", BUMP_C, dx=-1.25, dy=0.05)
        nyou = note(300, "you: 1 in 2", YOU_C, dx=-0.95, dy=0.25)
        self.play(self.tell("Early boarders are almost safe.",
                            f"Early boarders are almost safe: 1 in {odds[2]} for passenger 2."))
        self.cue(f"1 in {odds[2]}")
        self.play(FadeIn(n2), run_time=0.5)
        self.play(Succession(Wait(0.6), FadeIn(n200, run_time=0.5)))
        self.hold(ambient=lambda rt: throbs([n2, n200], rt, amp=0.1))
        late = lambda rt: throbs([n299, nyou, bars[-1], bars[-2]], rt, amp=0.1)  # noqa: E731
        self.play(self.tell("Half of all bumps hit the last 20 to board.",
                            f"Then it climbs: 1 in {odds[299]} for passenger 299, and 1 in "
                            f"{odds[300]} for you. Half of all bumps hit the last 20 to board."))
        self.cue(f"1 in {odds[299]}")
        self.play(FadeIn(n299), run_time=0.5)
        self.cue(f"1 in {odds[300]}")
        self.play(FadeIn(nyou), run_time=0.5)
        self.hold(ambient=late)
        mean = EX["mean_bumped"]
        assert abs(mean - 5.2827) < 1e-3 and abs(MIL["mean_bumped"] - mean) < 0.01
        avg = self.counter("bumped per flight, on average", lambda: f"{mean:.1f}", color=BUMP_C)
        self.play(FadeIn(avg), self.tell("On average, 5.3 passengers bumped per flight.",
                                         f"One lost pass bumps {mean:.1f} passengers, on average."))
        self.hold(ambient=lambda rt: [Throb(avg, rt, amp=0.08)])
        self.play(self.tell("One mistake, a chain of picks, a fair coin.",
                            "One mistake, a chain of random picks, and a fair coin."))
        self.settle(ambient=lambda rt: throbs([avg, nyou, bars[-1]], rt, amp=0.08))
        self.wipe()


# --------------------------------------------------------------------------- #
# small glyphs
# --------------------------------------------------------------------------- #
def seat_glyph(color, size, fill=0.85):
    """A seat seen from above: cushion and backrest, in ``color``."""
    body = RoundedRectangle(width=size * 0.92, height=size, corner_radius=size * 0.18)
    body.set_stroke(color, max(1.0, size * 6)).set_fill(color, fill * 0.35)
    back = RoundedRectangle(width=size * 0.26, height=size, corner_radius=size * 0.12)
    back.set_stroke(width=0).set_fill(color, fill)
    back.align_to(body, LEFT)
    return VGroup(body, back)


def boarding_pass():
    """Passenger 1's boarding pass."""
    card = RoundedRectangle(width=3.0, height=1.45, corner_radius=0.12)
    card.set_stroke(INK, 3).set_fill("#FFFFFF", 1)
    band = Rectangle(width=3.0, height=0.38).set_stroke(width=0).set_fill(FIRST_C, 1)
    band.align_to(card, UP)
    title = txt("BOARDING PASS", 20, "#FFFFFF", weight="BOLD").move_to(band)
    seat = txt("SEAT 4B", 34, INK, weight="BOLD")
    who = txt("PASSENGER 1", 18, MUTED)
    VGroup(who, seat).arrange(DOWN, buff=0.08, aligned_edge=LEFT).move_to(card).shift(DOWN * 0.18 + LEFT * 0.35)
    stub = DashedLine([0.75, -0.72 + 0.05, 0], [0.75, 0.72 - 0.4, 0], dash_length=0.07)
    stub.set_stroke(MUTED, 2).shift(card.get_center())
    return VGroup(card, band, title, who, seat, stub)


def blink(group, run_time, period=1.1, low=0.3):
    """The fill of ``group`` dims and comes back, ``run_time`` long: "these ones"."""
    cycles = max(1, round(run_time / period))

    def upd(m, a):
        m.set_fill(opacity=low + (1 - low) * (0.5 + 0.5 * math.cos(math.tau * cycles * a)))

    return UpdateFromAlphaFunc(group, upd, run_time=run_time, rate_func=linear)


class Coin(VGroup):
    """A coin with 4B on one face and 26J on the other; ``flip(n)`` spins it."""

    def __init__(self, r=0.95):
        super().__init__()
        self.r = r
        self.faces = []
        for col, s in ((FIRST_C, "4B"), (YOU_C, "26J")):
            disc = Circle(radius=r).set_stroke(INK, 4).set_fill(col, 1)
            lab = txt(s, 40, "#FFFFFF", weight="BOLD").move_to(disc)
            self.faces.append(VGroup(disc, lab))
        self.add(self.faces[0])

    def flip(self, half_turns, run_time=3.0, ease=True):
        """Spin ``half_turns`` half turns from the face showing now (easing to a stop,
        or at a steady rate with ``ease=False``)."""
        base = [f.copy() for f in self.faces]
        k0 = getattr(self, "k0", 0)
        self.k0 = (k0 + half_turns) % 2

        def upd(m, a):
            ang = math.pi * half_turns * (rate_functions.ease_out_cubic(a) if ease else a)
            k = (k0 + int(ang // math.pi)) % 2
            sy = max(abs(math.cos(ang)), 0.02)
            face = base[min(k, 1)].copy().stretch(sy, 1).move_to(m.get_center())
            m.submobjects = [face]

        return UpdateFromAlphaFunc(self, upd, run_time=run_time, rate_func=linear)


class _Flat(_Common, Scene):
    def __init__(self, **kw):
        kw.setdefault("camera_class", PainterCamera)
        super().__init__(**kw)


class Intro(_Flat):
    def construct(self):
        self.over_card(INTRO_VO)
        self.play_intro()


class Queue(_Flat):
    def construct(self):
        self.scene_queue()


class Flight(_Flat):
    def construct(self):
        self.scene_flight()


class Twelve(_Flat):
    def construct(self):
        self.scene_twelve()


class CoinScene(_Flat):
    def construct(self):
        self.scene_coin()


class Million(_Flat):
    def construct(self):
        self.scene_million()


class Chaos(_Flat):
    def construct(self):
        self.scene_chaos()


class Outro(_Flat):
    def construct(self):
        self.play_outro()


class AirplaneSeatFilm(_Flat):
    def construct(self):
        self.over_card(INTRO_VO)
        self.play_all()
