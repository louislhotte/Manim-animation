"""The Event Loop: how one thread serves a thousand requests.

A short film made to be narrated (``voice`` / ``cue``): timelines and the loop's own
diagram carry it, each scene keeps one caption, its takeaway. Every time on screen was
measured on one real Node server and its database, two processes on one machine
(``data/bake.mjs``): each request does a fraction of a millisecond of work, sends one
query to the database (which replies after 100 ms), and answers "ok".

STORYBOARD (question | hero visual | what moves | takeaway)

    1 waiting   why an event loop?        a timeline in ms: the thread, and requests
                | one request: two slivers of work around 100 ms of waiting; three
                requests to a server whose thread waits along (about 100, 200, 300 ms,
                one after the other); the same three on an event loop (all about 100);
                a playhead draws each run as it happened
                | "Waiting doesn't need the thread."
    2 loop      what is it?               the loop's diagram: the server's code, the
                call stack, the operating system watching sockets, the queue, the
                wheel, the loop in three lines
                | request 1 arrives, joins the queue, the wheel turns it onto the stack,
                its code lights, it turns into a query that flies to the OS, the stack
                empties; requests 2 and 3 do the same; the server clock runs, the three
                waits fill, three replies join the queue and run one at a time, each
                sending "ok"
                | "Wait for events. Run their callbacks. Repeat."
    3 order     what runs next?           order.js, the stack, Node's timers, the
                promise callbacks, the terminal
                | the script runs top to bottom (A, timer, promise, D), the stack
                empties, C runs before the loop moves on, then the wheel comes round to
                the timers: B; Node's real output fills in: A D C B
                | "First the running code, then promises, then the loop."
    4 block     the one rule              the timeline again, with a fourth request
                that computes for 300 ms
                | the red bar holds the thread; the three replies are in at about 100
                and wait until it is done: about +200 ms each
                | "A callback that runs long stalls everyone."
    5 scale     why it matters            1,000 cells, one per request, lit at their
                measured answer times; a clock; two bars (a fifth of a second against
                100 s)
                | the clock runs, nothing lights until about 100 ms, then all 1,000
                | "Don't wait: let the loop wait for you."

Persistent motif: requests 1, 2 and 3 (green, lilac, amber) and the thread (gold) in
scenes 1, 2 and 4; the stack and the wheel in scenes 2 and 3.

Data: ``data/loop.json`` (``node data/bake.mjs``, which asserts the story; after a new
bake, say the voice again: two lines quote its numbers).
Scenes render alone (``./render.sh loop --quick --check``) or stitched
(``./render.sh --stitch``). Pacing: ``EL_VOICE=0`` (pace for a reader at ``EL_WPS``),
``EL_QUICK``.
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

from kit import *  # noqa: F403

F = json.loads((HERE / "data" / "loop.json").read_text())
VOICE = load_voice(HERE / "narration" / "voice.json", "EL")
LAST = round(F["many"]["last_ms"])  # 1,000 requests answered by then (ms)


def log(run, rid, kind):
    return next(e for e in F[run]["log"] if e["id"] == rid and e["kind"] == kind)


NODE = F["node"].lstrip("v")
NOTES = {
    "waiting": f"Measured: a Node {NODE} server and its database, {F['machine'].split(',')[0]}, "
               f"{F['measured']}. Work drawn wider",
    "loop": "The same run, on the server's clock. Node's callback phases are drawn as one queue",
    "order": f"order.js, run with Node {NODE}: its real output. process.nextTick would run even before C",
    "block": "Measured: the same server, with a fourth request that computes for 300 ms",
    "scale": "Measured: 1,000 requests sent at once. One waiting thread: 1,000 × 100 ms, computed",
}

# ---- the narration (one entry per beat) ----------------------------------------- #
INTRO_VO = "How can one thread serve a thousand requests at once? With an event loop. Here is how it works."
VO = {
    "waiting": [
        "A web server spends most of its time waiting. One request: a fraction of a millisecond "
        "of work, then a hundred milliseconds waiting for its database.",
        "If the thread waits along with it, three requests take three hundred milliseconds, "
        "one after the other.",
        "But waiting doesn't need the thread. An event loop starts all three waits, and "
        "answers all three in about a hundred.",
    ],
    "loop": [
        "Inside, an event loop is one thread, a queue, and a loop: wait for something to "
        "happen, then run each ready callback, to the end.",
        "A request arrives. Its callback joins the queue, and the loop runs it.",
        "It sends a query to the database, and returns at once. The operating system "
        "watches the socket: the thread is free.",
        "Two more requests, same thing. Three waits now, and no thread is holding them.",
        "About a hundred milliseconds later, the replies arrive. Each callback joins the queue, "
        "and the loop runs them, one at a time.",
    ],
    "order": [
        "The loop also decides what runs next. What will this print?",
        "The script runs from top to bottom: it prints A, sets a timer, "
        "queues a promise callback, and prints D.",
        "Then C. Once the stack is empty, promise callbacks run first, before the loop moves on.",
        "B comes last: even at zero milliseconds, a timer waits until the loop comes round "
        "to its timers.",
    ],
    "block": [
        "That gives the event loop its one rule: never block it.",
        "Here a fourth request computes for three hundred milliseconds, on the same thread. "
        "The three replies arrive at about a hundred, and wait until it is done.",
        "One slow callback, and everyone else is two hundred milliseconds late.",
    ],
    "scale": [
        "Now a thousand requests at once, each waiting a hundred milliseconds for its database.",
        f"One thread answers all of them in {LAST} milliseconds.",
        "A server whose thread waits would need a hundred seconds, or a thousand threads.",
        "That is the event loop: never wait. Let the loop do the waiting for you.",
    ],
}

# ---- the loop's diagram (scenes 2 and 3) ----------------------------------------- #
STACK = (-0.75, 1.05, -0.2, 2.45)
OS_BOX = (1.55, 6.75, 0.35, 2.45)
QUEUE = (1.55, 6.75, -2.15, -1.1)
WHEEL_AT = np.array([0.15, -1.6, 0])
SLOT = np.array([0.15, 0.25, 0])  # where a callback sits on the stack
QHEAD = np.array([2.4, -1.62, 0])
QSTEP = 1.65
SERVER_JS = [
    (0, "http.createServer((req, res) => {"),
    (1, "query(db, () => {  // the database"),
    (2, 'res.end("ok");'),
    (1, "});"),
    (0, "}).listen(port);"),
]
LOOP_JS = [
    (0, "while (anything is pending) {"),
    (1, "wait until something happens"),
    (1, "run each ready callback"),
    (0, "}"),
]
JS_C = {"http": SKY, "query": SKY, "res.end": SKY, "createServer": SKY, "listen": SKY,
        '"ok"': MINT, "while": LILAC, "console.log": SKY, "setTimeout": SKY,
        "Promise.resolve": SKY, "then": SKY, '"A"': MINT, '"B"': MINT, '"C"': MINT, '"D"': MINT, "0": AMBER}


def top_left_panel(spec, title, y_top=2.6, h=2.0):
    panel, lines = code_panel(spec, JS_C, title=title, target_w=4.9, target_h=h)
    panel.move_to([-6.75 + panel.width / 2, y_top - panel.height / 2, 0])
    return panel, lines


class _Common(NarratedMixin):
    pace = Pace.from_env("EL", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "The Event Loop"
    SUBTITLE = "How one thread serves a thousand requests"
    TAGLINE = "one real Node server, measured"
    RECAP = "Don't wait: let the loop wait for you."
    RULE_COLOR = GOLD
    TRACE_ENV = "EL_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("EL_WPS", 2.6))
    VO_PAD = 0.6
    SCENES = ("waiting", "loop", "order", "block", "scale")

    def intro_emblem(self):
        w = Wheel(ORIGIN, r=0.2)
        for m in w:
            if isinstance(m, Arc):
                m.set_stroke(width=4)
        pad = Rectangle(width=0.5, height=0.1).set_stroke(opacity=0).set_fill(opacity=0)
        return VGroup(w, pad.next_to(w, RIGHT, buff=0))

    def say(self, text, color=INK, fs=None, y=CAPTION_Y + 0.12, weight="MEDIUM"):
        """The caption, a little higher: clear of the source line under it."""
        return super().say(text, color=color, fs=fs, y=y, weight=weight)

    def chapter(self, label, color, note):
        h = self.section_header(label, color)
        foot = self.note(note)
        self.play(FadeIn(h, shift=DOWN * 0.2), FadeIn(foot), run_time=0.5)
        return h

    def amb(self, *mobs, amp=0.06):
        return lambda rt: throbs(list(mobs), rt, amp=amp)

    def turning(self, wheel):
        """Ambient motion for the loop: the wheel keeps turning, slowly."""
        return lambda rt: [wheel.turn(laps=rt / 2.4, rt=rt)]

    # ====================================================================== #
    # 1 · Mostly waiting
    # ====================================================================== #
    def scene_waiting(self):
        self.chapter("1 · Mostly waiting", GOLD, NOTES["waiting"])
        vo = VO["waiting"]
        T, ticks = 330, [0, 100, 200, 300]
        rows = lambda p: [(p + "t", "thread", THREAD_C), (p + "1", "request 1", REQ_C["r1"]),
                          (p + "2", "request 2", REQ_C["r2"]), (p + "3", "request 3", REQ_C["r3"])]
        A = Timeline(T, rows("a"), top=2.08, pitch=0.48, axis_y=0.35, label_fs=22)
        B = Timeline(T, rows("b"), top=-0.32, pitch=0.48, ticks=ticks, label_fs=22)
        titleA = line_txt("the thread waits", fs=22, color=INK, weight="BOLD")
        titleA.move_to([-6.7, 2.5, 0], aligned_edge=LEFT)
        titleB = line_txt("an event loop", fs=22, color=INK, weight="BOLD")
        titleB.move_to([-6.7, 0.1, 0], aligned_edge=LEFT)

        # beat 1: one request, on the event-loop server
        self.voice(vo[0])
        h1, a1 = log("one", "r1", "handler"), log("one", "r1", "answer")
        bars = [A.bar("at", h1["start"], h1["end"], "work"), A.bar("a1", h1["end"], a1["start"], "wait"),
                A.bar("at", a1["start"], a1["end"], "work")]
        done1 = A.done("a1", a1["end"], f"{a1['end']:.1f} ms")
        self.play(FadeIn(A.labels[0]), FadeIn(A.labels[1]), FadeIn(B.axis), FadeIn(A.head), run_time=0.6)
        self.add(*bars, done1)
        self.cue("One request", ambient=self.amb(A.labels[0], A.labels[1], amp=0.12))
        self.play(A.sweep(0.6, self.span("fraction", floor=0.6)))
        work = F["one"]["work_ms"]
        stat_w = line_txt(f"our code: {work:.2f} ms", fs=26, color=THREAD_C, weight="BOLD")
        stat_t = line_txt(f"waiting: {a1['start'] - h1['end']:.1f} ms", fs=26, color=REQ_C["r1"], weight="BOLD")
        stats = VGroup(stat_w, stat_t).arrange(DOWN, aligned_edge=LEFT, buff=0.12)
        stats.move_to([A.X(170), (A.y["at"] + A.y["a1"]) / 2, 0], aligned_edge=LEFT)
        self.play(FadeIn(stat_w, shift=LEFT * 0.1), ripple(bars[0], color=THREAD_C), run_time=0.6)
        self.cue("waiting for", ambient=self.amb(stat_w, bars[0], amp=0.1))
        self.play(A.sweep(a1["end"] + 0.5, self.span(floor=1.2)), FadeIn(stat_t, shift=LEFT * 0.1))
        self.hold(ambient=self.amb(done1))

        # beat 2: three requests to a server whose thread waits along
        self.voice(vo[1])
        self.play(*[FadeOut(m) for m in (*bars, done1, stats)], FadeIn(titleA), FadeIn(A.labels[2]),
                  FadeIn(A.labels[3]), run_time=0.5)
        for m in (*bars, done1):
            m.clear_updaters()
        A.now.set_value(0)
        barsA, doneA = [], []
        for i in range(3):
            k, e = f"a{i + 1}", log("blocking", f"r{i + 1}", "handler")
            barsA += [A.bar("at", e["start"], e["end"], "blocked"), A.bar(k, e["start"], e["end"], "wait")]
            if e["start"] > 0.5:
                barsA.append(A.bar(k, 0, e["start"], "queued"))
            doneA.append(A.done(k, e["end"]))
        self.add(*barsA, *doneA)
        self.cue("three requests")
        self.play(A.sweep(doneA and log("blocking", "r3", "handler")["end"] + 1, self.span("other", floor=2.0)))
        self.hold(ambient=self.amb(doneA[-1]))

        # beat 3: the same three on an event loop
        self.voice(vo[2])
        self.play(FadeIn(titleB), FadeIn(B.labels), FadeIn(B.head), run_time=0.5)
        barsB, doneB, ends = [], [], []
        for i in range(3):
            k, rid = f"b{i + 1}", f"r{i + 1}"
            h, a = log("loop", rid, "handler"), log("loop", rid, "answer")
            barsB += [B.bar("bt", h["start"], h["end"], "work"), B.bar(k, h["end"], a["start"], "wait"),
                      B.bar("bt", a["start"], a["end"], "work")]
            doneB.append(B.done(k, a["end"]))
            ends.append(a["end"])
        self.add(*barsB, *doneB)
        self.cue("starts all", ambient=self.amb(*B.labels, amp=0.1))
        self.play(B.sweep(5, 0.5))
        self.play(self.keep("Waiting doesn't need the thread."),
                  B.sweep(max(ends) + 1, self.span("about a hundred", floor=1.5)))
        self.settle(ambient=self.amb(*doneB))
        self.wipe()

    # ====================================================================== #
    # 2 · The loop
    # ====================================================================== #
    def scene_loop(self):
        self.chapter("2 · The loop", GOLD, NOTES["loop"])
        vo = VO["loop"]
        stack = Box("call stack", *STACK)
        osb = Box("waiting: the operating system", *OS_BOX)
        queue = Box("queue: ready callbacks", *QUEUE)
        wheel = Wheel(WHEEL_AT)
        wl = line_txt("event loop", fs=19, color=GOLD).next_to(wheel, DOWN, buff=0.12)
        server, slines = top_left_panel(SERVER_JS, "server.mjs (simplified)")
        loop, llines = top_left_panel(LOOP_JS, "the event loop", y_top=-0.55, h=1.5)
        self.loop_hl = None
        clock = ValueTracker(0.0)
        clk = live_number(clock, fmt="{:.1f} ms", fs=20, color=INK, font=MONO,
                          anchor=lambda m: m.move_to([osb.x1 - 0.25, osb.y1 - 0.28, 0], aligned_edge=RIGHT))
        clk_lab = line_txt("server clock", fs=18, color=MUTED)
        clk_lab.move_to([osb.x1 - 1.75, osb.y1 - 0.28, 0], aligned_edge=RIGHT)
        ids = ("r1", "r2", "r3")
        H = {r: log("loop", r, "handler") for r in ids}
        D = {r: log("loop", r, "db") for r in ids}
        A = {r: log("loop", r, "answer") for r in ids}

        self.voice(vo[0])
        self.cue("one thread")
        self.play(FadeIn(stack), FadeIn(wheel), FadeIn(wl), run_time=0.6)
        self.cue("a queue")
        self.play(FadeIn(queue), run_time=0.5)
        self.cue("a loop")
        self.play(FadeIn(loop), wheel.turn(rt=0.9), run_time=0.9)
        self.cue("wait for", ambient=self.turning(wheel))
        self.play(FadeIn(osb), FadeIn(clk_lab), self.loop_line(loop, llines, 1), run_time=0.4)
        self.add(clk)
        self.cue("run each", ambient=self.turning(wheel))
        self.play(self.loop_line(loop, llines, 2), run_time=0.3)
        self.hold(ambient=self.turning(wheel))

        # one request, all the way
        self.voice(vo[1])
        self.play(FadeIn(server), self.loop_line(loop, llines, 1), run_time=0.5)  # waiting, again
        self.cue("arrives")
        c1 = req_chip("request 1", "r1", w=1.6).move_to(self.arrival(osb))
        self.play(FadeIn(c1, scale=0.6), run_time=0.4)
        self.cue("queue")
        self.play(c1.animate.move_to(QHEAD), run_time=0.7, rate_func=rate_functions.ease_in_out_cubic)
        self.cue("runs it")
        self.play(c1.animate.move_to(SLOT), wheel.turn(rt=0.6), self.loop_line(loop, llines, 2), run_time=0.6)
        self.focus(server, slines, [0], color=REQ_C["r1"])
        self.hold(ambient=self.amb(c1))

        self.voice(vo[2])
        self.cue("query")
        q1 = waitbar("query 1", "r1", clock, H["r1"]["end"], D["r1"]["end"]).move_to(SLOT)
        self.focus(server, slines, [1], color=REQ_C["r1"], rt=0.25)
        self.play(*self.swap(c1, q1), run_time=0.35)
        self.play(q1.animate.move_to(self.os_slot(osb, 0)), run_time=0.5, rate_func=rate_functions.ease_in_out_cubic)
        self.cue("returns")
        self.play(FadeOut(self.hlrect), self.loop_line(loop, llines, 1),
                  clock.animate.set_value(H["r1"]["end"]), run_time=0.4)
        self.hlrect = None
        self.cue("free", ambient=self.turning(wheel))
        self.play(glow(stack.frame, GOLD, rt=0.9), wheel.turn(rt=0.9))
        self.hold(ambient=self.turning(wheel))

        self.voice(vo[3])
        self.cue("Two more")
        waits = [q1]
        runs = []
        for i, rid in enumerate(ids[1:], start=1):
            c = req_chip(f"request {i + 1}", rid, w=1.6).move_to(self.arrival(osb))
            q = waitbar(f"query {i + 1}", rid, clock, H[rid]["end"], D[rid]["end"]).move_to(SLOT)
            runs.append(Succession(FadeIn(c, scale=0.6, run_time=0.25), c.animate(run_time=0.4).move_to(QHEAD),
                                   c.animate(run_time=0.35).move_to(SLOT),
                                   AnimationGroup(*self.swap(c, q, rt=0.25)),
                                   q.animate(run_time=0.4).move_to(self.os_slot(osb, i))))
            waits.append(q)
        self.play(LaggedStart(*runs, lag_ratio=0.45), wheel.turn(laps=2, rt=2.0),
                  clock.animate(rate_func=linear).set_value(H["r3"]["end"]), run_time=2.0)
        self.cue("Three waits")
        self.play(LaggedStart(*[ripple(w.chip, color=REQ_C[r]) for w, r in zip(waits, ids)], lag_ratio=0.2),
                  run_time=0.8)
        rt = self.span()
        self.play(clock.animate(rate_func=linear).set_value(60.0), wheel.turn(laps=rt / 2.4, rt=rt), run_time=rt)
        self.hold(ambient=self.turning(wheel))

        self.voice(vo[4])
        self.cue("hundred milliseconds")
        last_reply = max(D[r]["end"] for r in ids)
        self.play(self.keep("Wait for events. Run their callbacks. Repeat."),
                  clock.animate(rate_func=linear).set_value(last_reply + 0.05), wheel.turn(rt=1.0), run_time=1.0)
        self.cue("replies arrive")
        replies = [req_chip(f"reply {i + 1}", r, w=1.6).move_to(w.chip) for i, (w, r) in enumerate(zip(waits, ids))]
        self.play(*[a for w, rp in zip(waits, replies) for a in self.swap(w, rp)], run_time=0.4)
        self.cue("joins the queue")
        self.play(*[rp.animate.move_to(QHEAD + RIGHT * QSTEP * i) for i, rp in enumerate(replies)],
                  run_time=0.8, rate_func=rate_functions.ease_in_out_cubic)
        self.cue("one at a time")
        per = self.span(floor=1.5) / 3 if not self.pace.quick else 0.4
        for i, (rp, rid) in enumerate(zip(replies, ids)):
            rest = [x.animate.shift(LEFT * QSTEP) for x in replies[i + 1:]]
            self.play(rp.animate.move_to(SLOT), *rest, wheel.turn(rt=0.4 * per),
                      self.loop_line(loop, llines, 2), clock.animate.set_value(A[rid]["start"]), run_time=0.4 * per)
            self.focus(server, slines, [2], color=REQ_C[rid], rt=0.15 * per)
            ok = req_chip('"ok"', rid, fs=18, w=0.8).move_to(SLOT)
            self.play(ok.animate.move_to([osb.x1 - 0.6, osb.y0 + 0.5, 0]).set_opacity(0),
                      FadeOut(rp, scale=0.6), clock.animate.set_value(A[rid]["end"]), run_time=0.45 * per)
            self.remove(ok)
        self.play(FadeOut(self.hlrect), self.loop_line(loop, llines, 1), run_time=0.3)
        self.hlrect = None
        self.settle(ambient=self.turning(wheel))
        self.wipe()

    def swap(self, old, new, rt=0.35):
        """One chip becomes another in place: the old one leaves, then the new one comes
        (two labels never sit on top of each other)."""
        return [FadeOut(old, scale=0.8, run_time=rt * 0.45),
                self.then(FadeIn(new, scale=1.15, run_time=rt * 0.5), rt * 0.5)]

    def os_slot(self, osb, i):
        """Where the operating system holds wait ``i``."""
        return np.array([osb.x0 + 0.95 + i * 1.65, osb.y1 - 0.95, 0])

    def arrival(self, osb):
        """Where a request shows up: the operating system saw it arrive."""
        return np.array([osb.x1 - 1.0, osb.y0 + 0.42, 0])

    def loop_line(self, panel, lines, i):
        """Move the loop's own highlight (separate from the server code's)."""
        new = self.hl_lines(panel, lines, [i], GOLD if i == 2 else MUTED)
        old = self.loop_hl
        if old is None:
            self.loop_hl = new
            return FadeIn(new)
        return Transform(old, new)

    # ====================================================================== #
    # 3 · Who goes first
    # ====================================================================== #
    def scene_order(self):
        self.chapter("3 · Who goes first", LILAC, NOTES["order"])
        vo = VO["order"]
        code = [(0, ln) for ln in F["order"]["code"].strip().splitlines()]
        panel, plines = code_panel(code, JS_C, title="order.js", target_w=6.8, target_h=1.6)
        panel.move_to([-6.75 + panel.width / 2, 2.6 - panel.height / 2, 0])
        y_low = panel.get_bottom()[1] - 0.45  # the lower row starts under the code
        term = Box("terminal", -6.75, -3.35, -2.75, y_low)
        stack = Box("call stack", -2.85, -0.95, -2.75, y_low)
        slot = np.array([(stack.x0 + stack.x1) / 2, stack.y0 + 0.4, 0])
        timers = Box("timers (kept by Node)", 1.3, 6.75, 1.55, 2.45)
        micro = Box("promise callbacks (microtasks)", 1.3, 6.75, -0.2, 0.75)
        wheel = Wheel([0.2, -1.62, 0])
        wl = line_txt("event loop", fs=19, color=GOLD).next_to(wheel, DOWN, buff=0.12)
        mhead = np.array([2.1, (micro.y0 + micro.y1) / 2, 0])
        thead = np.array([2.3, (timers.y0 + timers.y1) / 2, 0])
        prompt = line_txt("$ node order.js", fs=21, color=INK, font=MONO)
        prompt.move_to([term.x0 + 0.3, term.y1 - 0.38, 0], aligned_edge=LEFT)
        outs = []
        for i, ch in enumerate(F["order"]["output"].split()):
            o = line_txt(ch, fs=24, color=MINT, font=MONO)
            o.move_to([term.x0 + 0.3, term.y1 - 0.85 - 0.4 * i, 0], aligned_edge=LEFT)
            outs.append(o)
        q = line_txt("?", fs=30, color=MUTED, weight="BOLD").move_to(outs[1]).align_to(outs[1], LEFT)

        self.voice(vo[0])
        self.play(FadeIn(panel), FadeIn(term), FadeIn(prompt), run_time=0.6)
        # the diagram builds up while the question comes
        self.play(LaggedStart(FadeIn(stack), FadeIn(timers), FadeIn(micro), AnimationGroup(FadeIn(wheel), FadeIn(wl)),
                              lag_ratio=0.4), run_time=self.span("What will", floor=0.6))
        self.cue("What will", ambient=self.amb(panel, amp=0.025))
        self.play(FadeIn(q, scale=1.4), run_time=0.4)
        # while the question stands, a soft highlight reads the four lines, top to bottom
        scan = self.hl_lines(panel, plines, [0], MUTED, opacity=0.1)

        def reading(rt):
            steps = [Transform(scan, self.hl_lines(panel, plines, [i], MUTED, opacity=0.1), run_time=rt / 4)
                     for i in (1, 2, 3)]
            return [Succession(FadeIn(scan, run_time=rt / 4), *steps), *throbs([q], rt, amp=0.15)]

        self.hold(ambient=reading)
        if scan in self.mobjects:
            self.remove(scan)

        self.voice(vo[1])
        self.cue("runs")
        main = chip("order.js", INK, fs=19, w=1.6, h=0.46, fill=0.12).move_to(slot).set_z_index(8)
        self.play(FadeIn(main, scale=0.6), FadeOut(q), run_time=0.4)
        self.cue("prints A")
        self.focus(panel, plines, [0], color=LILAC, rt=0.25)
        self.play(FadeIn(outs[0], shift=RIGHT * 0.1), run_time=0.3)
        self.cue("timer")
        self.focus(panel, plines, [1], color=LILAC, rt=0.25)
        b = req_chip("B  ·  0 ms", "r3", w=1.7).move_to(slot)
        self.play(b.animate.move_to(thead), run_time=0.7, rate_func=rate_functions.ease_in_out_cubic)
        self.cue("promise")
        self.focus(panel, plines, [2], color=LILAC, rt=0.25)
        c = req_chip("C", "r2", w=1.0).move_to(slot)
        self.play(c.animate.move_to(mhead), run_time=0.6, rate_func=rate_functions.ease_in_out_cubic)
        self.cue("prints D")
        self.focus(panel, plines, [3], color=LILAC, rt=0.25)
        self.play(FadeIn(outs[1], shift=RIGHT * 0.1), run_time=0.3)
        self.hold(ambient=self.amb(b, c))

        self.voice(vo[2])
        self.cue("Then C")
        self.play(FadeOut(main, scale=0.6), FadeOut(self.hlrect), run_time=0.4)
        self.hlrect = None
        self.play(c.animate.move_to(slot), glow(micro.frame, LILAC, rt=0.8), run_time=0.6)
        self.play(FadeIn(outs[2], shift=RIGHT * 0.1), run_time=0.3)
        self.cue("before the loop", ambient=self.amb(c))
        self.play(FadeOut(c, scale=0.6), run_time=0.4)
        self.hold(ambient=self.amb(b))

        self.voice(vo[3])
        self.play(self.keep("First the running code, then promises, then the loop."))
        self.cue("comes round", ambient=self.amb(b))
        self.play(wheel.turn(rt=0.8), glow(timers.frame, AMBER, rt=0.8),
                  b.animate(run_time=0.8).move_to(wheel.get_center()), run_time=0.8)
        self.play(b.animate.move_to(slot), run_time=0.4)
        self.play(FadeIn(outs[3], shift=RIGHT * 0.1), run_time=0.3)
        self.play(FadeOut(b, scale=0.6), run_time=0.4)
        self.settle(ambient=lambda rt: throbs(outs, rt, amp=0.08))
        self.wipe()

    # ====================================================================== #
    # 4 · Never block
    # ====================================================================== #
    def scene_block(self):
        self.chapter("4 · Never block", BAD, NOTES["block"])
        vo = VO["block"]
        T = 440
        rows = [("t", "thread", THREAD_C), ("r1", "request 1", REQ_C["r1"]), ("r2", "request 2", REQ_C["r2"]),
                ("r3", "request 3", REQ_C["r3"]), ("slow", "request 4", REQ_C["slow"])]
        tl = Timeline(T, rows, top=1.9, pitch=0.62, ticks=[0, 100, 200, 300, 400])
        slow_h, slow_d, slow_a = (log("stall", "slow", k) for k in ("handler", "db", "answer"))
        bars, dones, late, replies = [], [], [], []
        for rid in ("r1", "r2", "r3"):
            h, d, a = (log("stall", rid, k) for k in ("handler", "db", "answer"))
            bars += [tl.bar("t", h["start"], h["end"], "work"), tl.bar(rid, h["end"], d["end"], "wait"),
                     tl.bar(rid, d["end"], a["start"], "queued"), tl.bar("t", a["start"], a["end"], "work")]
            dones.append(tl.done(rid, a["end"], f"{a['end']:.0f} ms"))
            late.append(round(a["end"] - log("loop", rid, "answer")["end"]))
            replies.append(d["end"])
        bars += [tl.bar("t", slow_h["start"], slow_h["end"], "busy"), tl.bar("slow", slow_h["start"], slow_h["end"], "busy"),
                 tl.bar("slow", slow_h["end"], slow_a["start"], "wait"), tl.bar("t", slow_a["start"], slow_a["end"], "work")]
        dones.append(tl.done("slow", slow_a["end"], f"{slow_a['end']:.0f} ms"))
        rx = float(np.median(replies))
        due = DashedLine([tl.X(rx), tl.y["t"] + 0.32, 0], [tl.X(rx), tl.y["r3"] - 0.3, 0], dash_length=0.08)
        due.set_stroke(INK, 2, opacity=0.6).set_z_index(4)
        due_lab = line_txt("replies in", fs=19, color=INK).next_to(due, UP, buff=0.08)
        comp = line_txt("computing", fs=19, color=INK, weight="BOLD")
        comp.move_to([tl.X((slow_h["start"] + slow_h["end"]) / 2), tl.y["slow"], 0]).set_z_index(7)
        queued_lab = line_txt("waiting for the thread", fs=18, color=INK)
        queued_lab.move_to([tl.X((rx + slow_h["end"]) / 2), tl.y["r2"], 0]).set_z_index(7)
        for m, t in ((comp, (slow_h["start"] + slow_h["end"]) / 2 - 40), (queued_lab, (rx + slow_h["end"]) / 2 - 50),
                     (due, max(replies)), (due_lab, max(replies))):
            tl.appear_at(m, t)  # each label shows when the playhead gets there

        self.voice(vo[0])
        self.play(FadeIn(tl.labels), FadeIn(tl.axis), FadeIn(tl.head), run_time=0.6)
        self.add(*bars, *dones, comp, queued_lab, due, due_lab)
        self.play(tl.sweep(slow_h["start"] - 0.5, self.span(floor=1.5)))
        self.hold()

        self.voice(vo[1])
        self.cue("fourth request")
        self.play(tl.sweep(70, self.span("replies arrive", floor=1.5)))
        self.cue("replies arrive")
        self.play(tl.sweep(max(replies) + 0.5, 0.8))
        self.play(tl.sweep(slow_h["end"] + 0.6, self.span("done", floor=1.5)))
        self.hold(ambient=self.amb(*dones[:3]))

        self.voice(vo[2])
        self.play(self.keep("A callback that runs long stalls everyone."))
        self.cue("everyone else")
        marks = VGroup()
        for d, l in zip(dones[:3], late, strict=True):
            marks.add(line_txt(f"+{l} ms", fs=18, color=BAD, weight="BOLD").next_to(d, RIGHT, buff=0.14))
        self.play(tl.sweep(slow_a["end"] + 1, 1.2), LaggedStart(*[FadeIn(m, shift=LEFT * 0.1) for m in marks],
                                                                    lag_ratio=0.25), run_time=1.2)
        self.settle(ambient=lambda rt: throbs(list(marks), rt, amp=0.06))
        self.wipe()

    # ====================================================================== #
    # 5 · A thousand at once
    # ====================================================================== #
    def scene_scale(self):
        self.chapter("5 · A thousand at once", MINT, NOTES["scale"])
        vo = VO["scale"]
        times = F["many"]["answers_ms"]
        now = ValueTracker(0.0)
        grid = Grid(times, now, cols=40, cell=0.13, gap=0.035, colors=(MINT,))
        grid.move_to([-3.3, 0.0, 0])
        count = ValueTracker(0)
        arr_t = np.array(times)
        count.add_updater(lambda m: m.set_value(int(np.searchsorted(arr_t, now.get_value(), side="right"))))
        x_r = 0.95
        clock = live_number(now, fmt="{:.0f} ms", fs=44, color=INK, font=MONO,
                            anchor=lambda m: m.move_to([x_r, 1.95, 0], aligned_edge=LEFT))
        answered = live_number(count, fmt="{:,.0f} answered", fs=26, color=MINT,
                               anchor=lambda m: m.move_to([x_r, 1.25, 0], aligned_edge=LEFT))
        clab = line_txt("1,000 requests, sent at once", fs=20, color=MUTED)
        clab.move_to([x_r, 2.5, 0], aligned_edge=LEFT)

        # the comparison: two bars on one scale
        k = 4.8 / 100.0  # units per second
        y1, y2 = -0.55, -1.55
        lab1 = line_txt("event loop: 1 thread", fs=20, color=GOLD).move_to([x_r, y1 + 0.42, 0], aligned_edge=LEFT)
        lab2 = line_txt("one thread that waits (1,000 × 100 ms)", fs=20, color=MUTED)
        lab2.move_to([x_r, y2 + 0.42, 0], aligned_edge=LEFT)
        b1 = Rectangle(width=max(MIN_W, LAST / 1000 * k), height=0.32).set_fill(GOLD, 1).set_stroke(width=0)
        b1.move_to([x_r, y1, 0], aligned_edge=LEFT)
        b2 = Rectangle(width=100 * k, height=0.32).set_fill(MUTED, 0.6).set_stroke(width=0)
        b2.move_to([x_r, y2, 0], aligned_edge=LEFT)
        v1 = line_txt(f"{F['many']['last_ms'] / 1000:.3f} s", fs=22, color=GOLD, weight="BOLD").next_to(b1, RIGHT, buff=0.15)
        v2 = line_txt("100 s", fs=22, color=INK, weight="BOLD").next_to(b2, RIGHT, buff=0.15)
        threads = line_txt("or 1,000 threads, one per request", fs=20, color=MUTED)
        threads.move_to([x_r, y2 - 0.5, 0], aligned_edge=LEFT)

        self.voice(vo[0])
        self.play(LaggedStart(*[FadeIn(sq) for sq in grid], lag_ratio=0.001), FadeIn(clab), run_time=1.2)
        self.add(grid, count, clock, answered)  # the grid's updater runs only once it is in the scene
        self.cue("each waiting")
        self.play(now.animate(rate_func=linear).set_value(90), run_time=self.span(floor=1.5))
        self.hold(ambient=self.amb(clock, amp=0.03))

        self.voice(vo[1])
        self.cue("answers")
        self.play(now.animate(rate_func=linear).set_value(F["many"]["last_ms"]),  # stops on the last answer
                  run_time=self.span("milliseconds", floor=1.5))
        self.play(ripple(grid, color=MINT), run_time=0.8)
        self.hold(ambient=self.amb(answered, amp=0.04))

        self.voice(vo[2])
        self.cue("whose thread")
        self.play(FadeIn(lab1), FadeIn(b1), FadeIn(v1), run_time=0.5)
        self.play(FadeIn(lab2), GrowFromEdge(b2, LEFT), run_time=self.span("hundred", floor=1.2))
        self.play(FadeIn(v2, shift=LEFT * 0.1), run_time=0.4)
        self.cue("thousand threads")
        self.play(FadeIn(threads, shift=UP * 0.1), run_time=0.5)
        self.hold(ambient=self.amb(v1, amp=0.08))

        self.voice(vo[3])
        self.play(self.keep("Don't wait: let the loop wait for you."))
        # the whole hold moves: a ripple over the answered grid, the numbers breathing
        self.settle(ambient=lambda rt: [Succession(ripple(grid, color=MINT, run_time=min(rt, 1.6)),
                                                   Wait(max(0.01, rt - 1.6))),
                                        *throbs([answered, v1], rt, amp=0.06)])
        self.wipe()


class _Flat(_Common, Scene):
    pass


class Intro(_Flat):
    def construct(self):
        self.over_card(INTRO_VO)
        self.play_intro()


class Waiting(_Flat):
    def construct(self):
        self.scene_waiting()


class Loop(_Flat):
    def construct(self):
        self.scene_loop()


class Order(_Flat):
    def construct(self):
        self.scene_order()


class Block(_Flat):
    def construct(self):
        self.scene_block()


class Scale(_Flat):
    def construct(self):
        self.scene_scale()


class Outro(_Flat):
    def construct(self):
        self.play_outro()


class EventLoopFilm(_Flat):
    def construct(self):
        self.play_all()
