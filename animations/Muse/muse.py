"""Meet Muse: what Meta's personal agent is, how good it is, and why it matters.

A short narrated film in the look of the Lean French Law film (~/docs/editorai-film): a
near-white paper and a night, Didot for the name, Charter for the titles, one
blue for Muse, a cold open cut on the beat, and a sound bed of synthesised effects
(``tools/sfx.py``). As in every film of the series, a view is its title and its picture:
no caption, no source line, no subtitle. The voice carries the explanation, the README
carries the sources.

STORYBOARD (narrated: the voice sets the length of every beat)

    view (its title)           hero visual                               what moves
    0 (cold open, title)       six errands Meta lists, one per cut;      six cuts on the beat; the cards fly into a ring
                               "Muse" in Didot in a ring of them         round the name; two phones: a chatbot answers
                                                                         with instructions, Muse answers "Booked"
    1 Its own computer         the phone (the chat) and Muse's computer: Muse flies out of the phone and its computer
                               a browser, a terminal, files              grows round it; the browser books the table and
                                                                         pays; the terminal writes the tool it lacks; the
                                                                         lights go out (the app is closed) and it keeps
                                                                         working; the phone wakes for a yes (the deposit
                                                                         too was paid only after an Allow)
    2 Who holds the keys?      the computer opened: Muse's cell,         your keys go straight to Sentinel's vault; the wall
                               Sentinel's cell, the wall, the door,      rises; a request to a scam site is stopped, the
                               three sites; Meta's card                  invites wait for your Allow; a stand-in key is
                                                                         checked, then swapped for the real one at the door;
                                                                         the catch: Meta's way in, training switched on
    3 How good is it?          OSWorld 2.0 bars, tasks fully finished    1.2 and 1.3 grow to 17.9; 1.3 goes on to 32.0
                               (Meta's scorecard, 2 Sep 2026)            (x1.8); Meta's own row is shown; Opus 5 and GPT-5.6
                                                                         Sol join; the rows sort; the two rivals dim
    4 Who gets one?            a disc of people; a counter to three      the disc fills as the counter runs; Muses link up
                               billion                                   in small groups; everyone falls into a ring round
                                                                         the name

Persistent motif: Muse is one blue dot. It lives in the phone's header, flies out to its
own computer, sits in its cell behind Sentinel, starts the bar of its own model, and is the
first of the people of the last view.
Real data: Meta's Muse launch post and engineering posts (8 Sep 2026), Muse Network (21 Dec
2026), the Muse Spark 1.3 scorecard (OSWorld 2.0, binary score), WhatsApp's "more than 3
billion" monthly users (Meta, Q1 2025). The restaurant, the guests, the code and the sites in
the story are made up for the film (README).

    ./render.sh own --quick --check   # one view, 480p, edge scan + contact sheet
    ./render.sh full -q h             # the film (1080p60)
Pacing knobs: MU_QUICK, MU_DELAY, MU_READ; MU_VOICE=0 ignores the recorded voice.
Sound: MX_SFX_DIR=<dir> makes every scene write its sound events (tools/sfx.py).
"""

from __future__ import annotations

import json
import os
from pathlib import Path

# The page is the film's own paper (kit.PAPER); the light theme gives manimx a near-black ink.
os.environ.setdefault("MX_THEME", "light")

import numpy as np  # noqa: E402
from manimx import *  # noqa: E402, F403

from kit import *  # noqa: E402, F403  (after manimx: the film's own pieces)

HERE = Path(__file__).resolve().parent
# The film with sound effects only (the default since 29 Dec 2026): no voice, the beats are
# timed from the script's words at a brisker pace. MU_SILENT=0 renders the narrated cut.
SILENT = os.environ.get("MU_SILENT", "1") != "0"
VOICE = None if SILENT else load_voice(HERE / "narration" / "voice.json", "MU")

# ---- the numbers ------------------------------------------------------------------- #
# Muse Spark 1.3 scorecard (research.meta.ai/blog/introducing-muse-spark-1-3, 2 Sep 2026), OSWorld
# 2.0, binary score (the share of tasks fully finished); each model at the setting Meta gives it.
# Partial credit, for the README: 66.9 / 47.6 / 62.7 / 68.3.
OSWORLD = {
    "Muse Spark 1.2": 17.9,  # (xhigh)
    "Muse Spark 1.3": 32.0,  # (max)
    "GPT-5.6 Sol": 27.3,  # (max)
    "Claude Opus 5": 31.4,  # (max)
}
assert round(OSWORLD["Muse Spark 1.2"]) == 18 and round(OSWORLD["Muse Spark 1.3"]) == 32  # "from eighteen to thirty two"
JUMP = OSWORLD["Muse Spark 1.3"] / OSWORLD["Muse Spark 1.2"]
assert 1.7 < JUMP < 2.0  # "nearly doubled"
assert abs(OSWORLD["Muse Spark 1.3"] - OSWORLD["Claude Opus 5"]) < 1.0  # "neck and neck with Claude Opus five"
assert OSWORLD["GPT-5.6 Sol"] < OSWORLD["Muse Spark 1.3"]  # "and ahead of GPT five point six"
WHATSAPP = 3_000_000_000  # "more than 3 billion monthly users" (Meta, Q1 2025)

# ---- the script: every line the narrator says; none of it is written on screen ----- #
VO = {
    "intro": "Ask a plain chatbot to book you a table, and it tells you how. Ask Muse, and the table's booked.",
    "o1": "Muse is Meta's new personal agent. You text it like a friend, in its app or in WhatsApp.",
    "o2": "But it lives on its own computer, in Meta's cloud. A browser, a terminal, files.",
    "o3": "So it opens websites, fills in forms, and pays, once you say yes. If a tool it needs doesn't exist, it writes one.",
    "o4": "Close the app, and it keeps working. It comes back when it needs your yes.",
    "k1": "Giving an AI your accounts sounds risky. So Muse has a guard.",
    "k2": ("A second agent, Sentinel, on the same machine, walled off. "
           "Meta says nothing leaves unless Sentinel allows it, or asks you."),
    "k3": ("And Meta says Muse never sees your passwords. For your apps, it holds a stand-in key, "
           "and Sentinel swaps in the real one on the way out."),
    "k4": ("One catch. Meta can still get into that computer to run the service, "
           "and by default, your chats help train its models."),
    "g1": ("At launch, its brain was Muse Spark one point three. On OSWorld, a test of real computer work, "
           "the share of tasks it fully finished nearly doubled, from eighteen to thirty two percent."),
    "g2": ("On Meta's own scorecard in September, that put it neck and neck with Claude Opus five, "
           "and ahead of GPT five point six. Both have newer versions now."),
    "e1": ("Meta calls it the first personal agent built for everyone. There's a free tier, and it's built "
           "into WhatsApp, which three billion people use, in a growing list of countries."),
    "e2": "And since December, Muses can team up, and plan a trip together while you get on with your day.",
    "e3": "A chatbot tells you how. Muse does it, and asks before it spends or sends.",
    "outro": "Thanks for watching.",
}
for _key, _text in VO.items():
    assert "—" not in _text and "–" not in _text and "--" not in _text, _key

RNG = np.random.default_rng(1958)

# ---- one place for each actor ------------------------------------------------------ #
PHONE_AT = np.array([-4.85, -0.15, 0])  # the phone of the first view
VM_AT = np.array([1.78, -0.42, 0])  # Muse's computer in the first view
VM2_AT = np.array([-1.5, -0.42, 0])  # ... moved over in the second
FIELD_AT = np.array([2.6, -0.35, 0])  # the people of the last view
FIELD_R = 2.95
N_PEOPLE = 1300


class _Common(NarratedMixin):
    pace = Pace.from_env("MU", read=2.6, delay=1.0, anim_slow=1.0, end_hold=1.6)
    TITLE = "Muse"
    RULE_COLOR = MUSE_C
    SCENES = ("own", "keys", "good", "everyone")
    TRACE_ENV = "MU_TRACE"
    VOICE = VOICE
    WPS = 3.1 if SILENT else (VOICE["words_a_second"] if VOICE else 2.75)
    VO_PAD = 0.35 if SILENT else 0.5
    END_BREATH = 0.9
    background = PAPER
    WIPE_RT = 0.6

    # ---- pacing with no voice ------------------------------------------------------ #
    # The beats are still timed from the script's words, but nobody says them: a picture waits
    # at most CUE_CAP for its next change and HOLD_CAP at the end of a beat. The dead time is
    # taken out of the line's clock, so the changes after it keep their spacing.
    CUE_CAP, HOLD_CAP = 1.8, 1.5

    def cue(self, phrase, lead=0.3, ambient=None):
        if SILENT and not self.pace.quick:
            excess = self.until(phrase, lead) - self.CUE_CAP
            if excess > 0:
                self._vo_t0 -= excess
                self._cap_t0 -= excess
        return super().cue(phrase, lead, ambient)

    def hold(self, extra=0.0, floor=0.3, ambient=None):
        if SILENT and not self.pace.quick and self._cap_need is not None:
            excess = self._cap_need + extra - (self.renderer.time - self._cap_t0) - self.HOLD_CAP
            if excess > 0:
                self._cap_t0 -= excess
        return super().hold(extra, floor, ambient)

    # ---- sound ------------------------------------------------------------------ #
    def sfx(self, kind, at=0.0, **kw):
        """Note a sound for tools/sfx.py: ``kind`` at this moment (+ ``at`` seconds)."""
        if self.pace.quick or not os.environ.get("MX_SFX_DIR"):
            return
        self.__dict__.setdefault("_sfx", []).append({"t": round(self.renderer.time + at, 4), "kind": kind, **kw})

    def tear_down(self):
        out = os.environ.get("MX_SFX_DIR")
        if out and not self.pace.quick:
            path = Path(out) / f"{type(self).__name__}.json"
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_text(json.dumps({"scene": type(self).__name__, "end": round(self.renderer.time, 4),
                                        "events": self.__dict__.get("_sfx", [])}, indent=1))
        super().tear_down()

    # ---- house pieces in this film's type ------------------------------------------ #
    def header(self, label, color=P_INK):
        """The view's title: Charter, top left, no rule (the Lean French Law titles)."""
        t = serif(label, fs=40, color=color).to_corner(UL, buff=0.55)
        self.sfx("paper", gain=0.035, pan=-0.7)
        self.sfx("whoosh", f0=700, f1=2200, dur=0.55, gain=0.035, pan=[-0.9, -0.5])
        self.play(FadeIn(t, shift=RIGHT * 0.25), run_time=0.6)
        return t

    @staticmethod
    def pan(m):
        """Where a mobject sits between the speakers (-1 left, 1 right)."""
        return round(float(np.clip(m.get_center()[0] / 7.1, -0.9, 0.9)), 2)

    def typing(self, text_mob, rt, pan=0.0):
        """Type a Text in, character by character, with a key sound for most letters."""
        n = max(1, len(text_mob.submobjects))
        self.sfx("typing", dur=rt, keys=max(2, int(n * 0.6)), pan=pan, gain=0.042)
        return AddTextLetterByLetter(text_mob, run_time=rt, rate_func=linear)

    @staticmethod
    def bob(dots, rt, period=0.9, amp=0.06):
        """Typing dots: each rises and falls in turn, for ``rt`` seconds."""
        base = [d.get_center().copy() for d in dots]

        def f(m, a):
            t = a * rt
            for k, (d, b) in enumerate(zip(m, base, strict=True)):
                d.move_to(b + UP * amp * max(0.0, np.sin(TAU * (t / period) - k * 0.9)))

        return UpdateFromAlphaFunc(dots, f, rate_func=linear, run_time=rt)

    @staticmethod
    def blink(m_, rt, period=0.8):
        """A caret blinking (on, then off) for ``rt`` seconds."""
        return UpdateFromAlphaFunc(m_, lambda m, a: m.set_stroke(opacity=1.0 if (a * rt / period) % 1 < 0.55 else 0.0),
                                   rate_func=linear, run_time=rt)

    @staticmethod
    def ping(card_, color=OK_C):
        """A coloured outline that lights round a card and dies down (the card is untouched)."""
        edge = card_[0].body.copy().set_fill(opacity=0).set_stroke(color, 4)
        return Succession(FadeIn(edge, run_time=0.2), FadeOut(edge, run_time=0.4))

    @staticmethod
    def approval(phone, question):
        """Muse asks on the phone: a sheet with the question, Deny and Allow. Returns
        ``(sheet, allow, tap)``; the sheet sits over the chat, low on the screen."""
        ask = VGroup(sans("Muse", fs=15, color=P_MUTED, weight="BOLD"),
                     sans(question, fs=19, color=P_INK, weight="BOLD")).arrange(DOWN, aligned_edge=LEFT, buff=0.1)
        allow = button("Allow", color=OK_C, w=0.95, h=0.4, fs=15)
        deny = button("Deny", color=P_FAINT, w=0.95, h=0.4, fs=15)
        body = VGroup(ask, VGroup(deny, allow).arrange(RIGHT, buff=0.14)).arrange(DOWN, aligned_edge=LEFT, buff=0.22)
        card_ = VGroup(sheet(max(body.width + 0.5, 2.6), body.height + 0.44, radius=0.18), body)
        body.move_to(card_[0])
        card_.move_to(phone.case.get_center() + DOWN * 1.75).set_z_index(6)
        tap = Circle(radius=0.17, stroke_color=OK_C, stroke_width=3).move_to(allow).set_z_index(7)
        return card_, allow, tap

    def sky(self, color=PAPER):
        """A full-frame sheet behind everything: the lights go out by recolouring it."""
        s = Rectangle(width=config.frame_width + 0.4, height=config.frame_height + 0.4, stroke_width=0,
                      fill_color=color, fill_opacity=1).set_z_index(-100)
        self.add(s)
        return s

    # ---- the phone of the hook and of the first view ---------------------------------- #
    def booking_phone(self):
        """The Muse phone once the table is booked: the request and the confirmation."""
        p = Phone("Muse")
        ask = p.bubble(["Book a table for 6,", "Saturday, 8 PM."], me=True)
        done = p.card_at(chat_card(["Booked", "Bistro Lucia", "Sat · 8:00 PM"], w=2.4))
        p.chat.add(ask, done)
        p.ask, p.done = ask, done
        return p

    # ---- bookends ---------------------------------------------------------------- #
    def play_intro(self):
        kinds = ["table", "flight", "groceries", "calendar", "invite", "bill"]
        cards = [task_card(k) for k in kinds]
        cuts = [0.36, 0.34, 0.32, 0.3, 0.28, 0.3]
        tilt = [-0.035, 0.03, -0.02, 0.04, -0.03, 0.02]
        self.sfx("riser", dur=sum(cuts) + 0.05, gain=0.2)
        for i, (c, dt) in enumerate(zip(cards, cuts, strict=True)):
            c.scale(1.5).rotate(tilt[i]).move_to(np.array([0.25 * (-1) ** i, 0.12 * (-1) ** (i + 1), 0]))
            self.add(c)
            self.sfx("clack", tone=0.95 if i % 2 == 0 else 1.07, gain=0.22, pan=0.16 * (-1) ** i)
            self.play(c.animate.scale(1.035).shift(RIGHT * 0.06 * (-1) ** i), run_time=dt, rate_func=linear)
            self.remove(c)

        # The name lands in a ring of the errands.
        meet = serif("Meet", fs=34, color=P_MUTED)
        name = didot("Muse", fs=150, color=P_INK)
        meet.next_to(name, UP, buff=0.18)
        byline = sans(BYLINE, fs=24, color=P_MUTED).next_to(name, DOWN, buff=0.5)
        title = VGroup(meet, name, byline)
        small = [task_card(k).scale(0.34) for k in kinds]
        theta = ValueTracker(0.0)
        rx, ry = 5.1, 2.85
        base = [PI / 2 + i * TAU / 6 + 0.2 for i in range(6)]

        def ring_pos(i, t):
            a = base[i] + t
            return np.array([rx * np.cos(a), ry * np.sin(a) - 0.05, 0])

        starts = [ring_pos(i, -0.9) * 2.1 for i in range(6)]
        for i, c in enumerate(small):
            c.move_to(starts[i]).scale(2.2)
        self.sfx("blow", gain=0.3)
        self.sfx("sub", gain=0.32)
        self.sfx("whoosh", f0=2400, f1=320, dur=1.3, gain=0.2, pan=[-0.7, 0.6], shape="ebb")
        for i in range(6):  # each errand settles into its place on the ring
            self.sfx("tick", at=0.55 + 0.09 * i, f=3800 + 250 * i, gain=0.02, pan=round(float(np.cos(base[i])) * 0.8, 2))
        self.play(
            FadeIn(name, scale=1.08), FadeIn(meet, shift=DOWN * 0.15),
            *[c.animate.scale(1 / 2.2).move_to(ring_pos(i, 0)) for i, c in enumerate(small)],
            run_time=1.1, rate_func=rate_functions.ease_out_cubic,
        )
        for i, c in enumerate(small):
            c.add_updater(lambda m, dt, i=i: m.move_to(ring_pos(i, theta.get_value())))
        theta.add_updater(lambda m, dt: m.increment_value(0.13 * dt))
        self.add(theta)
        self.sfx("puff", gain=0.05, dur=0.5)
        self.play(FadeIn(byline, shift=UP * 0.2), run_time=0.6)
        self.sfx("whoosh", f0=380, f1=900, dur=1.6, gain=0.035, pan=[-0.6, 0.6])  # the ring turning
        self.wait(1.5)

        # The ring leaves, and two phones take its place.
        for c in small:
            c.clear_updaters()
        theta.clear_updaters()
        self.sfx("whoosh", f0=320, f1=2300, dur=0.8, gain=0.12, pan=[0.5, -0.3])
        self.play(
            *[c.animate.move_to(c.get_center() * 2.2).scale(1.6).set_opacity(0) for c in small],
            FadeOut(title, shift=UP * 0.3), run_time=0.7, rate_func=rate_functions.ease_in_cubic,
        )
        self.remove(*small)

        bot = Phone("Chatbot", dot=False)
        bot.shift(LEFT * 3.0 + DOWN * 0.3)
        muse = self.booking_phone()
        muse.shift(RIGHT * 3.0 + DOWN * 0.3)
        muse.chat.remove(muse.ask, muse.done)  # they arrive on their words
        q_bot = bot.bubble(["Book a table for 6,", "Saturday, 8 PM."], me=True)
        reply = bot.bubble(["Here's how:", "1. Find a restaurant", "2. Call or book online", "3. Confirm by email"])
        self.voice(VO["intro"], at=0.2)
        self.sfx("whoosh", f0=500, f1=1800, dur=0.6, gain=0.08)
        self.sfx("knock", at=0.5, pitch=150, gain=0.05, pan=-0.45)
        self.sfx("knock", at=0.55, pitch=160, gain=0.05, pan=0.45)
        self.play(FadeIn(bot, shift=UP * 0.4), FadeIn(muse, shift=UP * 0.4), run_time=0.6)
        self.cue("Ask a plain chatbot", lead=0.1)
        self.sfx("pop", gain=0.075, pan=-0.4)
        self.play(FadeIn(q_bot, shift=UP * 0.15), run_time=0.35)
        # the chatbot is typing its answer: three dots in a grey bubble, where the answer will be
        think = RoundedRectangle(width=0.95, height=0.5, corner_radius=0.2, stroke_width=0, fill_color=P_PANEL,
                                 fill_opacity=1)
        think.move_to(reply.box.get_corner(UL) + np.array([0.475, -0.25, 0]))
        bdots = VGroup(*[Circle(radius=0.055, stroke_width=0, fill_color=P_FAINT, fill_opacity=1) for _ in range(3)])
        bdots.arrange(RIGHT, buff=0.1).move_to(think)

        def thinking(rt):
            self.sfx("scatter", dur=rt, n=max(3, int(rt * 4)), gain=0.012, spread=0.2, lo=2600, hi=3400)
            return [self.bob(bdots, rt)]

        self.sfx("puff", at=0.1, gain=0.035, pan=-0.45)
        self.play(FadeIn(think, scale=0.8), FadeIn(bdots), run_time=0.3)
        self.cue("tells you how", ambient=thinking)
        self.play(FadeOut(VGroup(think, bdots)), run_time=0.15)
        self.sfx("pop", pitch=0.8, gain=0.06, pan=-0.45)
        for k in range(4):  # the chatbot's answer, line by line
            self.sfx("typing", at=0.1 + 0.25 * k, dur=0.22, keys=4, gain=0.03, pan=-0.45)
        self.play(FadeIn(reply.box), LaggedStart(*[FadeIn(l, shift=RIGHT * 0.08) for l in reply.body],
                                                lag_ratio=0.3), run_time=1.1)
        self.cue("Ask Muse", lead=0.1, ambient=lambda rt: [Throb(reply, rt, amp=0.015)])
        self.sfx("pop", gain=0.075, pan=0.4)
        self.play(FadeIn(muse.ask, shift=UP * 0.15), run_time=0.35)
        self.cue("booked")
        self.sfx("pop", pitch=0.85, gain=0.07, pan=0.45)
        self.play(FadeIn(muse.done, shift=UP * 0.15), run_time=0.4)
        self.sfx("confirm", gain=0.07, pan=0.45)
        self.play(Pop(muse.done.mark, muse.done.mark.width), run_time=0.3)
        self.hold(ambient=lambda rt: [Throb(muse.done, rt, amp=0.025)])

        # Match cut to the first view: the chatbot leaves, Muse's phone takes its place.
        self.sfx("whoosh", f0=1800, f1=520, dur=0.6, gain=0.08, pan=[-0.3, -0.9], shape="ebb")
        self.play(FadeOut(bot, q_bot, reply, shift=LEFT * 1.5), run_time=0.55)
        self.sfx("whoosh", f0=600, f1=1500, dur=0.8, gain=0.06, pan=[0.45, -0.65])
        self.sfx("knock", at=0.75, pitch=160, gain=0.05, pan=-0.65)
        self.play(VGroup(muse, muse.ask, muse.done).animate.shift(PHONE_AT - muse.case.get_center()), run_time=0.8)

    def play_outro(self):
        self.over_card(VO["outro"])
        header = serif("Thank you for watching!", fs=50, color=N_INK)
        line = Line(header.get_left() + LEFT * 0.6, header.get_right() + RIGHT * 0.6).set_stroke(MUSE_N, 3)
        line.next_to(header, DOWN, buff=0.4)
        byline = sans(BYLINE, fs=26, color=N_MUTED).next_to(line, DOWN, buff=0.45)
        self.sfx("whoosh", f0=400, f1=1600, dur=1.4, gain=0.05)
        self.sfx("zip", at=0.3, dur=1.0, f0=900, f1=3600, gain=0.03)
        self.sfx("blow", at=1.3, gain=0.16)
        self.play(Write(header), Create(line), run_time=1.4)
        self.sfx("puff", gain=0.05, dur=0.6)
        self.play(FadeIn(byline, shift=UP * 0.25), run_time=0.8)
        self.wait(1.8)
        self.sfx("whoosh", f0=1400, f1=300, dur=1.1, gain=0.04, shape="ebb")
        self.play(FadeOut(VGroup(header, line, byline)), run_time=1.1)
        self.wait(0.4)

    # ==== 1. Its own computer ======================================================== #
    def vm_window(self, at=VM_AT):
        vm = VMWindow()
        vm.shift(at)
        return vm

    def scene_own(self):
        phone = self.booking_phone()
        phone.shift(PHONE_AT - phone.case.get_center())
        self.add(phone)
        title = self.header("Its own computer")

        # o1: you text it like a friend, in its app or in WhatsApp
        nuts = phone.bubble(["Mom can't have nuts.", "Invite everyone?"], me=True)
        onit = phone.bubble(["On it."])
        apps = VGroup(pill("Muse app", MUSE_C, fs=16), pill("WhatsApp", P_MUTED, fs=16)).arrange(RIGHT, buff=0.18)
        apps.next_to(phone.case, DOWN, buff=0.18)
        typing_b = RoundedRectangle(width=0.95, height=0.5, corner_radius=0.2, stroke_width=0, fill_color=MUSE_C,
                                    fill_opacity=1)
        typing_b.move_to(nuts.box.get_corner(UR) + np.array([-0.475, -0.25, 0]))
        tdots = VGroup(*[Circle(radius=0.055, stroke_width=0, fill_color=SHEET, fill_opacity=1) for _ in range(3)])
        tdots.arrange(RIGHT, buff=0.1).move_to(typing_b)
        def composing(rt):  # you are typing: the dots bob, the keys click
            self.sfx("typing", dur=rt, keys=max(3, int(rt * 6)), gain=0.028, pan=-0.6)
            return [self.bob(tdots, rt)]

        self.voice(VO["o1"])
        self.sfx("puff", gain=0.04, dur=0.25, pan=-0.6)
        self.play(FadeIn(typing_b, scale=0.8), FadeIn(tdots), run_time=0.3)
        self.cue("You text it", lead=0.2, ambient=composing)
        self.sfx("whoosh", f0=900, f1=2400, dur=0.3, gain=0.04, pan=-0.6, shape="rush")
        self.sfx("pop", at=0.2, gain=0.075, pan=-0.6)
        self.play(FadeOut(VGroup(typing_b, tdots), run_time=0.15), FadeIn(nuts, shift=UP * 0.15), run_time=0.45)
        self.sfx("pop", pitch=0.8, gain=0.065, pan=-0.75)
        self.play(FadeIn(onit, shift=UP * 0.12), run_time=0.35)
        self.cue("in its app")
        self.sfx("tap", gain=0.07, pan=-0.75)
        self.play(FadeIn(apps[0], shift=UP * 0.1), run_time=0.35)
        self.cue("WhatsApp")
        self.sfx("tap", pitch=0.9, gain=0.07, pan=-0.55)
        self.play(FadeIn(apps[1], shift=UP * 0.1), run_time=0.35)
        self.hold(ambient=lambda rt: throbs(list(apps), rt, amp=0.04))

        # o2: its own private computer
        vm = self.vm_window()
        vm_dot = muse_dot(0.08).move_to(vm.name.get_left() + LEFT * 0.22)
        flyer = muse_dot(0.12).move_to(phone.avatar)
        wire_y = vm.frame.body.get_center()[1] + 0.9
        wire_ = DashedLine(np.array([phone.case.get_right()[0], wire_y, 0]),
                           np.array([vm.frame.body.get_left()[0], wire_y, 0]),
                           dash_length=0.09, dashed_ratio=0.5).set_stroke(P_FAINT, 2)
        files0 = [vm.file_row(0, "guests.csv"), vm.file_row(1, "menu.pdf")]
        self.voice(VO["o2"])
        self.cue("its own computer", lead=0.5)
        self.sfx("riser", dur=0.75, gain=0.12, pan=[-0.6, 0.3])
        self.sfx("whoosh", f0=600, f1=2400, dur=0.7, gain=0.08, pan=[-0.65, 0.25])
        self.play(MoveAlongPath(flyer, ArcBetweenPoints(flyer.get_center(), vm.get_center(), angle=-0.6)),
                  run_time=0.7, rate_func=rate_functions.ease_in_out_cubic)
        shell = VGroup(vm.frame, vm.bar, vm.outline)
        self.sfx("blow", gain=0.24, pan=0.25)
        self.sfx("sub", gain=0.2, pan=0.25)
        self.play(GrowFromPoint(shell, vm.get_center()), flyer.animate.move_to(vm_dot), run_time=0.8,
                  rate_func=rate_functions.ease_out_cubic)
        self.remove(flyer)
        self.add(vm_dot)
        self.sfx("zip", dur=0.5, gain=0.035, pan=[-0.5, -0.35])
        self.play(Create(wire_), run_time=0.5)
        boot = Line(vm.strip.get_corner(DL), vm.strip.get_corner(DR)).set_stroke(MUSE_C, 3)

        def booting(rt):  # the computer starts: a blue line runs across its title bar
            self.sfx("zip", dur=rt, f0=500, f1=2600, gain=0.03, pan=[-0.35, 0.85])
            return [Create(boot, run_time=rt, rate_func=rate_functions.ease_in_out_sine)]

        self.cue("A browser", lead=0.15, ambient=booting)
        self.add(boot)
        self.sfx("knock", pitch=170, gain=0.065, pan=0.25)
        self.sfx("puff", gain=0.03, pan=0.25)
        self.play(FadeIn(vm.browser, shift=DOWN * 0.1), FadeOut(boot), run_time=0.4)
        self.cue("a terminal", lead=0.15)
        self.sfx("knock", pitch=185, gain=0.065, pan=0.05)
        self.play(FadeIn(vm.term, shift=UP * 0.1), run_time=0.4)
        self.cue("files", lead=0.15)
        self.sfx("knock", pitch=200, gain=0.065, pan=0.6)
        self.sfx("tick", at=0.2, f=4400, gain=0.02, pan=0.6)
        self.sfx("tick", at=0.3, f=4800, gain=0.02, pan=0.6)
        self.play(FadeIn(vm.files, shift=UP * 0.1), *[FadeIn(r) for r in files0], run_time=0.4)
        self.hold(ambient=lambda rt: [Throb(vm_dot, rt, amp=0.2)])

        # o3: it opens websites, fills in forms, pays, and writes the tool it lacks
        url = vm.url("bistro-lucia.com/reserve")
        top, bot = vm.page_area
        bx = vm.browser.frame
        head = serif("Bistro Lucia", fs=30).move_to(np.array([bx.get_left()[0] + 0.3, top - 0.2, 0]), aligned_edge=UL)
        sub = sans("Reservations", fs=14, color=P_MUTED).next_to(head, RIGHT, buff=0.3).align_to(head, DOWN)
        inner = bx.width - 0.6
        widths = [0.17, 0.27, 0.22, 0.34]  # Guests, Date, Time, Pay with: shares of the row
        gaps = 0.18 * 3
        f_guests, f_date, f_time, f_card = [field(n, (inner - gaps) * w)
                                            for n, w in zip(("Guests", "Date", "Time", "Pay with"), widths, strict=True)]
        row1 = VGroup(f_guests, f_date, f_time, f_card).arrange(RIGHT, buff=0.18, aligned_edge=DOWN)
        row1.move_to(np.array([bx.get_center()[0], head.get_bottom()[1] - 0.72, 0]))
        reserve = button("Pay $60 deposit", w=2.3)
        reserve.move_to(np.array([bx.get_right()[0] - 0.3 - reserve.width / 2, head.get_center()[1], 0]))
        page = VGroup(head, sub, row1, reserve)
        vals = [f_guests.value("6"), f_date.value("Sat, Jan 2"), f_time.value("8:00 PM")]
        card_v = f_card.value("one-time card", fs=16)  # a single-use card from Link: Muse never sees yours
        done_btn = button("Confirmed", color=OK_C, w=2.3).move_to(reserve)
        self.voice(VO["o3"])
        self.cue("opens websites", lead=0.4)
        self.play(self.typing(url, 0.7, pan=0.3))
        self.sfx("tap", pitch=1.1, gain=0.05, pan=0.3)  # enter
        self.sfx("puff", gain=0.05, pan=0.3)
        self.sfx("paper", at=0.05, gain=0.05, pan=0.3)
        self.play(FadeIn(page, shift=UP * 0.08), run_time=0.4)
        caret = Line(UP * 0.14, DOWN * 0.14).set_stroke(MUSE_C, 2.5).move_to(
            f_guests.box.get_left() + RIGHT * 0.16)
        self.add(caret)

        def waiting_caret(rt):  # a caret blinks in the first field
            self.sfx("tap", pitch=1.4, gain=0.025, pan=-0.05)
            return [self.blink(caret, rt)]

        self.cue("fills in forms", lead=0.2, ambient=waiting_caret)
        self.remove(caret)
        self.play(*[self.typing(v, 0.45, pan=0.2) for v in vals[:1]])
        self.play(*[self.typing(v, 0.45, pan=0.3) for v in vals[1:2]])
        self.play(*[self.typing(v, 0.4, pan=0.4) for v in vals[2:]])
        pay_q, pay_ok, pay_tap = self.approval(phone, "Pay $60 deposit?")
        self.cue("pays", lead=0.25)
        self.play(self.typing(card_v, 0.45, pan=0.2))
        self.sfx("whoosh", f0=700, f1=1900, dur=0.35, gain=0.04, pan=-0.65)
        self.sfx("knock", at=0.28, pitch=200, gain=0.06, pan=-0.65)
        self.play(FadeIn(pay_q, shift=UP * 0.2), run_time=0.35)
        self.cue("say yes", lead=0.3, ambient=lambda rt: [Throb(pay_ok, rt, amp=0.06)])
        self.sfx("tap", gain=0.09, pan=-0.6)
        self.play(Create(pay_tap), run_time=0.2)
        self.sfx("confirm", gain=0.07, pan=-0.6)
        self.sfx("knock", at=0.3, pitch=200, gain=0.06, pan=0.75)
        self.play(FadeOut(pay_tap, scale=1.6), FadeOut(pay_q, shift=DOWN * 0.2), Transform(reserve, done_btn),
                  run_time=0.4)

        lines = [
            ("$ cat > nut_check.py", CODE_MUTED),
            ("def safe(dish):", CODE_BLUE),
            ("    return 'nuts' not in dish.allergens", CODE_INK),  # indented (kit keeps the spaces)
            ("$ python nut_check.py menu.pdf", CODE_MUTED),
            ("12 of 18 dishes are safe", CODE_GREEN),
        ]
        term = [vm.term_line(i, s, c) for i, (s, c) in enumerate(lines)]
        new_file = vm.file_row(2, "nut_check.py", color=MUSE_C)
        self.cue("a tool it needs", lead=0.3, ambient=lambda rt: [Throb(reserve, rt, amp=0.03)])
        for i, t in enumerate(term[:3]):
            self.play(self.typing(t, 0.32 + 0.012 * len(lines[i][0]), pan=-0.1))
        self.cue("writes one", lead=0.4)
        self.play(self.typing(term[3], 0.45, pan=-0.1))
        self.sfx("counting", dur=0.3, steps=8, gain=0.014, pan=-0.1)  # the tool runs
        self.play(FadeIn(term[4], shift=RIGHT * 0.1), run_time=0.3)
        self.sfx("pop", pitch=1.15, gain=0.06, pan=0.6)
        self.play(FadeIn(new_file, shift=RIGHT * 0.15), run_time=0.35)
        self.hold(ambient=lambda rt: [Throb(new_file, rt, amp=0.06)])

        # o4: close the app, and it keeps working; it comes back for a yes
        sky = self.sky(PAPER)
        clock_v = ValueTracker(20 * 60 + 14)  # 8:14 PM, in minutes (the clock's digits are picture)

        def clock_text():
            m = int(clock_v.get_value()) % (24 * 60)
            h, mm = divmod(m, 60)
            s = f"{(h - 1) % 12 + 1}:{mm:02d} {'AM' if h < 12 else 'PM'}"
            return mono(s, fs=16, color=P_MUTED).move_to(vm.clock_anchor, aligned_edge=RIGHT)

        clock = always_redraw(clock_text)
        self.add(clock)
        later = [vm.term_line(4, "$ draft invites --to guests.csv", CODE_MUTED),
                 vm.term_line(5, "5 invites ready, nut-free menu attached", CODE_GREEN)]
        scroll = VGroup(*term[1:])
        inv_file = vm.file_row(3, "invites.txt", color=MUSE_C)
        dark = phone.screen.copy().set_fill("#05070A", 1).set_z_index(5)
        prompt, allow, tap = self.approval(phone, "Send 5 invites?")
        self.voice(VO["o4"])
        self.cue("Close the app", lead=0.3)
        self.sfx("tap", pitch=0.8, gain=0.07, pan=-0.65)  # the phone's screen goes off
        self.sfx("whoosh", f0=3200, f1=170, dur=1.0, gain=0.15)
        self.sfx("blow", at=0.7, gain=0.24, pan=0.25)
        self.sfx("sub", at=0.7, gain=0.18)
        self.play(sky.animate.set_fill(NIGHT), FadeIn(dark), title.animate.set_color(N_INK),
                  FadeOut(apps), wire_.animate.set_stroke(N_FAINT), run_time=1.0)
        self.cue("keeps working", lead=0.2)
        run = max(2.6, self.span("comes back", lead=0.6))
        self.sfx("counting", dur=run, steps=int(run * 10), gain=0.018, pan=0.7)
        self.sfx("typing", dur=0.27 * run, keys=12, gain=0.045, pan=-0.1)
        self.sfx("tick", at=0.33 * run, f=4600, gain=0.05, pan=-0.1)
        self.sfx("pop", at=0.5 * run, gain=0.06, pan=0.6)
        self.play(clock_v.animate.set_value(20 * 60 + 14 + 3 * 60 + 38), Succession(
            AnimationGroup(scroll.animate(run_time=0.08 * run).shift(UP * TERM_STEP),
                           FadeOut(term[0], shift=UP * TERM_STEP, run_time=0.08 * run)),
            AddTextLetterByLetter(later[0], run_time=0.2 * run, rate_func=linear), Wait(0.05 * run),
            FadeIn(later[1], shift=RIGHT * 0.1, run_time=0.12 * run),
            FadeIn(inv_file, shift=RIGHT * 0.15, run_time=0.12 * run), Wait(0.43 * run),
        ), run_time=run, rate_func=linear)
        self.cue("needs your yes", lead=0.35)
        self.sfx("whoosh", f0=170, f1=2600, dur=0.8, gain=0.11)
        self.sfx("puff", at=0.4, gain=0.05)
        self.play(sky.animate.set_fill(PAPER), FadeOut(dark), title.animate.set_color(P_INK),
                  FadeIn(apps), wire_.animate.set_stroke(P_FAINT), run_time=0.8)
        self.sfx("whoosh", f0=700, f1=1900, dur=0.4, gain=0.04, pan=-0.65)
        self.sfx("knock", at=0.32, pitch=200, gain=0.06, pan=-0.65)
        self.play(FadeIn(prompt, shift=UP * 0.2), run_time=0.4)
        self.sfx("tap", gain=0.09, pan=-0.6)
        self.play(Create(tap), run_time=0.25)
        self.sfx("confirm", gain=0.07, pan=-0.6)
        tick = make_tick(SHEET, sw=4, scale=0.3).move_to(allow).set_z_index(8)
        self.play(FadeOut(allow.label), FadeIn(tick, scale=0.6), FadeOut(tap, scale=1.6), run_time=0.35)
        self.settle(ambient=lambda rt: [Throb(VGroup(allow.box, tick), rt, amp=0.05)])

        # Out: the phone and the panes go; the bare computer stays for the next view.
        self.sfx("whoosh", f0=1500, f1=480, dur=0.7, gain=0.06, shape="ebb")
        clock.clear_updaters()
        keep = {vm.frame, vm.bar, vm.outline, vm_dot, sky}
        gone = [m for m in self.mobjects if m not in keep]
        self.play(*[FadeOut(m) for m in gone], run_time=0.7)

    # ==== 2. Who holds the keys? ===================================================== #
    def scene_keys(self):
        vm = self.vm_window()
        vm_dot = muse_dot(0.08).move_to(vm.name.get_left() + LEFT * 0.22)
        shell = VGroup(vm.frame, vm.bar, vm.outline)
        self.add(shell, vm_dot)
        title = self.header("Who holds the keys?")
        shift = VM2_AT - VM_AT
        self.sfx("whoosh", f0=700, f1=1600, dur=0.7, gain=0.06, pan=[0.3, -0.3])
        self.sfx("knock", at=0.65, pitch=140, gain=0.04, pan=-0.3)
        self.play(shell.animate.shift(shift), vm_dot.animate.shift(shift), run_time=0.7)

        body = vm.frame.body
        top = body.get_top()[1] - 0.46 - 0.24
        bot = body.get_bottom()[1] + 0.24
        L, R = body.get_left()[0], body.get_right()[0]
        wall_x = L + 4.6
        cell_m = RoundedRectangle(width=wall_x - L - 0.5, height=top - bot, corner_radius=0.14, stroke_color=MUSE_C,
                                  stroke_width=1.6, fill_color=tint(MUSE_C, 0.06), fill_opacity=1)
        cell_m.move_to(np.array([(L + 0.25 + wall_x - 0.25) / 2, (top + bot) / 2, 0]))
        cell_s = RoundedRectangle(width=R - wall_x - 0.5, height=top - bot, corner_radius=0.14, stroke_color=GUARD_C,
                                  stroke_width=1.6, fill_color=tint(GUARD_C, 0.07), fill_opacity=1)
        cell_s.move_to(np.array([(wall_x + 0.25 + R - 0.25) / 2, (top + bot) / 2, 0]))
        name_m = sans("Muse", fs=19, color=MUSE_C, weight="BOLD").move_to(cell_m.get_corner(UL) + np.array([0.55, -0.3, 0]))
        name_s = sans("Sentinel", fs=19, color=GUARD_C, weight="BOLD").move_to(cell_s.get_corner(UL) + np.array([0.75, -0.3, 0]))
        muse = muse_dot(0.2).move_to(cell_m.get_center() + UP * 0.25).set_z_index(3)
        # its computer in miniature, under it: the browser, the terminal, the files
        mini_b = RoundedRectangle(width=2.1, height=0.62, corner_radius=0.06, stroke_color=P_RULE, stroke_width=1.2,
                                  fill_color=SHEET, fill_opacity=1)
        mini_t = RoundedRectangle(width=1.25, height=0.5, corner_radius=0.06, stroke_width=0, fill_color=CODE_BG_C,
                                  fill_opacity=1)
        mini_f = RoundedRectangle(width=0.75, height=0.5, corner_radius=0.06, stroke_color=P_RULE, stroke_width=1.2,
                                  fill_color=SHEET, fill_opacity=1)
        mini = VGroup(mini_b, VGroup(mini_t, mini_f).arrange(RIGHT, buff=0.1)).arrange(DOWN, buff=0.1)
        for k, ww in enumerate((1.2, 0.8)):
            mini_b.add(Line(LEFT * ww / 2, RIGHT * ww / 2).set_stroke(P_RULE, 3).move_to(
                mini_b.get_left() + RIGHT * (0.2 + ww / 2) + UP * (0.1 - 0.2 * k)))
        for k in range(3):
            mini_t.add(Line(LEFT * 0.4, RIGHT * (0.4 - 0.15 * k)).set_stroke(CODE_GREEN if k == 2 else CODE_MUTED, 2).move_to(
                mini_t.get_left() + RIGHT * (0.15 + 0.4 - 0.075 * k) + UP * (0.12 - 0.12 * k)))
        mini.move_to(cell_m.get_center() + DOWN * 1.35)
        guard = VGroup(
            Circle(radius=0.27, stroke_width=0, fill_color=SHEET, fill_opacity=1),
            RegularPolygon(6, radius=0.22, stroke_width=0, fill_color=GUARD_C, fill_opacity=1).rotate(PI / 6),
        ).scale(1.3).move_to(cell_s.get_center() + UP * 0.6)
        slot_y = muse.get_center()[1]
        gap = 0.32
        wall = VGroup(
            Line(np.array([wall_x, top, 0]), np.array([wall_x, slot_y + gap / 2, 0])),
            Line(np.array([wall_x, slot_y - gap / 2, 0]), np.array([wall_x, bot, 0])),
        ).set_stroke(P_INK, 7)
        door_y = slot_y
        door = VGroup(  # the one way out of the computer: a gap in its edge, guarded
            Line(np.array([R, door_y + 0.36, 0]), np.array([R, door_y - 0.36, 0])).set_stroke(SHEET, 8),
            Line(np.array([R, door_y + 0.36, 0]), np.array([R, door_y + 0.2, 0])).set_stroke(GUARD_C, 6),
            Line(np.array([R, door_y - 0.2, 0]), np.array([R, door_y - 0.36, 0])).set_stroke(GUARD_C, 6),
        ).set_z_index(2)
        vault = RoundedRectangle(width=2.3, height=1.3, corner_radius=0.1, stroke_color=GUARD_C, stroke_width=1.6,
                                 fill_color=SHEET, fill_opacity=1).move_to(cell_s.get_center() + DOWN * 1.2)
        vault_name = sans("vault", fs=16, color=GUARD_C).next_to(vault, UP, buff=0.08).align_to(vault, LEFT)

        # the sites outside
        site_x = 5.15
        names = ["mail", "calendar", "free-gift.biz"]
        sites = VGroup()
        for i, n in enumerate(names):
            sh = sheet(2.55, 0.72, radius=0.14)
            lab = mono(n, fs=17, color=NO_C if i == 2 else P_INK).move_to(sh)
            sites.add(VGroup(sh, lab).move_to(np.array([site_x, door_y + 1.35 - 1.35 * i, 0])))
        net = sans("internet", fs=14, color=P_FAINT).next_to(sites, UP, buff=0.25)

        # k1: your accounts, and a guard for them
        keys = VGroup(*[key_glyph(True) for _ in range(3)]).arrange(DOWN, buff=0.3)
        key_tags = VGroup(*[sans(s, fs=17, color=P_MUTED) for s in ("mail", "calendar", "Instagram")])
        for k, t in zip(keys, key_tags, strict=True):
            t.next_to(k, RIGHT, buff=0.14)
        keyset = VGroup(*[VGroup(k, t) for k, t in zip(keys, key_tags, strict=True)])
        keyset.move_to(np.array([site_x, -2.9, 0])).set_z_index(3)
        self.voice(VO["k1"])
        self.sfx("puff", gain=0.045, pan=-0.5)
        self.sfx("knock", at=0.35, pitch=170, gain=0.055, pan=-0.5)
        self.play(FadeIn(cell_m), FadeIn(name_m), FadeIn(mini, shift=UP * 0.1), ReplacementTransform(vm_dot, muse),
                  run_time=0.6)
        for i in range(3):  # the three sites land, one after the other
            self.sfx("knock", at=0.1 + 0.12 * i, pitch=190 - 12 * i, gain=0.04, pan=0.72)
        self.play(FadeIn(sites, shift=LEFT * 0.2), FadeIn(net), FadeIn(door), run_time=0.5)
        self.cue("your accounts", lead=0.3)
        self.sfx("jingle", n=5, dur=0.35, gain=0.06, pan=0.72)
        waiting = np.array([site_x, -2.95, 0])  # outside the computer, below the sites
        keyset.move_to(waiting + DOWN * 0.6)
        keyset.set_opacity(0)
        self.play(keyset.animate.set_opacity(1).move_to(waiting), run_time=0.6, rate_func=rate_functions.ease_out_cubic)
        self.cue("sounds risky", lead=0.2)
        self.sfx("jingle", n=7, dur=0.5, gain=0.06, pan=0.72)
        self.sfx("crack", gain=0.08, pan=-0.45)
        self.play(Wiggle(keyset, scale_value=1.06, rotation_angle=0.04 * TAU), cell_m.animate.set_stroke(NO_C),
                  run_time=0.6)
        self.cue("has a guard", lead=0.35)
        self.sfx("blow", gain=0.2, pan=0.1)
        self.sfx("sub", gain=0.14, pan=0.1)
        self.play(FadeIn(cell_s), FadeIn(guard, scale=0.6), cell_m.animate.set_stroke(MUSE_C), run_time=0.5)
        self.sfx("whoosh", f0=1800, f1=700, dur=0.8, gain=0.06, pan=[0.72, 0.1])
        self.sfx("jingle", at=0.7, n=6, dur=0.25, gain=0.055, pan=0.1)
        self.sfx("knock", at=0.78, pitch=150, gain=0.06, pan=0.1)
        self.play(FadeIn(vault), FadeIn(vault_name), keyset.animate.scale(0.78).move_to(vault.get_center() + RIGHT * 0.05),
                  run_time=0.8)
        self.hold(ambient=lambda rt: [Throb(guard, rt, amp=0.08)])

        # k2: a second agent, walled off; nothing leaves without its yes
        def packet(color=MUSE_C):
            return envelope(color).move_to(muse.get_center()).set_z_index(4)

        bad = packet(NO_C)
        good = packet(OK_C)
        stop = make_cross(NO_C, sw=7, scale=0.4).move_to(guard.get_center() + RIGHT * 0.55).set_z_index(5)
        ok = make_tick(OK_C, sw=7, scale=0.4).move_to(guard.get_center() + RIGHT * 0.55).set_z_index(5)
        guard.set_z_index(3)
        to_slot = np.array([wall_x, slot_y, 0])
        at_guard = guard.get_center() + DOWN * 0.55
        at_door = np.array([R - 0.35, door_y, 0])
        self.voice(VO["k2"])
        self.cue("Sentinel", lead=0.2)
        self.sfx("zip", dur=0.5, f0=1200, f1=3400, gain=0.03, pan=-0.05)
        self.play(Write(name_s), run_time=0.5)
        self.cue("walled off", lead=0.25)
        self.sfx("zip", dur=0.45, f0=300, f1=1200, gain=0.06, pan=-0.2)
        self.sfx("knock", at=0.4, pitch=110, gain=0.08, pan=-0.2)
        self.play(Create(wall), run_time=0.5)
        self.cue("nothing leaves", lead=0.4, ambient=lambda rt: [Throb(guard, rt, amp=0.06)])
        self.sfx("pop", pitch=0.9, gain=0.05, pan=-0.5)
        self.sfx("whoosh", at=0.1, f0=900, f1=2600, dur=0.5, gain=0.06, pan=[-0.5, 0.1], shape="rush")
        self.play(FadeIn(bad, scale=0.5), run_time=0.15)
        self.play(bad.animate.move_to(to_slot), run_time=0.25, rate_func=rate_functions.ease_in_quad)
        self.play(bad.animate.move_to(at_guard), run_time=0.22)
        aim = DashedLine(at_guard + RIGHT * 0.35, sites[2].get_left() + LEFT * 0.12, dash_length=0.08,
                         dashed_ratio=0.5).set_stroke(NO_C, 2).set_z_index(2)
        self.sfx("crack", gain=0.17, pan=0.15)
        self.sfx("zip", dur=0.3, f0=1600, f1=3200, gain=0.025, pan=[0.2, 0.7])
        self.play(FadeIn(stop, scale=1.6), Create(aim), Indicate(guard, color=deep(GUARD_C), scale_factor=1.15),
                  run_time=0.3)
        self.play(bad.animate.set_opacity(0.25), run_time=0.15)
        you = VGroup(sheet(1.55, 0.62, radius=0.12), button("Allow", color=OK_C, w=1.05, h=0.36, fs=15))
        you[1].move_to(you[0])
        you.move_to(guard.get_center() + UP * 1.05).set_z_index(6)
        you_tap = Circle(radius=0.16, stroke_color=OK_C, stroke_width=3).move_to(you[1]).set_z_index(7)
        self.cue("or asks you", lead=1.1)
        self.sfx("pop", gain=0.05, pan=-0.5)
        self.sfx("whoosh", at=0.15, f0=900, f1=2400, dur=0.5, gain=0.055, pan=[-0.5, 0.1], shape="rush")
        self.play(FadeIn(good, scale=0.5), FadeOut(bad), FadeOut(stop), FadeOut(aim), run_time=0.2)
        self.play(good.animate.move_to(to_slot), run_time=0.3, rate_func=rate_functions.ease_in_quad)
        self.play(good.animate.move_to(at_guard), run_time=0.25)
        self.sfx("whoosh", f0=700, f1=1900, dur=0.3, gain=0.035, pan=0.1)
        self.sfx("knock", at=0.25, pitch=200, gain=0.055, pan=0.1)
        self.play(FadeIn(you, shift=DOWN * 0.15), run_time=0.3)
        self.sfx("tap", gain=0.09, pan=0.1)
        self.play(Create(you_tap), run_time=0.2)
        self.sfx("confirm", gain=0.065, pan=0.15)
        self.play(FadeIn(ok, scale=0.6), FadeOut(you_tap, scale=1.6), FadeOut(you), run_time=0.3)
        self.sfx("whoosh", f0=900, f1=2800, dur=0.7, gain=0.065, pan=[0.15, 0.75], shape="rush")
        self.play(good.animate.move_to(at_door), run_time=0.25)
        self.play(good.animate.move_to(sites[0].get_left() + LEFT * 0.1).scale(0.8), run_time=0.45)
        self.sfx("knock", pitch=190, gain=0.055, pan=0.72)
        self.sfx("tick", at=0.12, f=5200, gain=0.025, pan=0.72)
        self.play(FadeOut(good, scale=0.5), self.ping(sites[0]), FadeOut(ok), run_time=0.6)
        if SILENT:  # no line to finish: a breath, then on
            self.wait(0.6)
        else:
            self.hold(ambient=lambda rt: [Throb(guard, rt, amp=0.06)])

        # k3: a stand-in key rides out; the real one goes on at the door
        stand = key_glyph(False, color=MUSE_C).next_to(muse, RIGHT, buff=0.2).set_z_index(5)
        real = keys[0]  # the mail key
        rider = VGroup(envelope(MUSE_C)).set_z_index(4)
        self.voice(VO["k3"])
        self.cue("never sees your passwords", lead=0.3)
        lock_ring = SurroundingRectangle(vault, color=GUARD_C, buff=0.08, corner_radius=0.12, stroke_width=3)
        self.sfx("zip", dur=0.5, f0=900, f1=2600, gain=0.04, pan=0.1)
        self.sfx("knock", at=0.45, pitch=150, gain=0.05, pan=0.1)  # the vault shuts
        self.play(Create(lock_ring), run_time=0.5)
        self.cue("stand-in key", lead=0.25, ambient=lambda rt: [Throb(lock_ring, rt, amp=0.02)])
        self.sfx("pop", pitch=1.1, gain=0.06, pan=-0.4)
        self.sfx("jingle", at=0.05, n=2, dur=0.08, gain=0.04, pan=-0.4)
        self.play(FadeIn(stand, scale=0.6), FadeOut(lock_ring), run_time=0.4)
        rider.move_to(muse.get_center() + RIGHT * 0.45)
        self.sfx("pop", pitch=0.9, gain=0.045, pan=-0.38)
        self.play(stand.animate.scale(0.8).next_to(rider, UP, buff=0.04), FadeIn(rider), run_time=0.4)
        ride = VGroup(rider, stand)
        self.cue("Sentinel swaps", lead=0.8)
        self.sfx("whoosh", f0=800, f1=2000, dur=0.6, gain=0.06, pan=[-0.4, 0.1], shape="rush")
        self.play(ride.animate.move_to(to_slot + UP * 0.12), run_time=0.3)
        self.play(ride.animate.move_to(at_guard + UP * 0.12), run_time=0.3)
        self.sfx("confirm", gain=0.05, pan=0.15)
        self.play(FadeIn(ok, scale=0.6), run_time=0.2)
        self.sfx("whoosh", f0=900, f1=1800, dur=0.35, gain=0.04, pan=[0.15, 0.4])
        self.play(ride.animate.move_to(at_door + UP * 0.12), FadeOut(ok), run_time=0.35)
        self.cue("on the way out", lead=0.15)
        self.sfx("jingle", n=4, dur=0.2, gain=0.065, pan=0.4)  # the real key goes on
        self.sfx("knock", at=0.4, pitch=200, gain=0.06, pan=0.4)
        real_copy = real.copy().set_z_index(5)
        self.play(real_copy.animate.scale(1 / 0.78 * 0.8).move_to(stand), FadeOut(stand, scale=0.6), run_time=0.45)
        ride2 = VGroup(rider, real_copy)
        self.sfx("whoosh", f0=1000, f1=2800, dur=0.55, gain=0.065, pan=[0.4, 0.75], shape="rush")
        self.play(ride2.animate.move_to(sites[1].get_left() + LEFT * 0.25), run_time=0.5)
        self.sfx("confirm", gain=0.06, pan=0.75)
        self.play(FadeOut(ride2, scale=0.5), self.ping(sites[0]), run_time=0.6)
        self.hold(ambient=lambda rt: [Throb(muse, rt, amp=0.1)])

        # k4: one catch: Meta can still get in, and your chats train its models by default
        meta = sheet(2.9, 0.66, radius=0.14)
        meta_name = sans("Meta", fs=19, color=P_INK, weight="BOLD")
        meta_tr = sans("training", fs=15, color=P_MUTED)
        track = RoundedRectangle(width=0.58, height=0.3, corner_radius=0.15, stroke_width=0, fill_color=P_FAINT,
                                 fill_opacity=1)
        knob = Circle(radius=0.11, stroke_width=0, fill_color=SHEET, fill_opacity=1).move_to(track.get_left() + RIGHT * 0.15)
        toggle = VGroup(track, knob)
        VGroup(meta_name, meta_tr, toggle).arrange(RIGHT, buff=0.2).move_to(meta)
        meta_g = VGroup(meta, meta_name, meta_tr, toggle).move_to(np.array([site_x, bot + 0.05, 0]))
        backdoor = DashedLine(meta.body.get_left(), np.array([R, meta.body.get_left()[1], 0]), dash_length=0.08,
                              dashed_ratio=0.5).set_stroke(P_MUTED, 2.2).set_z_index(2)
        flow = [Dot(radius=0.04, color=P_MUTED).set_z_index(3) for _ in range(4)]
        self.voice(VO["k4"])
        self.cue("Meta can", lead=0.3)
        self.sfx("whoosh", f0=600, f1=1600, dur=0.4, gain=0.04, pan=0.72)
        self.sfx("knock", at=0.3, pitch=150, gain=0.065, pan=0.72)
        self.play(FadeIn(VGroup(meta, meta_name), shift=UP * 0.15), run_time=0.4)
        self.cue("get into", lead=0.3)
        self.sfx("zip", dur=0.6, f0=2400, f1=700, gain=0.045, pan=[0.6, 0.4])  # a way in, drawn towards the computer
        self.play(Create(backdoor), run_time=0.6)
        self.cue("by default", lead=0.3, ambient=lambda rt: [Throb(backdoor, rt, amp=0.02)])
        self.sfx("puff", gain=0.035, pan=0.72)
        self.play(FadeIn(meta_tr), FadeIn(toggle), run_time=0.3)
        self.sfx("switch", gain=0.09, pan=0.82)
        self.play(knob.animate.move_to(track.get_right() + LEFT * 0.15), track.animate.set_fill(MUSE_C), run_time=0.3)

        def to_meta(rt):  # chats flowing out to Meta: a soft tick as each one arrives
            line = Line(backdoor.get_end(), backdoor.get_start())
            arrivals = int(rt * 2.2) * 4
            for k in range(arrivals):
                self.sfx("tick", at=round((k + 1) / (2.2 * 4) - 0.02, 3), f=3600 + 200 * (k % 3), gain=0.016, pan=0.6)
            return [MoveAlongPath(d, line, run_time=rt, rate_func=lambda t, k=k: ((t * 2.2) + k / 4) % 1)
                    for k, d in enumerate(flow)]

        self.add(*flow)
        self.settle(ambient=to_meta)
        self.remove(*flow)

        # Out: everything goes but Muse, and the lights go down for the scorecard.
        sky = self.sky(PAPER)
        self.sfx("whoosh", f0=3000, f1=200, dur=1.0, gain=0.13)
        self.sfx("blow", at=0.8, gain=0.22)
        self.sfx("sub", at=0.85, gain=0.2)
        rest = [m for m in self.mobjects if m not in (muse, sky)]
        self.play(*[FadeOut(m) for m in rest], sky.animate.set_fill(NIGHT),
                  muse.animate.move_to(ORIGIN), run_time=1.0)
        self.play(muse[0].animate.set_fill(NIGHT), muse[1].animate.set_fill(MUSE_N), run_time=0.3)

    # ==== 3. How good is it? ========================================================= #
    def scene_good(self):
        muse = muse_dot(0.2, color=MUSE_N, rim=NIGHT)
        self.add(muse)
        title = self.header("How good is it?", N_INK)
        x0, unit, bh, pitch, y_top = -1.9, 0.16, 0.58, 1.12, 1.45
        order = ["Muse Spark 1.2", "Muse Spark 1.3", "Claude Opus 5", "GPT-5.6 Sol"]
        ys = {n: y_top - pitch * i for i, n in enumerate(order)}
        colour = {"Muse Spark 1.2": mix(MUSE_N, NIGHT, 0.45), "Muse Spark 1.3": MUSE_N,
                  "GPT-5.6 Sol": OTHER_N, "Claude Opus 5": OTHER_N}

        def label(n):
            return sans(n, fs=27, color=N_INK if "Muse" in n else N_MUTED,
                        weight="BOLD" if n == "Muse Spark 1.3" else "NORMAL").move_to(
                np.array([x0 - 0.3, ys[n], 0]), aligned_edge=RIGHT)

        def bar(n, v):
            w = max(1e-3, v * unit)
            r = RoundedRectangle(width=w, height=bh, corner_radius=min(0.08, w / 2), stroke_width=0,
                                 fill_color=colour[n], fill_opacity=1)
            return r.move_to(np.array([x0 + w / 2, ys[n], 0]))

        y_axis0, y_axis1 = y_top + 0.62, ys["GPT-5.6 Sol"] - 0.55
        bench = VGroup(sans("OSWorld 2.0", fs=24, color=N_MUTED, weight="BOLD"),
                       sans("tasks fully finished (%)", fs=20, color=N_MUTED),
                       sans("Sep 2026", fs=20, color=N_MUTED)).arrange(RIGHT, buff=0.3)  # the date of Meta's scorecard
        bench.move_to(np.array([x0, y_axis0 + 0.4, 0]), aligned_edge=LEFT)
        axis = Line(np.array([x0, y_axis0, 0]), np.array([x0, y_axis1, 0])).set_stroke(N_FAINT, 2)
        ticks = VGroup()
        for v in (10, 20, 30, 40):
            x = x0 + v * unit
            ticks.add(DashedLine(np.array([x, y_axis0, 0]), np.array([x, y_axis1, 0]),
                                 dash_length=0.05, dashed_ratio=0.4).set_stroke(N_FAINT, 1.2))
            ticks.add(mono(str(v), fs=16, color=N_MUTED).move_to(np.array([x, y_axis1 - 0.25, 0])))

        val = {n: ValueTracker(0.0) for n in order}
        bars = {n: always_redraw(lambda n=n: bar(n, val[n].get_value())) for n in order}
        numc = {n: N_INK if "Muse" in n else N_MUTED for n in order}
        nums = {n: always_redraw(lambda n=n: serif(f"{val[n].get_value():.1f}", fs=38,
                                                     color=numc[n]).next_to(
            bars[n], RIGHT, buff=0.22)) for n in order}
        labels = {n: label(n) for n in order}

        # g1: Muse Spark 1.3; OSWorld; forty eight, then sixty seven
        self.voice(VO["g1"])
        self.cue("Muse Spark", lead=0.2, ambient=lambda rt: [Throb(muse, rt, amp=0.3)])
        self.sfx("whoosh", f0=600, f1=1500, dur=0.6, gain=0.06, pan=[0.0, -0.3])
        self.sfx("knock", at=0.5, pitch=170, gain=0.04, pan=-0.3)
        self.play(muse.animate.scale(0.5).move_to(np.array([x0, ys["Muse Spark 1.3"], 0])),
                  FadeIn(labels["Muse Spark 1.3"], shift=RIGHT * 0.2), run_time=0.6)
        # OSWorld: a small desktop where a pointer goes from one app to the next
        desk = RoundedRectangle(width=1.3, height=0.86, corner_radius=0.08, stroke_color=N_MUTED, stroke_width=2,
                                fill_color=NIGHT, fill_opacity=1)
        apps_ = VGroup(*[RoundedRectangle(width=0.26, height=0.26, corner_radius=0.05, stroke_width=0,
                                          fill_color=c, fill_opacity=1) for c in (MUSE_N, OTHER_N, OTHER_N)])
        apps_.arrange(RIGHT, buff=0.12)
        desk_g = VGroup(desk, apps_.move_to(desk))
        desk_g.next_to(bench, RIGHT, buff=0.35)
        pointer = Polygon([0, 0, 0], [0, -0.26, 0], [0.07, -0.19, 0], [0.17, -0.19, 0], stroke_color=NIGHT,
                          stroke_width=1.5, fill_color=N_INK, fill_opacity=1).scale(0.9)
        pointer.move_to(apps_[0].get_center() + np.array([0.08, -0.12, 0]), aligned_edge=UL)

        def tour(rt):  # the pointer goes from app to app, a click at each
            stops = [apps_[i].get_center() + np.array([0.05, -0.08, 0]) for i in (1, 2, 0, 1)]
            path = VMobject().set_points_smoothly([pointer.get_corner(UL), *stops])
            for k in range(1, 5):
                self.sfx("tap", at=round(rt * k / 4 - 0.03, 3), pitch=1.3, gain=0.03, pan=0.75)
            return [MoveAlongPath(pointer, path, run_time=rt, rate_func=linear)]

        self.cue("On OSWorld", lead=0.25, ambient=lambda rt: [Throb(muse, rt, amp=0.4)])
        self.sfx("zip", dur=0.6, f0=2200, f1=500, gain=0.035, pan=-0.25)  # the axis, drawn down
        self.sfx("knock", pitch=150, gain=0.055)
        for k, v in enumerate((10, 20, 30, 40)):
            self.sfx("tick", at=0.15 + 0.07 * k, f=3000 + 300 * k, gain=0.014, pan=round((x0 + v * unit) / 7.1, 2))
        self.play(FadeIn(bench), Create(axis), FadeIn(ticks), FadeIn(labels["Muse Spark 1.2"]), FadeIn(desk_g),
                  FadeIn(pointer), run_time=0.6)
        # "fully finished": both bars reach the old score together; "nearly doubled": 1.3 goes on
        self.cue("fully finished", lead=0.5, ambient=tour)
        self.remove(muse)
        self.add(bars["Muse Spark 1.2"], nums["Muse Spark 1.2"], bars["Muse Spark 1.3"], nums["Muse Spark 1.3"])
        self.sfx("whoosh", f0=420, f1=2000, dur=0.7, gain=0.06, pan=[-0.4, 0.2])
        self.sfx("counting", dur=0.7, steps=20, gain=0.014, pan=0.2)
        self.play(val["Muse Spark 1.2"].animate.set_value(OSWORLD["Muse Spark 1.2"]),
                  val["Muse Spark 1.3"].animate.set_value(OSWORLD["Muse Spark 1.2"]), run_time=0.7,
                  rate_func=rate_functions.ease_out_cubic)
        self.sfx("knock", pitch=160, gain=0.06, pan=0.2)
        self.cue("nearly doubled", lead=0.35, ambient=tour)
        self.sfx("whoosh", f0=420, f1=2600, dur=1.1, gain=0.08, pan=[-0.2, 0.4])
        self.sfx("counting", dur=1.1, steps=30, gain=0.016, pan=0.4)
        self.play(val["Muse Spark 1.3"].animate.set_value(OSWORLD["Muse Spark 1.3"]), run_time=1.1,
                  rate_func=rate_functions.ease_out_cubic)
        self.sfx("blow", gain=0.16, pan=0.3)
        self.sfx("sub", gain=0.12, pan=0.3)
        x_a = x0 + OSWORLD["Muse Spark 1.2"] * unit
        x_b = x0 + OSWORLD["Muse Spark 1.3"] * unit
        yj = (ys["Muse Spark 1.2"] + ys["Muse Spark 1.3"]) / 2
        jump = VGroup(
            DashedLine(np.array([x_a, ys["Muse Spark 1.2"] - bh / 2, 0]), np.array([x_a, ys["Muse Spark 1.3"] + bh / 2, 0]),
                       dash_length=0.05).set_stroke(MUSE_N, 2),
        )
        jump_t = pill(f"×{JUMP:.1f}", MUSE_N, fs=21)
        jump_t.move_to(np.array([(x_a + x_b) / 2 + 0.6, yj + 0.02, 0]))
        jump_t[0].set_fill(NIGHT, 1)
        self.cue("from eighteen", lead=0.3, ambient=tour)
        self.sfx("zip", dur=0.3, f0=1800, f1=3600, gain=0.025, pan=0.05)
        self.sfx("pop", at=0.2, pitch=1.2, gain=0.06, pan=0.2)
        self.play(Create(jump), FadeIn(jump_t, scale=0.8), run_time=0.45)
        self.hold(ambient=lambda rt: [Throb(jump_t, rt, amp=0.06)])

        # g2: Meta's own scorecard (its OSWorld row, as Meta published it), then the two others
        card_img = ImageMobject(str(HERE / "assets" / "scorecard_osworld.png")).set_width(8.6)
        card_img.move_to(np.array([0.6, (ys["GPT-5.6 Sol"] + ys["Claude Opus 5"]) / 2 - 0.1, 0]))
        frame_ = SurroundingRectangle(card_img, buff=0.0, corner_radius=0.06, stroke_color=N_FAINT, stroke_width=2)
        self.voice(VO["g2"])
        self.sfx("paper", gain=0.06, pan=0.1)
        self.sfx("puff", gain=0.04, pan=0.1)
        self.play(FadeOut(desk_g), FadeOut(pointer), FadeIn(card_img, shift=UP * 0.2), FadeIn(frame_, shift=UP * 0.2),
                  run_time=0.5)
        self.cue("neck and neck", lead=0.3, ambient=lambda rt: [Throb(jump_t, rt, amp=0.06)])
        self.sfx("whoosh", f0=1600, f1=600, dur=0.3, gain=0.035, pan=0.1, shape="ebb")
        self.play(FadeOut(card_img, shift=DOWN * 0.2), FadeOut(frame_, shift=DOWN * 0.2), FadeOut(jump), FadeOut(jump_t),
                  FadeIn(labels["Claude Opus 5"]), run_time=0.3)
        self.add(bars["Claude Opus 5"], nums["Claude Opus 5"])
        self.sfx("whoosh", f0=420, f1=1800, dur=0.8, gain=0.045, pan=[-0.3, 0.3])
        self.sfx("counting", dur=0.8, steps=20, gain=0.012, pan=0.3)
        self.play(val["Claude Opus 5"].animate.set_value(OSWORLD["Claude Opus 5"]), run_time=0.8,
                  rate_func=rate_functions.ease_out_cubic)
        self.sfx("knock", pitch=170, gain=0.05, pan=0.3)
        self.cue("GPT five", lead=0.3)
        self.sfx("puff", gain=0.03, pan=-0.45)
        self.play(FadeIn(labels["GPT-5.6 Sol"]), run_time=0.3)
        self.add(bars["GPT-5.6 Sol"], nums["GPT-5.6 Sol"])
        self.sfx("whoosh", f0=420, f1=1700, dur=0.8, gain=0.045, pan=[-0.3, 0.25])
        self.sfx("counting", dur=0.8, steps=20, gain=0.012, pan=0.3)
        self.play(val["GPT-5.6 Sol"].animate.set_value(OSWORLD["GPT-5.6 Sol"]), run_time=0.8,
                  rate_func=rate_functions.ease_out_cubic)
        self.sfx("knock", pitch=165, gain=0.05, pan=0.3)
        # the rows sort by score: Muse Spark 1.3 lands between the two
        ranked = sorted(order, key=lambda n: -OSWORLD[n])
        target = {n: y_top - pitch * i for i, n in enumerate(ranked)}
        start = dict(ys)
        mover = ValueTracker(0.0)
        for n in order:
            labels[n].add_updater(lambda m, n=n: m.set_y(start[n] + (target[n] - start[n]) * mover.get_value()))
        self.sfx("whoosh", f0=700, f1=1900, dur=0.8, gain=0.07)

        def follow(_m):
            for n in order:
                ys[n] = start[n] + (target[n] - start[n]) * mover.get_value()

        hook = Mobject().add_updater(follow)
        self.add(hook)
        self.play(mover.animate.set_value(1.0), run_time=0.8, rate_func=rate_functions.ease_in_out_cubic)
        self.sfx("knock", pitch=150, gain=0.06)
        follow(None)
        ring = SurroundingRectangle(VGroup(labels["Muse Spark 1.3"], bars["Muse Spark 1.3"], nums["Muse Spark 1.3"]),
                                    color=MUSE_N, buff=0.14, corner_radius=0.1, stroke_width=2.5)
        self.sfx("zip", dur=0.5, f0=1200, f1=3800, gain=0.035, pan=0.0)
        self.sfx("confirm", at=0.45, gain=0.045, pan=0.0)
        self.play(Create(ring), run_time=0.5)
        if not SILENT:  # "Both have newer versions now": the two rivals step back (said, so shown)
            self.cue("newer versions", lead=0.3, ambient=lambda rt: [Throb(ring, rt, amp=0.015)])
            rivals = [labels["Claude Opus 5"], labels["GPT-5.6 Sol"]]
            for n in ("Claude Opus 5", "GPT-5.6 Sol"):
                colour[n] = mix(OTHER_N, NIGHT, 0.55)
            self.sfx("whoosh", f0=1600, f1=600, dur=0.5, gain=0.04, shape="ebb")
            for n in ("Claude Opus 5", "GPT-5.6 Sol"):
                numc[n] = mix(N_MUTED, NIGHT, 0.5)  # the live numbers redraw in the dimmer ink
            self.play(*[m.animate.set_opacity(0.4) for m in rivals], run_time=0.4)
        self.settle(ambient=lambda rt: [Throb(ring, rt, amp=0.015)])

        # Out: every bar goes but Muse's, which folds back into its dot.
        for n in order:
            labels[n].clear_updaters()
            bars[n].clear_updaters()
            nums[n].clear_updaters()
        hook.clear_updaters()
        b13 = bar("Muse Spark 1.3", OSWORLD["Muse Spark 1.3"])
        self.remove(bars["Muse Spark 1.3"])
        self.add(b13)
        dot = muse_dot(0.09, color=MUSE_N, rim=NIGHT).move_to(FIELD_AT)
        others = [m for m in self.mobjects if m is not b13]
        self.sfx("whoosh", f0=2400, f1=500, dur=0.9, gain=0.07, pan=[0.0, 0.35], shape="ebb")
        self.sfx("knock", at=0.85, pitch=190, gain=0.045, pan=0.35)
        self.play(*[FadeOut(m) for m in others], Transform(b13, dot), run_time=0.9)

    # ==== 4. Who gets one? ============================================================= #
    def scene_everyone(self):
        muse = muse_dot(0.09, color=MUSE_N, rim=NIGHT).move_to(FIELD_AT)
        self.add(muse)
        title = self.header("Who gets one?", N_INK)
        pts = sunflower(N_PEOPLE, FIELD_R) + FIELD_AT
        dots = VGroup(*[Dot(p, radius=0.03, color=N_MUTED) for p in pts[1:]])
        price = VGroup(serif("$0", fs=70, color=N_INK), sans("free tier", fs=22, color=N_MUTED))
        price.arrange(DOWN, aligned_edge=LEFT, buff=0.12).move_to(np.array([-6.25, 1.35, 0]), aligned_edge=LEFT)
        count = ValueTracker(0)
        def count_text():
            v = int(round(count.get_value()))
            return serif(f"{v:,}" + ("+" if v >= WHATSAPP else ""), fs=50, color=N_INK).move_to(
                np.array([-6.25, -0.55, 0]), aligned_edge=LEFT)  # "more than 3 billion"

        counter = always_redraw(count_text)
        who = sans("monthly WhatsApp users", fs=22, color=N_MUTED).move_to(np.array([-6.25, -1.25, 0]),
                                                                       aligned_edge=LEFT)

        # e1: built for everyone; free to start; three billion on WhatsApp
        self.voice(VO["e1"])
        self.cue("built for everyone", lead=0.3, ambient=lambda rt: [Throb(muse, rt, amp=0.6, period=1.0)])
        wave = Circle(radius=0.12, stroke_color=MUSE_N, stroke_width=3).move_to(FIELD_AT)
        self.sfx("whoosh", f0=500, f1=2200, dur=0.9, gain=0.055, pan=0.35, shape="ebb")
        self.sfx("sub", gain=0.1, pan=0.35)
        self.play(wave.animate.scale(FIELD_R / 0.12).set_stroke(width=1, opacity=0), run_time=0.9,
                  rate_func=rate_functions.ease_out_cubic)
        self.remove(wave)
        self.cue("a free tier", lead=0.3, ambient=lambda rt: [Throb(muse, rt, amp=0.3)])
        self.sfx("puff", gain=0.04, pan=-0.75)
        self.sfx("knock", at=0.3, pitch=180, gain=0.06, pan=-0.75)
        self.play(FadeIn(price, shift=UP * 0.2), run_time=0.5)
        self.cue("three billion", lead=0.8, ambient=lambda rt: [Throb(price[0], rt, amp=0.04)])
        rt = 2.2
        d = np.linalg.norm(pts[1:] - FIELD_AT, axis=1) / FIELD_R
        self.add(counter, who.set_opacity(0))
        self.sfx("whoosh", f0=900, f1=3600, dur=rt + 0.3, gain=0.065, pan=[0.2, 0.5])
        self.sfx("scatter", dur=rt, n=300, gain=0.007, spread=0.9, lo=3000, hi=6200)
        self.sfx("counting", dur=rt, steps=44, gain=0.012, pan=-0.6)
        for dt_, dm in zip(d, dots, strict=True):
            dm.set_opacity(0)

        def grow(m, a):
            for di, dm in zip(d, m, strict=True):
                dm.set_opacity(float(np.clip((a * 1.25 - di) * 6, 0, 1)))

        self.play(UpdateFromAlphaFunc(dots, grow), count.animate.set_value(WHATSAPP), who.animate.set_opacity(1),
                  run_time=rt, rate_func=rate_functions.ease_out_sine)
        self.sfx("knock", pitch=170, gain=0.07, pan=-0.6)
        self.sfx("blow", gain=0.1, pan=0.35)
        phase = RNG.uniform(0, TAU, len(dots))
        speed = RNG.uniform(1.5, 3.5, len(dots))

        def twinkle(rt):  # three billion people, alive: the dots breathe, a glitter of high ticks
            self.sfx("scatter", dur=rt, n=int(rt * 14), gain=0.004, spread=0.8, lo=6500, hi=10500)

            def f(m, a):
                t = a * rt
                for dm, ph, sp in zip(m, phase, speed, strict=True):
                    dm.set_fill(opacity=0.45 + 0.55 * (0.5 + 0.5 * np.sin(ph + sp * t)))

            return [UpdateFromAlphaFunc(dots, f, rate_func=linear, run_time=rt), Throb(muse, rt, amp=0.3)]

        self.hold(ambient=twinkle)

        # e2: Muses team up in small groups
        idx = RNG.choice(np.arange(len(dots)), size=34, replace=False)
        groups = []
        for i in idx:
            near = np.argsort(np.linalg.norm(pts[1:] - pts[1:][i], axis=1))[1:4]
            k = RNG.integers(2, 4)
            groups.append([i, *near[:k]])
        links = VGroup()
        lit = VGroup()
        for g in groups:
            for a, b in zip(g, g[1:], strict=False):
                links.add(Line(pts[1:][a], pts[1:][b]).set_stroke(MUSE_N, 1.6, opacity=0.9))
            for j in g:
                lit.add(Dot(pts[1:][j], radius=0.045, color=MUSE_N))
        self.voice(VO["e2"])
        self.cue("team up", lead=0.4, ambient=twinkle)
        dots.set_fill(opacity=1)
        self.sfx("scatter", dur=1.2, n=90, gain=0.008, spread=0.9, lo=4200, hi=7200)
        self.sfx("zip", dur=1.2, f0=1800, f1=5600, gain=0.03, pan=[0.2, 0.5])
        self.sfx("whoosh", f0=2600, f1=6200, dur=1.2, gain=0.025, pan=[0.1, 0.5])
        self.play(LaggedStart(*[FadeIn(m, scale=0.4) for m in lit], lag_ratio=0.02),
                  LaggedStart(*[Create(m) for m in links], lag_ratio=0.03), run_time=1.2)
        self.cue("plan a trip", lead=0.3)
        packets = [Dot(radius=0.035, color=N_INK) for _ in links]

        def pulses(rt):
            return [MoveAlongPath(p, ln, run_time=rt, rate_func=lambda t: (t * 3) % 1) for p, ln in zip(packets, links, strict=True)]

        self.add(*packets)
        def pulses_heard(rt):  # messages between Muses: soft ticks as they cross
            self.sfx("scatter", dur=rt, n=int(rt * 22), gain=0.006, spread=0.9, lo=3400, hi=5200)
            return pulses(rt)

        self.hold(ambient=pulses_heard)
        self.remove(*packets)

        # e3: everyone falls into a ring round the name
        name = didot("Muse", fs=150, color=N_INK).move_to(UP * 0.05)
        everyone = VGroup(*dots, *lit)
        n = len(everyone)
        rad = RNG.uniform(3.0, 3.45, n)
        start = np.array([m.get_center() for m in everyone])
        # each dot goes to the ring point at its own angle round the field's centre
        a0 = np.arctan2(start[:, 1] - FIELD_AT[1], start[:, 0] - FIELD_AT[0])
        goal = np.stack([rad * np.cos(a0) * 1.55, rad * np.sin(a0) * 1.0 + 0.05, np.zeros(n)], axis=1)
        self.voice(VO["e3"])
        self.cue("Muse does it", lead=0.5, ambient=lambda rt: [Throb(muse, rt, amp=0.3)])

        def fly(m, a):
            for k, dm in enumerate(m):
                dm.move_to(start[k] + (goal[k] - start[k]) * a)

        self.sfx("riser", dur=1.55, gain=0.12)
        self.sfx("whoosh", f0=320, f1=2900, dur=1.6, gain=0.1, pan=[0.35, 0.0])
        self.sfx("scatter", dur=1.6, n=180, gain=0.005, spread=1.6, lo=3600, hi=6400)
        self.sfx("blow", at=1.55, gain=0.26)
        self.sfx("sub", at=1.55, gain=0.24)
        counter.clear_updaters()
        self.play(UpdateFromAlphaFunc(everyone, fly, rate_func=rate_functions.ease_in_out_cubic),
                  FadeOut(VGroup(price, who, title), shift=LEFT * 0.3), FadeOut(counter),
                  links.animate.set_stroke(opacity=0), muse.animate.move_to(name.get_center()).scale(0.01),
                  run_time=1.6)
        self.remove(links, muse)
        self.sfx("puff", gain=0.04, dur=0.6)
        self.play(FadeIn(name, scale=1.06), run_time=0.7)
        spin = ValueTracker(0)
        base = np.array([m.get_center() for m in everyone])

        def turn(m, dt):
            spin.increment_value(dt * 0.05)
            c, s = np.cos(spin.get_value()), np.sin(spin.get_value())
            for k, dm in enumerate(m):
                x, y = base[k][0] / 1.55, base[k][1] - 0.05
                dm.move_to(np.array([(c * x - s * y) * 1.55, (s * x + c * y) + 0.05, 0]))

        everyone.add_updater(turn)
        self.sfx("scatter", dur=2.6, n=26, gain=0.0035, spread=1.6, lo=6000, hi=10000)
        if SILENT:  # the last picture: let it turn a while
            self.wait(1.2)
        self.settle()
        everyone.clear_updaters()
        self.sfx("whoosh", f0=1800, f1=300, dur=1.0, gain=0.05, shape="ebb")
        self.play(FadeOut(name), FadeOut(everyone), run_time=0.9)


class _Base(_Common, ExplainerScene):
    pass


class _Night(_Base):
    background = NIGHT


# ---- renderable scenes --------------------------------------------------------------- #
class Intro(_Base):
    def construct(self):
        self.play_intro()


class Own(_Base):
    def construct(self):
        self.scene_own()


class Keys(_Base):
    def construct(self):
        self.scene_keys()


class Good(_Night):
    def construct(self):
        self.scene_good()


class Everyone(_Night):
    def construct(self):
        self.scene_everyone()


class Outro(_Night):
    def construct(self):
        self.play_outro()
