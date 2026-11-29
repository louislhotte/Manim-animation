# Embeddings

How a list of numbers carries meaning. A short, house-style Manim film built on
`manimx`, made to be narrated: the picture and the voice carry it, and each scene
keeps a single caption, its takeaway.

One picture runs through the film: **the map**, a cloud of points in space. A point
is a word, later a page. Three ideas follow from it:

> a word is a point · close means similar · a direction is an idea

and then what machines do with that: search, answers from your own documents,
recommendations.

## The film, scene by scene

1. **A word becomes a point.** To a computer a word is letters, and letters say
   nothing about meaning: *king* and *kind* differ by one letter, *king* and *queen*
   share one. An embedding model swaps the letters for numbers: here are the 300 of
   *king*. Read as coordinates they are a point, in a space with 300 directions (a
   drawing keeps three). Do it for 740 words and a map appears: animals in one place,
   countries in another, and around *king* its five nearest words.
   *Close in space means close in meaning.*
2. **A direction is an idea.** Four words are pulled out of the map and laid flat.
   The step from *man* to *woman* and the step from *king* to *queen* point the same
   way; so do *prince/princess*, *uncle/aunt*, *actor/actress*. That direction is an
   idea: gender. So you can calculate: *king − man + woman* lands on an empty spot
   whose nearest word is *queen*. Another direction: the step from *france* to
   *paris*, started from 43 other countries, lands on the capital 35 times, and
   most of its misses land on the country's biggest city instead.
   *A direction in space is a relation between meanings.*
3. **Search by meaning.** Sentences work the same way. The 120 pages of a company
   handbook become 120 points; a question ("Can I bring my dog to work?") becomes
   one more. Searching is measuring: every page slides to its distance from the
   question, and the closest are kept. The winner shares no word with the question;
   the page that shares three comes second.
   *It matched the meaning, not the words.*
4. **One map, many machines.** Hand the closest pages to a language model and it
   answers from your own documents (retrieval-augmented generation). Measure from a
   page instead of a question and you get recommendations. Then the three pictures
   of the film side by side: a point, a direction, a distance.
   *Meaning, turned into geometry.*

Colour is an identity and holds in every scene: a pale point is a word or a page;
**gold is a direction that means something** (and the thing to look at); amber is
the question; mint is what a search returns.

## What is real, and what is drawn

**Real** (computed once by `generate_assets.py`, stored in `assets/embeddings.json`,
re-checked by `data.py` at every render against each sentence of the narration):

- **GloVe 6B, 300 dimensions**: 400,000 lower-case words trained on 6 billion tokens
  of Wikipedia 2014 and Gigaword 5 (Pennington, Socher, Manning, *GloVe: Global
  Vectors for Word Representation*, EMNLP 2014; vectors under the Public Domain
  Dedication and License). Scenes 1 and 2.
  - The 300 numbers of *king*, as printed in the file, and its five nearest words out
    of 400,000 by cosine similarity: queen 0.63, prince 0.62, monarch 0.59, kingdom
    0.58, throne 0.56.
  - *king − man + woman*: the nearest words are queen 0.69, monarch 0.56, throne 0.56,
    princess 0.55, **once king, man and woman are set aside**. That is the usual
    convention of the analogy test, and the film says it ("besides the three you
    used") and prints it. Without it, the nearest word to the sum is *king* itself
    (0.81), then *queen*.
  - The capital test uses **every** country of the map whose capital is one word (43
    besides France), not a chosen few: 35 hits. The 8 misses: glasgow (Scotland),
    zurich (Switzerland), istanbul (Turkey), sydney (Australia), toronto (Canada),
    which are those countries' largest cities, and nigerian, janeiro, chilean. Left
    out, and why: Ethiopia, Mexico, Argentina, India (two-word capitals), Korea (two
    countries), Israel (the status of Jerusalem is disputed). See `wordlist.py`.
- **all-MiniLM-L6-v2** (sentence-transformers, 384 dimensions, run locally through
  fastembed / ONNX). Scenes 3 and 4. Every score is a cosine similarity between
  real vectors: 0.52, 0.34 and 0.31 for the three closest pages, and the "words in
  common" are counted from the two texts.

**Drawn for the film** (each scene says so in its bottom line).

- **The two maps are sketches.** 300 and 384 dimensions cannot be drawn; the maps
  are 3-D t-SNE layouts, which keep neighbours together (5 of a word's true nearest
  neighbours: 83 % are among its 10 nearest on the map) and keep neither distances
  nor directions. So the film never measures on a map. The directions of scene 2 are
  shown in **flat views of the real vectors**, and the distances of scenes 3 and 4
  on a **radar** whose radius is the real similarity.
- **Scene 2's first view is chosen to show the two steps**: its axes are the two
  average steps of the four words (*woman − man* with *queen − king*; *king − man*
  with *queen − woman*). The other pairs had no say in it and still point within 8°
  of *man → woman* there. In the full 300 dimensions the alignment is real but
  looser: the cosine between *queen − king* and *woman − man* is 0.40. The film says
  "point the same way", not "are the same arrow". The capital view has the average
  country → capital step as its x axis and the widest remaining spread as its y.
- **The radar's angle means nothing.** Only the radius is data (2.25 units × (1 −
  similarity)); angles keep the order in which the points lie around the centre on
  the map, evenly spread.
- **The drift of scene 1** (points leaving random places for their own) is an
  illustration of training, not a recording of it. The end positions are real.
- **The handbook was written for the film** (`corpus.py`: 120 page titles of an
  imaginary company, 8 topics). The model never sees the topics.
- **No language model was run in scene 4**: the answer is drawn as grey lines.

Not said in the film, for the record: for 84 % of the map's words the nearest
neighbour (among the map's words) belongs to the same family in `wordlist.py`.

## Scenes

`Intro · Point · Direction · Search · Machines · Outro`, each renderable alone;
`./render.sh` stitches them.

## Render

```bash
./render.sh point --quick --check   # layout pass + edge scan + contact sheet
./render.sh                         # whole film, 480p
./render.sh full -q h               # final 1080p60 (slow: run in background)
```

`manim.cfg` switches Manim's cache off (the painters read a clock that never stops).
Render one scene at a time into one media folder: two renders in parallel share
Manim's text cache and can delete each other's files.

Runtime: **3:08** with the voice (measured, 1080p60), 3:19 paced for a reader.

Pacing knobs: `EMB_QUICK=1` / `--quick` collapses the holds; `EMB_VOICE=0` ignores
`narration/voice.json` and paces the film for a reader at `EMB_WPS` words a second
(default 2.6), which is what you want before recording your own voice.

### The data

```bash
uv run generate_assets.py           # reads its dependencies from the file's header
```

Downloads GloVe 6B once (862 MB, cached in `~/.cache/manimx/glove`) and the sentence
model (90 MB), then rewrites `assets/embeddings.json`. The render venv is not
enough (scikit-learn, fastembed). The file is committed, so rendering needs none of
this.

### The voice

The film is cut to a spoken take of its own narration: each beat lasts as long as
its line, and each cue lands on its word (`_Common.voice` / `until` in
`embeddings.py` read `narration/voice.json`).

```bash
~/docs/mlx-audio/.venv/bin/python narration/speak.py     # Kokoro (mlx-audio): takes + narration/voice.json
MX_TRACE_DIR=$PWD/media/trace ./render.sh full -q h      # the film, cut to voice.json
~/.cache/manimx/venv/bin/python narration/place.py -q h  # -> media/Embeddings_1080p60-narrated.mp4 (+ .srt)
```

**Measured (2026-11-28):** the voiced film runs **3:08** (187.9 s, 1080p60): 18
lines, 146 s of speech (Kokoro `af_heart`, speed 0.92), pauses of 0.7 to 2 s between
lines, and 10.5 s of title card after the opening question. Checked by machine (cue
frames, motion, full-size frames), not yet by ear.

Voice, speed and spellings are the constants at the top of `narration/speak.py`.
After a change of the narration: `speak.py`, render, `place.py`.

To record your own voice instead, read `VOICEOVER.md`: it is timed to the film paced
for a reader (`EMB_VOICE=0`, 2.6 words a second, 3:19), which is the cut to render
then. To rebuild it (in a separate media folder, so the voiced renders stay):

```bash
EMB_VOICE=0 MX_MEDIA_DIR=/tmp/emb-reader MX_TRACE_DIR=/tmp/emb-reader/trace ./render.sh full
MX_MEDIA_DIR=/tmp/emb-reader python ../../tools/voiceover.py . -q l
```

## Files

- `embeddings.py`: the storyboard (docstring) and the four scenes.
- `kit.py`: the pictures. `Space` paints a map (hundreds of points with depth, from
  plain numbers the scene tweens); `Tag` / `Link` are what is read on top of it;
  `Sheet` is a flat view; `radar_spots` puts every point at its real distance.
- `data.py`: the baked numbers, and an `assert` for every claim of the narration.
- `generate_assets.py`, `wordlist.py`, `corpus.py`: the bake and its inputs.
- `narration/`: `speak.py`, `place.py`, `voice.json`.
