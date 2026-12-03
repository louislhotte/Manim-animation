# AlphaFold

From a string of letters to the shape of a protein. A short, narrated, house-style
Manim film built on `manimx`, about what AlphaFold does and how, told through **one
real protein** from start to finish: CASP14 target **T1049**, the receptor-binding tip
of the adhesin MrpH of *Proteus mirabilis*, a bacterium behind many
catheter-associated urinary tract infections. Its fold had never been seen before
2020, and AlphaFold2 predicted it blind.

The film has a voice: a text-to-speech model that runs on this machine reads the
narration, and the film is cut to it (see [The voice](#the-voice)). Each scene keeps
one caption, its takeaway; the rest is pictures and data.

## What it teaches, scene by scene

1. **A chain that folds.** The 134 letters of T1049 become a chain of beads. Four
   of its amino acids, in ball and stick from the crystal: the same backbone, their
   own side chains. The chain folds into the crystal structure and turns into a
   cartoon (helices, strands). A loupe opens on the pocket where three histidines
   hold a zinc atom, which the bacteria need to build biofilms.
   *The sequence sets the shape. The shape does the job.*
2. **Why it was hard.** The chain thrashes through random shapes beside
   3 × 3 × ... × 3 = 3¹³⁴ ≈ 10⁶⁴. Then a grid of 1,110 squares: one structure
   measured for every 1,110 proteins known only as letters.
3. **Inside AlphaFold.** An alignment of T1049 with 292 relatives (one search,
   run today). At positions 48, 50 and 93, 198 relatives have three histidines and
   28 have none: they change together, and they hold the zinc. A table of every
   pair of amino acids: the film's own coevolution map turns, while 48 layers light
   up, into the map of which pairs sit close in AlphaFold2's model; then 134
   triangles (each residue's three backbone atoms) leave one point and land in
   eight steps. *From relatives, to pairs, to a shape.*
4. **The blind test.** What the groups were given (the letters) and CASP14's
   timeline for T1049 (released 9 June 2020, predictions closed 30 June, structure
   released 19 August); AlphaFold2's model laid over the crystal (backbone RMSD
   0.91 Å, the loose five-residue tail aside); the 111 groups' scores, ranked; the
   median backbone error over all of CASP14 next to a carbon atom, to scale.
   *Blind test: 93 out of 100. The next best: 71.*
5. **What changed.** The grid of scene 2 turns blue (214 million predictions in
   AlphaFold DB, 2022); the 2024 Nobel Prize in Chemistry; the model, turning,
   breathing a little ("proteins move").
   *From a string of letters to a shape, in minutes.*

Visual conventions: helix lilac, strand gold, loop grey-blue (Jmol's colours);
AlphaFold sky blue, the measured structure light grey, amber where the prediction is
off; in the alignment, each cell is the colour of its amino acid's kind (oily amber,
polar mint, positive blue, negative rose), and histidine turns gold.

## What is real, and what is drawn

**Real** (every number is computed by `data/bake.py` from `data/raw/`, and asserted):

- The protein, its letters, its crystal structure and its zinc site: PDB **6Y4F**
  (X-ray, 1.75 Å; residues 25-158 = the 134 residues CASP scored, T1049-D1). Zinc
  ligands His 72, 74, 117 in the PDB's numbering = 48, 50, 93 in the film's.
- The four amino acids in ball and stick (Gly 11, Ser 1, Lys 49, Trp 25): their atoms
  in the crystal, each turned so the backbones line up.
- AlphaFold's prediction: **AlphaFold2's model 1 for T1049 as submitted to CASP14**
  (group 427, `T1049TS427_1`), not a later re-run. Laid over the crystal by the
  superposition that brings most residues within 4 Å. Over the 129 residues before
  the tail, the two are 0.91 Å apart (C-alpha RMSD after superposition); the last
  five residues are 7 to 28 Å off.
- The score: CASP14's official GDT_TS for T1049-D1, model 1 of each of the 111
  groups: AlphaFold2 93.10, next best 71.27 (six groups tie there, BAKER among
  them). `bake.py` recomputes AlphaFold2's GDT_TS from the two structures with an
  LGA-style search and gets 92.72.
- The alignment: what the ColabFold MMseqs2 server returns for the 134 residues
  (UniRef30 plus environmental sequences): 292 relatives, the kind of input
  AlphaFold reads (AlphaFold2's own CASP14 alignment is not public). Of the 232
  relatives that cover all three zinc positions, 198 have histidine at all three,
  28 at none, 6 at some; 60 more have a gap at one of them. The map of clues is
  the mutual information between columns (sequence weights at 80 % identity,
  average-product correction); its top 26 pairs are in contact 35 % of the time,
  against 4.4 % for random pairs.
- The map of which pairs sit close: C-alpha distances in AlphaFold2's model.
  (In AlphaFold2, the 48 Evoformer layers refine this pair table together with the
  alignment, and the structure module reads both; the film shows the table's end
  state as distances.)
- The triangles: the backbone frames (N, C-alpha, C) of AlphaFold2's model, built as
  AlphaFold builds them; drawn 2× larger than life (they are 2.5 Å across).
- 3¹³⁴ = 10^63.9 (Levinthal's argument with three shapes per amino acid).
- 193,368 PDB entries released by 28 July 2022 (RCSB search, counted on 29 Nov 2026)
  and 214,684,311 predictions in AlphaFold DB (EMBL-EBI, 28 July 2022): 1 to 1,110.
- From Jumper et al. 2021: median backbone error at CASP14 0.96 Å (r.m.s.d.95:
  the best-fitting 95 % of residues) against 2.8 Å for the next best method; "the
  width of a carbon atom is approximately 1.4 Å" (the paper's comparison; a carbon
  atom's van der Waals width is larger); 48 Evoformer blocks; 8 structure-module
  blocks; every residue starting at the origin.
- CASP14's target list: T1049 released 9 June 2020, human predictions due 30 June;
  6Y4F released by the PDB on 19 August 2020. The 111 groups include automated
  servers and several groups from the same labs.

**Drawn for the film** (each scene says so in its bottom line):

- The folding path of scene 1 and the thrashing of scene 2 move a real chain (every
  link stays 3.8 Å, `fold.py`), but the path is not a simulation: nature's path for
  this protein is not known, and AlphaFold does not predict one.
- The clue map is computed for the film (mutual information, above): AlphaFold
  computes no such map, it learns its own use of the alignment. The 48 layers
  turning it into the map of close pairs, and the eight steps of the triangles,
  are drawn: only the end points are real (the alignment's statistics at one end,
  AlphaFold2's model at the other).
- The breathing of the model in scene 5 ("proteins move") is illustrative.

## Scenes

`Intro · Protein · Problem · Inside · Test · Impact · Outro`, each renderable alone;
`./render.sh --stitch` joins them.

## Render

```bash
~/.cache/manimx/venv/bin/python data/bake.py   # the numbers (seconds); asserts the facts
./render.sh protein --quick --check            # layout pass
MX_TRACE_DIR=$PWD/media/trace ./render.sh --stitch -q h   # the film, 1080p60, silent
```

Pacing knobs: `AF_VOICE=0` (ignore the recorded voice, pace for a reader at
`AF_WPS` words a second, default 2.6), `AF_QUICK=1` / `--quick`. `manim.cfg` switches
Manim's cache off: the molecules turn on a clock the cache does not see.

**Measured runtime:** 3 min 17 s (196.6 s at 1080p60): intro 14.0, Protein 37.8,
Problem 22.4, Inside 48.4, Test 37.5, Impact 24.8, outro 11.7. 18 narrated lines,
391 words. Each scene moves 79 to 98 % of the time (`tools/motioncheck.py`), with no
still stretch of 2 s or more.

## The voice

`media/AlphaFold_1080p60-narrated.mp4` is the film with its narration, and
`AlphaFold_1080p60-narrated.srt` what is said and when.

The voice is Kokoro (82M parameters, voice `af_heart`, speed 0.95), run locally by
[mlx-audio](https://github.com/Blaizzy/mlx-audio): nothing is sent to a service.
The film is cut to the voice: `narration/voice.json` holds how long each line takes
and when each word starts, and the film follows it (`manimx.load_voice`): a beat
lasts as long as its line, and `cue("phrase")` waits for the phrase as it is said.

The steps are the shared tools in `tools/narration/` (settings in
`narration/config.json`):

```bash
VOICE_PY=~/docs/mlx-audio/.venv/bin/python   # mlx-audio, Kokoro-82M-bf16 and whisper-large-v3-turbo in the HF cache
MANIM_PY=~/.cache/manimx/venv/bin/python

$MANIM_PY ../../tools/narration/cue_times.py .   # the lines, and when each picture lands
$VOICE_PY ../../tools/narration/speak.py .       # says them: takes, and voice.json
$MANIM_PY ../../tools/narration/cue_times.py .   # again: the film now follows voice.json
MX_TRACE_DIR=$PWD/media/trace ./render.sh --stitch -q h
$MANIM_PY ../../tools/narration/place.py .       # the voice under the pictures: narrated .mp4 and .srt
$VOICE_PY ../../tools/narration/listen.py .      # a speech recogniser listens to the result
```

**What was checked, and how** (`narration/placement.json`, `narration/heard.json`):

- Each of the 43 cues gets its word 0.30 s after its picture starts to change
  (median; from 0.13 s before to 0.59 s after), by the voice's own word timing.
- A speech recogniser that does not know the script (Whisper large-v3-turbo, local)
  was played the finished file: it wrote down every word of the script in order
  (391), differing only in spelling ("alpha fold", "0 .9", "Demi's") and once in
  "scored it" heard as "scored at"; over the silent end card it wrote "thank you".
  Each word is heard 0.03 s from where it was placed (median; 95 % within 0.11 s).
- The video stream of the narrated file is the silent film's, bit for bit; the voice
  sits at -16 LUFS, true peak -2 dB.
- An independent review of every line and number against the data and the sources
  (a separate agent, given the film and the code) found eleven wording problems and
  nine visual ones; all were fixed before this cut (among them: the 48 layers refine
  the pair table, not a distance map; "groups", not "teams"; RMSD, not an average).

A recogniser checks words and timing. Whether the voice sounds right takes ears.

## Sources

- Jiang W. et al., "MrpH, a new class of metal-binding adhesin, requires zinc to
  mediate biofilm formation", *PLoS Pathogens* 16(8): e1008707 (2020); PDB 6Y4F.
- CASP14: target list and domain definitions; official results for T1049-D1 and the
  submitted models (predictioncenter.org, downloaded 29 Nov 2026).
- Jumper J. et al., "Highly accurate protein structure prediction with AlphaFold",
  *Nature* 596, 583-589 (2021).
- Mirdita M. et al., "ColabFold: making protein folding accessible to all",
  *Nature Methods* 19, 679-682 (2022): the MMseqs2 server used for the alignment.
- Levinthal C., "How to fold graciously" (1969).
- RCSB PDB search API (entries by release date); EMBL-EBI, "AlphaFold DB: 200+
  million predicted structures" (28 July 2022).
- The Nobel Prize in Chemistry 2024 (nobelprize.org).

## Files

- `alpha_fold.py`: the storyboard (docstring), the narration and the five scenes.
- `kit.py`: the pictures: `Mol` (a small 3D renderer: `Chain` beads and cartoons,
  `Atoms`, `Frames`), `Alignment`, `PairMap`, `Grid`.
- `fold.py`: moves of a C-alpha chain that keep it a chain (`Folding`, `Thrash`).
- `data/bake.py`, `data/raw/`, `data/protein.npz`, `data/facts.json`: the data.
- `narration/`: `config.json`, `cues.json`, `voice.json`, `placement.json`,
  `heard.json`.
