"""What Is a Connector? How Claude reaches the apps where your work lives.

A short narrated film in the house look: a view is its title and its picture, on one flat
warm page. Names, values and the subject's own text (a message, a tool's name, a ticket)
are picture; sentences are not. No caption, no source line, no subtitle: the voice carries
the explanation, the README carries the sources.

STORYBOARD (narrated: the voice sets the length of every beat)

    view (its title)              hero visual (fills the frame)                 what moves
    1 Where is the answer?        the Claude window, a question in it; Jira     the question arrives, Claude starts to write; the
                                  to the right, a gap between them              window's edge darkens (all it sees); a probe toward
                                                                                Jira keeps stopping in the gap
    2 What is a connector?        the connector drops into the gap: a card      a socket appears on the window, the plug reaches for
                                  (Atlassian, its server's host), a cable,      it and stops short (not connected yet), the wire
                                  a plug                                        reaches Jira; MCP is named on the cable
    3 Who signs in?               Claude's settings; Atlassian's sign-in page   Connect is pressed; you type into Atlassian's page;
                                                                                the password's way to Claude is cut; a key travels
                                                                                to the plug (Claude's end) and the plug goes in; the
                                                                                page becomes Jira, another team's tickets lock
    4 What can it do?             the stage, then the menu: the 41 real tool    tools/list goes out, the list comes back; the card
                                  names, by product                             opens into the menu, a counter climbs to 41, three
                                                                                tools light up on their words
    5 What happens when you ask?  the whole stage: window, connector, Jira      the question; a tool call is written and its blanks
                                                                                filled; you press yes; the call and your key cross
                                                                                the cable, the server runs it on Jira; three tickets
                                                                                light (a locked blocker stays dark) and come back as
                                                                                text; Claude answers
    6 What else plugs in?         the window with four connectors               each plugs in on its name; one is pulled out; the
                                                                                window stays the same, the cables carry more

Persistent motif: the stage (the Claude window, the connector with its plug, the app) and the
key, always in the connector's clay, always at Claude's end of the cable once you have it.
Real data: ``facts.json``: the 41 tools that the claude.ai connector "Atlassian Rovo" offered on
26 Dec 2026 (their names, as a Claude Code session received them; none was called) and the
required arguments of ``searchJiraIssuesUsingJql``; the sentences of Anthropic's help page the
narration rests on. The tickets, the site name and the question are made up for the film (README).

    ./render.sh bridge --quick --check   # one scene, 480p, edge scan + contact sheet
    ./render.sh full -q h                # the film (1080p60)
Pacing knobs: CN_QUICK, CN_DELAY, CN_READ; CN_VOICE=0 ignores the recorded voice.
"""

from __future__ import annotations

import json
import os
import re
from pathlib import Path

# The flat warm page of the house look: read once, when manimx is imported.
os.environ.setdefault("MX_THEME", "warm")

import numpy as np  # noqa: E402
from manimx import *  # noqa: E402, F403

from kit import *  # noqa: E402, F403  (after manimx: the film's own pieces)

HERE = Path(__file__).resolve().parent
# The recorded voice sets the timing. None until tools/narration/speak.py has run.
VOICE = load_voice(HERE / "narration" / "voice.json", "CN")
FACTS = json.loads((HERE / "facts.json").read_text())

# ---- the numbers (all from facts.json; the ones that are said are asserted) ---------- #
C = FACTS["connector"]
TOOLS = C["tools"]
assert len(TOOLS) == len(set(TOOLS)) == 41  # "Atlassian's server lists forty one tools"
_by = {p: [t for t in TOOLS if product_of(t) == p] for p in PRODUCT_C}
assert {p: len(v) for p, v in _by.items()} == {"Jira": 15, "Confluence": 12, "Compass": 6, "Shared": 8}
SAID_TOOLS = ("getJiraIssue", "searchJiraIssuesUsingJql", "createConfluencePage")  # "Get an issue. Search issues. Create a page."
assert all(t in TOOLS for t in SAID_TOOLS)
SEARCH = C["search_tool"]
assert SEARCH["name"] == "searchJiraIssuesUsingJql" and SEARCH["required"] == ["cloudId", "jql"]
D = FACTS["docs"]  # the help page's sentences the narration rests on
assert "without Claude ever seeing your actual password" in D["password"]  # "Claude never sees your password"
assert "sign in to the application" in D["oauth"]  # "you sign in on Atlassian's own page"
assert "only access tools and data that the individual user has access to" in D["own_access"]  # "only for what your account can see"
assert "tool approval requests" in D["approval"]  # "It can ask you first"
assert "open standard" in D["mcp"]  # "MCP, an open standard"
assert "disconnecting the connector" in D["revoke"]  # "unplug them any time"

# ---- the example (made up for the film: README) ---------------------------------- #
SITE = "acme.atlassian.net"  # a site URL: the form cloudId accepts ("Cloud ID (UUID or site URL)")
QUESTION = "What's blocking release 2.4?"
TICKETS = [  # key, summary, priority Blocker
    ("APP-138", "Dark mode colors", False),
    ("APP-141", "Checkout timeout", True),
    ("APP-146", "Onboarding copy", False),
    ("APP-152", "iOS login loop", True),
    ("APP-157", "Empty cart crash", True),
    ("FIN-212", "Payroll export", False),
    ("FIN-219", "Vendor invoices", True),
]
LOCKED = [i for i, t in enumerate(TICKETS) if t[0].startswith("FIN")]  # another team's project: you cannot see it
BLOCKERS = [i for i, t in enumerate(TICKETS) if t[2] and i not in LOCKED]  # what a search run as you finds
HIDDEN = [i for i, t in enumerate(TICKETS) if t[2] and i in LOCKED]  # a blocker it skips: "as you"
assert len(BLOCKERS) == 3 and len(HIDDEN) == 1  # "Three tickets come back"
JQL = ['fixVersion = "2.4"', "AND priority = Blocker"]
ARGS = [("cloudId:", f'"{SITE}"'), ("jql:", JQL[0]), ("    ", JQL[1])]
assert [a[0].rstrip(":") for a in ARGS[:2]] == SEARCH["required"]  # the call fills in exactly the required arguments
ANSWER = f"{len(BLOCKERS)} blockers"  # Claude's reply, cut to its number (the tickets are right above it)

# ---- the script: every line the narrator says; none of it is written on screen -------- #
VO = {
    "intro": ("Claude knows a lot about the world. "
              "But on its own, it can't open your files, your calendar, or your tickets. Connectors change that."),
    "s1a": "Say you ask Claude what's blocking your next release.",
    "s1b": "The answer's sitting in Jira. But Claude only sees this window, the conversation you're having.",
    "s1c": "Your tickets aren't in it. So Claude has nowhere to look.",
    "s2a": "A connector fixes that. It links Claude to a server, here one run by Atlassian, the company behind Jira.",
    "s2b": "Claude and the server talk in MCP, an open standard for connecting AI to tools and data.",
    "s3a": "Before Claude can use it, you connect, in Claude's settings. You sign in on Atlassian's own page, not on Claude's.",
    "s3b": "Claude never sees your password. Atlassian hands Claude a token instead.",
    "s3c": "It's a key that works for your account, and only for what your account can see.",
    "s4a": "With the key in place, the server brings its menu. Atlassian's server lists forty one tools.",
    "s4b": "Get an issue. Search issues. Create a page. Each one is something Claude can now do.",
    "s5a": "Now ask again. Claude picks a tool off the menu, and fills in the blanks.",
    "s5b": "It can ask you first. Here, you say yes.",
    "s5c": "Atlassian's server runs the search as you, with your key. Three tickets come back, as plain text.",
    "s5d": "Claude reads them, and answers.",
    "s6a": "Most connectors work the same way. A server, a menu of tools, and a key.",
    "s6b": "Google Drive. Slack. Notion. Plug in the ones you need, and unplug them any time.",
    "s6c": "Claude stays the same. What changes is what it can reach.",
    "outro": "Thanks for watching.",
}
# The voice states things in plain sentences: no stock phrases of machine-written prose, no dashes,
# no question the narrator answers himself.
BANNED = (
    r"\bdelv", r"\bleverag", r"\bharness", r"\brobust", r"\bseamless", r"\blandscape", r"\bparadigm",
    r"\becosystem", r"\bgame.chang", r"\brevolution", r"\bunlock", r"\bempower", r"\belevat", r"\btapestry",
    r"\btestament", r"\bcrucial", r"\bpivotal", r"\bfundamentally", r"\bremarkabl", r"\barguably",
    r"\bquietly", r"\bdeeply", r"\btruly", r"\bincredibl", r"\bsimply put", r"\bat its core", r"\bin today's",
    r"\bimagine", r"\bhere's", r"\blet's", r"\bdive", r"\bunpack", r"\bjourney", r"\bnavigate",
    r"\bworth noting", r"\bimportantly", r"\binterestingly", r"\bnotably", r"\bmoreover", r"\bfurthermore",
    r"\bnot just\b", r"\bnot only\b", r"\bmore than just\b", r"\bserves as\b", r"\bthe future of\b",
    r"\bcutting.edge", r"\bsupercharg", r"\bmagic", r"\bseamless",
)
for _key, _text in VO.items():
    for _pat in BANNED:
        assert not re.search(_pat, _text, re.I), (_key, _pat)
    assert "—" not in _text and "–" not in _text and "--" not in _text, _key
    assert not re.search(r"[:;?!]", _text), (_key, "the voice states things, in plain sentences")

# ---- the stage: one place for each actor, in every view ------------------------------ #
CHAT_C = np.array([-4.27, -0.6, 0])  # the Claude window's centre (4.9 x 6.0)
STAGE_Y = -0.35  # the socket, the cable, the connector and the wire are on this line
SHORT = 0.14  # how far short of the socket the plug stops before you have signed in
AWAY = 0.3  # the plug pulled back against its card (the cable is as long as that)


class _Common(NarratedMixin):
    pace = Pace.from_env("CN", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    # The cards carry the title and the byline: no SUBTITLE, TAGLINE or RECAP.
    TITLE = "What Is a Connector?"
    RULE_COLOR = CONN_C
    SCENES = ("alone", "bridge", "signin", "menu", "call", "many")
    TRACE_ENV = "CN_TRACE"
    VOICE = VOICE
    # The narrator's pace, until a voice is recorded.
    WPS = VOICE["words_a_second"] if VOICE else 2.6
    VO_PAD = 0.6

    # ---- house pieces ------------------------------------------------------------ #
    def section_header(self, label, color=GOLD):
        """The house header, its rule at one distance from the baseline whatever the letters
        (the shared one hangs it under the ink: a "g" or a "q" pushes it down)."""
        t = line_txt(label, fs=34, color=INK, weight="BOLD")
        house = Text(label, font_size=34, color=INK, weight="BOLD").to_corner(UL, buff=0.5)
        t.shift(house.get_corner(UL) - t.body.get_corner(UL))
        y = baseline_of(t) - 0.17
        rule = Line([t.body.get_left()[0], y, 0], [t.body.get_right()[0], y, 0]).set_stroke(color=color, width=3)
        return VGroup(t, rule)

    def play_intro(self):
        """The house card (the title, its rule, the byline), held for as long as its line
        takes to say: the line is longer than the card."""
        header = Text(self.TITLE, font_size=56, color=INK, weight="BOLD")
        line = rule_under(header, color=self.RULE_COLOR)
        byline = Text(BYLINE, font_size=28, color=self.BYLINE_COLOR)
        byline.move_to([line.get_center()[0], line.get_bottom()[1] - 0.55, 0])
        plug = Connector("Atlassian", None, cable_len=0.0).plug.copy().scale(0.9).rotate(PI)
        plug.next_to(line.get_right(), RIGHT, buff=0.0)
        self.voice(VO["intro"], at=1.5)  # the narrator starts once the title is written
        self.play(Write(header), Create(line), run_time=1.6)
        self.play(FadeIn(plug, shift=LEFT * 0.25), FadeIn(byline, shift=UP * 0.3), run_time=0.9)
        self.cue("Connectors change", ambient=lambda rt: [Throb(plug, rt, amp=0.06)])
        self.play(plug.animate.shift(RIGHT * 0.14), run_time=0.4, rate_func=there_and_back)
        self.hold(ambient=lambda rt: [Throb(plug, rt, amp=0.05)])
        self.play(FadeOut(VGroup(header, line, byline, plug)), run_time=1.0)
        self.card_wait(0.3)

    def play_outro(self):
        self.over_card(VO["outro"])
        super().play_outro()

    # ---- the stage ------------------------------------------------------------------ #
    def chat(self, **kw):
        w = ChatWindow(**kw)
        w.move_to(CHAT_C)
        w.sockets.set_y(STAGE_Y)
        return w

    @staticmethod
    def socket_x(win, i=0):
        """Where a plug's tip sits when it is in the socket."""
        return win.sockets[i].get_center()[0] + 0.05

    def connector(self, win, gap=0.0, with_key=False, **kw):
        """The connector beside the window, its plug ``gap`` short of the socket (0: in it)."""
        c = Connector(with_key=with_key, **kw)
        c.shift([self.socket_x(win) - c.tip_x(), STAGE_Y - c.sheet.get_center()[1], 0])
        if gap:
            c.plug.shift(RIGHT * gap)
            c.stretch(c.cable.get_start(), c.jack.get_right())
        return c

    def board(self, x_right=6.75):
        b = Board(TICKETS)
        b.shift([x_right - b.sheet.get_right()[0], STAGE_Y - b.sheet.get_center()[1], 0])
        return b

    @staticmethod
    def wire(c, b):
        w = Line(c.sheet.get_right(), [b.sheet.get_left()[0], c.sheet.get_center()[1], 0]).set_stroke(MUTED, width=3)
        assert w.get_length() > 0.6, f"the wire to the app is too short to see ({w.get_length():.2f})"
        return w

    def lock(self, b, i):
        return lock_glyph(MUTED, s=1.1).move_to(b.lock_spot(i))

    @staticmethod
    def quiet_row(r):
        """A ticket out of your reach: its text fades to the page; a blocker's sign keeps its shape."""
        return [r.key.animate.set_color(QUIET_C), r.summary.animate.set_color(QUIET_C),
                *([r.sign.animate.set_opacity(0.45)] if r.blocker else [])]

    def locked_board(self, b):
        """The board as your account sees it: another team's tickets locked."""
        for i in LOCKED:
            r = b.rows[i]
            r.key.set_color(QUIET_C)
            r.summary.set_color(QUIET_C)
            if r.blocker:
                r.sign.set_opacity(0.45)
        return VGroup(*[self.lock(b, i) for i in LOCKED])

    @staticmethod
    def conversation(win):
        """The conversation of the fifth view, laid out in ``win``: your question, the tool
        call, what came back, Claude's answer."""
        inner = win.right - win.left
        q = user_msg(QUESTION)
        q.move_to([win.right - q.width / 2, win.top - q.height / 2, 0])
        call = ToolCall(SEARCH["name"], ARGS, w=inner)
        call.move_to([win.left + inner / 2, q.get_bottom()[1] - 0.18 - call.height / 2, 0])
        res = ResultBlock([TICKETS[i] for i in BLOCKERS], w=inner)
        res.move_to([win.left + inner / 2, call.get_bottom()[1] - 0.18 - res.height / 2, 0])
        ans = lbl(ANSWER, fs=22)
        ans.move_to([win.left + ans.width / 2, res.get_bottom()[1] - 0.2 - ans.height / 2, 0])
        assert ans.get_bottom()[1] > win.sheet.get_bottom()[1] + 0.15, "the answer falls out of the window"
        assert ans.width < inner
        return q, call, res, ans

    def question(self, win):
        q = user_msg(QUESTION)
        return q.move_to([win.right - q.width / 2, win.top - q.height / 2, 0])

    # ---- 1 · Where is the answer? -------------------------------------------------- #
    def scene_alone(self):
        self.header("Where is the answer?", CONN_C)
        win = self.chat()
        win.remove(win.sockets)  # nothing plugs into it yet
        q = self.question(win)
        dots = typing_dots().move_to([win.left + 0.2, q.get_bottom()[1] - 0.45, 0])
        b = self.board()
        assert win.sheet.get_right()[0] < b.sheet.get_left()[0] - 3.0, "no room for the connector between them"

        self.voice(VO["s1a"])
        self.play(FadeIn(win, shift=UP * 0.2), run_time=self.span("what's blocking", floor=0.7))
        self.play(FadeIn(q, shift=UP * 0.15), run_time=0.5)
        self.play(FadeIn(dots), run_time=0.3)
        self.hold(ambient=lambda rt: [bounce(dots, rt)])

        self.voice(VO["s1b"])
        self.cue("in Jira", ambient=lambda rt: [bounce(dots, rt)])
        self.play(FadeIn(b, shift=LEFT * 0.2), bounce(dots, 0.8), run_time=0.8)
        self.cue("only sees this window", ambient=lambda rt: [bounce(dots, rt)])
        edge = win.edge(deep(MUTED, 0.3), width=4.5)
        self.play(Create(edge), bounce(dots, 0.9), run_time=0.9)
        self.hold(ambient=lambda rt: [bounce(dots, rt), Throb(edge, rt, amp=0.012)])

        self.voice(VO["s1c"])
        self.cue("Your tickets", ambient=lambda rt: [bounce(dots, rt)])
        self.play(LaggedStart(*[r.animate(rate_func=there_and_back).shift(LEFT * 0.08) for r in b.rows],
                              lag_ratio=0.12), bounce(dots, 1.1), run_time=1.1)
        self.cue("nowhere to look", ambient=lambda rt: [bounce(dots, rt)])
        x0, x1 = win.sheet.get_right()[0] + 0.15, b.sheet.get_left()[0] - 0.15
        probe = DashedLine([x0, STAGE_Y, 0], [x0 + (x1 - x0) * 0.42, STAGE_Y, 0], dash_length=0.12).set_stroke(MUTED, 3)
        stop = make_cross(BAD, sw=6, scale=0.32).move_to(probe.get_end() + RIGHT * 0.3)
        self.play(Create(probe), FadeOut(dots), run_time=0.6)
        self.play(FadeIn(stop, scale=1.3), run_time=0.35)
        lane = Line(probe.get_start(), probe.get_end())

        def knock(rt):
            """Claude keeps trying: each try runs out along the probe and stops at the cross."""
            n = max(1, round(rt / 1.0))
            return [Succession(*[Travel(glow_dot(MUTED, r=0.07), lane, run_time=0.9) for _ in range(n)], run_time=rt),
                    Throb(stop, rt, amp=0.1)]

        self.settle(ambient=knock)
        self.wipe()

    # ---- 2 · What is a connector? -------------------------------------------------- #
    def scene_bridge(self):
        self.header("What is a connector?", CONN_C)
        win = self.chat()
        sockets = win.sockets
        win.remove(sockets)  # it appears when something links to it
        q = self.question(win)
        b = self.board()
        c = self.connector(win, gap=AWAY)
        lift = UP * 0.6
        self.play(FadeIn(VGroup(win, q)), FadeIn(b), run_time=0.6)
        self.voice(VO["s2a"])
        self.cue("A connector")
        c.shift(lift)
        self.play(FadeIn(c, shift=DOWN * 0.3), run_time=0.6)
        self.play(c.animate.shift(-lift), run_time=0.5)
        self.cue("links Claude", ambient=lambda rt: [Throb(c.plug, rt, amp=0.08)])
        win.add(sockets)
        self.play(FadeIn(sockets, scale=0.6), run_time=0.35)
        # the plug reaches for the socket and stops short: nothing flows before you sign in
        self.play(c.plug_in(self.socket_x(win) + SHORT, run_time=0.5))
        w = self.wire(c, b)
        self.cue("run by Atlassian", ambient=lambda rt: [Throb(c.plug, rt, amp=0.05)])
        self.play(Create(w), c.title.animate(rate_func=there_and_back).set_color(deep(CONN_C, 0.2)),
                  c.url.animate(rate_func=there_and_back).set_color(deep(CONN_C, 0.2)), run_time=0.9)
        self.cue("company behind Jira", ambient=lambda rt: [Throb(c.body, rt, amp=0.04)])
        self.play(Indicate(b.head, color=deep(APP_C, 0.3), scale_factor=1.12), run_time=0.8)
        self.hold(ambient=lambda rt: [Throb(c.body, rt, amp=0.04)])

        self.voice(VO["s2b"])
        self.cue("talk in MCP", ambient=lambda rt: [Throb(c.body, rt, amp=0.03)])
        mcp = lbl("MCP", fs=18, color=deep(CONN_C, 0.2), weight="BOLD").next_to(c.cable, UP, buff=0.3)
        mcp.set_x((win.sheet.get_right()[0] + c.sheet.get_left()[0]) / 2)  # between the window and the card
        assert win.sheet.get_right()[0] + 0.08 < mcp.get_left()[0] and mcp.get_right()[0] < c.sheet.get_left()[0] - 0.08
        self.play(FadeIn(mcp, shift=DOWN * 0.1), run_time=0.5)

        def channel(rt):
            """The cable is named: it deepens and settles, again and again (nothing runs along it yet)."""
            n = max(1, round(rt / 1.4))
            base = CONN_C

            def step(_, a):
                v = 0.5 - 0.5 * np.cos(2 * np.pi * n * a)
                c.cable.set_stroke(mix(base, INK, 0.45 * v))
                c.jack.set_fill(mix(base, INK, 0.3 * v))

            return [UpdateFromAlphaFunc(Mobject(), step, run_time=rt, rate_func=linear, remover=True),
                    Throb(mcp, rt, period=1.4, amp=0.08)]

        self.settle(ambient=channel)
        self.wipe()

    # ---- 3 · Who signs in? --------------------------------------------------------- #
    def scene_signin(self):
        self.header("Who signs in?", CONN_C)
        win = self.chat()
        c = self.connector(win, gap=SHORT)
        b = self.board()
        inner = win.right - win.left
        strip = settings_strip(inner).move_to([win.left + inner / 2, win.top - 0.95, 0])
        # Atlassian's own page, where the board will be. Its password row sits under the connector's
        # card, so the password's way to Claude can be drawn, and cut, without crossing anything.
        page = RoundedRectangle(width=b.sheet.width, height=3.3, corner_radius=0.16,
                                stroke_color=FAINT, stroke_width=1.5).set_fill(PANEL, opacity=1.0)
        page.move_to([b.sheet.get_center()[0], -1.18, 0])
        p_shade = soft_shadow(page)
        p_name = lbl("Atlassian", fs=26, color=deep(APP_C, 0.1), weight="BOLD").move_to(page.get_top() + DOWN * 0.5)
        fw = page.width - 0.9

        def field(y):
            return RoundedRectangle(width=fw, height=0.52, corner_radius=0.08, stroke_color=mix(PANEL, MUTED, 0.5),
                                    stroke_width=1.5).set_fill(PANEL, opacity=1.0).move_to([page.get_center()[0], y, 0])

        f_mail = field(p_name.get_center()[1] - 0.8)
        f_pass = field(f_mail.get_center()[1] - 0.68)
        mail = lbl("you@acme.com", fs=19).move_to(f_mail).align_to(f_mail, LEFT).shift(RIGHT * 0.2)
        stars = VGroup(*[flat(Circle(radius=0.055), INK) for _ in range(9)]).arrange(RIGHT, buff=0.08)
        stars.move_to(f_pass).align_to(f_pass, LEFT).shift(RIGHT * 0.22)
        go = flat(RoundedRectangle(width=fw, height=0.52, corner_radius=0.08), APP_C)
        go.move_to([page.get_center()[0], f_pass.get_center()[1] - 0.75, 0])
        assert go.get_bottom()[1] > page.get_bottom()[1] + 0.12
        assert f_pass.get_top()[1] < c.sheet.get_bottom()[1] - 0.15, "the password's way to Claude would cross the connector"
        arrow = arr(go.get_center() + LEFT * 0.22, go.get_center() + RIGHT * 0.22, color=PANEL, sw=3.5, buff=0, tip=0.14)
        signin = VGroup(p_shade, page, p_name, f_mail, f_pass, go, arrow)

        self.play(FadeIn(win), FadeIn(c), run_time=0.6)
        self.voice(VO["s3a"])
        self.play(FadeIn(strip, shift=UP * 0.15), run_time=0.5)
        self.cue("you connect", ambient=lambda rt: [Throb(strip.button, rt, amp=0.05)])
        self.play(strip.button.animate(rate_func=there_and_back).scale(0.92), run_time=0.35)
        self.play(strip.btn.animate.set_fill(deep(CONN_C, 0.3)), run_time=0.25)
        self.cue("Atlassian's own page", ambient=lambda rt: [Throb(strip.button, rt, amp=0.04)])
        self.play(FadeIn(signin, shift=LEFT * 0.3), run_time=0.7)
        letters = mail.body.submobjects
        rt = self.span("not on Claude's", floor=0.9, cap=2.0)
        self.play(LaggedStart(*[FadeIn(g) for g in letters], lag_ratio=0.5, run_time=rt * 0.55),
                  Succession(Wait(rt * 0.55), LaggedStart(*[FadeIn(s, scale=0.5) for s in stars], lag_ratio=0.5,
                                                          run_time=rt * 0.45)), run_time=rt)
        self.add(mail)
        self.cue("not on Claude's", ambient=lambda rt: [Throb(page, rt, amp=0.01)])
        self.play(go.animate(rate_func=there_and_back).set_fill(deep(APP_C, 0.3)), run_time=0.5)
        self.hold(ambient=lambda rt: [Throb(stars, rt, amp=0.06)])

        self.voice(VO["s3b"])
        self.cue("never sees your password", ambient=lambda rt: [Throb(stars, rt, amp=0.06)])
        x0 = f_pass.get_left()[0] - 0.12
        path = DashedLine([x0, f_pass.get_center()[1], 0], [win.sheet.get_right()[0] + 0.25, f_pass.get_center()[1], 0],
                          dash_length=0.1).set_stroke(MUTED, 2.5)
        stop = make_cross(BAD, sw=6, scale=0.26).move_to((path.get_start() + path.get_end()) / 2)
        frame = SurroundingRectangle(f_pass, color=deep(APP_C, 0.2), buff=0.05, corner_radius=0.1).set_stroke(width=3)
        self.play(Create(frame), run_time=0.4)
        self.play(Create(path), run_time=0.6)
        self.play(FadeIn(stop, scale=1.3), run_time=0.3)
        self.cue("hands Claude a token", ambient=lambda rt: [Throb(stop, rt, amp=0.08)])
        # the key goes to Claude's end of the cable, over the connector's card, never through it
        spot = c.key_spot()
        lane = c.sheet.get_top()[1] + 0.42
        xg = page.get_left()[0] - 0.24
        assert xg > c.sheet.get_right()[0] + 0.15, "the key's way down would graze the card"
        key = c.key.copy().move_to(go.get_center())
        route = polyline(go.get_center(), [xg, go.get_center()[1], 0], [xg, lane, 0], [spot[0], lane, 0], spot)
        self.play(FadeOut(VGroup(path, stop)), FadeIn(key, scale=0.6), run_time=0.4)
        self.play(MoveAlongPath(key, route), run_time=1.2)
        self.remove(key)
        c.add_key()
        self.play(c.plug_in(self.socket_x(win), run_time=0.45))  # now it goes in
        self.hold(ambient=lambda rt: [Throb(c.key, rt, amp=0.1)])

        self.voice(VO["s3c"])
        w = self.wire(c, b)
        self.cue("works for your account", ambient=lambda rt: [Throb(c.key, rt, amp=0.1)])
        self.play(FadeOut(VGroup(signin, mail, stars, frame), shift=RIGHT * 0.3), FadeOut(strip), run_time=0.5)
        self.play(FadeIn(b, shift=LEFT * 0.3), Create(w), run_time=0.7)
        self.cue("only for what", ambient=lambda rt: [Throb(c.key, rt, amp=0.08)])
        locks = VGroup(*[self.lock(b, i) for i in LOCKED])
        self.play(*[a for i in LOCKED for a in self.quiet_row(b.rows[i])],
                  LaggedStart(*[FadeIn(lk, scale=1.3) for lk in locks], lag_ratio=0.3), run_time=0.7)
        self.settle(ambient=lambda rt: [Throb(c.key, rt, amp=0.08), *throbs(locks, rt, amp=0.1)])
        self.wipe()

    # ---- 4 · What can it do? ------------------------------------------------------- #
    def scene_menu(self):
        self.header("What can it do?", CONN_C)
        win = self.chat()
        q = self.question(win)
        c = self.connector(win, with_key=True)
        b = self.board()
        w = self.wire(c, b)
        locks = self.locked_board(b)
        # Claude asks for the list of tools, the server answers: in a lane above the card
        lane = c.sheet.get_top()[1] + 0.5
        xa = win.sheet.get_right()[0] + 0.15  # just outside the window
        xb = c.sheet.get_center()[0]
        req0, res0 = msg_pill("tools/list", MUTED), msg_pill('"tools": [ … ]', CONN_C)
        a_req = np.array([xa + req0.width / 2, lane, 0])
        a_res = np.array([xa + res0.width / 2, lane, 0])
        mid, top = np.array([xb, lane, 0]), c.sheet.get_top()
        assert lane - 0.25 > c.key.get_top()[1] + 0.1 and xb + res0.width / 2 < b.sheet.get_left()[0] - 0.1

        def talk(rt):
            """Request and answer, driven by one clock (a Succession would put every pill on
            stage from its first frame)."""
            n = max(1, round(rt / 2.6))
            req, res = req0.copy().set_opacity(0), res0.copy().set_opacity(0)

            def put_(m, base, pos, k, op):
                m.become(base.copy().scale(k).move_to(pos).set_opacity(op))

            def step(_, a):
                u = (a * n) % 1.0 if a < 1 else 0.0
                if u < 0.12:
                    v = u / 0.12
                    put_(req, req0, a_req + LEFT * 0.25 * (1 - v), 1, v)
                    put_(res, res0, mid, 1, 0)
                elif u < 0.37:
                    v = smooth((u - 0.12) / 0.25)
                    put_(req, req0, a_req + (mid - a_req) * v, 1, 1)
                elif u < 0.5:
                    v = (u - 0.37) / 0.13
                    put_(req, req0, mid + (top - mid) * v, 1 - 0.6 * v, 1 - v)
                elif u < 0.62:
                    v = (u - 0.5) / 0.12
                    put_(req, req0, top, 0.4, 0)
                    put_(res, res0, top + (mid - top) * v, 0.4 + 0.6 * v, v)
                elif u < 0.88:
                    v = smooth((u - 0.62) / 0.26)
                    put_(res, res0, mid + (a_res - mid) * v, 1, 1)
                else:
                    v = (u - 0.88) / 0.12
                    put_(res, res0, a_res + LEFT * 0.4 * v, 1, 1 - v)
                if a >= 1:
                    req.set_opacity(0)
                    res.set_opacity(0)

            return [UpdateFromAlphaFunc(VGroup(req, res), step, run_time=rt, rate_func=linear, remover=True)]

        self.play(FadeIn(VGroup(win, q, c, b, w, locks)), run_time=0.6)
        self.voice(VO["s4a"])
        self.play(Indicate(c.key, color=deep(CONN_C, 0.3), scale_factor=1.3), run_time=0.7)
        self.cue("the server brings", ambient=lambda rt: [Throb(c.key, rt, amp=0.08)])
        self.play(*talk(self.span("Atlassian's server lists", floor=1.3, cap=2.6)))
        # the card opens into its menu
        menu = ToolMenu(TOOLS)
        menu.set_z_index(2)
        sheet = RoundedRectangle(width=menu.width + 0.62, height=menu.height + 0.66, corner_radius=0.16,
                                 stroke_color=CONN_C, stroke_width=2.5).set_fill(PANEL, opacity=1.0)
        VGroup(sheet, menu).move_to([0, -0.55, 0])
        menu.move_to(sheet)
        assert sheet.get_top()[1] < 2.62 and sheet.get_bottom()[1] > -3.65 and sheet.width < 13.5, sheet.width
        shade = soft_shadow(sheet)
        n = ValueTracker(0)
        count = live_number(n, fmt="{:.0f} tools", fs=30, color=deep(CONN_C, 0.1),
                            anchor=lambda m: m.move_to([6.75 - m.width / 2, 3.42, 0]), weight="BOLD")
        big = VGroup(shade, sheet)
        self.play(FadeOut(VGroup(win, q, b, w, locks, c.cable, c.plug)),
                  ReplacementTransform(VGroup(c.shade, c.sheet), big), FadeOut(c.body, scale=1.4), run_time=0.45)
        heads = [g.head for g in menu.groups.values()]
        items = menu.in_order()
        self.add(count)
        run = self.span("tools", floor=1.0)
        self.play(LaggedStart(*[FadeIn(h, shift=DOWN * 0.1) for h in heads], lag_ratio=0.3, run_time=0.8),
                  LaggedStart(*[FadeIn(it, shift=RIGHT * 0.12) for it in items], lag_ratio=0.06, run_time=run),
                  n.animate(rate_func=linear).set_value(len(items)), run_time=run)
        self.hold(ambient=lambda rt: [Throb(count, rt, amp=0.06)])

        self.voice(VO["s4b"])
        marks = {}
        for t, phrase in zip(SAID_TOOLS, ("Get an issue", "Search issues", "Create a page")):
            it = menu.items[t]
            col = PRODUCT_C[product_of(t)]
            tile = flat(RoundedRectangle(width=it.name.width + 0.5, height=0.3, corner_radius=0.07), tint(col, 0.2))
            tile.move_to(VGroup(it.dot, it.name))
            tile.set_z_index(1)  # over the card, under the names (z 2)
            self.cue(phrase, ambient=(lambda rt, ms=list(marks.values()): throbs(ms, rt, amp=0.03)) if marks else None)
            self.play(FadeIn(tile), it.name.animate.set_color(deep(col, 0.2)), it.dot.animate.scale(1.5), run_time=0.45)
            marks[t] = VGroup(tile, it)
        self.cue("Each one", ambient=lambda rt: throbs(list(marks.values()), rt, amp=0.03))
        dots = [it.dot for it in items]
        self.play(LaggedStart(*[d.animate(rate_func=there_and_back).scale(1.8) for d in dots],
                              lag_ratio=0.04), run_time=self.span(floor=1.6, cap=2.6))
        self.settle(ambient=lambda rt: throbs(list(marks.values()), rt, amp=0.03))
        self.wipe()

    # ---- 5 · What happens when you ask? ------------------------------------------ #
    def scene_call(self):
        self.header("What happens when you ask?", CONN_C)
        win = self.chat()
        c = self.connector(win, with_key=True)
        b = self.board()
        w = self.wire(c, b)
        locks = self.locked_board(b)
        q, call, res, ans = self.conversation(win)

        self.play(FadeIn(VGroup(win, c, b, w, locks)), run_time=0.6)
        self.voice(VO["s5a"])
        self.cue("ask again")
        self.play(FadeIn(q, shift=UP * 0.15), run_time=0.5)
        self.cue("picks a tool", ambient=lambda rt: [Throb(q, rt, amp=0.03)])
        self.play(FadeIn(call.box, shift=UP * 0.1), FadeIn(call.head), FadeIn(call.keys), run_time=0.6)
        self.cue("fills in the blanks", ambient=lambda rt: [Throb(call.head, rt, amp=0.04)])
        vals = call.values
        rt = self.span(floor=1.2, cap=2.2)
        self.play(LaggedStart(*[LaggedStart(*[FadeIn(g) for g in v.body.submobjects], lag_ratio=0.4) for v in vals],
                              lag_ratio=0.8), run_time=rt)
        self.add(vals)
        self.hold(ambient=lambda rt: [Throb(vals, rt, amp=0.02)])

        self.voice(VO["s5b"])
        self.cue("ask you first")
        self.play(FadeIn(call.buttons, scale=0.8), run_time=0.4)
        self.cue("you say yes", ambient=lambda rt: throbs(list(call.buttons), rt, amp=0.08))
        y = call.yes
        # the colour first, then the press (one animation per mobject: a parent's would undo its children's)
        self.play(y.ring.animate.set_fill(YOU_C, opacity=1.0), y.mark.animate.set_color(PANEL),
                  call.no.animate.set_opacity(0.35), run_time=0.3)
        self.play(Throb(y, 0.35, period=0.35, amp=0.15))
        self.hold(ambient=lambda rt: [Throb(y, rt, amp=0.08)])

        self.voice(VO["s5c"])
        # the call, with your key, out of the window and along the cable to the server; then on to Jira
        sx = win.sockets[0].get_center()[0]
        path = polyline(call.box.get_right() + LEFT * 0.1, [sx, call.box.get_center()[1], 0], [sx, STAGE_Y, 0],
                        c.sheet.get_left())
        path2 = Line(c.sheet.get_right(), w.get_end())
        self.cue("runs the search")
        self.play(Travel(glow_dot(APP_C, r=0.08), path, run_time=0.9), run_time=0.9)
        self.cue("with your key", ambient=lambda rt: [Throb(c.body, rt, amp=0.03)])
        rider = c.key.copy().scale(0.8)
        self.play(Travel(rider, Line(c.key.get_center(), c.sheet.get_left() + UP * 0.25), run_time=0.7), run_time=0.7)
        self.play(Travel(glow_dot(APP_C, r=0.08), path2, run_time=0.6), run_time=0.6)
        self.cue("Three tickets")
        tiles = [b.tiles[i] for i in BLOCKERS]
        self.play(*[t.animate.set_fill(tint(APP_C, 0.2)) for t in tiles],
                  *[b.rows[i].animate(rate_func=there_and_back).shift(LEFT * 0.06) for i in BLOCKERS], run_time=0.5)
        self.cue("come back", ambient=lambda rt: throbs([b.rows[i] for i in BLOCKERS], rt, amp=0.04))
        back = polyline(w.get_end(), c.sheet.get_right(), c.sheet.get_left(), [sx, STAGE_Y, 0],
                        [sx, res.box.get_center()[1], 0], res.box.get_right() + LEFT * 0.1)
        token = VGroup(*[glow_dot(APP_C, r=0.07) for _ in range(3)])
        self.play(LaggedStart(*[Travel(d, back, run_time=1.0) for d in token], lag_ratio=0.25), run_time=1.4)
        self.play(FadeIn(res.box, shift=LEFT * 0.15),
                  LaggedStart(*[FadeIn(ln, shift=LEFT * 0.15) for ln in res.lines], lag_ratio=0.25), run_time=0.7)
        self.hold(ambient=lambda rt: [Throb(res.lines, rt, amp=0.02)])

        self.voice(VO["s5d"])
        self.cue("reads them", ambient=lambda rt: [Throb(res.lines, rt, amp=0.02)])
        self.play(LaggedStart(*[ln.animate(rate_func=there_and_back).set_color(deep(APP_C, 0.2)) for ln in res.lines],
                              lag_ratio=0.3), run_time=0.6)
        self.cue("and answers")
        self.play(LaggedStart(*[FadeIn(g) for g in ans.body.submobjects], lag_ratio=0.15), run_time=0.9)
        self.add(ans)
        self.settle(ambient=lambda rt: [Throb(ans, rt, amp=0.03)])
        self.wipe()

    # ---- 6 · What else plugs in? --------------------------------------------------- #
    def scene_many(self):
        self.header("What else plugs in?", CONN_C)
        ys = [1.72, 0.32, -1.08, -2.48]
        win = ChatWindow(socket_ys=[0] * 4)
        win.move_to([-2.75, CHAT_C[1], 0])
        for sock, y in zip(win.sockets, ys):
            sock.set_y(y)
        talk = VGroup(*self.conversation(win))  # the conversation so far: the window is the same
        call = talk[1]
        call.yes.ring.set_fill(YOU_C, opacity=1.0)
        call.yes.mark.set_color(PANEL)
        call.no.set_opacity(0.35)
        names = [("Atlassian", "mcp.atlassian.com"), ("Google Drive", None), ("Slack", None), ("Notion", None)]

        def build(w=None):
            out = []
            for i, ((name, host), y) in enumerate(zip(names, ys)):
                k = Connector(name, host, fs=25, cable_len=0.95, with_key=True, show_host=host is not None,
                              menu_count=len(TOOLS) if host else None, w=w, pad=0.3)
                k.shift([self.socket_x(win, i) - k.tip_x(), y - k.sheet.get_center()[1], 0])
                out.append(k)
            return out

        # one size for every card: they are the same kind of thing
        first = build()
        cards = build(max(max(k.sheet.width for k in first), 3.6))
        for k in cards[1:]:  # and one height
            h = cards[0].sheet.height
            new = RoundedRectangle(width=k.sheet.width, height=h, corner_radius=0.14, stroke_color=CONN_C,
                                   stroke_width=2.5).set_fill(PANEL, opacity=1.0).move_to(k.sheet)
            k.sheet.become(new)
            k.shade.become(soft_shadow(new))
        a = cards[0]
        assert a.sheet.get_right()[0] < 6.75 and win.sheet.get_left()[0] > -6.75
        assert all(x.sheet.get_bottom()[1] > y.sheet.get_top()[1] + 0.2 for x, y in zip(cards, cards[1:]))
        assert all(k.key.get_left()[0] > win.sheet.get_right()[0] + 0.05 for k in cards), "a key overlaps the window"

        self.voice(VO["s6a"])
        self.play(FadeIn(win), FadeIn(talk), FadeIn(a), run_time=0.6)
        self.cue("same way", ambient=lambda rt: [Throb(a.body, rt, amp=0.03)])
        self.play(glow(a.sheet, deep(CONN_C, 0.2), rt=0.8), run_time=0.8)
        self.cue("A server", ambient=lambda rt: [Throb(a.body, rt, amp=0.03)])
        self.play(a.url.animate(rate_func=there_and_back).set_color(deep(CONN_C, 0.2)), run_time=0.7)
        self.cue("a menu of tools", ambient=lambda rt: [Throb(a.url, rt, amp=0.04)])
        self.play(Indicate(a.menu, color=deep(CONN_C, 0.2), scale_factor=1.2), run_time=0.7)
        self.cue("a key", ambient=lambda rt: [Throb(a.menu, rt, amp=0.06)])
        self.play(Indicate(a.key, color=deep(CONN_C, 0.3), scale_factor=1.3), run_time=0.7)
        self.hold(ambient=lambda rt: [Throb(a.key, rt, amp=0.08)])

        self.voice(VO["s6b"])
        for k, phrase in zip(cards[1:], ("Google Drive", "Slack", "Notion")):
            k.plug.shift(RIGHT * 0.6)
            k.stretch(k.cable.get_start(), k.jack.get_right())
            self.cue(phrase)
            self.play(FadeIn(k, shift=LEFT * 0.3), run_time=0.4)
            self.play(k.plug_in(k.tip_x() - 0.6, run_time=0.35))
        self.cue("unplug them", ambient=lambda rt: throbs([k.plug for k in cards], rt, amp=0.06))
        s = cards[2]
        self.play(FadeOut(s.key, scale=0.6), run_time=0.3)
        s.plug.remove(s.key)
        self.play(s.plug_in(s.tip_x() + 0.6, run_time=0.5))
        self.play(s.title.animate.set_color(QUIET_C), s.sheet.animate.set_stroke(QUIET_C),
                  s.cable.animate.set_stroke(QUIET_C), s.jack.animate.set_fill(QUIET_C),
                  s.prongs.animate.set_fill(QUIET_C), run_time=0.5)
        self.hold(ambient=lambda rt: [Throb(s.plug, rt, amp=0.06)])

        self.voice(VO["s6c"])
        live = [k for k in cards if k is not s]
        self.cue("stays the same")
        edge = win.edge(deep(MUTED, 0.3), width=4.5)
        self.play(Create(edge), run_time=0.7)
        self.cue("what it can reach", ambient=lambda rt: [Throb(edge, rt, amp=0.01)])

        def reach(rt):
            n = max(1, int(rt / 1.3))
            return [Succession(*[LaggedStart(*[Travel(glow_dot(CONN_C, r=0.055), k.cable_path(), run_time=0.6)
                                               for k in live], lag_ratio=0.2) for _ in range(n)], run_time=rt)]

        self.play(*reach(1.3), run_time=1.3)
        self.settle(ambient=reach)
        self.wipe()


class _Base(_Common, ExplainerScene):
    pass


# ---- renderable scenes ------------------------------------------------------------ #
class Intro(_Base):
    def construct(self):
        self.play_intro()


class Alone(_Base):
    def construct(self):
        self.scene_alone()


class Bridge(_Base):
    def construct(self):
        self.scene_bridge()


class Signin(_Base):
    def construct(self):
        self.scene_signin()


class Menu(_Base):
    def construct(self):
        self.scene_menu()


class Call(_Base):
    def construct(self):
        self.scene_call()


class Many(_Base):
    def construct(self):
        self.scene_many()


class Outro(_Base):
    def construct(self):
        self.play_outro()
