# Why is everyone apologizing to Mistral?

Mistral 5 Nano and Flash, read from their own weight files. A narrated, house-style
Manim film built on `manimx`, made on 19 December 2026, two days after the release.

## What it teaches

Mistral's flagship of October 2026, Large 4, has more than a trillion parameters and
sits low on the open-weight scoreboard. On 17 December 2026 Mistral posted two magnet
links: Mistral 5 Nano (95.2B parameters, 6.7B active per token) and Mistral 5 Flash
(422.1B, 24.1B active). The film shows where they land on the scoreboard, then opens
Flash's files to show how it is built:

1. **The scoreboard** (as it stands on 19 Dec 2026): open-weight models, size against
   the Artificial Analysis Intelligence Index. Large 4 is beaten by models half its size.
2. **Two links**: the two torrent names, what the small one's name says, and where
   Nano and Flash land on the same board.
3. **Ten of 512**: 96% of Flash's language model is routed experts, 512 per layer in
   36 layers, stored in 4 bits each; a token runs 10 of them per layer, plus what
   always runs: 24.1B of 422.1B, about 6%.
4. **The shortcut**: routed experts work in 1,536 dimensions instead of 5,632, and
   the router and routed experts read their input before attention runs.
5. **A million tokens**: the real 92-letter layer pattern; 12 sparse-attention layers
   that pick at most 2,048 positions of 1,048,576, and 40 Gated DeltaProduct layers
   with a memory of fixed size.
6. **The fine print**: Kimi K3.1 Pro still leads, DeepSeek leads on coding agents,
   the licence is not open source, NVIDIA co-pretrained both models and parts of the
   design come from Nemotron and DeepSeek, both are previews. The files show how the
   model is built, not why it scores higher: that is training.

The storyboard (question, hero visual, motion, takeaway per scene) is the docstring at
the top of `mistral5.py`; the script is the `VO` table in the same file.

## Scenes

`Intro · Scoreboard · Links · Experts · Shortcut · Stack · FinePrint · Outro`, each
renderable alone; `full` stitches them.

## Render

```bash
./render.sh experts --quick --check   # layout pass + edge scan + contact sheet
./render.sh full -q h                 # the 1080p60 film, one scene after the other
```

The voice (Kokoro `af_heart` at 0.95, local) and the narrated film are made with
`tools/narration/` (`cue_times.py`, `speak.py`, `cue_times.py`, render, `place.py`,
`listen.py`). Pacing knobs: `M5_READ`, `M5_DELAY`, `M5_QUICK=1` / `--quick`.

**Measured runtime:** 4:58 (298.1 s) at 1080p60, narrated (`media/Mistral5_1080p60-narrated.mp4`, with `Mistral5_1080p60-narrated.srt`).

Memory, measured on a 36 GB Mac while other work was running: a 1080p60 scene
peaks at 0.6 to 0.75 GB of resident memory, a 480p check at about 0.4 GB, the voice at 3 GB of
GPU memory once mlx's buffer cache is capped (`speak.py` does it; uncapped it held
more than 10 GB and pushed the machine to critical memory pressure). Every render and
model job ran one at a time under `tools/memsafe.sh`, which refuses to start a job
when free memory is short and kills it if the kernel reports critical pressure.

## Where every number comes from

Nothing in the film is run on the models (63 GB and 258 GB). `bake.py` reads what is
published around the weights and writes `facts.json`, which the film imports; the
sources themselves are kept under `data/` (git-ignored, 29 MB) and
`python3 bake.py --fetch` downloads them again.

| On screen | Source |
|---|---|
| Layer pattern, 512 experts, top 10, 1 shared, widths 5,632 / 1,536 / 7,168, top-k 2,048, context 1,048,576, 3 Householder steps | `params.json` of [NemoChonk-Flash-422B-A24B-Preview](https://huggingface.co/mistralai/NemoChonk-Flash-422B-A24B-Preview) and [NemoChonk-Nano-95B-A7B-Preview](https://huggingface.co/mistralai/NemoChonk-Nano-95B-A7B-Preview) |
| Parameter counts per kind of layer (405.9B routed experts of 422.2B, 22.0M per expert, 80.7M for the shared expert), tensor names and shapes, 77,432 tensors, 4 bits per expert weight, the split of the 258.26 GB | The JSON header of each of the 13 + 4 `.safetensors` files (two HTTP range requests per file, no weights downloaded). The counts are of the language model, as the cards count it: 422.235B against 422.1B, 95.192B against 95.2B (the files also hold a 1.7B vision encoder and an 11.5B multi-token-prediction head: 435.5B in all for Flash). Active parameters come out at 24.29B against the card's 24.1B and 6.76B against 6.7B; the film shows the cards' figures |
| What M, E, * and - mean in the pattern | Not written in the cards. Proven in `bake.py` on the tensors of every sublayer (an M has the tensors of a Gated DeltaProduct layer, a * those of an indexer, an E is stored with the mixer before it, a - has a dense `ffn`), and consistent with S. Raschka's count |
| 95.2B / 6.7B, 422.1B / 24.1B, hardware (1 x H100; 8 x H100, 4 x H200, 2 x B200 or 2 x B300), "Jointly pretrained with NVIDIA through the Nemotron Coalition.", Coding Agent Index v2.1 (Flash 43.1, DeepSeek V4.1 Flash 49.0, each in its own harness) | The two model cards (`README.md`), 17 Dec 2026 |
| File sizes (63.3 GB, 258.3 GB) | The weight files' index on Hugging Face |
| The licence lines | `LICENSE.md` of both repositories (identical) |
| The scoreboard: Large 4 24 (1.1T), Nano 33, Flash 37, Kimi K3.1 Pro 43 (2.8T), DeepSeek V4.1 Flash 38, Amazon Ergo 35, Tencent Hy4 32, Ling 3.2 Flash 29, Inkling 2 Small 28, Qwen4 35B 24, Beam 1.0 15, Nemotron 3.5 Super 13; "bottom quartile of intelligence" | [Artificial Analysis](https://artificialanalysis.ai/models/open-source), Intelligence Index v5.1, pages fetched on 19 Dec 2026. The board shows the nine scored models of its open-weights table (the page lists 11 of its 417 models) plus the three Mistral models from their own pages; K2 Horizon has no score and is left out |
| The order of operations in a block (router and routed experts before attention, the shared expert after), Gated DeltaProduct (a fixed-size memory updated 3 times per token), sparse attention (an indexer picks up to 2,048 positions), what is borrowed (latent experts from Nemotron, the sparse part from DeepSeek Sparse Attention) | [S. Raschka, "Mistral 5 Architecture Notes"](https://sebastianraschka.com/blog/2026/mistral-5-architecture-notes.html), 18 Dec 2026, checked against `params.json` and the tensor names |
| Two magnet links with no text, the torrent names | [hol.org](https://hol.org/blog/mistral-nemochonk), 18 Dec 2026, and posts of 17 Dec (one report gives the names with a `-MiSTRAL` suffix); Mistral's announcement: [mistral.ai/news/mistral-5](https://mistral.ai/news/mistral-5/) |
| Mistral 7B: 7.24B parameters, September 2023, released by torrent | [Mistral-7B-v0.1](https://huggingface.co/mistralai/Mistral-7B-v0.1) (Hugging Face API); VentureBeat, 17 Dec 2026 |

What is illustrative, and says so on screen: which ten experts light up, which
positions the indexer picks, and the values inside the memory matrix. Their counts
and sizes are the model's own.

## Reading the film against other sources

- **Two versions of the index.** Mistral's cards print the Intelligence Index
  **v5.0.2** (Flash 40.4, Nano 35.7). Artificial Analysis has since moved to **v5.1**,
  where every model scores about three points lower. The board uses v5.1 for all
  models, so that Large 4 and Kimi K3.1 Pro (which are not in the cards' tables) are
  on the same scale. The second board says so in its source line.
- **Reasoning effort.** Artificial Analysis lists Mistral 5 and DeepSeek at max effort
  and Large 4 at high (its highest listed setting). "Nine points above Large 4" is
  that comparison.
- **The board is today's, not October's.** Large 4 shipped on 29 October; its score
  and the nine other models are the board as published on 19 December (one of them,
  DeepSeek V4.1 Flash 1214, is a December checkpoint).
- **Large 4's size** is 1.1T on Artificial Analysis, 1.05T in VentureBeat, "1 trillion"
  on Wikipedia. The film says "more than a trillion" and "less than a tenth".
- **"Pretrained from scratch"** (the cards) and "started from Nemotron 4 base models"
  (Tom's Hardware, quoting NVIDIA) do not agree. The film says only what the cards
  and Mistral's announcement both say: pretrained jointly with NVIDIA.
- **The title is a question about a mood.** No page that was read for the film quotes
  anyone literally apologizing; the film does not show or invent such posts. It
  answers with what the scoreboard and the files show, and closes on what they do not.

## Review

An independent reviewer (a fresh agent given the script, the baked facts, the cards,
the licence and the config files, not the author's conclusions) checked every line
before the voice was recorded. It changed the film: the ending ("Not bigger.
Sparser." was wrong: Large 4 wakes up a smaller share of itself than Mistral 5 does),
the first scene (a December board was presented as October's), "two percent" (of the
routed experts, not of the model), "both are bigger" (in total parameters only), the
missing reasoning-effort and index-version labels, and the credit for the design.
