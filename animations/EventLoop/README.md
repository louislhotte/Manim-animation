# The Event Loop

How one thread serves a thousand requests. A short, narrated, house-style Manim film
built on `manimx`: a general introduction to event loops, told with **one real Node
server and its database**, measured on this machine. Every time on screen is a
measurement (`data/bake.mjs`).

The film has a voice (a text-to-speech model that runs on this machine) and no music;
it is cut to the voice (see [The voice](#the-voice)). Each scene keeps one caption, its
takeaway; the rest is timelines and the loop's own diagram.

## What it teaches, scene by scene

1. **Mostly waiting.** A timeline of one request: 0.60 ms of our code, around 102.7 ms
   of waiting for the database, answered at 103.3 ms. Three requests to a server whose
   thread waits along: answered at 103, 205 and 309 ms, one after the other. The same
   three on an event loop: 102, 103 and 105 ms.
   *Waiting doesn't need the thread.*
2. **The loop.** The diagram: the server's code, the call stack, the operating system
   watching sockets, the queue of ready callbacks, the wheel, and the loop in three
   lines (`while (anything is pending) { wait until something happens; run each ready
   callback }`). Request 1 arrives, joins the queue, the wheel puts it on the stack, it
   sends its query and returns; requests 2 and 3 do the same; the server clock runs;
   about 100 ms later the three replies arrive, join the queue and run one at a time,
   each sending `"ok"`.
   *Wait for events. Run their callbacks. Repeat.*
3. **Who goes first.** `order.js` (a log, a 0 ms timer, a promise, a log): the script
   runs top to bottom, the promise callback C runs as soon as the stack is empty, and B
   only when the loop comes round to its timers. Node's real output: `A D C B`.
   *First the running code, then promises, then the loop.*
4. **Never block.** The same server, with a fourth request that computes for 300 ms on
   the thread. The three replies are in at 100 to 104 ms and wait until 309 ms:
   +205 to +207 ms each.
   *A callback that runs long stalls everyone.*
5. **A thousand at once.** 1,000 cells, one per request, lit at their measured answer
   times: nothing until 117 ms, all 1,000 by 218 ms, on one thread. A server whose
   thread waits would need 1,000 × 100 ms = 100 s, or a thousand threads.
   *Don't wait: let the loop wait for you.*

Visual conventions: the thread gold (its work), red when it is blocked or computing;
requests 1, 2, 3 green, lilac, amber; a request's wait is drawn in its own colour, grey
while it waits for the thread.

## What is real, and what is drawn

**Real** (`node data/bake.mjs` writes `data/loop.json` and asserts the story):

- Two processes on one machine (Apple M4 Max, Node 25.6.0, 2 December 2026): the
  server (`data/server.mjs`) and its database (`data/db.mjs`, which replies to each
  query 100 ms after it arrives). Each process writes down when each callback started
  and finished, on one shared clock (`performance.timeOrigin + performance.now()`).
- The event-loop server sends its query and returns; its callback runs when the reply
  is in. The blocking server makes the same query synchronously: a worker thread
  (`data/dbcall.mjs`) talks to the database while the main thread is parked in
  `Atomics.wait`, so it can do nothing else.
- Every time in scenes 1, 2, 4 and 5; the 300 ms computation is a busy loop;
  `order.js` and its output, printed by Node.
- "Work" means our callbacks; Node's own HTTP parsing on the same thread is not counted.

**Simplified for the film:**

- Work bars are drawn wider than life (they last a fraction of a millisecond).
- Node runs ready callbacks in phases (timers, I/O, check, ...); scene 2 draws them as
  one queue. `process.nextTick` callbacks, not shown, would run even before promise
  callbacks (the source line of scene 3 says so).
- In scene 2 the chips move at the narrator's pace, not the server's; the clock in the
  corner shows the server's own time at each step.
- "A thousand threads" is the alternative a blocking server needs to keep up; it is
  not measured.

Times change a little from run to run (the 1,000 requests took 218 to 253 ms over
three runs). The film reads every number from `data/loop.json`, narration included:
after a new bake, say the voice again (`tools/narration/speak.py`).

## Scenes

`Intro · Waiting · Loop · Order · Block · Scale · Outro`, each renderable alone;
`./render.sh --stitch` joins them.

## Render

```bash
node data/bake.mjs                            # the measurements (about 10 s); asserts the story
./render.sh loop --quick --check              # layout pass
MX_TRACE_DIR=$PWD/media/trace ./render.sh --stitch -q h   # the film, 1080p60, silent
```

Pacing knobs: `EL_VOICE=0` (ignore the recorded voice, pace for a reader at `EL_WPS`
words a second, default 2.6), `EL_QUICK=1` / `--quick`.

**Measured runtime:** 2 min 41 s (161.2 s at 1080p60): intro 14.0, Waiting 26.5, Loop 38.2,
Order 26.8, Block 20.9, Scale 23.1, outro 11.7. 20 narrated lines, 344 words. Each scene
moves 58 to 83 % of the time (`tools/motioncheck.py`); the longest still stretch is 2.4 s,
at the puzzle of scene 3, where only a soft highlight reads down the code.

## The voice

`media/EventLoop_1080p60-narrated.mp4` is the film with its narration (no music), and
`EventLoop_1080p60-narrated.srt` what is said and when. The voice is Kokoro (82M,
voice `af_heart`, speed 0.95), run locally by
[mlx-audio](https://github.com/Blaizzy/mlx-audio); the steps are the shared tools in
`tools/narration/` (settings in `narration/config.json`):

```bash
VOICE_PY=~/docs/mlx-audio/.venv/bin/python
MANIM_PY=~/.cache/manimx/venv/bin/python

$MANIM_PY ../../tools/narration/cue_times.py .   # the lines, and when each picture lands
$VOICE_PY ../../tools/narration/speak.py .       # says them: takes, and voice.json
$MANIM_PY ../../tools/narration/cue_times.py .   # again: the film now follows voice.json
MX_TRACE_DIR=$PWD/media/trace ./render.sh --stitch -q h
$MANIM_PY ../../tools/narration/place.py .       # the voice under the pictures: narrated .mp4 and .srt
$VOICE_PY ../../tools/narration/listen.py .      # a speech recogniser listens to the result
```

**What was checked, and how** (`narration/placement.json`, `narration/heard.json`):

- Each of the 44 cues gets its word 0.31 s after its picture starts to change
  (median; from 0.02 to 0.40 s).
- Whisper large-v3-turbo (local), played the finished file, wrote down all 344 words of
  the script in order; the one difference is "1000" for "a thousand". Each word is heard
  0.01 s from where it was placed (median; 95 % within 0.12 s). An earlier cut had
  "Node" heard as "note" and "does" as "is": those two lines were reworded.
- The video stream of the narrated file is the silent film's, bit for bit; the voice
  sits at -16 LUFS, true peak -2 dB. There is no music.
- An independent review (a separate agent, given the film and the code, which re-ran
  the bake) found ten wording problems and seven visual ones; all were fixed. The
  largest: Node keeps timers itself, so "the operating system holds the wait" was only
  half true with a timer as the database; the database is now a real process and the
  wait a real socket. Also: a 0 ms timer runs when the loop reaches its timers (not
  "the next turn"), the loop runs while something is pending (not forever),
  process.nextTick runs before promise callbacks, and the 1,000-request comparison
  needed "or a thousand threads".

A recogniser checks words and timing. Whether the voice sounds right takes ears.

## Sources

- Node.js documentation, "The Node.js Event Loop" (phases; `setTimeout` vs promise
  callbacks; `process.nextTick`).
- libuv documentation, "Design overview" (one loop per thread; sockets watched with
  kqueue / epoll; timers kept by the loop).
- The measurements: `data/bake.mjs`, `data/server.mjs`, `data/db.mjs`,
  `data/dbcall.mjs`, `data/order.js`.

## Files

- `event_loop.py`: the storyboard (docstring), the narration and the five scenes.
- `kit.py`: `Timeline`, `Box`, `Wheel`, `waitbar`, `Grid`.
- `data/`: the server, the database, the bake and `loop.json`.
- `narration/`: `config.json`, `cues.json`, `voice.json`, `placement.json`, `heard.json`.
