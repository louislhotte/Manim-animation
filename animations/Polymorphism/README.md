# Polymorphism

One call, many forms. A short, narrated, house-style Manim film built on `manimx`. It
is told with **small real programs**: Python 3.14.6 runs them and Apple clang 17
compiles the C++. Every value, line of code, address and instruction on screen comes
from those runs (`data/bake.py`, which asserts the story).

The film has a voice (a text-to-speech model that runs on this machine) and no music.
It is cut to that voice (see [The voice](#the-voice)). Each scene keeps one caption,
its takeaway; the rest is the code and the objects themselves.

## What it teaches, scene by scene

1. **One sign, three meanings** (`plus.py`). `2 + 3` is `5`, `"2" + "3"` is `'23'`,
   `[2] + [3]` is `[2, 3]`: the same sign, three results, each built the way its type
   builds it. Each row then turns into the call Python makes: `int.__add__(2, 3)`,
   `str.__add__("2", "3")`, `list.__add__([2], [3])`.
   *One sign. Each type brings its own code.*
2. **Your own forms** (`shapes.py`). Three classes, each with its own `area`, beside the
   shapes they make, drawn to scale on a unit grid: `Circle(1)`, `Square(2)`,
   `Triangle(4, 3)`. The loop's `s` points at each shape in turn while the highlight
   jumps from `print(s.area())` to that class's own return line, and the real outputs
   print: `3.141592653589793`, `4`, `6.0`.
   *One call, s.area(), runs each shape's own method.*
3. **One more shape** (`shapes_hex.py`, then `kinds.py` / `kinds_hex.py`). A `Hexagon`
   class is added; the loop's two lines do not change (or even move) and it prints
   `2.598076211353316`. The same loop written without classes asks every shape its
   `kind`, and the hexagon costs it a new branch.
   *New kinds plug in. The code that uses them stays the same.*
4. **How Python finds the method** (`shapes.py` in a REPL). The object `c`, its class
   `Circle`, its parent `Shape`, and `object`, drawn as the names each holds. A gold tag
   carries the name being looked up: `area` (not in `c`, found in `Circle`; `Shape`'s
   own `area` is never reached), `describe` (not in `c` or `Circle`, found in `Shape`),
   then `self.area()` inside `describe`, which starts again at `c` and finds `Circle`'s.
   `c.describe()` prints `'area 3.14'`.
   *Python looks in the object, then its class, then the parents.*
5. **In C++: a table of methods** (`shape.h`, `area_of.cpp`). A `Circle` and a `Square`
   as 16 bytes of memory each: a pointer, then the radius or side. Each pointer leads
   into its class's vtable (past its two leading words, offset and type info) where
   `area` and `perimeter` are addresses. `area_of`'s `s.area()` is three arm64
   instructions: `ldr x8, [x0]` (the table's address), `ldr x1, [x8]` (the entry for
   `area`), `br x1` (jump). Run again for the square, they land in `Square::area()`.
   *A virtual call reads the object's table, then jumps.*

Visual conventions: each shape class has its own hue (circle sky, square mint, triangle
amber, hexagon lilac); gold marks what the narration is talking about, green a name
that is found, red a place where it is not.

## What is real, and what is drawn

**Real** (`/opt/homebrew/bin/python3.14 -I data/bake.py` writes `data/film.json` and
asserts the story):

- Python 3.14.6 on macOS 26.7.1 (arm64), 10 December 2026. Each program in
  `data/programs/` runs plainly; the film shows its real output.
- Scene 1: each result is `repr` of the expression, and equals the explicit
  `type(x).__add__(x, y)` call shown.
- Scenes 2 and 3: the bake checks that the three classes are untouched by the hexagon,
  that the loop's lines are identical in both files and nothing at or after the loop
  changed, and that `kinds.py` / `kinds_hex.py` print the same areas while their loop
  gains the two `hexagon` lines.
- Scene 4: `type(c).__mro__ == (Circle, Shape, object)`; `area` is not in `vars(c)` and
  is in `vars(Circle)`; `describe` is in neither `vars(c)` nor `vars(Circle)` but is in
  `vars(Shape)`; `Shape` has its own `area`; `c.describe()` uses `Circle.area`.
- Scene 5: `area_of.cpp` is compiled on its own (`clang++ -std=c++20 -O2`), so the call
  cannot be resolved at compile time. `objdump -d` gives exactly
  `ldr x8, [x0]; ldr x1, [x8]; br x1`. `main.cpp` reads each object's 16 bytes, its
  vtable pointer and entries at run time; `nm -C` names them after the ASLR slide is
  taken off: each pointer is `vtable for X` + 16, its two entries are `X::area()` and
  `X::perimeter()`, and the second word is `1.0` / `2.0`.

**Drawn, not measured:**

- Code panels are excerpts: scene 2 hides `class Shape`, the constructors and the
  `shapes = [...]` list (the shapes drawn beside the code are that list); scene 3 shows
  the three old classes folded.
- Addresses change from run to run (ASLR). The film shows one run's; the narration
  quotes none.
- Scene 4 shows each class's methods only (a class dict also holds `__module__`,
  `__doc__` and others). "Looks in the object first" is the order for methods: for a
  name that a class defines as a data descriptor (a `property`), CPython checks the
  class before the instance.
- Scene 1: Python asks the left operand's type first. When its `__add__` returns
  `NotImplemented`, or the right operand's type is a subclass, the right operand's
  `__radd__` gets a turn; none of the three rows does that.
- Scene 5: `br` (a plain jump) and not `blr` (call and come back) because
  `return s.area();` is a tail call. Only classes with virtual methods have the table
  pointer; Rust and Go keep it in the reference instead of the object.

## Scenes

`Intro · Plus · Loop · Grow · Lookup · Vtable · Outro`, each renderable alone;
`./render.sh --stitch` joins them.

## Render

```bash
/opt/homebrew/bin/python3.14 -I data/bake.py   # the runs; asserts the story
./render.sh lookup --quick --check             # layout pass
MX_TRACE_DIR=$PWD/media/trace ./render.sh --stitch -q h   # the film, 1080p60, silent
```

Pacing knobs: `PM_VOICE=0` (ignore the recorded voice, pace for a reader at `PM_WPS`
words a second, default 2.6), `PM_QUICK=1` / `--quick`.

**Measured runtime:** 2 min 52 s (172.2 s at 1080p60): intro 14.0, Plus 23.2, Loop 25.8,
Grow 22.2, Lookup 37.8, Vtable 37.6, outro 11.6. 20 narrated lines, 371 words. The scenes
move 47 to 58 % of the time (`tools/motioncheck.py`); the longest still stretch inside a
scene is 3.2 s (scene 1, while the narrator starts the last line).

## The voice

`media/Polymorphism_1080p60-narrated.mp4` is the film with its narration (no music), and
`Polymorphism_1080p60-narrated.srt` what is said and when. The voice is Kokoro (82M,
voice `af_heart`, speed 0.95), run locally by
[mlx-audio](https://github.com/Blaizzy/mlx-audio); the steps are the shared tools in
`tools/narration/` (settings in `narration/config.json`, which hands "C++" to the voice
as "C-plus-plus"):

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

- Each of the 71 cues gets its word 0.31 s after its picture starts to change (median;
  from 0.23 to 0.36 s).
- Whisper large-v3-turbo (local), played the finished file, wrote down 370 of the 371
  words of the script in order. The differences are spellings: "types" for "type's",
  "circles" for "circle's", "runtime" for "run time", "c.area" and "self.area" for
  "c dot area" and "self dot area" (the "dot" is said), and "at" once for "it". It also
  wrote "thank you" over the silent outro, where there is no voice. Each word is heard
  0.01 s from where it was placed (median; 95 % within 0.11 s).
- The video stream of the narrated file is the silent film's, bit for bit. The voice
  sits at -16 LUFS, true peak -2 dB. There is no music.
- An independent review (a separate agent, given the film and the code, which re-ran the
  bake on a copy: every assertion passed) found these, all fixed:
  - no code highlight was ever visible (they were drawn under the editor window);
  - "the type on the left decides" is false in general (`__radd__`): now "Python first
    asks the type of the value on its left";
  - "C++ works this out ahead of time": only the name search is; which table is used
    is decided at run time, which the last line now says;
  - "every object starts with a pointer": only objects of classes with virtual methods;
  - `virtual` was never on screen: the panel now shows `shape.h`;
  - "load the object's table" is really "load the table's address from the object";
  - "never reached" ran into "area"; a stale highlight on `r`; Circle's `area` row stayed
    green while the search for `describe` failed there; the scene-2 note hid that the
    list and `class Shape` are left out; scene 4 asked about `s.area()` over `c.area()`;
    the ends of scenes 1 and 3 were too short to read.

A recogniser checks words and timing. Whether the voice sounds right takes ears.

## Sources

- Python documentation, "Data model": emulating numeric types (`x + y` calls
  `type(x).__add__(x, y)`, then the reflected `__radd__`), and "Invoking descriptors"
  (attribute lookup, the method resolution order).
- CPython 3.14 source: `Objects/object.c` (`_PyObject_GenericGetAttrWithDict`),
  `Objects/typeobject.c` (`_PyType_Lookup` walks `__mro__`).
- Itanium C++ ABI, "Virtual Table Layout" (offset to top, RTTI pointer, then the virtual
  function pointers; the object's vptr points at the first function pointer), which
  Apple's arm64 ABI follows.
- The runs: `data/programs/*.py`, `data/cpp/*`, `data/bake.py`, `data/film.json`.

## Files

- `polymorphism.py`: the storyboard (docstring), the narration and the five scenes.
- `kit.py`: `ShapeGlyph`, `Editor`, `Cursor`, `ClassBox`, `Probe`, `Term`, `Words`,
  `VTable`, `Ref`, and a small highlighter for the film's code.
- `data/`: the programs, the C++ sources, the bake and `film.json`.
- `narration/`: `config.json`, `cues.json`, `voice.json`, `placement.json`, `heard.json`.
