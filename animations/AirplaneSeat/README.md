# The Lost Boarding Pass

300 passengers board a plane one by one. Passenger 1 has lost their boarding pass
and sits in a seat chosen at random. Everyone after them takes their own seat if it
is free, and a free seat chosen at random if it is not. You board last. What is the
chance that your seat is free?

**One half**, for a plane of any size. A short, narrated, house-style Manim film on
`manimx`, on a white page (`MX_THEME=light`). Every number on screen comes from
`data/bake.py`, which simulates the flights, solves the puzzle exactly and asserts
the story.

Runtime: **3 min 50 s** (230.4 s, 1080p60, measured). Film: `media/AirplaneSeat_1080p60-narrated.mp4`
(subtitles: `AirplaneSeat_1080p60-narrated.srt`); the picture alone is `media/AirplaneSeatFilm_1080p60.mp4`.

## What it teaches, scene by scene

1. **The queue.** A close-up of passenger 1, whose boarding pass (seat 4B) flutters
   away, then a pull-back to the whole serpentine queue: 300 stick figures. You are
   the last one. The rule, and the question.
2. **One flight**, boarded seat by seat in a 300-seat wide-body seen from above
   (30 rows, 3-4-3). Passenger 1 sits in 8A, passenger 64's seat. Passengers 2 to 63
   find their seats free. 64 finds 8A taken and picks 25A at random: passenger 153's.
   153 picks 13H: passenger 251's. 251 picks 26J: yours. When you board, one seat is
   left, 4B. The chain of picks draws itself from seat to seat.
3. **Twelve more flights** (seeds 1 to 12, not chosen) board at once. In every one
   the seat still free when you board is 4B or 26J, never any other: any other seat's
   owner boarded before you and sat in it. You got your seat 4 times out of 12, too
   few flights to judge the odds.
4. **Why one half.** Passenger 153 with 148 free seats: 4B ends the chain (everyone
   after, you included, finds their own seat), 26J loses yours, any other seat hands
   the problem to that seat's owner. Then the free seats at every pick of flight 2,
   drawn as a staircase (seats in their owners' boarding order): the strips shrink
   (300, 237, 148, 50) but 4B and 26J sit at both ends of every one, 1 in 300 each,
   1 in 237 each... While the chain runs both stay free, because taking either one
   ends it. However long the chain, you end up in 26J or in 4B like a coin toss (the
   last strip is you, with only 4B left).
5. **A million flights.** The running share of flights in which your seat was free,
   on a log scale, settles on 50%: 500,161 of 1,000,000 (50.02%). The exact answer
   is 1/2 for 2, 3, 10, 100, 300 and 1,000 seats.
6. **The chaos.** The chance that the k-th passenger finds their seat taken is
   1 / (302 - k): 1 in 300 for the second, 1 in 102 for the 200th, 1 in 3 for the
   299th, 1 in 2 for you; the million flights' frequencies land on the bars. Half of
   all bumps (50.1%) hit the last 20 to board. On average one lost pass bumps 5.28
   passengers (H(300) - 1).

Colour language: red is passenger 1 and their seat 4B, blue is you and your seat
26J, amber is a passenger who found their seat taken (and the chain of picks), slate
is everyone else.

## What is real, and what is drawn

- **Real (computed and asserted):** every flight on screen is a seat-by-seat
  simulation (`sim.board`), which asserts, at every bump, that the free seats are
  exactly passenger 1's seat and the seats of everyone still to board, and that the
  one seat left for you is 4B or 26J. The million flights use those same facts
  (`sim.chains`) and are cross-checked against 20,000 seat-by-seat flights (49.65%,
  5.28 bumped). The exact probability is a `Fraction` from the recursion
  f(n) = (1 + f(2) + ... + f(n-1)) / n, asserted equal to 1/2 for every n up to 300
  and for 1,000. The bump chances are exact fractions, asserted against the
  million flights (within 0.003) and their sum against H(300) - 1. The million
  flights build in the fact scene 4 explains (a bumped passenger chooses among
  passenger 1's seat and the seats of those still to board), so they check the
  arithmetic, not the argument; the argument is checked by `sim.board`, which
  asserts that fact at every bump of the seat-by-seat flights.
- **Chosen:** the flight of scene 2 is the first seed (852) whose chain has three
  bumped passengers spread along the queue and then you: it shows every case. The
  film calls it "one simulated flight" and never uses it as evidence of the odds.
  The twelve flights of scene 3 are seeds 1 to 12, whatever they gave.
- **Drawn:** the plane, the walking and the seat map. One passenger enters per time
  unit and walks at a steady speed, crossing between aisles at a galley; a passenger
  whose seat is taken is held at the door until the person in their seat has sat
  down; you board a few units after everyone else is seated. Which seat each
  passenger owns is a seeded shuffle, with 4B and 26J put where the film labels them.
  None of this changes who sits where.

## Files

- `airplane_seat.py`: the film (storyboard in the docstring), scenes `Intro Queue
  Flight Twelve CoinScene Million Chaos Outro`, full film `AirplaneSeatFilm`.
- `kit.py`: the painters: `Cabin` (the plane and one flight boarding into it at
  `clock.t`), `Schedule` (who walks where, when), `Crowd` (the queue of stick
  figures), `Figures`, `ZoomTo` (a pure zoom of a painter's view).
- `sim.py`: the simulations and the exact answer. `data/bake.py` writes
  `data/flights.json` (seeded: identical on every run).

## Render

```bash
~/.cache/manimx/venv/bin/python data/bake.py   # only if sim.py changes
./render.sh flight --quick --check              # one scene, layout pass
./render.sh full -q h                           # the film, 1080p60
```

`render.sh` exports `MX_THEME=light` (the white page; `tools/edgecheck.py` reads it
too). Pacing knobs: `AS_QUICK`, `AS_DELAY`, `AS_READ`; `AS_TRACE=1` prints how long
each caption stayed up.

## The voice

Kokoro `af_heart`, speed 0.95, run locally through the shared pipeline in
`tools/narration/` (`narration/config.json`). The narrator's lines are the second
argument of every `tell(...)` in `airplane_seat.py`; the film follows
`narration/voice.json` (each beat lasts as long as its line, each cue waits for its
word); `AS_VOICE=0` paces it by word count instead.

```bash
~/.cache/manimx/venv/bin/python tools/narration/cue_times.py animations/AirplaneSeat
~/docs/mlx-audio/.venv/bin/python tools/narration/speak.py animations/AirplaneSeat
~/.cache/manimx/venv/bin/python tools/narration/cue_times.py animations/AirplaneSeat
(cd animations/AirplaneSeat && ./render.sh --stitch -q h)   # media/AirplaneSeatFilm_1080p60.mp4
~/.cache/manimx/venv/bin/python tools/narration/place.py animations/AirplaneSeat
~/docs/mlx-audio/.venv/bin/python tools/narration/listen.py animations/AirplaneSeat
```

38 lines, 428 words, 2 min 31 s of speech; voice at -16 LUFS, no music. Checked by
machine, not yet by ear: Whisper heard every word (the 12 differences are spellings
such as "one" for "1" and "26 j" for "26J"), and the 24 cues land a median 0.30 s
before their word. The narration was shortened from a first take of 570 words
(about 4:10) to stay near the original target; a tighter cut means cutting lines.

