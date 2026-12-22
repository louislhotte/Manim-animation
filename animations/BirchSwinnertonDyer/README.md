# Another Millennium Problem Solved.

The Birch and Swinnerton-Dyer conjecture, and the proof OpenAI posted on 19 December
2026. A narrated, house-style Manim film built on `manimx`, made on 21 December 2026,
two days after the release.

**No text on screen, no subtitles** (the user's rule for this film and the ones after
it): a scene is its title and its picture. Formulas, numbers, names and dates count as
picture; sentences do not. The voice carries the explanation, and the sources are
here, not in the film.

**The page** is one flat warm colour with nothing on it but the scene (`MX_THEME=warm`
in `manimx/palette.py`: peach paper `#E8D1BF`, cream cards, warm black ink, a clay
accent), after the look of Claude's own pages. No glow, no stars, no particles. A
rational point is a flat clay dot with a cream rim; the paper, the Lean statement and
the theorem sit on cream cards with a soft shadow; the four curves of rank 0 to 3 are
slate, blue, teal and purple from the first scene to the last. The first cut of the
film was on a dark blue glow with stars: its two source files are kept in the
git-ignored `data/dark_version/`, and its render beside the new one in `media/`
(`…-narrated-dark.mp4`).

## What it teaches

1. **What is the problem?** An elliptic curve, `y² = x³ − x + 1`, and its rational
   points: the tangent at `(1, 1)` and a chord produce new ones, forty multiples pop
   up and the digits of their coordinates grow like a parabola (the canonical height).
   Mordell: finitely many generators; their number is the rank. Four curves of rank
   0, 1, 2, 3 are drawn with their Mordell-Weil lattices in their true shape (a ring
   of five points, a line, a plane lattice, a turning 3D lattice). Then Birch and
   Swinnerton-Dyer's experiment: the curve modulo 5, 7, 11, 13, and the product of
   `N_p / p` over the primes up to a million, which fans out by rank. Then the
   L-function near `s = 1` for the same four curves (it misses, crosses, touches,
   flattens through zero) and the statement: `rank E(ℚ) = ord_{s=1} L(E, s)`.
2. **Is the proof valid?** Page 1 of the paper (896 pages), with its Theorem 1.1
   lifted off the page; the Lean library as 14,694 cells (one per module of the
   proof), flooding green; the 48 independent checks (six statements, eight checks
   each). Then the Lean statement itself, written on 22 October 2026 by other people,
   whose two sides light up the lattice and the zero, and a timeline: statement,
   proof posted, checked by machine, not yet refereed, the prize's two years not
   started.
3. **How was it solved?** The two halves of the paper (pages 13 to 505, 506 to 888)
   and the bridge between them: the paper's weighted sum over prime powers `T_L`,
   which converges to the order of the zero only because of a Riemann hypothesis for
   `L(E, s)` (a 988-page companion paper), computed for the four curves, heading for
   0, 1, 2, 3. Points force zeros: the curve slides along itself (it is a circle
   group), a height changes like `m·t²`, and one array is added up by rows and by
   columns: `2m ≤ m + 𝒬`, and the mean of `𝒬` tends to the order of the zero. Zeros
   force points: the trace of the zero in the counts, a Gram matrix of rank `4r`, `r`
   perpendicular directions, each pinned to a rational point. Then the six papers the
   argument stands on, by page count: 2,901 pages.
4. **What would it change?** (said in the conditional: these corollaries are outside
   the Lean formalization.) Congruent numbers: Tunnell's test, swept over 1 to 40,
   whose converse half would become a theorem (the paper's Corollary 16.7). The rank
   would become computable: a lower bound from points and an upper bound from
   derivatives meet (Corollary 16.9), shown on the curve of rank 3. Two limits: the
   leading coefficient is still open in general; nothing here attacks elliptic-curve
   cryptography.
5. **So, is it solved?** The pictures come back in miniature, and the dial of the
   seven problems closes the film.

The storyboard (question, hero visual, motion per scene) is the docstring at the top
of `bsd.py`; the script is the `VO` table in the same file.

## Scenes

`Intro · Curve · Rank · Count · Conjecture · Paper · Statement · Bridge · Forward ·
Backward · Impact · Close · Outro`, each renderable alone; `full` stitches them.

## What is real, what is a model

Computed and asserted in `bake.py` (pure Python, NumPy, SciPy, one small C loop), and
kept in `facts.json`:

- `a_p` for every prime up to 1,000,000 for five curves (the hero `[0,0,0,−1,1]`,
  conductor 92, rank 1; and 11a3, 37a1, 389a1, 5077a1 of rank 0, 1, 2, 3), by direct
  counting; the product of `N_p / p` over the good primes; the paper's `T_L` (its
  page 5), which ends at 0.19, 1.06, 1.91, 2.73 for `e^L = 10⁶`, as its Corollary
  16.1 predicts (`r + 2(log(2π/√N) + γ)/L`).
- The L-functions on the real line (incomplete-gamma series). Conductor and sign are
  checked by the functional equation (the value is independent of the split point
  only for the right pair), and `L^(r)(1)` agrees with PARI's `ellanalyticrank` to
  1e-6: 0.253842, 0.306000, 1.518633, 10.391099.
- Canonical heights and Gram matrices of the generators (the lattices are drawn with
  these lengths and angles); regulators agree with the known 0.0511114, 0.152460,
  0.417144. The forty multiples of `(1, 1)` are exact fractions.
- The real points of the hero curve as a circle: the integral of `dx / 2y` from the
  point at infinity is additive (`kit.Flow`; `v(nP) = n·v(P)` reproduces `2P`, `3P`,
  `4P`, `6P` to 1e-7), so the slide of scene 8 is the actual translation by `(1, 1)`.
- Tunnell's counts for `n ≤ 80`, which reproduce OEIS A003273.

Real documents: `assets/paper_p1.jpg` (page 1), `assets/paper_thm.jpg` and
`paper_thm2.jpg` (Theorem 1.1 and its display) and `assets/paper_TL.jpg` (the formula
for `T_L`, page 5) are cut from the paper's PDF by `bake.py --fetch`; the Lean lines
are those of `lean/ComparatorChallenges/BSD.lean` (one line is broken in two to fit,
doc comments and the namespace lines are left out).

Drawings, not data: the 5 × 8 array of scene 8, the 18 × 18 Gram matrix of scene 9,
the zeros on the line `Re s = 1` of scene 7 and the ticks `ℓ₁ … ℓ₅` of scene 9 are
drawings of the objects the paper's sketch describes. The matrix is a projection
built to have exactly the spectrum the sketch states (`4r` eigenvalues equal to 1/4,
the others zero), and its bars are the eigenvalues of the matrix shown; it is not
computed from a curve. The two points the perpendicular directions are pinned to are
real: `P = (−1, 1)` and `−P − 3Q = (5/4, 5/8)` on 389a1, two independent rational
points whose directions in the Mordell-Weil lattice are 84.2° apart (`bake.py`).

## Sources (read on 21 December 2026)

- The paper: OpenAI, *On the Birch and Swinnerton-Dyer Conjecture for elliptic curves
  over ℚ*, December 19, 2026 edition, 896 pages,
  [github.com/openai/math](https://github.com/openai/math/tree/main/preprints/On-the-Birch-and-Swinnerton-Dyer-Conjecture-for-elliptic-curves-over-Q-December-19-2026)
  (commit of 20 Dec 2026, 00:51 UTC). Statement: Theorem 1.1; sketch of the proof:
  Section 1.3 (the film's scenes 7 to 9 paraphrase it); applications: Chapter 16.
  The five other papers the proof uses (its page 11), same repository: the Riemann
  hypothesis for elliptic curves over ℚ and their symmetric powers (988 pages),
  finiteness of Tate–Shafarevich groups (606), arithmetic tensor geometry (104,
  December 11), simultaneous adelic comparison (162, December 14), the extended
  Riemann hypothesis for Dedekind zeta functions (145, December 11): 2,901 pages with
  the paper itself. The repository's README says the
  manuscripts were "produced by an unnamed internal OpenAI model" and are "best
  understood as a form of raw research data".
- The Lean formalization: `lean/docs/386.md` (scope), `lean/ComparatorChallenges/BSD.lean`
  (the statement), Lean `v4.34.1`. The statement is the one of
  [Formal Conjectures](https://github.com/google-deepmind/formal-conjectures/blob/main/FormalConjectures/Millennium/BSD.lean):
  `def WeakBSD` and `theorem weakBSD` have had their present wording since the commit
  of 22 October 2026 (cf32a611, D. K. Angdinata), 58 days before the proof was posted.
  The corollaries of Chapter 16 (congruent numbers, computing the rank) are not part
  of the formalization.
- Checks: Andrew Sutherland (MIT), [Lean exports of OpenAI's proofs of weak BSD and
  related results](https://math.mit.edu/~drew/openai-bsd/): 48 of 48 checks passed
  (six statements, eight checks each), 14,694 modules and 2,088,968 lines behind the
  rank statement, axioms `propext`, `Classical.choice`, `Quot.sound`; and Jack
  McCarthy, [an independent build](https://jackmccarthy.org/bsd-check). Both say
  what a check does not: "A kernel checks that the export is a valid Lean
  environment; it does not say what the theorems state."
- Press and reference: Joseph Howlett, [Scientific American, 20 Dec 2026](https://www.scientificamerican.com/article/openai-solves-million-dollar-math-problem-the-birch-and-swinnerton-dyer-conjecture/);
  Wikipedia, [Millennium Prize Problems](https://en.wikipedia.org/wiki/Millennium_Prize_Problems)
  (the Clay rule: a qualifying publication, two years, general acceptance; the
  Navier–Stokes and Riemann claims of September and November 2026) and
  [Birch and Swinnerton-Dyer conjecture](https://en.wikipedia.org/wiki/Birch_and_Swinnerton-Dyer_conjecture).

**Status when the film was made**: the Lean proof compiles and passes independent
kernel checks; the written proof has not been refereed; the Clay Mathematics Institute
has not accepted it. The title is the user's; the narration says "posted a proof" and
ends on what is still missing. If the film is updated, re-check the status first.

## Runtime and what was checked

**8:18** (498.2 s, 1080p60, measured on `media/BirchSwinnertonDyer_1080p60-narrated.mp4`).
Narration: 40 lines, 1,227 words, Kokoro `af_heart` at speed 0.95, no music, -16 LUFS.
The video has one picture stream and one sound stream, and no subtitle file is written.

Checked by machine, not by ear: a speech recogniser (Whisper large-v3-turbo) hears the
script back, apart from numbers written as digits and the spelling of "Swinnerton";
each word is heard within 0.12 s of where it was placed (95 %); the 125 cues land a
median 0.30 s before their word. An independent reviewer read every line against the
paper, the repository and the check pages, and re-ran the bake: its findings changed
the film (the proof stands on six papers and 2,901 pages, not four and 2,594; the
bridge rests on a Riemann hypothesis; "two months before the proof was posted"
instead of "before the proof existed"; 48 checks are 8 checks on 6 statements; the
corollaries are said in the conditional; the points of scene 9 are real ones).
`./render.sh intro --check` flags two frames at the top edge: the rings that leave
the frame when the fourth orb lights up, on purpose.

The warm page was a second pass on the picture only (same day). The voice and every
timing are those of the first cut: each of the thirteen clips is as long as before to
the frame, `placement.json` came out identical, and the sound stream of the new file
is byte for byte the old one. Checked on the new picture: the edge scan on every scene,
one grid of nine frames per scene from the 1080p render, and 16 frames read at full
size. Reading
them found one fault the first cut already had: the Euler product of scene 4 was
broken over two lines (Pango's layout is about 24 units wide at the size the formulas
are drawn at; `kit.M` now lays a longer line out at half size). The motion check
(`tools/motioncheck.py`) gives 64 % of the running time moving, against 68 % for the
first cut measured the same way: the quiet stretches are the same ones.

## Render

```bash
./render.sh curve --quick --check          # one scene, fast layout pass + contact sheet
./render.sh full -q h                      # the film, 1080p60 (scene by scene)
~/.cache/manimx/venv/bin/python bake.py    # facts.json (15 s; the point counts are cached in data/)
~/.cache/manimx/venv/bin/python bake.py --fetch   # also the paper's page images (needs gh)
```

The voice (Kokoro `af_heart`, speed 0.95, local) follows the shared pipeline:
`tools/narration/cue_times.py`, `speak.py`, `cue_times.py`, render, `place.py`,
`listen.py`, each with this folder as argument. `narration/config.json` has
`"subtitles": false`: no `.srt` is written.
