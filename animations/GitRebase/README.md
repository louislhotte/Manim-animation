# git rebase

Replaying your work on top of main. A short, narrated, house-style Manim film built on
`manimx`, told through **one real repository** from start to finish: Ben's `main`,
Ana's `feature` branch and Sam's clone. Every hash, every line of git output and every
commit object on screen is what git itself produced (`data/bake.py`).

The film has a voice: a text-to-speech model that runs on this machine reads the
narration, and the film is cut to it (see [The voice](#the-voice)). Each scene keeps
one caption, its takeaway; the rest is the commit graph and Ana's terminal.

## What it teaches, scene by scene

1. **Two lines.** Ben's two commits on `main`; Ana types `git switch -c feature` and
   three `git add . && git commit`s, and her commits pop on their own lane; Ben pushes
   two more to `main` and Ana fetches them (`origin/main` moves to `52792a4`); the fork
   point glows. Ana could merge (a dashed merge commit ties the two lines) or, as
   `merge` is retyped `rebase`, rebase.
   *Two ways to catch up: merge, or rebase.*
2. **Replay.** `git rebase origin/main` runs. A spark walks back from Ana's tip to the
   merge base `fe17241`. The change each commit made is copied off it as a patch
   (+5 −0, +3 −1, +7 −0, one square per line) and set aside; HEAD leaves the branch for
   `main`'s tip; each patch lands on top as a new commit while git's own
   `Rebasing (1/3)` counter ticks; on "a new name" the three new commits' names roll in
   (`c9416e1`, `5c014c9`, `5e70d63`); the `feature` label moves to the new tip, the old
   commits turn into ghosts (no label reaches them any more) and git prints
   `Successfully rebased and updated refs/heads/feature.`
   *Rebase replays your commits on top of main.*
3. **A new name.** The commit object of `b2175a9` (`git cat-file -p`) under its full
   SHA-1. The highlight walks tree (the snapshot), parent, author, committer, message.
   Then the name dims while the parent, the tree and the commit time roll to their
   rebased values; author and message stay; the name is recomputed: `c9416e1…`.
   *Same change, new parent: a new commit.*
4. **The one rule.** `origin/feature` still points at the old commits (they are live
   again) and Sam has built `b631315` on them. Ana's `git push` is rejected
   (`! [rejected] feature -> feature (non-fast-forward)`); `--force-with-lease` goes
   through (`+ ed60c85...5e70d63 feature -> feature (forced update)`), `origin/feature`
   jumps and the old commits are ghosts again. In Sam's own window, `git fetch` reports
   the forced update and `git merge origin/feature` makes `c3e734f`; then the graph
   collapses into Sam's `git log --oneline`: each of Ana's three changes is there twice,
   under two hashes, and the twins light up pair by pair.
   *Rebase what only you have. Merge what is shared.*

Visual conventions: Ben blue, Ana green, Sam lilac (each dot carries its author's
initial); gold for the merge base and HEAD; amber for a new name; a dashed ring for a
commit no label reaches any more. Local labels sit above a commit, remote ones
(`origin/…`) below.

## What is real, and what is drawn

**Real** (`data/bake.py` builds the repository with git and writes `data/repo.json`;
it pins names, dates and the global config, so every run gives the same hashes, and it
asserts the story):

- Every commit, hash, message and author; the merge base `fe17241`; the diff stats of
  Ana's three commits (`git show --numstat`).
- The output of Ana's `git fetch`, of `git rebase origin/main` (`Rebasing (1/3)` …
  `(3/3)`, then `Successfully rebased and updated refs/heads/feature.`; in a terminal
  git rewrites the counter in place, as the film does), of `git push`, of
  `git push --force-with-lease`, of Sam's `git fetch` and `git merge origin/feature`,
  and Sam's `git log --oneline` (12 commits, Ana's three messages twice each).
- The commit objects before and after the rebase (`git cat-file`): only the `tree`,
  `parent` and `committer` lines differ; author and message are identical (asserted).
  `bake.py` recomputes each name as the SHA-1 of the object's bytes behind git's
  `commit <length>\0` header.
- Rebased at 2026-11-07 09:30 (+01:00): that is the new commit time,
  `1794040200 +0100`.

**Simplified for the film:**

- Of git's output, the film shows the lines that matter: the `From <remote>` /
  `To <remote>` lines (they name the throw-away folder), the `hint:` lines of the
  rejected push and the diffstat of Sam's merge are left out.
- Not every label is drawn: Ana's and Sam's local `main` (still at `fe17241`) and Sam's
  `origin/main` are left out. The graph shows Ana's repository, then Sam's from the
  moment his window opens.
- While git replays, the new commits are drawn unnamed (`·······`); their names appear
  on the narrator's "a new name". Git names each one as it makes it.
- The patch cards stand for what rebase replays (the change each commit made); git
  applies them with a three-way merge, which the film does not show.
- The spark that walks back to the merge base, and HEAD's hops, are drawn.

## Scenes

`Intro · Fork · Replay · Name · Rule · Outro`, each renderable alone; scene 2 starts
from scene 1's last picture. `./render.sh --stitch` joins them.

## Render

```bash
python3 data/bake.py                          # the repository (seconds); asserts the story
./render.sh replay --quick --check            # layout pass
MX_TRACE_DIR=$PWD/media/trace ./render.sh --stitch -q h   # the film, 1080p60, silent
```

Pacing knobs: `GR_VOICE=0` (ignore the recorded voice, pace for a reader at `GR_WPS`
words a second, default 2.6), `GR_QUICK=1` / `--quick`.

**Measured runtime:** 2 min 5 s (124.9 s at 1080p60): intro 14.0, Fork 23.4, Replay 25.6,
Name 22.0, Rule 28.4, outro 11.7. 18 narrated lines, 247 words. Each scene moves 61 to
76 % of the time (`tools/motioncheck.py`), with no still stretch of 1.5 s or more.

## The voice

`media/GitRebase_1080p60-narrated.mp4` is the film with its narration, and
`GitRebase_1080p60-narrated.srt` what is said and when.

The voice is Kokoro (82M parameters, voice `af_heart`, speed 0.95), run locally by
[mlx-audio](https://github.com/Blaizzy/mlx-audio): nothing is sent to a service. The
film is cut to the voice: `narration/voice.json` holds how long each line takes and
when each word starts, and the film follows it (`manimx.load_voice`).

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

- Each of the 37 cues gets its word 0.30 s after its picture starts to change
  (median; from 0.27 to 0.33 s), by the voice's own word timing.
- A speech recogniser that does not know the script (Whisper large-v3-turbo, local)
  was played the finished file: it wrote down every word of the script in order
  (247), with no difference; over the silent end card it wrote "thank you". Each word
  is heard 0.01 s from where it was placed (median; 95 % within 0.07 s).
- The video stream of the narrated file is the silent film's, bit for bit; the voice
  sits at -16 LUFS, true peak -2 dB.
- An independent review of every line and on-screen output against git and the baked
  data (a separate agent, given the film and the code, which re-ran the bake and got
  `repo.json` byte for byte) found seven wording problems and seven visual ones; all
  but one were fixed before this cut (the patch cards still name no file: the storyboard
  now says so). Among them: the push is refused because the server
  still has the old commits (not because of Sam); `git rebase main` would have had
  nothing new to replay without a fetch, hence `git fetch` and `origin/main`; commits
  turned into ghosts while `feature` still pointed at them; the new commits showed the
  old names for four seconds; HEAD sat over the wrong commit.

A recogniser checks words and timing. Whether the voice sounds right takes ears.

## Sources

- git 2.50.1 (Apple Git-155): the repository, its output and its objects (`data/bake.py`).
- Chacon S., Straub B., *Pro Git*, 2nd ed., §3.6 "Rebasing", "The Perils of Rebasing":
  "Do not rebase commits that exist outside your repository and that people may have
  based work on."
- git documentation: `git-rebase`, `git-push` (`--force-with-lease`), `git-cat-file`.

## Files

- `git_rebase.py`: the storyboard (docstring), the narration and the four scenes.
- `kit.py`: `Commit`, `route`, `patch_card`, `Terminal` (+ `TermStep`), `Roll`.
- `data/bake.py`, `data/repo.json`: the repository.
- `narration/`: `config.json`, `cues.json`, `voice.json`, `placement.json`,
  `heard.json`.
