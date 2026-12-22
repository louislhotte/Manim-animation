# Rattle: code that comes with a proof

What Anthropic's research language is, and what it changes. A narrated Manim film built on
`manimx`, made on 21 and 22 December 2026 from the repository
[github.com/anthropics/rattle](https://github.com/anthropics/rattle) at its only commit
(`3237c14`, "Initial release", 17 December 2026).

**The house look**: a view is its title (a question) and its picture, on one flat warm page
(`MX_THEME=warm`: peach paper, cream cards, one clay accent). Code, formulas, numbers and
names count as picture; sentences do not. No sentence on screen, no subtitles, nothing that
glows. The voice carries the explanation, and the sources and caveats are here, not in the
film. A first cut on the dark page of the older films is kept, with its sources, in the
git-ignored `data/dark-cut/`.

## What it teaches

Rattle is a Rust-like language in which a function states a contract (`requires`, `ensures`) and
a verified build checks a proof that the code meets it, for every input, down to the bytes of
the executable. The film stays on two examples from the repository, one function and one
program, and then says what follows from them:

1. **Are tests enough?** `Vec::at` returns one element of a list. Lists of every length are
   stacked into a stair: a square is one call. A test ticks one square; the index alone is
   bounded by 2^64 only; a proof replaces that bound with the stepped edge `index < length`.
2. **What does Rattle add?** The real function with its contract, a real loop that calls it, and the
   real one-line proof of that call (`at-requires`: line 64 of its file, wrapped over three
   rows under one line number), which goes to the proof checker, AnTT. The function itself
   checks nothing at run time: calls run by, one after the other. Then one character of the
   loop changes (`<` becomes `<=`: the film's own edit, marked as a changed file). The loop
   takes one turn past the end of the list, that call has no proof (what it must prove is
   false), the checker refuses, the build fails, unless proofs are switched off (the command
   `rattle build --unproved`: the checker and the requirement fade into the page, and the
   loop runs one square past the end).
3. **Does it hold on real software?** The zlib example: `compress` must produce a stream from
   which a slow 500-line reference decoder gets the data back. Three versions of the code it
   calls meet that contract, each in its tab (a translation of lean-zip, a faster algorithm,
   the same with AVX-512 assembly); two bars show their speed against libdeflate.
4. **What does that change?** The zlib example as 275 squares of 100 lines: 645 lines for a person to
   read (one square for the file that states the contract, five for the reference decoder),
   26,824 checked by a machine. Who wrote them matters less: a person, a careless one,
   an AI model write into the squares and the lamp keeps its tick; for a hostile author (the
   one with horns) it turns to a question mark. The cost moves to specifications and proofs (seL4, 2009: 20
   person-years), which the design expects models to help write; what stays with people is
   the contract.
5. **What is still trusted?** The chain from source to processor: the contract is proved on
   the intermediate code, the backend is proved to keep the meaning down to the bytes, as run
   by a model. Trusted, not proved: the contract itself (a person reads it, and it can say
   less than it seems), the frontend (with known bugs), the proof checker (new, its kernel
   written by AI agents, read line by line by no person), the match between the model and
   real hardware. A research preview with known holes. The film's last sentence is said on
   this picture: a machine checks the code, a person still reads the contract.

The storyboard (view, hero visual, motion) is the docstring at the top of `rattle.py`; the
script is the `VO` table in the same file. The colour language: clay is the contract and what
a person must read or trust; teal is a list's elements; blue is code and plum is proofs (a pair
checked for colour-vision deficiencies with the dataviz validator, on the page and on a card);
a status never rests on its colour alone (proved has a tick, refused a cross, trusted and
tested their word).

## Scenes

`Intro · Gap · Contract · Zlib · Changes · Trusted · Outro`, each renderable alone; `full`
stitches them.

## Render

```bash
./render.sh contract --quick --check   # layout pass + edge scan + contact sheet
./render.sh full -q h                  # the 1080p60 film, one scene after the other
```

The voice (Kokoro `af_heart` at 0.95, local) and the narrated film are made with
`tools/narration/` (`cue_times.py`, `speak.py`, `cue_times.py`, render, `place.py`,
`listen.py`). Two words are handed to the voice differently (`narration/config.json`): AnTT is
said "ant", as its README asks, and seL4 is spelled out. No subtitle file is written
(`"subtitles": false`). Pacing knobs: `RT_READ`, `RT_DELAY`, `RT_QUICK=1` / `--quick`.

**Measured runtime:** 4:51 (290.8 s) at 1080p60: Intro 14.3 s, Gap 35.8, Contract 41.5, Zlib 59.0,
Changes 71.0, Trusted 58.3, Outro 10.9. The voice says 23 lines, 700 words, in 245.3 s (171 words a
minute); the narrated film is `media/Rattle_1080p60-narrated.mp4` (−16.0 LUFS, no music).

## Where everything on screen comes from

Nothing of Rattle was built or run for this film: its compiler needs x86-64 Linux and a
bootstrap of four to six hours. `bake.py` reads a clone of the repository as data and writes
`facts.json`, which the film imports; every excerpt is copied from a file, every size is a
count of lines, every speed is a number the repository prints. One line on screen is the
film's own edit of a real one (`<` turned into `<=`, in the second view: see the table). The clone (0.97 GB) is not
kept in this folder: `python3 -I bake.py --repo /path/to/clone` rebuilds `facts.json`
(`data/` is git-ignored if you clone there). That AnTT accepts the proofs shown is the
repository's statement (its tests), not something re-run here.

| On screen | Source |
|---|---|
| `pub fn at(&self, index: usize) -> &T` with `requires { index < length self.now }`, `ensures { specs.IsAt self.now index result.now }` and its `unsafe` body | `rattle/tests/programs/vec/vec/src/lib.rt`, lines 69 to 74 (the `#[total]` attribute above it is left out) |
| The function "does not check the index while the program runs" | `README.md`: "has no bounds check, since each caller proves that the index is in bounds"; `rattle/docs/GUIDE.md`: "Each verified caller must prove `P`. Nothing checks it at run time." |
| The loop `while index < self.children.len() { total += self.children.at(index).sum(); ... }` | `rattle/tests/programs/vec/app/src/main.rt`, lines 46 to 49 |
| The proof `at-requires = λ known. subst (λ n. known.loop-index.index < n) known.len.ensures.value known.loop-index-test.is;` | `rattle/tests/programs/vec/app/proofs/Nodes.antt`, line 64, shown wrapped on three lines |
| `index < 18,446,744,073,709,551,616` | 2^64: `usize` on x86-64, the only target |
| "the build fails, unless proofs are switched off" | `rattle/docs/GUIDE.md`: "the build fails unless every proof checks, apart from any modules that its Bazel file lists as unproved"; `rattle build --unproved` skips proofs |
| `pub fn compress(...)` with `ensures decodes { twin.decode (take result out.new) ≡ Some data.now }` | `rattle/examples/zlib/zip/src/lib.rt`, lines 28 to 30 (two more clauses and the body follow: the `…`); `twin` is the AnTT copy of the reference decoder in `format/src` ("about 500 lines of ordinary Rattle code that follows the RFCs") |
| The three tabs `zlib/variants/lean_zip`, `zlib/variants/faster`, `zlib/variants/assembly`, and their lines `lean_deflate::deflate(data, level, out)`, `deflate::deflate(data, level, Kernels::None, out)`, `deflate::deflate(data, level, Kernels::Avx512, out)` | The three crates under `rattle/examples/zlib/variants/`, and line 16 or 17 of each one's `src/lib.rt`: the body of the `deflate` that `compress` calls, in the crate that `BUILD.bazel` selects. The signature and contract of the three are identical (asserted in `bake.py`). `decompress` has its own contract, unchanged across versions too |
| Speeds 0.85 / 1.51 / 1.56 (decompress) and 1.02 / 1.69 / 2.10 (compress, level 6), as multiples of libdeflate 1.26 | `rattle/examples/zlib/benchmark/README.md`, table of results, row "Held out": 42 files the codec was not tuned on, warm processes, an AMD EPYC 9R45 (Zen 5, the processor family it was tuned for). The same table's Intel row gives 0.82 / 1.41 / 1.45 and 1.02 / 1.58 / 1.73. "On fresh 4 KiB pieces, every codec but lean-zip is faster than all of ours." |
| "the fastest unverified decompressor in the benchmark" | `README.md`: "decompresses whole files about 1.5x as fast as libdeflate, the fastest unverified library in our preliminary benchmark" |
| 645 lines | `zip/src/lib.rt` (90) + `format/src` (555), which the zlib README names: "To believe the theorem, a reader needs to read ..." For the `compress` and `decompress` programs it names 363 more lines (each `main`, `compress/specs`, `Filter.antt`, `Io.antt`) |
| 26,824 lines: 6,848 of code, 19,976 of specs and proofs | The folder holds 27,469 lines: 7,493 of Rattle, 19,976 of AnTT (13,470 under `proofs/`, 6,506 under `specs/`), counted by `bake.py` on the tracked files of `rattle/examples/zlib`, the eight source files it links from `third_party/` included. Version 1's own code (`rattle/third_party/lean-zip`) is outside this folder and outside the count. "A machine checks": the proof checker reads proofs about the intermediate code that the (trusted) frontend makes of the `.rt` files |
| What the narrator reads from the threat model (said, not shown) | `rattle/docs/THREAT_MODEL.md`: "Given a correct trusted base, Rattle is designed so that you can trust a program without reading its proofs, even if their author is careless or looking for a shortcut." and "We don't defend against hostile source code, dependencies or build files, or against an attacker on the build machine." |
| seL4: 8,700 lines of C, 200,000 lines of proof, 20 person-years | Klein et al., "seL4: Formal Verification of an OS Kernel", SOSP 2009: abstract and section 5.2 ("in total about 20 py"). Of those, 9 went into frameworks and tools and 11 into the seL4 proof itself; the 200,000 lines include framework, libraries and generated proofs |
| `ensures { result ≡ 33 }` | The contract of `main` in the same vec program: `rattle/tests/programs/vec/app/src/main.rt`, line 56, under `fn main() -> u8` |
| `rattle build --unproved` | `rattle/docs/GUIDE.md`: "`rattle build --unproved` also skips proofs"; `rattle/README.md`: it "skips all proofs", and "Rattle makes no guarantees for these builds, and even safe code can corrupt memory" |
| `while index <= self.children.len() {`, with `<=` in red and a red dot in the title bar | **Not repository text.** The film's own edit of the first line of the real loop (which has `<`), for the beat on a missing proof; the dot is an editor's mark for a changed file. It was not built. That such a build fails follows from the guide: the call must prove `index < length self.now`, which is false on the last turn, and "the build fails unless every proof checks" |
| The chain: "proved", "trusted", "tested", "frontend", "backend"; the green bracket with a tick (what the theorem covers: every run of the bytes, on the model, which is why "Machine code" stands directly on "Model of the processor") | `README.md` (Overview, Security considerations), `rattle/docs/THREAT_MODEL.md`, `rattle/compiler/backend/refinement/README.md` |
| Two bugs beside the frontend | `rattle/docs/THREAT_MODEL.md`, "Known bugs in the front end": "The front end's correctness is best effort, and it silently miscompiles some programs"; `THREAT_MODEL_DETAILS.md`: agents "did find about 40 bugs in the front end", and "some of those are still open". The two pictograms are not a count |
| The AI mark writing the checker, the crossed-out reader | `rattle/docs/THREAT_MODEL_DETAILS.md` ("AnTT reports that AI agents wrote it in December 2026"), `rattle/docs/THREAT_MODEL.md` ("no person has read the kernel line by line") |
| "research preview", and two rings (holes) | `README.md`: "Research preview. Not maintained and not accepting contributions."; "AnTT and Rattle both have known holes, and there may be more. Please do not use either for production use cases." One ring is on the checker (`THREAT_MODEL.md`: "AnTT's overview covers the known holes in the proof checker"), the other on the card that holds the contract (the same page: "a library that builds can still have a false contract", and the list "Known holes" of `THREAT_MODEL_DETAILS.md`). The rings are not a count |
| `7f 45 4c 46 02 01 01 …` | Not repository text: the first bytes of any 64-bit little-endian ELF file, which is what an x86-64 Linux executable is |

## Reading the film against the repository

- **Proofs can be switched off.** A build verifies by default, but a module can be listed as
  unproved and `rattle build --unproved` checks nothing. The film says so.
- **One edit, and what follows from it.** To show a call with no proof, the second view changes one
  character of the real loop (`<` to `<=`). Nothing was built: that the checker then refuses
  is what the guide implies (the call must prove `index < length self.now`, false on the
  last turn), and that an unproved build of it would read one element past the end is what
  the same loop does once nothing stops it ("even safe code can corrupt memory").
- **What "trusted" leaves out.** The film names four trusted things. `THREAT_MODEL.md` lists
  more: the definitions (the semantics of the intermediate code, the statements of the
  theorems, the standard library's contracts), the driver, the `rattle` executable (the
  backend's source is verified, the binary you run is not) and the build. The model also
  exists twice: a Lean version, which is tested and boots Linux, and an AnTT version, which
  the proofs use and which is assumed equal.
- **The guarantee.** "Every run" meets the contract of `main` unless the process is killed or
  runs out of stack, heap or threads; an executable that overflows its stack at once
  satisfies the theorem. Nothing is claimed about time, memory use or side channels.
- **Careless, not hostile.** The sentence on authors is about careless ones; the same page
  excludes hostile source code, and the film says so.
- **The benchmark is preliminary**, measured on the processor family the codec was tuned
  for, and worse on small inputs (see the table above for the Intel row).
- **What the film infers.** "That author can be an AI model" and "what stays with people is
  the contract" are the film's reading, supported by `antt/README.md` ("AnTT is designed for
  large-scale verification projects consisting primarily of agent-authored code") and by the
  README's sentence on smarter models; the repository does not say them in these words.

## How it was checked

- Every narrated number is asserted at import (`rattle.py`), every sentence the narration
  reads or leans on is compared with its file in `bake.py`, and the script is refused if it
  contains a listed stock phrase of machine-written prose, a dash, a colon, a semicolon or a
  question mark (`BANNED`). The deslop linter finds nothing in the 700 words.
- **The claims.** An independent reviewer (a fresh agent, given the script, the clone and the
  bake) read every line against the sources before the voice was made, and again after the
  rewrite. Its first pass changed the film: "the build fails" got "unless proofs are switched
  off"; "the proofs outweigh the code" became "the specifications and proofs" (proofs alone
  are 1.8 to 1); the contract shown in the third view became the one a person actually reads
  (`compress`, not the internal `deflate`); "fastest unverified" was moved to decompression,
  where the README says it; "on the processor it was tuned for" was added; the sentence on
  authors got its condition back and its limit (hostile code); the chain got main's contract
  and "known bugs"; "boots Linux" came off the model, since it is true of its Lean twin only.
- **The pictures.** Every beat of the 1080p render is cut as a full-size frame (95 of them)
  and read after each round of changes. Two more reviewers, each a fresh agent given only the
  frames and the code, read all of them: one before the pictures were reworked, one after.
  What the frames changed:
  - what the words said and the picture did not: "the proof is one line" over three rows
    (now one line number, and a wrap mark on the two rows that continue it); a step past
    the end with no cause (now one character of the loop changes, and is outlined as it
    does); "three versions" with one window (now three tabs); "known bugs" as three dots
    (now two bugs); the conclusion said over the end card (now said on the last picture);
    a badge that read as the status of one row; hole rings on links the repository does not
    name; a file name that worked as a source note; `index < length` written on the side
    of the edge where it is false; a link with no name between the machine code and the
    model that runs it (the two cards now stand together);
  - defects: a value struck through by the dashed line of the chart, then drawn across it
    (every value now stands inside its bar); a label riding high in a row of boxes; a
    packet crossing names; boxes lit before the packet reached them; a tick left beside a
    requirement that the checker was refusing; a tick turned into a pale wedge by dimming;
    a list hanging far below its index numbers, then low and off-centre in an empty frame;
    cursors touching their neighbours and the contract's edge; throbbing squares swelling
    into each other; a ring over the closing brace of the contract; two underlines of one
    row at two heights; "front end" above "backend"; a stub of a line landing on a window
    button; the title's rule at two distances from its baseline; rows of numbers and words
    that did not line up.
- **The look.** The film was first cut on the dark page of the older films; it was then
  given the house look (the warm page, cards, flat fills, nothing that glows) as a
  picture-only pass: no line was said again. What a dark page gives for free had to be
  redone: dimming by opacity turns grey over the paper (parts now fade to flat tints of the
  page), a light band over text greys the letters (the text of a window is drawn above its
  marks), the page's blue and purple cannot be told apart by many eyes (plum instead), and
  red sits close to clay (the hostile author has horns, a refusal has its cross).
- **The voice.** The finished film is played to a speech recogniser that does not know the
  script (Whisper large-v3-turbo, local). It writes the script back, apart from numbers in
  digits, "Ant" for AnTT (as AnTT's README asks it to be said) and "handwritten". A first
  pass heard "Require says" for "Requires says": the line now says "Its requires clause says".
  The recogniser is not steady at the edges of a silence: in some runs it wrote an "it"
  where the track is digital silence, "process" for "processor" (it writes "processor" when
  that sentence is played alone) and dropped the last three words (it writes "Thanks for
  watching." when that take is played alone). Words are heard within 0.15 s of where they
  were placed (95 %), and every picture lands within 0.05 s of its word in the film's own
  timing.
- **Motion**, measured on the 1080p clips with `tools/motioncheck.py`: 51 to 74 % of each
  scene moves (Gap 71, Contract 69, Zlib 59, Changes 74, Trusted 51), and the longest still
  stretch is 2.8 s. The house look keeps waits quiet (a small flat dot along a line, a word
  that swells by a few per cent), and the tool does not count motion that small: the
  reference film of the look scores 41 to 65 %, with stills of up to 4.8 s. On the dark
  cut, where packets glow, the same scenes scored 75 to 83 %.
- Checked by machine, not by ear: nobody has listened to the film yet.
