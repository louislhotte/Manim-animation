# Everyone Is Using RAG Wrong (And It's Costing Them 10x)

Structure first, top k second, agents only when the first two fail. A narrated Manim film
built on `manimx`, in the house look: a view is its title and its picture, on one flat warm
page. Nothing the narrator says is written on screen: no captions, no source lines, no
subtitles.

Every number in it was measured for this film, on 800 real questions about research papers
(QASPER), with a retriever run on this machine. Nothing is illustrative.

## What it teaches

1. **Who wins on recall?** Recall is the share of the paragraphs people marked as holding
   the answer that reach the prompt. If a benchmark grades recall only, putting the whole
   paper in the prompt wins (100 %). A search's top 3 paragraphs get 51 %, for 360 tokens
   against 4,790: the whole paper costs about 13 times more on average (per question the
   ratio runs from 2 to 233, median 12.9), and only 4 % of what it puts in front of the model
   is evidence.
2. **What does an agent pay?** The agentic pipeline of the script (rewrite the question into
   5 sub-queries, 3 paragraphs per search, a *language model* reranks all 15, the answer reads
   the best 3) reads 6.2 times the tokens of a single search, and 10.4 times with one retry,
   in 3 model calls in a row instead of one (5 with the retry). With a small cross-encoder
   reranker instead of a language model, the language-model tokens would be 1.15 times (1.31
   with the retry): the film says the reranker is a model. On the film's question, a single
   search that knows the headings ranks the evidence second.
3. **What does the paper already give you?** Its structure. Filtering on it (rank the
   sections by how well their heading matches the question, read the best one first) loses:
   35 % recall with 3 paragraphs; the best of three filters tried gets 44 %, still below no
   filter at all (46 %). Carrying it wins: each paragraph is embedded with its heading path,
   and 3 paragraphs get 51 %, for the same tokens. For 45 % of the questions, those 3
   paragraphs hold all of the evidence.
4. **What does recall cost?** Recall against tokens per question, for 1 to 60 paragraphs:
   the heading-aware top k is above every other retriever measured at every token level, and
   each paragraph added buys less. The agent costs 2,301 tokens, 6 times a top 3; its recall
   was not measured, so the film draws its cost as a line and says so. With one retry it
   costs 3,850 tokens, four fifths of the whole paper.
5. **When does a fixed top k break?** When the answer needs more than one paragraph. 80 % of
   the questions need one, and 5 paragraphs find it 67 % of the time; several
   paragraphs of one section: 46 %; several sections: 38 % (57 questions). That is where an
   agent, which can search again with what it found, has room to earn its keep (not measured
   here).
6. **Which comes first?** Structure carried into every chunk, then top k, then an agent when
   one search is not enough.

## Scenes

`Intro · Cheat · Agent · Structure · Curve · Boundary · Rule · Outro`, each renderable alone
(`./render.sh agent --quick --check`); `./render.sh full -q h` stitches them.

The storyboard (question, hero visual and motion per view), the motif and the script (`VO`)
are in the docstring and the top of `rag.py`. Every number the narrator says is asserted
there against `facts.json`.

## The measurement (`bake.py`, `embed.py`)

- **Data**: QASPER v0.3, dev split: 281 NLP papers, questions written by people who had
  read only the title and abstract, answered by others who read the whole paper and marked
  the paragraphs that hold the answer. Kept: answerable questions with at least one
  annotator whose evidence is all text paragraphs found in the paper (figure and table
  evidence is left out: QASPER has their captions only). That leaves **800 questions on
  272 papers**.
- **Units**: a paper is its abstract and its paragraphs, each with its heading path
  (`Experiments ::: Data`). "The whole paper" is all of them (mean 4,790 tokens).
- **Recall** of a question: the share of its evidence paragraphs in the prompt, best
  annotator (as QASPER's own evaluation). Averaged over the 800 questions.
- **Tokens**: the paragraphs in the prompt, counted with the o200k tokenizer.
- **Retrievers**: BM25; `BAAI/bge-small-en-v1.5` embeddings ("no filter" in the film); the
  same model with each paragraph's heading path written in front of it ("with headings",
  the film's baseline from the first view on);
  and three ways of filtering on the structure first (sections ranked by their heading, by
  their best paragraph, or by their whole text, then paragraphs inside them). All three
  filters find less than "headings" at every k from 2 to 60 (at k = 1 the second one is
  the same search); the film shows the first (k = 3: 35.2 %, 43.5 %, 42.1 % against
  50.6 %).
- **The agent was not run.** Its cost is counted from the pipeline the script describes:
  rewrite (reads the question, writes 5 sub-queries as long as the question), 5 searches of
  3 paragraphs (the reranker reads the 15 best paragraphs of the heading-aware search, as a
  stand-in for what 5 sub-searches would return), rerank (writes 2 tokens per paragraph),
  answer (reads the 3 best). A retry runs rewrite and rerank once more on the next 15
  paragraphs. Output tokens are counted like input tokens (they cost more: this favours the
  agent), and no system prompt or tool definition is counted for anyone. The 15 paragraphs
  are a stand-in for their tokens only: real sub-queries would find other paragraphs, which
  is the point of an agent, so nothing here says what its recall would be. The film draws
  its cost as a line and says it was not run.
- **The shape of an answer** (fifth view): read from the smallest evidence set among a
  question's annotators: one paragraph (640 questions), several paragraphs of one section
  (103), several sections (57). With so few, the last figure is rough: 38 % at 5 paragraphs,
  29 to 47 % in a 95 % bootstrap interval.
- **What does not carry over**: "the whole paper" is its abstract and paragraphs only (no
  title, captions, tables or references), and these papers are short (4,790 tokens); with a
  100-page PDF the whole document costs far more than 13 times a top 3. Research papers have generic
  headings (Introduction, Experiments); a filter on headings may do better on documents
  whose headings name their content. Measure on your own documents.

Rebuild (`data/` is git-ignored):

```bash
mkdir -p data/qasper data/models/bge-small-en-v1.5 data/models/o200k
curl -L https://qasper-dataset.s3.us-west-2.amazonaws.com/qasper-train-dev-v0.3.tgz | tar -xz -C data/qasper
for f in config.json tokenizer.json model.safetensors; do
  curl -L -o data/models/bge-small-en-v1.5/$f https://huggingface.co/BAAI/bge-small-en-v1.5/resolve/main/$f; done
curl -L -o data/models/o200k/tokenizer.json https://huggingface.co/Xenova/gpt-4o/resolve/main/tokenizer.json
~/docs/mlx-audio/.venv/bin/python -I bake.py          # about a minute; writes facts.json
```

## Where the film departs from the script it was made from

The film was made from a script supplied with the request. The data, and an independent
review of the first cut against it, changed some of it:

- "Filter to the right section first, then pull a tight top_k" became "do not filter on the
  structure, carry it": three filters were measured and all lose to no filter (above).
- "Sections, headings, tables": tables are out (QASPER's table evidence is captions only).
- "five to ten times more" became the measured 6.2 and 10.4, and the film says the reranker
  is a language model (the multiple rests on it). "half the time it's just a loophole"
  became "on its own, it is a loophole"; "Prefill stalls, context rots" became "the rest is
  noise" (neither was measured; at 4,800 tokens prefill does not stall).
- "Agentic sits in the middle, clever, expensive, noisy" became its cost line, said to be
  unmeasured for recall. A first cut compared it with 19 paragraphs of a single search
  (90 %, same tokens); the review pointed out that this was true by construction and was the
  whole-paper loophole at half size, so it went.
- "When the answer isn't in one section" became "when the answer needs more than one
  paragraph": most of the gap is one paragraph against several, not one section against
  several. The example on screen was changed for one that BM25 does not solve either.
- "across ten files" became "from different places" (no multi-file test was run);
  "structure first, top_k second" became "structure first, carried into every chunk".

## Render

```bash
./render.sh structure --quick --check  # layout pass + edge scan + contact sheet
./render.sh full -q h                  # final 1080p60 (slow: run in background)
```

Pacing knobs: `RG_READ`, `RG_DELAY`, `RG_QUICK=1` / `--quick`, `RG_VOICE=0` (ignore the
recorded voice).

The voice: Kokoro (`af_heart`, speed 0.9), made locally by `tools/narration/`
(cue_times.py, speak.py, cue_times.py again, render, place.py, listen.py). No `.srt` is
written.

**Measured runtime:** 4:54 (293.7 s, `media/RAGWrong_1080p60-narrated.mp4`, 1080p60, -16 LUFS); 670 words, Kokoro `af_heart` at 0.9. Checked by machine (Whisper heard every word; cue words land a median 0.29 s after their picture), not yet by ear.

## Sources

- QASPER: Dasigi et al., "A Dataset of Information-Seeking Questions and Answers Anchored in
  Research Papers", NAACL 2021; data v0.3, CC BY 4.0 (allenai.org/data/qasper).
- The two papers on screen (QASPER dev): arXiv 1806.04511, "Multilingual Sentiment Analysis:
  An RNN-Based Framework for Limited Data", question "what dataset was used for training?";
  arXiv 1705.01265, "On the effectiveness of feature set augmentation using clusters of word
  embeddings", question "Which hyperparameters were varied in the experiments on the four
  tasks?".
- Embedder: BAAI/bge-small-en-v1.5 (huggingface.co/BAAI/bge-small-en-v1.5), with its query
  instruction. Tokenizer: o200k (tokenizer.json of huggingface.co/Xenova/gpt-4o).
- Background on long prompts (not measured here, and not said in the film): Liu et al.,
  "Lost in the Middle: How Language Models Use Long Contexts", TACL 2024; Hong, Troynikov
  and Huber, "Context Rot", Chroma technical report, July 2025.
