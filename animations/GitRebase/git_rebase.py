"""git rebase: replaying your work on top of main.

A short film made to be narrated (``voice`` / ``cue``): the commit graph and a terminal
carry it, each scene keeps one caption, its takeaway. Everything on screen happened in
one real repository (``data/bake.py``): Ben's main, Ana's feature branch, Sam's clone.

STORYBOARD (question | hero visual | what moves | takeaway)

    1 fork      what is the problem?      the commit graph: main (Ben, blue) and
                feature (Ana, green), real hashes; Ana's terminal
                | A, B pop; Ana's commands are typed and her three commits pop on their
                own lane; Ben's two land on main and Ana fetches them (origin/main
                moves); B glows (the fork); a dashed merge commit ties the lines, then
                is undone as "merge" is retyped "rebase"
                | "Two ways to catch up: merge, or rebase."
    2 replay    what does rebase do?      the same graph and terminal
                | a spark walks back from Ana's tip to B (the merge base); a patch
                (+5 -0, one square per line) peels off each commit; the patches slide
                aside; HEAD jumps to main's tip; each patch flies down and lands as a
                new, still unnamed commit while git's "Rebasing (1/3)" ticks; the new
                commits' names roll in; the feature label flies to the new tip and the
                old commits turn into ghosts; a spark runs down the straight line
                | "Rebase replays your commits on top of main."
    3 name      why a new hash?           the commit object of b2175a9 (git cat-file),
                its full SHA-1 above it
                | the hash is computed from the bytes; the highlight walks tree,
                parent, author, committer, message; the name dims while parent, tree
                and commit time roll to their new values; author and message stay; the
                hash rolls to c9416e1
                | "Same change, new parent: a new commit."
    4 rule      when not to?              the graph after the rebase, ghosts included;
                then Sam's git log
                | origin/feature brings the old commits back; Sam's commit lands on
                them; the push is rejected (git's real message), then forced:
                origin/feature jumps and the old commits are ghosts again; Sam's own
                window fetches and merges, his labels appear on the merge commit; the
                graph collapses into Sam's log, where each of Ana's changes appears
                twice under two hashes
                | "Rebase what only you have. Merge what is shared."

Persistent motif: the commit graph of one repository (same places, same hashes, same
colours in scenes 1, 2 and 4) and the terminal. Colour is a language: Ben blue, Ana
green, Sam lilac; gold for the merge base and HEAD; amber for a new name; a dashed
ring for a commit no label points to.

Data: ``data/repo.json`` (written by ``data/bake.py``, which asserts the story).
Scenes render alone (``./render.sh replay --quick --check``) or stitched
(``./render.sh --stitch``). Pacing: ``GR_VOICE=0`` (pace for a reader at ``GR_WPS``),
``GR_QUICK``.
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

F = json.loads((HERE / "data" / "repo.json").read_text())
SHA, SHORT, AUTHOR, MSG = F["sha"], F["short"], F["author"], F["message"]
VOICE = load_voice(HERE / "narration" / "voice.json", "GR")

NOTES = {
    "fork": "A real repository, built and checked by data/bake.py (git 2.50.1): every hash on screen is git's own",
    "replay": "git rebase origin/main, run on that repository: its output and its hashes",
    "name": "git cat-file -p, before and after the rebase. The name is the SHA-1 of these bytes, behind a short header",
    "rule": "Real push, fetch and merge output. Chacon & Straub, Pro Git (2nd ed.), \"The Perils of Rebasing\"",
}

# ---- the narration (one entry per beat) ----------------------------------------- #
INTRO_VO = "Your branch has fallen behind main. Here is what git rebase really does to your commits."
VO = {
    "fork": [
        "This is a real repository. Ana branches off main, and makes three commits of her own.",
        "Meanwhile, Ben pushes two commits to main, and Ana fetches them. The two lines have forked.",
        "To catch up, Ana could merge: a new commit that ties the two lines together.",
        "Or she can rebase.",
    ],
    "replay": [
        "Ana runs git rebase origin main. First, git finds where her branch left main.",
        "It takes the change each commit made, and sets them aside.",
        "Then it moves to the tip of main, and replays them, one by one.",
        "Each replay is a brand new commit, with a new name.",
        "Last, the branch label moves to the new tip. One straight line.",
    ],
    "name": [
        "Why a new name? A commit is named by a hash of its own contents: the snapshot, "
        "the parent, the author, the committer, the message.",
        "Rebase gives the change a new parent, a new snapshot, and a new commit time.",
        "Same author, same message, but new bytes. So, a different hash.",
    ],
    "rule": [
        "But Ana had already pushed her old commits, and Sam built on them.",
        "The server still has the old ones, so git refuses her rewrite. She forces it through.",
        "Sam fetches the rewritten branch, and merges it into his own.",
        "Now his history holds every one of Ana's changes twice, under two names.",
        "So the rule: rebase only what nobody else has. Once it is shared, merge.",
    ],
}

# ---- where every commit sits (the same in scenes 1, 2 and 4) --------------------- #
X0, DX = -5.3, 1.6
FY, MY = 0.4, -1.4  # Ana's lane, main
MID = (FY + MY) / 2
COL = {"A": 0, "B": 1, "F": 2, "G": 3, "C": 2, "D": 3, "E": 4, "C'": 4, "D'": 5, "E'": 6,
       "S": 5, "M": 6, "X": 5}
ON_MAIN = {"A", "B", "F", "G", "C'", "D'", "E'"}
STAGE_X = {"C": X0 + 5 * DX, "D": X0 + 6 * DX, "E": X0 + 7 * DX}  # the patches, set aside
UNNAMED = "·" * 7  # a commit being made, before its name is shown


def P(k):
    return np.array([X0 + COL[k] * DX, MY if k in ON_MAIN else FY, 0.0])


def tag_at(k, level=0):
    """Where a label sits on commit ``k``: right above the dot, then stacked above."""
    return P(k) + UP * (R + 0.33 + 0.5 * level)


def below(k, dy=0.0):
    """Under the commit's name: the remote labels."""
    return P(k) + DOWN * (1.05 + dy)


def link_path(a, b):
    """The link from parent ``a`` to child ``b``: along a lane, straight up, or an elbow."""
    pa, pb = P(a), P(b)
    if abs(pa[1] - pb[1]) < 1e-6 or abs(pa[0] - pb[0]) < 1e-6:
        return Line(pa, pb)
    if b == "X" and a in ON_MAIN:  # a merge reaching down to main: the middle lane
        return route(pa, [pa[0], MID], [pb[0], MID], pb)
    return route(pa, [pa[0], pb[1]], pb)


def link(a, b, color, ghost=False):
    m = link_path(a, b).set_stroke(GHOST_C if ghost else color, 5, opacity=0.9)
    m.set_z_index(1)
    return m


def commit_commands():
    return [f'git add . && git commit -m "{MSG[k]}"' for k in "CDE"]


OLD_LINKS = (("B", "C"), ("C", "D"), ("D", "E"))


class _Common(NarratedMixin):
    pace = Pace.from_env("GR", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "git rebase"
    SUBTITLE = "Replaying your work on top of main"
    TAGLINE = "one real repository, replayed commit by commit"
    RECAP = "Rebase what only you have. Merge what is shared."
    RULE_COLOR = ANA_C
    TRACE_ENV = "GR_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("GR_WPS", 2.6))
    VO_PAD = 0.6
    SCENES = ("fork", "replay", "name", "rule")

    def intro_emblem(self):
        a, b, c = [0.0, -0.18, 0], [0.42, -0.18, 0], [0.84, 0.2, 0]
        line = route(a, [0.5, -0.18], [0.5, 0.2], c).set_stroke(ANA_C, 4)
        base = Line(a, [0.9, -0.18, 0]).set_stroke(BEN_C, 4)
        dots = VGroup(*[Dot(p, radius=0.09, color=col) for p, col in
                        ((a, BEN_C), (b, BEN_C), ([0.9, -0.18, 0], BEN_C), (c, ANA_C))])
        return VGroup(base, line, dots)

    def say(self, text, color=INK, fs=None, y=CAPTION_Y + 0.12, weight="MEDIUM"):
        """The caption, a little higher: clear of the source line under it."""
        return super().say(text, color=color, fs=fs, y=y, weight=weight)

    def chapter(self, label, color, note):
        h = self.section_header(label, color)
        foot = self.note(note)
        self.head, self.foot = h, foot
        self.play(FadeIn(h, shift=DOWN * 0.2), FadeIn(foot), run_time=0.5)
        return h, foot

    # ---- the graph -------------------------------------------------------------- #
    def mk(self, k, ghost=False):
        # the merge commit's second link arrives from below: its name goes on top
        c = Commit(SHORT[k], AUTHOR[k], P(k), hash_up=(k == "M"))
        if ghost:
            c.as_ghost()
        self.g[k] = c
        return c

    def mkl(self, a, b, ghost=False):
        m = link(a, b, PERSON_C[AUTHOR[b]], ghost=ghost)
        self.l[(a, b)] = m
        return m

    def amb(self, *mobs, amp=0.07):
        return lambda rt: throbs(list(mobs), rt, amp=amp)

    def old_commits(self, live):
        """Ana's old commits, as live commits (a label reaches them) or as ghosts."""
        g = self.g
        anims = [g[k].unghost() if live else g[k].ghost() for k in "CDE"]
        anims += [self.l[p].animate.set_stroke(ANA_C if live else GHOST_C, opacity=0.9 if live else 0.5)
                  for p in OLD_LINKS]
        return anims

    def forked(self):
        """Scene 1's last picture: the fork, and Ana's command typed but not run."""
        self.g, self.l = {}, {}
        for k in "ABFGCDE":
            self.add(self.mk(k))
        for a, b in (("A", "B"), ("B", "F"), ("F", "G"), *OLD_LINKS):
            self.add(self.mkl(a, b))
        self.main_tag = branch_tag("origin/main", BEN_C).move_to(below("G"))
        self.feat_tag = branch_tag("feature", ANA_C).move_to(tag_at("E"))
        self.add(self.main_tag, self.feat_tag)
        t = self.term = Terminal(title="ana: ~/shop")
        t.add_now("ana $ git fetch", user="ana")
        t.add_now(F["ana_fetch"][0])
        t.add_now("ana $ git rebase origin/main", user="ana")
        t.park_cursor()
        self.add(t)

    def rebased(self):
        """Scene 2's last picture: the straight line, the old commits as ghosts."""
        self.g, self.l = {}, {}
        for k in ("A", "B", "F", "G", "C'", "D'", "E'"):
            self.add(self.mk(k))
        for k in "CDE":
            c = self.mk(k, ghost=True)
            c.ring.set_stroke(opacity=0.55)
            c.ini.set_opacity(0.55)
            c.hash.set_opacity(0.55)
            self.add(c)
        for a, b in (("A", "B"), ("B", "F"), ("F", "G"), ("G", "C'"), ("C'", "D'"), ("D'", "E'")):
            self.add(self.mkl(a, b))
        for a, b in OLD_LINKS:
            self.add(self.mkl(a, b, ghost=True).set_stroke(opacity=0.5))
        self.main_tag = branch_tag("origin/main", BEN_C).move_to(below("G"))
        self.feat_tag = branch_tag("feature", ANA_C).move_to(tag_at("E'"))
        self.head_tag = head_tag().move_to(tag_at("E'", 1))
        self.add(self.main_tag, self.feat_tag, self.head_tag)
        t = self.term = Terminal(title="ana: ~/shop")
        t.add_now("ana $ git rebase origin/main", user="ana")
        t.add_now(F["rebase_output"][-1], color=GOOD)
        self.add(t)

    # ====================================================================== #
    # 1 · Two lines of work
    # ====================================================================== #
    def scene_fork(self):
        self.g, self.l = {}, {}
        t = self.term = Terminal(title="ana: ~/shop")
        self.chapter("1 · Two lines", ANA_C, NOTES["fork"])
        vo = VO["fork"]

        self.voice(vo[0])
        A, B = self.mk("A"), self.mk("B")
        main = self.main_tag = branch_tag("origin/main", BEN_C).move_to(below("A"))
        self.play(A.appear(), FadeIn(main, shift=UP * 0.1), FadeIn(t), run_time=0.6)
        self.play(Create(self.mkl("A", "B")), B.appear(), main.animate.move_to(below("B")),
                  run_time=0.7)
        self.cue("branches", ambient=self.amb(B))
        feat = self.feat_tag = branch_tag("feature", ANA_C)
        feat.next_to(main, RIGHT, buff=0.14)
        self.play(t.command("ana", "git switch -c feature", rt=0.8),
                  self.then(FadeIn(feat, shift=UP * 0.1, run_time=0.35), 0.8))
        self.cue("three")
        per = max(0.9, self.span() / 3) if not self.pace.quick else 0.4
        prev = "B"
        for k, cmd in zip("CDE", commit_commands(), strict=True):
            c = self.mk(k)
            self.play(t.command("ana", cmd, rt=0.6 * per))
            self.play(Create(self.mkl(prev, k)), c.appear(), feat.animate.move_to(tag_at(k)),
                      run_time=0.35 * per)
            prev = k
        t.hide_cursor()
        self.hold(ambient=self.amb(self.g["E"]))

        self.voice(vo[1])
        self.cue("two commits")
        prev = "B"
        for k in "FG":
            c = self.mk(k)
            self.play(Create(self.mkl(prev, k)), c.appear(), run_time=0.6)
            prev = k
        self.cue("fetches", ambient=self.amb(self.g["G"]))
        self.play(t.command("ana", "git fetch", rt=0.4))
        t.hide_cursor()
        self.play(t.push(F["ana_fetch"][0]), main.animate.move_to(below("G")), run_time=0.6)
        self.cue("forked", ambient=self.amb(self.g["G"]))
        ring = Circle(radius=R + 0.12).set_stroke(BASE_C, 5).move_to(P("B")).set_z_index(6)
        self.play(Create(ring), ripple(self.g["B"].body, color=BASE_C), run_time=0.8)
        self.hold(ambient=self.amb(self.g["E"], self.g["G"]))
        self.play(FadeOut(ring), run_time=0.4)

        self.voice(vo[2])
        self.cue("merge", ambient=self.amb(self.g["E"], self.g["G"]))
        x = DashedVMobject(Circle(radius=R), num_dashes=12).set_stroke(ANA_C, 4).move_to(P("X"))
        xi = txt("A", fs=21, color=ANA_C, weight="BOLD").move_to(P("X"))
        disc = Circle(radius=R).set_fill(BG, 1).set_stroke(width=0).move_to(P("X"))
        mx = VGroup(disc, x, xi).set_z_index(5)  # opaque: the links stop at its ring
        self.play(t.command("ana", "git merge origin/main", rt=0.8),
                  self.then(GrowFromCenter(mx), 0.6))
        self.cue("ties")
        ties = [DashedVMobject(link_path(a, "X"), num_dashes=n).set_stroke(ANA_C, 4, opacity=0.9)
                for a, n in (("E", 8), ("G", 22))]
        for m in ties:
            m.set_z_index(1)
        self.play(*[Create(m) for m in ties], run_time=0.9)
        self.hold(ambient=self.amb(mx))

        self.voice(vo[3])
        self.play(self.keep("Two ways to catch up: merge, or rebase."))
        self.cue("rebase")
        row = t.rows[-1]
        self.play(t.retype(row, len("ana $ git "), "rebase origin/main", rt=1.0),
                  *[Uncreate(m) for m in ties], ShrinkToCenter(mx), run_time=1.0)
        self.settle(ambient=self.amb(self.g["E"], self.g["G"]))
        self.handoff()

    def handoff(self):
        """End a scene whose last picture the next one starts from: only the
        chapter's furniture leaves."""
        self._trace_flush()
        out = [m for m in (self.head, self.foot, self._cap) if m is not None and m in self.mobjects]
        self.play(*[FadeOut(m) for m in out], run_time=0.6)
        self._cap = None

    # ====================================================================== #
    # 2 · Replay
    # ====================================================================== #
    def scene_replay(self):
        self.forked()
        g, t = self.g, self.term
        head = self.head_tag = head_tag().move_to(tag_at("E", 1))
        self.play(FadeIn(head, shift=DOWN * 0.1), run_time=0.4)
        self.chapter("2 · Replay", ANA_C, NOTES["replay"])
        vo = VO["replay"]

        self.voice(vo[0])
        self.cue("runs", ambient=self.amb(head))
        t.hide_cursor()
        self.play(glow(t.chrome[0], ANA_C, rt=0.8))
        self.cue("finds", ambient=self.amb(g["E"], g["G"]))
        back = route(P("E"), P("C"), [P("B")[0], FY], P("B"))
        self.play(Travel(glow_dot(BASE_C, r=0.09), back, run_time=1.1))
        ring = Circle(radius=R + 0.12).set_stroke(BASE_C, 5).move_to(P("B")).set_z_index(6)
        mb = txt("merge base", fs=20, color=BASE_C, weight="MEDIUM")
        mb.next_to(g["B"].hash, DOWN, buff=0.16)
        self.play(Create(ring), FadeIn(mb, shift=UP * 0.1), run_time=0.6)
        self.hold(ambient=self.amb(g["B"]))

        self.voice(vo[1])
        self.cue("change", ambient=self.amb(g["C"], g["D"], g["E"]))
        cards = {k: patch_card(F["numstat"][k][0]).move_to(P(k)) for k in "CDE"}
        # the change is copied off each commit; the commits stay where they are
        self.play(LaggedStart(*[FadeIn(cards[k], scale=0.4) for k in "CDE"], lag_ratio=0.3),
                  run_time=1.2)
        self.cue("aside")
        self.play(*[cards[k].animate.set_x(STAGE_X[k]) for k in "CDE"], run_time=1.0,
                  rate_func=rate_functions.ease_in_out_cubic)
        self.hold(ambient=lambda rt: throbs([cards[k] for k in "CDE"], rt, amp=0.04))

        self.voice(vo[2])
        self.cue("tip", ambient=lambda rt: throbs([cards[k] for k in "CDE"], rt, amp=0.04))
        # HEAD leaves the branch (detached) for main's tip
        self.play(head.animate.move_to(tag_at("G")), FadeOut(ring), FadeOut(mb),
                  run_time=0.7, rate_func=rate_functions.ease_in_out_cubic)
        self.cue("replays")
        per = max(1.0, self.span() / 3) if not self.pace.quick else 0.5
        prev = "G"
        for i, k in enumerate("CDE"):
            kk = k + "'"
            dst = P(kk)
            src = cards[k].get_center()
            path = CubicBezier(src, [src[0], MY + 0.25, 0], [dst[0] + 0.7, MY, 0], dst)
            c = Commit(UNNAMED, "Ana", dst)  # its name comes on "a new name"
            g[kk] = c
            # git says which commit it is replaying, then replays it
            counter = t.push(F["rebase_output"][i], color=MUTED) if i == 0 else t.rewrite(F["rebase_output"][i])
            self.play(fly(cards[k], path, 0.55 * per, end_scale=0.35), counter, run_time=0.55 * per)
            self.remove(cards[k])
            self.play(c.appear(rt=0.3 * per), Create(self.mkl(prev, kk)),
                      head.animate.move_to(tag_at(kk)), run_time=0.3 * per)
            prev = kk
        self.hold(ambient=self.amb(g["E'"]))

        self.voice(vo[3])
        self.cue("brand new", ambient=self.amb(g["E'"]))
        self.play(LaggedStart(*[ripple(g[k + "'"].body, color=ANA_C) for k in "CDE"], lag_ratio=0.2),
                  run_time=0.9)
        self.cue("new name")
        self.play(*[Roll(g[k + "'"].hash, SHORT[k + "'"], color=NEW_C, seed=i * 31)
                    for i, k in enumerate("CDE")], run_time=1.1)
        self.hold(ambient=self.amb(*[g[k + "'"] for k in "CDE"]))

        self.voice(vo[4])
        self.cue("branch label")
        feat = self.feat_tag
        # the label moves; only now does nothing point at the old commits
        self.play(self.keep("Rebase replays your commits on top of main."),
                  feat.animate.move_to(tag_at("E'")), head.animate.move_to(tag_at("E'", 1)),
                  run_time=0.8, rate_func=rate_functions.ease_in_out_cubic)
        self.play(*self.old_commits(live=False), t.rewrite(F["rebase_output"][-1], color=GOOD),
                  run_time=0.6)
        self.cue("straight line")
        self.play(Travel(glow_dot(GOLD, r=0.1), Line(P("A"), P("E'")), run_time=1.4),
                  *[g[k].ghost_dim(0.55) for k in "CDE"], run_time=1.4)
        self.settle(ambient=self.amb(*[g[k] for k in ("C'", "D'", "E'")], amp=0.04))
        self.wipe()

    # ====================================================================== #
    # 3 · A new name
    # ====================================================================== #
    def scene_name(self):
        self.chapter("3 · A new name", NEW_C, NOTES["name"])
        vo = VO["name"]
        before = F["object_before"]["C"].splitlines()
        after = F["object_after"]["C"].splitlines()
        fs = 24
        card = Terminal(cols=48, rows=len(before), fs=fs, right=6.0, top=1.55, pitch=0.5,
                        title=f"git cat-file -p {SHORT['C']}")
        card.hide_cursor()
        cw, bg = card.cw, card.chrome[0]
        rows = []
        for i, ln in enumerate(before):
            if not ln:
                rows.append(None)
                continue
            key, val = ln.split(" ", 1) if i < 4 else ("", ln)
            y = card.y0 - i * card.PITCH
            k = mline(key, fs, MUTED).align_to([card.x0, 0, 0], LEFT).set_y(y) if key else None
            x = card.x0 + ((len(key) + 1) * cw if key else 0)
            if key in ("author", "committer"):  # who, then when: only the when can change
                who, when = val.rsplit(" ", 2)[0], " ".join(val.rsplit(" ", 2)[1:])
                w = mline(who, fs, INK).align_to([x, 0, 0], LEFT).set_y(y)
                v = mline(when, fs, INK).align_to([x + (len(who) + 1) * cw, 0, 0], LEFT).set_y(y)
                rows.append((k, VGroup(w, v)))
                rows[-1][1].when = v
            else:
                v = mline(val, fs, INK)
                v.align_to([x, 0, 0], LEFT).set_y(y)
                rows.append((k, v))
        body = VGroup(*[m for r in rows if r for m in r if m is not None]).set_z_index(11)
        hints = ["snapshot", "parent", "author", "committer", None, "message"]
        notes = {}
        for i, h in enumerate(hints):
            if h:
                n = txt(h, fs=22, color=MUTED)
                n.move_to([bg.get_right()[0] + 0.3, card.y0 - i * card.PITCH, 0], aligned_edge=LEFT)
                notes[i] = n
        full = SHA["C"]
        h_short = mline("0" * 7, 28, GOLD, weight="BOLD")
        h_rest = mline("0" * 33, 28, MUTED)
        cw28 = mono("0" * 40, fs=28).width / 40
        h_rest.align_to([h_short.get_left()[0] + 7 * cw28, 0, 0], LEFT)
        hash_row = VGroup(h_short, h_rest)
        hash_row.move_to([bg.get_x(), bg.get_top()[1] + 0.75, 0])
        up = arr(bg.get_top() + UP * 0.02, [bg.get_x(), hash_row.get_bottom()[1], 0], color=MUTED, sw=3, buff=0.08)
        sha_lbl = txt("SHA-1", fs=18, color=MUTED).next_to(up, RIGHT, buff=0.14)
        group = VGroup(card.chrome, body, *notes.values(), hash_row, up, sha_lbl)
        shift = np.array([-group.get_x(), -0.15 - group.get_y(), 0])
        for m in (card.chrome, body, *notes.values(), hash_row, up, sha_lbl):
            m.shift(shift)

        self.voice(vo[0])
        self.play(FadeIn(card.chrome, shift=UP * 0.1), run_time=0.5)
        self.play(LaggedStart(*[FadeIn(VGroup(*[m for m in r if m is not None]), shift=RIGHT * 0.1)
                                for r in rows if r], lag_ratio=0.15), run_time=1.0)
        self.add(hash_row.set_opacity(0.25))
        self.cue("hash")
        flow = Line(bg.get_top(), hash_row.get_bottom())
        self.play(GrowArrow(up), FadeIn(sha_lbl), hash_row.animate.set_opacity(1), run_time=0.4)
        self.play(Roll(h_short, full[:7], seed=3), Roll(h_rest, full[7:], seed=5),
                  stream(flow, GOLD, n=6, run_time=1.2), run_time=1.2)
        hl = None
        for word, i in (("snapshot", 0), ("parent", 1), ("author", 2), ("committer", 3), ("message", 5)):
            self.cue(word)
            row = rows[i][1]
            bar = Rectangle(width=bg.width - 0.2, height=row.height + 0.16)
            bar.set_fill(GOLD, 0.13).set_stroke(width=0).move_to([bg.get_x(), row.get_y(), 0])
            bar.set_z_index(10.5)
            lit = [notes[i].animate.set_color(INK)]
            dim = [n.animate.set_color(MUTED) for j, n in notes.items() if j != i]
            if hl is None:
                hl = bar
                self.play(FadeIn(bar), *lit, run_time=0.3)
            else:
                self.play(Transform(hl, bar), *lit, *dim, run_time=0.3)
        self.hold()
        self.play(FadeOut(hl), *[n.animate.set_color(MUTED) for n in notes.values()], run_time=0.4)

        self.voice(vo[1])

        def roll_row(i, new_val, seed):
            v = getattr(rows[i][1], "when", rows[i][1])
            return Roll(v, new_val, color=NEW_C, seed=seed)

        new_vals = {}
        for i, ln in enumerate(after):
            if ln and i < 4:
                new_vals[i] = ln.split(" ", 1)[1]
        new_vals[3] = " ".join(new_vals[3].rsplit(" ", 2)[1:])  # the commit time
        self.cue("new parent")
        # the bytes change under the name: the name no longer holds, until it is recomputed
        self.play(roll_row(1, new_vals[1], 11), notes[1].animate.set_color(NEW_C),
                  hash_row.animate.set_opacity(0.25), card.title.animate.set_opacity(0.3), run_time=1.0)
        self.cue("new snapshot")
        self.play(roll_row(0, new_vals[0], 13), notes[0].animate.set_color(NEW_C), run_time=1.0)
        self.cue("commit time")
        self.play(roll_row(3, new_vals[3], 17), notes[3].animate.set_color(NEW_C), run_time=0.8)
        self.hold()

        self.voice(vo[2])
        self.cue("Same author")
        same = [rows[2][1], rows[5][1]]
        ticks = VGroup(*[make_tick(GOOD, sw=5, scale=0.7).next_to(notes[j], RIGHT, buff=0.15) for j in (2, 5)])
        self.play(self.keep("Same change, new parent: a new commit."),
                  *[m.animate.set_color(GOOD) for m in same], FadeIn(ticks), run_time=0.6)
        # the stale name breathes, waiting to be recomputed

        def pending(rt):
            cycles = max(1, round(rt / 1.2))

            def upd(m, a):
                m.set_opacity(0.25 + 0.35 * (0.5 - 0.5 * np.cos(2 * np.pi * cycles * a)))

            return [UpdateFromAlphaFunc(hash_row, upd, run_time=rt, rate_func=linear)]

        self.cue("different hash", ambient=pending)
        new = SHA["C'"]
        title = txt(f"git cat-file -p {SHORT['C' + "'"]}", fs=16, color=MUTED, font=MONO)
        title.move_to(card.title)
        self.play(Roll(h_short, new[:7], color=NEW_C, seed=19), Roll(h_rest, new[7:], seed=23),
                  stream(flow, NEW_C, n=6, run_time=1.2), Transform(card.title, title), run_time=1.3)
        self.play(ripple(h_short, color=NEW_C), run_time=0.7)
        self.settle(ambient=lambda rt: [Throb(h_short, rt, amp=0.04)])
        self.wipe()

    # ====================================================================== #
    # 4 · The one rule
    # ====================================================================== #
    def scene_rule(self):
        self.rebased()
        g, t = self.g, self.term
        for m in list(self.mobjects):
            self.remove(m)
        self.play(*[FadeIn(m) for m in (*g.values(), *self.l.values(), self.main_tag, self.feat_tag,
                                         self.head_tag, t)], run_time=0.6)
        self.chapter("4 · The one rule", BAD, NOTES["rule"])
        vo = VO["rule"]

        self.voice(vo[0])
        self.cue("pushed", ambient=self.amb(g["E'"]))
        # the server still points at the old commits: they are not ghosts there
        origin = branch_tag("origin/feature", INK).move_to(tag_at("E"))
        self.play(FadeIn(origin, shift=DOWN * 0.1), *self.old_commits(live=True), run_time=0.6)
        self.cue("Sam", ambient=self.amb(origin))
        S = self.mk("S")
        self.play(Create(self.mkl("E", "S")), S.appear(), run_time=0.6)
        self.hold(ambient=self.amb(S))

        self.voice(vo[1])
        self.cue("refuses", ambient=self.amb(S))
        self.play(t.command("ana", "git push", rt=0.4))
        t.hide_cursor()
        self.play(t.push(F["push_rejected"][0], color=BAD), glow(t.chrome[0], BAD, rt=0.9), run_time=0.9)
        self.cue("forces", ambient=self.amb(S))
        self.play(t.command("ana", "git push --force-with-lease", rt=0.7))
        t.hide_cursor()
        self.play(t.push(F["push_forced"][0], color=MUTED), run_time=0.4)
        self.play(origin.animate.move_to(below("E'")), *self.old_commits(live=False), run_time=0.8,
                  rate_func=rate_functions.ease_in_out_cubic)
        self.hold(ambient=self.amb(S))

        self.voice(vo[2])
        self.cue("fetches", ambient=self.amb(S))
        # Sam's machine: his own window, and Ana's local labels leave the picture
        st = Terminal(cols=66, fs=16, title="sam: ~/shop")
        self.play(FadeOut(t), FadeIn(st), FadeOut(self.feat_tag), FadeOut(self.head_tag), run_time=0.5)
        self.play(st.command("sam", "git fetch", rt=0.4))
        st.hide_cursor()
        self.play(st.push(F["sam_fetch"][0], color=MUTED), glow(origin[0], INK, rt=0.8), run_time=0.5)
        self.play(st.push(F["sam_fetch"][1], color=MUTED), run_time=0.35)
        self.cue("merges", ambient=self.amb(S))
        self.play(st.command("sam", "git merge origin/feature", rt=0.7))
        st.hide_cursor()
        M = self.mk("M")
        sam_feat = branch_tag("feature", SAM_C).next_to(M.body, RIGHT, buff=0.16)
        sam_head = head_tag().next_to(sam_feat, DOWN, buff=0.08)  # above it is M's name
        self.play(st.push(F["sam_merge_output"][0], rt=0.5), M.appear(), Create(self.mkl("S", "M")),
                  Create(self.mkl("E'", "M")), *self.old_commits(live=True),
                  FadeIn(sam_feat, shift=LEFT * 0.1), FadeIn(sam_head, shift=LEFT * 0.1), run_time=0.8)
        self.hold(ambient=self.amb(M))

        self.voice(vo[3])
        self.cue("history", ambient=self.amb(M))
        big, rows = self.log_window()
        order = [ln.split(" ", 1)[0] for ln in F["sam_log"]]
        key_of = {SHORT[k]: k for k in SHORT}
        moves = []
        for (bullet, h, msg), short in zip(rows, order, strict=True):
            c = g[key_of[short]]
            c.set_z_index(12)  # over the window, while they fly into it
            moves.append(ReplacementTransform(c.dot, bullet))
            moves.append(ReplacementTransform(c.hash, h))
            moves.append(FadeIn(msg, shift=LEFT * 0.2))
        rest = [*self.l.values(), self.main_tag, origin, sam_feat, sam_head, *[g[k].ring for k in g]]
        self.play(st.clear(rt=0.4), *[FadeOut(m) for m in rest],
                  ReplacementTransform(st.chrome, big.chrome), FadeIn(big.rows[0]), run_time=0.5)
        self.play(LaggedStart(*moves, lag_ratio=0.02), run_time=1.0)
        self.cue("twice")
        dup = {MSG[k]: [] for k in "CDE"}
        for (bullet, h, msg), line in zip(rows, F["sam_log"], strict=True):
            m = line.split(" ", 1)[1]
            if m in dup:
                dup[m].append((bullet, h, msg))
        bars = VGroup()
        for pair in dup.values():
            twins = VGroup()
            for bullet, h, msg in pair:
                bar = Rectangle(width=big.chrome[0].width - 0.3, height=big.PITCH * 0.92)
                bar.set_fill(NEW_C, 0.16).set_stroke(width=0).move_to([big.chrome[0].get_x(), h.get_y(), 0])
                bar.set_z_index(10.5)
                twins.add(bar)
            bars.add(twins)
        self.play(LaggedStart(*[FadeIn(b) for b in bars], lag_ratio=0.12),
                  *[r[1].animate.set_color(NEW_C) for pair in dup.values() for r in pair], run_time=0.8)
        self.hold(ambient=self.pulse(bars))

        self.voice(vo[4])
        self.play(self.keep("Rebase what only you have. Merge what is shared."))
        self.settle(ambient=self.pulse(bars))
        self.wipe()

    @staticmethod
    def pulse(bars, lo=0.07, hi=0.34, period=1.1):
        """The twins light up pair by pair: which two rows are the same change."""

        def go(rt):
            n = len(bars)
            steps = max(n, round(rt / period))

            def upd(m, a):
                ph = a * steps
                for j, twins in enumerate(m):
                    d = abs(((ph - j) % n + n / 2) % n - n / 2)  # distance to the lit pair
                    w = max(0.0, 1 - d)
                    twins.set_fill(opacity=lo + (hi - lo) * rate_functions.smooth(w))

            return [UpdateFromAlphaFunc(bars, upd, run_time=rt, rate_func=linear)]

        return go

    def log_window(self):
        """Sam's git log, in a terminal as large as the graph was."""
        n = len(F["sam_log"]) + 1
        big = Terminal(cols=71, rows=n, fs=19, right=5.9, top=2.8, title="sam: ~/shop")
        big.PITCH = 0.355
        bg = big.chrome[0]
        h = Terminal.BAR + 0.14 + n * big.PITCH + 0.14
        bg.stretch_to_fit_height(h).align_to([0, 2.8, 0], UP)
        big.y0 = 2.8 - Terminal.BAR - 0.14 - big.PITCH / 2
        big.hide_cursor()
        p = big.make_row("sam $ git log --oneline", user="sam")
        big._place(p, 0)
        big.rows = [p]
        rows = []
        for i, ln in enumerate(F["sam_log"], start=1):
            short, msg = ln.split(" ", 1)
            y = big.y0 - i * big.PITCH
            hm = mline(short, 19, MUTED).align_to([big.x0 + 0.42, 0, 0], LEFT).set_y(y)
            mm = mline(msg, 19, INK).align_to([big.x0 + 0.42 + 8 * big.cw, 0, 0], LEFT).set_y(y)
            who = {v: AUTHOR[k] for k, v in SHORT.items()}[short]
            b = Dot(radius=0.08, color=PERSON_C[who]).move_to([big.x0 + 0.12, y, 0])
            for m in (hm, mm, b):
                m.set_z_index(11)
            rows.append((b, hm, mm))
        return big, rows


class _Flat(_Common, Scene):
    pass


class Intro(_Flat):
    def construct(self):
        self.over_card(INTRO_VO)
        self.play_intro()


class Fork(_Flat):
    def construct(self):
        self.scene_fork()


class Replay(_Flat):
    def construct(self):
        self.scene_replay()


class Name(_Flat):
    def construct(self):
        self.scene_name()


class Rule(_Flat):
    def construct(self):
        self.scene_rule()


class Outro(_Flat):
    def construct(self):
        self.play_outro()


class GitRebaseFilm(_Flat):
    def construct(self):
        self.play_all()
