# Opus 5.6 is available. I am impressed

What Anthropic's new model can do, told from its own announcement of 21 December 2026: the
numbers of its benchmark tables and charts, and its own footage, played inside the film. The
thread is the comparison with Fable 5.2: Fable was introduced in June 2026 as a Mythos-class
model, a tier Anthropic then placed above Opus, and the new Opus scores above it.

A narrated Manim film built on `manimx`, in the house look: a view is its title and its
picture, on one flat warm page. Nothing the narrator says is written on screen: no captions,
no source lines, no subtitles. One exception, on the end card: "Footage and data: Anthropic".

Runtime: **6:08** (367.8 s, 1080p60, voiced with Kokoro `af_heart` at 0.9, no music).

## What it shows

1. **How much better?** Ten of the eleven benchmarks of Anthropic's table, as rows on one
   score axis (20 to 100; the legal benchmark is an Elo and has its own). Opus 5.6 is ahead of
   Opus 5.5 and of Fable 5.2 on all ten. Robotics (in simulation) goes from 39.4 % to 82.2 %,
   visual reasoning from 65.3 % to 91.4 %. The two thinnest leads over Fable are named
   (materials science, 2.5 points; general intelligence, 3 points): the table has no error
   bars. One other listed model leads on one row: Gemini 4 Neon on business workflows (71 %
   against 63 %).
2. **At what cost?** FrontierCode 2.0, score against cost per task (log scale), one dot per
   effort level. Fable 5.2 peaks at 50.2 % for $14.19 a task. Opus 5.6 at its lowest effort
   scores 56.2 % for $1.28: a higher score at one eleventh of the cost. Opus 5.5, whose
   price per token is the same, sits far below at every cost the two share. The same axes
   then take the Artificial Analysis Intelligence Index: Fable's best is 62 at $32.63; Opus
   5.6 reaches 62 at $3.95 (about an eighth; its costs there are Anthropic's estimates) and
   65 at its highest effort.
3. **Can it engineer?** Anthropic's footage of both Opus models designing a circuit board that
   doubles as an electric motor from Anthropic's drawings and rules, then reworking it when
   the requirements change. Opus 5.6 passed every check in three runs of five; Opus 5.5 never
   did.
4. **Can it use a computer?** A jigsaw puzzle solved with the mouse (Opus 5.6 finished in all
   five runs, in 13 to 17 minutes; in the run shown, Opus 5.5 was stopped at 24 pieces of
   144), then the Golden Gate Bridge built in Blender with mouse and keyboard only, from dawn
   to night.
5. **What can it make?** Opus 5.6 is not an image or video model: it writes software that
   draws. A zoom from a redwood forest to the atoms of a needle, a pancake commercial for
   which it was asked to write a fluid simulator and a renderer, slow motion from simulations
   it wrote and 3D software, and four pieces of working software.
6. **And Sonnet 5.6?** Half the price of Opus ($2 and $10 per million tokens against $4 and
   $20). 1,048 of 1,048 slide-deck edits correct where Sonnet 5.5 missed 44; 94 % of planted
   errors found in a 540-page audit against 65 %; an app checked against its design down to
   two pixels.
7. **What will it not do?** The one view on the safeguards. Opus 5.6 hands requests to an
   earlier model in four fields; one is research on pretraining large language models (data,
   tokenizers, architectures, optimizers, scaling). A classifier catches such requests, and
   some it should not; in Anthropic's apps it hands them to Opus 5.5, with a notice, in fewer
   than 0.1 % of sessions by Anthropic's estimate. The model was also trained to know less
   about pretraining research. One of the reasons Anthropic gives, and that the decision has
   drawn criticism, as Anthropic had said it would.

The last view is the cost chart again, with two curves.

## Scenes

`Intro · Scores · Cost · Engineer · Computer · Pictures · Sonnet · Block · Close · Outro`,
each renderable alone (`./render.sh cost --quick --check`); `./render.sh full -q h` stitches
them. The storyboard, the motif and the script (`SCRIPT`) are in the docstring and the top of
`opus56.py`. Every number the narrator says or the screen shows is asserted there against
`facts.json`.

## The voice-over

The narration is written for the ear: short sentences, contractions, one idea a breath, a
statement to open on and one to close on. `SCRIPT` in `opus56.py` holds it as a narrator
would want it, with a delivery cue in brackets where the tone turns and a phonetic spelling
in parentheses after a name that is easy to get wrong; `VO` is the same text without them,
which is what is said. `python3 voiceover_md.py` writes `VOICEOVER.md`: every line with its
timecode, its cues, and the silence the film really leaves after it (`[beat]`, `[pause Ns]`).

- **Pace.** 763 words. 163 words a minute inside the lines, 140 counting the beats between
  them. A full stop is 0.6 s; a new line is a beat of about 0.85 s, during which the picture
  moves. That is why the lines are short.
- **What the local voice cannot do.** Kokoro reads words and punctuation. It does not act on
  a cue such as `[dry wit]` or `[hushed]`: those are in the script for a human read, or for a
  voice that takes direction. The words, the rhythm and the pauses are what changed in the
  film itself.
- **The first cut** (same pictures, the earlier and stiffer script, 5:39) is kept in the
  git-ignored `data/first-voice/`.

## Where the facts come from (`bake.py`)

`python3 -I bake.py --fetch` downloads three Anthropic pages, the 14 clips of the
announcement and its safeguards diagram into `data/` (git-ignored, about 60 MB), then writes
the tracked `facts.json`. Nothing is typed in:

- **The benchmark table** is the page's own HTML tables (three of them, with the same eleven
  rows; the script checks that they agree).
- **The charts** are the rows the page ships to its own chart component, in its embedded
  data: for every model and effort level, the cost and the score. The film draws its charts
  from these rows; it does not copy the page's pictures of them.
- **The sentences** the narration rests on (54 of them) are searched for in the pages' text,
  word for word; the script fails if one is missing.
- **The clips** are matched to their model by the label the page prints before each video,
  and measured with ffprobe.

Sources:

- <https://www.anthropic.com/claude-opus-5-6-and-sonnet-5-6> (21 Dec 2026): tables, charts,
  clips, the sentences on the tests and on the pretraining classifier.
- <https://www.anthropic.com/news/claude-fable-5-mythos-5> (9 Jun 2026): "Mythos-class models
  are a tier of Claude models that sit above our Opus class in capability", and Fable 5 is one.
- <https://www.anthropic.com/news/expanding-safeguards-ai-research> (18 Dec 2026): the essay
  on the block ("We expect this approach to be unpopular"; "some legitimate research will be
  blocked, and sometimes some unrelated work").

## What to know before quoting the film

- **The numbers are Anthropic's**, from its own announcement, about its own model. The page
  gives no error bars and no run counts for the table. Some rows are Anthropic's own runs
  (robotics) or an internal benchmark (materials science).
- **Effort.** The table's scores are "at each model's highest effort setting where reported".
  On the coding row both Opus 5.6 and Fable 5.2 are reported at Xhigh, though the chart also
  has a Max setting (where both score a little lower). The film says "at high effort".
- **"Ahead of Fable on every row"** is true of the ten rows where the table lists Fable 5.2.
  The eleventh row (CVE Rediscovery, an internal evaluation run with safeguards off) prints
  Claude Mythos 5.2 in that column, at 91.0 % against 91.2 % for Opus 5.6: it is not on the
  board.
- **"One eleventh of the cost" compares Fable's best setting with Opus 5.6's cheapest**, which
  already scores higher. Level for level, Fable costs 1.6 to 4.6 times more on FrontierCode
  and 2.2 to 4.6 times more on the index. "An eighth" is the cheapest Opus 5.6 setting that
  reaches Fable's best index score (Xhigh, $3.95 against $32.63), on costs Anthropic
  estimated from Artificial Analysis's token counts. The page has a third chart, not in the
  film: on materials science both models peak at Max, and Fable's best costs 2.8 times more.
- **Fable's tier.** "A tier above Opus" is what Anthropic wrote of Mythos-class models in
  June 2026, when it introduced Fable 5. The December page does not repeat it.
- **Row names** are the page's categories in plain words, not the benchmarks' names:
  Coding = FrontierCode 2.0 Main; Coding, in a terminal = Terminal-Bench 4.1; Scientific
  research = Terminal-Bench-Science 0.1; General intelligence = AA Intelligence Index v5.1;
  Business workflows = AutomationBench 1.5; Healthcare = HealthBench Professional (AA, raw);
  Visual reasoning = BenchCAD 2.1 (with tools); Robotics = RoboDojo Sim; Materials science =
  an internal benchmark; Legal work = Harvey LAB 2.0 (Elo).
- **The clips are Anthropic's, and they play inside the film** (they are not stills). Most
  were already sped up by Anthropic. The film keeps them close to their own speed where speed
  is the point: the circuit board plays once from its first second to its last at 0.6 to 1.3
  times, the commercial and the slow motion at exactly 1, the app recordings at 1.3 to 1.5.
  Three are fast-forwarded: the jigsaw (1.5 times, then about 3 for the solve), the Blender
  session and the day over the bridge (1.6 to 2.6 times) and the zoom (a little over 4
  times, never cut). The commercial and the slow motion are shown as excerpts, cut where the clips
  themselves cut. The clips show the middle-scoring run of five for the circuit board and
  the jigsaw. The circuit
  boards are simulated, not built (the clip says so on screen); the messages after the first
  were written for the video. "Seventy checks" and "24 of 144" are read from the clips; the
  page's text gives the outcomes, not these counts.
- **Sonnet 5.6** is not better everywhere: on Terminal-Bench 4.1 it scores 67.9 % where
  Sonnet 5.5 scored 68.8 %, and Anthropic says it costs "around 10% more at default levels in
  Claude Code". The film shows its three best results.
- **The 44 missed edits** are drawn at random positions among the 1,048 squares: the page
  gives their number, not which ones.
- **The bridge**: the page shows both models' results and states no verdict. Neither does the
  film.
- **The block**: the film says what is blocked, how, one of the reasons given, and that the
  decision was criticised. Anthropic gives three reasons: keeping the pace of AI development
  within what safety work can follow, models built without safeguards (the one the film
  states), and the gap between democracies and authoritarian states. The criticism the page
  answers is that Anthropic's own internal research models keep the capability ("Our internal
  research models do not have these limits"). The film says "criticism", the page's own word
  ("We have received criticism for this decision since we announced it last week"); the page
  does not say where the criticism was voiced, so the film does not call it public. Anthropic
  had written, three days before the release, "We expect this approach to be unpopular". The
  film does not argue for or against the decision.

## Left out

The Linux desktop built in a browser tab in ten minutes (no footage), customer quotes, the
alignment audit, what the biology, cryptography and cybersecurity safeguards cover, Claude
Duet, 3D Builds, the usage promotion, the third cost chart, and what the AI-research essay
says about Anthropic's own models and delays.

## Rebuilding it

```
python3 -I bake.py --fetch                                  # pages, clips, facts.json
~/.cache/manimx/venv/bin/python ../../tools/narration/cue_times.py .   # lines and cue times
<python with mlx-audio> ../../tools/narration/speak.py .    # the voice (Kokoro, local)
~/.cache/manimx/venv/bin/python ../../tools/narration/cue_times.py .   # the film, cut to the voice
./render.sh full -q h                                       # 1080p60, scene by scene
~/.cache/manimx/venv/bin/python ../../tools/narration/place.py .       # the narrated film
<python with mlx-audio> ../../tools/narration/listen.py .   # a recogniser listens to it
python3 voiceover_md.py                                     # VOICEOVER.md, the script with its timecodes
```

The clips are decoded inside the scenes with PyAV (`kit.py`: `Reel`, `Clip`, `Screen`,
`Deck`): each frame is reduced once to the pixels it takes on screen, and a `Deck` drives one
or two clips in step, so a motion can end on the narrator's word like any other. Without
`data/clips` the film does not render: run `bake.py --fetch` first.

## Checks

What was run on the final cut (25 December 2026), and what was not.

- **Facts.** `python3 -I bake.py`: the 54 sentences are in the pages word for word, the three
  tables agree. The asserts at the top of `opus56.py` tie every number said or shown to
  `facts.json` (they run at import: a render cannot start if one fails).
- **Lint.** `tools/lint_film.py` on `opus56.py` and `kit.py`: no error, no warning. The
  script (763 words) through a linter for stock phrasing: nothing found.
- **Layout.** Every scene rendered with `--quick --check`: no content within 9 px of an edge.
  The layout asserts in the scenes (a label inside its card, clear of its neighbour) pass at
  every size rendered.
- **Motion.** Frame differences ten times a second on the 1080p60 clips: no stretch of one
  second or more without motion in any scene, except two holds that are in Anthropic's own
  clip (drawings, for 1.7 s and 1.0 s, in "Can it engineer?") and the reading holds of the
  end card. The stretch played slowest (the motor and its checks, 0.59 times) changes at
  every one of its 620 frames.
- **Voice.** `place.py`: -16.0 LUFS, peak -2.0 dBTP, 59 cues, each word 0.30 s after its
  picture (median), none outside -0.2 to +0.9 s. `listen.py` (Whisper large-v3-turbo on the
  finished file): 763 words in the script, 14 differences. Twelve are the recogniser's
  spelling ("Anthropix", digits for numbers, "one dollar" for "a dollar"). One is a "That"
  it writes twice, which is said once (the take, transcribed alone, has it once). The last
  is the closing "Thanks for watching", heard as "Thank you".
- **Independent reviews** (agents that had not seen the film being made). One checked every
  line of the first script against the pages: 2 wrong statements and 8 overstated ones were
  rewritten. A second one checked the rewritten, conversational script: 1 wrong statement
  (Fable does not keep improving with cost: its dearest setting scores under its best) and 11
  loose ones (among them "high effort" for the top settings, "these subjects" for pretraining
  research, "Fable came out in June" for the first Fable) were corrected.
  Frame reviews of three successive cuts found, among others, that every clip was frozen in
  the first HD renders (fixed: see `kit.py`, `Clip`), a ghost of one screen under another, a
  bridge sequence one beat late, labels struck through by grid lines, and a request dot parked
  on an arrowhead. What they found is fixed; what was left as it is: benchmark dots that
  overlap because the values nearly coincide (Healthcare, 71.4 and 71.1; coding in a
  terminal, 69.2 and 68.0), and the old Opus's cost curve, which runs along Fable's. The
  fixes made after the last of these reviews were checked on full-size frames by the film's
  author only.
- **Seen, and not yet heard.** The pictures of the previous cut were watched by the person
  the film was made for, who called the animation right and the voice too artificial. The
  voice of this cut is the answer to that: it has been checked by a recogniser, not yet
  listened to by a person.
