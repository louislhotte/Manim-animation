"""The Stack and the Heap: where Python keeps your names, and your objects.

A short film made to be narrated (``voice`` / ``cue``): the memory itself carries it,
each scene keeps one caption, its takeaway. Every frame, address, count and byte on
screen was read from five real programs run by CPython 3.14 (``data/bake.py``, which
asserts the story; ``data/trace.py`` follows the programs line by line).

STORYBOARD (question | hero visual | what moves | takeaway)

    1 names     where does a variable live?   the memory map: code, the stack of
                frames (oldest first, as a traceback prints them), the heap of objects
                at their real addresses
                | the file's frame, then main's; the list is built on the heap with faint
                references to the strings (the code's constants, there all along); team's
                slot fills and its reference reaches the list; the strings' references
                light up; crew gets a second reference, the count reads 2; append grows a
                slot to Grace, print shows three names
                | "A name is a reference. The object lives on the heap."
    2 bytes     what is an object?            the 40 bytes at the list's address as hex
                cells, then its item array
                | each word lights and is decoded: a 4-byte count (2) and 4 bytes of
                flags, the type, length 3, the items' address, room for 8 (a strip of 8
                slots, 3 used); the item array's three words are the strings' addresses:
                arrows land on them
                | "An object is bytes: a count, a type, then its data."
    3 greet     what does a call do?          the memory map again
                | greet's frame is pushed under main's; its name refers to the very
                string main's who refers to; "Hi, " and "Ada" fly into a new string;
                greet is popped and its returned reference slides into main's text slot
                | "Frames come and go. Objects stay while something refers to them."
    4 down      how deep can it go?           the stack alone: frames pushed one by one,
                then squashed into a tower that grows to the limit line
                | n = 1..6 frame by frame; the tower grows to 999 frames of down; the
                1000th call hits the line; the real traceback prints
                | "Every Python call takes a frame, up to the recursion limit."
    5 free      who frees the heap?           the memory map, with a live chart of the
                count at one address
                | del empties a slot, the count drops; at 0 the list dissolves, its spot
                kept for the next list; the next list lands on that same address; it
                refers to itself (count 2), its name goes (count 1); the collector scans
                it, breaks the cycle, the count falls to 0 and it is freed
                | "Counting frees most objects. The collector frees cycles."
    6 default   the famous trap               the default list, the function that keeps
                it (held by the global add), two calls, then fix.py
                | each call's frame refers to that one list and appends to it; frames go,
                the list keeps Ada, then Alan; fix.py builds a list per call
                | "Local names live in frames. Objects live on the heap."

Persistent motif: the memory map (code, the stack of frames, the heap) and the list
of names Ada, Alan, Grace: built in 1, opened in 2, freed in 5, a default in 6.

Data: ``data/memory.json`` (``/opt/homebrew/bin/python3.14 -I data/bake.py``; addresses
change from run to run, so after a new bake the film shows the new ones: nothing in the
narration quotes an address). Scenes render alone (``./render.sh names --quick
--check``) or stitched (``./render.sh --stitch``). Pacing: ``SH_VOICE=0`` (pace for a
reader at ``SH_WPS``), ``SH_QUICK``.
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

M = json.loads((HERE / "data" / "memory.json").read_text())
VOICE = load_voice(HERE / "narration" / "voice.json", "SH")
PY = M["python"]

NOTES = {
    "names": f"names.py, run with CPython {PY} on macOS (arm64). Addresses: id() in that run",
    "bytes": "The same run, read from memory. Little-endian: each number's lowest byte comes first",
    "greet": f"greet.py, CPython {PY}. Frames are listed oldest first, as a traceback prints them",
    "down": f"down.py, CPython {PY}: its real traceback. sys.getrecursionlimit() is 1000",
    "free": f"free.py, CPython {PY}: counts read from memory while each list lived; reuse and collection traced",
    "default": f"default.py, CPython {PY}: its real output. The default sits in add.__defaults__",
}

# ---- the narration (one entry per beat) ------------------------------------------ #
INTRO_VO = ("When Python runs, it keeps two things in memory: a stack of frames, for the functions "
            "that are running, and a heap, for the objects they make.")
VO = {
    "names": [
        "This file runs in a frame, the first on the stack. Calling main pushes a second one.",
        "Its first line builds a list. Like the objects your code makes, the list lives on the heap, "
        "at its own address.",
        "The frame's slot for team now holds that address, and nothing else: a reference.",
        "The list holds references too: one to each string, and each string is an object.",
        "crew equals team copies the reference, not the list: two names, one object, "
        "and a reference count of two.",
        "So when crew appends Grace, team sees it too.",
    ],
    "bytes": [
        "Here are the forty bytes at the list's address.",
        "The first four count its references: two. After four bytes of flags, the next eight point "
        "to its type, list. Then its length: three.",
        "Then the address of its items, with room for eight: the next five appends need no new memory.",
        "And at that address, three more addresses: Ada, Alan and Grace.",
    ],
    "greet": [
        "Here main holds who, a reference to the string Ada.",
        "Calling greet pushes its own frame, where name refers to the very same string: "
        "a call hands over references, never copies.",
        "Its next line builds a new string on the heap.",
        "When greet returns, its frame is popped and its names are gone. "
        "The new string stays: text, in main, now refers to it.",
        "And main carries on, on the next line.",
    ],
    "down": [
        "A function that calls itself pushes a new frame each time, each with its own n.",
        "Nothing here returns, so the frames pile up: ten, a hundred, nine hundred ninety-nine.",
        "With the file's own frame, that is a thousand: the limit. The next call raises a RecursionError.",
    ],
    "free": [
        "Python frees memory by counting references. This list has two: team and crew.",
        "del removes a name, not the object: the count drops to one.",
        "Remove the last one, and at zero, Python frees the list at once. "
        "Its strings stay: the code still refers to them.",
        "Python keeps the freed spot for the next list, and the next new list lands at that very address.",
        "But counting misses cycles. This list refers to itself, so with no name left, "
        "its count is still one.",
        "For those, Python has a garbage collector: it finds objects kept alive only by "
        "their own cycles, and frees them.",
    ],
    "default": [
        "One last puzzle. What will the second call print?",
        "def runs once: it builds the default list, then the function, which keeps it.",
        "Each call pushes a frame whose team refers to that same list, and appends to it. "
        "The frame goes, the list stays, with Ada in it.",
        "So the second call appends Alan to that same list, and prints Ada and Alan.",
        "For a fresh list each time, default to None and build it inside: now each call gets its own.",
    ],
}

# ---- layout: code | stack | heap -------------------------------------------------- #
CODE_X0, CODE_TOP, CODE_W = -6.75, 2.55, 4.25
STACK_X0, STACK_TOP, STACK_W = -2.15, 2.1, 2.6
HEAP_X0 = 1.15
COL_B, COL_C = 1.15, 4.4  # the heap's two columns
OBJ_W = 2.5  # a list
STR_W = 2.35  # a string: "str" and its address must both fit
PY_C = {"def": KW, "return": KW, "del": KW, "import": KW, "None": KW, "print": FUNC, "append": FUNC,
        "collect": FUNC, '"Ada"': STR, '"Alan"': STR, '"Grace"': STR, '"Hi, "': STR, "main": FUNC,
        "greet": FUNC, "down": FUNC, "add": FUNC, "1": NUM}


def land(obj, y, pad=0.16):
    """A point on ``obj``'s left edge at height ``y`` (kept inside the box)."""
    top, bot = obj.top - pad, obj.top - obj.h + pad
    return np.array([obj.x0, float(np.clip(y, bot, top)), 0])


class _Common(NarratedMixin):
    pace = Pace.from_env("SH", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "The Stack and the Heap"
    SUBTITLE = "Where Python keeps your names, and your objects"
    TAGLINE = f"six small programs, run in CPython {PY}"
    RECAP = "Local names live in frames. Objects live on the heap."
    RULE_COLOR = FRAME_C
    TRACE_ENV = "SH_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("SH_WPS", 2.6))
    VO_PAD = 0.6
    SCENES = ("names", "bytes", "greet", "down", "free", "default")

    # ---- shared pieces ---------------------------------------------------------- #
    def intro_emblem(self):
        f = RoundedRectangle(width=0.5, height=0.22, corner_radius=0.05).set_stroke(FRAME_C, 3)
        o = RoundedRectangle(width=0.36, height=0.36, corner_radius=0.06).set_stroke(LILAC, 3)
        o.next_to(f, RIGHT, buff=0.42)
        a = Ref(f.get_right() + LEFT * 0.08, o.get_left(), sw=3)
        return VGroup(f, a, o)

    def say(self, text, color=INK, fs=None, y=CAPTION_Y + 0.12, weight="MEDIUM"):
        """The caption, a little higher: clear of the source line under it."""
        return super().say(text, color=color, fs=fs, y=y, weight=weight)

    def chapter(self, label, color, note):
        h = self.section_header(label, color)
        foot = self.note(note)
        self.foot = foot
        self.play(FadeIn(h, shift=DOWN * 0.2), FadeIn(foot), run_time=0.5)
        return h

    def amb(self, *mobs, amp=0.06):
        return lambda rt: throbs(list(mobs), rt, amp=amp)

    def code(self, name, target_h=3.3, w=CODE_W, title=None):
        spec = []
        for ln in M["sources"][name].rstrip("\n").split("\n"):
            spec.append(((len(ln) - len(ln.lstrip(" "))) // 4, ln.strip()))
        panel, lines = code_panel(spec, PY_C, title=title or f"{name}.py", target_w=w - 0.9,
                                  target_h=target_h, fs=20)
        panel.move_to([CODE_X0 + panel.width / 2, CODE_TOP - panel.height / 2, 0])
        return panel, lines

    def at(self, panel, lines, line, color=GOLD):
        """Move the code highlight to program line ``line`` (an animation)."""
        new = self.hl_lines(panel, lines, [line - 1], color)
        if self.hlrect is None:
            self.hlrect = new
            return FadeIn(new, run_time=0.3)
        return Transform(self.hlrect, new, run_time=0.3)

    def titles(self, stack=True, heap=True, stack_x=STACK_X0, heap_x=HEAP_X0):
        g = VGroup()
        if stack:
            t = line_txt("stack", fs=23, color=FRAME_C, weight="BOLD")
            s = line_txt("oldest first", fs=17, color=MUTED)
            t.move_to([stack_x, 2.47, 0], aligned_edge=LEFT)
            s.next_to(t, RIGHT, buff=0.2).align_to(t, DOWN)
            g.add(t, s)
        if heap:
            t = line_txt("heap", fs=23, color=INK, weight="BOLD")
            s = line_txt("objects, at their addresses", fs=17, color=MUTED)
            t.move_to([heap_x, 2.47, 0], aligned_edge=LEFT)
            s.next_to(t, RIGHT, buff=0.2).align_to(t, DOWN)
            g.add(t, s)
        return g

    def flash(self, *mobs, color=GOLD, rt=1.0, buff=0.07):
        """A gold outline lights around each of ``mobs`` and fades: "this one"."""
        rings = [SurroundingRectangle(m, buff=buff, corner_radius=0.07).set_stroke(color, 3).set_fill(opacity=0)
                 .set_z_index(9) for m in mobs]
        return AnimationGroup(*[Succession(FadeIn(r, run_time=rt * 0.25), Wait(rt * 0.35), FadeOut(r, run_time=rt * 0.4))
                                for r in rings])

    def shine(self, ref, color=GOLD, rt=0.9):
        """A reference lights up along its length (it is the one being talked about)."""
        c = ref.curve.copy().set_stroke(color, 6, opacity=0.9).set_z_index(5)
        return Succession(ShowPassingFlash(c, time_width=0.6, run_time=rt))

    def strings_col(self, strings, top, pitch=1.45, x0=COL_C, w=STR_W):
        return [HeapObj("str", s["addr"], x0=x0, top=top - i * pitch, w=w, value=s["value"])
                for i, s in enumerate(strings)]

    def term_out(self, term, i, s, color=INK):
        line = term.line(i, s, color=color)
        return line, FadeIn(line, shift=RIGHT * 0.1, run_time=0.4)

    # ====================================================================== #
    # 1 · Names and objects
    # ====================================================================== #
    def scene_names(self):
        N, vo = M["names"], VO["names"]
        self.chapter("1 · Names and objects", FRAME_C, NOTES["names"])
        panel, lines = self.code("names", target_h=3.4)
        term = Term("python3.14 names.py", CODE_X0, panel.get_bottom()[1] - 0.28, CODE_W, rows=1)
        titles = self.titles()
        mod, main = frame_stack([("<module>", 7, ()), ("main", 1, ("team", "crew"))], x0=STACK_X0,
                                top=STACK_TOP, w=STACK_W)
        lst = HeapObj("list", N["list"]["addr"], x0=COL_B, top=1.2, w=OBJ_W, slots=2)
        strs = self.strings_col(N["strings"], top=1.9)
        const = line_txt("the code's constants", fs=17, color=MUTED)
        const.next_to(strs[-1], DOWN, buff=0.14).align_to(strs[-1], LEFT)
        dims = [Dimmer(s) for s in strs]
        for d in dims:
            d.set(0.35)

        # beat 0: the file's frame, then main's
        self.play(FadeIn(panel), FadeIn(term), FadeIn(titles), *[FadeIn(s) for s in strs], FadeIn(const),
                  run_time=0.8)
        self.voice(vo[0])
        self.cue("This file")
        self.play(FadeIn(mod, shift=DOWN * 0.12), self.at(panel, lines, 7, FRAME_C), run_time=0.6)
        self.cue("Calling main", ambient=self.amb(mod.box, amp=0.02))
        self.play(FadeIn(main, shift=DOWN * 0.15), self.at(panel, lines, 1, FRAME_C), run_time=0.6)
        self.hold(ambient=self.amb(main.box, amp=0.02))

        # beat 1: the list is built on the heap
        self.voice(vo[1])
        self.cue("first line")
        self.play(main.goto(2), self.at(panel, lines, 2), run_time=0.4)
        self.cue("builds a list")
        # the list is built holding references to the strings: drawn faint, explained in beat 3
        item_refs = [Ref(lst.slot_pt(i), land(s, lst.row_y(i))) for i, s in enumerate(strs[:2])]
        ref_dims = [Dimmer(r) for r in item_refs]
        for d in ref_dims:
            d.set(0.3)
        self.play(FadeIn(lst, shift=LEFT * 0.15, scale=0.92), run_time=0.6)
        self.play(*[FadeIn(r) for r in item_refs], run_time=0.4)
        self.cue("on the heap", ambient=self.amb(lst.box, amp=0.02))
        self.play(self.flash(titles[2], color=INK, rt=0.9), run_time=0.9)
        self.cue("own address", ambient=self.amb(lst.box, amp=0.02))
        self.play(self.flash(lst.addr_lab), run_time=1.0)
        self.hold()

        # beat 2: team's slot fills: a reference
        self.voice(vo[2])
        self.cue("slot for team")
        bind_t, r_team = main.bind("team", land(lst, lst.top - 0.14))
        self.play(bind_t, run_time=0.8)
        self.cue("that address")
        self.play(self.flash(main.dots["team"], lst.addr_lab, buff=0.09), run_time=1.1)
        self.cue("a reference", ambient=lambda rt: [self.shine(r_team, rt=min(rt, 1.2))])
        self.play(self.shine(r_team), run_time=0.9)
        self.hold()

        # beat 3: the list holds references to the strings
        self.voice(vo[3])
        self.cue("references too")
        self.play(self.flash(*lst.slot_dots[:2], buff=0.06), run_time=0.9)
        self.cue("each string")
        self.play(*[d.anim(0.3, 1, 0.7) for d in ref_dims], *[self.shine(r) for r in item_refs],
                  dims[0].anim(0.35, 1, 0.7), dims[1].anim(0.35, 1, 0.7), run_time=0.8)
        self.cue("an object", ambient=self.amb(*strs[:2], amp=0.03))
        self.play(*[glow(s.box, MINT, rt=1.0) for s in strs[:2]], run_time=1.0)
        self.hold(ambient=self.amb(*strs[:2], amp=0.025))

        # beat 4: crew = team: a second reference, a count of two
        self.voice(vo[4])
        self.cue("crew equals")
        self.play(main.goto(3), self.at(panel, lines, 3), run_time=0.4)
        self.cue("copies")
        bind_c, r_crew = main.bind("crew", land(lst, lst.top - HEAD_H + 0.02))
        self.play(bind_c, run_time=0.8)
        self.cue("two names", ambient=self.amb(lst.box, amp=0.03))
        self.play(self.shine(r_team), self.shine(r_crew), run_time=0.9)
        self.cue("one object")
        self.play(glow(lst.box, LILAC, rt=0.9), run_time=0.9)
        self.cue("count of two")
        self.play(lst.show_refs(2), run_time=0.5)
        self.hold(ambient=self.amb(lst.refs_badge, amp=0.08))

        # beat 5: crew.append("Grace"); print(team)
        self.voice(vo[5])
        self.cue("crew appends")
        self.play(main.goto(4), self.at(panel, lines, 4), lst.grow_slot(0.5), run_time=0.6)
        r_g = Ref(lst.slot_pt(2), land(strs[2], lst.row_y(2)))
        self.play(r_g.draw(0.5), dims[2].anim(0.35, 1, 0.5), FadeOut(const), run_time=0.5)
        self.cue("team sees")
        out, show = self.term_out(term, 0, M["names"]["output"])
        self.play(main.goto(5), self.at(panel, lines, 5), show, self.shine(r_team), run_time=0.9)
        self.play(self.keep("A name is a reference. The object lives on the heap."))
        self.settle(ambient=self.amb(out, amp=0.04))
        self.wipe()

    # ====================================================================== #
    # 2 · Inside an object
    # ====================================================================== #
    def scene_bytes(self):
        N, vo = M["names"], VO["bytes"]
        L = N["list"]
        self.chapter("2 · Inside an object", LILAC, NOTES["bytes"])
        x0 = -6.6
        head = bytes.fromhex(L["header"])
        items = bytes.fromhex(L["item_bytes"])
        t1 = mono_line(f"40 bytes at {hx(L['addr'])}, the list's address", fs=22, color=LILAC)
        t1.move_to([x0, 2.42, 0], aligned_edge=LEFT)
        pitch = 0.56
        rows = [ByteRow(8 * k, head[8 * k:8 * k + 8], x0, 1.86 - pitch * k) for k in range(5)]
        words = L["words"]
        cnt, flags = int.from_bytes(head[0:4], "little"), int.from_bytes(head[4:8], "little")
        assert cnt == words[0] and flags == 0  # 3.14: a 32-bit count, then 32 bits of flags
        mean = [f"count: {cnt} · flags: {flags}", f"type: {hx(words[1])}, list", f"length: {words[2]}",
                f"items at {hx(words[3])}", f"room for {words[4]} items"]
        dec = [line_txt(s, fs=23, color=INK) for s in mean]
        for d, r in zip(dec, rows, strict=True):
            d.move_to([r.cells_right + 0.35, r.row_y, 0], aligned_edge=LEFT)
        hue = [GOLD, LILAC, AMBER, SKY, MUTED]
        t2 = mono_line(f"items at {hx(words[3])}:", fs=22, color=SKY)
        t2.move_to([x0, -0.98, 0], aligned_edge=LEFT)
        irows = [ByteRow(8 * k, items[8 * k:8 * k + 8], x0, -1.52 - pitch * k) for k in range(3)]
        strs = self.strings_col(N["strings"], top=1.32, pitch=1.36, x0=COL_C)
        idec = [mono_line(hx(a["addr"]), fs=23, color=MINT) for a in N["strings"]]
        for d, r in zip(idec, irows, strict=True):
            d.move_to([r.cells_right + 0.35, r.row_y, 0], aligned_edge=LEFT)

        self.play(FadeIn(t1, shift=RIGHT * 0.1),
                  LaggedStart(*[FadeIn(VGroup(r.off, r.cells)) for r in rows], lag_ratio=0.15), run_time=0.9)
        self.voice(vo[0])
        self.cue("forty bytes")
        self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.05) for r in rows for d in r.digits], lag_ratio=0.02),
                  run_time=0.9)
        self.cue("list's address", ambient=self.amb(*[r.cells for r in rows], amp=0.01))
        self.play(self.flash(t1, color=LILAC, buff=0.08), run_time=1.0)
        self.hold()

        self.voice(vo[1])
        for k, phrase in ((0, "count its references"), (1, "its type"), (2, "length")):
            self.cue(phrase, ambient=self.amb(*dec[:k], amp=0.04) if k else None)
            tint = rows[k].tint(hue[k]) if k else AnimationGroup(  # 4 bytes of count, 4 of flags
                *[c.animate.set_fill(GOLD if j < 4 else MUTED, 0.3 if j < 4 else 0.15).set_stroke(GOLD if j < 4 else MUTED, 2)
                  for j, c in enumerate(rows[0].cells)])
            self.play(tint, FadeIn(dec[k], shift=LEFT * 0.1), run_time=0.5)
        self.hold(ambient=self.amb(dec[0], dec[1], dec[2], amp=0.03))

        self.voice(vo[2])
        self.cue("address of its items")
        self.play(rows[3].tint(hue[3]), FadeIn(dec[3], shift=LEFT * 0.1), run_time=0.4)
        self.play(FadeIn(t2, shift=RIGHT * 0.1),
                  LaggedStart(*[FadeIn(VGroup(r.off, r.cells, r.digits)) for r in irows], lag_ratio=0.2),
                  self.flash(dec[3], t2, color=SKY, rt=0.8), run_time=0.8)
        self.cue("room for eight")
        # the item array as slots: three in use, five spare
        cw, gap = 0.2, 0.06
        sx0 = t2.get_right()[0] + 0.3  # beside the item array's own title, clear of the arrows
        used = line_txt(f"{len(N['strings'])} used, {words[4] - len(N['strings'])} spare", fs=21, color=SKY)
        used.move_to([sx0 + words[4] * (cw + gap) + 0.25, t2.get_y(), 0], aligned_edge=LEFT)
        assert used.get_right()[0] < idec[0].get_right()[0] + 0.1, "the legend must end before the arrows start"
        slots = VGroup(*[RoundedRectangle(width=cw, height=0.36, corner_radius=0.05) for _ in range(words[4])])
        for j, r in enumerate(slots):
            r.move_to([sx0 + cw / 2 + j * (cw + gap), t2.get_y(), 0])
            r.set_stroke(MINT if j < 3 else FAINT, 2).set_fill(MINT if j < 3 else BG, 0.45 if j < 3 else 1)
        spare = VGroup(*slots[3:])
        self.play(rows[4].tint(hue[4], op=0.4), FadeIn(dec[4], shift=LEFT * 0.1),
                  LaggedStart(*[FadeIn(r, scale=0.6) for r in slots], lag_ratio=0.1), FadeIn(used), run_time=0.6)
        self.cue("next five")
        self.play(self.flash(spare, t2, color=GOLD, rt=1.0), run_time=1.0)
        self.hold(ambient=self.amb(dec[4], amp=0.04))

        self.voice(vo[3])
        self.play(self.keep("An object is bytes: a count, a type, then its data."),
                  *[FadeIn(s, shift=LEFT * 0.15) for s in strs], run_time=0.6)
        self.cue("three more addresses")
        self.play(*[r.tint(MINT, op=0.25) for r in irows], LaggedStart(*[FadeIn(d, shift=LEFT * 0.1) for d in idec],
                                                                         lag_ratio=0.2), run_time=0.7)
        refs = [Ref(d.get_right() + RIGHT * 0.12, land(s, r.row_y)) for d, s, r in zip(idec, strs, irows, strict=True)]
        self.cue("Ada")
        rt = self.span("Grace", floor=0.9, lead=0.0) + 0.6
        self.play(LaggedStart(*[AnimationGroup(ref.draw(0.6), self.flash(d, s.addr_lab, color=MINT, rt=0.8))
                                for ref, d, s in zip(refs, idec, strs, strict=True)], lag_ratio=0.5), run_time=rt)
        self.settle(ambient=self.amb(*strs, amp=0.025))
        self.wipe()

    # ====================================================================== #
    # 3 · A call is a frame
    # ====================================================================== #
    def scene_greet(self):
        G, vo = M["greet"], VO["greet"]
        Lg = G["lines"]
        self.chapter("3 · A call is a frame", FRAME_C, NOTES["greet"])
        panel, lines = self.code("greet", target_h=2.95)
        term = Term("python3.14 greet.py", CODE_X0, panel.get_bottom()[1] - 0.25, CODE_W, rows=1)
        titles = self.titles()
        mod, main = frame_stack([("<module>", Lg["main_call"], ()), ("main", 4, ("who", "text"))], x0=STACK_X0,
                                top=STACK_TOP, w=STACK_W)
        greet = StackFrame("greet", 1, ("name", "msg"), x0=STACK_X0, top=main.foot - 0.14, w=STACK_W)
        ada = HeapObj("str", G["who"]["addr"], x0=COL_B, top=0.75, w=STR_W, value="Ada")
        hi = HeapObj("str", G["hi"]["addr"], x0=COL_C, top=0.75, w=STR_W, value="Hi, ")
        new = HeapObj("str", G["msg"]["addr"], x0=COL_B, top=-1.25, w=STR_W + 0.15, value="Hi, Ada")
        const = VGroup(line_txt("constants of the code,", fs=17, color=MUTED),
                       line_txt('like "Ada"', fs=17, color=MUTED)).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        const.next_to(hi, DOWN, buff=0.14).align_to(hi, LEFT)

        self.play(FadeIn(panel), FadeIn(term), FadeIn(titles), FadeIn(mod), FadeIn(main), FadeIn(ada), FadeIn(hi),
                  FadeIn(const), self.at(panel, lines, 4, FRAME_C), run_time=0.8)
        self.voice(vo[0])
        self.cue("main holds")
        self.play(main.goto(Lg["who"]), self.at(panel, lines, Lg["who"]), run_time=0.4)
        self.cue("who")
        b, r_who = main.bind("who", land(ada, ada.top - HEAD_H / 2 + 0.05))
        self.play(b, run_time=0.8)
        self.cue("the string", ambient=self.amb(main.rows["who"], amp=0.05))
        self.play(glow(ada.box, MINT, rt=0.9), run_time=0.9)
        self.hold()

        self.voice(vo[1])
        self.cue("Calling greet")
        self.play(main.goto(Lg["call"]), self.at(panel, lines, Lg["call"]), run_time=0.4)
        self.play(FadeIn(greet, shift=DOWN * 0.15), self.at(panel, lines, 1, FRAME_C), run_time=0.6)
        self.cue("where name")
        b, r_name = greet.bind("name", land(ada, -0.9))
        self.play(b, run_time=0.8)
        self.cue("very same")
        self.play(self.shine(r_who), self.shine(r_name), glow(ada.box, GOLD, rt=1.0), run_time=1.0)
        self.cue("references, never", ambient=self.amb(ada, amp=0.02))
        self.play(self.flash(main.dots["who"], greet.dots["name"], buff=0.08), run_time=1.0)
        self.hold(ambient=self.amb(ada, amp=0.02))

        self.voice(vo[2])
        self.cue("next line")
        self.play(greet.goto(Lg["msg"]), self.at(panel, lines, Lg["msg"]), run_time=0.4)
        self.cue("builds")
        a_copy = ada.value_lab.copy()
        h_copy = hi.value_lab.copy()
        self.play(FadeIn(new.box), FadeIn(new.kind_lab), FadeIn(new.addr_lab), run_time=0.4)
        self.play(a_copy.animate.move_to(new.value_lab.get_center() + RIGHT * 0.45).set_opacity(0.2),
                  h_copy.animate.move_to(new.value_lab.get_center() + LEFT * 0.5).set_opacity(0.2), run_time=0.8)
        self.play(FadeOut(a_copy), FadeOut(h_copy), FadeIn(new.value_lab, scale=1.1), run_time=0.4)
        self.add(new)
        b, r_msg = greet.bind("msg", land(new, greet.slot_at("msg")[1]))
        self.play(b, run_time=0.7)
        self.hold(ambient=self.amb(new, amp=0.02))

        self.voice(vo[3])
        self.cue("returns")
        self.play(self.keep("Frames come and go. Objects stay while something refers to them."),
                  greet.goto(Lg["ret"]), self.at(panel, lines, Lg["ret"]), run_time=0.5)
        self.cue("popped")
        # the returned reference is handed to main: the string is never left with none
        r_text = Ref(main.slot_at("text"), land(new, new.top - HEAD_H / 2))
        main.held["text"] = r_text
        self.play(FadeOut(greet, shift=DOWN * 0.15), r_name.vanish(0.6), ReplacementTransform(r_msg, r_text),
                  main._swap("text", True, 0.6), self.at(panel, lines, Lg["call"]), run_time=0.7)
        self.cue("names are gone", ambient=self.amb(new, amp=0.02))
        self.cue("new string stays", ambient=self.amb(new, amp=0.02))
        self.play(glow(new.box, MINT, rt=0.9), run_time=0.9)
        self.cue("text")
        self.play(self.shine(r_text), self.flash(main.rows["text"], buff=0.06), run_time=0.9)
        self.hold(ambient=self.amb(new, amp=0.02))

        self.voice(vo[4])
        self.cue("carries on")
        out, show = self.term_out(term, 0, G["output"])
        self.play(main.goto(Lg["print"]), self.at(panel, lines, Lg["print"]), run_time=0.4)
        self.play(show, self.shine(r_text), run_time=0.8)
        self.settle(ambient=self.amb(out, amp=0.04))
        self.wipe()

    # ====================================================================== #
    # 4 · How deep the stack goes
    # ====================================================================== #
    def scene_down(self):
        D, vo = M["down"], VO["down"]
        self.chapter("4 · How deep it goes", FRAME_C, NOTES["down"])
        panel, lines = self.code("down", target_h=2.2)
        term = Term("python3.14 down.py", CODE_X0, panel.get_bottom()[1] - 0.3, 7.25, rows=4, fs=17)
        sx, sw = 1.25, STACK_W
        titles = self.titles(heap=False, stack_x=sx)
        mod = StackFrame("<module>", 4, (), x0=sx, top=STACK_TOP, w=sw)
        pitch = 0.68
        frames, chips, refs = [], [], []
        for k in range(6):
            f = CompactFrame("down", "n", x0=sx, top=mod.foot - 0.12 - k * pitch, w=sw)
            c = chip(f"int {k + 1}", TYPE_C["int"], fs=19, h=0.46, fill=0.12)
            c.move_to([sx + sw + 0.55 + c.width / 2, f.row_y, 0])
            frames.append(f)
            chips.append(c)
            refs.append(Ref(f.slot_pt(), c.get_left()))
        limit_y = -2.5
        unit = (STACK_TOP - limit_y) / D["limit"]
        count = ValueTracker(7)  # frames on the stack: the module's and six of down
        tower = Tower(count, x0=sx, top=STACK_TOP, w=sw, unit=unit)
        line = DashedLine([sx - 0.15, limit_y, 0], [sx + sw + 0.15, limit_y, 0], dash_length=0.12)
        line.set_stroke(GOLD, 3)
        lab_x = sx + sw + 0.4
        lim = line_txt(f"limit: {D['limit']:,} frames", fs=21, color=GOLD, weight="BOLD")
        lim.move_to([lab_x, limit_y, 0], aligned_edge=LEFT)
        modlab = line_txt("<module>", fs=18, color=MUTED, font=MONO).move_to([lab_x, STACK_TOP - 0.1, 0],
                                                                            aligned_edge=LEFT)
        n_track = ValueTracker(6)
        n_track.add_updater(lambda m: m.set_value(count.get_value() - 1))
        nlab = live_number(n_track, fmt="down: n = {:,.0f}", fs=21, color=INK, font=MONO,
                           anchor=lambda m: m.move_to([lab_x, min(tower.bottom() + 0.38, STACK_TOP - 0.55), 0],
                                                      aligned_edge=LEFT))

        self.play(FadeIn(panel), FadeIn(term), FadeIn(titles), FadeIn(mod), self.at(panel, lines, 4, FRAME_C),
                  run_time=0.8)
        self.voice(vo[0])
        self.cue("calls itself")
        for k in range(3):
            self.play(FadeIn(frames[k], shift=DOWN * 0.12), self.at(panel, lines, 2), run_time=0.35)
            self.play(refs[k].draw(0.4), FadeIn(chips[k], shift=LEFT * 0.1), run_time=0.4)
        self.cue("own n")
        self.play(*[self.flash(f.name_lab, buff=0.05) for f in frames[:3]], run_time=0.9)
        self.hold(ambient=self.amb(*chips[:3], amp=0.05))

        self.voice(vo[1])
        for k in range(3, 6):
            self.play(FadeIn(frames[k], shift=DOWN * 0.12), refs[k].draw(0.3), FadeIn(chips[k]), run_time=0.3)
        self.cue("pile up")
        # seen from far away: every frame becomes a slice of one column
        pile = VGroup(mod, *frames)
        h0 = count.get_value() * unit
        self.play(*[FadeOut(m) for m in (*chips, *refs)], run_time=0.3)
        self.play(pile.animate.stretch_to_fit_height(h0).move_to([sx + sw / 2, STACK_TOP - h0 / 2, 0]),
                  FadeIn(line), FadeIn(lim), FadeIn(modlab), run_time=0.7)
        self.add(tower)
        self.remove(pile)
        # a faint line every hundred frames, drawn as the tower passes it
        ticks = VGroup()
        for k in range(100, D["limit"], 100):
            y = STACK_TOP - k * unit
            ln = Line([sx + 0.06, y, 0], [sx + sw - 0.06, y, 0]).set_stroke(FRAME_C, 1.5, opacity=0.5)
            lb = line_txt(f"{k}", fs=16, color=MUTED).move_to([sx - 0.12, y, 0], aligned_edge=RIGHT)
            g = VGroup(ln, lb)
            g.add_updater(lambda m, k=k: m.set_opacity(1 if count.get_value() >= k else 0), call_updater=True)
            ticks.add(g)
        self.add(ticks, n_track, nlab)
        self.cue("ten")
        self.play(count.animate(rate_func=linear).set_value(11), run_time=self.span("a hundred", floor=0.4))
        self.cue("a hundred")
        self.play(count.animate(rate_func=linear).set_value(101), run_time=self.span("nine hundred", floor=0.4))
        self.cue("nine hundred")
        self.play(count.animate(rate_func=rate_functions.ease_out_sine).set_value(D["down_frames"] + 1),
                  run_time=self.span(floor=1.2))
        self.hold(ambient=self.amb(nlab, amp=0.04))

        self.voice(vo[2])
        self.cue("file's own frame")
        self.play(self.keep("Every Python call takes a frame, up to the recursion limit."), run_time=0.3)
        top_slice = Rectangle(width=sw + 0.12, height=0.12).set_stroke(GOLD, 3).set_fill(opacity=0)
        top_slice.move_to([sx + sw / 2, STACK_TOP - 0.03, 0])
        self.play(self.flash(modlab), Succession(FadeIn(top_slice, run_time=0.25), Wait(0.4),
                                                 FadeOut(top_slice, run_time=0.35)), run_time=1.0)
        self.cue("a thousand")
        self.play(glow(line, GOLD, rt=0.9), self.flash(lim), run_time=0.9)
        self.cue("next call")
        knock = Rectangle(width=sw, height=0.16).set_stroke(BAD, 3).set_fill(BAD, 0.5)
        knock.move_to([sx + sw / 2, limit_y + 0.5, 0])
        self.play(FadeIn(knock, run_time=0.15), knock.animate(run_time=0.35, rate_func=rate_functions.ease_in_quad)
                  .move_to([sx + sw / 2, limit_y - 0.1, 0]), run_time=0.35)
        cross = make_cross(scale=1.1).move_to([sx + sw / 2, limit_y - 0.1, 0]).set_z_index(9)
        self.play(FadeIn(cross, scale=1.5), line.animate.set_stroke(BAD), run_time=0.35)
        self.cue("RecursionError")
        tb = D["traceback"]
        outs = [term.line(i, s, color=BAD if i == 3 else INK, fs=17) for i, s in enumerate(tb[-4:])]
        times = line_txt(f"(printed {D['shown']} times)", fs=16, color=GOLD)
        times.next_to(outs[0], RIGHT, buff=0.3)
        self.play(LaggedStart(*[FadeIn(o, shift=RIGHT * 0.1) for o in outs], lag_ratio=0.25), run_time=1.0)
        self.play(FadeIn(times, shift=LEFT * 0.1), run_time=0.4)
        self.settle(ambient=self.amb(outs[-1], amp=0.03))
        self.wipe()

    # ====================================================================== #
    # 5 · Freeing memory
    # ====================================================================== #
    def scene_free(self):
        F, vo = M["free"], VO["free"]
        self.chapter("5 · Freeing memory", BAD, NOTES["free"])
        panel, lines = self.code("free", target_h=5.1)
        titles = self.titles()
        mod, main = frame_stack([("<module>", 13, ()), ("main", 5, ("team", "crew", "fresh"))], x0=STACK_X0,
                                top=STACK_TOP, w=STACK_W)
        lst = HeapObj("list", F["addr"], x0=COL_B, top=1.2, w=OBJ_W, slots=2)
        strs = self.strings_col(F["strings"], top=1.9)
        item_refs = [Ref(lst.slot_pt(i), land(s, lst.row_y(i))) for i, s in enumerate(strs)]
        r_team = Ref(main.slot_at("team"), land(lst, lst.top - 0.14))
        r_crew = Ref(main.slot_at("crew"), land(lst, lst.top - HEAD_H + 0.02))
        for n, r in (("team", r_team), ("crew", r_crew)):  # the state after line 5, drawn at once
            main.held[n] = r
            main.rows[n].body.set_color(INK)
            main.rings[n].set_stroke(opacity=0)
            main.dots[n].set_fill(opacity=1)
        badge = lst.badge(2)
        lst.refs_badge = badge
        R, Ln = F["refs"], F["lines"]
        cols = [Ln[k] for k in ("built", "crew", "del_team", "del_crew", "fresh", "loop", "del_fresh", "collect")]
        chart = CountChart(cols, x0=HEAP_X0 + 0.55, x1=6.1, y0=-2.45, y1=-1.35, top=2,
                           title=f"reference count at {hx(F['addr'])}")
        col = {ln: i for i, ln in enumerate(cols)}

        self.play(FadeIn(panel), FadeIn(titles), FadeIn(mod), FadeIn(main), FadeIn(lst), *[FadeIn(s) for s in strs],
                  *[FadeIn(r) for r in (*item_refs, r_team, r_crew)], FadeIn(badge), self.at(panel, lines, 5),
                  FadeIn(chart), run_time=0.9)
        self.play(chart.step(col[Ln["built"]], R["built"], LILAC, start=True),
                  chart.step(col[Ln["crew"]], R["crew"], LILAC), run_time=0.6)
        self.voice(vo[0])
        self.cue("counting references", ambient=self.amb(badge, amp=0.06))
        self.play(self.flash(badge), run_time=0.9)
        self.cue("team and crew", ambient=self.amb(badge, amp=0.06))
        self.play(self.shine(r_team), self.shine(r_crew), run_time=0.9)
        self.hold(ambient=self.amb(badge, amp=0.06))

        self.voice(vo[1])
        self.cue("del removes")
        self.play(main.goto(6), self.at(panel, lines, 6), run_time=0.35)
        self.play(main.unbind("team", 0.6), run_time=0.6)
        self.cue("not the object", ambient=self.amb(lst.box, amp=0.02))
        self.play(glow(lst.box, LILAC, rt=0.8), run_time=0.8)
        self.cue("drops to one")
        self.play(lst.set_refs(1), chart.step(col[Ln["del_team"]], R["del_team"], LILAC), run_time=0.5)
        self.hold(ambient=self.amb(lst.refs_badge, amp=0.06))

        self.voice(vo[2])
        self.cue("last one")
        self.play(main.goto(7), self.at(panel, lines, 7), run_time=0.35)
        self.play(main.unbind("crew", 0.6), lst.set_refs(0, color=BAD),
                  chart.step(col[Ln["del_crew"]], R["del_crew"], LILAC), run_time=0.6)
        self.cue("frees the list")
        ghost = DashedVMobject(lst.box.copy().set_stroke(FREE_C, 2).set_fill(opacity=0), num_dashes=40)
        ghost_addr = mono_line(hx(F["addr"]), fs=ADDR_FS, color=FREE_C).move_to(lst.addr_lab)
        free_lab = VGroup(line_txt("freed: kept", fs=18, color=MUTED), line_txt("for the next list", fs=18, color=MUTED))
        free_lab.arrange(DOWN, buff=0.06).move_to([lst.x0 + lst.w / 2, lst.top - HEAD_H - (lst.h - HEAD_H) / 2, 0])
        self.play(*[r.vanish(0.5) for r in item_refs], FadeOut(lst.refs_badge), run_time=0.5)
        self.play(FadeOut(lst, scale=0.85), FadeIn(ghost), FadeIn(ghost_addr), FadeIn(free_lab), chart.end(),
                  run_time=0.8)
        self.cue("strings stay")
        self.play(*[glow(s.box, MINT, rt=0.9) for s in strs], run_time=0.9)
        self.cue("code still refers")
        src = lines[3]  # team = ["Ada", "Alan"]: the literals are the code's own references
        flat = M["sources"]["free"].split("\n")[3].replace(" ", "")
        lits = [src[flat.index(w):flat.index(w) + len(w)] for w in ('"Ada"', '"Alan"')]
        self.play(*[self.flash(VGroup(*g), color=MINT, buff=0.04, rt=1.1) for g in lits],
                  *[glow(s.box, MINT, rt=1.1) for s in strs], run_time=1.1)
        self.hold(ambient=self.amb(*strs, amp=0.02))

        self.voice(vo[3])
        self.cue("keeps the freed spot", ambient=self.amb(ghost, amp=0.02))
        self.play(self.flash(ghost, free_lab, color=GOLD, rt=1.0), run_time=1.0)
        self.cue("next new list")
        fresh = HeapObj("list", F["addr"], x0=COL_B, top=1.2, w=OBJ_W, slots=0, addr_color=GOLD)
        self.play(main.goto(8), self.at(panel, lines, 8), FadeOut(free_lab), FadeOut(ghost_addr),
                  FadeIn(fresh, scale=1.08), run_time=0.5)
        self.remove(ghost)
        b, r_fresh = main.bind("fresh", land(fresh, fresh.top - HEAD_H / 2))
        self.play(b, fresh.show_refs(1), chart.step(col[Ln["fresh"]], R["fresh"], GOLD, start=True), run_time=0.5)
        self.cue("that very address")
        self.play(self.flash(fresh.addr_lab, rt=1.2), run_time=1.2)
        self.hold(ambient=self.amb(fresh.addr_lab, amp=0.05))

        self.voice(vo[4])
        self.cue("misses cycles")
        self.play(main.goto(9), self.at(panel, lines, 9), run_time=0.4)
        self.cue("refers to itself")
        self.play(fresh.grow_slot(0.5), run_time=0.5)
        p = fresh.slot_pt(0)
        lane_x = fresh.x0 + fresh.w + 0.3
        land_x = fresh.x0 + fresh.w * 0.62  # right of the count's tab
        loop = Ref(None, None, path=[p, [lane_x, p[1], 0], [lane_x, fresh.top + 0.34, 0],
                                     [land_x, fresh.top + 0.34, 0], [land_x, fresh.top + 0.02, 0]])
        self.play(loop.draw(0.8), fresh.set_refs(2), chart.step(col[Ln["loop"]], R["loop"], GOLD), run_time=0.8)
        self.cue("no name left")
        self.play(main.goto(10), self.at(panel, lines, 10), run_time=0.4)
        self.play(main.unbind("fresh", 0.6), run_time=0.6)
        self.cue("still one")
        self.play(fresh.set_refs(1, color=BAD), Dimmer(fresh).anim(1, 0.55, 0.6),
                  chart.step(col[Ln["del_fresh"]], R["del_fresh"], GOLD), run_time=0.6)
        self.hold(ambient=lambda rt: [self.shine(loop, color=BAD, rt=min(rt, 1.4))])

        self.voice(vo[5])
        self.play(self.keep("Counting frees most objects. The collector frees cycles."))
        self.cue("garbage collector")
        self.play(main.goto(11), self.at(panel, lines, 11), run_time=0.4)
        # the collector scans what it tracks (lists, not strings) and finds the cycle
        top_y, bot_y = fresh.top + 0.5, fresh.top - fresh.h - 0.15
        sweep = Line([fresh.x0 - 0.2, top_y, 0], [fresh.x0 - 0.2, bot_y, 0]).set_stroke(GOLD, 4, opacity=0.85)
        self.play(FadeIn(sweep), run_time=0.2)
        self.play(sweep.animate.shift(RIGHT * (fresh.w + 0.8)), run_time=self.span("own cycles", floor=1.0),
                  rate_func=rate_functions.ease_in_out_sine)
        self.play(FadeOut(sweep), run_time=0.2)
        self.cue("frees them")
        # it breaks the cycle: the self-reference goes, the count falls to zero, the list is freed
        self.play(FadeOut(loop), fresh.set_refs(0, color=BAD), chart.step(col[Ln["collect"]], 0, GOLD),
                  run_time=0.5)
        self.play(FadeOut(fresh, scale=0.8), FadeOut(fresh.refs_badge), chart.end(), run_time=0.6)
        self.settle(ambient=self.amb(*strs, amp=0.02))
        self.wipe()

    # ====================================================================== #
    # 6 · The default that remembers
    # ====================================================================== #
    def scene_default(self):
        Dd, vo = M["default"], VO["default"]
        self.chapter("6 · The default that remembers", AMBER, NOTES["default"])
        panel, lines = self.code("default", target_h=2.9)
        term_top = panel.get_bottom()[1] - 0.28
        term = Term("python3.14 default.py", CODE_X0, term_top, CODE_W, rows=2)
        titles = self.titles()
        mod = StackFrame("<module>", 1, (), x0=STACK_X0, top=STACK_TOP, w=STACK_W)
        fw = 2.7
        fn = HeapObj("function", Dd["function"]["addr"], x0=6.75 - fw, top=2.12, w=fw, kind_fs=18,
                     defaults_label="__defaults__[0]", slot_side=LEFT, addr_below=True, body_fs=16)
        assert fn.x0 - (COL_B + OBJ_W) >= 0.35, "a visible gap for the defaults reference"
        held = line_txt("held by the global add", fs=16, color=MUTED)
        held.next_to(fn, DOWN, buff=0.08).align_to(fn, RIGHT)
        lst = HeapObj("list", Dd["list"]["addr"], x0=COL_B, top=1.85, w=OBJ_W, slots=0)
        who = [c["name"] for c in Dd["calls"]]
        strs = [HeapObj("str", who[0]["addr"], x0=COL_C, top=0.12, w=STR_W, value="Ada"),
                HeapObj("str", who[1]["addr"], x0=COL_C, top=-1.32, w=STR_W, value="Alan")]
        dims = [Dimmer(s) for s in strs]
        for d in dims:
            d.set(0.35)
        q = line_txt("?", fs=30, color=MUTED, weight="BOLD")

        self.play(FadeIn(panel), FadeIn(term), FadeIn(titles), FadeIn(mod), *[FadeIn(s) for s in strs],
                  self.at(panel, lines, 1, FRAME_C), run_time=0.8)
        self.voice(vo[0])
        q.move_to(term.line(1, "x")).align_to(term.prompt, LEFT)
        self.cue("second call", ambient=lambda rt: throbs([lines[4], lines[5]], rt, amp=0.04))
        self.play(self.at(panel, lines, 6), FadeIn(q, scale=1.4), run_time=0.5)
        self.hold(ambient=self.amb(q, amp=0.15))

        # def: the default list first, then the function that keeps it
        self.voice(vo[1])
        self.cue("def runs once")
        self.play(self.at(panel, lines, 1), FadeOut(q), run_time=0.4)
        self.cue("default list")
        self.play(FadeIn(lst, shift=LEFT * 0.15), run_time=0.5)
        self.cue("then the function")
        self.play(FadeIn(fn, shift=LEFT * 0.15), run_time=0.6)
        self.cue("keeps it")
        r_def = Ref(fn.slot_pt(0), lst.anchor_right())
        self.play(r_def.draw(0.6), FadeIn(held), run_time=0.6)
        self.hold(ambient=self.amb(lst.box, amp=0.02))

        # call 1
        self.voice(vo[2])
        self.cue("Each call")
        add = StackFrame("add", 1, ("team", "name"), x0=STACK_X0, top=mod.foot - 0.14, w=STACK_W)
        self.play(mod.goto(Dd["lines"]["call1"]), FadeIn(add, shift=DOWN * 0.15), self.at(panel, lines, 1, FRAME_C),
                  run_time=0.5)
        b_name, r_a = add.bind("name", land(strs[0], add.slot_at("name")[1]))
        self.play(b_name, dims[0].anim(0.35, 1, 0.6), run_time=0.6)
        self.cue("team refers")
        b_team, r_n = add.bind("team", land(lst, add.slot_at("team")[1] + 0.25))
        self.play(b_team, run_time=0.5)
        self.cue("appends to it")
        self.play(add.goto(2), self.at(panel, lines, 2), lst.grow_slot(0.45), run_time=0.45)
        s0 = Ref(lst.slot_pt(0), land(strs[0], lst.row_y(0)))
        self.play(s0.draw(0.4), run_time=0.4)
        self.cue("frame goes")
        self.play(add.goto(3), self.at(panel, lines, 3), run_time=0.3)
        self.play(FadeOut(add, shift=DOWN * 0.15), r_n.vanish(0.5), r_a.vanish(0.5), run_time=0.5)
        o1, show1 = self.term_out(term, 0, Dd["output"][0])
        self.play(show1, run_time=0.4)
        self.cue("Ada in it")
        self.play(glow(lst.box, LILAC, rt=0.9), self.shine(s0), run_time=0.9)
        self.hold(ambient=self.amb(lst, amp=0.015))

        # call 2
        self.voice(vo[3])
        self.cue("the second call")
        add2 = StackFrame("add", 1, ("team", "name"), x0=STACK_X0, top=mod.foot - 0.14, w=STACK_W)
        self.play(self.keep("Local names live in frames. Objects live on the heap."),
                  mod.goto(Dd["lines"]["call2"]), FadeIn(add2, shift=DOWN * 0.15), self.at(panel, lines, 1, FRAME_C),
                  run_time=0.4)
        b_team, r_n = add2.bind("team", land(lst, add2.slot_at("team")[1] + 0.25))
        b_name, r_a = add2.bind("name", land(strs[1], strs[1].top - 0.48))
        self.play(b_team, b_name, dims[1].anim(0.35, 1, 0.45), run_time=0.45)
        self.cue("appends Alan")
        self.play(add2.goto(2), self.at(panel, lines, 2), lst.grow_slot(0.45), run_time=0.45)
        s1 = Ref(lst.slot_pt(1), land(strs[1], strs[1].top - 0.16))
        self.play(s1.draw(0.45), run_time=0.45)
        self.cue("and prints")
        self.play(add2.goto(3), self.at(panel, lines, 3), run_time=0.3)
        self.play(FadeOut(add2, shift=DOWN * 0.15), r_n.vanish(0.4), r_a.vanish(0.4), run_time=0.4)
        o2, show2 = self.term_out(term, 1, Dd["output"][1])
        self.play(show2, self.flash(o2, color=AMBER), run_time=0.8)
        self.hold(ambient=self.amb(o2, lst.box, amp=0.03))

        # the fix: its own code, its own run
        self.voice(vo[4])
        self.cue("default to None")
        fix, flines = self.code("fix", target_h=2.45, title="fix.py")
        fterm = Term("python3.14 fix.py", CODE_X0, fix.get_bottom()[1] - 0.25, CODE_W, rows=2)
        foot = self.note(f"fix.py, CPython {PY}: its real output")
        self.play(FadeOut(panel), FadeOut(self.hlrect), FadeOut(term), FadeOut(o1), FadeOut(o2), FadeOut(self.foot),
                  run_time=0.35)
        self.hlrect = None
        old = [Dimmer(m) for m in (lst, fn, held, *strs, r_def, s0, s1, mod)]  # default.py's memory, dimmed
        self.play(FadeIn(fix, shift=UP * 0.1), FadeIn(fterm), FadeIn(foot), *[d.anim(1, 0.3, 0.5) for d in old],
                  run_time=0.5)
        self.play(FadeIn(self.hl_lines(fix, flines, [0, 1, 2], GOOD, opacity=0.14)), run_time=0.4)
        self.cue("gets its own")
        outs = [fterm.line(i, s) for i, s in enumerate(M["fix"]["output"])]
        self.play(LaggedStart(*[FadeIn(o, shift=RIGHT * 0.1) for o in outs], lag_ratio=0.4), run_time=0.8)
        self.settle(ambient=lambda rt: throbs(outs, rt, amp=0.04))
        self.wipe()


class _Flat(_Common, Scene):
    pass


class Intro(_Flat):
    def construct(self):
        self.over_card(INTRO_VO)
        self.play_intro()


class Names(_Flat):
    def construct(self):
        self.scene_names()


class Bytes(_Flat):
    def construct(self):
        self.scene_bytes()


class Greet(_Flat):
    def construct(self):
        self.scene_greet()


class Down(_Flat):
    def construct(self):
        self.scene_down()


class Free(_Flat):
    def construct(self):
        self.scene_free()


class Default(_Flat):
    def construct(self):
        self.scene_default()


class Outro(_Flat):
    def construct(self):
        self.play_outro()


class StackHeapFilm(_Flat):
    def construct(self):
        self.play_all()
