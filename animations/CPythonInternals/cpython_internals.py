"""Python, Under the Hood: what happens when you run python app.py, in ten pictures.

A film of about eleven minutes made to be narrated (``voice`` / ``cue``), for someone
preparing an interview on CPython internals and operating-system basics. The pictures
and the voice carry it; each scene keeps one caption, its takeaway. What is on screen
was measured on this machine by ``data/bake.py`` (CPython 3.14, macOS, Apple silicon):
pids, a memory map, tokens, bytecode, the bytes of objects, a dict's table read out of
memory, traces of threads, timings. What is drawn rather than measured is listed in
the README.

STORYBOARD (question | hero visual | what moves | takeaway)

     1 process   what does the kernel make?     a terminal, the shell forking, the new
                 process's address space, its pages, its open files, its thread
                 | the command is typed; the shell's tile splits (fork) and the copy is
                 renamed (exec); five regions stack up; 4 of the stack's 1,024 pages
                 light; 387 GB of addresses reserved against 15 MB in RAM; three
                 descriptors; a thread lands on a core
                 | "A process: private virtual memory, open files, and threads."
     2 compile   is Python compiled?            one line, s = s + p, becoming tokens,
                 a tree, three instructions, then the bytes of a code object
                 | the line is boxed into tokens; tokens fly into tree nodes; nodes emit
                 instructions; their bytes light up in the 44 bytes of co_code; a .pyc
                 | "Source is compiled to bytecode. Bytecode is what runs."
     3 loop      what runs bytecode?            total()'s real listing, the loop as a
                 track round fetch / decode / execute, and the frame: locals and a stack
                 | a bar steps down the listing while values are pushed, popped and
                 stored; it jumps back twice; 12 is returned and the frame goes; the add
                 is renamed BINARY_OP_ADD_INT (specialised), then three more
                 | "The interpreter: a loop written in C, one frame per call."
     4 objects   what is a value?               the 28 bytes of an int; sizes of
                 objects with their common header; two names on one list; the small ints
                 | bytes decode into count, type, value; bars grow; b = a draws a second
                 reference; a == c but not a is c; 256 is shared, a 257 built at run time
                 is not | "Everything is an object: a count, a type, a value."
     5 memory    who frees it?                  a chart of one count; a cycle and the
                 collector; an arena cut into pools and blocks
                 | the count steps 1, 2, 1, 0; two nodes keep each other at 1 and are
                 swept; ticks of young and older collections; a block is freed, reused
                 | "Counting frees most objects at once. The collector frees cycles."
     6 list      what does a list cost?         the array of slots with its spare room,
                 the staircase of its room, five measured timings
                 | appends fill slots; a full array moves to a bigger one (it did, in
                 this run); a staircase draws to 64; insert shifts everything; bars on a
                 log scale | "A list is an array: index and append are cheap ..."
     7 dict      how does a dict find a key?    hash, index table, entries
                 | apple, pear, plum land; fig collides and probes on; a lookup repeats
                 the walk; slots tried and time, for 5 keys and 5,000,000; the sixth key
                 rebuilds the table at 16 slots; a list is refused as a key
                 | "A dict: hash, slot, entry. Constant time on average; hashable keys."
     8 gil       why don't threads speed it up? four threads traced: who holds the lock
                 | a lost update, drawn; the trace is swept by a clock, the lock hops
                 from lane to lane; measured bars; four waits overlap; the same threads
                 on the build with no GIL run side by side; your own lock
                 | "The GIL: one thread runs Python at a time. Waiting releases it."
     9 syscall   how does print reach a screen? user space above, the kernel below
                 | a write waits at the border, crosses, prints, comes back; a thousand
                 prints fill a buffer and cross once; a blocked thread sleeps, another
                 runs, data wakes it
                 | "A system call asks the kernel. A thread that waits uses no CPU."
    10 waiting   threads, asyncio or processes? 50 real requests on a time axis, three
                 ways, then the measured rule
                 | a staircase of waits takes 5 s; 50 threads overlap; one thread and an
                 event loop do the same
                 | "Waiting: threads or asyncio. Computing: processes."
    11 recap     the ten pictures again, in miniature, lit one by one.

Persistent motif: one program, app.py (it totals the list [3, 4, 5]), followed from the
shell to the kernel: its process, its line 7, its bytecode, its frame, its objects.
Fixed-size pieces of memory come back as grids (pages, pools, blocks).

Data: ``data/facts.json`` (``/opt/homebrew/bin/python3.14 -I data/bake.py``). Numbers
said by the narrator are read from it (``SAID``) and what the lines take for granted is
asserted right under it, so a new bake that changes one changes the line (or stops the
import), and the voice has to be recorded again. Scenes render alone
(``./render.sh process --quick --check``) or stitched (``./render.sh --stitch``).
Pacing: ``CP_VOICE=0`` (pace for a reader at ``CP_WPS``), ``CP_QUICK``.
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

F = json.loads((HERE / "data" / "facts.json").read_text())
VOICE = load_voice(HERE / "narration" / "voice.json", "CP")
PY = F["python"]
MACHINE = f"CPython {PY}, {F['machine']['os']}, {F['machine']['cpu']}"

# ---- numbers, as the narrator says them -------------------------------------------- #
_ONES = ("zero one two three four five six seven eight nine ten eleven twelve thirteen fourteen fifteen "
         "sixteen seventeen eighteen nineteen").split()
_TENS = "_ _ twenty thirty forty fifty sixty seventy eighty ninety".split()


def words(n):
    n = int(n)
    if n < 20:
        return _ONES[n]
    if n < 100:
        return _TENS[n // 10] + (f"-{_ONES[n % 10]}" if n % 10 else "")
    assert n < 1000
    return f"{_ONES[n // 100]} hundred" + (f" {words(n % 100)}" if n % 100 else "")


def point(x):
    whole, tenth = f"{x:.1f}".split(".")
    return f"{words(whole)} point {words(tenth)}"


P, C, L, O, M, LI, D, G, S, W = (F[k] for k in ("process", "compile", "loop", "objects", "memory", "list", "dict",
                                                 "gil", "syscalls", "waiting"))
SAID = {
    "stack_mb": words(P["regions"]["stack"]["virtual_kb"] // 1024),
    "stack_pages": words(P["stack_pages"]),
    "total_gb": words(round(P["total_kb"] / 2**20)),
    "rss_mb": words(round(P["rss_kb"] / 1024)),
    "nbytes": words(C["nbytes"]),
    "int_bytes": words(O["sizes"]["int"]),
    "resizes": words(LI["million_resizes"]),
    "search_ms": point(LI["ns"]["search"] / 1e6),
    "set_ns": words(round(LI["ns"]["set_search"])),
    "threads4": point(G["cpu"]["threads4"]),
    "procs4": point(G["cpu"]["procs4"]),
    "ft4": point(G["free_threaded"]["threads4"]),
    "interval": words(G["interval_ms"]),
    "n": words(W["n"]),
    "row": words(round(W["row"]["total"])),
}
# what the lines below take for granted about the measurements
assert L["additions_to_specialise"] == 2, "the narrator says: at its second addition"
assert 200e3 < LI["ns"]["insert_front"] < 300e3, "the narrator says: a quarter of a millisecond"
assert D["cost"]["small"]["slots"] < 2 and D["cost"]["big"]["slots"] < 2, "the narrator says: one or two slots"
assert D["cost"]["big"]["ns"] > 3 * D["cost"]["small"]["ns"], "the narrator says: the big dict is still slower"
assert G["cpu"]["threads4"] > G["cpu"]["row4"] - 0.05, "the narrator says: no faster than four jobs in a row"
assert S["blocking"]["switches"] == S["blocking"]["reads"] == 100, "the narrator says: a hundred reads, a hundred"
assert 5 < S["ns"]["write"] / S["ns"]["buffered"] < 12, "the narrator says: several times more"
assert round(W["threads"]["total"], 1) == round(W["asyncio"]["total"], 1) == W["delay"] == 0.1
assert O["small"] == [-5, 256] and M["alloc"]["arena"] == 1 << 20 and G["interval_ms"] == 5
assert M["alloc"]["small"] == 512 and LI["story"][1] == [5, 8, True], "the list's first resize moved its array"

NOTES = {
    "process": f"A real fork and exec; then vmmap and ps of the child. {MACHINE}",
    "compile": f"tokenize, ast and dis on line 7 of app.py; the bytes are total.__code__.co_code. CPython {PY}",
    "loop": f"A traced call of total([3, 4, 5]) (sys.settrace, CPython {PY}). The loop in C is a sketch.",
    "objects": f"Bytes read from memory (ctypes); sizes from sys.getsizeof; objects.py really ran. CPython {PY}",
    "memory": f"Counts read from memory; gc.callbacks; sys._debugmallocstats(). CPython {PY}",
    "list": f"Room from sys.getsizeof; timings on 1,000,000 items. {MACHINE}",
    "dict": f"The table read from the dict's memory with ctypes (PYTHONHASHSEED={D['seed']}). CPython {PY}",
    "gil": f"Timed and traced on CPython {PY}; the last bar is the free-threaded {G['free_threaded']['version']}. "
           f"{F['machine']['cpu']}",
    "syscall": f"Writes counted on a file object; context switches from getrusage. CPython {PY}, {F['machine']['cpu']}",
    "waiting": f"{W['n']} requests to a local server that answers after {W['delay'] * 1000:.0f} ms. {MACHINE}",
    "recap": f"Measured on {MACHINE}. What is drawn, not measured: the README.",
}
assert all(len(n) <= 100 for n in NOTES.values()), [k for k, n in NOTES.items() if len(n) > 100]

# ---- the narration (one entry per beat) ---------------------------------------------- #
INTRO_VO = ("What really happens when you run a Python program? Ten pictures, from your source file down to "
            "the kernel, to have in your head for an interview.")
VO = {
    "process": [
        "You type python app.py. The shell forks: the kernel makes a copy of it, a new process with its own "
        "number. Then that copy replaces its program with the Python interpreter.",
        "A process is the kernel's container for a running program. It owns an address space: "
        "machine code, data, a heap that grows as objects are made, and a stack for the interpreter's own C calls.",
        "These addresses are virtual. The kernel backs them with real memory one page at a time, and only when a "
        f"page is first touched. Of this stack's {SAID['stack_mb']} megabytes, {SAID['stack_pages']} pages are in "
        f"memory. In all, on this Mac, the process has reserved {SAID['total_gb']} gigabytes of addresses, and it "
        f"occupies {SAID['rss_mb']} megabytes of RAM.",
        "It also owns a table of open files: descriptors zero, one and two are its input, its output and its "
        "errors. And it has one thread: the unit the kernel schedules onto a processor core.",
    ],
    "compile": [
        "Python is compiled before it runs. CPython first cuts the source text into tokens: here, three names "
        "and two operators.",
        "A parser arranges the tokens into a tree that follows the grammar. This line is an assignment: its "
        "target is s, and its value is an addition, of s and p.",
        "Then the compiler walks the tree and writes bytecode: instructions for a simple stack machine. "
        "Push s and p. Add them. Store the result in s.",
        f"The whole function becomes a code object: {SAID['nbytes']} bytes of bytecode, with its constants and "
        "its variable names. For a module you import, the result is cached on disk, in the pycache folder, so "
        "the next run skips the compiling.",
    ],
    "loop": [
        "Bytecode is run by a loop, written in C. It reads one instruction, does what it says, and moves on to "
        "the next. Each call gets a frame: its local variables, and a small stack for values in transit.",
        "Follow one turn of the for loop. The first instruction pushes the next item, three, and a store pops it "
        "into p. Then s and p are pushed. The add pops both, and pushes their sum. And a store puts it back in s.",
        "A jump goes back up, and the loop goes round again: seven, then twelve. When the list runs out, the function "
        "returns the value on top of its stack, and the frame is thrown away.",
        "The interpreter also adapts. An instruction that keeps seeing the same types is rewritten in place into "
        "a specialised one: at its second addition, the generic add became an add for integers only.",
    ],
    "objects": [
        "Everything those instructions push and pop is an object. And in the standard build, every object starts "
        "with the same two fields: a reference count, and a pointer to its type.",
        f"That is why this integer takes {SAID['int_bytes']} bytes, where C would use eight: the header "
        "comes first, the number itself last.",
        "A variable is not a box that holds a value. It is a name, bound to an object. Bind a second name to the "
        "same list, append through it, and the first name sees four items: there is only one list.",
        "Equals compares values. Is compares identity: the address. Two equal lists are still two objects. And "
        "CPython keeps one shared copy of each small integer, from minus five to two hundred fifty-six: so "
        "comparing with is gives true for two fifty-six, and false for a two fifty-seven built at run time. Keep "
        "is for None, never for numbers.",
    ],
    "memory": [
        "Who frees all these objects? First, the count itself. A new reference adds one; a reference that goes "
        "away takes one off. The moment it reaches zero, the object is freed.",
        "But counting cannot see a cycle. Two objects that refer to each other keep each other at one, even when "
        "no name can reach them.",
        "So CPython also runs a garbage collector. It tracks the objects that can hold references, and looks for "
        "groups that only refer to one another. Young objects are checked often; the ones that survive, more "
        "rarely.",
        "Underneath sits CPython's own allocator, for small objects. Asking the system is slow, so it takes a megabyte at "
        "a time, an arena, cuts it into pools, and each pool into blocks of one size. A freed block goes to the "
        "next object of that size.",
    ],
    "list": [
        "A list is an array of references, with spare room at the end. Reading item i is a single step: its "
        "address is computed, not searched for.",
        "Append fills the next free slot. When the room runs out, the list asks for a bigger block, with extra "
        f"space, so the next appends are free again. A million appends ask for more room only {SAID['resizes']} "
        "times: constant time, on average.",
        "But inserting at the front shifts every item, and in checks them one by one. On a million items, the "
        f"insert takes a quarter of a millisecond, and the search for a missing value, {SAID['search_ms']} "
        f"milliseconds. A set answers the same question in {SAID['set_ns']} nanoseconds.",
    ],
    "dict": [
        "The dict is the structure Python itself runs on: a module's globals are a dict; so is an object's "
        "dunder dict; so are the keyword arguments a function collects.",
        "To store a key, Python hashes it: a number computed from its contents. The low bits of the hash choose "
        "a slot in a small index table, and the slot points to an entry: the key and its value, kept in "
        "insertion order.",
        "When two keys want the same slot, that is a collision. Python just tries another slot, in a sequence "
        "derived from the hash, until it finds a free one.",
        "A lookup repeats the walk: hash, slot, compare the key, read the value. Five keys or five million, it "
        "tries one or two slots: constant time, on average. The big dict is still slower, because its table no "
        "longer fits in the processor's cache.",
        "Two rules follow. The table is kept at most two thirds full: past that, it is rebuilt, here with twice "
        "the slots. And a key's hash must never change: so keys must be hashable, like strings, numbers and "
        "tuples of those, and unlike lists.",
    ],
    "gil": [
        "Threads share one process: the same objects, and the same reference counts. If two threads changed one "
        "count at the same instant, an update could be lost, and memory corrupted.",
        "CPython's answer is one lock: the global interpreter lock, or GIL. A thread must hold it to run Python "
        f"bytecode, and one that has waited {SAID['interval']} milliseconds asks the holder to pass it on. Here "
        "are four threads, traced: one runs at a time.",
        "So for pure Python computing, threads buy nothing: four jobs on four threads take "
        f"{SAID['threads4']} seconds, no faster than four jobs in a row. On four processes, each with its own "
        f"interpreter and its own lock: {SAID['procs4']}.",
        "Two things soften this. A thread that waits, on the network or the disk, releases the lock while it "
        "waits, so threads still help with input and output. And since version three thirteen, there is an "
        f"optional build with no global lock: there, the four threads take {SAID['ft4']} seconds.",
        "Either way, the lock protects the interpreter, not your program: data shared between threads still "
        "needs locks of its own.",
    ],
    "syscall": [
        "A process cannot touch the screen, the disk or the network. They belong to the kernel. To print, "
        "Python has to ask, with a system call: write, on descriptor one.",
        "The processor switches to kernel mode, the kernel does the work, and switches back. That round trip "
        "costs several times more than a write into Python's own memory. So output is buffered: a thousand "
        "prints to a file become a single system call.",
        "And when the answer is not there yet, a read on an empty socket, the kernel puts the thread to sleep. "
        "It uses no processor, and the core runs another thread instead. When the data arrives, the kernel wakes "
        "it up. Giving up the core like this is a voluntary context switch: a hundred reads, a hundred of them.",
    ],
    "waiting": [
        f"Most servers wait far more than they compute. Take {SAID['n']} requests that each take a tenth of a "
        f"second. One after the other: {SAID['row']} seconds.",
        "Give each request its own thread, and the waits overlap: the whole batch takes a tenth of a second. "
        f"The price is {SAID['n']} threads, each with its own stack, for the kernel to schedule.",
        "Asyncio gets the same result with a single thread. A coroutine runs until it awaits something that is "
        "not ready; then it is paused, and an event loop asks the kernel which sockets have data, and resumes the "
        "coroutines that can go on.",
        "So the rule is short. If the program waits, on input and output: threads, or asyncio and its single "
        "thread. If it computes, in pure Python: processes. And measure before you choose.",
    ],
    "recap": [
        "So: python app.py. The kernel makes a process. CPython compiles the file to bytecode, and a loop "
        "written in C runs it, frame by frame.",
        "Every value is an object, with a count and a type, freed when the count reaches zero. Lists are arrays. "
        "Dicts are hash tables.",
        "One lock lets one thread run Python at a time. Everything outside the process goes through the kernel. "
        "And a program that waits wants threads or asyncio; one that computes wants processes. Ten pictures: now "
        "they are yours.",
    ],
}

CHAPTERS = ("process", "compile", "loop", "objects", "memory", "list", "dict", "gil", "syscall", "waiting")
PY_C = {"def": KW, "return": KW, "for": KW, "in": KW, "del": KW, "import": KW, "class": KW, "pass": KW,
        "print": FUNC, "total": FUNC, "append": FUNC, "collect": FUNC, "0": NUM, "[3, 4, 5]": NUM,
        "[3, 4, 5, 6]": NUM, "6": NUM}
X0 = -6.75  # the left margin of every scene
# app.py as it is drawn: one blank line where the file has two; APP_ROW maps a line of
# the file to its row in the window
APP_LINES, APP_ROW = [], {}
for _n, _ln in enumerate(C["source"].rstrip("\n").split("\n"), start=1):
    if _ln == "" and APP_LINES and APP_LINES[-1] == "":
        continue
    APP_LINES.append(_ln)
    APP_ROW[_n] = len(APP_LINES)
assert APP_LINES[APP_ROW[7] - 1].strip() == C["stmt"]


class _Common(NarratedMixin):
    pace = Pace.from_env("CP", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "Python, Under the Hood"
    SUBTITLE = "What happens when you run python app.py"
    TAGLINE = f"ten pictures for the interview, measured on CPython {PY}"
    RECAP = "Bytecode, objects, counts, one lock, and a kernel underneath."
    RULE_COLOR = PROC_C
    TRACE_ENV = "CP_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("CP_WPS", 2.6))
    VO_PAD = 0.6
    SCENES = (*CHAPTERS, "recap")

    # ---- shared pieces ------------------------------------------------------------ #
    def intro_emblem(self):
        cells = VGroup(*[RoundedRectangle(width=0.2, height=0.2, corner_radius=0.04).set_stroke(
            GOLD if i == 1 else PROC_C, 3) for i in range(3)]).arrange(RIGHT, buff=0.07)
        return cells

    def say(self, text, color=INK, fs=None, y=CAPTION_Y + 0.12, weight="MEDIUM"):
        """The caption, a little higher: clear of the source line under it."""
        return super().say(text, color=color, fs=fs, y=y, weight=weight)

    def pips(self, k):
        """Where we are: ten marks at the top right, this chapter's in gold."""
        g = VGroup()
        for i in range(len(CHAPTERS)):
            r = RoundedRectangle(width=0.2, height=0.2, corner_radius=0.05)
            if i < k:
                r.set_stroke(MUTED, 1.5).set_fill(MUTED, 0.55)
            elif i == k:
                r.set_stroke(GOLD, 2).set_fill(GOLD, 1)
            else:
                r.set_stroke(FAINT, 1.5).set_fill(BG, 1)
            g.add(r)
        g.arrange(RIGHT, buff=0.1).move_to([6.75 - g.width / 2, 3.42, 0])
        return g

    def chapter(self, name, label, color):
        k = CHAPTERS.index(name) if name in CHAPTERS else len(CHAPTERS)
        h = self.section_header(f"{k + 1} · {label}" if name in CHAPTERS else label, color)
        foot, pips = self.note(NOTES[name]), self.pips(k)
        self.foot, self.hud = foot, [h, pips, foot]
        self.play(FadeIn(h, shift=DOWN * 0.2), FadeIn(pips), FadeIn(foot), run_time=0.5)
        return h

    def clear_stage(self, rt=0.5):
        """Everything but the chapter's header, its marks and its source line leaves."""
        gone = [m for m in self.mobjects if m not in self.hud]
        for m in gone:
            m.clear_updaters()
        self.play(*[FadeOut(m) for m in gone], run_time=rt)
        self.hlrect = None

    @staticmethod
    def shines(*refs):
        """Ambient motion for a wait: light runs along each reference, then it rests,
        for exactly the time of the wait."""
        def anims(rt):
            lit = min(rt, 1.2)
            return [Succession(r.shine(rt=lit), Wait(max(0.01, rt - lit))) for r in refs]

        return anims

    def amb(self, *mobs, amp=0.07):
        return lambda rt: throbs(list(mobs), rt, amp=amp)

    def code(self, lines, title, x0=X0, top=2.5, w=4.3, target_h=3.2, fs=20):
        spec = [((len(ln) - len(ln.lstrip(" "))) // 4, ln.strip()) for ln in lines]
        panel, rows = code_panel(spec, PY_C, title=title, target_w=w - 0.9, target_h=target_h, fs=fs)
        panel.move_to([x0 + panel.width / 2, top - panel.height / 2, 0])
        return panel, rows

    def app_code(self, **kw):
        """app.py in a window (a pair of blank lines is drawn as one)."""
        return self.code(APP_LINES, "app.py", **{"target_h": 2.9, **kw})

    def at(self, panel, rows, line, color=GOLD):
        """Move the code highlight to line ``line`` (1-based) of a panel: an animation."""
        new = self.hl_lines(panel, rows, [line - 1], color)
        if self.hlrect is None:
            self.hlrect = new
            return FadeIn(new, run_time=0.3)
        return Transform(self.hlrect, new, run_time=0.3)

    def typed(self, line, rt=0.9):
        """A command appears letter by letter (a terminal, never a caption)."""
        glyphs = list(line.body)
        return LaggedStart(*[FadeIn(g, run_time=0.06) for g in glyphs], lag_ratio=1.0, run_time=rt)

    # ====================================================================== #
    # 1 · A process
    # ====================================================================== #
    def scene_process(self):
        vo, R = VO["process"], P["regions"]
        self.chapter("process", "A process", PROC_C)
        term = Term("", X0, 2.45, 4.1, rows=1, fs=19)
        cmd = left_at(mono_line("python app.py", fs=19, color=INK), term.prompt.get_right()[0] + 0.14,
                      term.prompt.get_y())
        shell = Tile("shell", f"pid {P['shell_pid']}", -5.8, 0.3, w=1.8, h=0.95)
        child = Tile("shell", f"pid {P['pid']}", -3.6, 0.3, w=1.8, h=0.95)
        fork_arrow = arr(shell.box.get_right(), child.box.get_left(), color=GOLD, sw=3, buff=0.06, tip=0.14)
        fork_lab = mono_line("fork()", fs=17, color=GOLD).move_to([-4.7, 1.0, 0])
        exec_lab = mono_line("exec()", fs=17, color=GOLD).move_to([-3.6, -0.42, 0])

        # the address space (drawn in the textbook order; the sizes are this process's)
        ax, aw = -1.95, 3.3
        gb = lambda kb: f"{kb / 2**20:.1f} GB" if kb < 10 * 2**20 else f"{kb / 2**20:.0f} GB"  # noqa: E731
        spec = [("code", "code", size(R["code"]["virtual_kb"]), 0.78, CODE_C, False),
                ("data", "data", gb(R["data"]["virtual_kb"]), 0.62, VAL_C, False),
                ("heap", "heap", size(R["heap"]["virtual_kb"]), 0.78, OBJ_C, False),
                ("guard", "reserved, unused", gb(R["guard"]["virtual_kb"]), 1.05, MUTED, True),
                ("stack", "stack", size(R["stack"]["virtual_kb"]), 0.78, PROC_C, False)]
        assert R["data"]["virtual_kb"] > 2**20 > R["code"]["virtual_kb"], "data is shown in GB, code in MB"
        reg, y = {}, -2.55
        for key, name, note, h, color, dashed in spec:
            reg[key] = Region(name, note, ax, y, aw, h, color, dashed=dashed, fs=18 if dashed else 20)
            y += h + 0.07
        space_t = left_at(line_txt("virtual address space", fs=20, color=INK, weight="BOLD"), ax, 2.3)
        space_s = left_at(line_txt(f"process {P['pid']}: Python and its libraries", fs=16, color=MUTED), ax, 1.97)
        clamp_width(space_s, aw + 0.3, about_edge=LEFT)

        # beat 0: the shell forks, the copy execs python
        self.play(FadeIn(term), FadeIn(shell, shift=UP * 0.1), run_time=0.7)
        self.voice(vo[0])
        self.cue("You type")
        self.play(self.typed(cmd, 1.1))
        self.cue("forks", ambient=self.amb(shell.box, amp=0.03))
        self.play(FadeIn(child, shift=RIGHT * 1.6), GrowArrow(fork_arrow), FadeIn(fork_lab, shift=UP * 0.08),
                  run_time=0.9)
        self.cue("its own number", ambient=self.amb(child.box, amp=0.03))
        self.play(flash(child.sub, rt=1.0), run_time=1.0)
        self.cue("replaces", ambient=self.amb(child.box, amp=0.03))
        self.play(child.rename("python"), FadeIn(exec_lab, shift=UP * 0.08), glow(child.box, GOLD, rt=1.0))
        out = term.line(0, P["printed"])
        self.play(FadeIn(out, shift=RIGHT * 0.1), run_time=0.4)
        self.hold(ambient=self.amb(child.box, amp=0.03))

        # beat 1: what the process owns: an address space
        self.voice(vo[1])
        self.cue("container")
        self.play(glow(child.box, PROC_C, rt=1.0), run_time=1.0)
        self.cue("address space")
        self.play(FadeIn(space_t, shift=DOWN * 0.1), FadeIn(space_s, shift=DOWN * 0.1), run_time=0.6)
        for key, phrase in (("code", "machine code"), ("data", "data,"), ("heap", "a heap"), ("stack", "a stack")):
            self.cue(phrase)
            extra = [FadeIn(reg["guard"])] if key == "stack" else []
            self.play(FadeIn(reg[key], shift=UP * 0.12), *extra, run_time=0.55)
        self.hold(ambient=self.amb(reg["heap"].band, reg["stack"].band, amp=0.02))

        # beat 2: virtual memory: pages, and what is really in RAM
        self.voice(vo[2])
        self.cue("virtual")
        self.play(flash(space_t, rt=1.1), run_time=1.1)
        gx = 1.95
        grid = Grid(16, 64, gx, 1.72, cell=0.06, gap=0.014)
        npages = R["stack"]["virtual_kb"] * 1024 // P["page"]
        assert npages == 16 * 64
        grid_t = left_at(line_txt(f"the stack: {npages:,} pages of {P['page'] // 1024} KB", fs=18, color=PROC_C), gx,
                         2.05)
        zoom = VGroup(Line([ax + aw, reg["stack"].top, 0], [gx - 0.06, 1.72, 0]),
                      Line([ax + aw, reg["stack"].y0, 0], [gx - 0.06, 1.72 - grid.h, 0])).set_stroke(PROC_C, 1.5,
                                                                                                      opacity=0.6)
        self.cue("one page at a time")
        self.play(Create(zoom), FadeIn(grid_t), FadeIn(grid, lag_ratio=0.0), run_time=0.9)
        lit = VGroup(*[grid.mark(i, GOLD, grow=1.25) for i in range(P["stack_pages"])])
        lit_t = left_at(line_txt(f"{P['stack_pages']} pages in memory", fs=18, color=GOLD, weight="BOLD"), gx,
                        1.72 - grid.h - 0.28)
        fault = left_at(line_txt("first touch: a page fault gives it memory", fs=16, color=MUTED), gx,
                        1.72 - grid.h - 0.62)
        assert fault.get_right()[0] < 6.75
        self.cue(f"{SAID['stack_pages']} pages", ambient=self.amb(grid_t, amp=0.02))
        self.play(LaggedStart(*[FadeIn(m, scale=2.5) for m in lit], lag_ratio=0.25), FadeIn(lit_t, shift=UP * 0.08),
                  FadeIn(fault), run_time=0.9)
        # the totals: vmmap's for the addresses, ps's for the memory in use
        bw, total_gb = grid.w, P["total_kb"] / 2**20
        big1 = left_at(line_txt(f"{total_gb:.0f} GB", fs=40, color=INK, weight="BOLD"), gx, -0.95)
        lab1 = line_txt("of addresses reserved", fs=19, color=MUTED)
        align_baselines(big1, lab1.next_to(big1, RIGHT, buff=0.22))
        bar1 = Rectangle(width=bw, height=0.16).set_stroke(width=0).set_fill(FAINT, 1).move_to(
            [gx + bw / 2, -1.45, 0])
        ram_x = gx + bw * P["ram_gb"] / total_gb
        ram_tick = Line([ram_x, -1.32, 0], [ram_x, -1.62, 0]).set_stroke(MUTED, 2)
        ram_lab = left_at(line_txt(f"{P['ram_gb']} GB: all the RAM of this Mac", fs=16, color=MUTED), ram_x + 0.1,
                          -1.72)
        big2 = left_at(line_txt(f"{round(P['rss_kb'] / 1024)} MB", fs=40, color=GOLD, weight="BOLD"), gx, -2.35)
        lab2 = line_txt("in RAM (RSS)", fs=19, color=MUTED)
        align_baselines(big2, lab2.next_to(big2, RIGHT, buff=0.22))
        sliver = Rectangle(width=0.035, height=0.16).set_stroke(width=0).set_fill(GOLD, 1).move_to(
            [gx + 0.0175, -1.45, 0]).set_z_index(2)
        self.cue("In all", ambient=self.amb(lit_t, amp=0.03))
        self.play(FadeIn(big1, shift=UP * 0.1), FadeIn(lab1), GrowFromEdge(bar1, LEFT), run_time=0.9)
        self.play(FadeIn(ram_tick), FadeIn(ram_lab), glow(reg["guard"].band, GOLD, rt=0.9), run_time=0.9)
        self.cue(f"{SAID['rss_mb']} megabytes", ambient=self.amb(big1, amp=0.02))
        self.play(FadeIn(big2, shift=UP * 0.1), FadeIn(lab2), FadeIn(sliver, scale=3), run_time=0.7)
        self.hold(ambient=self.amb(big2, amp=0.04))

        # beat 3: open files, and a thread
        self.voice(vo[3])
        fds_t = left_at(line_txt("open files", fs=18, color=KERN_C, weight="BOLD"), X0, -0.88)
        fd_cells = Cells(3, X0, -1.1, w=0.5, h=0.36, gap=0.06, down=True, stroke=KERN_C)
        fd_nums = [fd_cells.text(i, i, fs=18) for i in range(3)]
        fd_txt = [left_at(mono_line(s, fs=17, color=INK), X0 + 0.68, fd_cells.pos(i)[1]) for i, s in
                  enumerate(("input   (stdin)", "output  (stdout)", "errors  (stderr)"))]
        fd_any = left_at(line_txt("each: a terminal, a file, a pipe, a socket", fs=16, color=MUTED), X0 + 2.95, -0.88)
        clamp_width(fd_any, ax - 0.2 - (X0 + 1.55), about_edge=LEFT)
        fd_any.move_to([X0 + 1.55, -0.88, 0], aligned_edge=LEFT)
        self.cue("table of open files")
        self.play(FadeIn(fds_t, shift=UP * 0.08), FadeIn(fd_cells), *[FadeIn(n) for n in fd_nums], run_time=0.6)
        self.cue("zero, one and two")
        self.play(LaggedStart(*[FadeIn(t, shift=RIGHT * 0.1) for t in fd_txt], lag_ratio=0.5), FadeIn(fd_any),
                  run_time=1.5)
        th = tag("1 thread", PROC_C, fs=18)
        th.move_to([X0 + th.width / 2, -2.66, 0])
        cores = VGroup(*[RoundedRectangle(width=0.11, height=0.22, corner_radius=0.03).set_stroke(FAINT, 1.5).set_fill(
            PANEL, 1) for _ in range(G["cores"])]).arrange(RIGHT, buff=0.035)
        cores.move_to([th.get_right()[0] + 0.3 + cores.width / 2, -2.66, 0])
        cores_t = left_at(line_txt(f"{G['cores']} cores", fs=16, color=MUTED), cores.get_right()[0] + 0.12, -2.66)
        assert cores_t.get_right()[0] < ax - 0.12, "the cores stay in their own column"
        self.cue("one thread", ambient=self.amb(*fd_txt, amp=0.02))
        self.play(FadeIn(th, shift=UP * 0.1), FadeIn(cores), FadeIn(cores_t), run_time=0.6)
        self.cue("schedules")
        token = glow_dot(PROC_C, r=0.07)
        hop = polyline(th.get_right() + RIGHT * 0.05, cores[4].get_center())
        self.play(Travel(token, hop, run_time=0.8, keep=True),
                  Succession(Wait(0.7), cores[4].animate(run_time=0.3).set_fill(PROC_C, 0.9).set_stroke(PROC_C, 2)))
        self.play(self.keep("A process: private virtual memory, open files, and threads."))
        self.settle(ambient=self.amb(cores[4], amp=0.25))
        self.wipe()

    # ====================================================================== #
    # 2 · Compiling
    # ====================================================================== #
    def scene_compile(self):
        vo = VO["compile"]
        self.chapter("compile", "Compiled to bytecode", OBJ_C)
        panel, rows = self.app_code()
        cx = 2.3
        # the line, one piece per token
        fs, adv = 44, ADV * 44
        cols = [0, 2, 4, 6, 8]  # where each token starts in "s = s + p"
        assert [C["stmt"][c] for c in cols] == [t[1] for t in C["tokens"]]
        x0, y_src = cx - 4.5 * adv, 2.18
        hue = {"NAME": VAL_C, "EQUAL": OBJ_C, "PLUS": KERN_C}
        toks = [mono_line(t, fs=fs, color=INK).move_to([x0 + (c + 0.5) * adv, y_src, 0]) for c, (_, t) in
                zip(cols, C["tokens"], strict=True)]
        boxes = [rbox(adv * 1.55, 0.74, hue[k], fill=0.1, sw=2.2).move_to([x0 + (c + 0.5) * adv, y_src, 0]) for
                 c, (k, _) in zip(cols, C["tokens"], strict=True)]
        tags = [mono_line(k, fs=16, color=hue[k]).move_to([x0 + (c + 0.5) * adv, y_src - 0.62, 0]) for c, (k, _) in
                zip(cols, C["tokens"], strict=True)]
        # the tree
        n_assign = Node("Assign", None, cx - 0.4, 0.72)
        n_target = Node("Name", "s", cx - 2.05, -0.2, color=VAL_C)
        n_binop = Node("BinOp", None, cx + 1.2, -0.2)
        n_left = Node("Name", "s", cx - 0.5, -1.12, color=VAL_C)
        n_add = Node("Add", None, cx + 1.2, -1.12, color=KERN_C)
        n_right = Node("Name", "p", cx + 2.9, -1.12, color=VAL_C)
        e_target, e_value = edge(n_assign, n_target, "target"), edge(n_assign, n_binop, "value")
        e_left, e_op, e_right = edge(n_binop, n_left, "left"), edge(n_binop, n_add, "op"), edge(n_binop, n_right, "right")
        tree_t = left_at(line_txt("syntax tree (AST)", fs=18, color=MUTED), -2.1, 0.72)
        # the three instructions of the line
        line7 = [i for i in C["listing"] if i["offset"] in C["line7"]][:3]
        bx = cx - 3.0
        by = [-1.86, -2.24, -2.62]
        ins = [Instr(i["op"], i["arg"], bx, y, fs=18, arg_x=bx + 33 * ADV * 18 + 0.3) for i, y in
               zip(line7, by, strict=True)]
        byte_t = left_at(line_txt("bytecode", fs=18, color=MUTED), -2.1, by[0])

        def fly(src, dst, rt=0.7):
            """A copy of ``src`` travels to ``dst`` and dissolves into it."""
            ghost = src.copy().set_z_index(8)
            return Succession(ghost.animate(run_time=rt).move_to(dst.get_center()).set_opacity(0.0),
                              FadeOut(ghost, run_time=0.01))

        # beat 0: text -> tokens
        self.play(FadeIn(panel), run_time=0.6)
        self.voice(vo[0])
        self.cue("compiled")
        self.play(self.at(panel, rows, APP_ROW[7]), run_time=0.4)
        self.play(LaggedStart(*[FadeIn(t, shift=RIGHT * 0.5 + UP * 0.2) for t in toks], lag_ratio=0.12), run_time=0.9)
        self.play(LaggedStart(*[Create(b) for b in boxes], lag_ratio=0.2), run_time=self.span("tokens", floor=1.0))
        self.cue("three names")
        names_i, ops_i = [0, 2, 4], [1, 3]
        self.play(*[FadeIn(tags[i], shift=DOWN * 0.08) for i in names_i], *[glow(boxes[i], VAL_C, rt=0.9) for i in names_i],
                  run_time=0.9)
        self.cue("two operators")
        self.play(*[FadeIn(tags[i], shift=DOWN * 0.08) for i in ops_i], *[glow(boxes[i], GOLD, rt=0.9) for i in ops_i],
                  run_time=0.9)
        self.hold(ambient=self.amb(*toks, amp=0.03))

        # beat 1: tokens -> tree
        self.voice(vo[1])
        self.cue("a tree")
        self.play(FadeIn(tree_t, shift=RIGHT * 0.1), run_time=0.5)
        self.cue("an assignment", ambient=self.amb(*boxes, amp=0.08))
        self.play(FadeIn(n_assign, scale=0.8), fly(toks[1], n_assign), run_time=0.7)
        self.cue("target is s", ambient=self.amb(n_assign, amp=0.03))
        self.play(Create(e_target), FadeIn(n_target, scale=0.8), fly(toks[0], n_target), run_time=0.7)
        self.cue("an addition", ambient=self.amb(n_target, amp=0.03))
        self.play(Create(e_value), FadeIn(n_binop, scale=0.8), run_time=0.5)
        self.play(Create(e_op), FadeIn(n_add, scale=0.8), fly(toks[3], n_add), run_time=0.6)
        self.cue("of s and p")
        self.play(Create(e_left), Create(e_right), FadeIn(n_left, scale=0.8), FadeIn(n_right, scale=0.8),
                  fly(toks[2], n_left), fly(toks[4], n_right), run_time=0.8)
        self.hold(ambient=self.amb(n_binop, n_left, n_right, amp=0.03))

        # beat 2: tree -> bytecode
        self.voice(vo[2])
        self.cue("walks the tree")
        walker = glow_dot(GOLD, r=0.08)
        route = polyline(n_assign.box.get_center(), n_binop.box.get_center(), n_left.box.get_center(),
                         n_binop.box.get_center(), n_right.box.get_center(), n_binop.box.get_center(),
                         n_add.box.get_center(), n_assign.box.get_center(), n_target.box.get_center())
        self.play(Travel(walker, route, run_time=self.span("bytecode", floor=1.2), rate_func=linear))
        self.play(FadeIn(byte_t, shift=RIGHT * 0.1), run_time=0.4)
        for k, (phrase, srcs) in enumerate((("Push s and p", (n_left, n_right)), ("Add them", (n_add,)),
                                            ("Store the result", (n_target,)))):
            self.cue(phrase, ambient=self.amb(*srcs, amp=0.05))
            self.play(*[fly(n, ins[k].op, 0.6) for n in srcs], *[glow(n.box, GOLD, rt=0.8) for n in srcs],
                      FadeIn(ins[k], shift=UP * 0.1), run_time=0.8)
        self.hold(ambient=self.amb(*[i.op for i in ins], amp=0.02))

        # beat 3: the code object, and the cache
        self.voice(vo[3])
        gone = VGroup(*toks, *boxes, *tags, n_assign, n_target, n_binop, n_left, n_add, n_right, e_target, e_value,
                      e_left, e_op, e_right, tree_t)
        ny = [2.3, 1.94, 1.58]
        self.play(FadeOut(gone, run_time=0.5),
                  *[i.animate(run_time=0.8).shift(UP * (ny[k] - by[k])) for k, i in enumerate(ins)],
                  byte_t.animate(run_time=0.8).shift(UP * (ny[0] - by[0])))
        raw = bytes.fromhex(C["co_code"])
        ox, ow = bx - 0.25, 6.75 - (bx - 0.25)
        obj = ObjBox("code object", None, ox, 1.2, ow, body_h=3.08, color=CODE_C)
        obj_name = right_at(mono_line("total.__code__", fs=17, color=MUTED), ox + ow - 0.2, 1.2 - HEAD_H / 2)
        per = 11
        cw = (ow - 1.5) / per - 0.06
        grid = [Cells(per, ox + 1.25, 0.42 - r * 0.47, w=cw, h=0.4, gap=0.06) for r in range(len(raw) // per)]
        digits = [g.text(i, f"{raw[r * per + i]:02x}", fs=17, color=INK if raw[r * per + i] else MUTED)
                  for r, g in enumerate(grid) for i in range(per)]
        code_lab = left_at(mono_line("co_code", fs=17, color=CODE_C), ox + 0.2, 0.42)
        self.cue("code object")
        self.play(FadeIn(obj), FadeIn(obj_name), FadeIn(code_lab), *[FadeIn(g) for g in grid], run_time=0.7)
        self.cue(f"{SAID['nbytes']} bytes")
        self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.05) for d in digits], lag_ratio=0.02), run_time=1.0)
        # the three instructions are bytes 16 to 31 of the 44
        lo, hi = C["line7"][0], C["line7"][3]
        mine = [(k // per, k % per) for k in range(lo, hi)]
        self.play(*[grid[r][c].animate.set_fill(GOLD, 0.28).set_stroke(GOLD, 2) for r, c in mine],
                  *[flash(i.op, rt=1.0) for i in ins], run_time=1.0)
        f1 = left_at(mono_line("co_consts", fs=17, color=CODE_C), ox + 0.2, -1.5)
        v1 = left_at(mono_line(C["consts"], fs=17, color=INK), ox + 1.9, -1.5)
        f2 = left_at(mono_line("co_varnames", fs=17, color=CODE_C), ox + 0.2, -1.92)
        v2 = left_at(mono_line(repr(tuple(C["varnames"])), fs=17, color=INK), ox + 1.9, -1.92)
        self.cue("its constants")
        self.play(FadeIn(f1), FadeIn(v1, shift=RIGHT * 0.1), run_time=0.5)
        self.cue("variable names")
        caches = right_at(line_txt("the runs of 00: room for the interpreter's caches", fs=16, color=MUTED),
                          ox + ow - 0.2, -1.5)
        self.play(FadeIn(f2), FadeIn(v2, shift=RIGHT * 0.1), FadeIn(caches), run_time=0.5)
        # the cache: a file next to the source
        pyc = rbox(4.3, 1.0, GOLD, fill=0.08, sw=2.2).move_to([X0 + 2.15, -2.3, 0])
        pyc_name = mono_line(C["pyc"], fs=16, color=INK).move_to(pyc.get_center() + UP * 0.2)
        clamp_width(pyc_name, 4.0)
        pyc_sub = line_txt(f"{C['pyc_bytes']} bytes, written by import app", fs=16, color=MUTED).move_to(
            pyc.get_center() + DOWN * 0.22)
        self.cue("cached on disk", ambient=self.amb(v1, v2, amp=0.02))
        self.play(FadeIn(pyc, shift=UP * 0.1), FadeIn(pyc_name), FadeIn(pyc_sub), run_time=0.7)
        self.cue("skips")
        self.play(glow(pyc, GOLD, rt=1.0), glow(obj.box, GOLD, rt=1.0), run_time=1.0)
        self.play(self.keep("Source is compiled to bytecode. Bytecode is what runs."))
        self.settle(ambient=self.amb(pyc_name, amp=0.02))
        self.wipe()


    # ====================================================================== #
    # 3 · The interpreter loop
    # ====================================================================== #
    def scene_loop(self):
        vo, steps = VO["loop"], L["steps"]
        self.chapter("loop", "The interpreter loop", PROC_C)
        lst = Listing(C["listing"], X0, 2.5, pitch=0.32, fs=16, w=6.5)
        rx, rw = -0.05, 6.8
        # the loop itself: a track round three stations
        ring_t = left_at(line_txt("the loop in Python/ceval.c, as a sketch", fs=17, color=MUTED), rx, 2.62)
        track = RoundedRectangle(width=rw, height=1.3, corner_radius=0.3).set_stroke(KERN_C, 2.5, opacity=0.55)
        track.move_to([rx + rw / 2, 1.72, 0])
        stations = []
        for k, (name, c_line) in enumerate((("fetch", "instr = *ip++"), ("decode", "which opcode?"),
                                            ("execute", "run its C code"))):
            x = rx + rw / 2 + (k - 1) * 2.2
            b = rbox(2.0, 0.84, KERN_C, fill=0.1, sw=2.2).move_to([x, 1.72, 0])
            t = line_txt(name, fs=20, color=KERN_C, weight="BOLD").move_to([x, 1.9, 0])
            c = mono_line(c_line, fs=16, color=MUTED).move_to([x, 1.53, 0])
            g = VGroup(b, t, c)
            g.box = b
            stations.append(g)
        ring = VGroup(track, *stations)
        # one lap, clockwise from the top left: over fetch, decode, execute, and back underneath
        around = [track.point_from_proportion(1 - k / 240) for k in range(240)]
        first = min(range(240), key=lambda k: np.linalg.norm(around[k] - track.get_corner(UL)))
        lap = VMobject().set_points_as_corners([*around[first:], *around[:first], around[first]])
        dot = glow_dot(GOLD, r=0.085).move_to(around[first]).set_z_index(9)

        def turn(rt):
            """The loop goes round once."""
            return MoveAlongPath(dot, lap, run_time=rt, rate_func=linear)

        # the frames: the module's (the caller), and total's
        mod = rbox(rw, 0.5, PROC_C, fill=0.05, sw=2).move_to([rx + rw / 2, 0.55, 0])
        mod_t = left_at(mono_line("frame of <module>", fs=17, color=PROC_C, weight="BOLD"), rx + 0.22, 0.55)
        mod_s = right_at(mono_line("print(total(prices))", fs=16, color=MUTED), rx + rw - 0.22, 0.55)
        fr = FrameBox("total", C["varnames"], C["stacksize"], rx, 0.16, w=rw, row=0.56)
        items = val("[3, 4, 5]", OBJ_C, fs=18).move_to(fr.slot("items")).set_z_index(3)
        off_stack = left_at(line_txt(f"Python frames are kept off the C stack ({L['deep_calls']:,} nested calls ran "
                                     "here)", fs=16, color=MUTED), rx, 0.16 - fr.h - 0.26)
        clamp_width(off_stack, rw, about_edge=LEFT)
        stack, local = [], {"items": items}
        bar = lst.bar(lst.index[steps[0]["offset"]])

        def chip(v):
            if v == "iter":
                return val("list_iterator", CODE_C, fs=15).set_z_index(3)
            return val("[3, 4, 5]" if v == "items" else v, OBJ_C if v == "items" else VAL_C, fs=19).set_z_index(3)

        def do(step, rt=0.5):
            """What one traced instruction does to the frame, as animations."""
            op, arg, anims = step["op"], step["arg"], []
            if op == "LOAD_SMALL_INT":
                c = chip(arg).move_to(fr.stack_at(len(stack)))
                anims, _ = [FadeIn(c, shift=UP * 0.15)], stack.append(c)
            elif op == "STORE_FAST":
                c, old = stack.pop(), local.get(arg)
                anims = [c.animate.move_to(fr.slot(arg))] + ([FadeOut(old, scale=0.7)] if old is not None else [])
                local[arg] = c
            elif op in ("LOAD_FAST_BORROW", "LOAD_FAST_BORROW_LOAD_FAST_BORROW"):
                for name in (x.strip() for x in arg.split(",")):
                    c = local[name].copy()
                    anims.append(c.animate.move_to(fr.stack_at(len(stack))))
                    stack.append(c)
            elif op == "GET_ITER":
                old, c = stack.pop(), chip("iter").move_to(fr.stack_at(len(stack)))
                anims, _ = [swap(old, c, 0.5, shift=UP * 0.0)], stack.append(c)
            elif op == "FOR_ITER" and len(step["stack"]) > len(stack):
                c = chip(step["stack"][-1]).move_to(fr.stack_at(len(stack)))
                anims, _ = [FadeIn(c, shift=UP * 0.3)], stack.append(c)
            elif op == "BINARY_OP":
                b, a = stack.pop(), stack.pop()
                c = chip(step["stack"][-1]).move_to(fr.stack_at(len(stack)))
                anims = [FadeOut(b, shift=DOWN * 0.5, run_time=0.45 * rt), FadeOut(a, run_time=0.45 * rt),
                         Succession(Wait(0.4 * rt), FadeIn(c, scale=1.3, run_time=0.5 * rt))]
                stack.append(c)
            elif op == "POP_ITER":
                anims = [FadeOut(stack.pop(), shift=UP * 0.2)]
            return anims

        def run(k, rt=0.5):
            """Step ``k`` of the trace: the bar moves to its instruction, the loop turns,
            the frame changes."""
            st = steps[k]
            anims = do(st, rt)
            move = Transform(bar, lst.bar(lst.index[st["offset"]]), run_time=min(rt, 0.3))
            if st["op"] == "BINARY_OP":  # its parts carry their own timing, within rt
                self.play(move, turn(rt), *anims)
            else:
                self.play(move, turn(rt), *anims, run_time=rt)

        # beat 0: the loop, the frame
        self.play(FadeIn(lst), FadeIn(ring), FadeIn(ring_t), FadeIn(mod), FadeIn(mod_t), FadeIn(mod_s), FadeIn(fr),
                  FadeIn(items), run_time=0.8)
        self.voice(vo[0])
        self.cue("a loop")
        self.play(FadeIn(dot, scale=0.5), run_time=0.3)
        self.play(turn(1.2), glow(track, GOLD, width=5, rt=1.2))
        self.cue("reads one instruction")
        self.play(FadeIn(bar), glow(stations[0].box, GOLD, rt=0.8), run_time=0.8)
        self.cue("does what it says")
        self.play(*do(steps[0]), turn(0.9), glow(stations[2].box, GOLD, rt=0.9), run_time=0.9)
        self.cue("moves on")
        run(1, 0.8)
        self.cue("a frame")
        self.play(flash(fr.title, rt=0.9), glow(fr.box, PROC_C, rt=0.9), FadeIn(off_stack), run_time=0.9)
        self.cue("local variables")
        self.play(flash(fr.locals_lab, rt=0.9), run_time=0.9)
        self.cue("small stack")
        self.play(flash(fr.stack_lab, rt=0.9), *[glow(c, GOLD, width=4, rt=0.9) for c in fr.cells], run_time=0.9)
        self.hold(ambient=lambda rt: [turn(rt)])

        # beat 1: one turn of the for loop, instruction by instruction
        self.voice(vo[1])
        self.cue("Follow")
        run(2, 0.6)
        run(3, 0.6)
        for k, phrase in ((4, "pushes the next item"), (5, "a store pops"), (6, "s and p are pushed"),
                          (7, "The add pops"), (8, "a store puts")):
            self.cue(phrase)
            run(k, 0.8)
        self.hold()

        # beat 2: back up, twice more, then return
        self.voice(vo[2])
        self.cue("A jump")
        l1 = lst.index[steps[10]["offset"]]
        x_lane = lst.x0 + 0.92
        jump = Ref(None, None, color=GOLD, sw=3, tip_len=0.14,
                   path=[[lst.op_x - 0.08, lst.row_y(lst.index[steps[9]["offset"]]), 0],
                         [x_lane, lst.row_y(lst.index[steps[9]["offset"]]), 0], [x_lane, lst.row_y(l1) - 0.02, 0],
                         [lst.op_x - 0.08, lst.row_y(l1) - 0.02, 0]])
        run(9, 0.5)
        self.play(jump.draw(0.6))
        for first, word in ((10, "seven"), (16, "twelve")):
            rt = max(0.14, (self.span(word, floor=0.9) - 0.15) / 6)
            for k in range(first, first + 6):
                run(k, rt)
            self.play(flash(local["s"], rt=0.6), run_time=0.6)
        self.cue("runs out")
        run(22, 0.5)
        run(23, 0.6)
        self.cue("returns the value")
        run(24, 0.6)
        run(25, 0.4)
        result = stack.pop()
        self.play(result.animate.move_to([rx + 3.4, 0.55, 0]), glow(mod, GOLD, rt=0.9), run_time=0.9)
        self.cue("thrown away")
        gone = VGroup(fr, *local.values(), bar, jump, off_stack)
        self.play(FadeOut(gone, shift=DOWN * 0.15), run_time=0.8)
        self.hold(ambient=self.amb(result, amp=0.06))

        # beat 3: the interpreter rewrites the instructions it has warmed up
        self.voice(vo[3])
        how = rbox(rw, 1.75, CODE_C, fill=0.05, sw=2).move_to([rx + rw / 2, -1.2, 0])
        how_1 = left_at(mono_line(">>> dis.dis(total, adaptive=True)", fs=19, color=INK), rx + 0.3, -0.72)
        how_2 = left_at(line_txt("the listing on the left, after its first call (PEP 659)", fs=17, color=MUTED),
                        rx + 0.3, -1.2)
        how_3 = left_at(line_txt(f"with floats, the add becomes {L['with_floats']}", fs=17, color=MUTED), rx + 0.3,
                        -1.66)
        clamp_width(how_3, rw - 0.6, about_edge=LEFT)
        changed = {int(k): v for k, v in L["changed"].items()}
        add = next(k for k, v in changed.items() if v[1] == "BINARY_OP_ADD_INT")
        others = [k for k in changed if k != add]
        self.cue("adapts")
        self.play(FadeIn(how, shift=UP * 0.1), FadeIn(how_1), run_time=0.7)
        self.cue("keeps seeing", ambient=lambda rt: [turn(rt)])
        addbar = lst.bar(add)
        self.play(FadeIn(addbar), run_time=0.5)
        self.cue("rewritten in place", ambient=lambda rt: [turn(rt)])
        self.play(lst.rename(add, changed[add][1], color=GOLD), run_time=0.9)
        self.cue("integers only", ambient=lambda rt: [turn(rt)])
        self.play(flash(lst.ops[add], rt=1.0), FadeIn(how_2), run_time=1.0)
        self.play(*[lst.rename(k, changed[k][1], color=GOLD) for k in others], FadeIn(how_3), run_time=0.9)
        self.play(self.keep("The interpreter: a loop written in C, one frame per call."))
        self.settle(ambient=lambda rt: [turn(rt)])
        self.wipe()


    # ====================================================================== #
    # 4 · Objects
    # ====================================================================== #
    def scene_objects(self):
        vo, I = VO["objects"], O["int"]
        self.chapter("objects", "Everything is an object", OBJ_C)
        raw = bytes.fromhex(I["bytes"])
        t1 = left_at(mono_line('n = int("1000")', fs=22, color=INK), X0, 2.35)
        t2 = left_at(line_txt(f"its {len(raw)} bytes, at {hx(I['addr'])}", fs=18, color=MUTED), t1.get_right()[0] + 0.3,
                     2.35)
        pitch, bx = 0.62, X0 + 0.72
        rows, offs, digits = [], [], []
        for r in range(4):
            n = min(8, len(raw) - 8 * r)
            y = 1.55 - r * pitch
            rows.append(Cells(n, bx, y, w=0.6, h=0.46, gap=0.07))
            offs.append(left_at(mono_line(f"+{8 * r}", fs=17, color=MUTED), X0, y))
            digits += [rows[r].text(i, f"{raw[8 * r + i]:02x}", fs=20, color=INK if raw[8 * r + i] else MUTED)
                       for i in range(n)]
        lx = rows[0].x1 + 0.3
        mean = [("reference count: 1", GOLD), ("pointer to its type: int", OBJ_C), ("1 digit, positive", KERN_C),
                (f"the digit: {I['digit']}", VAL_C)]
        assert I["count"] == 1 and I["tag"] == 8 and I["digit"] == 1000
        dec = [left_at(line_txt(m, fs=20, color=c, weight="BOLD"), lx if r < 3 else rows[3].x1 + 0.3, 1.55 - r * pitch)
               for r, (m, c) in enumerate(mean)]
        head = SurroundingRectangle(VGroup(rows[0], rows[1]), buff=0.09, corner_radius=0.1).set_stroke(GOLD, 2.5)
        head_t = left_at(line_txt("the header: 16 bytes, in every object of the standard build", fs=18, color=GOLD),
                         bx, 1.55 - 4 * pitch)

        # sizes, with the header they all share
        sx, unit = 4.35, 1.75 / 64
        sizes = [("int", O["sizes"]["int"], VAL_C), ("float", O["sizes"]["float"], VAL_C),
                 ('str "Ada"', O["sizes"]["str"], VAL_C), ("list []", O["sizes"]["list"], OBJ_C),
                 ("dict {}", O["sizes"]["dict"], OBJ_C)]
        s_t = left_at(line_txt("bytes in memory (sys.getsizeof)", fs=17, color=MUTED), sx - 1.15, 2.35)
        bars, heads = [], []
        for k, (name, n, color) in enumerate(sizes):
            y = 1.7 - k * 0.5
            b = HBar(name, n, str(n), sx, y, unit, color, h=0.3, fs=18)
            hd = Rectangle(width=16 * unit, height=0.3).set_stroke(width=0).set_fill(GOLD, 1).move_to(
                [sx + 8 * unit, y, 0]).set_z_index(2)
            bars.append(b)
            heads.append(hd)
        c_bar = HBar("C long", 8, "8", sx, 1.7 - 5 * 0.5 - 0.15, unit, MUTED, h=0.3, fs=18)
        legend = VGroup(Rectangle(width=0.3, height=0.2).set_stroke(width=0).set_fill(GOLD, 1),
                        line_txt("the 16-byte header", fs=17, color=GOLD)).arrange(RIGHT, buff=0.15)
        legend.move_to([sx + legend.width / 2, -1.6, 0])

        # beat 0: an object's first two fields
        self.play(FadeIn(t1), FadeIn(t2), *[FadeIn(r) for r in rows], *[FadeIn(o) for o in offs], run_time=0.7)
        self.voice(vo[0])
        self.cue("is an object")
        self.play(LaggedStart(*[FadeIn(d, shift=DOWN * 0.05) for d in digits], lag_ratio=0.03), run_time=1.0)
        self.cue("reference count", ambient=self.amb(t1, amp=0.02))
        self.play(*[c.animate.set_fill(GOLD if j < 4 else MUTED, 0.3 if j < 4 else 0.15).set_stroke(
            GOLD if j < 4 else MUTED, 2) for j, c in enumerate(rows[0])], FadeIn(dec[0], shift=LEFT * 0.1), run_time=0.6)
        self.cue("pointer to its type", ambient=self.amb(dec[0], amp=0.03))
        self.play(rows[1].tint(range(8), OBJ_C), FadeIn(dec[1], shift=LEFT * 0.1), run_time=0.6)
        self.play(Create(head), FadeIn(head_t, shift=UP * 0.08), run_time=0.7)
        self.hold(ambient=self.amb(dec[0], dec[1], amp=0.03))

        # beat 1: why an int weighs 28 bytes
        self.voice(vo[1])
        self.cue("this integer")
        self.play(rows[2].tint(range(8), KERN_C, op=0.22), FadeIn(dec[2], shift=LEFT * 0.1),
                  rows[3].tint(range(4), VAL_C), FadeIn(dec[3], shift=LEFT * 0.1), run_time=0.7)
        self.cue(f"{SAID['int_bytes']} bytes")
        self.play(FadeIn(s_t), bars[0].grow(0.8))
        self.cue("C would use", ambient=self.amb(bars[0].value, amp=0.06))
        self.play(c_bar.grow(0.7))
        self.cue("the header comes first", ambient=self.amb(c_bar.value, amp=0.06))
        self.play(LaggedStart(*[b.grow(0.5) for b in bars[1:]], lag_ratio=0.12), run_time=0.8)
        self.play(LaggedStart(*[GrowFromEdge(h, LEFT) for h in heads], lag_ratio=0.1), FadeIn(legend), run_time=0.55)
        self.cue("the number itself", ambient=self.amb(head_t, amp=0.02))
        self.play(flash(dec[3], rt=1.0), flash(rows[3], rt=1.0, color=VAL_C), run_time=1.0)
        self.hold(ambient=self.amb(*heads, amp=0.04))

        # beat 2: names are bound to objects
        self.voice(vo[2])
        self.clear_stage(0.6)
        panel, lines = self.code(O["source"].rstrip("\n").split("\n"), "objects.py", target_h=2.2)
        term = Term("python3.14 objects.py", X0, panel.get_bottom()[1] - 0.25, 4.3, rows=2, fs=17)
        nx, ox, ow = -1.25, 1.3, 4.6
        names = {"a": NameTag("a", nx, 1.75), "b": NameTag("b", nx, 0.95), "c": NameTag("c", nx, -0.95)}
        la = ObjBox("list", O["a_addr"], ox, 2.15, ow, body_h=0.8)
        lc = ObjBox("list", O["c_addr"], ox, -0.55, ow, body_h=0.8)
        ca = Cells(4, ox + 0.3, la.mid_y, w=0.82, h=0.5, gap=0.1)
        cc = Cells(4, ox + 0.3, lc.mid_y, w=0.82, h=0.5, gap=0.1)
        va = [ca.text(i, v, fs=21) for i, v in enumerate((3, 4, 5, 6))]
        vc = [cc.text(i, v, fs=21) for i, v in enumerate((3, 4, 5, 6))]
        ra = Ref(names["a"].out, la.anchor + DOWN * 0.0)
        rb = Ref(names["b"].out, la.anchor + DOWN * 0.42)
        rc = Ref(names["c"].out, lc.anchor)
        self.play(FadeIn(panel), FadeIn(term), run_time=0.6)
        self.cue("a name, bound")
        self.play(self.at(panel, lines, 1), FadeIn(la), *[FadeIn(c) for c in ca[:3]], *[FadeIn(v) for v in va[:3]],
                  run_time=0.6)
        self.play(FadeIn(names["a"], shift=RIGHT * 0.1), ra.draw(0.6), la.show_count(1), run_time=0.7)
        self.cue("Bind a second name", ambient=self.amb(names["a"].box, amp=0.03))
        self.play(self.at(panel, lines, 2), FadeIn(names["b"], shift=RIGHT * 0.1), rb.draw(0.6), run_time=0.7)
        self.play(la.set_count(O["refs"]), run_time=0.5)
        self.cue("append through it")
        self.play(self.at(panel, lines, 3), rb.shine(rt=0.8), FadeIn(ca[3], shift=LEFT * 0.2),
                  FadeIn(va[3], shift=LEFT * 0.2), run_time=0.8)
        self.cue("the first name sees")
        o1 = term.line(0, O["printed"][0])
        self.play(self.at(panel, lines, 4), ra.shine(rt=0.8), FadeIn(o1, shift=RIGHT * 0.1), run_time=0.8)
        self.cue("only one list", ambient=self.amb(o1, amp=0.04))
        self.play(glow(la.box, OBJ_C, rt=1.0), flash(la.badge, rt=1.0), run_time=1.0)
        self.hold(ambient=self.amb(la.badge, amp=0.06))

        # beat 3: == and is; the small integers
        self.voice(vo[3])
        self.cue("Equals compares")
        self.play(self.at(panel, lines, 5), FadeIn(lc), *[FadeIn(c) for c in cc], *[FadeIn(v) for v in vc],
                  FadeIn(names["c"], shift=RIGHT * 0.1), rc.draw(0.6), run_time=0.8)
        eq = left_at(mono_line("a == c", fs=21, color=INK), ox, 0.38)
        eq_v = left_at(mono_line("True", fs=21, color=GOOD, weight="BOLD"), eq.get_right()[0] + 0.3, 0.38)
        same = left_at(mono_line("a is c", fs=21, color=INK), ox + 2.5, 0.38)
        same_v = left_at(mono_line("False", fs=21, color=BAD, weight="BOLD"), same.get_right()[0] + 0.3, 0.38)
        self.play(self.at(panel, lines, 6), FadeIn(eq), *[flash(m, rt=0.9, color=GOOD) for m in (ca, cc)], run_time=0.9)
        self.play(FadeIn(eq_v, shift=RIGHT * 0.1), run_time=0.3)
        self.cue("Is compares identity")
        self.play(FadeIn(same), flash(la.addr, rt=1.0), flash(lc.addr, rt=1.0), run_time=1.0)
        self.cue("still two objects", ambient=self.amb(la.addr, lc.addr, amp=0.12))
        o2 = term.line(1, O["printed"][1])
        self.play(FadeIn(same_v, shift=RIGHT * 0.1), FadeIn(o2, shift=RIGHT * 0.1), run_time=0.5)
        # the small integers: one copy each
        self.cue("one shared copy", ambient=self.amb(same_v, amp=0.05))
        self.clear_stage()
        lo, hi = O["small"]
        labels = [lo, lo + 1, "…", 0, 1, 2, "…", hi - 1, hi]
        strip = Cells(len(labels), -6.2, 1.3, w=0.92, h=0.7, gap=0.1, stroke=VAL_C)
        strip_v = [strip.text(i, v, fs=21, color=MUTED if v == "…" else INK) for i, v in enumerate(labels)]
        strip_t = left_at(line_txt(f"built into the interpreter, one copy each, never freed (immortal): {lo} to {hi}",
                                   fs=19, color=VAL_C), -6.2, 2.15)
        clamp_width(strip_t, 8.6, about_edge=LEFT)
        self.play(FadeIn(strip_t), LaggedStart(*[FadeIn(VGroup(c, v), shift=UP * 0.1) for c, v in
                                                 zip(strip, strip_v, strict=True)], lag_ratio=0.08), run_time=1.0)
        self.cue("from minus five")
        walker = RoundedRectangle(width=1.0, height=0.78, corner_radius=0.08).set_stroke(GOLD, 3).move_to(strip.pos(0))
        walker.set_z_index(4)
        self.play(FadeIn(walker), run_time=0.2)
        self.play(walker.animate.move_to(strip.pos(len(labels) - 1)), run_time=self.span("so comparing", floor=1.5),
                  rate_func=linear)
        self.play(FadeOut(walker), run_time=0.2)
        # 256: two names, one object
        x1, x2 = NameTag("x", 0.1, -0.1), NameTag("y", 0.1, -1.0)
        target = strip.pos(len(labels) - 1)
        r1 = Ref(None, None, path=[x1.out, [target[0] - 0.2, x1.out[1], 0], [target[0] - 0.2, target[1] - 0.35, 0]])
        r2 = Ref(None, None, path=[x2.out, [target[0] + 0.2, x2.out[1], 0], [target[0] + 0.2, target[1] - 0.35, 0]])
        e1 = left_at(mono_line('int("256") is int("256")', fs=21, color=INK), -6.2, -0.1)
        e1v = left_at(mono_line("True", fs=21, color=GOOD, weight="BOLD"), e1.get_right()[0] + 0.25, -0.1)
        self.cue("true for two fifty-six", ambient=self.amb(*strip_v, amp=0.03))
        self.play(FadeIn(x1), FadeIn(x2), r1.draw(0.7), r2.draw(0.7), FadeIn(e1), run_time=0.8)
        self.play(FadeIn(e1v, shift=RIGHT * 0.1), strip.tint([len(labels) - 1], GOLD), run_time=0.4)
        # 257: not in the table, so two objects
        i1 = val(hi + 1, VAL_C, fs=21, w=0.92, h=0.7).move_to([4.5, 1.3, 0])
        i2 = val(hi + 1, VAL_C, fs=21, w=0.92, h=0.7).move_to([6.0, 1.3, 0])
        u1, u2 = NameTag("u", 3.6, -0.1), NameTag("v", 5.1, -1.0)
        q1 = Ref(None, None, path=[u1.out, [4.5, u1.out[1], 0], [4.5, 0.95, 0]])
        q2 = Ref(None, None, path=[u2.out, [6.0, u2.out[1], 0], [6.0, 0.95, 0]])
        e2 = left_at(mono_line('int("257") is int("257")', fs=21, color=INK), -6.2, -1.0)
        e2v = left_at(mono_line("False", fs=21, color=BAD, weight="BOLD"), e2.get_right()[0] + 0.25, -1.0)
        made = line_txt("made when asked for", fs=17, color=MUTED).move_to([5.25, 2.15, 0])
        self.cue("false for a two fifty-seven")
        self.play(FadeIn(i1, scale=0.8), FadeIn(i2, scale=0.8), FadeIn(made), FadeIn(u1), FadeIn(u2), q1.draw(0.6),
                  q2.draw(0.6), FadeIn(e2), run_time=0.8)
        self.play(FadeIn(e2v, shift=RIGHT * 0.1), run_time=0.3)
        e3 = left_at(mono_line("x is None", fs=21, color=INK), -6.2, -1.9)
        e3v = left_at(line_txt("the right use of is", fs=19, color=GOOD, weight="BOLD"), e3.get_right()[0] + 0.3,
                      -1.9)
        self.cue("Keep is for None", ambient=self.amb(e2v, amp=0.08))
        self.play(FadeIn(e3, shift=RIGHT * 0.1), FadeIn(e3v, shift=RIGHT * 0.1), run_time=0.6)
        self.play(self.keep("Everything is an object: a count, a type, a value. Names only refer."))
        self.settle(ambient=self.amb(e1v, e2v, amp=0.06))
        self.wipe()


    # ====================================================================== #
    # 5 · Freeing memory
    # ====================================================================== #
    def scene_memory(self):
        vo, A = VO["memory"], M["alloc"]
        self.chapter("memory", "Freeing memory", VAL_C)

        # ---- beat 0: the count --------------------------------------------------- #
        panel, lines = self.code(M["source"].rstrip("\n").split("\n"), "free.py", w=3.6, target_h=1.5)
        names = {"a": NameTag("a", -1.7, 1.7), "b": NameTag("b", -1.7, 0.9)}
        lst = ObjBox("list", M["addr"], 0.6, 2.1, 3.9, body_h=0.8)
        cells = Cells(3, 0.9, lst.mid_y, w=0.82, h=0.5, gap=0.1)
        vals = [cells.text(i, v, fs=21) for i, v in enumerate((3, 4, 5))]
        body = VGroup(lst, cells, *vals)
        ra, rb = Ref(names["a"].out, lst.anchor), Ref(names["b"].out, lst.anchor + DOWN * 0.42)
        chart = StepChart([1, 2, 3, 4], -1.6, 3.9, -2.3, -0.9, vmax=2, title="references to the list, line by line")
        counts = M["counts"]
        self.play(FadeIn(panel), FadeIn(chart), run_time=0.7)
        self.voice(vo[0])
        self.cue("all these objects")
        self.play(self.at(panel, lines, 1), FadeIn(body), FadeIn(names["a"], shift=RIGHT * 0.1), ra.draw(0.6),
                  run_time=0.7)
        self.cue("the count itself", ambient=self.amb(lst.box, amp=0.03))
        self.play(lst.show_count(counts[0]), chart.step(0, counts[0], GOLD, 0.4), run_time=0.5)
        self.cue("adds one", ambient=self.amb(lst.badge, amp=0.06))
        self.play(self.at(panel, lines, 2), FadeIn(names["b"], shift=RIGHT * 0.1), rb.draw(0.6), run_time=0.6)
        self.play(lst.set_count(counts[1]), chart.step(1, counts[1], GOLD, 0.5))
        self.cue("takes one off", ambient=self.amb(lst.badge, amp=0.06))
        self.play(self.at(panel, lines, 3), ra.vanish(0.5), Dimmer(names["a"]).anim(1, 0.3, 0.5), run_time=0.5)
        self.play(lst.set_count(counts[2]), chart.step(2, counts[2], GOLD, 0.5))
        self.cue("reaches zero", ambient=self.amb(lst.badge, amp=0.06))
        self.play(self.at(panel, lines, 4), rb.vanish(0.5), Dimmer(names["b"]).anim(1, 0.3, 0.5), run_time=0.5)
        self.play(lst.set_count(0, color=BAD), chart.step(3, 0, BAD, 0.5))
        self.cue("is freed")
        self.play(FadeOut(body, scale=0.9), FadeOut(lst.badge), chart.end(), run_time=0.7)
        self.hold()

        # ---- beats 1, 2: a cycle, and the collector -------------------------------- #
        self.voice(vo[1])
        self.clear_stage()
        src = [ln for ln in M["cycle"]["source"].split("\n") if ln.startswith(("x", "y", "del", "gc."))]
        panel, lines = self.code(src, "cycle.py", w=3.6, target_h=2.5)
        nx, ox, ow = -1.9, 0.3, 3.3
        tags = {"x": NameTag("x", nx, 1.72), "y": NameTag("y", nx, -0.48)}
        na = ObjBox("Node", None, ox, 2.0, ow, body_h=0.66, color=VAL_C)
        nb = ObjBox("Node", None, ox, -0.2, ow, body_h=0.66, color=VAL_C)
        slots = []
        for n in (na, nb):
            lab = left_at(mono_line(".other", fs=19, color=INK), ox + 0.25, n.mid_y)
            d = Dot([ox + ow - 0.3, n.mid_y, 0], radius=0.07, color=REF_C).set_z_index(6)
            slots.append(VGroup(lab, d))
        lane1, lane2 = ox + ow + 0.55, ox + ow + 1.05
        to_b = Ref(None, None, path=[slots[0][1].get_center(), [lane1, na.mid_y, 0], [lane1, nb.anchor[1], 0],
                                     nb.anchor_right])
        to_a = Ref(None, None, path=[slots[1][1].get_center(), [lane2, nb.mid_y, 0], [lane2, na.anchor[1], 0],
                                     na.anchor_right])
        rx_, ry_ = Ref(tags["x"].out, na.anchor), Ref(tags["y"].out, nb.anchor)
        before, after = M["cycle"]["before"], M["cycle"]["after"]
        self.play(FadeIn(panel), run_time=0.4)
        self.play(self.at(panel, lines, 2), FadeIn(na), FadeIn(nb), FadeIn(slots[0]), FadeIn(slots[1]),
                  FadeIn(tags["x"]), FadeIn(tags["y"]), rx_.draw(0.5), ry_.draw(0.5), run_time=0.6)
        self.cue("a cycle")
        self.play(self.at(panel, lines, 3), to_b.draw(0.5), run_time=0.5)
        self.play(self.at(panel, lines, 4), to_a.draw(0.5), na.show_count(before[0]), nb.show_count(before[1]),
                  run_time=0.5)
        # the names go while the sentence gets to "at one": the counts land on the words
        self.cue("refer to each other", ambient=self.shines(to_a, to_b))
        self.play(self.at(panel, lines, 6), rx_.vanish(0.4), ry_.vanish(0.4), Dimmer(tags["x"]).anim(1, 0.3, 0.4),
                  Dimmer(tags["y"]).anim(1, 0.3, 0.4), run_time=0.4)
        self.play(na.set_count(after[0], color=KERN_C), nb.set_count(after[1], color=KERN_C), run_time=0.5)
        self.cue("no name can reach", ambient=self.shines(to_a, to_b))
        self.play(flash(tags["x"], rt=1.0, color=MUTED), flash(tags["y"], rt=1.0, color=MUTED), run_time=1.0)
        self.hold(ambient=self.amb(na.badge, nb.badge, amp=0.06))

        self.voice(vo[2])
        self.cue("garbage collector")
        scan = Line([ox - 0.5, 2.45, 0], [ox - 0.5, -1.45, 0]).set_stroke(GOLD, 4).set_z_index(9)
        self.play(self.at(panel, lines, 7), FadeIn(scan), run_time=0.4)
        self.cue("tracks the objects")
        self.play(scan.animate.shift(RIGHT * (ow + 1.9)), glow(na.box, GOLD, rt=1.6), glow(nb.box, GOLD, rt=1.6),
                  run_time=1.6, rate_func=linear)
        self.cue("only refer to one another")
        self.play(FadeOut(scan), to_a.shine(rt=0.9), to_b.shine(rt=0.9), run_time=0.9)
        cyc = VGroup(na, nb, *slots, to_a, to_b, na.badge, nb.badge)
        found = left_at(line_txt(f"gc.collect() found {M['cycle']['found']} objects, and freed them", fs=19,
                                 color=GOOD), ox - 0.2, 0.9)
        self.play(FadeOut(cyc, scale=0.92), FadeOut(tags["x"]), FadeOut(tags["y"]), run_time=0.6)
        self.play(FadeIn(found, shift=UP * 0.1), run_time=0.4)
        # generations: when each collection ran, while 100,000 lists were made
        gcd = M["gc"]
        x0, x1, y = -2.4, 6.2, -1.45
        ev = gcd["events"]
        tick_x = lambda n: x0 + (x1 - x0) * n / gcd["made"]  # noqa: E731
        base = Line([x0, y, 0], [x1, y, 0]).set_stroke(FAINT, 2)
        ends = VGroup(left_at(line_txt("0", fs=16, color=MUTED), x0 - 0.02, y - 0.28),
                      right_at(line_txt(f"{gcd['made']:,} lists made", fs=16, color=MUTED), x1, y - 0.28))
        young = VGroup(*[Line([tick_x(n), y, 0], [tick_x(n), y + 0.32, 0]).set_stroke(GOLD, 3) for g, n in ev if g == 0])
        older = VGroup(*[Line([tick_x(n), y, 0], [tick_x(n), y + 0.75, 0]).set_stroke(OBJ_C, 5) for g, n in ev if g >= 1])
        k_young = left_at(line_txt(f"{gcd['collections'][0]} collections of the young", fs=18, color=GOLD,
                                   weight="BOLD"), x0, y - 0.72)
        k_old = left_at(line_txt(f"{gcd['collections'][1]} of the older generation", fs=18, color=OBJ_C,
                                 weight="BOLD"), k_young.get_right()[0] + 0.5, y - 0.72)
        self.cue("Young objects")
        self.play(FadeIn(base), FadeIn(ends), LaggedStart(*[Create(t) for t in young], lag_ratio=0.06),
                  FadeIn(k_young), run_time=1.6)
        gens = left_at(line_txt(f"three generations: gc.get_threshold() is {tuple(gcd['thresholds'])}", fs=16,
                                color=MUTED), x0, y - 1.12)
        self.cue("more rarely")
        self.play(LaggedStart(*[Create(t) for t in older], lag_ratio=0.3), FadeIn(k_old), FadeIn(gens), run_time=1.0)
        self.hold(ambient=self.amb(k_old, amp=0.03))

        # ---- beat 3: the allocator --------------------------------------------------- #
        self.voice(vo[3])
        self.clear_stage()
        per_side = int(A["pools_per_arena"] ** 0.5)
        assert per_side**2 == A["pools_per_arena"]
        pools = Grid(per_side, per_side, X0 + 0.25, 1.62, cell=0.34, gap=0.07, stroke=OBJ_C, fill=PANEL, sw=1.5)
        arena = SurroundingRectangle(pools, buff=0.2, corner_radius=0.14).set_stroke(OBJ_C, 2.5).set_fill(OBJ_C, 0.06)
        pym_t = left_at(line_txt(f"pymalloc: CPython's allocator for objects of up to {A['small']} bytes", fs=19,
                                 color=INK, weight="BOLD"), X0, 2.35)
        arena_t = left_at(line_txt("an arena: 1 MiB from the system", fs=19, color=OBJ_C, weight="BOLD"), X0 + 0.05,
                          arena.get_bottom()[1] - 0.3)
        pools_t = left_at(line_txt(f"cut into {A['pools_per_arena']} pools of {A['pool'] // 1024} KiB", fs=18,
                                   color=MUTED), X0 + 0.05, arena.get_bottom()[1] - 0.66)
        nblocks = A["pool"] // A["block"]
        gx = -1.75
        blocks = Grid(16, nblocks // 16, gx, 1.1, cell=0.108, gap=0.024, stroke=VAL_C, fill=PANEL, sw=0.8)
        nhead = A["header"] // A["block"]
        assert nblocks == 1024 and nhead + A["blocks_per_pool"] == nblocks
        head = VGroup(*[blocks.mark(i, MUTED, op=0.8) for i in range(nhead)])
        blocks_t = left_at(line_txt(f"one pool: {A['blocks_per_pool']:,} blocks of {A['block']} bytes, after a "
                                    f"{A['header']}-byte header", fs=19, color=VAL_C, weight="BOLD"), gx, 1.55)
        clamp_width(blocks_t, 6.75 - gx, about_edge=LEFT)
        pick = 3 * per_side - 1  # the pool that is opened: the last of its row
        chosen = pools.mark(pick, VAL_C, op=0.9)
        zoom = VGroup(Line(pools.pos(pick) + UR * 0.18, [gx - 0.05, 1.1, 0]),
                      Line(pools.pos(pick) + DR * 0.18, [gx - 0.05, 1.1 - blocks.h, 0])).set_stroke(VAL_C, 1.5,
                                                                                                    opacity=0.6)
        # the block the bake watched: where it sits in its pool
        B = M["block_reuse"]
        where = ((B["addr"] & (A["pool"] - 1)) - A["header"]) // A["block"] + nhead
        assert nhead <= where < nblocks
        used = blocks.mark(where, GOLD, grow=1.5)
        hole = blocks.mark(where, BG, grow=1.5).set_stroke(BAD, 2)
        by = 1.1 - blocks.h - 0.5
        demo = [left_at(mono_line(t, fs=19, color=c), gx, by - k * 0.46) for k, (t, c) in enumerate((
            (f"x = object()     at {hx(B['addr'])}", INK), ("del x", INK),
            (f"y = object()     at {hx(B['addr'])}", GOLD)))]
        same = left_at(line_txt("the same block", fs=18, color=GOLD, weight="BOLD"), demo[2].get_right()[0] + 0.3,
                       by - 2 * 0.46)
        self.cue("own allocator")
        self.play(FadeIn(pym_t, shift=RIGHT * 0.1), run_time=0.6)
        self.cue("a megabyte", ambient=self.amb(pym_t, amp=0.02))
        self.play(FadeIn(arena, scale=0.95), FadeIn(arena_t, shift=UP * 0.1), run_time=0.8)
        self.cue("cuts it into pools")
        self.play(FadeIn(pools, lag_ratio=0.02), FadeIn(pools_t), run_time=1.0)
        self.cue("each pool into blocks")
        self.play(FadeIn(chosen, scale=1.6), Create(zoom), FadeIn(blocks_t, shift=UP * 0.1), run_time=0.7)
        self.play(FadeIn(blocks, lag_ratio=0.0), FadeIn(head), run_time=0.7)
        self.play(FadeIn(used, scale=3), FadeIn(demo[0], shift=RIGHT * 0.1), run_time=0.6)
        self.cue("A freed block", ambient=self.amb(used, amp=0.3))
        self.play(FadeOut(used, run_time=0.25), FadeIn(hole, run_time=0.4), FadeIn(demo[1], shift=RIGHT * 0.1,
                                                                                    run_time=0.4))
        self.cue("next object")
        again = blocks.mark(where, GOLD, grow=1.5)
        self.play(FadeOut(hole, run_time=0.25), FadeIn(again, scale=3, run_time=0.5),
                  FadeIn(demo[2], shift=RIGHT * 0.1, run_time=0.5))
        self.play(FadeIn(same, shift=RIGHT * 0.1), run_time=0.4)
        self.play(self.keep("Counting frees most objects at once. The collector frees cycles."))
        self.settle(ambient=self.amb(again, amp=0.3))
        self.wipe()


    # ====================================================================== #
    # 6 · The list
    # ====================================================================== #
    def scene_list(self):
        vo, T = VO["list"], LI["ns"]
        self.chapter("list", "A list is an array", OBJ_C)
        sx, sy, cw, gap, vfs = -3.4, 1.3, 0.84, 0.08, 24
        pitch = cw + gap

        def strip(n, y=sy):
            return Cells(n, sx, y, w=cw, h=0.66, gap=gap, stroke=OBJ_C)

        def at(i, y=sy):
            return np.array([sx + cw / 2 + i * pitch, y, 0])

        op_y = 2.35
        op = left_at(mono_line("prices = [3, 4, 5]", fs=22, color=INK), X0, op_y)

        def new_op(text):
            nonlocal op
            old, op = op, left_at(mono_line(text, fs=22, color=INK), X0, op_y)
            return swap(old, op, 0.5)

        obj = ObjBox("list", None, X0, 1.9, 2.5, body_h=1.1)
        f_len = left_at(line_txt("length", fs=19, color=MUTED), X0 + 0.2, 1.9 - HEAD_H - 0.3)
        f_room = left_at(line_txt("room", fs=19, color=MUTED), X0 + 0.2, 1.9 - HEAD_H - 0.78)
        nums = {}

        def num(key, v):
            y = f_len.get_y() if key == "len" else f_room.get_y()
            return right_at(mono_line(str(v), fs=21, color=INK, weight="BOLD"), X0 + 1.55, y)

        def set_num(key, v):
            old, nums[key] = nums[key], num(key, v)
            return swap(old, nums[key], 0.4, shift=UP * 0.08)

        nums["len"], nums["room"] = num("len", 3), num("room", 4)
        items_dot = Dot([X0 + 2.2, 1.9 - HEAD_H - 0.54, 0], radius=0.07, color=REF_C).set_z_index(6)
        cells = strip(4)
        ref = Ref(items_dot.get_center(), [sx - 0.02, sy, 0])
        vals = [mono_line(str(v), fs=vfs, color=INK).move_to(at(i)).set_z_index(2) for i, v in enumerate((3, 4, 5))]

        # beat 0: an array of references, with spare room
        self.play(FadeIn(op), run_time=0.5)
        self.voice(vo[0])
        self.cue("array of references")
        self.play(FadeIn(obj), FadeIn(f_len), FadeIn(f_room), FadeIn(nums["len"]), FadeIn(nums["room"]),
                  FadeIn(items_dot), run_time=0.5)
        self.play(ref.draw(0.6), FadeIn(cells, shift=RIGHT * 0.15), *[FadeIn(v) for v in vals], run_time=0.7)
        self.cue("spare room")
        self.play(glow(cells[3], GOLD, rt=1.0), flash(nums["room"], rt=1.0), run_time=1.0)
        self.cue("Reading item")
        self.play(new_op("prices[2]"))
        hop = Ref(None, None, color=GOLD, path=[[at(2)[0], sy + 1.05, 0], [at(2)[0], sy + 0.38, 0]])
        formula = left_at(mono_line("address = items + 2 × 8 bytes", fs=20, color=GOLD), at(2)[0] + 0.3, sy + 0.88)
        self.cue("single step")
        self.play(hop.draw(0.5), cells.tint([2], GOLD), run_time=0.6)
        self.cue("computed")
        self.play(FadeIn(formula, shift=RIGHT * 0.1), run_time=0.5)
        self.hold(ambient=self.amb(vals[2], amp=0.12))

        # beat 1: append, and the move to a bigger block
        self.voice(vo[1])
        self.play(FadeOut(hop), FadeOut(formula), cells[2].animate.set_fill(PANEL, 1).set_stroke(OBJ_C, 1.5),
                  run_time=0.4)
        self.cue("Append fills")
        self.play(new_op("prices.append(x)"))

        def append(v, rt=0.5):
            i = len(vals)
            m = mono_line(str(v), fs=vfs, color=INK).move_to(at(i)).set_z_index(2)
            vals.append(m)
            self.play(FadeIn(m, shift=DOWN * 0.35), set_num("len", i + 1), run_time=rt)

        append(6)
        self.cue("room runs out")
        self.play(flash(cells, rt=0.9, color=BAD), run_time=0.9)
        self.cue("a bigger block")
        caps = dict(LI["caps"])  # the room, from the length at which it grew
        assert caps[1] == 4 and caps[5] == 8 and caps[9] == 16
        low = sy - 1.05
        bigger = strip(caps[5], low)
        self.play(FadeIn(bigger, shift=UP * 0.15), run_time=0.5)
        self.play(LaggedStart(*[v.animate.move_to(at(i, low)) for i, v in enumerate(vals)], lag_ratio=0.12),
                  run_time=0.9)
        self.play(FadeOut(cells), FadeOut(ref), set_num("room", caps[5]), run_time=0.4)
        cells = bigger
        self.play(cells.animate.shift(UP * 1.05), *[v.animate.shift(UP * 1.05) for v in vals], run_time=0.5)
        ref = Ref(items_dot.get_center(), [sx - 0.02, sy, 0])
        self.play(ref.draw(0.4), run_time=0.4)
        append(7, 0.35)
        self.cue("free again")
        for v in (8, 9):
            append(v, 0.35)
        assert len(vals) < caps[5], "one free slot is left for the insert of the last beat"
        # the staircase: the room, as the list grows to 64
        cx0, cx1, cy0, cy1 = -5.9, -1.3, -2.4, -0.4
        top_len, top_room = 64, max(r for n, r in LI["caps"] if n <= 64)
        X = lambda n: cx0 + (cx1 - cx0) * n / top_len  # noqa: E731
        Y = lambda r: cy0 + (cy1 - cy0) * r / top_room  # noqa: E731
        axes = VGroup(Line([cx0, cy0, 0], [cx1 + 0.1, cy0, 0]), Line([cx0, cy0, 0], [cx0, cy1 + 0.1, 0])).set_stroke(
            FAINT, 2)
        ax_l = VGroup(left_at(line_txt("room", fs=17, color=OBJ_C), cx0 + 0.12, cy1 + 0.08),
                      left_at(line_txt("length", fs=17, color=MUTED), cx1 + 0.3, cy0 - 0.27),
                      line_txt(str(top_len), fs=16, color=MUTED).move_to([X(top_len), cy0 - 0.27, 0]),
                      right_at(line_txt(str(top_room), fs=16, color=MUTED), cx0 - 0.12, Y(top_room)))
        pts, room_now = [[X(0), Y(0), 0]], 0
        for n, r in LI["caps"]:
            if n > top_len:
                break
            pts += [[X(n), Y(room_now), 0], [X(n), Y(r), 0]]
            room_now = r
        pts.append([X(top_len), Y(room_now), 0])
        stairs = VMobject().set_points_as_corners(pts).set_stroke(OBJ_C, 4)
        diag = DashedLine([X(0), Y(0), 0], [X(top_len), Y(top_len), 0], dash_length=0.08).set_stroke(MUTED, 2)
        diag_t = left_at(line_txt("length", fs=16, color=MUTED), X(40) + 0.15, Y(40) - 0.22)
        resizes = sum(1 for n, _ in LI["caps"] if n <= top_len)
        m_t = left_at(line_txt(f"{resizes} resizes in {top_len} appends", fs=18, color=OBJ_C), cx0 + 0.9, cy1 + 0.08)
        self.cue("A million appends")
        self.play(FadeIn(axes), FadeIn(ax_l), run_time=0.4)
        self.play(Create(stairs, rate_func=linear), Create(diag, rate_func=linear), run_time=self.span("only", floor=1.2))
        big = left_at(line_txt(f"1,000,000 appends: {LI['million_resizes']} resizes", fs=24, color=GOLD,
                               weight="BOLD"), 0.6, -1.25)
        big_s = left_at(line_txt(f"{LI['million_moved']} of them moved the array", fs=17, color=MUTED), 0.6, -1.7)
        self.play(FadeIn(m_t), FadeIn(diag_t), FadeIn(big, shift=UP * 0.1), FadeIn(big_s), run_time=0.4)
        amort = left_at(line_txt("append: amortised O(1)", fs=20, color=GOOD, weight="BOLD"), 0.6, -2.2)
        self.cue("constant time", ambient=self.amb(big, amp=0.03))
        self.play(FadeIn(amort, shift=UP * 0.1), flash(big, rt=1.0), run_time=1.0)
        self.hold(ambient=self.amb(amort, amp=0.04))

        # beat 2: what is not cheap
        self.voice(vo[2])
        self.cue("inserting at the front")
        self.play(new_op("prices.insert(0, x)"), FadeOut(big), FadeOut(big_s), FadeOut(amort), run_time=0.5)
        front = mono_line("2", fs=vfs, color=KERN_C, weight="BOLD").move_to(at(0)).set_z_index(2)
        self.play(LaggedStart(*[v.animate.shift(RIGHT * pitch) for v in reversed(vals)], lag_ratio=0.18),
                  run_time=1.3)
        self.play(FadeIn(front, shift=DOWN * 0.35), set_num("len", len(vals) + 1), run_time=0.4)
        vals.insert(0, front)
        self.cue("in checks them")
        self.play(new_op("x in prices"), run_time=0.5)
        look = RoundedRectangle(width=cw + 0.08, height=0.74, corner_radius=0.08).set_stroke(GOLD, 3).move_to(at(0))
        look.set_z_index(4)
        self.play(FadeIn(look), run_time=0.2)
        self.play(look.animate.move_to(at(len(vals) - 1)), run_time=1.3, rate_func=linear)
        self.play(FadeOut(look), run_time=0.2)
        # measured, on a million items (a log scale: each step to the right is ten times longer)
        lx, bx0, dec = 2.3, 2.45, 0.36
        W = lambda t: dec * np.log10(max(t, 1.0))  # noqa: E731
        rows = [("prices[i]", T["index"], GOOD, "O(1)"), ("append(x)", T["append"], GOOD, "O(1), amortised"),
                ("insert(0, x)", T["insert_front"], BAD, "O(n)"), ("x in prices", T["search"], BAD, "O(n)"),
                ("x in a_set", T["set_search"], GOOD, "O(1): a hash table")]
        bars = []
        for k, (name, t, color, order) in enumerate(rows):
            y = -0.85 - k * 0.42
            lab = right_at(mono_line(name, fs=18, color=INK), lx, y)
            w = max(0.06, W(t))
            bar = Rectangle(width=w, height=0.28).set_stroke(width=0).set_fill(color, 0.9).move_to([bx0 + w / 2, y, 0])
            v = left_at(mono_line(ns(t), fs=18, color=color, weight="BOLD"), bx0 + w + 0.14, y)
            o = left_at(line_txt(order, fs=16, color=MUTED), v.get_right()[0] + 0.22, y)
            assert o.get_right()[0] < 6.75, order
            bars.append((lab, bar, VGroup(v, o)))
        scale = VGroup()
        for d, name in ((0, "1 ns"), (3, "1 µs"), (6, "1 ms")):
            x = bx0 + dec * d
            scale.add(Line([x, -0.62, 0], [x, -2.75, 0]).set_stroke(FAINT, 1.5))
            scale.add(line_txt(name, fs=16, color=MUTED).move_to([x, -0.44, 0]))
        bars_t = left_at(line_txt(f"measured on {LI['n']:,} items, on a log scale", fs=17, color=MUTED), 0.6, -0.02)

        def show(k, rt=0.6):
            lab, bar, v = bars[k]
            return AnimationGroup(FadeIn(lab, run_time=rt * 0.4), GrowFromEdge(bar, LEFT, run_time=rt),
                                  Succession(Wait(rt * 0.7), FadeIn(v, run_time=rt * 0.3)))

        self.cue("On a million items")
        self.play(FadeIn(scale), FadeIn(bars_t), show(0), show(1))
        self.cue("a quarter of a millisecond")
        self.play(show(2, 0.8))
        self.cue(f"{SAID['search_ms']} milliseconds", ambient=self.amb(bars[2][2], amp=0.05))
        self.play(show(3, 0.8))
        self.cue("A set", ambient=self.amb(bars[3][2], amp=0.05))
        self.play(show(4, 0.6))
        self.play(self.keep("A list is an array: index and append are cheap, insert and search are not."))
        look.move_to(at(0))

        def searching(rt):
            return [Succession(FadeIn(look, run_time=0.2),
                               look.animate(run_time=max(0.4, rt - 0.4), rate_func=linear).move_to(at(len(vals) - 1)),
                               FadeOut(look, run_time=0.2))]

        self.settle(ambient=searching)
        self.wipe()


    # ====================================================================== #
    # 7 · The dict
    # ====================================================================== #
    def scene_dict(self):
        vo, steps = VO["dict"], D["steps"]
        self.chapter("dict", "A dict is a hash table", VAL_C)
        op_y = 2.32
        op = left_at(mono_line("stock = {}", fs=22, color=INK), X0, op_y)

        def new_op(text, color=INK):
            nonlocal op
            old, op = op, left_at(mono_line(text, fs=22, color=color), X0, op_y)
            return swap(old, op, 0.5)

        # the index table: one row of slots, each empty or holding an entry's number
        ix0, iy, iw, igap = -5.2, 1.52, 0.66, 0.08
        index_t = left_at(line_txt("index", fs=19, color=KERN_C, weight="BOLD"), X0, iy)

        def table(n):
            cells = Cells(n, ix0, iy, w=iw, h=0.52, gap=igap, stroke=KERN_C)
            nums = VGroup(*[mono_line(str(i), fs=16, color=MUTED).move_to(cells.pos(i) + DOWN * 0.44) for i in range(n)])
            return cells, nums

        cells, nums = table(8)
        held = {}  # slot -> the number drawn in it

        def put(slot, entry, n_cells=None):
            m = mono_line(str(entry), fs=21, color=INK, weight="BOLD").move_to((n_cells or cells).pos(slot)).set_z_index(2)
            held[slot] = m
            return m

        # the entries: key and value, in the order they came
        ex, ey0, ep = -1.2, 0.2, 0.52
        entries_t = left_at(line_txt("entries, in insertion order", fs=18, color=VAL_C, weight="BOLD"), ex, 0.66)
        rows = []

        def entry(k):
            st = steps[k]
            y = ey0 - k * ep
            n = right_at(mono_line(str(k), fs=18, color=MUTED), ex + 0.32, y)
            kb = rbox(2.2, 0.42, VAL_C, fill=0.1, sw=1.8, r=0.08).move_to([ex + 0.5 + 1.1, y, 0])
            kt = left_at(mono_line(f'"{st["key"]}"', fs=19, color=INK), ex + 0.66, y)
            vb = rbox(1.0, 0.42, CODE_C, fill=0.1, sw=1.8, r=0.08).move_to([ex + 2.8 + 0.5, y, 0])
            vt = mono_line(str(st["value"]), fs=19, color=INK).move_to(vb)
            g = VGroup(n, kb, kt, vb, vt)
            g.key, g.value, g.y = kb, vb, y
            return g

        # the hash of the key in hand
        hx0, hy = X0, 0.3

        def hash_lines(k, bits=3):
            st = steps[k]
            h, last = st["hash"], int(st["hash"][-1], 16)
            slot = int(h, 16) & ((1 << bits) - 1)
            l1 = left_at(mono_line(f'hash("{st["key"]}")', fs=19, color=MUTED), hx0, hy)
            a = left_at(mono_line(h[:-1], fs=21, color=INK), hx0, hy - 0.5)
            b = left_at(mono_line(h[-1], fs=21, color=GOLD, weight="BOLD"), a.get_right()[0] + 0.02, hy - 0.5)
            binary = f"{last:04b}"
            adv = ADV * 19
            c = left_at(mono_line("last digit:", fs=19, color=MUTED), hx0, hy - 1.0)
            bx = hx0 + 12 * adv  # the four bits start one space after the colon
            d = VGroup()
            if bits < 4:
                d.add(left_at(mono_line(binary[:4 - bits], fs=19, color=MUTED), bx, hy - 1.0))
            d.add(left_at(mono_line(binary[4 - bits:], fs=19, color=GOLD, weight="BOLD"), bx + (4 - bits) * adv,
                          hy - 1.0))
            e = left_at(mono_line(f"slot {slot}", fs=21, color=GOLD, weight="BOLD"), hx0, hy - 1.5)
            g = VGroup(l1, a, b, c, d, e)
            g.slot = slot
            return g

        lane, trunk = 0.9, -1.75

        def link(slot, k, color=GOLD, n_cells=None):
            """From a slot of the index down to entry ``k``: the slot holds its number."""
            p = (n_cells or cells).pos(slot)
            y = ey0 - k * ep
            return Ref(None, None, color=color, sw=3, tip_len=0.15,
                       path=[[p[0], iy - 0.6, 0], [p[0], lane, 0], [trunk, lane, 0], [trunk, y, 0], [ex + 0.02, y, 0]])

        def store(k, rt=0.5, hold_link=False):
            """Entry ``k`` is stored: its hash, its slot (after ``walk``), its row."""
            st = steps[k]
            new = hash_lines(k)
            row = entry(k)
            rows.append(row)
            self.play(new_op(f'stock["{st["key"]}"] = {st["value"]}'), swap(self.hash, new, rt) if self.hash else
                      FadeIn(new), run_time=rt)
            self.hash = new
            slot = st["walk"][-1]
            ln = link(slot, k)
            self.play(glow(cells[slot], GOLD, rt=rt * 1.6), FadeIn(put(slot, k), scale=1.5), ln.draw(rt),
                      FadeIn(row, shift=RIGHT * 0.1), run_time=rt * 1.6)
            if not hold_link:
                self.play(FadeOut(ln), run_time=0.25)
            return ln

        self.hash = None

        # beat 0: dicts are everywhere
        uses = [mono_line(t, fs=26, color=INK) for t in ("globals()", "obj.__dict__", "f(**kwargs)")]
        VGroup(*uses).arrange(DOWN, buff=0.55, aligned_edge=LEFT).move_to([-1.2, 0.2, 0])
        is_dict = [left_at(line_txt("is a dict", fs=24, color=VAL_C, weight="BOLD"), 1.7, u.get_y()) for u in uses]
        self.play(FadeIn(op), run_time=0.4)
        self.voice(vo[0])
        faint = [Dimmer(u) for u in uses]
        for d in faint:
            d.set(0.3)
        self.cue("the structure")
        self.play(LaggedStart(*[FadeIn(u, shift=RIGHT * 0.15) for u in uses], lag_ratio=0.25), run_time=1.2)
        for k, phrase in enumerate(("a module's globals", "an object's dunder dict", "keyword arguments")):
            self.cue(phrase, ambient=self.amb(*is_dict[:k], amp=0.05) if k else None)
            self.play(faint[k].anim(0.3, 1.0, 0.5), FadeIn(is_dict[k], shift=LEFT * 0.15), run_time=0.6)
        self.hold(ambient=self.amb(*is_dict, amp=0.04))

        # beat 1: hash, slot, entry (the empty table arrives between the two lines)
        self.play(FadeOut(VGroup(*uses, *is_dict)), run_time=0.35)
        self.play(FadeIn(index_t), FadeIn(cells), FadeIn(nums), FadeIn(entries_t), run_time=0.5)
        self.voice(vo[1])
        st = steps[0]
        self.hash = hash_lines(0)
        row0 = entry(0)
        rows.append(row0)
        self.cue("store a key")
        self.play(new_op(f'stock["{st["key"]}"] = {st["value"]}'), run_time=0.5)
        self.cue("hashes it")
        self.play(FadeIn(self.hash[0]), FadeIn(self.hash[1], shift=RIGHT * 0.1), FadeIn(self.hash[2], shift=RIGHT * 0.1),
                  run_time=0.7)
        self.cue("low bits")
        self.play(FadeIn(self.hash[3]), FadeIn(self.hash[4]), flash(self.hash[2], rt=0.9), run_time=0.9)
        self.cue("choose a slot")
        slot = st["walk"][-1]
        self.play(FadeIn(self.hash[5], shift=UP * 0.08), glow(cells[slot], GOLD, rt=1.0), run_time=1.0)
        self.cue("points to an entry")
        ln = link(slot, 0)
        self.play(FadeIn(put(slot, 0), scale=1.5), ln.draw(0.7), run_time=0.7)
        self.cue("the key and its value")
        self.play(FadeIn(row0, shift=RIGHT * 0.1), run_time=0.5)
        self.play(FadeOut(ln), run_time=0.3)
        self.cue("insertion order")
        store(1, 0.45)
        store(2, 0.45)
        self.hold()

        # beat 2: a collision
        self.voice(vo[2])
        st = steps[3]
        assert len(st["walk"]) == 2
        first, second = st["walk"]
        new = hash_lines(3)
        self.cue("two keys")
        self.play(new_op(f'stock["{st["key"]}"] = {st["value"]}'), swap(self.hash, new, 0.5), run_time=0.5)
        self.hash = new
        self.cue("the same slot")
        taken = cells[first].copy().set_fill(BAD, 0.35).set_stroke(BAD, 3).set_z_index(1.5)
        self.play(FadeIn(taken), run_time=0.5)
        self.cue("tries another slot", ambient=self.amb(taken, amp=0.08))
        a, b = cells.pos(first), cells.pos(second)
        probe = Ref(None, None, color=GOLD, sw=3, tip_len=0.15,
                    path=[[a[0], iy + 0.28, 0], [a[0], iy + 0.52, 0], [b[0], iy + 0.52, 0], [b[0], iy + 0.28, 0]])
        named = left_at(line_txt("open addressing: a taken slot sends the key to another", fs=17, color=MUTED),
                        cells.x1 + 0.35, iy)
        self.play(probe.draw(0.9), FadeIn(named), run_time=0.9)
        self.cue("a free one")
        row3 = entry(3)
        rows.append(row3)
        ln = link(second, 3)
        self.play(glow(cells[second], GOLD, rt=0.9), FadeIn(put(second, 3), scale=1.5), ln.draw(0.6),
                  FadeIn(row3, shift=RIGHT * 0.1), run_time=0.9)
        self.play(FadeOut(ln), FadeOut(taken), FadeOut(probe), FadeOut(named), run_time=0.4)
        store(4, 0.45)
        self.hold()

        # beat 3: a lookup walks the same way
        self.voice(vo[3])
        walk = D["lookup5"]["fig"]
        new = hash_lines(3)
        self.cue("A lookup")
        self.play(new_op('stock["fig"]'), swap(self.hash, new, 0.5), run_time=0.5)
        self.hash = new
        self.cue("slot,")
        l1 = link(walk[0], 0)
        self.play(glow(cells[walk[0]], GOLD, rt=0.8), l1.draw(0.6), run_time=0.8)
        self.cue("compare the key")
        no = rows[0].key.copy().set_fill(opacity=0).set_stroke(BAD, 3).set_z_index(3)
        differs = left_at(mono_line('"apple" != "fig"', fs=18, color=BAD, weight="BOLD"),
                          rows[0].value.get_right()[0] + 0.25, rows[0].y)
        self.play(FadeIn(no), FadeIn(differs, shift=RIGHT * 0.1), run_time=0.3)
        self.play(FadeOut(no), FadeOut(differs), FadeOut(l1), probe.draw(0.35), run_time=0.35)
        l2 = link(walk[1], 3)
        yes = rows[3].key.copy().set_fill(opacity=0).set_stroke(GOOD, 3).set_z_index(3)
        self.play(glow(cells[walk[1]], GOLD, rt=0.4), l2.draw(0.4), Succession(Wait(0.25), FadeIn(yes, run_time=0.15)))
        self.cue("read the value")
        got = rows[3].value.copy().set_fill(opacity=0).set_stroke(GOLD, 3).set_z_index(3)
        res = left_at(mono_line("6", fs=22, color=GOLD, weight="BOLD"), op.get_right()[0] + 0.5, op_y)
        arrow = left_at(mono_line("→", fs=22, color=MUTED), op.get_right()[0] + 0.15, op_y)
        self.play(FadeIn(got), FadeIn(arrow), FadeIn(res, shift=RIGHT * 0.1), run_time=0.5)
        # measured on keys picked at random: how many slots a lookup tries, how long it takes
        tx, cost = 3.5, D["cost"]
        cols = (tx, tx + 1.52, tx + 2.24)
        head = [left_at(line_txt(t, fs=16, color=MUTED), x, 0.2) for t, x in zip(("keys", "slots", "time"), cols)]

        def cost_row(c, y, color):
            row = [left_at(mono_line(t, fs=18, color=color, weight="BOLD"), x, y) for t, x in
                   zip((f"{c['keys']:,}", f"{c['slots']:.1f}", ns(c["ns"])), cols)]
            assert row[0].get_right()[0] < cols[1] - 0.1 and row[2].get_right()[0] < 6.75
            return row

        r1, r2 = cost_row(cost["small"], -0.28, GOOD), cost_row(cost["big"], -0.78, GOOD)
        why = left_at(line_txt("same steps, colder memory", fs=17, color=KERN_C), tx, -1.25)
        picked = left_at(line_txt("one lookup, keys picked at random", fs=16, color=MUTED), tx, 0.6)
        clamp_width(picked, 6.75 - tx, about_edge=LEFT)
        self.cue("Five keys")
        self.play(*[FadeIn(m) for m in head], FadeIn(picked), *[FadeIn(m, shift=UP * 0.08) for m in r1], run_time=0.5)
        self.cue("five million")
        self.play(*[FadeIn(m, shift=UP * 0.08) for m in r2], run_time=0.5)
        self.cue("constant time", ambient=self.amb(r1[1], r2[1], amp=0.1))
        self.play(flash(r1[1], rt=1.0), flash(r2[1], rt=1.0), run_time=1.0)
        self.cue("still slower")
        self.play(flash(r2[2], rt=1.0, color=KERN_C), FadeIn(why, shift=UP * 0.08), run_time=1.0)
        self.hold(ambient=self.amb(why, amp=0.03))

        # beat 4: two rules
        self.voice(vo[4])
        self.play(FadeOut(VGroup(l2, yes, got, probe, res, arrow, *head, *r1, *r2, why, picked)), run_time=0.4)
        five = steps[4]["table"]
        full = left_at(line_txt(f"{five['entries']} of {five['slots']} slots used: the limit", fs=20, color=KERN_C,
                                weight="BOLD"), tx, 0.2)
        clamp_width(full, 6.7 - tx, about_edge=LEFT)
        self.cue("two thirds full")
        self.play(FadeIn(full, shift=UP * 0.08), *[glow(cells[i], KERN_C, rt=1.0) for i in held], run_time=1.0)
        # the sixth key: the table is rebuilt at twice the size
        six = steps[5]
        self.cue("rebuilt")
        new = hash_lines(5, bits=4)
        self.play(new_op(f'stock["{six["key"]}"] = {six["value"]}'), swap(self.hash, new, 0.5), run_time=0.5)
        self.hash = new
        big_cells, big_nums = table(six["table"]["slots"])
        old_held = list(held.values())
        held.clear()
        marks = [put(slot, e, big_cells) for slot, e in enumerate(six["table"]["index"]) if e >= 0]
        row5 = entry(5)
        self.play(FadeOut(VGroup(cells, nums, *old_held)), run_time=0.3)
        self.play(FadeIn(big_cells, lag_ratio=0.05), FadeIn(big_nums), run_time=0.6)
        cells = big_cells
        self.play(LaggedStart(*[FadeIn(m, scale=1.5) for m in marks], lag_ratio=0.15), FadeIn(row5, shift=RIGHT * 0.1),
                  run_time=0.9)
        twice = left_at(line_txt(f"rebuilt: {six['table']['slots']} slots", fs=20, color=GOLD, weight="BOLD"), tx, -0.3)
        self.play(FadeIn(twice, shift=UP * 0.08), run_time=0.4)
        self.cue("must never change", ambient=self.amb(twice, amp=0.03))
        self.play(flash(VGroup(self.hash[1], self.hash[2]), rt=1.1), run_time=1.1)
        ok = [mono_line(t, fs=21, color=INK) for t in ('"fig"', "42", "(1, 2)")]
        VGroup(*ok).arrange(RIGHT, buff=0.5).move_to([tx + 1.45, -1.45, 0])
        ticks = [make_tick(GOOD, sw=5, scale=0.55).next_to(m, DOWN, buff=0.14) for m in ok]
        self.cue("hashable")
        self.play(LaggedStart(*[AnimationGroup(FadeIn(m), FadeIn(t, scale=1.4)) for m, t in zip(ok, ticks, strict=True)],
                              lag_ratio=0.35), run_time=1.6)
        self.cue("unlike lists")
        self.play(new_op('stock[["apple"]] = 1'), run_time=0.5)
        err = left_at(mono_line(D["err"], fs=17, color=BAD), op.get_right()[0] + 0.3, op_y)
        clamp_width(err, 6.7 - err.get_left()[0], about_edge=LEFT)
        assert err.get_right()[0] <= 6.71
        self.play(FadeIn(err, shift=RIGHT * 0.1), run_time=0.5)
        same = left_at(line_txt("a set is a hash table too: keys only, no order kept", fs=17, color=MUTED), X0, -2.35)
        assert same.get_right()[0] < ex - 0.2, "the note stays in the left column"
        self.play(FadeIn(same), run_time=0.4)
        self.play(self.keep("A dict: hash, slot, entry. Constant time on average; hashable keys."))
        self.settle(ambient=self.amb(err, amp=0.02))
        self.wipe()


    # ====================================================================== #
    # 8 · The GIL
    # ====================================================================== #
    def scene_gil(self):
        vo, cpu, ft = VO["gil"], G["cpu"], G["free_threaded"]
        self.chapter("gil", "The global interpreter lock", KERN_C)

        # ---- beat 0: what could go wrong (drawn: this is what the lock prevents) ------- #
        obj = ObjBox("list", None, -1.9, 1.45, 3.8, body_h=0.9, fs=21)
        cells = Cells(3, -1.55, obj.mid_y, w=0.9, h=0.56, gap=0.1)
        vals = [cells.text(i, v, fs=23) for i, v in enumerate((3, 4, 5))]
        ta = Tile("thread A", None, -5.05, 0.72, w=2.6, h=0.9, fs=22)
        tb = Tile("thread B", None, 5.05, 0.72, w=2.6, h=0.9, fs=22)
        drawn = line_txt("drawn, not measured: this is what the lock prevents", fs=18, color=MUTED).move_to(
            [0, -2.45, 0])

        def step(tile, text, k, color=INK):
            return mono_line(text, fs=21, color=color).move_to([tile.box.get_x(), -0.2 - k * 0.55, 0])

        a1, a2 = step(ta, "reads 2", 0), step(ta, "writes 2 + 1 = 3", 1)
        b1, b2 = step(tb, "reads 2", 0), step(tb, "writes 2 + 1 = 3", 1)
        ra = Ref(ta.box.get_right(), obj.anchor + DOWN * 0.4, color=PROC_C)
        rb = Ref(tb.box.get_left(), obj.anchor_right + DOWN * 0.4, color=PROC_C)
        self.play(FadeIn(obj), FadeIn(cells), *[FadeIn(v) for v in vals], obj.show_count(2), run_time=0.7)
        self.voice(vo[0])
        self.cue("Threads share")
        self.play(FadeIn(ta, shift=RIGHT * 0.2), FadeIn(tb, shift=LEFT * 0.2), ra.draw(0.7), rb.draw(0.7), run_time=0.8)
        self.cue("the same reference counts")
        self.play(flash(obj.badge, rt=1.1), run_time=1.1)
        self.cue("two threads changed")
        self.play(FadeIn(a1, shift=DOWN * 0.08), FadeIn(b1, shift=DOWN * 0.08), ra.shine(rt=0.8), rb.shine(rt=0.8),
                  FadeIn(drawn), run_time=0.8)
        self.cue("at the same instant")
        self.play(FadeIn(a2, shift=DOWN * 0.08), FadeIn(b2, shift=DOWN * 0.08), run_time=0.6)
        self.play(obj.set_count(3, color=BAD))
        lost = line_txt("two new references, one counted", fs=22, color=BAD, weight="BOLD").move_to([0, -1.6, 0])
        self.cue("an update could be lost")
        self.play(FadeIn(lost, shift=UP * 0.1), run_time=0.5)
        self.cue("memory corrupted", ambient=self.amb(lost, amp=0.03))
        self.play(glow(obj.box, BAD, rt=1.2), run_time=1.2)
        self.hold(ambient=self.amb(obj.badge, amp=0.08))

        # ---- beat 1: the lock, and a real trace ------------------------------------------ #
        self.voice(vo[1])
        self.clear_stage()
        trace = G["trace"]
        t_end = max(b for runs in trace for _, b in runs)
        t_max = 25 * int(np.ceil(t_end / 25))
        lx0, lx1 = -5.25, 6.35
        x_of = lambda t: lx0 + (lx1 - lx0) * t / t_max  # noqa: E731
        lane_y = [1.72 - k * 0.56 for k in range(4)]
        tracks = VGroup(*[RoundedRectangle(width=lx1 - lx0 + 0.1, height=0.44, corner_radius=0.08).set_stroke(
            FAINT, 1.5).set_fill(PANEL, 1).move_to([(lx0 + lx1) / 2, y, 0]) for y in lane_y]).set_z_index(-1)
        labels = VGroup(*[right_at(line_txt(f"thread {k + 1}", fs=18, color=PROC_C), lx0 - 0.2, y) for k, y in
                          enumerate(lane_y)])
        ax = axis(lx0, lx1, lane_y[-1] - 0.34, range(0, t_max + 1, 25), lambda t: f"{t}", x_of, unit="")
        ax_u = right_at(line_txt("milliseconds", fs=16, color=MUTED), lx0 - 0.2, lane_y[-1] - 0.61)
        clock = ValueTracker(0.0)
        runs = [(lane_y[k], a, b, PROC_C, 0.36) for k, rs in enumerate(trace) for a, b in rs]
        bars = TimeBars(runs, x_of, clock)
        lock = padlock(GOLD, s=1.15).move_to([lx0 - 0.9, 2.3, 0])
        lock_t = left_at(line_txt("the GIL: one lock for the whole interpreter", fs=19, color=GOLD, weight="BOLD"),
                         lx0 - 0.6, 2.3)
        first = min(runs, key=lambda r: r[1])
        self.cue("one lock")
        self.play(FadeIn(lock, scale=1.6), FadeIn(lock_t, shift=RIGHT * 0.1), run_time=0.7)
        self.cue("must hold it", ambient=self.amb(lock, amp=0.15))
        self.play(FadeIn(tracks), FadeIn(labels), FadeIn(ax), FadeIn(ax_u), run_time=0.7)
        self.add(bars)
        iv = G["interval_ms"]
        ruler = VGroup(Line([x_of(0), 2.02, 0], [x_of(iv), 2.02, 0]), Line([x_of(0), 1.96, 0], [x_of(0), 2.08, 0]),
                       Line([x_of(iv), 1.96, 0], [x_of(iv), 2.08, 0])).set_stroke(KERN_C, 3)
        ruler_t = left_at(line_txt(f"{iv:.0f} ms: sys.getswitchinterval()", fs=17, color=KERN_C), x_of(iv) + 0.15, 2.02)
        self.cue(f"waited {SAID['interval']} milliseconds", ambient=self.amb(lock, amp=0.15))
        self.play(lock_t.animate.set_opacity(0.0), FadeIn(ruler), FadeIn(ruler_t, shift=RIGHT * 0.1), run_time=0.7)
        self.remove(lock_t)
        # the clock runs; the lock is with whoever is running
        self.play(lock.animate.scale(0.8).move_to([x_of(first[1]), first[0], 0]), run_time=0.5)

        def follow(m):
            now = clock.get_value()
            for y, a, b, _, _ in runs:
                if a <= now <= b:
                    m.move_to([x_of(now), y, 0])
                    return

        self.cue("Here are four threads")
        lock.add_updater(follow)
        self.play(clock.animate.set_value(t_max), run_time=self.span(None, floor=4.0), rate_func=linear)
        lock.clear_updaters()
        self.hold()

        # ---- beat 2: so threads do not speed up pure Python -------------------------------- #
        self.voice(vo[2])
        bx, unit = -1.6, 5.4 / 2.5
        by = [-1.05 - k * 0.37 for k in range(5)]
        sec = lambda x: f"{x:.1f} s"  # noqa: E731  (the narrator says these to one decimal)
        rows = [HBar("one job", cpu["one"], sec(cpu["one"]), bx, by[0], unit, MUTED, h=0.25, fs=18),
                HBar("four jobs in a row", cpu["row4"], sec(cpu["row4"]), bx, by[1], unit, MUTED, h=0.25, fs=18),
                HBar("four jobs on 4 threads", cpu["threads4"], sec(cpu["threads4"]), bx, by[2], unit, BAD, h=0.25, fs=18),
                HBar("four jobs on 4 processes", cpu["procs4"], sec(cpu["procs4"]), bx, by[3], unit, GOOD, h=0.25, fs=18),
                HBar(f"4 threads, no GIL (CPython {ft['version']}t)", ft["threads4"], sec(ft["threads4"]), bx, by[4],
                     unit, GOOD, h=0.25, fs=18)]
        self.cue("threads buy nothing")
        self.play(rows[0].grow(0.6), rows[1].grow(0.8))
        self.cue("four jobs on four threads")
        self.play(rows[2].grow(0.9))
        self.cue("no faster than", ambient=self.amb(rows[2].value, amp=0.05))
        self.play(flash(rows[1].value, rt=1.0), flash(rows[2].value, rt=1.0), run_time=1.0)
        self.cue("On four processes", ambient=self.amb(rows[1].value, rows[2].value, amp=0.1))
        self.play(rows[3].grow(0.8))
        locks = VGroup(*[padlock(GOLD, s=0.9) for _ in range(4)]).arrange(RIGHT, buff=0.16)
        locks.move_to([rows[3].value.get_right()[0] + 0.45 + locks.width / 2, by[3], 0])
        locks_t = left_at(line_txt("four interpreters, four locks", fs=17, color=GOLD), locks.get_right()[0] + 0.2, by[3])
        self.cue("its own lock")
        self.play(LaggedStart(*[FadeIn(m, scale=1.8) for m in locks], lag_ratio=0.3), FadeIn(locks_t), run_time=1.2)
        self.hold(ambient=self.amb(*locks, amp=0.2))

        # ---- beat 3: waiting releases it; a build without it -------------------------------- #
        self.voice(vo[3])
        self.cue("A thread that waits")
        bars.clear_updaters()
        self.play(FadeOut(bars), FadeOut(lock), FadeOut(ruler), FadeOut(ruler_t), run_time=0.5)
        clock.set_value(0.0)
        io_ms = G["io4"] * 1000
        waits = TimeBars([(lane_y[k], a, b, KERN_C, 0.36) for k, (a, b) in enumerate(G["io_spans"])], x_of, clock,
                         opacity=0.4)
        wait_t = left_at(line_txt("four threads, each waiting 100 ms on a socket: the lock is free", fs=19, color=KERN_C,
                                  weight="BOLD"), lx0, 2.3)
        self.add(waits)
        self.play(FadeIn(wait_t, shift=RIGHT * 0.1), run_time=0.5)
        self.play(clock.animate.set_value(io_ms), run_time=self.span("input and output", floor=1.6), rate_func=linear)
        done = left_at(line_txt(f"all four done in {ms(G['io4'])}", fs=18, color=GOOD, weight="BOLD"),
                       x_of(io_ms) + 0.25, lane_y[0])
        H = G["hashing"]
        c_1 = left_at(line_txt("C code can let go of the lock too:", fs=17, color=MUTED), x_of(io_ms) + 0.25, lane_y[2])
        c_2 = left_at(line_txt(f"4 threads of hashlib.sha256: {ms(H['threads4'])}, one alone: {ms(H['one'])}", fs=17,
                               color=MUTED), x_of(io_ms) + 0.25, lane_y[3])
        clamp_width(c_2, lx1 - (x_of(io_ms) + 0.25), about_edge=LEFT)
        self.play(FadeIn(done, shift=RIGHT * 0.1), FadeIn(c_1), FadeIn(c_2), run_time=0.5)
        # the same four threads, traced on the build with no global lock
        free = G["trace_free"]
        assert max(b for rs in free for _, b in rs) < t_max
        self.cue("since version", ambient=self.amb(done, amp=0.06))
        waits.clear_updaters()
        self.play(FadeOut(waits), FadeOut(done), FadeOut(c_1), FadeOut(c_2), FadeOut(wait_t), run_time=0.5)
        clock.set_value(0.0)
        side = TimeBars([(lane_y[k], a, b, GOOD, 0.36) for k, rs in enumerate(free) for a, b in rs], x_of, clock)
        side_t = left_at(line_txt(f"CPython {ft['version']}t, the build with no GIL (PEP 703): the same four threads",
                                  fs=19, color=GOOD, weight="BOLD"), lx0, 2.3)
        self.add(side)
        self.play(FadeIn(side_t, shift=RIGHT * 0.1), run_time=0.5)
        self.play(clock.animate.set_value(t_max), run_time=self.span("the four threads take", floor=2.0),
                  rate_func=linear)
        at_once = left_at(line_txt("all four run at once", fs=18, color=GOOD, weight="BOLD"),
                          x_of(max(b for rs in free for _, b in rs)) + 0.25, lane_y[0])
        other = left_at(line_txt(f"another build: one job takes {ft['one']:.1f} s on it", fs=16, color=MUTED),
                        rows[4].value.get_right()[0] + 0.3, by[4])
        self.play(FadeIn(at_once, shift=RIGHT * 0.1), rows[4].grow(0.9))
        self.play(FadeIn(other), run_time=0.4)
        self.hold(ambient=self.amb(at_once, amp=0.06))

        # ---- beat 4: it is not your lock ----------------------------------------------------- #
        self.voice(vo[4])
        self.cue("not your program")
        side.clear_updaters()
        self.play(FadeOut(VGroup(side, side_t, at_once, tracks, labels, ax, ax_u)), run_time=0.5)
        snippet = VGroup(left_at(mono_line("with lock:", fs=30, color=INK), -3.4, 1.75),
                         left_at(mono_line("stock[key] = stock[key] - 1", fs=30, color=INK), -2.65, 1.1))
        own = padlock(GOLD, s=2.0).move_to([-4.2, 1.8, 0])
        own_t = left_at(line_txt("your shared data, your lock: threading.Lock()", fs=22, color=GOLD, weight="BOLD"),
                        -3.4, 0.3)
        self.play(FadeIn(snippet[1], shift=UP * 0.1), run_time=0.5)
        self.cue("locks of its own")
        self.play(FadeIn(snippet[0], shift=DOWN * 0.1), FadeIn(own, scale=1.6), FadeIn(own_t, shift=UP * 0.1),
                  run_time=0.7)
        self.play(self.keep("The GIL: one thread runs Python at a time. Waiting releases it."))
        self.settle(ambient=self.amb(own, amp=0.15))
        self.wipe()


    # ====================================================================== #
    # 9 · System calls
    # ====================================================================== #
    def scene_syscall(self):
        vo, T, B = VO["syscall"], S["ns"], S["blocking"]
        self.chapter("syscall", "Asking the kernel", KERN_C)
        line_y = -0.35
        border = Line([X0, line_y, 0], [6.75, line_y, 0]).set_stroke(KERN_C, 3)
        user_t = left_at(line_txt("user space: your process", fs=19, color=PROC_C, weight="BOLD"), X0, 2.35)
        kern_t = left_at(line_txt("the kernel", fs=19, color=KERN_C, weight="BOLD"), X0, line_y - 0.38)

        def mode(text, color):
            m = tag(text, color, fs=18, fill=0.25)
            bg = RoundedRectangle(width=m.width + 0.16, height=m.height + 0.1, corner_radius=0.12).set_stroke(
                width=0).set_fill(BG, 1)
            return VGroup(bg, m).move_to([-0.4, line_y, 0]).set_z_index(6)

        cpu_mode = mode("CPU: user mode", PROC_C)
        dot = lambda r=0.1: glow_dot(GOLD, r=r)  # noqa: E731

        # ---- beats 0, 1: print, write, and the buffer ------------------------------------- #
        prog = Tile("print(12)", None, X0 + 1.9, 1.2, w=3.8, h=1.0, fs=22, color=PROC_C)
        call = Tile('write(1, "12\\n", 3)', None, 4.3, 1.2, w=4.6, h=1.0, fs=22, color=KERN_C)
        bx, bw = -2.55, 3.4
        buf = rbox(bw, 0.56, PROC_C, fill=0.05, sw=2).move_to([bx + bw / 2, 1.2, 0])
        buf_t = left_at(line_txt(f"Python's buffer: {S['buffer']:,} bytes of its own memory", fs=17, color=MUTED), bx,
                        1.78)
        clamp_width(buf_t, bw + 0.6, about_edge=LEFT)
        nbytes = S["prints"] * 3
        share = nbytes / S["buffer"]
        fill = Rectangle(width=(bw - 0.1) * share, height=0.46).set_stroke(width=0).set_fill(PROC_C, 0.9).move_to(
            [bx + 0.05 + (bw - 0.1) * share / 2, 1.2, 0])
        # the kernel's side: the process's open files, each reached straight down from the call
        fy = line_y - 1.1
        fd_t = left_at(line_txt("the process's open files", fs=17, color=KERN_C), 2.0, line_y - 0.42)
        fd1 = rbox(0.56, 0.46, KERN_C, fill=0.0, sw=1.5, r=0.06).move_to([2.28, fy, 0])
        fd3 = rbox(0.56, 0.46, KERN_C, fill=0.0, sw=1.5, r=0.06).move_to([4.98, fy, 0])
        fd_n = [mono_line("1", fs=20, color=INK).move_to(fd1), mono_line("3", fs=20, color=INK).move_to(fd3)]
        fd_w = [left_at(mono_line("the terminal", fs=18, color=INK), 2.72, fy),
                left_at(mono_line("log.txt", fs=18, color=INK), 5.42, fy)]
        term = Term("python app.py", X0 + 0.1, -0.95, 4.6, rows=1, fs=20)
        term_t = left_at(line_txt("the screen", fs=17, color=MUTED), X0 + 0.1, term.bg.get_bottom()[1] - 0.25)
        low = call.box.get_bottom()[1]
        gate1, gate3 = [2.28, line_y + 0.14, 0], [4.98, line_y + 0.14, 0]
        down = polyline(prog.box.get_right(), call.box.get_left())
        to_term = polyline(fd1.get_left(), [term.bg.get_right()[0], fy, 0])
        blocked = Ref(None, None, color=MUTED, sw=3, path=[prog.box.get_bottom(), [prog.box.get_x(), line_y + 0.12, 0]])
        no = make_cross(BAD, sw=6, scale=0.8).move_to([prog.box.get_x(), line_y, 0]).set_z_index(7)

        self.play(Create(border), FadeIn(user_t), FadeIn(kern_t), FadeIn(prog), FadeIn(cpu_mode), run_time=0.8)
        self.voice(vo[0])
        self.cue("cannot touch")
        self.play(FadeIn(term), FadeIn(term_t), blocked.draw(0.6), run_time=0.7)
        self.play(FadeIn(no, scale=1.6), run_time=0.4)
        self.cue("belong to the kernel", ambient=self.amb(no, amp=0.1))
        self.play(glow(border, KERN_C, width=9, rt=1.1), flash(kern_t, rt=1.1, color=KERN_C), run_time=1.1)
        self.cue("has to ask")
        self.play(FadeOut(blocked), FadeOut(no), glow(prog.box, GOLD, rt=0.9), run_time=0.9)
        self.cue("a system call")
        self.play(Travel(dot(), down, run_time=0.8), Succession(Wait(0.5), FadeIn(call, shift=RIGHT * 0.1)))
        # the request waits at the border: the next line takes it across
        asked = dot().move_to(gate1)
        self.cue("descriptor one", ambient=self.amb(call.box, amp=0.02))
        self.play(FadeIn(fd_t), FadeIn(fd1), FadeIn(fd3), *[FadeIn(m) for m in fd_n], *[FadeIn(m) for m in fd_w],
                  run_time=0.5)
        self.play(Travel(dot(), polyline([2.28, low, 0], gate1), run_time=0.5), glow(fd1, GOLD, rt=0.9),
                  Succession(Wait(0.45), FadeIn(asked, run_time=0.1)))
        self.hold(ambient=self.amb(asked, amp=0.35))

        self.voice(vo[1])
        self.cue("switches to kernel mode", ambient=self.amb(asked, amp=0.35))
        k_mode = mode("CPU: kernel mode", KERN_C)
        self.play(FadeOut(asked, run_time=0.1), Travel(dot(), polyline(gate1, fd1.get_top()), run_time=0.7),
                  swap(cpu_mode, k_mode, 0.6))
        self.cue("does the work")
        out = term.line(0, P["printed"])
        self.play(Travel(dot(), to_term, run_time=0.6), glow(fd1, GOLD, rt=0.6),
                  Succession(Wait(0.45), FadeIn(out, run_time=0.15)))
        self.cue("switches back", ambient=self.amb(out, amp=0.08))
        cpu_mode = mode("CPU: user mode", PROC_C)
        self.play(Travel(dot(), polyline(fd1.get_top(), [2.28, low, 0]), run_time=0.8), swap(k_mode, cpu_mode, 0.6))
        cost_w = left_at(line_txt(f"one write(): {ns(T['write'])}", fs=21, color=KERN_C, weight="BOLD"),
                         call.box.get_left()[0], 0.28)
        cost_b = left_at(line_txt(f"one write into the buffer: {ns(T['buffered'])}", fs=21, color=PROC_C,
                                  weight="BOLD"), bx, 0.28)
        self.cue("round trip")
        self.play(FadeIn(cost_w, shift=UP * 0.1), run_time=0.5)
        self.cue("Python's own memory", ambient=self.amb(cost_w, amp=0.03))
        self.play(FadeIn(buf), FadeIn(buf_t), FadeIn(cost_b, shift=UP * 0.1), run_time=0.6)
        # a thousand prints go into the buffer; one write empties it
        n = ValueTracker(0)
        count_t = left_at(line_txt("prints:", fs=21, color=INK), X0 + 0.1, 0.28)
        count = live_number(n, fs=21, color=GOLD, weight="BOLD",
                            anchor=lambda m: m.move_to([count_t.get_right()[0] + 0.18, 0.28, 0], aligned_edge=LEFT))
        self.cue("output is buffered")
        self.play(prog.rename("print(12, file=log)"), FadeIn(count_t), run_time=0.6)
        self.add(count)
        self.play(n.animate.set_value(S["prints"]), GrowFromEdge(fill, LEFT),
                  stream(polyline(prog.box.get_right(), buf.get_left()), PROC_C, n=9, run_time=1.6),
                  run_time=self.span("become", floor=1.6), rate_func=linear)
        full = left_at(line_txt(f"{nbytes:,} bytes", fs=17, color=PROC_C), bx + 0.3, 1.2)
        self.play(FadeIn(full), run_time=0.3)
        self.cue("a single system call")
        self.play(Travel(dot(0.12), polyline(buf.get_right(), call.box.get_left()), run_time=0.6),
                  call.rename(f"write(3, buffer, {nbytes})"), FadeOut(fill), FadeOut(full))
        k_mode = mode("CPU: kernel mode", KERN_C)
        self.play(Travel(dot(0.12), polyline([4.98, low, 0], gate3, fd3.get_top()), run_time=0.9), glow(fd3, GOLD, rt=0.9),
                  swap(cpu_mode, k_mode, 0.6))
        cpu_mode = mode("CPU: user mode", PROC_C)
        tty = left_at(line_txt(f"1,000 prints to a file: {S['writes_file']} write()", fs=20, color=GOLD,
                               weight="BOLD"), 2.0, -2.25)
        tty2 = left_at(line_txt(f"to a terminal, line by line: {S['writes_terminal']:,}", fs=18, color=MUTED), 2.0,
                       -2.68)
        self.play(FadeIn(tty, shift=UP * 0.1), FadeIn(tty2, shift=UP * 0.1), swap(k_mode, cpu_mode, 0.6))
        self.hold(ambient=self.amb(tty, amp=0.02))

        # ---- beat 2: a read that has to wait -------------------------------------------------- #
        self.voice(vo[2])
        count.clear_updaters()
        self.play(*[FadeOut(m) for m in self.mobjects if m not in (*self.hud, border, user_t, kern_t)], run_time=0.5)
        t1 = Tile("thread 1", "data = sock.recv(1)", -4.5, 1.6, w=4.3, h=1.05, fs=23, sub_fs=18)
        t2 = Tile("thread 2", "has work to do", -4.5, 0.42, w=4.3, h=1.05, fs=23, sub_fs=18, color=OBJ_C)

        def state(text, color, tile):
            m = tag(text, color, fs=18)
            return m.move_to([tile.box.get_right()[0] + 0.25 + m.width / 2, tile.box.get_y(), 0])

        s1, s2 = state("running", GOOD, t1), state("ready", MUTED, t2)
        core = rbox(3.2, 1.9, MUTED, fill=0.06, sw=2.5).move_to([3.9, 0.85, 0])
        core_t = line_txt("a processor core", fs=18, color=MUTED).move_to([3.9, 2.05, 0])
        seat = core.get_center()
        k1 = val("thread 1", PROC_C, fs=22, w=2.3, h=0.7).move_to(seat).set_z_index(5)
        k2 = val("thread 2", OBJ_C, fs=22, w=2.3, h=0.7).move_to(seat).set_z_index(5)
        sock = rbox(3.2, 1.15, KERN_C, fill=0.08).move_to([3.9, -1.65, 0])
        sock_t = line_txt("socket", fs=20, color=KERN_C, weight="BOLD").move_to([3.9, -1.42, 0])
        s_empty = mono_line("no data yet", fs=18, color=MUTED).move_to([3.9, -1.87, 0])
        s_data = mono_line("1 byte arrived", fs=18, color=GOLD, weight="BOLD").move_to([3.9, -1.87, 0])
        bench = DashedVMobject(rbox(2.7, 1.0, KERN_C, fill=0.0, sw=2).move_to([0.55, -1.65, 0]), num_dashes=34,
                               dashed_ratio=0.55)
        bench_t = line_txt("asleep, until data arrives", fs=17, color=KERN_C).move_to([0.55, -2.4, 0])
        self.play(FadeIn(t1), FadeIn(t2), FadeIn(s1), FadeIn(s2), FadeIn(core), FadeIn(core_t), FadeIn(k1), FadeIn(sock),
                  FadeIn(sock_t), FadeIn(s_empty), run_time=0.7)
        self.cue("a read on an empty socket")
        self.play(Travel(dot(), polyline(core.get_bottom(), sock.get_top()), run_time=0.8),
                  Succession(Wait(0.6), flash(s_empty, rt=0.6, color=BAD)))
        self.cue("puts the thread to sleep")
        s1b = state("asleep", KERN_C, t1)
        self.play(FadeIn(bench), FadeIn(bench_t), run_time=0.3)
        self.play(k1.animate.move_to(bench.get_center()), swap(s1, s1b, 0.6), run_time=0.8)
        idle = left_at(line_txt(f"CPU used while waiting: {B['cpu'] * 1000:.0f} ms out of {B['waited'] * 1000:.0f}",
                                fs=20, color=GOOD, weight="BOLD"), X0, -1.3)
        self.cue("no processor")
        self.play(FadeIn(idle, shift=UP * 0.1), run_time=0.5)
        self.cue("another thread")
        s2b = state("running", GOOD, t2)
        self.play(FadeIn(k2, shift=RIGHT * 0.3), swap(s2, s2b, 0.6), run_time=0.8)
        self.cue("When the data arrives", ambient=self.amb(k2, amp=0.05))
        self.play(Travel(dot(), polyline([6.7, -1.65, 0], sock.get_right()), run_time=0.8),
                  Succession(Wait(0.6), swap(s_empty, s_data, 0.4)))
        self.cue("wakes it up")
        s1c, s2c = state("running", GOOD, t1), state("ready", MUTED, t2)
        self.play(FadeOut(k2, shift=LEFT * 0.3, run_time=0.4), swap(s2b, s2c, 0.5),
                  Succession(Wait(0.35), k1.animate(run_time=0.6).move_to(seat)), swap(s1b, s1c, 0.9))
        self.cue("context switch")
        sw_t = left_at(line_txt(f"{B['reads']} reads: {B['switches']} voluntary context switches", fs=19,
                                color=GOLD, weight="BOLD"), X0, -1.85)
        clamp_width(sw_t, 0.55 - 1.35 - 0.2 - X0, about_edge=LEFT)
        self.play(glow(core, GOLD, rt=1.0), FadeIn(sw_t, shift=UP * 0.1), run_time=1.0)
        self.play(self.keep("A system call asks the kernel. A thread that waits uses no CPU."))
        self.settle(ambient=self.amb(k1, amp=0.05))
        self.wipe()


    # ====================================================================== #
    # 10 · Waiting
    # ====================================================================== #
    def scene_waiting(self):
        vo, n = VO["waiting"], W["n"]
        self.chapter("waiting", "Waiting well", PROC_C)
        cx0, cx1, t_full = -3.9, 4.55, 5.25
        assert W["row"]["total"] < t_full
        x_of = lambda t: cx0 + (cx1 - cx0) * t / t_full  # noqa: E731
        band_h, tops = 1.25, [2.02, 0.42, -1.18]
        row_h = band_h / n

        def rows(spans, top, color, xf, scale=1.0, h=None):
            return [(top - (i + 0.5) * row_h, a * scale, b * scale, color, h or row_h * 0.9) for i, (a, b) in
                    enumerate(spans)]

        def label(text, sub, k, color):
            a = left_at(line_txt(text, fs=20, color=color, weight="BOLD"), X0, tops[k] - 0.42)
            b = left_at(line_txt(sub, fs=17, color=MUTED), X0, tops[k] - 0.82)
            return VGroup(a, b)

        def total(mode, k, color):
            t = left_at(line_txt(ms(W[mode]["total"]), fs=30, color=color, weight="BOLD"), 4.95, tops[k] - 0.45)
            th = W[mode]["threads"]  # the most there were at once, the main thread included
            u = left_at(line_txt("1 thread" if th == 1 else f"{th - 1} + 1 threads", fs=18, color=MUTED), 4.95,
                        tops[k] - 0.92)
            return t, u

        ax = VGroup(Line([cx0, 2.2, 0], [cx1, 2.2, 0]).set_stroke(FAINT, 2))  # the time axis runs along the top
        for t in range(6):
            ax.add(Line([x_of(t), 2.2, 0], [x_of(t), 2.28, 0]).set_stroke(FAINT, 2))
            ax.add(line_txt(f"{t} s", fs=16, color=MUTED).move_to([x_of(t), 2.47, 0]))
        guides = VGroup(*[Line([cx0, top + 0.05, 0], [cx0, top - band_h - 0.05, 0]).set_stroke(FAINT, 2) for top in tops])

        # ---- beat 0: one after the other ------------------------------------------------------ #
        clock = ValueTracker(0.0)
        seq = TimeBars(rows(W["row"]["spans"], tops[0], BAD, x_of), x_of, clock)
        l0 = label("one after the other", f"{n} requests, {W['delay'] * 1000:.0f} ms each", 0, BAD)
        t0, u0 = total("row", 0, BAD)
        starts = [a for a, _ in W["row"]["spans"]]
        t_row = W["row"]["total"]
        head = Line([cx0, tops[0] + 0.06, 0], [cx0, tops[0] - band_h - 0.06, 0]).set_stroke(GOLD, 2.5)
        head.add_updater(lambda m: m.set_x(x_of(min(clock.get_value(), t_row))))
        nth = always_redraw(lambda: left_at(line_txt(  # ahead of the playhead: nothing is drawn there yet
            f"request {max(1, sum(a <= clock.get_value() for a in starts))} of {n}", fs=17, color=GOLD),
            x_of(min(clock.get_value(), t_row)) + 0.14, tops[0] - 0.14))
        self.play(FadeIn(ax), FadeIn(guides[0]), FadeIn(l0), run_time=0.7)
        self.add(seq)
        self.voice(vo[0])
        self.cue("requests", ambient=self.amb(l0[0], amp=0.04))
        self.add(head, nth)
        self.play(clock.animate.set_value(t_row), run_time=self.span("seconds", floor=3.0), rate_func=linear)
        head.clear_updaters()
        nth.clear_updaters()
        self.play(FadeIn(t0, shift=LEFT * 0.1), FadeIn(u0), FadeOut(head), FadeOut(nth), run_time=0.5)
        self.hold(ambient=self.amb(t0, amp=0.04))

        # the zoomed view shared by the two fast ways: 0 to 120 ms
        ix0, ix1, zoom_ms = -1.9, 4.4, 120.0
        x_in = lambda t: ix0 + (ix1 - ix0) * t / zoom_ms  # noqa: E731

        def wedge(k):
            y1, y0 = tops[k], tops[k] - band_h
            sliver_x = x_of(W["threads"]["total"])
            lines = VGroup(Line([sliver_x + 0.04, y1, 0], [ix0 - 0.08, y1, 0]),
                           Line([sliver_x + 0.04, y0, 0], [ix0 - 0.08, y0, 0])).set_stroke(MUTED, 1.5, opacity=0.5)
            times = ((ix1 - ix0) / zoom_ms) / ((cx1 - cx0) / (t_full * 1000))
            mark = line_txt(f"zoom ×{times:.0f}", fs=16, color=MUTED).move_to([(sliver_x + ix0) / 2, (y0 + y1) / 2, 0])
            return VGroup(lines, mark)

        def frame(k):
            y1, y0 = tops[k], tops[k] - band_h
            box = Rectangle(width=ix1 - ix0 + 0.16, height=band_h + 0.1).set_stroke(FAINT, 1.5).set_fill(PANEL, 1)
            box.move_to([(ix0 + ix1) / 2, (y0 + y1) / 2, 0]).set_z_index(-1)
            ticks = VGroup(*[line_txt(f"{t} ms", fs=16, color=MUTED).move_to([x_in(t), y0 - 0.19, 0]) for t in
                             (0, 50, 100)])
            return VGroup(box, ticks)

        # ---- beat 1: a thread per request ------------------------------------------------------- #
        self.voice(vo[1])
        c1, z1 = ValueTracker(0.0), ValueTracker(0.0)
        thr = TimeBars(rows(W["threads"]["spans"], tops[1], GOOD, x_of), x_of, c1)
        thr_in = TimeBars(rows(W["threads"]["spans"], tops[1], GOOD, x_in, scale=1000.0), x_in, z1, opacity=0.8)
        l1 = label("a thread per request", "each one asleep in recv()", 1, GOOD)
        t1, u1 = total("threads", 1, GOOD)
        f1, w1 = frame(1), wedge(1)
        self.add(thr)
        self.cue("its own thread")
        self.play(FadeIn(l1), FadeIn(guides[1]), c1.animate.set_value(t_full), run_time=0.8)
        self.cue("the waits overlap")
        self.play(FadeIn(f1), Create(w1), run_time=0.5)
        self.add(thr_in)
        self.play(z1.animate.set_value(zoom_ms), run_time=1.4, rate_func=linear)
        self.cue("a tenth of a second")
        self.play(FadeIn(t1, shift=LEFT * 0.1), run_time=0.5)
        self.cue("The price")
        self.play(FadeIn(u1), flash(u1, rt=1.0), run_time=1.0)
        comb = Rectangle(width=ix1 - ix0 + 0.1, height=row_h * 4).set_stroke(GOLD, 2.5).set_fill(GOLD, 0.15)
        comb.move_to([(ix0 + ix1) / 2, tops[1] - row_h * 2, 0]).set_z_index(5)
        self.play(FadeIn(comb), run_time=0.2)
        self.play(comb.animate.move_to([(ix0 + ix1) / 2, tops[1] - band_h + row_h * 2, 0]),
                  run_time=max(0.8, self.time_left() - 0.3), rate_func=linear)
        self.play(FadeOut(comb), run_time=0.2)

        # ---- beat 2: one thread and an event loop -------------------------------------------------- #
        self.voice(vo[2])
        c2 = ValueTracker(0.0)
        aio = TimeBars(rows(W["asyncio"]["spans"], tops[2], PROC_C, x_of), x_of, c2)
        l2 = label("asyncio", "one thread, an event loop", 2, PROC_C)
        t2, u2 = total("asyncio", 2, PROC_C)
        f2, w2 = frame(2), wedge(2)
        mid = tops[2] - band_h / 2
        spans = [(a * 1000, b * 1000) for a, b in W["asyncio"]["spans"]]
        starts = VGroup(*[Line([x_in(a), mid - 0.26, 0], [x_in(a), mid + 0.26, 0]).set_stroke(PROC_C, 2.5) for a, _ in spans])
        ends = VGroup(*[Line([x_in(b), mid - 0.26, 0], [x_in(b), mid + 0.26, 0]).set_stroke(PROC_C, 2.5) for _, b in spans])
        q0, q1 = max(a for a, _ in spans), min(b for _, b in spans)
        quiet = Rectangle(width=x_in(q1) - x_in(q0) - 0.16, height=0.52).set_stroke(KERN_C, 2).set_fill(KERN_C, 0.1)
        quiet.move_to([(x_in(q0) + x_in(q1)) / 2, mid, 0])
        quiet_t = line_txt(f"paused: the loop sleeps in the kernel, watching {n} sockets", fs=17, color=KERN_C).move_to(
            quiet)
        clamp_width(quiet_t, quiet.width - 0.3)
        s_t = left_at(line_txt(f"{n} coroutines start", fs=16, color=PROC_C), x_in(0) + 0.0, tops[2] - 0.16)
        e_t = right_at(line_txt(f"{n} are resumed", fs=16, color=PROC_C), ix1, tops[2] - 0.16)
        self.add(aio)
        self.cue("Asyncio")
        self.play(FadeIn(l2), FadeIn(guides[2]), c2.animate.set_value(t_full), run_time=0.8)
        self.cue("a single thread")
        self.play(FadeIn(t2, shift=LEFT * 0.1), FadeIn(u2), run_time=0.5)
        self.cue("A coroutine runs")
        self.play(FadeIn(f2), Create(w2), run_time=0.5)
        self.play(LaggedStart(*[Create(m) for m in starts], lag_ratio=0.05), FadeIn(s_t), run_time=0.9)
        self.cue("it is paused")
        self.play(FadeIn(quiet), run_time=0.5)
        self.cue("asks the kernel")
        self.play(FadeIn(quiet_t), glow(quiet, KERN_C, rt=1.0), run_time=1.0)
        self.cue("resumes")
        self.play(LaggedStart(*[Create(m) for m in ends], lag_ratio=0.05), FadeIn(e_t), run_time=0.9)
        self.hold(ambient=self.amb(u2, amp=0.05))

        # ---- beat 3: the rule, in measurements ------------------------------------------------------ #
        self.voice(vo[3])
        for m in (seq, thr, thr_in, aio):
            m.clear_updaters()
        self.clear_stage()
        cpu = G["cpu"]
        lx, rx = -3.35, 3.45
        io_t = left_at(line_txt("the program waits (I/O-bound)", fs=24, color=PROC_C, weight="BOLD"), X0, 2.05)
        io_s = left_at(line_txt(f"{n} requests of {W['delay'] * 1000:.0f} ms", fs=19, color=MUTED), X0, 1.55)
        cpu_t = left_at(line_txt("the program computes (CPU-bound)", fs=24, color=KERN_C, weight="BOLD"), 0.5, 2.05)
        clamp_width(cpu_t, 6.2, about_edge=LEFT)
        price_io = left_at(line_txt("asyncio: one blocking call stalls every coroutine", fs=16, color=MUTED), X0, -2.3)
        price_cpu = left_at(line_txt("processes: separate memory, data is copied across", fs=16, color=MUTED), 0.5,
                            -2.3)
        cpu_s = left_at(line_txt("four jobs in pure Python", fs=19, color=MUTED), 0.5, 1.55)
        u_io, u_cpu = 2.0 / W["row"]["total"], 2.0 / cpu["threads4"]
        ys = (0.55, -0.45, -1.45)
        io = [HBar("one after the other", W["row"]["total"], ms(W["row"]["total"]), lx, ys[0], u_io, BAD, h=0.5, fs=22),
              HBar("threads", W["threads"]["total"], ms(W["threads"]["total"]), lx, ys[1], u_io, GOOD, h=0.5, fs=22),
              HBar("asyncio", W["asyncio"]["total"], ms(W["asyncio"]["total"]), lx, ys[2], u_io, GOOD, h=0.5, fs=22)]
        cp = [HBar("threads", cpu["threads4"], f"{cpu['threads4']:.1f} s", rx, ys[0], u_cpu, BAD, h=0.5, fs=22),
              HBar("processes", cpu["procs4"], f"{cpu['procs4']:.1f} s", rx, ys[1], u_cpu, GOOD, h=0.5, fs=22)]
        split = Line([0.15, 2.35, 0], [0.15, -1.9, 0]).set_stroke(FAINT, 2)
        self.cue("If the program waits")
        self.play(FadeIn(io_t, shift=UP * 0.1), FadeIn(io_s), io[0].grow(0.7))
        self.cue("threads, or asyncio")
        self.play(io[1].grow(0.6), io[2].grow(0.6))
        self.cue("If it computes", ambient=self.amb(io[1].value, io[2].value, amp=0.05))
        self.play(FadeIn(split), FadeIn(cpu_t, shift=UP * 0.1), FadeIn(cpu_s), cp[0].grow(0.7))
        self.cue("processes")
        self.play(cp[1].grow(0.7))
        self.play(FadeIn(price_io), FadeIn(price_cpu), run_time=0.4)
        self.cue("measure", ambient=self.amb(cp[1].value, amp=0.05))
        self.play(*[flash(b.value, rt=1.0) for b in (*io, *cp)], run_time=1.0)
        self.play(self.keep("Waiting: threads or asyncio. Computing: processes."))
        self.settle(ambient=self.amb(io[1].value, io[2].value, cp[1].value, amp=0.05))
        self.wipe()

    # ====================================================================== #
    # 11 · The ten pictures
    # ====================================================================== #
    def minis(self):
        """The ten pictures again, each small enough for a tile."""
        def cells(n, w=0.2, h=0.2, gap=0.05, color=FAINT, fill=PANEL, on=(), on_c=GOLD):
            g = VGroup(*[RoundedRectangle(width=w, height=h, corner_radius=0.03).set_stroke(
                on_c if i in on else color, 1.5).set_fill(on_c if i in on else fill, 0.8 if i in on else 1)
                for i in range(n)])
            return g.arrange(RIGHT, buff=gap)

        out = []
        # 1 a process: its address space
        bands = VGroup(*[Rectangle(width=1.3, height=h).set_stroke(c, 2).set_fill(c, 0.15) for h, c in
                         ((0.22, PROC_C), (0.3, MUTED), (0.22, OBJ_C), (0.16, VAL_C), (0.22, CODE_C))])
        out.append(bands.arrange(DOWN, buff=0.04))
        # 2 compiled: tokens, then instructions
        toks = cells(5, w=0.24, h=0.24, color=VAL_C)
        lines = VGroup(*[Line(ORIGIN, RIGHT * w).set_stroke(CODE_C, 4) for w in (1.4, 0.8, 0.9)]).arrange(
            DOWN, buff=0.12, aligned_edge=LEFT)
        out.append(VGroup(toks, lines).arrange(DOWN, buff=0.22))
        # 3 the loop
        track = RoundedRectangle(width=1.6, height=0.9, corner_radius=0.25).set_stroke(KERN_C, 2.5)
        inner = cells(3, w=0.34, h=0.3, gap=0.08, color=KERN_C)
        out.append(VGroup(track, inner, glow_dot(GOLD, r=0.07).move_to(track.get_corner(UL) + DR * 0.07)))
        # 4 an object: a header, then a value
        out.append(VGroup(cells(8, on=range(4)), cells(8, on=range(8), on_c=OBJ_C), cells(4, on=range(2), on_c=VAL_C))
                   .arrange(DOWN, buff=0.06, aligned_edge=LEFT))
        # 5 a count that goes to zero
        pts = [[0, 0.3, 0], [0.45, 0.3, 0], [0.45, 0.6, 0], [0.9, 0.6, 0], [0.9, 0.3, 0], [1.35, 0.3, 0], [1.35, 0, 0]]
        chart = VGroup(Line([-0.1, 0, 0], [1.55, 0, 0]).set_stroke(FAINT, 2),
                       VMobject().set_points_as_corners(pts).set_stroke(GOLD, 3.5),
                       make_cross(BAD, sw=4, scale=0.4).move_to([1.35, 0, 0]))
        out.append(chart)
        # 6 a list: an array with spare room
        out.append(cells(7, w=0.22, h=0.3, color=OBJ_C, on=range(5), on_c=OBJ_C))
        # 7 a dict: index, entries
        idx = cells(8, w=0.17, h=0.2, gap=0.04, color=KERN_C, on=(0, 1, 6), on_c=KERN_C)
        ent = VGroup(*[Rectangle(width=1.1, height=0.16).set_stroke(VAL_C, 1.5).set_fill(VAL_C, 0.15) for _ in range(3)])
        out.append(VGroup(idx, ent.arrange(DOWN, buff=0.06)).arrange(DOWN, buff=0.16))
        # 8 the GIL: one at a time
        lanes = VGroup()
        for k, x in enumerate((0.0, 0.42, 0.84, 1.26)):
            lane = Rectangle(width=1.7, height=0.16).set_stroke(FAINT, 1).set_fill(PANEL, 1).move_to([0.85, -k * 0.22, 0])
            seg = Rectangle(width=0.4, height=0.16).set_stroke(width=0).set_fill(PROC_C, 0.9).move_to(
                [x + 0.2, -k * 0.22, 0])
            lanes.add(lane, seg)
        out.append(lanes)
        # 9 a system call: across the line and back
        line = Line([-0.85, 0, 0], [0.85, 0, 0]).set_stroke(KERN_C, 3)
        dn = Arrow([-0.3, 0.42, 0], [-0.3, -0.42, 0], buff=0, stroke_width=3, color=GOLD, tip_length=0.14)
        up = Arrow([0.3, -0.42, 0], [0.3, 0.42, 0], buff=0, stroke_width=3, color=GOLD, tip_length=0.14)
        out.append(VGroup(line, dn, up))
        # 10 waiting: one after the other, or all at once
        stair = VGroup(*[Rectangle(width=0.26, height=0.08).set_stroke(width=0).set_fill(BAD, 0.9).move_to(
            [0.13 + i * 0.26, -i * 0.11, 0]) for i in range(6)])
        block = VGroup(*[Rectangle(width=0.26, height=0.08).set_stroke(width=0).set_fill(GOOD, 0.9).move_to(
            [0.13, -0.85 - i * 0.11, 0]) for i in range(3)])
        out.append(VGroup(stair, block))
        return out

    def scene_recap(self):
        vo = VO["recap"]
        h = self.section_header("Ten pictures", GOLD)
        foot = self.note(NOTES["recap"])
        self.foot, self.hud = foot, [h, foot]
        self.play(FadeIn(h, shift=DOWN * 0.2), FadeIn(foot), run_time=0.5)
        names = ("a process", "bytecode", "the loop", "objects", "counting", "the list", "the dict", "the GIL",
                 "system calls", "waiting")
        hues = (PROC_C, OBJ_C, KERN_C, OBJ_C, GOLD, OBJ_C, VAL_C, PROC_C, KERN_C, GOOD)
        tiles, dims = [], []
        for k, (mini, name) in enumerate(zip(self.minis(), names, strict=True)):
            x, y = -5.4 + (k % 5) * 2.7, 1.25 - (k // 5) * 2.6
            box = rbox(2.5, 2.35, hues[k], fill=0.05, sw=2.2).move_to([x, y, 0])
            mini.scale(min(1.25, 2.0 / mini.width, 1.3 / mini.height)).move_to([x, y + 0.3, 0])
            lab = line_txt(f"{k + 1} · {name}", fs=20, color=INK, weight="BOLD").move_to([x, y - 0.85, 0])
            t = VGroup(box, mini, lab)
            t.box = box
            tiles.append(t)
            dims.append(Dimmer(t))
            dims[-1].set(0.28)
        self.play(LaggedStart(*[FadeIn(t, shift=UP * 0.1) for t in tiles], lag_ratio=0.06), run_time=1.0)

        def light(k):
            return AnimationGroup(dims[k].anim(0.28, 1.0, 0.6), glow(tiles[k].box, GOLD, rt=1.1))

        def breathe(k):
            return self.amb(tiles[k][1], amp=0.1) if k >= 0 else None

        plan = (((0, "makes a process"), (1, "compiles the file"), (2, "a loop written in C")),
                ((3, "is an object"), (4, "freed when"), (5, "Lists are arrays"), (6, "Dicts are hash tables")),
                ((7, "One lock"), (8, "goes through the kernel"), (9, "a program that waits")))
        for line, cues in zip(vo, plan, strict=True):
            self.voice(line)
            for k, phrase in cues:
                self.cue(phrase, ambient=breathe(k - 1))
                self.play(light(k))
            if line is not vo[-1]:
                self.hold(ambient=breathe(cues[-1][0]))
        self.cue("Ten pictures", ambient=breathe(9))
        self.play(LaggedStart(*[glow(t.box, GOLD, rt=0.9) for t in tiles], lag_ratio=0.08), run_time=1.6)
        self.settle(ambient=self.amb(*[t.box for t in tiles], amp=0.012))
        self.wipe()


class _Flat(_Common, Scene):
    pass


class Intro(_Flat):
    def construct(self):
        self.over_card(INTRO_VO)
        self.play_intro()


class Process(_Flat):
    def construct(self):
        self.scene_process()


class Compile(_Flat):
    def construct(self):
        self.scene_compile()


class Loop(_Flat):
    def construct(self):
        self.scene_loop()


class Objects(_Flat):
    def construct(self):
        self.scene_objects()


class Memory(_Flat):
    def construct(self):
        self.scene_memory()


class List(_Flat):
    def construct(self):
        self.scene_list()


class Dict(_Flat):
    def construct(self):
        self.scene_dict()


class Gil(_Flat):
    def construct(self):
        self.scene_gil()


class Syscall(_Flat):
    def construct(self):
        self.scene_syscall()


class Waiting(_Flat):
    def construct(self):
        self.scene_waiting()


class Recap(_Flat):
    def construct(self):
        self.scene_recap()


class Outro(_Flat):
    def construct(self):
        self.play_outro()


class CPythonInternalsFilm(_Flat):
    def construct(self):
        self.play_all()
