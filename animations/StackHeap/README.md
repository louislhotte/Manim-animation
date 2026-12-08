# The Stack and the Heap

Where Python keeps your names, and your objects. A short, narrated, house-style Manim
film built on `manimx`. It is told with **six small programs, run by CPython 3.14.6**
on this machine. Every frame, address, reference count, byte and output on screen was
measured (`data/bake.py`, which asserts the story).

The film has a voice (a text-to-speech model that runs on this machine) and no music.
It is cut to that voice (see [The voice](#the-voice)). Each scene keeps one caption,
its takeaway; the rest is the memory itself: code, the stack of frames, the heap of
objects at their addresses, and the references between them.

## What it teaches, scene by scene

1. **Names and objects** (`names.py`). The file runs in a frame, and calling `main`
   pushes a second one. `team = ["Ada", "Alan"]` builds a list on the heap at its own
   address, and `team`'s slot in the frame holds only that address: a reference. The
   list holds references too, to strings that were already there (the code's
   constants). `crew = team` copies the reference, so the count reads 2.
   `crew.append("Grace")` changes the one list, and `print(team)` shows three names.
   *A name is a reference. The object lives on the heap.*
2. **Inside an object.** The 40 bytes at that list's address, read from memory:
   - a 4-byte count (2) and 4 bytes of flags;
   - the type pointer (`list`), the length (3), the address of the item array, and
     its room (8 slots: 3 used, 5 spare);
   - the item array: three more addresses, those of Ada, Alan and Grace.
   *An object is bytes: a count, a type, then its data.*
3. **A call is a frame** (`greet.py`). `greet`'s frame is pushed under `main`'s, and its
   `name` refers to the very string `main`'s `who` refers to. `"Hi, " + name` builds a
   new string. On return, the frame is popped and its returned reference goes to
   `text`, so the string is never left unreferenced.
   *Frames come and go. Objects stay while something refers to them.*
4. **How deep it goes** (`down.py`). A function that calls itself pushes a frame per
   call, each with its own `n`. Seen from far away the stack is a tower: 999 frames of
   `down` plus the module's own is 1,000 = `sys.getrecursionlimit()`. The next call
   raises the real `RecursionError` (its traceback prints the frame 3 times, then "996
   more times").
   *Every Python call takes a frame, up to the recursion limit.*
5. **Freeing memory** (`free.py`), with a live chart of the reference count at one
   address:
   - the count goes 1, 2, 1, and at 0 the list is freed at once (its strings stay: the
     code's constants still refer to them);
   - CPython keeps the freed spot, and the next `[]` lands at the very same address;
   - that list refers to itself, so after `del fresh` its count is still 1;
   - `gc.collect()` finds the cycle, breaks it, and the list is freed.
   *Counting frees most objects. The collector frees cycles.*
6. **The default that remembers** (`default.py`, then `fix.py`). `def` builds the
   default list, then the function, which keeps it. Each call's frame refers to that
   one list, so the second call prints `['Ada', 'Alan']`. `fix.py` defaults to `None`
   and builds the list inside: `['Ada']`, `['Alan']`.
   *Local names live in frames. Objects live on the heap.*

Visual conventions:
- frames are sky blue, listed oldest first (as a traceback prints them);
- lists are lilac, strings mint, functions amber, ints grey;
- references are light grey, and gold marks what the narration is talking about;
- an empty ring in a frame is a local slot that holds nothing yet, or no longer.

## What is real, and what is drawn

**Real** (`/opt/homebrew/bin/python3.14 -I data/bake.py` writes `data/memory.json`
and asserts the story):

- CPython 3.14.6 on macOS 26.7.1 (arm64), 6 December 2026. Each program in
  `data/programs/` runs plainly: its output, and `down.py`'s traceback, are the real
  ones.
- `names`, `greet`, `free` and `default` also run under `data/trace.py`. It is a
  `sys.settrace` tracer that, at every line, records each frame (function, line, locals
  and the addresses they hold) and the objects they reach (type, `id()` address,
  `sys.getsizeof`, items), with reference counts and list bytes read from memory after
  every temporary reference of its own has been dropped. It never builds a list while
  the program runs, so it cannot take the freed list that `free.py` shows being reused.
- The bake asserts, among others:
  - the list's count is 1, then 2;
  - its 40 header bytes decode to count 2, type `list`, length 3, room 8, and its item
    pointers equal the strings' `id()`s;
  - the strings are `main`'s constants;
  - `greet`'s `name` is `main`'s `who`, and the new string has one reference after
    the return;
  - 999 + 1 frames = the limit;
  - after `del crew` nothing refers to the list, and `fresh = []` gets its address;
  - the self-referencing list has count 1 after `del fresh` and is gone from
    `gc.get_objects()` after `gc.collect()`;
  - both calls of `add` share one list; `fix.py` prints `['Ada']`, `['Alan']`.

**Drawn, not measured:**

- Addresses change from run to run. The film shows one run's addresses, and the
  narration quotes none. Scenes 1 and 2 show the same run.
- The heap is drawn as one region. CPython's own static objects are not on it (the type
  `list` that scene 2's pointer leads to, `None`, the small ints of scene 4), which is
  why scene 4's ints carry no address and the narration says "the objects your code
  makes".
- Frames: CPython 3.11+ keeps them on a per-thread stack of memory chunks of its own,
  not on the machine's C stack. "The stack" here is that stack of frames. The module's
  names live in its globals dict (on the heap), so `<module>` frames are drawn without
  names.
- In scene 6 the function's `__defaults__` is a one-item tuple. It is drawn as one
  reference labelled `__defaults__[0]` (the tuple's address is in `memory.json`). The
  `add` frame lists `team` above `name` (CPython's slot order is `name`, `team`) so
  that no reference crosses an object.
- Counts of 0 are not read from memory: a freed object's count field is reused by the
  free list. They are drawn from the assertion that nothing refers to the list.
- The 3.14 header: the count is the low 4 bytes of the first word, with 4 bytes of
  flags after it. The 16 bytes of garbage-collector links before a list's `id()`
  address are not shown.

## Scenes

`Intro · Names · Bytes · Greet · Down · Free · Default · Outro`, each renderable
alone; `./render.sh --stitch` joins them.

## Render

```bash
/opt/homebrew/bin/python3.14 -I data/bake.py   # the measurements; asserts the story
./render.sh names --quick --check              # layout pass
MX_TRACE_DIR=$PWD/media/trace ./render.sh --stitch -q h   # the film, 1080p60, silent
```

A new bake gives new addresses: render all scenes from the same `memory.json`.
Pacing knobs: `SH_VOICE=0` (ignore the recorded voice, pace for a reader at `SH_WPS`
words a second, default 2.6), `SH_QUICK=1` / `--quick`.

**Measured runtime:** 3 min 37 s (217.3 s at 1080p60): intro 14.0, Names 37.6, Bytes 26.4,
Greet 29.7, Down 21.5, Free 44.6, Default 31.8, outro 11.7. 30 narrated lines, 493 words.
Each scene moves 50 to 72 % of the time (`tools/motioncheck.py`); the longest still stretch
is 2.8 s.

## The voice

`media/StackHeap_1080p60-narrated.mp4` is the film with its narration (no music), and
`StackHeap_1080p60-narrated.srt` what is said and when. The voice is Kokoro (82M,
voice `af_heart`, speed 0.95), run locally by
[mlx-audio](https://github.com/Blaizzy/mlx-audio); the steps are the shared tools in
`tools/narration/` (settings in `narration/config.json`, which also hands "del", "def",
"n" and "RecursionError" to the voice as it should say them):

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

- Each of the 91 cues gets its word 0.31 s after its picture starts to change (median;
  from 0.18 to 0.37 s).
- Whisper large-v3-turbo (local), played the finished file, wrote down 492 of the 493
  words of the script in order. The differences are spellings: "1000" and "100" for "a
  thousand" and "a hundred"; "dell" for "del" (that pronunciation is deliberate); "Allen"
  for "Alan"; "eta" once for "Ada"; "frame" for "frame's"; "recursion error" in two words.
  Each word is heard 0.01 s from where it was placed (median; 95 % within 0.10 s). An
  earlier cut had "What does the second call print?" heard as "What is…": the line now
  says "will".
- The video stream of the narrated file is the silent film's, bit for bit. The voice
  sits at -16 LUFS, true peak -2 dB. There is no music.
- An independent review (a separate agent, given the film and the code, which re-ran
  the bake on a copy) confirmed every number on screen and found wording, picture and
  pacing problems. All were fixed except four, kept on purpose:
  - the two drawing choices listed above (the tuple, and the slot order in `add`'s frame);
  - "del removes a name", which is how Python's reference words it ("removes the binding");
  - the item array appears as soon as its address is named, before its words are decoded.

  The largest fixes:
  - "Hi, Ada" was shown with no reference at all for 3 s, under "Objects stay while
    something refers to them": the returned reference now slides into `text`.
  - In 3.14 the first 8 bytes are a 4-byte count and 4 bytes of flags.
  - "every object lives on the heap" is false for CPython's static objects (the type
    `list`, `None`, small ints).
  - "Names live in frames" holds for local names only.
  - `def` builds the default list before the function.
  - A freed list is kept for the next list.
  - The traceback had lost its indentation.
  - The fix was shown beside `default.py`'s output.

A recogniser checks words and timing. Whether the voice sounds right takes ears.

## Sources

- Python documentation, "Memory Management" (C API): "a private heap containing all
  Python objects and data structures", managed by the interpreter.
- Python documentation, `gc` module (the cyclic collector, `gc.collect()`), `sys`
  (`getrecursionlimit`, `getsizeof`), `id()` (the object's address in CPython), and
  "Function definitions" (default values are evaluated once, when `def` runs).
- CPython 3.14 source: `Include/object.h` (the object header: 32-bit count, then flags),
  `Include/cpython/listobject.h` and `Objects/listobject.c` (`ob_item`, `allocated`,
  over-allocation, the list free list), `Include/internal/pycore_frame.h` (frames and
  their local slots).
- The measurements: `data/programs/*.py`, `data/trace.py`, `data/bake.py`,
  `data/memory.json`.

## Files

- `stack_heap.py`: the storyboard (docstring), the narration and the six scenes.
- `kit.py`: `StackFrame`, `CompactFrame`, `HeapObj`, `Ref`, `Term`, `ByteRow`,
  `Tower`, `CountChart`, `Dimmer`.
- `data/`: the programs, the tracer, the bake and `memory.json`.
- `narration/`: `config.json`, `cues.json`, `voice.json`, `placement.json`, `heard.json`.
