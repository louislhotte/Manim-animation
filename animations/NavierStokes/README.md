# The Fluid That Breaks

OpenAI's Navier–Stokes blow-up, in 3D. A short, house-style Manim film built on
`manimx`, made to be narrated: the picture and the voice carry it, and each scene
keeps a single caption, its takeaway. Written for viewers with no fluid dynamics.

Three pictures run through the film: **the vortex** at the heart of the
construction (scenes 2 and 3), **the blow-up curve** (scenes 1 to 3) and **the
four answers Clay accepts** (scenes 1 and 5).

Runtime: **4:44** (284 s, measured on the stitched 1080p60 render), narration at 2.6 words per second: 18 lines, 638 words, none tight.

## The film, scene by scene

1. **The question.** The Navier–Stokes equation, term by term on the narrator's
   words (carried along, pressure, friction, outside force, incompressible). A chart
   of the highest speed in a fluid: one future stays bounded, the other shoots up to
   a wall at t = T. The four answers of the Clay problem: (A)/(B) always smooth with
   no force, (C)/(D) it can break, and those two allow a smooth outside force; the
   *f* of the equation lights up. *Can a smooth flow reach infinite speed in finite time?*
2. **The flow that breaks.** The paper's title and abstract ("starts from rest") and
   its Figure 1, then the vortex in 3D: strands spiral in near the middle plane
   (teal) and leave along the axis (amber); bright comets move at the model's own
   speed. A tracer spirals in, its speed gauge climbing (×2.5 by 1.2 core radii),
   then shoots up the axis. Time runs out: the core contracts, the speed chart
   shoots up while the core's energy falls to zero, a flash as t reaches 1.
   *A vortex tightens to a point: infinite speed at t = 1.*
3. **The catch: a force.** The equation solved for *f*: whatever is left over. Four
   term bars climb off the scale while their sum must stay small. The ring where the
   core meets the slower swirl outside glows red as the leftover there climbs without
   bound. Pulses: rings of arrows `a cos(m θ) (e_r + k e_θ)` that average to zero but
   carry spin outward (outward arrows lean forward, inward ones lean back), each
   growing then dying, finer each time. The red curve gives way to a bounded gold one.
   *The force stays smooth. The velocity blows up.*
4. **The machine.** 10,000 agents as a 100 × 100 grid lighting up, an hour clock
   from 1 to 5 September; 2.7 million messages, 130 billion output tokens, one
   166-page paper. About 600 Lean modules fill in over 17 hours. Then the same lemma
   in the paper (m + 4 derivatives of the input) and in the Lean code
   (`xJet (w.length + 5)`, m + 5, a weaker step); both routes end at Theorem 1.1,
   only the Lean one is machine-checked.
   *The computer checks the Lean. People still check the paper.*
5. **Is it cracked?** The four cards again: C and D badged "claimed 8 Sep" under the
   paper's own sentence claiming alternatives (C) and (D). The status: OpenAI will
   not claim the prize; the theorem is checked in Lean; the paper is not yet
   independently verified (and Clay's rules need publication, then general
   acceptance two years later). The credit dispute as a
   timeline (15 Aug, 22 Aug, 1–5 Sep, 7 Sep, 8 Sep) with OpenAI's denial. Then
   *f = 0* over a grey, dashed, generic swirl (the unforced claim is a different
   construction, so OpenAI's vortex is not reused): A and B "still open", and the
   20 November claim, unverified.
   *Forced: built and Lean-checked. Unforced: an open claim.*

Colour is a language: teal = the inward spiral, amber = the axial outflow and "it
can break" (and Buckmaster and Alpöge in the timeline), mint = "always smooth", red
= the leftover that blows up, gold = the smooth force, sky = OpenAI's system, green =
Lean.

## What is real, and what is drawn

- **The 3D vortex is a model**, not the paper's flow. The paper's leading profiles
  (E, U, Π) solve ODE/PDE systems with no closed form, and its own Figure 1 is a
  schematic. `flow.py` builds an axisymmetric field with swirl from a Stokes stream
  function, so it is exactly divergence-free (checked numerically at import), with
  the paper's core geometry (Section 2.1): inflow near the middle plane, outflow
  along the axis both ways, no swirl on the axis, swirl ~1/r outside the core.
  Strands are integrated streamlines (RK4); comets and the tracer move at the
  model's speed. Said on screen. Known simplifications against the paper: the model
  is symmetric (the paper's axial profile has a slight upward bias), has no radial
  outflow above and below the central region, and its inflow reaches the drawn edge
  (the paper's flow beyond the annulus only circles the axis, the "heat exterior").
- **Scaling laws** (Section 2.1, with τ = 1 − t, 0 < h < 1/100): radial length
  τ^½, axial length τ^(½−h), swirl and axial speed τ^−(½+h), core energy
  τ^(½−3h) → 0; the residual in the annulus ~ τ^−(3/2+h). The charts draw these with
  h = 1/200, constants omitted; `flow.py` asserts they are consistent with each
  other (energy = volume × speed², residual = speed / width²). The 3D picture
  exaggerates h (0.12) so the core visibly gets slender, as the paper's Figure 1 does.
- **Schematic, said on screen:** scene 1's two futures; in scene 3 the f bar and the
  gold curve (illustrative). The grey bars and the red curve follow the scaling laws.
- **Screenshots** of the paper (title and abstract, Figure 1, the sentence that
  claims alternatives C and D) are cropped from pages 1 and 4 of the PDF.

## Sources

- OpenAI, *Finite time blowup for Navier–Stokes*, 8 Sep 2026 (166 pages, a preprint),
  https://cdn.openai.com/pdf/32d9f210-8b73-45e0-91bc-82a30aef8a9a/navier-stokes.pdf
  : Theorem 1.1 (force in C_c^∞, zero initial velocity, bounded energy, unbounded
  velocity as t → 1; establishes alternatives (C) and (D), Corollary 10.6),
  Sections 2 and 3, Figures 1 to 6; Lemma 8.6 and eq. (8.19), p. 95.
- C. Fefferman, *Existence and smoothness of the Navier–Stokes equation*, Clay
  Mathematics Institute (2000): a proof of any one of statements (A) to (D); (A)
  and (B) have no force, (C) and (D) allow a smooth external force with decay bounds.
- The run: TNW, 9 Sep 2026 (roughly 10,000 concurrent agents, 1 to 5 September,
  about 88 hours, 2.7 million messages, 130 billion output tokens, an internal system
  and not GPT-6 Astra; a further 17 hours of Lean formalisation with GPT-6 Astra;
  OpenAI "does not intend to claim the Millennium Prize"); Wikipedia, *Navier–Stokes
  priority controversy*; Scientific American, 22 Oct 2026.
- Lean: https://github.com/openai/NavierStokesAndEuler; its size (about 230,000
  lines in about 600 modules, Lean 4 and Mathlib) from
  https://github.com/jae-63/navier-stokes-blueprint.
- A. Bastounis, F. Circelli, A. C. Hansen, *Navier–Stokes lost in translation*,
  arXiv:2610.08144 (6 Oct 2026): the Lean `norm_derivativeWord_inverse_le` assumes
  `xJet (w.length + 5)` where the paper's (8.19) uses m + 4 derivatives, a strictly
  weaker estimate; the Lean proves the theorem but not the paper's argument. The
  authors make no claim about the correctness of the paper's proof.
- The credit dispute: Buckmaster and Alpöge's forced Euler blow-up (15 Aug 2026,
  Lean-checked 22 Aug, posted 7 Sep); Buckmaster suspects their work reached
  OpenAI, possibly through his Codex use; OpenAI: no user input after 3 July 2026
  could have influenced the results (Scientific American; Wikipedia).
- Clay's rules for the prize: publication in a qualifying outlet, at least two
  years since publication, and general acceptance.
- Status (29 Nov 2026): Wikipedia, *Navier–Stokes existence and smoothness* (not
  independently verified; the problem with no force remains unsolved); TNW, 21 Nov
  2026 (Buckmaster and Alpöge's unforced Navier–Stokes claim of 20 Nov, 79 pages
  with Lean files; incomplete, unconfirmed).

An independent review checked every narration line and on-screen claim against these
sources before the final render; its corrections (the force in the intro, one
consistent verification status, "posted" not "published", the credit dispute, a
generic swirl for the unforced claim, "slower swirl" not "calm", and others) are in.

## Narration

The narration sits in `navier_stokes.py`, one `vo = (...)` per beat, next to the
cues it drives.

Pronunciation, for a narrator or a speech engine (check by ear): *Navier* nav-YAY
(/nævˈjeɪ/), *Euler* OY-ler (/ˈɔɪlɚ/), *Alpöge* AL-puh-gay (/ˈælpəɡeɪ/), *GPT-6
Astra* "G P T six Astra"; *Navier–Stokes* is said with no pause at the dash. For
Kokoro, these can go in as inline phoneme overrides (`[Euler](/ˈɔɪlɚ/)`). After a real-pace render with `MX_TRACE_DIR`,
`python tools/voiceover.py animations/NavierStokes --trace <dir> -q h` writes
`VOICEOVER.md` (timecodes, room per line, words) and `voiceover.srt`.

## Render

```bash
./render.sh flow --quick --check            # layout pass + edge scan
MX_TRACE_DIR=media/trace ./render.sh        # whole film, real pace, 480p, with the trace
./render.sh full -q h                       # final 1080p60 (slow: run in background)
```

Pacing: `NS_WPS` (the narrator's words per second, default 2.6), `NS_QUICK=1` /
`--quick` (collapse holds).
