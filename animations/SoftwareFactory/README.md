# Software Factories

Twenty tickets in, one checked main branch out. A narrated, house-style Manim film
built on `manimx` about software factories: systems in which AI coding agents take
tickets, and automated checks, not people, decide what reaches the main branch.

The film rests on one small experiment, run for it on **12 December 2026**. A web
shop was written with twenty planted bugs, each with a ticket and a check; a small
factory then gave the tickets to headless coding agents, once one at a time and once
all twenty at once, and recorded everything they did. Every time, cost, tool call,
patch, conflict and quotation on screen is read from those records
(`record.py`, which asserts each number the narrator says), and every picture of the
shop was taken by a headless Chrome.

The film has a voice (a text-to-speech model that runs on this machine) and no music.
It is cut to that voice (see [The voice](#the-voice)). Each scene keeps at most one
caption, its takeaway (in the trains scene it is the counter itself); the rest is the
shop's own pages, the agents' own logs and the run's own clock.

**Measured runtime:** 5:23 (322.8 s at 1080p60, `ffprobe`; 19,367 frames), narrated.

## What it teaches, scene by scene

1. **Twenty tickets.** Sprout, a small online plant shop. A click on "Add to cart"
   does nothing: the cart still says 0. Each bug has a ticket (what a customer would
   report) and each ticket has a check (a script that opens the shop in a real
   browser, does what the customer did, and says what should happen).
   *Forty checks. Twenty fail: one per ticket.*
2. **One station.** A recording of ticket 1: the agent runs the check (red: the cart
   count reads 0), reads three files, names the cause (the code looks for `.add-btn`,
   the button's class is `add-to-cart`), changes one line, runs the check again
   (green). The factory's gate then runs 21 checks and puts the commit on main:
   9.4 s, $0.0026. One ticket at a time, the twenty take 2:49.
   *One at a time: a ticket in 9.4 s, the backlog in 2:49.*
3. **Twenty at once.** A wall of twenty screens, each the part of the shop where its
   bug shows, flipping to the fixed page when its station's check passes; borders go
   gold at the gate and green on main. First check green at 11 s, last at 32 s, all
   twenty changes on main at 47.3 s, for $0.0375 of model usage. Then two bars (2:49
   against 0:47, with what both clocks leave out written under them) and every
   station's own time: 7 s on average alone, 23 s in the crowd, of which the model
   itself is 4.7 s and 5.2 s.
   *Twenty stations on one laptop: 3.6 times faster, not twenty.*
4. **The gate.** Nobody reviewed the twenty changes (23 lines removed, 24 added)
   before they reached main: they can be trusted only as far as the checks go. The
   check of ticket 1, line by line, with the browser doing what it says. A station
   runs its own check; the gate runs that one and the twenty that passed before, in
   the factory's browser, from the factory's own copy of the scripts. All twenty
   changes passed at the first try.
   *A station runs its own check. The gate runs every one that passed before.*
5. **Merge trains.** The parallel run as a chart: one row per station, a lane for the
   six trains. Train 4 carried twelve changes: 35 checks in 1.3 s, and main moved
   twelve commits. On train 5, ticket 2 did not fit (in `src/cart.js` it had removed
   the line right above the one ticket 16 changed, and 16 was already on main): the
   real conflict hunk, then the station's own resolution, 4.6 s later, and train 6.
   *40 of 40 checks pass on main.*
6. **What is left for people.** First one of the twenty, then two more tickets, run
   on the final main.
   - Ticket 18, "Checkout accepts a bad email": its check types an address with no
     `@` and expects the error. The merged fix asks for an `@` and a `.`, and the
     check turns green; an address made of only those two characters still shows no
     error (a picture of the fixed shop), and no check says it should.
   - "Make the Pay button pop": no check says what "pop" means. The station made the
     button darker and bolder, with an orange glow; 40 of 40 checks pass, so it
     merged; its own report says the visual result is unverified.
   - "Show prices with a comma": the station tried it, five checks failed (they
     expect a point), it took its change back and wrote that someone needs to decide.
   - Then the three numbers of a working paper on 655 firms (Chen and Stratton), as
     bars: there too the human step, code review, is the slow one. And a sentence
     from 1968.

   *The checks are the specification. Someone has to write it.*

Visual conventions: a check that fails is red, one that passes green; a station's
check runs are lilac, its reading sky blue, its edits amber; the gate is gold; main
is green.

## What is real, and what was made for the film

**Made for the film** (all of it in `data/`, which git ignores):

- `data/shop/`: Sprout, a shop in plain HTML, CSS and JavaScript, with twenty planted
  bugs, and `data/shop/checks/`: forty checks that drive a headless Chrome over its
  DevTools pipe. On the shop as written, 20 checks pass and 20 fail, one per ticket.
- `data/factory/factory.mjs`: the factory. One headless Claude Code session per
  ticket (a "station"), each in its own git worktree of a copy of the shop kept
  outside this repository; a gate (the ticket's check and every check that passed
  before, run by the factory's own browser from the factory's own copy of the
  checks); merge trains (whatever waits is stacked on main in order of arrival and
  checked once; a change that does not fit goes back to its station). The stations'
  instructions are `data/factory/station.md`; the tickets are `tickets.json` and
  `extra.json`.

**Recorded** (`data/run/{serial,parallel,extra}/`: `events.jsonl` with every tool
call, word and gate result and its time; `run.json`; `patches.json`):

- Agents: Claude Haiku 5.5, effort medium, in headless Claude Code 2.1.318, on one
  laptop (Apple M4 Max, 14 cores, 36 GB), Node 25.6, git 2.50.1.
- `serial`: one ticket in flight at a time. 168.9 s, 20 changes merged, $0.0306.
- `parallel`: all twenty handed out at once. 47.3 s, 20 merged, 6 trains, 1 conflict,
  0 gate rejections, $0.0375.
- `extra`: tickets 21 and 22, started from the final main of `parallel`. 24.6 s,
  1 merged, 1 given up, $0.0079.
- `record.py` loads the three runs and asserts every number the narration states
  (`python3 record.py` prints them).

**Pictures** (`data/shots/`, written by `data/bake.py`, which starts no agent): for
every ticket the shop is built before and after the patch its station committed, and
a headless Chrome does what a customer would do and photographs the same part of the
page in both. Each of the wall's screens therefore shows the shop with that station's
change alone, as the station had it: the other tickets' bugs are still in the picture
(ticket 16's screen shows the subtotal as "€50", which is ticket 2's bug). The page
with the comma is the shop with the edit station 22 made and then undid (its first
`Edit` call, from the record); the "@." picture is the shop with ticket 18's fix, and
the bake stops if that address shows an error. Chrome now and then hands over a torn
frame, so a picture is kept only when two captures in a row are identical.

**Read these numbers for what they are:**

- One run of each kind, on one machine. Run it again and the times move.
- The clock starts when the tickets are handed out. Before that the factory starts
  its sessions and worktrees (30.4 s for `serial`, 42.5 s for `parallel`): a laptop
  starts about one session a second. Counted end to end the two runs take 199 s and
  90 s: 2.2 times faster, not 3.6. The film writes the two warm-ups under its bars.
  In `parallel`, one session answered "not logged in" when
  its ticket arrived and was replaced by a fresh one, inside the clock: ticket 13's
  station began work 2.8 s into the run (its row in the trains chart starts late).
- Most of what a station waits for when twenty run at once is this laptop (check runs
  and process starts queue up), not the model: per ticket the model takes 4.7 s in
  `serial` and 5.2 s in `parallel`. "3.6 times" is a fact about this laptop.
- In the trains chart, "waiting" starts when a change's gate has passed: first for the
  factory to commit and queue it (up to 10 s while a train holds the repository),
  then for a train.
- No gate refused a change in these three runs, so what the gate catches is described,
  not shown. "The last check turns green at 32 s" counts each station's first pass
  (ticket 2's check passed again at 44.9 s, after its conflict). The factory asked
  station 22 twice more; it answered the same.
- Cost is the model usage the sessions reported. It matches Claude Haiku 5.5's list
  price exactly ($0.10 and $0.50 per million input and output tokens, $0.01 for cache
  reads, $0.20 for one-hour cache writes).
- The tickets are small, each has a check, and the checks were written by the same
  hand as the bugs. That is the film's point, not a detail: scene 6 is about tickets
  for which this is not true.

**Outside sources**, on screen where they are used:

- P. Naur and B. Randell (eds.), *Software Engineering: Report on a conference
  sponsored by the NATO Science Committee, Garmisch, 7 to 11 October 1968*. R. W. Bemer
  (GE Information Systems Group), working paper "Machine-controlled production
  environment": "the machine-controlled production environment, or software factory";
  M. D. McIlroy, in the discussion of it: "It would be immoral for programmers to
  automate everybody but themselves."
- F. Chen and J. Stratton (Harvard University), *Artificial Intelligence in the Firm:
  Bottlenecks in Software Production*, a job market paper, version of 19 November
  2026 (720,542 workers at 655 firms). Abstract: "Code review becomes the bottleneck." Conclusion: after
  the adoption of AI coding agents, pull requests opened +35.7 %, Jira issues
  resolved +13.7 % (marginally insignificant), time from a pull request's submission
  to its merge +56.1 %. The film draws those three numbers and no others. Its
  bottleneck is human code review, the step a factory replaces with checks: the film
  cites it for where the time goes, not as evidence about checks.

## The voice

A local text-to-speech model (Kokoro 82M through `mlx-audio`, voice `af_heart`, speed
0.95): nothing is sent anywhere. The film is cut to it: each beat lasts as long as its
line takes to say, and each `cue("phrase")` waits for its word as it is really said
(`narration/voice.json`).

```bash
# from the repository root; after a change to the script, in this order
~/.cache/manimx/venv/bin/python tools/narration/cue_times.py animations/SoftwareFactory
~/docs/mlx-audio/.venv/bin/python tools/narration/speak.py     animations/SoftwareFactory
~/.cache/manimx/venv/bin/python tools/narration/cue_times.py animations/SoftwareFactory
(cd animations/SoftwareFactory && ./render.sh full -q h --stitch)
~/.cache/manimx/venv/bin/python tools/narration/place.py     animations/SoftwareFactory
~/docs/mlx-audio/.venv/bin/python tools/narration/listen.py    animations/SoftwareFactory
```

Result: `media/SoftwareFactory_1080p60-narrated.mp4` and its subtitles
(`SoftwareFactory_1080p60-narrated.srt`). A speech recogniser has listened to the
finished film (`narration/heard.json`): it heard all 781 words, 95 % of them within a
tenth of a second of where they were placed, and wrote four differently (the two
names, "main" as "Maine", "ticket one" as one word). No person had listened to the
film when this was written.

## Render

```bash
./render.sh tickets --quick --check   # one scene: layout pass, edge scan, contact sheet
./render.sh full --stitch             # every scene at the real pace, 480p, stitched
./render.sh full -q h --stitch        # final 1080p60 (about 25 minutes here; the wall alone takes 12)
```

Scenes: `Intro · Tickets · Station · Wall · Gate · Trains · Limits · Outro`, each
renderable alone. Pacing knobs: `SF_VOICE=0` (pace the film for a reader at `SF_WPS`
words a second instead of the recorded voice), `SF_QUICK=1` / `--quick`.

`kit.py` lays text out for the film's own 1920-pixel frame whatever is rendered (Manim
wraps text at the frame's pixel width, so a long line of code wrapped in small check
renders and tripped the layout assertions).

## Files

| | |
|---|---|
| `software_factory.py` | the film: storyboard, narration, scenes |
| `kit.py` | its parts: the browser and its pictures, the cursor, the strip of checks, the wall's screens, the run's strips |
| `record.py` | the three runs, read from `data/run`, and the asserted facts |
| `narration/` | the voice's configuration, timings and checks |
| `data/` (git-ignored) | the shop, the factory, the run records, the pictures, `bake.py` |

`data/factory/factory.mjs` is kept as the record of how the runs were made. Running it
makes them again: it starts one headless Claude Code session per ticket on the
account logged in on this machine. The film and `bake.py` never do.
