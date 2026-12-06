# VP vs VNP

The permanent, the determinant, and a sign. A short, house-style Manim film built
on `manimx`, made to be narrated: the picture and the voice carry it, and each
scene keeps a single caption, its takeaway. Written for curious viewers with
school algebra. It ends on the two proofs that VP ≠ VNP claimed on
23 November 2026, and on what has and has not been checked.

One picture runs through the film: **the square 1 2 3 / 2 5 3 / 1 4 2 and its six
picks** (one entry in every row and every column). It is in scenes 1 to 4, and
the Lean definition of the permanent in scene 5 is drawn beside the same picks.

## The film, scene by scene

1. **Two sums, one sign.** The square; choosing an entry uses up its row and its
   column, and there are six ways to choose. Each pick flies out as a small grid,
   its product appears (10, 6, 24, 12, 8, 15), and the six products pour into the
   permanent: 75. The determinant takes the same products and subtracts three of
   them: 5. *Same six products. Only the signs differ.*
2. **A shortcut.** Row 2 − 2 × row 1, row 3 − row 1, row 3 − 2 × row 2: every
   product changes, the determinant stays 5, the permanent goes 75, −13, −7, 5.
   The square becomes a triangle, five products are zero and the determinant is
   the diagonal. Then the cost: elimination about n³ steps, Ryser's formula
   (1963) more than 2ⁿ; at n = 50, 125,000 against more than 10¹⁵ (2⁵⁰ =
   1,125,899,906,842,624). *The determinant has a shortcut. The permanent has
   none known.*
3. **Valiant's question.** A real 14-operation arithmetic circuit (expansion along
   the first row) fed with the square: values flow gate by gate to 5. Its four −1
   weights become +1 and the same circuit gives 75; the narration says why that is
   no shortcut (this kind of circuit is slow; the fast determinant circuits we know
   rely on the minus signs to cancel terms, and flipped they do not give the
   permanent). VP: the powers of n on a circuit-size chart, the determinant (about
   n⁴ without division, Berkowitz) on one of them. VNP: a sum of easy terms, the
   picks of a 3 × 3, 4 × 4 and 5 × 5 square (6, 24, 120). Valiant: over the usual
   numbers the permanent is the hardest family in VNP (the Hamiltonian cycle and
   clique polynomials, and every other VNP family, reduce to it); the best known
   circuits for it, about n · 2ⁿ (Ryser), climb past every power of n. *Valiant's
   conjecture: VP is not VNP.*
4. **A permanent in disguise.** perm [a b; c d] = det [a −b; c d]. For 3 × 3 no
   choice of signs works: every entry sits in two picks, so a flip changes two
   signs at once and the number of minus signs stays odd (3, 3, 1, 3, 5 on
   screen; 1, 3 or 5 over all 512 patterns). Grenet's 7 × 7 square of the nine
   letters, ones and zeros; with the square's numbers its determinant is 75, the
   permanent; no smaller square works with real or complex numbers (Alper, Bogart,
   Velasco). The same construction for 4 × 4 and 5 × 5 (15 × 15, 31 × 31). *If
   VP ≠ VNP, the smallest such square outgrows every power of n.*
5. **November 2026.** The first pages of the two papers posted on 23 November 2026:
   *VP ≠ VNP over every field* (Claude, Anthropic; 70 pages) and *VP and VNP are
   different* (OpenAI). Anthropic's bound over the reals (and every field where
   1 + 1 ≠ 0), more than m^(c (log₂ m)^(1/3)) gates for some fixed c > 0 and every
   large m, drawn as the power of m it forces: a curve that climbs past m², m³,
   m⁵, m¹⁰, above m² log m, beyond which nothing had been proven before. The Lean
   definitions of `perm` and `Separation` from `Statement.lean`. What is checked:
   Lean accepts the proof of that statement (Anthropic's report); whether the
   statement means Valiant's conjecture was judged by AI readers only; no human
   mathematician has checked the proof (Anthropic), and no independent check had
   been published by 28 November 2026. *Claimed and machine-checked. No human
   check published yet.* Then the six signed picks come back, and "P vs NP:
   still open".

Colour is an identity: amber is the permanent, sky blue the determinant, gold the
entries of a pick (and the claim of scene 5), lilac a minus sign, mint an entry
used as a variable inside a bigger square.

## What is real, and what is drawn

`data.py` computes every number on screen and asserts it at import (every render
runs it).

- **The square** was chosen so that elimination stays in whole numbers. Its six
  products, its permanent (75) and determinant (5) are computed term by term and
  by exact elimination.
- **Elimination**: the three row operations shown; the determinant is checked to
  stay 5 after each, the permanent to go 75, −13, −7, 5; five products of the
  triangle are zero.
- **Costs** (scene 2): n³ for elimination (an order of magnitude: Gaussian
  elimination uses about ⅔ n³ arithmetic operations, with division), 2ⁿ for
  Ryser's formula (it sums 2ⁿ − 1 terms, each a product of n sums: "more than 2ⁿ"
  is a floor). At n = 50 the label says "more than 10¹⁵" (2⁵⁰ = 1.13 × 10¹⁵).
  Faster algorithms exist only for special cases (e.g. bounded integer entries),
  hence "nothing much faster is known".
- **Circuit sizes** (scene 3): the determinant about n⁴ (division-free, Berkowitz
  1984), the permanent about n · 2ⁿ (Ryser's formula as a circuit), against the
  powers n², n⁴, …, n¹⁰. Orders of growth, not measured circuits.
- **The circuit** is the expansion along the first row, a(ei − fh) − b(di − fg) +
  c(dh − eg): six products of two entries, three differences, three products, two
  sums: 14 operations, each subtraction drawn as an addition with weight −1 on a
  wire. Run on the square it gives 5; with every weight +1 it gives 75 (both
  checked). The paper's count also counts inputs and constants as gates; the
  film says "operations" to avoid that clash.
- **Sign patterns**: all 2⁹ = 512 sign patterns on a 3 × 3 square are tried;
  the number of determinant terms with the wrong sign is 1, 3 or 5, never 0. The
  reason the film gives (each entry is in exactly two of the six picks) is
  asserted too. The 2 × 2 identity is checked on a grid of integers.
- **Grenet's squares** (`grenet()`): vertices are the sets of columns already
  used, picking column j for the next row goes from S to S ∪ {j}, and the
  determinant of the square indexed by the sets (rows: all but the full set;
  columns: all but the empty set; 1 where row and column are the same set) is
  the permanent. Checked exactly on random integer matrices for n = 2 to 5; the
  7 × 7 needs only 0, 1 and the nine letters, and its determinant on the motif
  is 75. For n = 2 and 4 the constants come out as −1 (the key of scene 4 says
  "1 or −1").
- **The papers**: `assets/anthropic_abstract.jpg` and
  `assets/openai_abstract.jpg` are crops of the first page of each PDF, as
  posted (rendered with `pdftoppm` at 220 dpi).
- **The Lean statement**: `perm` and `Separation` copied from `Statement.lean`
  of `anthropics/formal-math` (folder `vp-vnp`), token for token, with the long
  lines wrapped. The paper prints the same file in its Section 3. The file is 98
  lines on GitHub (93 printed in the paper, without its licence header): the
  film says "~100 lines".

Drawn for the film: the claimed curve of scene 5 uses c = 1 (the paper proves that
some constant c > 0 exists and does not print it), said on screen; the x axis of
that chart is log₂ m on a log scale, so its ticks read m = 2¹⁰, 2¹⁰⁰, 2¹⁰⁰⁰.

## The claims of scene 5, as of 28 November 2026

- **Anthropic**: *VP ≠ VNP over every field*, author line "Claude, Anthropic",
  70 pages, posted with its Lean 4 formalization in
  github.com/anthropics/formal-math (folder `vp-vnp`, merged 23 Nov 2026). Its
  Theorem 1.1: there is an absolute constant c > 0 such that, for every
  characteristic p and every large enough m, every circuit for the Hamiltonian
  cycle polynomial, and for the permanent if p ≠ 2, has more than
  m^(c (log₂ m)^(1/3)) gates; also for approximating (border) circuits. Hence
  VP ≠ VNP over every field. The abstract says the result was discovered by an
  internal research Claude model; the README: "no human mathematician has checked
  the proof" and "Lean checks the proofs, but no machine checks that this file
  says what is claimed"; Appendix Q: "Whether the statements say what is meant was
  judged only by AI readers." Lean's kernel and the independent checker nanoda
  accepted the proofs (Comparator), as the paper reports. The paper says it does
  not settle P vs NP.
- **OpenAI**: *VP and VNP are different*, author line "OpenAI", posted the same day
  in github.com/openai/math; a border-circuit lower bound exp(Ω((log n)^(5/4))) for
  an explicit VNP family over every field, and for the permanent outside
  characteristic two; a Lean proof of the exact separation. OpenAI's notes say the
  result was obtained on 6 November 2026.
- **Status**: no independent check of either proof, positive or negative, had been
  published by 28 November 2026 (searched: the two repositories, Scott Aaronson's
  and Lance Fortnow's blogs, Wikipedia's page, news reports).

If this changes (a check, an error, a correction), the narration of scene 5
(`V["c5"]`) and its status line must change with it.

## Scenes

`Intro · Signs · Shortcut · Valiant · Disguise · Claim · Outro`, each renderable
alone; `./render.sh` stitches them.

## Render

```bash
./render.sh disguise --quick --check   # layout pass + edge scan + contact sheet
./render.sh                            # whole film, 480p
./render.sh full -q h                  # final 1080p60 (slow: run in background)
```

Pacing: a narrator at `VP_WPS` words a second (default 2.6, the speed of the repo's
text-to-speech takes), counting "VP" as two words and "VNP" and "OpenAI" as three
(`spoken()`); years are written out as they are said. `VP_QUICK=1` / `--quick`
collapses the holds. If the film is voiced with Kokoro, re-cut it to the measured
voice as for `animations/DunningKruger`, and spell the letters of scene 4
("a d plus b c", "a, minus b, c, d") so they are read as letter names.

## Narration

Every beat starts with the line the narrator says (`V` in the film), and the
picture changes on the narrator's words (`cue`). For the timed script:

```bash
MX_TRACE_DIR=$PWD/media/trace ./render.sh full
python ../../tools/voiceover.py . -q l     # -> VOICEOVER.md and voiceover.srt
```

**Measured runtime:** 5:05 (305.7 s, 1080p60, `media/VPvsVNP_1080p60.mp4`), 26
narration lines, 652 words, none tight at 2.6 words a second. Intro and outro cards:
25.5 s. The 480p real-pace pass moves 60 to 78 % of the time in every scene, with
no still stretch over 3 s.

**Checks run:** `data.py` asserts at every render; edge scan clean on the HD film;
`tools/lint_film.py` clean; cue sheets read for every scene; full-size HD frames
read at the end of every beat; an independent review of every claim (two passes:
film and script) with all its points fixed.

## Sources

- L. G. Valiant, *Completeness classes in algebra*, STOC 1979, 249–261.
- L. G. Valiant, *The complexity of computing the permanent*, Theoret. Comput. Sci. 8 (1979).
- H. J. Ryser, *Combinatorial Mathematics*, Carus Mathematical Monographs 14, 1963.
- G. Pólya, Aufgabe 424, Arch. Math. Phys. 20 (1913) (can signs turn a permanent
  into a determinant?); G. Szegő, Lösung, Arch. Math. Phys. 21 (1913) (not for
  n ≥ 3).
- S. J. Berkowitz, *On computing the determinant in small parallel time using a
  small number of processors*, Inform. Process. Lett. 18 (1984).
- B. Grenet, *An upper bound for the permanent versus determinant problem*, 2011
  (determinantal complexity of perm_n at most 2ⁿ − 1).
- J. Alper, T. Bogart, M. Velasco, *A lower bound for the determinantal complexity
  of a hypersurface*, Found. Comput. Math. 17 (2017) (dc(perm₃) = 7).
- T. Mignon, N. Ressayre, *A quadratic bound for the determinant and permanent
  problem*, IMRN 2004 (dc(perm_n) ≥ n²/2).
- W. Baur, V. Strassen, *The complexity of partial derivatives*, Theoret. Comput.
  Sci. 22 (1983): Ω(n log d) for explicit polynomials, from which the Anthropic
  paper concludes that "no lower bound of larger order than m² log m was known"
  for the permanent (scene 5 says "no one had proven more than about m² log m").
- P. Bürgisser, *Cook's versus Valiant's hypothesis*, Theoret. Comput. Sci. 235 (2000).
- Claude (Anthropic), *VP ≠ VNP over every field*, 23 Nov 2026,
  github.com/anthropics/formal-math/tree/main/vp-vnp (paper.pdf, Statement.lean, README).
- OpenAI, *VP and VNP are different*, 23 Nov 2026,
  github.com/openai/math/tree/main/preprints/VP-and-VNP-are-different-November-23-2026.
- L. Fortnow, *VP ≠ VNP*, Computational Complexity blog, 24 Nov 2026.
- S. Aaronson, Shtetl-Optimized, posts of 24, 25 and 27 Nov 2026.
- *VP vs. VNP problem*, Wikipedia (as edited 28 Nov 2026).
