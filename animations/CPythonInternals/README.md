# Python, Under the Hood

What happens when you run `python app.py`, in ten pictures: a narrated, house-style
Manim film built on `manimx`, made as revision for an interview on **CPython internals
and operating-system basics**. One small program (`app.py`, which totals the list
`[3, 4, 5]`) is followed from the shell down to the kernel: its process, its bytecode,
the loop that runs it, its objects, how they are freed, the list and the dict, the GIL,
system calls, and the three ways to wait.

The numbers on screen were measured on this machine (CPython 3.14.6, macOS 27.2.1,
Apple M4 Max) by `data/bake.py`, which asserts what the film says about them. The film
has a voice (a text-to-speech model that runs locally) and no music, and it is cut to
that voice (see [The voice](#the-voice)). Each scene keeps one caption, its takeaway.

## What it teaches, scene by scene

1. **A process.** The shell forks (a copy, a new pid) and the copy execs Python (same
   pid, new program). A process owns a virtual address space (code, data, heap, stack),
   backed by memory one page at a time, at first touch (a page fault): 4 of the stack's
   1,024 pages are in memory, 387 GB of addresses are reserved, 15 MB are in RAM (RSS).
   It also owns its open files (descriptors 0, 1, 2) and one thread, the unit the kernel
   schedules onto a core.
   *A process: private virtual memory, open files, and threads.*
2. **Compiled to bytecode.** `s = s + p` becomes tokens (three names, two operators),
   a syntax tree (`Assign` of a `BinOp`), then three instructions for a stack machine.
   The function is a code object: 44 bytes of `co_code` (the line's bytes light up; the
   runs of `00` are the interpreter's inline caches), its constants, its variable names.
   An imported module is cached as `__pycache__/app.cpython-314.pyc`.
   *Source is compiled to bytecode. Bytecode is what runs.*
3. **The interpreter loop.** A loop written in C fetches an instruction, decodes it,
   runs it. Each call gets a frame: local variables and a small stack of values. One
   turn of the `for` loop is followed instruction by instruction, then two more turns,
   the return, and the frame is dropped. Then the adaptive interpreter (PEP 659): at its
   second addition `BINARY_OP` was rewritten in place as `BINARY_OP_ADD_INT`.
   *The interpreter: a loop written in C, one frame per call.*
4. **Everything is an object.** The 28 bytes of the int 1000: a count, a pointer to its
   type (the 16-byte header of the standard build), then the number. Sizes of an int, a
   float, a str, a list, a dict, with that header in each. A name is bound to an object:
   `b = a` then `b.append(6)` changes the one list. `==` compares values, `is` compares
   identity. The integers from -5 to 256 are built in, one copy each, immortal; a 257
   built at run time is a new object each time. Keep `is` for `None`.
   *Everything is an object: a count, a type, a value. Names only refer.*
5. **Freeing memory.** A list's count goes 1, 2, 1, and at 0 it is freed at once. Two
   objects that refer to each other stay at 1 with no name left: the garbage collector
   finds them. While 100,000 lists are made it runs 45 young collections and 4 of the
   older generation (`gc.get_threshold()` is `(2000, 10, 10)`). Underneath, pymalloc
   serves objects of up to 512 bytes: arenas of 1 MiB, cut into 64 pools of 16 KiB, each
   pool into blocks of one size; a freed block serves the next object of that size.
   *Counting frees most objects at once. The collector frees cycles.*
6. **A list is an array.** An array of references with spare room. Index: one step.
   Append fills the next slot; when the room runs out the list asks for a bigger block
   (8 resizes in 64 appends, 86 in a million, 34 of which moved the array): amortised
   O(1). `insert(0, x)` shifts everything and `x in list` checks every item: O(n),
   measured on a million items against a set.
   *A list is an array: index and append are cheap, insert and search are not.*
7. **A dict is a hash table.** `hash(key)`, its low bits choose a slot of the index
   table, the slot holds the number of an entry (key, value) kept in insertion order.
   A collision probes another slot (open addressing). A lookup repeats the walk: 1.2
   slots tried on 5 keys, 1.5 on 5,000,000 (8 ns against 224 ns: same steps, colder
   memory). At two thirds full the table is rebuilt (8 slots to 16). Keys must be
   hashable; a list is refused with the real `TypeError`. A set is a hash table too.
   *A dict: hash, slot, entry. Constant time on average; hashable keys.*
8. **The global interpreter lock.** Threads share objects and their counts; a lost
   update is drawn. One lock: a thread holds it to run bytecode, and one that has waited
   5 ms asks for it (four threads traced: one at a time). Four jobs on four threads take
   2.6 s, no faster than four in a row (2.4 s); four processes, 0.7 s. A thread that
   waits releases the lock (four 100 ms waits: 0.10 s), and so can C code (`hashlib`).
   On the free-threaded build (PEP 703) the same four threads run at once: 0.8 s.
   Your own shared data still needs its own lock.
   *The GIL: one thread runs Python at a time. Waiting releases it.*
9. **Asking the kernel.** A process cannot touch the screen: `print` ends in the system
   call `write(1, "12\n", 3)`. The CPU switches to kernel mode and back, which costs
   several times a write into Python's own buffer (243 ns against 26 ns), so output is
   buffered: 1,000 prints to a file are 1 `write`, to a terminal 1,000. A `recv` on an
   empty socket puts the thread to sleep; the core runs another; data wakes it: 100
   reads, 100 voluntary context switches, 2 ms of CPU in 339 ms.
   *A system call asks the kernel. A thread that waits uses no CPU.*
10. **Waiting well.** 50 requests of 100 ms: one after the other 5.18 s; a thread per
    request 0.11 s (50 threads + the main one); asyncio 0.11 s on one thread, whose
    event loop sleeps in the kernel watching 50 sockets. Then the rule, as measured
    bars: I/O-bound, threads or asyncio; CPU-bound, processes.
    *Waiting: threads or asyncio. Computing: processes.*
11. **Ten pictures.** The ten heroes again, in miniature, lit as the narrator recalls
    them.

Visual conventions: the process, its frames and its threads are sky blue; the kernel's
side is amber; containers are lilac, values mint, bytecode grey; gold marks what the
narration is talking about. Ten marks at the top right show where you are.

## What is real, and what is drawn

**Real** (`/opt/homebrew/bin/python3.14 -I data/bake.py` writes `data/facts.json`;
every item below is asserted there, and what the narration takes for granted is
asserted again when the film is imported):

- **Process.** The bake itself forks and execs `data/programs/hold.py` (which runs
  `app.py`); the child reports the pid the fork returned. Sizes come from
  `vmmap --summary` of that child, sorted into five parts that add up to its total (to
  0.2 %); the 15 MB is `ps -o rss`.
- **Compile.** `tokenize`, `ast` and `dis` on line 7 of `app.py`; `co_code` is
  `total.__code__.co_code`; the `.pyc` was written by a real `import app` (444 bytes),
  and none is written when `app.py` is run as a script.
- **Loop.** `total([3, 4, 5])` traced instruction by instruction (`sys.settrace` with
  `f_trace_opcodes`); the rewritten instructions are `dis` with `adaptive=True`; the
  add specialises at its second execution and becomes `BINARY_OP_ADD_FLOAT` when fed
  floats; 100,000 nested Python calls ran with the recursion limit raised.
- **Objects.** The 28 bytes are read from memory with `ctypes`; sizes are
  `sys.getsizeof`; `objects.py` really prints `[3, 4, 5, 6]` and `True False`; every
  integer from -5 to 256 is one object and immortal, 257 is not.
- **Memory.** Counts are read from memory; the cycle keeps both counts at 1 until
  `gc.collect()` (which returns 2); collections are recorded with `gc.callbacks`;
  arena, pool and block sizes come from `sys._debugmallocstats()`; a new `object()`
  got the freed one's address, and its place in its pool is drawn from that address.
- **List.** Room from `sys.getsizeof`; moves from the array's address (`ob_item`); the
  first resize of the film's list really moved it. Timings on 1,000,000 items.
- **Dict.** The index table is read out of the dict's memory after every store and
  equals CPython's probe sequence run on the real hashes. Slots tried and time per
  lookup are measured on 200,000 keys picked at random.
- **GIL.** Timings are the best of 3 to 5 runs. The trace samples a clock in each of
  four threads. The free-threaded figures come from CPython 3.14.7t.
- **System calls.** Writes are counted on a file object's raw `write`; the cost is one
  `os.write` on a pipe against one `write` into a text buffer; switches are
  `getrusage().ru_nvcsw` around 100 blocking `recv`.
- **Waiting.** A local server (`data/programs/server.py`) answers after 100 ms; every
  bar is one request's real start and end.

**Drawn, or chosen:**

- **macOS only.** The 387 GB is almost entirely one 385 GB region that macOS on Apple
  silicon reserves and never touches; on Linux the figure is tens of megabytes. Pages
  of 16 KB and a 16 MB main stack are this platform's and this build's.
- **The address space** is drawn in the textbook order, not macOS's. "code" is every
  `__TEXT` region (Python and the system libraries), "heap" is the malloc zones plus
  the unnamed mappings where pymalloc's arenas live.
- **The shell** is played by `bake.py`. Descriptors are named as they usually are; in
  the bake the child's 0 and 1 were pipes.
- **The loop in C** is a sketch. CPython 3.14 dispatches with computed gotos (or tail
  calls, in some builds), not a `switch`. The value stack is replayed from the traced
  instructions, not read from memory.
- **The object header** shown is the standard build's. The free-threaded build's is
  larger (an int takes 44 bytes there).
- **Counts of 0** are not read from memory, and the lost update of scene 8 is a
  drawing of what the lock prevents.
- **The hash seed** (`PYTHONHASHSEED=14`) was searched for, so that three keys land
  plainly and the fourth collides. Hashes of strings are salted per process.
- **The thread trace** is the first of up to six runs whose samples show clean turns.
  Turns last about 6 ms: a waiting thread asks after 5 ms, the holder then lets go.
- **Nanoseconds** are the best of several runs, with the cost of an empty call or loop
  taken off.
- **The free-threaded build** is a different build of a different patch release
  (python-build-standalone 3.14.7, against Homebrew's 3.14.6): one job takes 0.6 s on
  it too, and the film says so beside the bar.

**Not covered** (worth knowing for the same interview): the experimental JIT and the
tail-call interpreter, sub-interpreters with their own GIL, generators and coroutines
as suspended frames, attribute lookup (MRO, descriptors, `__slots__`), the import
system beyond the `.pyc`, copy-on-write after `fork`, signals, and the price of
processes (start-up, pickling) beyond the one line on screen.

## Scenes

`Intro · Process · Compile · Loop · Objects · Memory · List · Dict · Gil · Syscall ·
Waiting · Recap · Outro`, each renderable alone; `./render.sh --stitch` joins them.

## Render

```bash
uv python install 3.14t --install-dir data/py --no-bin   # once: the free-threaded build
/opt/homebrew/bin/python3.14 -I data/bake.py             # the measurements (about 40 s)
./render.sh process --quick --check                      # layout pass
MX_TRACE_DIR=$PWD/media/trace ./render.sh --stitch -q h  # the film, 1080p60, silent
```

`data/` is not in git (`animations/*/data/` is ignored): the film needs a bake before
its first render. A new bake changes pids, addresses and timings; the narration reads
its numbers from `facts.json`, so the voice may have to be recorded again. Pacing
knobs: `CP_VOICE=0` (ignore the recorded voice, pace for a reader at `CP_WPS` words a
second, default 2.6), `CP_QUICK=1` / `--quick`.

**Measured runtime:** 10 min 47 s (647.3 s at 1080p60): intro 14.0, Process 62.6,
Compile 49.9, Loop 57.3, Objects 58.7, Memory 54.2, List 45.3, Dict 75.9, Gil 74.5,
Syscall 51.3, Waiting 53.9, Recap 38.3, outro 11.7. 44 narrated lines, 1,585 words.
Each scene moves 47 to 77 % of the time (`tools/motioncheck.py`); the longest still
stretch is 3.4 s.

## The voice

`media/CPythonInternals_1080p60-narrated.mp4` is the film with its narration (no
music), and `CPythonInternals_1080p60-narrated.srt` what is said and when. The voice is
Kokoro (82M, voice `af_heart`, speed 0.95), run locally by
[mlx-audio](https://github.com/Blaizzy/mlx-audio); the steps are the shared tools in
`tools/narration/` (settings in `narration/config.json`, which also tells the voice how
to say `app.py`, CPython, GIL, asyncio, pycache and the single letters `s` and `p`):

```bash
VOICE_PY=~/docs/mlx-audio/.venv/bin/python
MANIM_PY=~/.cache/manimx/venv/bin/python

$MANIM_PY ../../tools/narration/cue_times.py .   # the lines, and when each picture lands
$VOICE_PY ../../tools/narration/speak.py .       # says them: takes, and voice.json
$MANIM_PY ../../tools/narration/cue_times.py .   # again: the film now follows voice.json
MX_TRACE_DIR=$PWD/media/trace ./render.sh --stitch -q h
$MANIM_PY ../../tools/narration/place.py .       # the voice under the pictures: narrated .mp4 and .srt
$VOICE_PY ../../tools/narration/listen.py .      # a speech recogniser listens to the result
```

**What was checked, and how** (`narration/placement.json`, `narration/heard.json`):

- Each of the 219 cues gets its word 0.31 s after its picture starts to change (median;
  from -0.20 to +0.42 s).
- Whisper large-v3-turbo (local), played the finished file, wrote down the script in
  order. The 40 places where it differs are numerals ("387" for "three hundred
  eighty-seven"), spellings ("specialized", "runtime") and homophones ("weights" for
  "waits", "dix" for "dicts"). Two earlier takes were heard with an extra word ("the
  loop type turns again", "the network. work."): both lines were reworded and said
  again. Each word is heard 0.02 s from where it was placed (median; 95 % within 0.11 s).
- The video stream of the narrated file is the silent film's, bit for bit. The voice
  sits at -16 LUFS, true peak -2 dB.
- An independent review (a separate agent, given the script, the code, the bake and a
  frame per cue, which checked claims against the real interpreters) changed the film.
  The largest fixes:
  - "86 moves" for a million appends were 86 resizes; the array moves 34 times.
  - "9 ns, both times" for a dict lookup came from looking the same key up again and
    again; with random keys the big dict takes 224 ns. The film now shows slots tried
    and time, and says why they differ.
  - "a hundred switches" were the reader's voluntary switches only.
  - 466 GB "mapped" (from `ps`) did not match the regions drawn (from `vmmap`); the
    film now uses one source, says "reserved" and "on this Mac".
  - "Every new reference adds one", "object attributes are dicts", "every object starts
    with the same two fields", "runs until it awaits" and "every five milliseconds" were
    each untrue as stated for 3.14 and were reworded.
  - The buffered write left through a box still reading `write(1, "12\n", 3)`; the whole
    call played before the narrator described it.
  - The words an interviewer uses were missing: page fault, RSS, AST, amortised O(1),
    O(n), open addressing, immortal, pymalloc, PEP 659, PEP 703, I/O-bound, CPU-bound.

A recogniser checks words and timing. Whether the voice sounds right takes ears.

## Sources

- Python documentation: `dis`, `tokenize`, `ast`, `sys` (`getsizeof`,
  `getswitchinterval`, `_debugmallocstats`), `gc`, `threading`, `asyncio`, `io`,
  `resource`, and "Memory Management" in the C API reference.
- PEP 659 (specialising adaptive interpreter), PEP 683 (immortal objects), PEP 703
  (making the global interpreter lock optional), PEP 3147 (`__pycache__`).
- CPython 3.14 source: `Python/ceval.c`, `Include/object.h`, `Objects/longobject.c`,
  `Objects/listobject.c` (`list_resize`), `Objects/dictobject.c` (the probe sequence
  and the index table), `Objects/obmalloc.c` (arenas, pools, blocks), `Python/gc.c`.
- `man vmmap`, `man ps`, `man getrusage`, `man 2 write`.
- The measurements: `data/programs/*.py`, `data/bake.py`, `data/facts.json`.

## Files

- `cpython_internals.py`: the film (storyboard in its docstring, the narration in
  `VO`, one `scene_<name>` method per scene).
- `kit.py`: its pictures (cells and grids, the listing, the frame, objects, charts,
  bars drawn by a clock).
- `data/` (ignored by git): `bake.py`, `programs/`, `facts.json`, and `py/` (the
  free-threaded build).
- `narration/`: `config.json`, `cues.json`, `voice.json`, `placement.json`,
  `heard.json`.
- `render.sh`, `manim.cfg`, `CPythonInternals_1080p60-narrated.srt`.

Three helpers this film shares with the two earlier memory films now live in
`manimx/diagram.py` (`Ref`, `Term`, `Dimmer`, `flash`, `mono_line`, `hx`).
