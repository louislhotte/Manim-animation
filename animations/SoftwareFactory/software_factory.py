"""Software Factories: twenty tickets in, one checked main branch out.

A film made to be narrated (``voice`` / ``cue``) about software factories: systems in
which AI coding agents take tickets, and checks, not people, decide what reaches the
main branch. What it shows was recorded, not drawn. A small web shop ("Sprout") was
written for the film with twenty planted bugs, each with a ticket and a check; a
small factory then ran twenty headless coding agents on it, on 12 December 2026.
Every time, cost, trace, patch, conflict and quotation on screen is read from the
records of those runs (through ``record.py``, which asserts what the narration
states), and every picture of the shop was taken by a headless Chrome from the shop
with the patches the agents committed.

STORYBOARD (question | hero visual | what moves | takeaway)

    1 tickets   what is the work?         the real shop in a browser; the backlog of
                twenty tickets; the forty checks as a strip of cells
                | a cursor clicks "Add to cart" and nothing happens; a lens shows the cart
                still at 0; the ticket appears and nineteen more line up; each ticket's
                number flies to its red cell; twenty green cells join them
                | "Forty checks. Twenty fail: one per ticket."
    2 station   what does one agent do?   the browser, the station's log (its real tool
                calls, words and patch) and its timeline, in lockstep
                | the check runs and the cursor replays it (cart 0: red); three files are
                read; the cause, in the agent's words; one line changes; the check again
                (cart 1: green); the gate; the commit lands on main; then the whole
                backlog, one ticket at a time, as twenty blocks and a clock
                | "One at a time: a ticket in 9.4 s, the backlog in 2:49."
    3 wall      and twenty at once?       a wall of twenty screens, each the part of the
                shop where its bug shows, with its station's strip under it
                | the run's clock: strips grow with each station's real tool calls,
                screens flip to the fixed page when their check passes, borders turn
                gold at the gate and green on main; then two bars (2:49 and 0:47) and
                every station's own time, alone and in the crowd
                | "Twenty stations on one laptop: 3.6 times faster, not twenty."
    4 gate      why trust it?             the twenty patches; the strip of checks; the
                check of ticket 1 (its real code) driving the browser
                | each line of the check lights as the browser does it; the station's own
                cell turns green; the gate rings the twenty that passed before and runs
                them; twenty changes pass through it
                | "A station runs its own check. The gate runs every one that passed before."
    5 trains    how do twenty changes become one main?   the run as a chart: one row
                per station (its work, its gate, its wait), a lane for the six trains;
                the conflict itself (the real hunk); the strip of checks filling up
                | the chart draws itself along the clock; train 4 takes twelve rows at
                once; ticket 2 is refused, its hunk opens, the station's resolution
                replaces it, train 6 leaves; the strip turns all green
                | "40 of 40 checks pass on main."
    6 limits    what is left for people?  one of the twenty fixes, then two more
                tickets, each with the real page in a browser; then the forty checks
                and the three numbers of a working paper on 655 firms, as bars
                | ticket 18: its check, its fix, and two addresses typed into the fixed
                shop (the one the check types is refused; "@." is not); "make it pop":
                the page zooms on the Pay button, which changes; 40 of 40 stay green,
                it merges, and the station's own caveat appears; "a comma": the cart's
                prices turn to commas, five cells go red, the station takes its change
                back and says who must decide; the bars grow
                | "The checks are the specification. Someone has to write it."

Persistent motif: the shop's own pages (the browser, the wall's screens), the strip of
forty checks (scenes 1, 4, 5, 6) and the colours of a station's work (check lilac,
read sky, edit amber, gate gold, main green), learned on one station and reused on
twenty.

Data: ``data/run`` (three recorded runs, through ``record.py``); pictures:
``data/shots`` (``data/bake.py``). Scenes render alone
(``./render.sh tickets --quick --check``). Pacing: ``SF_VOICE=0`` (pace for a reader
at ``SF_WPS``), ``SF_QUICK``.
"""

from __future__ import annotations

import os
import re
import sys
import textwrap
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np
from manimx import *

import record as R
from kit import *  # noqa: F403

VOICE = load_voice(HERE / "narration" / "voice.json", "SF")
PAR, SER, EXT = R.PAR, R.SER, R.EXT
T = R.TICKETS
HERO = R.SHOTS["hero"]
ONE = R.ONE

NOTES = {
    "tickets": "Sprout: a demo shop written for this film, with 20 planted bugs. Pictures: headless Chrome, 12 Dec 2026",
    "station": "A recording: ticket 1 of the one-at-a-time run, 12 Dec 2026. Agent: Claude Haiku 5.5 in headless Claude Code",
    "wall": "Recorded 12 Dec 2026 on one laptop (Claude Haiku 5.5). Clocks start when the tickets are handed out. "
            "Cost: list price",
    "gate": "The patches and gate results of the parallel run. The check: the shop's own checks/scenarios/catalog.mjs",
    "trains": "The parallel run, 12 Dec 2026: every bar, train and line of code is from its record",
    "limits": "Ticket 18: the parallel run. The two tickets after it ran on its final main. Quotations: the stations' reports",
}

# ---- the narration (one entry per beat) ---------------------------------------------- #
INTRO_VO = ("In 1968, Bob Bemer of General Electric proposed a software factory. "
            "What is new, fifty-eight years later, is who works in it.")
VO = {
    "tickets": [
        "This is Sprout, a small online plant shop. We built it for this film, planted twenty bugs in it, "
        "and built a small factory to fix them.",
        "Here is one. Click Add to cart, and nothing happens. The cart still says zero.",
        "Each bug has a ticket: what a customer would report. Twenty bugs, twenty tickets.",
        "And each ticket has a check: a short script that opens the shop in a real browser, "
        "does what the customer did, and says what should happen.",
        "Forty checks in all. Twenty pass. Twenty fail, one per ticket.",
    ],
    "station": [
        "A station is an AI coding agent with one ticket and its own copy of the code. "
        "This is a recording of ticket one.",
        "First, it runs the check. Red: the cart count should read one, and it reads zero.",
        "It reads three files, and finds the cause: the code looks for the button under the wrong name.",
        "It changes one line, and runs the check again. Green.",
        "Then the factory's gate runs every check that passed before, in case the fix broke something else, "
        "and puts the fix on the main branch, the one version that ships.",
        "Ticket to main: nine point four seconds. A quarter of a cent.",
        "One at a time, the twenty tickets take two minutes and forty-nine seconds.",
    ],
    "wall": [
        "Now give every ticket its own station: twenty agents, twenty copies of the code, all at once.",
        "Each screen is the real shop, where its bug shows. Watch them flip, as each station's check turns green.",
        "The first check turns green at eleven seconds.",
        "Each change then waits at the gate, in gold, and turns green once it is on the main branch.",
        "The last check turns green at thirty-two seconds. By forty-seven, all twenty changes are on main. "
        "Cost: under four cents.",
        "That is three point six times faster than one at a time. Not twenty times. Why not?",
        "Two reasons. On one laptop, twenty agents slow each other down. "
        "And their work still has to come together.",
    ],
    "gate": [
        "Nobody reviewed these twenty changes before they reached main. So why trust them?",
        "Only as far as the checks go. This is the one for ticket one: open the shop, click the button, "
        "expect the cart to read one.",
        "A station runs its own check. The gate then asks the other question: did anything else break?",
        "It runs every check that passed before, in the factory's browser, from the factory's own copy "
        "of the scripts. A station cannot edit them.",
        "All twenty changes passed at the first try.",
    ],
    "trains": [
        "Twenty changes, made at the same time, from the same starting point. They have to become one history.",
        "This factory uses merge trains: whatever is waiting gets stacked on top of main, in order, "
        "and the gate checks the whole stack at once.",
        "The fourth train carried twelve changes. Thirty-five checks, one point three seconds, "
        "and main moved forward by all twelve.",
        "On the fifth train, ticket two did not fit: it had removed a line right next to one that "
        "ticket sixteen changed, and sixteen was already on main.",
        "So it went back to its station, which combined the two edits in under five seconds, "
        "and caught the next train.",
        "Forty checks out of forty.",
    ],
    "limits": [
        "Look at ticket eighteen. Checkout accepted an email address with no at sign. "
        "The fix asks for an at sign and a dot, and its check turns green. "
        "But an at sign and a dot, with nothing else, still counts as an address. No check says it should not.",
        "So what is left for people? Two more tickets show it.",
        "Ticket twenty-one: make the pay button pop. No check says what pop means. "
        "The station made the button darker, bolder, with an orange glow.",
        "All forty checks pass, so it merged. Its own report says: the visual result is unverified.",
        "Ticket twenty-two: show prices with a comma. The station tried it, and five checks failed, "
        "because they expect a point.",
        "It took its change back, and wrote: someone needs to decide.",
        "That is the work a factory leaves to people: deciding what the software should do, "
        "and writing it down as checks. The human step is already the slow one: in a Harvard working paper "
        "on six hundred fifty-five companies, AI agents added far more code than finished software, "
        "and code review became the bottleneck.",
        "In 1968, discussing that proposal, Doug McIlroy said it would be immoral for programmers "
        "to automate everybody but themselves. They have started.",
    ],
}

# what the wall's narration says about when the checks turn green
FIRST_GREEN = min(s.fixed for s in PAR.stations.values())
LAST_GREEN = max(s.fixed for s in PAR.stations.values())
assert round(FIRST_GREEN) == 11 and round(LAST_GREEN) == 32
assert all(s.dispatch < 0.1 for s in PAR.stations.values())  # "all at once": every ticket is handed out at the start
# (one session answered "not logged in" and was replaced: ticket 13's station began work 2.8 s in)

# the words of station 1 (one-at-a-time run) and of the check it ran
CAUSE = ONE.says[0][1].split(". ")[0].replace("`", "") + "."
assert CAUSE == ("The catalogue looks up .add-btn, but the card's button has the class add-to-cart, "
                 "so the listener is never attached.")
CMD = ONE.tools[0].what
assert CMD == "node checks/run.mjs add-to-cart" == R.ONE_CHECKS[1].what
ERR = re.search(r"✗ add-to-cart\n\s+(.*)", R.ONE_CHECKS[0].out).group(1)
MINUS, PLUS = (lines[0].strip() for lines in SER.changed_lines(SER.patch(1)))
READS = [t.what for t in ONE.tools if t.name == "Read"]
assert READS == ["src/catalog.js", "src/cart.js", "src/product.js"]

# the check of ticket 1, as it stands in the shop's own file
_SRC = (R.SHOP / "checks" / "scenarios" / "catalog.mjs").read_text()
CHECK_BODY = [ln.strip() for ln in re.search(r'check\("add-to-cart".*?\{\n(.*?)\n  \}\),', _SRC, re.S).group(1).splitlines()]
assert len(CHECK_BODY) == 3 and CHECK_BODY[2] == 'await page.expectText("#cart-count", "1");'

# the conflict of the parallel run, and how its station resolved it
HUNK = PAR.stations[2].conflict["hunks"][0]["text"].splitlines()[2:-2]
assert HUNK[0].startswith("<<<<<<<") and HUNK[-1].startswith(">>>>>>>") and len(HUNK) == 6
RESOLVED = [t for t in PAR.stations[2].turns if t["kind"] == "resolve"][0]["text"].split(". ")[0].replace("`", "") + "."
assert RESOLVED.startswith("I kept main's >= free-shipping threshold and dropped its subtotalLabel line")

# the two extra tickets: what their stations wrote
POP_WORDS = "I have not viewed it in a browser, so the visual result is unverified."
COMMA_WORDS = "To go ahead, someone needs to decide that the comma supersedes those five checks"
assert POP_WORDS in R.POP.turns[0]["text"] and COMMA_WORDS in R.COMMA.turns[0]["text"]
MCILROY = "It would be immoral for programmers to automate everybody but themselves."

# The study's own numbers and words: F. Chen and J. Stratton (Harvard University), "Artificial
# Intelligence in the Firm: Bottlenecks in Software Production", version of 19 November 2026.
# Abstract: "... for 720,542 workers at 655 firms ... AI substantially increases code output but has
# small effects on final software output ... Code review becomes the bottleneck." Conclusion:
# "Following agent adoption, pull requests opened increase by 35.7%, while Jira issues resolved
# increase by only 13.7% ... After agent adoption, the time from a pull request's submission to its
# merge increases by 56.1%." Section 4: the 13.7% is "marginally insignificant".
STUDY_ROWS = (("pull requests opened", 35.7, READ_C, ""),
              ("issues resolved", 13.7, MAIN_C, "not statistically significant"),
              ("time from pull request to merge", 56.1, GATE_C, "slower"))
STUDY_WORDS = "Code review becomes the bottleneck."
STUDY_SOURCE = "Chen and Stratton (Harvard), Bottlenecks in Software Production, 19 Nov 2026. Data: 655 firms"


def wrap(text, width):
    return textwrap.wrap(text, width)


def code(s, c=INK, fs=16):
    return line_txt(s, fs=fs, color=c, font=MONO)


def smooth01(x):
    x = float(np.clip(x, 0.0, 1.0))
    return x * x * (3 - 2 * x)


class _Common(NarratedMixin):
    pace = Pace.from_env("SF", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "Software Factories"
    SUBTITLE = "Twenty tickets in, one checked main branch out"
    TAGLINE = "a real run: twenty AI agents, twenty bugs, one laptop"
    RECAP = "The agents write the code. The checks decide. Someone writes the checks."
    RULE_COLOR = GOLD
    TRACE_ENV = "SF_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("SF_WPS", 2.6))
    VO_PAD = 0.6
    SCENES = ("tickets", "station", "wall", "gate", "trains", "limits")

    def setup(self):
        super().setup()
        self._ambient = None

    def intro_emblem(self):
        cells = VGroup(*[RoundedRectangle(width=0.16, height=0.16, corner_radius=0.03).set_stroke(width=0)
                         .set_fill(MAIN_C if k in (0, 1, 3, 4, 6) else FAIL_C, 0.9) for k in range(8)])
        cells.arrange_in_grid(rows=2, buff=0.05)
        return cells

    def say(self, text, color=INK, fs=None, y=CAPTION_Y + 0.12, weight="MEDIUM"):
        """The caption, a little higher: clear of the source line under it."""
        return super().say(text, color=color, fs=fs, y=y, weight=weight)

    def chapter(self, label, color, note):
        h = self.section_header(label, color)
        foot = self.note(note)
        self.add(ticker())
        self.play(FadeIn(h, shift=DOWN * 0.2), FadeIn(foot), run_time=0.5)
        return h

    # ---- what the waits show: the thing under discussion moves ----------------- #
    def watch(self, ambient):
        """From now on, every wait for the narrator (cue, hold, settle) plays
        ``ambient(rt)``: motion that says "this is what is being talked about"."""
        self._ambient = ambient

    def throb(self, *mobs, amp=0.06):
        return lambda rt: throbs(list(mobs), rt, amp=amp)

    def pings(self, *mobs, color=GOLD, every=1.3):
        """An outline that lights up and dies down, again and again, for the wait."""

        def amb(rt):
            n = max(1, int(rt // every))
            seq = []
            for _ in range(n):
                seq += [AnimationGroup(*[glow(m, color, width=5, rt=0.9) for m in mobs]), Wait(max(0.01, every - 0.9))]
            if rt - n * every > 0.02:
                seq.append(Wait(rt - n * every))
            return [Succession(*seq)]

        return amb

    def cue(self, phrase, lead=0.3, ambient=None):
        return super().cue(phrase, lead, ambient if ambient is not None else self._ambient)

    def hold(self, extra=0.0, floor=0.3, ambient=None):
        return super().hold(extra, floor, ambient if ambient is not None else self._ambient)

    def wipe(self, rt=None):
        self._ambient = None
        return super().wipe(rt)

    def lens(self, br, name, rect, color, at, size=(2.5, 1.14), span=150):
        """A magnified view of a part of the page, joined to the place it shows."""
        slot = slot_rect(*size).move_to(at)
        shot = Shot(slot, name, radii=(0.12,) * 4, z=14)
        cx, cy = rect["x"] + rect["width"] / 2, rect["y"] + rect["height"] / 2
        h = span * size[1] / size[0]
        x = min(max(cx - span * 0.62, 0), PAGE_W - span)
        for k, v in shot.window(x, max(cy - h / 2, 0), span, h).items():
            setattr(shot, k, v)
        rim = RoundedRectangle(width=size[0], height=size[1], corner_radius=0.12).move_to(slot)
        rim.set_stroke(color, 3.5).set_fill(opacity=0).set_z_index(15)
        ring = br.outline(rect, color=color, pad=5, radius=0.2).set_z_index(15)
        link = Line(ring.get_bottom(), rim.get_top() + RIGHT * (ring.get_x() - rim.get_x()) * 0.5).set_stroke(color, 2.5)
        link.set_z_index(13)
        g = Group(slot, shot, rim, ring, link)
        g.shot, g.rim, g.ring, g.link = shot, rim, ring, link
        return g

    # ====================================================================== #
    # 1 · Twenty tickets
    # ====================================================================== #
    def scene_tickets(self):
        self.chapter("1 · Twenty tickets", FAIL_C, NOTES["tickets"])
        vo = VO["tickets"]
        button, count = HERO["start"]["button"], HERO["start"]["count"]

        br = Browser("hero-start", width=9.0).move_to([0, -0.3, 0])
        cur = Cursor().park(br.at(640, 420))

        # beat 1: the shop, and a visitor's cursor wandering over it
        self.voice(vo[0])
        self.play(FadeIn(br, shift=UP * 0.15), run_time=0.8)
        self.play(FadeIn(cur), run_time=0.3)
        stops = [br.at(500, 250), br.at(800, 300), br.at(470, 470), br.at(170, 440)]
        each = self.time_left() / len(stops)
        for p in stops:
            self.play(cur.to(p, rt=max(0.4, each - 0.05)))

        # beat 2: the click that does nothing
        self.voice(vo[1])
        self.cue("Click")
        self.play(cur.to(br.mid(button), rt=0.6))
        self.cue("and nothing")
        self.play(cur.click())
        self.wait(0.25)
        self.play(cur.click())
        self.cue("The cart still")
        lens = self.lens(br, "hero-broken-click", count, FAIL_C, br.at(770, 190), size=(3.0, 1.36), span=132)
        self.play(Create(lens.ring), run_time=0.3)
        self.play(Create(lens.link), FadeIn(Group(lens[0], lens.shot, lens.rim), shift=DOWN * 0.1), run_time=0.5)
        self.hold(ambient=lambda rt: [Throb(lens.rim, rt, amp=0.04)])

        # beat 3: the ticket, then the backlog
        self.voice(vo[2])
        self.play(FadeOut(lens), FadeOut(cur), run_time=0.35)
        small = 6.2 / 9.0
        self.play(br.animate.scale(small).move_to([-6.75 + 3.1, 2.5 - br.height * small / 2, 0]), run_time=0.8)
        t1 = T[1]
        card = ticket_card(1, t1["title"], wrap(t1["body"], 46), width=5.3).move_to([4.1, 1.55, 0])
        self.cue("a ticket")
        self.play(FadeIn(card, shift=LEFT * 0.2), run_time=0.5)
        self.cue("what a customer")
        self.play(Indicate(card.words, color=GOLD, scale_factor=1.03), run_time=0.9)
        self.cue("Twenty bugs", ambient=self.throb(card.box, amp=0.02))
        backlog = Backlog(T, fs=17, pitch=0.285).move_to([4.2, 0.05, 0])
        self.play(FadeOut(card, shift=UP * 0.2), run_time=0.35)
        self.play(LaggedStart(*[FadeIn(backlog.rows[n], shift=LEFT * 0.25) for n in sorted(T)], lag_ratio=0.06),
                  run_time=1.6)
        self.hold()

        # beat 4: every ticket has a check
        self.voice(vo[3])
        suite = Suite(R.SUITE, R.TICKET_OF_CHECK, cell=0.36, gap=0.045, cols=20).move_to([-2.72, -2.42, 0])
        red = [cid for cid in suite.ids if cid in R.TICKET_OF_CHECK]
        self.cue("a check")
        fly = []
        for cid in red:
            n = R.TICKET_OF_CHECK[cid]
            fly.append(AnimationGroup(FadeIn(suite.cells[cid], scale=0.6),
                                      ReplacementTransform(backlog.rows[n].num.copy(), suite.tags[cid])))
        self.play(LaggedStart(*fly, lag_ratio=0.05), run_time=1.8)
        cur.park(br.at(600, 420))
        self.cue("opens the shop")
        self.play(FadeIn(cur), run_time=0.2)
        self.play(cur.to(br.mid(button), rt=0.55))
        self.cue("does what")
        self.play(cur.click(), glow(suite.of(1), FAIL_C, rt=0.6))
        expect = code(CHECK_BODY[2].replace("await page.", "").rstrip(";"))
        tag = VGroup(RoundedRectangle(width=expect.width + 0.3, height=0.42, corner_radius=0.08)
                     .set_fill(PANEL, 1).set_stroke(FAIL_C, 2), expect)
        expect.move_to(tag[0])
        tag.next_to(br.mid(count), DOWN, buff=0.24)
        tag.shift(RIGHT * (br.slot.get_right()[0] - 0.1 - tag.get_right()[0]))  # inside the window, under the count
        tag.set_z_index(12)
        about = br.outline(count, color=FAIL_C, pad=5, radius=0.2).set_z_index(12)
        self.cue("says what")
        self.play(Create(about), FadeIn(tag, shift=UP * 0.1), run_time=0.4)
        self.hold(ambient=self.throb(suite.of(1), amp=0.12))

        # beat 5: forty checks, twenty fail
        self.voice(vo[4])
        green = [cid for cid in suite.ids if cid not in R.TICKET_OF_CHECK]
        self.play(FadeOut(tag), FadeOut(about), FadeOut(cur), run_time=0.3)
        self.play(LaggedStart(*[FadeIn(suite.cells[cid], scale=0.6) for cid in green], lag_ratio=0.05), run_time=1.0)
        self.add(suite)
        self.cue("Twenty pass")
        self.play(LaggedStart(*[glow(suite.cells[c], MAIN_C, width=5, rt=0.7) for c in green], lag_ratio=0.03),
                  run_time=1.2)
        self.cue("Twenty fail")
        self.play(LaggedStart(*[glow(suite.cells[c], FAIL_C, width=5, rt=0.7) for c in red], lag_ratio=0.03),
                  self.keep("Forty checks. Twenty fail: one per ticket."), run_time=1.2)
        self.settle(ambient=lambda rt: throbs([suite.cells[c] for c in red], rt, amp=0.1))
        self.wipe()

    # ====================================================================== #
    # 2 · One station
    # ====================================================================== #
    def scene_station(self):
        self.chapter("2 · One station", READ_C, NOTES["station"])
        vo = VO["station"]
        button, count = HERO["start"]["button"], HERO["start"]["count"]
        WB = 5.6
        br = Browser("hero-start", width=WB)
        br.move_to([-6.75 + WB / 2, 2.55 - br.height / 2, 0])
        cur = Cursor().park(br.at(560, 430))
        X0, X1 = br.get_left()[0], br.get_right()[0]

        # the station's timeline, under the browser: 0 .. 10 s
        clock = Clock(0.0)
        t_end = ONE.merged["t"]
        track = Rectangle(width=WB, height=0.28, stroke_width=0, fill_opacity=0).move_to([br.get_x(), -2.3, 0])
        rail = RoundedRectangle(width=WB + 0.06, height=0.34, corner_radius=0.06).move_to(track)
        rail.set_fill("#161C26", 1).set_stroke(FAINT, 1.5)
        strips = Strips(clock, [(track, station_segments(ONE))], span=10.0, nib=0.05)
        key = legend([("check", RUN_C), ("read", READ_C), ("edit", EDIT_C), ("gate", GATE_C), ("main", MAIN_C)], buff=0.36)
        key.move_to([br.get_x(), -2.74, 0])
        assert key.width < WB, key.width
        # the readouts between the browser and the timeline
        y_r = -1.86
        l_t = line_txt("elapsed", fs=16, color=MUTED)
        l_c = line_txt("model usage", fs=16, color=MUTED)
        # what the model's answers have cost so far: every turn's bill, once the turn is over
        bills = sorted((turn["t"], turn["cost"]) for st in SER.stations.values() for turn in st.turns)
        assert abs(sum(c for _, c in bills) - SER.info["cost_usd"]) < 1e-4 and abs(bills[0][1] - ONE.cost) < 1e-9
        spent = lambda: sum(c for t, c in bills if t <= clock.t)  # noqa: E731
        put(l_t, X0, y_r)
        r_t = Digits(lambda: f"{clock.t:.1f} s" if clock.t < 10 else R.mmss(clock.t), 0, 0, fs=24).beside(l_t, 0.18)
        put(l_c, X0 + 2.75, y_r)
        r_c = Digits(lambda: f"${spent():.4f}", 0, 0, fs=24, color=GATE_C).beside(l_c, 0.18)
        assert r_c.right("$0.0306") < X1, r_c.right("$0.0306")

        # the right column: the ticket, then the station's log
        RX, RW, GUT = -0.85, 7.6, 1.15
        num = mono("#01", fs=18, color=FAIL_C, weight="BOLD")
        ttl = line_txt(T[1]["title"], fs=18, color=INK, weight="BOLD")
        tbox = RoundedRectangle(width=RW, height=0.46, corner_radius=0.09).set_fill(PANEL, 1).set_stroke(FAIL_C, 2)
        tbox.move_to([RX + RW / 2, 2.55 - 0.23, 0])
        put(num, tbox.get_left()[0] + 0.2, tbox.get_y())
        put(ttl, num.get_right()[0] + 0.2, tbox.get_y())
        branch = code("worktree fix/01", MUTED)
        put(branch, tbox.get_right()[0] - branch.width - 0.2, tbox.get_y())
        ticket = VGroup(tbox, num, ttl)

        inner = RW - GUT - 0.2

        def step(when, rows, color):
            return log_card(when, rows, color, RW, gutter=GUT)

        cmd1, cmd2 = code(CMD), code(CMD)
        err = code(ERR, FAIL_C)
        c1 = step(f"{ONE.tools[0].t0:.1f} s", [cmd1, err], RUN_C)
        files = VGroup(*[code(p, INK) for p in READS]).arrange(RIGHT, buff=0.4)
        clamp_width(files, inner, about_edge=LEFT)
        c2 = step(f"{ONE.tools[2].t0:.1f} s", [files], READ_C)
        why = [Text(s, font_size=16.5, color=INK, t2c={".add-btn": FAIL_C, "add-to-cart": MAIN_C})
               for s in wrap(CAUSE, 60)]
        for w_ in why:
            clamp_width(w_, inner, about_edge=LEFT)
        c3 = step(f"{ONE.says[0][0]:.1f} s", why, INK)
        diff = VGroup(code("- " + MINUS, FAIL_C), code("+ " + PLUS, MAIN_C)).arrange(DOWN, aligned_edge=LEFT, buff=0.05)
        clamp_width(diff, inner, about_edge=LEFT)
        c4 = step(f"{ONE.tools[5].t0:.1f} s", [diff], EDIT_C)
        c5 = step(f"{R.ONE_CHECKS[1].t0:.1f} s", [cmd2], RUN_C)
        g0, g1, g = ONE.gates[0]
        assert g["total"] == g["passed"] == 21  # its own check, and the twenty that passed before
        gate_cells = VGroup(*[RoundedRectangle(width=0.11, height=0.2, corner_radius=0.03).set_stroke(width=0)
                              .set_fill(FAINT, 1) for _ in range(g["total"])]).arrange(RIGHT, buff=0.035)
        gate_row = VGroup(line_txt("the gate", fs=17, color=GATE_C), gate_cells,
                          line_txt(f"{g['passed']} of {g['total']}", fs=17, color=INK)).arrange(RIGHT, buff=0.22)
        c6 = step(f"{g0:.1f} s", [gate_row], GATE_C)
        sha = ONE.commits[0][1]
        c7 = step(f"{ONE.merged['t']:.1f} s",
                  [VGroup(code("main", MAIN_C), code(sha, MUTED),
                          line_txt(f"Fix #01: {T[1]['title']}", fs=16, color=INK)).arrange(RIGHT, buff=0.22)], MAIN_C)
        cards = [c1, c2, c3, c4, c5, c6, c7]
        y = tbox.get_bottom()[1] - 0.09
        for c in cards:
            c.shift([RX + RW / 2 - c.box.get_x(), y - c.box.get_top()[1], 0])
            y = c.box.get_bottom()[1] - 0.09
        cross = make_cross(FAIL_C, sw=5, scale=0.55).move_to([c1.box.get_right()[0] - 0.4, cmd1.get_y(), 0])
        tick5 = make_tick(MAIN_C, sw=5, scale=0.6).move_to([c5.box.get_right()[0] - 0.4, cmd2.get_y(), 0])
        tick6 = make_tick(GATE_C, sw=5, scale=0.6).move_to([c6.box.get_right()[0] - 0.4, c6.box.get_y(), 0])
        assert c7.box.get_bottom()[1] > -3.0, c7.box.get_bottom()[1]

        def shown(c, *but):
            return [FadeIn(m, shift=UP * 0.08) for m in c if m is not c.body] + [
                FadeIn(r, shift=UP * 0.08) for r in c.rows if r not in but]

        # beat 1: a station, a ticket, a copy of the code
        self.voice(vo[0])
        self.play(FadeIn(br, shift=UP * 0.15), FadeIn(rail), FadeIn(key), run_time=0.7)
        self.add(track, strips)
        self.cue("one ticket")
        self.play(FadeIn(ticket, shift=LEFT * 0.2), run_time=0.5)
        self.cue("its own copy", ambient=self.pings(tbox, color=FAIL_C))
        self.play(FadeIn(branch, shift=LEFT * 0.15), glow(br.rim, READ_C, rt=0.9), run_time=0.9)
        self.cue("a recording", ambient=self.pings(br.rim, color=READ_C))
        self.play(FadeIn(l_t), FadeIn(r_t), run_time=0.4)
        self.hold(ambient=self.pings(rail, color=MUTED))

        # beat 2: the check, red
        self.voice(vo[1])
        self.cue("runs the check")
        self.play(*shown(c1, err), FadeIn(cur), clock.run(ONE.tools[0].t0, 0.5), run_time=0.5)
        self.play(cur.to(br.mid(button), rt=0.6), clock.run(2.2, 0.6))
        self.play(cur.click(), clock.run(R.ONE_CHECKS[0].t1, 0.5))
        self.cue("Red")
        lens = self.lens(br, "hero-broken-click", count, FAIL_C, br.at(745, 205), size=(2.6, 1.18), span=132)
        self.play(FadeIn(err, shift=UP * 0.08), FadeIn(cross, scale=1.5), FadeIn(lens), run_time=0.45)
        self.hold(ambient=lambda rt: [Throb(lens.rim, rt, amp=0.04)])

        # beat 3: three files, and the cause
        self.voice(vo[2])
        self.play(FadeOut(lens), run_time=0.3)
        self.cue("reads three")
        self.play(*[FadeIn(m, shift=UP * 0.08) for m in c2 if m is not c2.body], run_time=0.3)
        self.play(LaggedStart(*[FadeIn(f, shift=RIGHT * 0.1) for f in files], lag_ratio=0.5),
                  clock.run(ONE.tools[4].t1 + 0.1, 1.0), run_time=1.0)
        self.cue("finds the cause")
        self.play(*shown(c3), clock.run(ONE.says[0][0], 0.6), run_time=0.6)
        self.hold(ambient=self.pings(c3.box, color=READ_C))

        # beat 4: one line, and the check again, green
        self.voice(vo[3])
        self.cue("changes one line")
        self.play(*[FadeIn(m, shift=UP * 0.08) for m in c4 if m is not c4.body], FadeIn(diff[0], shift=UP * 0.08),
                  clock.run(ONE.tools[5].t0, 0.4), run_time=0.4)
        self.play(FadeIn(diff[1], shift=UP * 0.08), clock.run(ONE.tools[5].t0 + 0.1, 0.4), run_time=0.4)
        self.cue("runs the check again")
        self.play(*shown(c5), cur.to(br.mid(button) + RIGHT * 0.15, rt=0.4), clock.run(R.ONE_CHECKS[1].t0, 0.4))
        self.play(cur.click(), br.swap("hero-fixed-click"), clock.run(R.ONE_CHECKS[1].t1, 0.45))
        self.cue("Green")
        lens2 = self.lens(br, "hero-fixed-click", count, MAIN_C, br.at(745, 205), size=(2.6, 1.18), span=132)
        self.play(FadeIn(tick5, scale=1.5), FadeIn(lens2), run_time=0.45)
        self.hold(ambient=lambda rt: [Throb(lens2.rim, rt, amp=0.04)])

        # beat 5: the gate, then main
        self.voice(vo[4])
        self.play(FadeOut(lens2), FadeOut(cur), run_time=0.3)
        self.cue("gate")
        self.play(*[FadeIn(m, shift=UP * 0.08) for m in (*c6[:3], gate_row[0], gate_cells)], clock.run(g0, 0.4), run_time=0.4)
        rt = self.span("something else", floor=0.9)
        self.play(clock.run(g1, rt), LaggedStart(*[c.animate.set_fill(MAIN_C, 1) for c in gate_cells], lag_ratio=0.5,
                                                 run_time=rt), rate_func=linear)
        self.play(FadeIn(gate_row[2], shift=LEFT * 0.1), FadeIn(tick6, scale=1.5), run_time=0.3)
        self.cue("puts the fix")
        self.play(*shown(c7), clock.run(t_end + 0.01, 0.6), run_time=0.6)  # just past the merge: its mark is drawn
        self.hold(ambient=self.pings(c7.box, color=MAIN_C))

        # beat 6: 9.4 seconds, a quarter of a cent
        self.voice(vo[5])
        self.play(glow(tbox, GOLD, rt=0.6), Succession(Wait(0.25), glow(c7.box, GOLD, rt=0.65)), run_time=0.9)
        self.cue("nine point four")
        under = Line([r_t.at_x, r_t.at_y - 0.1, 0], [r_t.right("9.4 s"), r_t.at_y - 0.1, 0]).set_stroke(GOLD, 4)
        self.play(glow(rail, GOLD, rt=0.9), Succession(Create(under, run_time=0.4), FadeOut(under, run_time=0.5)))
        self.cue("A quarter")
        self.play(FadeIn(l_c, shift=UP * 0.1), FadeIn(r_c), run_time=0.4)
        self.hold(ambient=self.pings(rail, color=GOLD))

        # beat 7: the whole backlog, one ticket at a time (the log makes room for it first)
        backlog = Backlog(T, fs=17, pitch=0.285).move_to([RX + RW / 2 - 0.4, 0.08, 0])
        t_all = max(s.merged["t"] for s in SER.stations.values()) + 0.05
        assert abs(t_all - SER.wall) < 0.15
        gone = VGroup(ticket, branch, cross, tick5, tick6, *cards)  # the cost stays: it keeps counting
        self.play(FadeOut(gone, shift=RIGHT * 0.2), run_time=0.45)
        self.play(LaggedStart(*[FadeIn(backlog.rows[n], shift=LEFT * 0.2) for n in sorted(T)], lag_ratio=0.03),
                  Tween(strips, span=175.0, run_time=0.9), run_time=0.9)
        strips.rows = [(track, [s for st in SER.stations.values() for s in station_segments(st)])]
        marks = {n: make_tick(MAIN_C, sw=4, scale=0.42).next_to(backlog.rows[n].title, RIGHT, buff=0.2)
                 for n in T}
        for m in marks.values():
            m.set_stroke(opacity=0)
        self.add(*marks.values())

        def tally(_):
            for n, st in SER.stations.items():
                on = clock.t >= st.merged["t"]
                marks[n].set_stroke(opacity=1.0 if on else 0.0)
                backlog.rows[n].num.set_fill(MAIN_C if on else FAIL_C)

        strips.add_updater(tally)
        self.voice(vo[6])
        self.play(clock.run(t_all, self.span("forty-nine", floor=2.5)), rate_func=linear)
        under = Line([r_t.at_x, r_t.at_y - 0.1, 0], [r_t.right("2:49"), r_t.at_y - 0.1, 0]).set_stroke(GOLD, 4)
        self.play(Create(under), self.keep("One at a time: a ticket in 9.4 s, the backlog in 2:49."), run_time=0.8)
        self.settle(ambient=self.pings(rail, color=GOLD))
        self.wipe()

    # ====================================================================== #
    # 3 · Twenty at once
    # ====================================================================== #
    def scene_wall(self):
        head = self.chapter("3 · Twenty at once", MAIN_C, NOTES["wall"])
        vo = VO["wall"]
        clock = Clock(0.0)
        W, PX, PY = 2.5, 2.7, 1.58
        cells = {}
        for n in sorted(T):
            c = Screen(n, T[n]["short"], width=W)
            col, row = (n - 1) % 5, (n - 1) // 5
            c.shift(np.array([(col - 2) * PX, 2.03 - row * PY, 0]) - c.back.get_center())
            cells[n] = c
        wall = Group(*cells.values())
        strips = Strips(clock, [(cells[n].track, station_segments(PAR.stations[n], until=PAR.wall + 1)) for n in cells],
                        span=PAR.wall, nib=0.03, z=4)

        # the readouts, on the header's line
        y_h = head[0].get_y()
        on_main = lambda: sum(clock.t >= s.merged["t"] for s in PAR.stations.values())  # noqa: E731
        l_clock = line_txt("clock", fs=16, color=MUTED)
        put(l_clock, -0.95, y_h)
        r_clock = Digits(lambda: clock_text(clock.t), 0, 0, fs=26).beside(l_clock)
        l_main = line_txt("on main", fs=16, color=MUTED)
        put(l_main, r_clock.right("0:00.0") + 0.5, y_h)
        r_main = Digits(lambda: f"{on_main()} / 20", 0, 0, fs=26, color=MAIN_C).beside(l_main)
        l_cost = line_txt("cost", fs=16, color=MUTED)  # shown at the end, with the run's cost
        put(l_cost, r_main.right("20 / 20") + 0.5, y_h)
        r_cost = line_txt(f"${PAR.info['cost_usd']:.4f}", fs=26, color=GATE_C, font=MONO, weight="BOLD")
        put(r_cost, l_cost.get_right()[0] + 0.2, y_h)
        align_baselines(l_cost, r_cost)
        hud = Group(l_clock, r_clock, l_main, r_main)
        assert r_cost.get_right()[0] < 6.85, r_cost.get_right()[0]
        assert l_clock.get_left()[0] > head.get_right()[0] + 0.3, head.get_right()[0]

        FLASH = 1.6  # seconds of the run's clock: a screen's border flares when its check turns green
        # the two moments the narrator names, stamped on the screens they happen on
        by_green = sorted(PAR.stations.values(), key=lambda st: st.fixed)
        stamps = []
        for st, word, lasts in ((by_green[0], "first", 4.0), (by_green[-1], "last", 6.0)):
            words = line_txt(f"{word} green: {R.mmss(st.fixed)}", fs=16, color=MAIN_C, weight="BOLD")
            tag = VGroup(RoundedRectangle(width=W - 0.08, height=Screen.TITLE - 0.02, corner_radius=0.05)
                         .set_fill(BG, 1).set_stroke(MAIN_C, 2), words)
            words.move_to(tag[0])
            # over the screen's name, for a moment: the picture under it is what turned green
            tag.move_to(cells[st.n].back.get_top() + DOWN * Screen.TITLE / 2).set_z_index(8).set_opacity(0)
            assert words.width < W - 0.3
            stamps.append((tag, st.fixed, st.fixed + lasts))
        assert [R.mmss(st.fixed) for st in (by_green[0], by_green[-1])] == ["0:11", "0:32"]  # as the narrator says

        def tick(_):
            t = clock.t
            for n, c in cells.items():
                st = PAR.stations[n]
                c.tint(phase_at(st, t) if t > 0 else "idle")
                c.shot.mix = smooth01((t - st.fixed) / 0.9)
                since = t - st.fixed
                if 0 <= since < FLASH:
                    k = 1 - since / FLASH
                    c.rim.set_stroke(interpolate_color(ManimColor(PHASE_C[c.phase]), ManimColor("#FFFFFF"), k), 3.5 + 5 * k)
                    c.flared = True
                elif getattr(c, "flared", False):
                    c.flared = False
                    c.rim.set_stroke(PHASE_C[c.phase], 3.5)
            for tag, t0, t1 in stamps:
                tag.set_opacity(1.0 if t0 <= t < t1 else 0.0)

        # beat 1: twenty stations
        self.voice(vo[0])
        self.play(LaggedStart(*[FadeIn(cells[n], shift=UP * 0.12) for n in cells], lag_ratio=0.07), run_time=1.9)
        self.add(strips, *[tag for tag, _, _ in stamps])
        self.cue("twenty copies")
        self.play(LaggedStart(*[glow(cells[n].rim, READ_C, width=5, rt=0.7) for n in cells], lag_ratio=0.04),
                  run_time=1.4)
        self.cue("all at once")
        self.play(FadeIn(hud, shift=DOWN * 0.1), run_time=0.4)
        self.hold(ambient=self.pings(*[cells[n].rim for n in (1, 7, 13, 19)], color=READ_C))

        # beat 2: the screens; the clock starts
        self.voice(vo[1])
        self.play(LaggedStart(*[glow(cells[n].rim, INK, width=4, rt=0.5) for n in cells], lag_ratio=0.05),
                  run_time=self.span("where its bug", floor=1.0))
        for n in (2, 13, 8):
            self.play(glow(cells[n].rim, FAIL_C, width=6, rt=0.7), run_time=0.7)
        strips.add_updater(tick)
        self.cue("Watch them")
        self.play(clock.run(FIRST_GREEN - 1.6, self.time_left() + 0.3), rate_func=linear)

        # beat 3: the first check turns green
        self.voice(vo[2])
        self.play(clock.run(FIRST_GREEN + 0.9, self.time_left() + 0.2), rate_func=linear)

        # beat 4: gold at the gate, green on main
        self.voice(vo[3])
        self.play(clock.run(27.0, self.time_left() + 0.2), rate_func=linear)

        # beat 5: the last one; all on main; the cost
        self.voice(vo[4])
        self.play(clock.run(LAST_GREEN + 0.8, self.span("By forty-seven", floor=1.5)), rate_func=linear)
        self.play(clock.run(PAR.wall, self.span("Cost", floor=2.0)), rate_func=linear)
        self.play(FadeIn(l_cost, shift=DOWN * 0.1), FadeIn(r_cost, shift=DOWN * 0.1), run_time=0.4)
        self.hold(ambient=self.pings(*[cells[n].rim for n in cells], color=MAIN_C, every=1.5))
        strips.clear_updaters()
        strips.add_updater(lambda m: None)

        # beat 6: 3.6 times, not twenty
        self.voice(vo[5])
        k = 0.46
        self.play(wall.animate.scale(k, about_point=np.array([-6.65, 2.78, 0])), FadeOut(hud), FadeOut(l_cost),
                  FadeOut(r_cost), run_time=0.9)
        BX, unit = 0.3, 4.9 / SER.wall

        def bar(label, seconds, color, y):
            name = line_txt(label, fs=20, color=INK)
            b = RoundedRectangle(width=seconds * unit, height=0.42, corner_radius=0.06).set_fill(color, 0.9).set_stroke(width=0)
            put(name, BX, y + 0.42)
            b.move_to([BX + seconds * unit / 2, y, 0])
            val = line_txt(R.mmss(seconds), fs=26, color=color, font=MONO, weight="BOLD")
            put(val, b.get_right()[0] + 0.2, y)
            return VGroup(name, b, val)

        one_bar = bar("one ticket at a time", SER.wall, READ_C, 1.8)
        all_bar = bar("twenty at once", PAR.wall, MAIN_C, 0.65)
        times = line_txt(f"{R.SPEEDUP:.1f} times faster", fs=26, color=GOLD, weight="BOLD")
        put(times, all_bar[2].get_right()[0] + 0.45, 0.65)
        assert one_bar.get_right()[0] < 6.8, one_bar.get_right()[0]
        assert times.get_right()[0] < 6.85, times.get_right()[0]
        self.cue("three point six")
        self.play(FadeIn(one_bar[0]), GrowFromEdge(one_bar[1], LEFT), run_time=0.7)
        self.play(FadeIn(one_bar[2]), FadeIn(all_bar[0]), GrowFromEdge(all_bar[1], LEFT), run_time=0.6)
        # what both clocks leave out
        before = line_txt(f"not counted: {R.WARMUP['serial']:.0f} s and {R.WARMUP['parallel']:.0f} s before, to start the sessions",
                          fs=17, color=MUTED)
        put(before, BX, -0.22)
        assert before.get_right()[0] < 6.75, before.get_right()[0]
        self.play(FadeIn(all_bar[2]), FadeIn(times, shift=LEFT * 0.15), FadeIn(before), run_time=0.4)
        # twenty times faster would have been a twentieth of the one-at-a-time run
        ideal = SER.wall / 20
        mark = DashedLine([BX + ideal * unit, 0.65 + 0.34, 0], [BX + ideal * unit, 0.65 - 0.34, 0], dash_length=0.07)
        mark.set_stroke(INK, 3).set_z_index(4)
        would = line_txt(f"twenty times faster would be {R.mmss(ideal)}", fs=18, color=MUTED)
        put(would, BX, 0.14)
        self.cue("Not twenty", ambient=lambda rt: [Throb(times, rt, amp=0.06)])
        self.play(Create(mark), FadeIn(would, shift=UP * 0.1), run_time=0.5)
        self.hold(ambient=lambda rt: [Throb(would, rt, amp=0.04)])

        # beat 7: two reasons
        self.voice(vo[6])
        AX0, AX1, lim, YA = -4.6, 3.9, 35.0, -2.2
        ax = Line([AX0, YA, 0], [AX1, YA, 0]).set_stroke(FAINT, 2)
        xs = lambda s: AX0 + (AX1 - AX0) * s / lim  # noqa: E731
        ticks = VGroup(*[Line([xs(s), YA, 0], [xs(s), YA - 0.08, 0]).set_stroke(FAINT, 2) for s in range(0, 36, 5)])
        nums = VGroup(*[line_txt(f"{s} s", fs=16, color=MUTED).move_to([xs(s), YA - 0.3, 0]) for s in range(0, 36, 10)])
        title = line_txt("how long a station works on its ticket", fs=18, color=MUTED)
        put(title, AX0, -0.5)

        def swarm(run, y, color, label, mean, model):
            dots = VGroup(*[Line([xs(s.turns[0]["seconds"]), y - 0.2, 0], [xs(s.turns[0]["seconds"]), y + 0.2, 0])
                            .set_stroke(color, 4, opacity=0.85) for s in run.stations.values()])
            name = line_txt(label, fs=18, color=INK)
            put(name, -6.75, y)
            m = VGroup(line_txt(f"{mean:.0f} s on average", fs=18, color=color, weight="BOLD"),
                       line_txt(f"of which the model: {model:.1f} s", fs=16, color=MUTED)).arrange(DOWN, aligned_edge=LEFT, buff=0.0)
            put(m, AX1 + 0.35, y)
            return VGroup(dots, name, m)

        alone = swarm(SER, -1.0, READ_C, "alone", R.ALONE, R.MODEL_ALONE)
        crowd = swarm(PAR, -1.68, MAIN_C, "twenty at once", R.CROWD, R.MODEL_CROWD)
        assert alone[1].get_right()[0] < AX0 - 0.1 and crowd[1].get_right()[0] < AX0 - 0.1
        assert crowd[2].get_right()[0] < 6.8 and alone[2].get_bottom()[1] > crowd[2].get_top()[1] + 0.04
        assert max(s.turns[0]["seconds"] for s in PAR.stations.values()) < lim
        self.play(FadeIn(title), Create(ax), FadeIn(ticks), FadeIn(nums), run_time=0.6)
        self.cue("On one laptop")
        self.play(FadeIn(alone[1]), LaggedStart(*[Create(d) for d in alone[0]], lag_ratio=0.04), run_time=0.7)
        self.play(FadeIn(alone[2]), FadeIn(crowd[1]), LaggedStart(*[Create(d) for d in crowd[0]], lag_ratio=0.04),
                  run_time=0.8)
        self.play(FadeIn(crowd[2]), run_time=0.3)
        self.cue("come together", ambient=self.throb(crowd[2], amp=0.05))
        self.play(LaggedStart(*[glow(cells[n].rim, MAIN_C, width=5, rt=0.7) for n in cells], lag_ratio=0.03),
                  self.keep("Twenty stations on one laptop: 3.6 times faster, not twenty."), run_time=1.2)
        self.settle(ambient=self.pings(all_bar[1], color=GOLD))
        self.wipe()

    # ====================================================================== #
    # 4 · The gate
    # ====================================================================== #
    def scene_gate(self):
        self.chapter("4 · The gate", GATE_C, NOTES["gate"])
        vo = VO["gate"]
        count, button = HERO["fixed-click"]["count"], HERO["fixed-click"]["button"]

        # beat 1: the twenty patches, as pictures of their lines
        self.voice(vo[0])
        unit = 0.0285
        tiles = VGroup()
        gone = came = 0
        for n in sorted(T):
            minus, plus = PAR.changed_lines(PAR.patch(n))
            gone, came = gone + len(minus), came + len(plus)
            paths = re.findall(r"\+\+\+ b/(.*)", PAR.patch(n))
            assert len(paths) == 1, (n, paths)  # every change touches one file
            rows = VGroup(*[RoundedRectangle(width=max(0.12, len(s.strip()) * unit), height=0.07, corner_radius=0.03)
                            .set_stroke(width=0).set_fill(c, 0.9)
                            for c, lines in ((FAIL_C, minus), (MAIN_C, plus)) for s in lines])
            rows.arrange(DOWN, aligned_edge=LEFT, buff=0.035)
            assert paths[0].startswith("src/")  # the tile names the file inside src/
            name = VGroup(mono(f"#{n:02d}", fs=16, color=MUTED, weight="BOLD"),
                          code(paths[0][4:], INK)).arrange(RIGHT, buff=0.14)
            assert name.width < 2.5 - 0.28, (n, name.width)
            box = RoundedRectangle(width=2.5, height=1.14, corner_radius=0.08).set_fill(PANEL, 1).set_stroke(FAINT, 1.5)
            name.move_to(box.get_top() + DOWN * 0.22).align_to(box, LEFT).shift(RIGHT * 0.14)
            rows.next_to(name, DOWN, buff=0.12, aligned_edge=LEFT)
            assert rows.get_bottom()[1] > box.get_bottom()[1] + 0.05, (n, len(minus), len(plus))
            assert rows.get_right()[0] < box.get_right()[0] - 0.08, (n, rows.width)
            tile = VGroup(box, name, rows)
            tile.shift(np.array([((n - 1) % 5 - 2) * 2.7, 1.9 - ((n - 1) // 5) * 1.3, 0]) - box.get_center())
            tiles.add(tile)
        tally = VGroup(line_txt("twenty changes:", fs=20, color=INK),
                       line_txt(f"{gone} lines removed", fs=20, color=FAIL_C, weight="BOLD"),
                       line_txt(f"{came} lines added", fs=20, color=MAIN_C, weight="BOLD")).arrange(RIGHT, buff=0.3)
        align_baselines(*tally)
        tally.move_to([0, -2.9, 0])
        self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.1) for t in tiles], lag_ratio=0.05), run_time=1.6)
        self.play(FadeIn(tally, shift=UP * 0.1), run_time=0.4)
        self.cue("why trust", ambient=self.pings(*[t[0] for t in tiles[::3]], color=MUTED))
        self.play(LaggedStart(*[Indicate(t[2], color=GOLD, scale_factor=1.08) for t in tiles], lag_ratio=0.03), run_time=1.0)
        self.hold(ambient=self.pings(*[t[0] for t in tiles[1::3]], color=MUTED))

        # beat 2: the forty checks; the one of ticket 1, line by line, and the browser doing it
        self.voice(vo[1])
        self.play(FadeOut(tiles, shift=UP * 0.2), FadeOut(tally), run_time=0.45)
        table = {"await": KW, "page": FUNC, '"#/"': STR, '"#cart-count"': STR, '"1"': NUM,
                 "'[data-plant=\"monstera\"] .add-to-cart'": STR}
        panel, lines = code_panel([(0, s) for s in CHECK_BODY], table,
                                  title="checks/scenarios/catalog.mjs  ·  the check add-to-cart",
                                  fs=16, target_w=7.8, target_h=2.2, line_buff=0.22)
        panel.move_to([-6.75 + panel.width / 2, 2.55 - panel.height / 2, 0])
        WB = 13.5 - panel.width - 0.25
        assert WB > 4.6, WB
        br = Browser("hero-fixed-start", width=WB)
        br.move_to([6.75 - WB / 2, 2.55 - br.height / 2, 0])
        cur = Cursor().park(br.at(330, 330))  # near the button it is about to click
        suite = Suite(R.SUITE, R.TICKET_OF_CHECK, cell=0.36, gap=0.045, cols=20)
        suite.move_to([panel.get_x(), panel.get_bottom()[1] - 1.16, 0])
        was_green = [c for c in suite.ids if c not in R.TICKET_OF_CHECK]
        others = [c for c in suite.ids if c in R.TICKET_OF_CHECK and c != "add-to-cart"]
        own = suite.cells["add-to-cart"]
        ring = own.copy().set_fill(opacity=0).set_stroke(GATE_C, 4).scale(1.12)
        link = Line(ring.get_top(), [own.get_x(), panel.get_bottom()[1], 0]).set_stroke(GATE_C, 2.5)
        self.play(FadeIn(suite, shift=UP * 0.15), run_time=0.5)
        self.cue("This is the one", ambient=lambda rt: throbs([suite.cells[c] for c in suite.ids[::3]], rt, amp=0.1))
        self.play(Create(ring), Create(link), FadeIn(panel, shift=UP * 0.15), FadeIn(br, shift=LEFT * 0.2), run_time=0.6)
        # three short phrases, said in under a second each: the steps are as brisk
        self.cue("open the shop")
        self.focus(panel, lines, [0], rt=0.3)
        self.play(glow(br.rim, GOLD, rt=0.5), FadeIn(cur), run_time=0.5)
        self.cue("click the button")
        self.focus(panel, lines, [1], rt=0.25)
        self.play(cur.to(br.mid(button), rt=0.3))
        self.play(cur.click(), br.swap("hero-fixed-click"), run_time=0.3)
        self.cue("expect the cart")
        self.focus(panel, lines, [2], rt=0.25)
        lens = self.lens(br, "hero-fixed-click", count, MAIN_C, br.at(690, 225), size=(2.6, 1.18), span=132)
        self.play(FadeIn(lens), run_time=0.4)
        self.hold(ambient=lambda rt: [Throb(lens.rim, rt, amp=0.04)])

        # beat 3: the station's own check; then the gate's question
        self.voice(vo[2])
        self.play(FadeOut(lens), FadeOut(cur), FadeOut(self.hlrect), FadeOut(link), run_time=0.4)
        self.hlrect = None
        self.cue("its own check")
        self.play(suite.flip("add-to-cart", True), glow(own, INK, width=5, rt=0.6), run_time=0.6)
        g = PAR.stations[1].gates[0][2]
        assert g["total"] == 21 and g["passed"] == 21
        asked = line_txt(f"the gate runs {g['total']} checks: this one, and the {g['total'] - 1} that passed before",
                         fs=19, color=GATE_C)
        put(asked, suite.get_left()[0], suite.get_bottom()[1] - 0.34)
        assert asked.get_right()[0] < br.get_left()[0] + 0.6, asked.get_right()[0]
        self.cue("The gate then", ambient=self.throb(own, amp=0.12))
        self.play(FadeIn(asked, shift=UP * 0.1), run_time=0.4)
        self.cue("did anything else", ambient=lambda rt: [Throb(asked, rt, amp=0.03)])
        rings = VGroup(*[suite.cells[c].copy().set_fill(opacity=0).set_stroke(GATE_C, 3).scale(1.1) for c in was_green])
        self.play(LaggedStart(*[Create(r) for r in rings], lag_ratio=0.04),
                  *[suite.cells[c].animate.set_fill(opacity=0.25) for c in others],
                  *[suite.tags[c].animate.set_fill(opacity=0.35) for c in others], run_time=1.2)
        self.hold(ambient=lambda rt: throbs([ring, *rings], rt, amp=0.08))

        # beat 4: the gate runs them, in the factory's browser, from the factory's copy of the scripts
        self.voice(vo[3])
        farm = line_txt("the factory's browser", fs=19, color=GATE_C)
        farm.move_to([br.get_x(), br.get_bottom()[1] - 0.3, 0])
        copy = line_txt("the factory's own copy: no station can edit it", fs=19, color=GATE_C)
        put(copy, panel.get_left()[0] + 0.1, panel.get_bottom()[1] - 0.3)
        lock = VGroup(RoundedRectangle(width=0.3, height=0.24, corner_radius=0.04).set_fill(GATE_C, 1).set_stroke(width=0),
                      Arc(radius=0.1, start_angle=0, angle=PI).set_stroke(GATE_C, 4).shift(UP * 0.12))
        lock.move_to(panel.get_corner(UR) + LEFT * 0.4 + DOWN * 0.26).set_z_index(5)
        assert copy.get_bottom()[1] > suite.get_top()[1] + 0.12, (copy.get_bottom()[1], suite.get_top()[1])
        self.play(LaggedStart(*[Indicate(r, color=INK, scale_factor=1.3) for r in (ring, *rings)], lag_ratio=0.08),
                  run_time=self.span("the factory's browser", floor=1.2))
        self.play(FadeIn(farm, shift=UP * 0.1), glow(br.rim, GATE_C, rt=0.9), run_time=0.9)
        self.cue("own copy", ambient=self.pings(br.rim, color=GATE_C))
        self.play(FadeIn(copy, shift=UP * 0.1), FadeIn(lock, scale=1.6), glow(panel[0], GATE_C, rt=0.9), run_time=0.9)
        self.hold(ambient=lambda rt: [Throb(lock, rt, amp=0.2)])

        # beat 5: twenty changes, twenty passes
        self.voice(vo[4])
        order = sorted(PAR.stations.values(), key=lambda s: s.gates[0][1])
        chips = VGroup(*[mono(f"{s.n:02d}", fs=17, color=INK, weight="BOLD") for s in order]).arrange(RIGHT, buff=0.3)
        chips.move_to([0.75, -2.62, 0])
        marks = VGroup(*[make_tick(GATE_C, sw=4, scale=0.36).next_to(c, UP, buff=0.09) for c in chips])
        row_name = line_txt("at the gate:", fs=18, color=MUTED)
        put(row_name, -6.75, -2.62)
        assert row_name.get_right()[0] < chips.get_left()[0] - 0.2 and chips.get_right()[0] < 6.75
        assert marks.get_top()[1] < asked.get_bottom()[1] - 0.05 and marks.get_top()[1] < farm.get_bottom()[1] - 0.05
        self.play(FadeOut(rings), FadeOut(ring), FadeIn(row_name),
                  *[suite.cells[c].animate.set_fill(opacity=0.9) for c in others],
                  *[suite.tags[c].animate.set_fill(opacity=1.0) for c in others], run_time=0.5)
        self.play(LaggedStart(*[AnimationGroup(FadeIn(c, shift=UP * 0.1), suite.flip(T[s.n]["check"], True))
                                for c, s in zip(chips, order)], lag_ratio=0.08), run_time=1.6)
        self.play(LaggedStart(*[FadeIn(m, scale=1.6) for m in marks], lag_ratio=0.06),
                  self.keep("A station runs its own check. The gate runs every one that passed before."), run_time=1.3)
        self.settle(ambient=lambda rt: throbs(list(marks), rt, amp=0.15))
        self.wipe()

    # ====================================================================== #
    # 5 · Merge trains
    # ====================================================================== #
    def scene_trains(self):
        head = self.chapter("5 · Merge trains", GATE_C, NOTES["trains"])
        vo = VO["trains"]
        clock = Clock(0.0)
        X0, X1, span = -5.5, 6.45, 48.0
        xs = lambda s: X0 + (X1 - X0) * s / span  # noqa: E731
        order = sorted(PAR.stations.values(), key=lambda s: s.merged["order"])
        PITCH, Y0 = 0.222, 2.26
        rows, labels, slots = [], VGroup(), {}
        chart_c = dict(KIND_C, think=READ_C, wait="#6B5A2A", train="#414C66")
        for i, st in enumerate(order):
            y = Y0 - i * PITCH
            slot = Rectangle(width=X1 - X0, height=0.15, stroke_width=0, fill_opacity=0).move_to([(X0 + X1) / 2, y, 0])
            slots[st.n] = slot
            rows.append((slot, station_segments(st, until=span)))
            lab = mono(f"#{st.n:02d}", fs=16, color=MUTED, weight="BOLD")
            put(lab, -6.55, y)
            labels.add(lab)
        # the trains' own lane, above the stations: each train from the moment it is formed to
        # the moment main moves, and inside it the gate's run on the whole stack
        y_lane = Y0 + 0.3
        lane = Rectangle(width=X1 - X0, height=0.15, stroke_width=0, fill_opacity=0).move_to([(X0 + X1) / 2, y_lane, 0])
        rows.append((lane, [(tr["t0"], tr["t1"], "train") for tr in PAR.trains.values()]
                     + [(g0, g1, "gate") for tr in PAR.trains.values() for g0, g1, _ in tr["gates"]]))
        lane_name = line_txt("trains", fs=16, color=GATE_C)
        put(lane_name, -6.55, y_lane)
        chart = Strips(clock, rows, span=span, nib=0.04, z=3)
        chart.paint_colors = chart_c
        y_ax = Y0 - 20 * PITCH + 0.02
        axis = VGroup(Line([X0, y_ax, 0], [X1, y_ax, 0]).set_stroke(FAINT, 2),
                      *[Line([xs(s), y_ax, 0], [xs(s), y_ax - 0.07, 0]).set_stroke(FAINT, 2) for s in range(0, 49, 10)])
        nums = VGroup(*[line_txt(f"{s} s", fs=16, color=MUTED).move_to([xs(s), y_ax - 0.27, 0]) for s in range(0, 49, 10)])
        key = legend([("at work", READ_C), ("check", RUN_C), ("gate", GATE_C), ("waiting", chart_c["wait"]),
                      ("back at its station", EDIT_C), ("on main", MAIN_C)], buff=0.27)
        key.move_to([6.75 - key.width / 2, head[0].get_y(), 0])
        assert key.get_left()[0] > head.get_right()[0] + 0.3, (key.get_left()[0], head.get_right()[0])
        # a train reaches main: a line down the chart at that moment, with the train's number on top
        trains, train_no = VGroup(), VGroup()
        for no, tr in PAR.trains.items():
            x = xs(tr["t1"])
            line = Line([x, y_lane - 0.075, 0], [x, y_ax, 0]).set_stroke(GATE_C, 2.5, opacity=0.9)
            tag = mono(str(no), fs=16, color=GATE_C, weight="BOLD").move_to([x, y_lane + 0.25, 0])
            line.when = tag.when = tr["t1"]
            trains.add(line)
            train_no.add(tag)
        # the strip of checks, filling up as changes reach main
        suite = Suite(R.SUITE, R.TICKET_OF_CHECK, cell=0.33, gap=0.04, cols=20).move_to([-3.05, -3.02, 0])
        l_pass = line_txt("of 40 checks pass on main", fs=20, color=INK)
        state = {c: False for c in R.TICKET_OF_CHECK}
        landed = {st.n: False for st in order}
        r_pass = Digits(lambda: str(20 + sum(state.values())), suite.get_right()[0] + 0.4, 0, fs=28, color=MAIN_C)
        put(l_pass, r_pass.right("40") + 0.2, -3.02)
        r_pass.at_y = baseline_of(l_pass)

        def tick(_):
            t = clock.t
            for line in trains:
                line.set_stroke(opacity=0.9 if t >= line.when else 0.0)
            for tag in train_no:
                tag.set_opacity(1.0 if t >= tag.when else 0.0)
            for cid, n in R.TICKET_OF_CHECK.items():
                on = t >= PAR.stations[n].merged["t"]
                if on != state[cid]:
                    state[cid] = on
                    suite.paint(cid, on)
            for lab, st in zip(labels, order):  # a row's name turns green once its change is on main
                on = t >= st.merged["t"]
                if on != landed[st.n]:
                    landed[st.n] = on
                    lab.set_fill(MAIN_C if on else MUTED)

        for line in trains:
            line.set_stroke(opacity=0)
        for tag in train_no:
            tag.set_opacity(0)

        # beat 1: twenty changes at once
        self.voice(vo[0])
        self.play(FadeIn(labels), FadeIn(lane_name), Create(axis[0]), FadeIn(axis[1:]), FadeIn(nums), FadeIn(key),
                  FadeIn(suite), FadeIn(r_pass), FadeIn(l_pass), run_time=0.7)
        self.add(*slots.values(), lane, chart, trains, train_no)
        chart.add_updater(tick)
        self.play(clock.run(14.0, self.span("They have to", floor=2.0)), rate_func=linear)
        self.hold(ambient=lambda rt: [clock.run(15.5, rt)])

        # beat 2: merge trains
        self.voice(vo[1])
        self.play(clock.run(26.0, self.span("stacked", floor=2.0)), rate_func=linear)
        self.play(clock.run(35.38, self.time_left() + 0.2), rate_func=linear)

        # beat 3: the fourth train
        self.voice(vo[2])
        big = PAR.trains[4]
        ys = [slots[n].get_y() for n in big["cars"]]
        b0, b1 = xs(big["t0"]) + 0.06, xs(big["t1"]) + 0.18  # the train's own stretch of the clock
        brace = RoundedRectangle(width=b1 - b0, height=max(ys) - min(ys) + 0.3, corner_radius=0.08)
        brace.set_stroke(GATE_C, 3).set_fill(opacity=0).move_to([(b0 + b1) / 2, (max(ys) + min(ys)) / 2, 0])
        g4 = big["gates"][0][2]
        # its facts, beside it, in the part of the chart the clock has not reached
        fact = VGroup(line_txt("train 4", fs=20, color=GATE_C, weight="BOLD"),
                      line_txt(f"{len(big['cars'])} changes", fs=19, color=INK),
                      line_txt(f"{g4['total']} checks", fs=19, color=INK),
                      line_txt(f"{g4['seconds']:.1f} s", fs=19, color=INK),
                      line_txt(f"+{len(big['cars'])} commits", fs=19, color=MAIN_C)).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
        fact_box = plate(fact, pad_x=0.2, pad_y=0.14, op=1.0)
        fact_box.next_to(brace, RIGHT, buff=0.2).set_z_index(8)
        assert fact_box.get_right()[0] < 6.76, fact_box.get_right()[0]
        self.play(clock.run(big["t1"] + 0.05, self.span("twelve changes", floor=1.0)), rate_func=linear)
        self.play(Create(brace), FadeIn(fact_box[0]), FadeIn(fact[:2], shift=LEFT * 0.15), run_time=0.5)
        self.cue("Thirty-five checks", ambient=self.pings(brace, color=INK))
        self.play(FadeIn(fact[2], shift=LEFT * 0.15), run_time=0.3)
        self.cue("one point three")
        self.play(FadeIn(fact[3], shift=LEFT * 0.15), run_time=0.3)
        self.cue("main moved", ambient=self.pings(brace, color=INK))
        self.play(FadeIn(fact[4], shift=LEFT * 0.15),
                  LaggedStart(*[Indicate(labels[[s.n for s in order].index(n)], color=MAIN_C, scale_factor=1.25)
                                for n in big["cars"]], lag_ratio=0.08), run_time=1.0)
        self.hold(ambient=self.pings(brace, color=INK))

        def over_rows(body, color, first=1):
            """A panel over the chart whose edges fall between two rows: it hides whole rows,
            none in half, and nothing shows through it."""
            n = int(np.ceil((body.height + 0.44) / PITCH))
            box = RoundedRectangle(width=body.width + 0.6, height=n * PITCH - 0.04, corner_radius=0.1)
            box.set_fill(CODE_BG, 1.0).set_stroke(color, 2.5)
            box.move_to([-5.85 + box.width / 2, Y0 - (first - 0.5) * PITCH - 0.02 - box.height / 2, 0])
            body.move_to(box)
            assert box.get_right()[0] < xs(big["t1"]) - 0.05 and first + n < 19  # trains 4 to 6 and ticket 2's row stay in view
            return VGroup(box, body).set_z_index(10)

        # beat 4: ticket 2 does not fit
        self.voice(vo[3])
        two = PAR.stations[2]
        self.play(FadeOut(brace), FadeOut(fact_box), run_time=0.3)
        self.play(clock.run(PAR.trains[5]["t1"] + 0.05, self.span("ticket two", floor=0.8)), rate_func=linear)
        nope = make_cross(FAIL_C, sw=5, scale=0.5).move_to([xs(two.refused["t"]), slots[2].get_y() - 0.02, 0]).set_z_index(9)
        assert order[-1].n == 2  # the last row of the chart is ticket 2's
        hl2 = RoundedRectangle(width=X1 + 0.12 + 6.66, height=PITCH + 0.05, corner_radius=0.05)
        hl2.set_stroke(FAIL_C, 2.5).set_fill(opacity=0).move_to([(X1 + 0.12 - 6.66) / 2, slots[2].get_y(), 0]).set_z_index(9)
        label16 = labels[[s.n for s in order].index(16)]
        self.play(FadeIn(nope, scale=1.6), Create(hl2), run_time=0.4)
        # the hunk as git wrote it: main's side (ticket 16 changed its second line), then ticket 2's
        # side, in which the first line is gone and the second is as it was
        assert "subtotalLabel" in HUNK[1] and ">=" in HUNK[2] and HUNK[3].startswith("=======") and "> FREE" in HUNK[4]
        assert HUNK[1].strip() in PAR.changed_lines(PAR.patch(2))[0][0] and ">=" in PAR.changed_lines(PAR.patch(16))[1][0]
        hunk = VGroup(*[code(s if s.startswith(("<", "=", ">")) else s.strip(),
                             MUTED if s.startswith(("<", "=", ">")) else INK) for s in HUNK])
        hunk.arrange(DOWN, aligned_edge=LEFT, buff=0.07)
        for k in (1, 2, 4):
            hunk[k].shift(RIGHT * 0.3)
        hunk[1].set_color(AMBER)
        hunk[2].set_color(MAIN_C)
        hunk[4].set_color(MUTED)
        tag02 = mono("#02 removes it", fs=16, color=AMBER, weight="BOLD").next_to(hunk[1], RIGHT, buff=0.3)
        tag16 = mono("#16's change", fs=16, color=MAIN_C, weight="BOLD").next_to(hunk[2], RIGHT, buff=0.3)
        lines_ = VGroup(hunk, tag02, tag16)
        title = VGroup(code("src/cart.js", INK), line_txt("two changes, one line apart", fs=17, color=MUTED)).arrange(RIGHT, buff=0.3)
        body = VGroup(title, lines_).arrange(DOWN, aligned_edge=LEFT, buff=0.16)
        panel = over_rows(body, FAIL_C)
        box = panel[0]
        tag16.set_opacity(0)  # it comes on its word
        self.cue("removed a line", ambient=self.pings(hl2, color=INK, every=1.0))
        self.play(FadeIn(panel, shift=UP * 0.15), run_time=0.5)
        tag16.set_opacity(0)
        self.cue("ticket sixteen", ambient=lambda rt: [Throb(tag02, rt, amp=0.08)])
        self.play(tag16.animate.set_opacity(1), Indicate(hunk[2], color=MAIN_C, scale_factor=1.04),
                  Indicate(label16, color=INK, scale_factor=1.5), run_time=0.8)
        self.hold(ambient=lambda rt: [Throb(tag16, rt, amp=0.1), Throb(label16, rt, amp=0.2)])

        # beat 5: back to its station, and the next train
        self.voice(vo[4])
        res = [t for t in two.turns if t["kind"] == "resolve"][0]
        self.play(clock.run(two.conflict["t"] + 1.2, self.span("combined", floor=0.8)), rate_func=linear)
        keep_line = code(HUNK[2].strip(), MAIN_C)
        said = VGroup(*[line_txt(s, fs=17, color=INK) for s in wrap(RESOLVED, 78)]).arrange(DOWN, aligned_edge=LEFT, buff=0.03)
        who = line_txt(f"station 2, {res['seconds']:.1f} s later", fs=16, color=AMBER)
        title2 = VGroup(code("src/cart.js", INK), line_txt("what station 2 kept", fs=17, color=MUTED)).arrange(RIGHT, buff=0.3)
        body2 = VGroup(title2, keep_line, said, who).arrange(DOWN, aligned_edge=LEFT, buff=0.14)
        body2.add(Rectangle(width=body.width, height=0.01, stroke_width=0, fill_opacity=0).align_to(body2, UL))  # as wide as the hunk's panel
        panel2 = over_rows(body2, AMBER)
        box2 = panel2[0]
        self.play(FadeOut(panel, run_time=0.3), Succession(Wait(0.3), FadeIn(panel2, run_time=0.4)),
                  clock.run(res["t"], 0.7))
        self.cue("caught the next", ambient=self.pings(box2, color=INK))
        self.play(FadeOut(hl2), FadeOut(nope), clock.run(PAR.wall + 0.3, 1.0), run_time=1.0)
        self.hold(ambient=self.pings(box2, color=INK))

        # beat 6: forty of forty
        self.voice(vo[5])
        self.play(FadeOut(panel2, run_time=0.4),
                  LaggedStart(*[glow(suite.cells[c], INK, width=4, rt=0.6) for c in suite.ids], lag_ratio=0.02),
                  run_time=1.3)
        self.settle(ambient=lambda rt: throbs([suite.cells[c] for c in suite.ids[::3]], rt, amp=0.12))
        self.wipe()

    # ====================================================================== #
    # 6 · What the checks cannot see
    # ====================================================================== #
    def scene_limits(self):
        self.chapter("6 · What is left for people", EDIT_C, NOTES["limits"])
        vo = VO["limits"]
        CW, WB = 6.6, 6.7
        XL, XR = -6.75 + CW / 2, 6.75 - CW / 2
        ex = EXT.tickets
        assert all(ex[n]["check"] is None for n in (21, 22))  # "check: none"

        def ticket(n, x):
            """The ticket, with its fields on the last row: its check, and what became of it."""
            t = ex[n]
            none = VGroup(code("check:", MUTED), code("none", FAIL_C)).arrange(RIGHT, buff=0.14)
            card = ticket_card(n, t["title"], wrap(t["body"], 60), width=CW, color=EDIT_C, body_fs=16, foot=none)
            assert card.width < CW + 0.02, (n, card.width)
            card.move_to([x, 2.6 - card.height / 2, 0])
            card.status = {}
            for word, c in (("open", MUTED), ("merged", MAIN_C), ("not merged", EDIT_C)):
                st = VGroup(code("status:", MUTED), code(word, c)).arrange(RIGHT, buff=0.14)
                put(st, card.box.get_right()[0] - 0.25 - st.width, none.get_y())
                card.status[word] = st
            card.add(card.status["open"])
            return card

        def strip_under(card):
            """The forty checks, under a ticket."""
            m = Suite(R.SUITE, {}, cell=0.25, gap=0.04, cols=20)
            put(m, card.box.get_left()[0] + 0.03, card.get_bottom()[1] - 0.16 - m.height / 2)
            return m

        def window(br, x, y, w, rt=0.9):
            """The page fills the window from (x, y), w CSS pixels wide: a zoom, without a camera."""
            return Tween(br.shot, run_time=rt, **br.shot.window(x, y, w))

        # beat 1: one of the twenty: a fix that does what its check asks, and no more
        self.voice(vo[0])
        LW = 8.6
        t18 = T[18]
        foot18 = VGroup(code("check:", MUTED), code(t18["check"], MAIN_C)).arrange(RIGHT, buff=0.14)
        card18 = ticket_card(18, t18["title"], wrap(t18["body"], 72), width=LW, body_fs=16, foot=foot18)
        assert card18.width < LW + 0.02, card18.width
        card18.move_to([-6.75 + LW / 2, 2.6 - card18.height / 2, 0])
        status18 = VGroup(code("status:", MUTED), code("merged", MAIN_C)).arrange(RIGHT, buff=0.14)
        put(status18, card18.box.get_right()[0] - 0.25 - status18.width, foot18.get_y())
        card18.add(status18)
        steps18 = [code(ln.replace("await page.", "").rstrip(";"), INK) for ln in R.CHECK18[1:]]
        check18 = log_card("check", steps18, RUN_C, LW, gutter=1.15)
        fix18 = log_card("fix", [code("- " + R.FIX18[0], FAIL_C), code("+ " + R.FIX18[1], MAIN_C)], EDIT_C, LW, gutter=1.15)
        y = card18.get_bottom()[1] - 0.16
        for c in (check18, fix18):
            c.shift([card18.box.get_x() - c.box.get_x(), y - c.box.get_top()[1], 0])
            y = c.box.get_bottom()[1] - 0.14
            assert c.body.get_right()[0] < c.box.get_right()[0] - 0.1, c.body.get_right()[0]
        ok18 = make_tick(MAIN_C, sw=5, scale=0.6).move_to([check18.box.get_right()[0] - 0.4, check18.box.get_y(), 0])
        all40 = Suite(R.SUITE, {}, cell=0.25, gap=0.04, cols=20)
        put(all40, card18.box.get_left()[0] + 0.03, y - 0.1 - all40.height / 2)
        none40 = line_txt("40 of 40 pass", fs=20, color=MAIN_C, weight="BOLD")
        put(none40, all40.get_right()[0] + 0.3, all40.get_y())
        assert none40.get_right()[0] < card18.box.get_right()[0] and all40.get_bottom()[1] > -2.95
        # the two addresses, typed into the fixed shop
        SW18 = 13.5 - LW - 0.3
        SH18 = SW18 / 2.08

        def typed(a, b, y_top):
            slot = slot_rect(SW18, SH18).move_to([6.75 - SW18 / 2, y_top - SH18 / 2, 0])
            shot = Shot(slot, a, b, radii=(0.08,) * 4)
            edge = RoundedRectangle(width=SW18, height=SH18, corner_radius=0.08).move_to(slot)
            edge.set_stroke(FAINT, 2.5).set_fill(opacity=0)
            g = Group(slot, shot, edge)
            g.shot, g.edge = shot, edge
            return g

        with_no_at = typed("18-before", "18-after", 2.6)
        say_a0 = line_txt("no @ in the address: no error", fs=18, color=FAIL_C)
        say_a1 = line_txt("no @ in the address: the error shows", fs=18, color=MAIN_C)
        for m in (say_a0, say_a1):
            put(m, with_no_at.edge.get_left()[0] + 0.05, with_no_at.edge.get_bottom()[1] - 0.26)
        at_dot = typed("18-atdot", None, say_a0.get_bottom()[1] - 0.2)
        say_b = line_txt("an @ and a dot, nothing else: no error", fs=18, color=EDIT_C)
        put(say_b, at_dot.edge.get_left()[0] + 0.05, at_dot.edge.get_bottom()[1] - 0.26)
        assert say_b.get_bottom()[1] > -2.98 and max(say_a1.get_right()[0], say_b.get_right()[0]) < 6.76
        self.play(FadeIn(card18, shift=UP * 0.15), run_time=0.5)
        self.cue("Checkout accepted", ambient=self.pings(card18.box, color=INK))
        self.play(FadeIn(with_no_at, shift=LEFT * 0.15), FadeIn(say_a0), FadeIn(check18, shift=UP * 0.1), run_time=0.6)
        self.cue("The fix asks", ambient=self.pings(with_no_at.edge, color=INK))
        self.play(FadeIn(fix18, shift=UP * 0.1), run_time=0.5)
        self.cue("its check turns", ambient=self.pings(fix18.box, color=INK))
        self.play(Tween(with_no_at.shot, mix=1.0, run_time=0.6), with_no_at.edge.animate.set_stroke(MAIN_C, 3.5),
                  FadeOut(say_a0, run_time=0.25), Succession(Wait(0.25), FadeIn(say_a1, run_time=0.35)),
                  FadeIn(ok18, scale=1.5), run_time=0.6)
        self.cue("But an at sign", ambient=self.pings(with_no_at.edge, color=INK))
        self.play(FadeIn(at_dot, shift=LEFT * 0.15), FadeIn(say_b), at_dot.edge.animate.set_stroke(EDIT_C, 3.5), run_time=0.6)
        self.cue("No check says", ambient=self.pings(at_dot.edge, color=INK))
        self.play(LaggedStart(*[FadeIn(all40.cells[c], scale=0.6) for c in all40.ids], lag_ratio=0.02),
                  FadeIn(none40, shift=LEFT * 0.1), run_time=0.8)
        self.add(all40)
        self.hold(ambient=self.pings(at_dot.edge, color=INK))

        # beat 2: two more tickets
        self.voice(vo[1])
        first = Group(card18, check18, fix18, ok18, all40, none40, with_no_at, say_a1, at_dot, say_b)
        self.play(FadeOut(first, shift=UP * 0.15), run_time=0.45)
        pop, comma0 = ticket(21, XL), ticket(22, XR)
        self.cue("Two more")
        self.play(FadeIn(pop, shift=UP * 0.15), FadeIn(comma0, shift=UP * 0.15), run_time=0.6)
        self.hold(ambient=self.pings(pop.box, comma0.box, color=INK))

        # beat 2: "make it pop": the checkout page, and what the station did to its button
        self.voice(vo[2])
        br = Browser("21-before-page", width=WB)  # one window for both tickets: first the checkout page
        br.move_to([6.75 - WB / 2, 2.6 - br.height / 2, 0])
        pay = R.SHOTS["tickets"]["21"]["rects"]["pay"]
        w21 = pay["width"] + 2 * pay["x"]  # the button, with the page's margin on both sides
        h21 = w21 * PAGE_H / PAGE_W
        y21 = min(PAGE_H - h21, pay["y"] + pay["height"] / 2 - 0.55 * h21)
        self.play(FadeOut(comma0, shift=RIGHT * 0.3), run_time=0.3)
        self.play(FadeIn(br, shift=LEFT * 0.2), run_time=0.5)
        self.cue("make the pay")
        self.play(window(br, 0, y21, w21), run_time=0.9)
        self.cue("No check says", ambient=self.pings(br.rim, color=INK))
        self.play(Indicate(pop.foot, color=FAIL_C, scale_factor=1.2), run_time=0.8)
        self.cue("The station made", ambient=self.throb(pop.foot, amp=0.08))
        self.play(br.swap("21-after-page", rt=0.9), br.rim.animate.set_stroke(EDIT_C, 3.5), run_time=0.9)
        self.hold(ambient=self.pings(br.rim, color=INK))

        # beat 3: forty of forty, so it merged; its own caveat
        self.voice(vo[3])
        g21 = R.POP.gates[0][2]
        assert g21["passed"] == g21["total"] == 40
        strip21 = strip_under(pop)
        verdict = line_txt(f"the gate: {g21['passed']} of {g21['total']} checks pass", fs=19, color=GATE_C)
        put(verdict, strip21.get_left()[0], strip21.get_bottom()[1] - 0.32)
        said = quote_card(wrap("“" + POP_WORDS + "”", 58), "station 21, in its report", EDIT_C, CW, fs=18, pad=0.3)
        said.move_to([XL, verdict.get_bottom()[1] - 0.2 - said.height / 2, 0])
        self.cue("All forty")
        self.play(LaggedStart(*[FadeIn(strip21.cells[c], scale=0.6) for c in strip21.ids], lag_ratio=0.02), run_time=0.7)
        self.add(strip21)
        self.play(FadeIn(verdict, shift=UP * 0.08), run_time=0.3)
        self.cue("so it merged")
        self.play(FadeOut(pop.status["open"], run_time=0.2), FadeIn(pop.status["merged"], shift=UP * 0.08),
                  br.rim.animate.set_stroke(MAIN_C, 3.5), run_time=0.45)
        self.cue("Its own report", ambient=self.throb(pop.status["merged"], amp=0.08))
        self.play(FadeIn(said, shift=UP * 0.12), run_time=0.5)
        self.hold(ambient=self.pings(said.box, color=INK))

        # beat 4: "a comma": the cart, the edit the station tried, and the five checks it broke
        self.voice(vo[4])
        comma = ticket(22, XL)
        totals = R.SHOTS["tickets"]["22"]["rects"]["totals"]
        w22 = 400  # the lower part of the cart's drawer: its totals
        h22 = w22 * PAGE_H / PAGE_W
        assert totals["x"] > PAGE_W - w22 + 15 and totals["y"] > PAGE_H - h22 + 40
        left21 = Group(pop, pop.status["merged"], strip21, verdict, said)
        # the same window now shows the shop with a cart open (the final main branch)
        self.play(FadeOut(left21, shift=LEFT * 0.3), br.swap("22-before-page", rt=0.5), window(br, 0, 0, PAGE_W, rt=0.5),
                  br.rim.animate.set_stroke(FAINT, 2), run_time=0.5)
        self.play(FadeIn(comma, shift=RIGHT * 0.2), run_time=0.35)
        self.cue("show prices")
        self.play(window(br, PAGE_W - w22, PAGE_H - h22, w22), run_time=0.9)
        self.cue("The station tried", ambient=self.pings(br.rim, color=INK))
        self.play(br.swap("22-tried-page", rt=0.7), br.rim.animate.set_stroke(EDIT_C, 3.5), run_time=0.7)
        strip22 = strip_under(comma)
        fails = [c for c, _ in R.COMMA_FAILS]
        names = VGroup(*[code(c, FAIL_C) for c in fails])
        x0, y0 = strip22.get_left()[0], strip22.get_bottom()[1] - 0.3
        x, y = x0, y0
        for m in names:  # the five names, on as many lines as the column needs
            if x + m.width > XL + CW / 2 - 0.1:
                x, y = x0, y - 0.31
            put(m, x, y)
            x += m.width + 0.32
        err = dict(R.COMMA_FAILS)["subtotal"]  # the one the page shows: the cart's subtotal
        m = re.match(r'expected #row-subtotal \.value to read ("[^"]+"), got ("[^"]+")$', err)
        assert m and m.group(2) == m.group(1).replace(".", ",")  # a point was expected, a comma came
        eg = VGroup(code("subtotal:", FAIL_C), code("expected", MUTED), code(m.group(1), MAIN_C),
                    code("got", MUTED), code(m.group(2), FAIL_C)).arrange(RIGHT, buff=0.16)
        put(eg, x0, y - 0.45)
        said2 = quote_card(wrap("“" + COMMA_WORDS + " …”", 50), "station 22, in its report", EDIT_C, CW, fs=18, pad=0.3)
        said2.move_to([XL, eg.get_bottom()[1] - 0.22 - said2.height / 2, 0])
        assert said2.get_bottom()[1] > -3.0, said2.get_bottom()[1]
        for q in (said, said2):  # the words stay inside their card
            assert q[2].get_right()[0] < q.box.get_right()[0] - 0.15, q[2].get_right()[0]
        assert max(m_.get_right()[0] for m_ in (*names, eg)) < XL + CW / 2
        self.cue("five checks failed", ambient=self.pings(br.rim, color=INK))
        self.play(FadeIn(strip22, shift=UP * 0.1), run_time=0.35)
        self.play(LaggedStart(*[strip22.flip(c, False) for c in fails], lag_ratio=0.12),
                  LaggedStart(*[FadeIn(n_, shift=UP * 0.06) for n_ in names], lag_ratio=0.12), run_time=0.9)
        self.cue("because they expect")
        self.play(FadeIn(eg, shift=UP * 0.06), run_time=0.4)
        self.hold(ambient=lambda rt: throbs([strip22.cells[c] for c in fails], rt, amp=0.14))

        # beat 5: it took its change back, and wrote who must decide
        self.voice(vo[5])
        self.cue("took its change")
        self.play(br.swap("22-before-page", rt=0.7), br.rim.animate.set_stroke(FAINT, 2),
                  LaggedStart(*[strip22.flip(c, True) for c in fails], lag_ratio=0.1),
                  names.animate.set_opacity(0.45), eg.animate.set_opacity(0.45),
                  FadeOut(comma.status["open"], run_time=0.2), FadeIn(comma.status["not merged"], shift=UP * 0.08),
                  run_time=0.8)
        self.cue("and wrote", ambient=self.throb(comma.status["not merged"], amp=0.08))
        self.play(FadeIn(said2, shift=UP * 0.12), run_time=0.5)
        self.hold(ambient=self.pings(said2.box, color=INK))

        # beat 6: what a factory leaves to people; the study
        self.voice(vo[6])
        left22 = Group(comma, comma.status["not merged"], strip22, names, eg, said2)
        self.play(FadeOut(left22, shift=LEFT * 0.3), FadeOut(br), run_time=0.5)
        CELL, GAP = 0.34, 0.045
        big = Suite(R.SUITE, {}, cell=CELL, gap=GAP, cols=20)
        put(big, -6.75, 2.2)
        # tickets 21 and 22 have no check: two cells that nobody has written, at the end of the strip
        unwritten = VGroup()
        for k, n in enumerate((21, 22)):
            at = [big.cells[big.ids[19]].get_x() + CELL + GAP, big.cells[big.ids[20 * k]].get_y(), 0]
            cell = DashedVMobject(RoundedRectangle(width=CELL - 0.06, height=CELL - 0.06, corner_radius=0.06), num_dashes=16)
            cell.set_stroke(EDIT_C, 2.5).move_to(at)
            unwritten.add(VGroup(cell, mono(str(n), fs=16, color=EDIT_C, weight="BOLD").move_to(at)))
        what = VGroup(line_txt("what the shop should do,", fs=22, color=INK),
                      line_txt("written down as forty checks", fs=22, color=INK)).arrange(DOWN, aligned_edge=LEFT, buff=0.04)
        put(what, unwritten.get_right()[0] + 0.4, 2.2)
        assert what.get_right()[0] < 6.75, what.get_right()[0]
        # what the two tickets left open, each beside the page it is about
        asks, thumbs = VGroup(), Group()
        views = ((21, "what should “pop” look like?", "21-after-page", (0, y21, w21)),
                 (22, "a comma, or a point?", "22-tried-page", (PAGE_W - w22, PAGE_H - h22, w22)))
        for k, (n, ask, name, win) in enumerate(views):
            y = 0.5 - k * 1.85
            slot = slot_rect(2.4, 1.6).move_to([-6.75 + 1.2, y, 0])
            shot = Shot(slot, name, radii=(0.08,) * 4)
            for key, v in shot.window(*win).items():
                setattr(shot, key, v)
            edge = RoundedRectangle(width=2.4, height=1.6, corner_radius=0.08).move_to(slot)
            edge.set_stroke(FAINT, 2).set_fill(opacity=0)
            thumbs.add(Group(slot, shot, edge))
            num = mono(f"#{n}", fs=22, color=EDIT_C, weight="BOLD")
            text = line_txt(ask, fs=24, color=INK)
            put(num, slot.get_right()[0] + 0.4, y)
            put(text, num.get_right()[0] + 0.3, y)
            asks.add(VGroup(num, text))
        assert thumbs.get_top()[1] < big.get_bottom()[1] - 0.3 and thumbs.get_bottom()[1] > -2.95
        self.play(FadeIn(what, shift=UP * 0.1), LaggedStart(*[FadeIn(big.cells[c], scale=0.6) for c in big.ids],
                                                            lag_ratio=0.03), run_time=self.span("deciding what", floor=1.0))
        self.add(big)
        self.play(LaggedStart(*[AnimationGroup(FadeIn(t, shift=RIGHT * 0.15), FadeIn(a, shift=RIGHT * 0.15))
                                for t, a in zip(thumbs, asks)], lag_ratio=0.5), run_time=1.0)
        self.cue("writing it down", ambient=lambda rt: throbs([a[0] for a in asks], rt, amp=0.1))
        self.play(*[Create(u[0]) for u in unwritten],
                  *[ReplacementTransform(a[0].copy(), u[1]) for a, u in zip(asks, unwritten)], run_time=0.8)
        self.play(LaggedStart(*[glow(big.cells[c], INK, width=4, rt=0.5) for c in big.ids], lag_ratio=0.04),
                  run_time=self.span("in a Harvard", floor=1.0))

        # the study's three numbers, as bars on one scale
        PW, P_TOP = 11.6, 1.55
        X_LAB, X_BAR, UNIT = -1.6, -1.35, 0.055
        head = line_txt("After a company adopts AI coding agents", fs=20, color=INK, weight="BOLD")
        put(head, -PW / 2 + 0.3, P_TOP - 0.42)
        rows = VGroup()
        for i, (label, pct, color, note) in enumerate(STUDY_ROWS):
            y = P_TOP - 1.0 - i * 0.43
            name = line_txt(label, fs=18, color=INK)
            put(name, X_LAB - name.width, y)
            bar = RoundedRectangle(width=pct * UNIT, height=0.3, corner_radius=0.05).set_fill(color, 0.9).set_stroke(width=0)
            bar.move_to([X_BAR + pct * UNIT / 2, y, 0])
            val = line_txt(f"+{pct:.1f}%", fs=22, color=color, font=MONO, weight="BOLD")
            put(val, bar.get_right()[0] + 0.2, y)
            row = VGroup(name, bar, val)
            if note:
                extra = line_txt(note, fs=16, color=MUTED)
                put(extra, val.get_right()[0] + 0.25, y)
                align_baselines(val, extra)
                row.add(extra)
            assert name.get_left()[0] > -PW / 2 + 0.25 and row.get_right()[0] < PW / 2 - 0.25, (label, row.get_right()[0])
            rows.add(row)
        words = line_txt("“" + STUDY_WORDS + "”", fs=18, color=INK)
        put(words, -PW / 2 + 0.3, rows.get_bottom()[1] - 0.36)
        src = line_txt(STUDY_SOURCE, fs=16, color=READ_C)
        put(src, -PW / 2 + 0.3, words.get_bottom()[1] - 0.2)
        assert src.get_right()[0] < PW / 2 - 0.25, src.get_right()[0]
        frame = RoundedRectangle(width=PW, height=P_TOP - src.get_bottom()[1] + 0.22, corner_radius=0.12)
        frame.set_fill(PANEL, 1).set_stroke(READ_C, 2).move_to([0, (P_TOP + src.get_bottom()[1] - 0.22) / 2, 0])
        self.play(FadeOut(asks, shift=DOWN * 0.1), FadeOut(thumbs, shift=DOWN * 0.1), run_time=0.3)
        self.play(FadeIn(frame), FadeIn(head, shift=UP * 0.08), FadeIn(src), run_time=0.5)
        self.cue("six hundred")
        self.play(Indicate(src, color=INK, scale_factor=1.04), run_time=0.8)
        self.play(LaggedStart(*[FadeIn(row[0], shift=RIGHT * 0.1) for row in rows], lag_ratio=0.5),
                  run_time=self.span("AI agents added", floor=0.8))
        for row in rows[:2]:
            self.play(GrowFromEdge(row[1], LEFT), FadeIn(row[2:], shift=RIGHT * 0.1), run_time=0.6)
        self.cue("code review became", ambient=lambda rt: [Throb(rows[0][2], rt, amp=0.06), Throb(rows[1][2], rt, amp=0.06)])
        self.play(GrowFromEdge(rows[2][1], LEFT), FadeIn(rows[2][2:], shift=RIGHT * 0.1),
                  FadeIn(words, shift=UP * 0.08), run_time=0.7)
        self.hold(ambient=lambda rt: [Throb(rows[2][2], rt, amp=0.08)])

        # beat 7: 1968
        self.voice(vo[7])
        old = quote_card(["“" + MCILROY + "”"],
                         "M. D. McIlroy, NATO conference on software engineering, Garmisch, October 1968", GOLD, PW, fs=19,
                         pad=0.3)
        old.move_to([0, frame.get_bottom()[1] - 0.2 - old.height / 2, 0])
        assert old.get_bottom()[1] > -2.95, old.get_bottom()[1]
        said_ = old[2][0]  # the sentence itself: a marker runs over it as it is said
        marker = Rectangle(width=said_.width + 0.12, height=said_.height + 0.04, stroke_width=0).set_fill(GOLD, 0.22)
        marker.move_to(said_).set_z_index(1)
        self.cue("Doug McIlroy", ambient=self.pings(frame, color=INK))
        self.play(FadeIn(old, shift=UP * 0.12), run_time=0.5)
        self.cue("it would be")
        self.play(GrowFromEdge(marker, LEFT), run_time=self.span("They have started", floor=1.5), rate_func=linear)
        self.play(self.keep("The checks are the specification. Someone has to write it."),
                  LaggedStart(*[glow(big.cells[c], INK, width=4, rt=0.5) for c in big.ids], lag_ratio=0.03), run_time=1.3)
        self.settle(ambient=lambda rt: throbs([u[0] for u in unwritten] + [big.cells[c] for c in big.ids[::4]], rt, amp=0.12))
        self.wipe()


class _Flat(_Common, Scene):
    def __init__(self, **kw):
        kw.setdefault("camera_class", PainterCamera)
        super().__init__(**kw)


class Intro(_Flat):
    def construct(self):
        self.over_card(INTRO_VO)
        self.play_intro()


class Tickets(_Flat):
    def construct(self):
        self.scene_tickets()


class Station(_Flat):
    def construct(self):
        self.scene_station()


class Wall(_Flat):
    def construct(self):
        self.scene_wall()


class Gate(_Flat):
    def construct(self):
        self.scene_gate()


class Trains(_Flat):
    def construct(self):
        self.scene_trains()


class Limits(_Flat):
    def construct(self):
        self.scene_limits()


class Outro(_Flat):
    def construct(self):
        self.play_outro()


class SoftwareFactoryFilm(_Flat):
    def construct(self):
        self.play_all()
