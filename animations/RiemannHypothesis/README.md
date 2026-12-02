# The Riemann Hypothesis

Primes, zeros, and one line. A short, house-style Manim film built on `manimx`,
made to be narrated: the picture and the voice carry it, and each scene keeps a
single caption, its takeaway. Written for viewers with no mathematics beyond
school.

Two pictures run through the film: **the prime staircase** (scenes 1 and 4) and
**the line at ½ with its zeros** (scenes 3 to 5).

## The film, scene by scene

1. **The primes.** The numbers 1 to 100; the primes light up (2, 3, 5, 7, 11). A
   cursor counts through the grid while the prime staircase climbs in step: 25
   steps below 100, at uneven gaps (71 to 73, 89 to 97). Zoom out to a million and
   the steps melt into a curve; Gauss's curve li(x) lies on it, off by 130 out of
   78,498. An inset shows the real steps between 999,700 and 1,000,000.
   *Up close, they look random. From far away, a smooth curve.*
2. **The zeta function.** Riemann's 1859 paper; ζ(s) = 1 + 1/2ˢ + 1/3ˢ + ⋯ written
   term by term. At s = 2 a bar adds 1, ¼, ⅑, … and its counter settles on 1.6449.
   A second bar multiplies one factor per prime (4/3 × 9/8 × 25/24 × ⋯) and lands
   on the same gold mark, π²/6. *Euler: zeta is built from the primes.*
3. **The zeros.** The sum only works for some s; Riemann extended zeta to the whole
   plane (every point but 1, marked with a cross). Two planes, what goes in and what
   comes out: a probe circles s = 2 and its image loops on the right. The easy zeros
   −2, −4, −6 land on 0.
   The plane stretches upward to height 52 (heights squeezed 5.7×, said on screen),
   the band 0 < Re < 1 and the line at ½ appear, and the probe walks up the line:
   the real curve ζ(½ + it) loops through 0 at 14.13, 21.02, 25.01, … ten times
   below 50, and counting every zero in the band below 50 gives exactly those ten.
   *Every zero in the band, up to height 50, sits on the line.*
4. **The hypothesis.** The column of the first 100 zeros. Riemann's explicit
   formula rebuilds the prime staircase from a smooth curve plus one wave per zero;
   each zero lights up as its wave is added (1, 10, 100 zeros). Then the first
   zero's wave against the same zero moved to real part 0.8 (a what-if): it grows
   16 times bigger by x = 10,000. *On the line, the waves grow as slowly as they can.*
5. **A proof, checked by machine.** A timeline 1859 → 1900 (Hilbert) → 2000 (Clay)
   → 2026. More than twelve trillion zeros checked by computer (Platt & Trudgian),
   and the line still open above. Mathlib's definition of `RiemannHypothesis`, each
   clause lit with its picture; the proof announced on 20 Nov 2026 (Levent Alpöge,
   an Anthropic mathematician working with Claude), certified on 21 Nov by the Lean
   FRO and the Mathlib Initiative (checked by Lean's kernel, con-leche, con-ron and
   other checkers), and, as of 28 Nov, not yet refereed, with no complete
   human-readable proof.
   *Verified by machine. Understanding it comes next.*

Colour is an identity: gold is a prime (and the staircase), mint a zero, lilac the
line at ½, sky blue what zeta gives back and the smooth curves, amber the point
fed to zeta, red the hypothetical zero off the line.

## What is real, and what is drawn

Everything on screen is computed; `data.py` checks it at every render.

- **Primes**: a sieve to one million. π(100) = 25, π(10⁶) = 78,498.
- **Gauss's curve**: li(x) = Ei(ln x) (scipy); li(10⁶) = 78,627.5, so 78,628 on
  screen and "off by 130". Gauss describes his teenage guess in a letter to Encke
  (24 December 1849).
- **ζ(2)**: Euler's sum to 100,000 terms and Euler's product over the first 5,000
  primes both print 1.6449; π²/6 = 1.644934.
- **ζ and its zeros** (`bake.py`, mpmath at 20 digits, stored in `data/zeta.json`):
  ζ(½ + it) for 0 ≤ t ≤ 52 in steps of 0.01, ζ on the circle |s − 2| = ½, and the
  first 100 zeros, checked against Odlyzko's published table (first ten to 1e-9).
  The plotted curve passes within 0.02 of 0 at each of the ten zeros below 50.
- **Riemann's explicit formula** (`data/waves.npz`): Riemann's own form,
  π(x) = Σ μ(n)/n · J(x^{1/n}) with J(y) = li(y) − Σ_ρ li(y^ρ) − ln 2 + ∫_y^∞ dt / (t(t²−1) ln t),
  li(y^ρ) = Ei(ρ ln y), each zero pair adding −2 Re Ei(ρ ln y). Computed on 2,000
  points for 2 ≤ x ≤ 100 with the first 100 real zeros. Against the real staircase
  the mean gap falls from 0.33 (no zeros) to 0.20 (10), 0.14 (30) and 0.07 (100);
  away from the jumps it stays under 0.32. (The smoother "R(x) minus a sum over
  zeros" form was tried and dropped: with 100 zeros it fits worse at small x.)
- **The what-if wave** (scene 4): −2 Re Ei(ρ ln x) for ρ = ½ + 14.1347i (the first
  zero) and for the same height at real part 0.8. The second zero does not exist;
  it shows what the hypothesis rules out. Largest swing up to x = 10,000: 1.5
  against 24.1.
- **Twelve trillion**: Platt & Trudgian, *The Riemann hypothesis is true up to
  3·10¹²*, Bull. London Math. Soc. 53 (2021), arXiv:2004.09765. Their Theorem 1:
  the lowest 12,363,153,437,138 non-trivial zeros (up to height 3,000,175,332,800)
  lie on the line. The counter ends on that number; `data.py` checks it against
  the Riemann–von Mangoldt count.
- **The Lean statement**: Mathlib's `RiemannHypothesis`
  (`Mathlib/NumberTheory/LSeries/RiemannZeta.lean`), copied token for token, wrapped
  over three lines. `theorem riemannHypothesis : RiemannHypothesis` is the headline
  theorem of Alpöge's archive as listed by the riemann-rev reading aid.
- **The proof**: announced by Levent Alpöge, an Anthropic mathematician, on
  20 Nov 2026, found with Claude; 175,187 Lean files, about 17 million lines (the
  original; shorter rewrites followed from 25 Nov). On 21 Nov 2026 the Lean FRO and
  the Mathlib Initiative certified "that both the statement and the proof of the
  Riemann Hypothesis are correct", after checks by Lean's official kernel,
  `con-leche`, `con-ron` and several independent third-party checkers. As of
  28 Nov 2026 it is "announced, machine-checked, not yet refereed" (riemann-rev),
  and no complete human-readable account has been published (Wikipedia). The proof
  also covers the generalized hypothesis for Dirichlet L-functions; the film does
  not go there.

Drawn for the film: the tall plane of scene 3 squeezes heights 5.7× (said on
screen); the column of scenes 4 and 5 squeezes them further; the "filling" of the
column in scene 5 stands for zeros too dense to draw one by one.

## Scenes

`Intro · Primes · Zeta · Zeros · Hypothesis · Proof · Outro`, each renderable
alone; `./render.sh` stitches them.

## Render

```bash
./render.sh zeros --quick --check   # layout pass + edge scan + contact sheet
./render.sh                         # whole film, 480p
./render.sh full -q h               # final 1080p60 (slow: run in background)
```

The values of ζ are baked once by `bake.py`, which needs mpmath (the render venv
has none): `~/docs/mlx-audio/.venv/bin/python -I bake.py`.

Pacing: a narrator at `RH_WPS` words a second (default 2.6, the speed of the
repo's text-to-speech takes); `RH_QUICK=1` / `--quick` collapses the holds.

## Narration

Every beat starts with the line the narrator says (`V` in the film), and the
picture changes on the narrator's words (`cue`). For the timed script:

```bash
MX_TRACE_DIR=$PWD/media/trace ./render.sh full
python ../../tools/voiceover.py . -q l     # -> VOICEOVER.md and voiceover.srt
```

**Measured runtime:** 4:17 (257.9 s, 1080p60, `media/RiemannHypothesis_1080p60.mp4`), 23 narration lines, 561 words, none tight at 2.6 words a second. Intro and outro cards: 25.6 s.

## Sources

- B. Riemann, *Ueber die Anzahl der Primzahlen unter einer gegebenen Grösse*,
  Monatsberichte der Berliner Akademie, 1859.
- L. Euler, *Variae observationes circa series infinitas*, 1737 (the product formula).
- C. F. Gauss, letter to J. F. Encke, 24 December 1849.
- A. Odlyzko, tables of zeros of the Riemann zeta function.
- D. Platt, T. Trudgian, *The Riemann hypothesis is true up to 3·10¹²*, Bull. LMS 53
  (2021), arXiv:2004.09765.
- Mathlib, `Mathlib/NumberTheory/LSeries/RiemannZeta.lean`, `RiemannHypothesis`.
- Lean FRO and Mathlib Initiative, joint statement on the Lean verification of the
  Riemann Hypothesis, leanprover-community.github.io/blog, 21 Nov 2026.
- *Alpöge's proof of the Riemann hypothesis*, Wikipedia (as of 28 Nov 2026).
- M. Rubinstein, *Alpöge/Claude proof of the Generalized Riemann Hypothesis*,
  math.uwaterloo.ca/~mrubinst/alpoge_claude_grh (verification reports, 21–26 Nov 2026).
- riemann-rev, a status dashboard and map of the formal proof, github.com/nasqret/riemann-rev.
