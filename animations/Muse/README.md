# Meet Muse

What Meta's personal agent Muse is, how good it is, and why it matters. A short narrated
Manim film built on `manimx`, made in the look of the Lean French Law film
(`~/docs/editorai-film`, Remotion): a near-white paper and a night the lights go out into,
Didot for the name, Charter for the titles, one blue for Muse, a cold open cut on the beat,
and a bed of synthesised sound effects under the voice. As in every film of the series, a
view is its title and its picture: no captions, no source lines, no subtitles.

Two cuts, from the same code:

- **Sound effects only** (the default since 29 Dec 2026, `MU_SILENT=1`): no voice; the beats
  are timed from the script's words at 3.1 words a second (the script is never heard), a picture waits at most 1.8 s for its next change and 1.5 s at the end of a beat, every
  animation has its sound, and the bed is mastered on its own.
  `media/silent/Muse_1080p60-sound.mp4`, **runtime: 1:55** (115.4 s; 224 sounds; -16.5 LUFS, loudness range 4.7 LU, true peak -1.3 dBFS).
- **Narrated** (`MU_SILENT=0`): `media/Muse_1080p60-final.mp4`, **2:32** (151.5 s). Voice: 15
  lines, 301 words, Kokoro `af_heart` at speed 0.8, 152 words a minute. In the silent cut the
  two rivals' bars no longer dim (that only illustrated "both have newer versions now"); the
  chart carries the scorecard's date, "Sep 2026", in both.

Muse is one blue dot all the way through: it lives in the phone's header, flies out to its
own computer, sits in its cell behind Sentinel, starts the bar of its own model, and is the
first of the people of the last view.

## What it teaches

0. **Cold open.** Six errands Meta lists among Muse's work (a table, a flight, groceries, a
   calendar, invitations, a lowered bill), one per cut, fly into a ring round the name. Then
   the hook: a plain chatbot answers "Book a table" with instructions; Muse answers "Booked".
1. **Its own computer.** Muse is texted like a friend, in its app or in WhatsApp, but it
   lives on its own computer in Meta's cloud (Muse Secure VM): a browser, a terminal,
   files. The browser books the table; the deposit is paid with a one-time card once you
   allow it on the phone; the terminal writes the tool the task lacks (a nut check of the
   menu). The app is closed and the lights go out: the computer keeps working through the
   evening and the phone wakes for a yes.
2. **Who holds the keys?** The computer opens: Muse's cell, Sentinel's cell, a wall, a door
   to the internet. Your keys (mail, calendar, Instagram) go straight to Sentinel's vault,
   never through Muse. A request to a scam site is stopped at Sentinel; the invitations
   wait for your Allow, then go out. Muse holds a stand-in key; the request is checked at
   Sentinel and the real mail key goes on at the door. One catch, said and drawn: Meta can
   still get into the computer to run the service, and by default your chats help train its
   models (a dashed line to a "Meta" card, a "training" switch that is on).
3. **How good is it?** OSWorld 2.0, the share of tasks fully finished (Meta's "binary"
   score), on Meta's scorecard of 2 Sep 2026: Muse Spark 1.2 17.9 %, Muse Spark 1.3 32.0 %
   (×1.8, "nearly doubled"), Claude Opus 5 31.4 %, GPT-5.6 Sol 27.3 %. A crop of Meta's own
   scorecard row is shown as it was published. The rows sort: 1.3 is neck and neck with
   Opus 5 and ahead of GPT-5.6 Sol; the two rivals then dim ("both have newer versions now").
4. **Who gets one?** Meta calls it "the first personal agent built for everyone" (said as
   Meta's words). A free tier ($0); WhatsApp's more than three billion monthly users fill a
   disc ("in a growing list of countries": Muse is not available everywhere); since December
   Muses team up in small groups (Muse Network); everyone falls into a ring round the name.
   Last line: "A chatbot tells you how. Muse does it, and asks before it spends or sends." 

Colour is identity: blue is Muse and what it does, amber is Sentinel, green a yes, red a no.

## Sources

- Meta, *Introducing Muse: The World's First Personal AI Agent Built for Everyone*, 8 Sep
  2026: https://about.fb.com/news/2026/09/introducing-muse-personal-ai-agent/ (the agent
  "actually does the work"; app or WhatsApp; Muse Secure VM, "its own dedicated computer in
  the cloud"; keeps working after the app is closed and comes back "when it needs approval";
  Sentinel; no visibility into passwords; Link by Stripe; "free for most of what people
  need, with subscription plans"; "the world's first personal AI agent built for
  everyone", Meta's own words, attributed as such in the narration).
- Muse, *How We Built Safety Into Muse* (Tarek Sheasha), 8 Sep 2026:
  https://muse.ai/blog/security-and-safety-for-ai-agents-our-approach-with-muse (two
  isolated security domains on one machine; Sentinel "is the sole permission authority for
  connector actions and network egress"; "Muse proposes actions, but only Sentinel can grant
  permission"; credentials stored in the VM; code in the runtime only sees a "surrogate"
  token, which Sentinel replaces with the real credential "at the network boundary").
- Muse, *How We Designed Muse*, 8 Sep 2026: https://muse.ai/blog/how-we-designed-muse
  ("its own computer, with a file system and a terminal, so it can write its own code and
  build the tools a task needs"; a full web browser to "fill out forms, and complete
  transactions").
- Meta, *Introducing Muse Spark 1.3*, 2 Sep 2026:
  https://research.meta.ai/blog/introducing-muse-spark-1-3 (benchmark scorecard, OSWorld 2.0
  "agentic computer use"; binary: Muse Spark 1.3 (max) 32.0, Muse Spark 1.2 (xhigh) 17.9,
  GPT 5.6 Sol (max) 27.3, Opus 5 (max) 31.4; partial credit: 66.9 / 47.6 / 62.7 / 68.3).
  These are Meta's own numbers, at the reasoning setting Meta gives each model (1.2 at
  xhigh, the others at max), so the jump is not only the change of version; the narration
  says "on Meta's own scorecard in September". The film charts the binary score because it
  reads as "tasks fully finished". `assets/scorecard_osworld.png` is a crop of that
  scorecard (its header and OSWorld row), shown as published. Newer models have shipped
  since (Claude Opus 5.5 and 5.6, newer GPT versions; Meta's own Muse Wonder, 12 Oct, which
  Meta says will "soon" power Muse), hence "at launch" and "both have newer versions now".
  The Muse Spark 1.3 evaluation report (23 Oct 2026) confirms that variants of Muse Spark
  1.3 power Muse.
- Meta, *Muse Network: Connect Your Muses and Get More Done Together*, 21 Dec 2026:
  https://about.fb.com/news/2026/12/muse-network-connect-your-muses-and-get-more-done-together/
  ("plan a week-long trip with everyone's input"; Muses "work together in the background").
- TechCrunch, *Meta debuts its Muse AI agent. Will consumers trust it?*, 8 Sep 2026:
  https://techcrunch.com/2026/09/08/meta-debuts-its-muse-ai-agent-will-consumers-trust-it/
  (free to use, Power $20 and Maximum $100 a month as usage grows).
- WhatsApp's "more than 3 billion monthly users": Meta, Q1 2025 results call. The counter
  ends on "3,000,000,000+". Muse itself launched in the US (8 Sep 2026); Meta's newsroom
  confirms Singapore (27 Oct) and Australia (17 Nov), and the press reports more countries
  since; it is not available everywhere, hence "in a growing list of countries".
- On what Meta can still reach, and training: the security post above (Meta may access VM
  data "when necessary to support, secure or operate the service"; interactions are used to
  train Meta's models unless you opt out with a switch in Muse's settings). The fully
  encrypted Muse Confidential VM was announced for "later this year".
- Independent fact-check of the script (a fresh agent, 29 Dec 2026) against these sources;
  it changed the payment (now approved, one-time card), the keys (straight to the vault, the
  mail key swapped after Sentinel's check), the chart (binary, dated), the attributions
  ("Meta says"), and added the catch.

## What is made up

The restaurant (Bistro Lucia), the booking, the deposit, the guests, the nut allergy, the
`nut_check.py` script and its output, the invitations, the clock's times, the sites
(`mail`, `calendar`, `free-gift.biz`) and the six errand cards are illustrations, drawn for the
film from examples Meta gives (reservations, invites, dietary restrictions, selling a car,
lowering a bill). The phone, the windows and Sentinel's hexagon are drawings, not
screenshots of Meta's apps. A key stands for a credential, an envelope for a request.

Simplified on purpose: the film does not draw the classifiers, the human-approval dialog
routing, the eBPF egress filter or the browser sub-agent; Sentinel's vault stands for
`hatch-authd` (the credential store on the same machine, outside Muse's cell). The stand-in
key swapped at the door is the mechanism for app tokens (OAuth); website passwords are
typed into a separate secure screen and filled in for Muse without it reading them, which
the narration covers with "Meta says Muse never sees your passwords". The disc of dots is a picture of
"three billion", not a census: 1,300 dots.

## Sound

`tools/sfx.py` makes the bed: one chord per view (`narration/sound.json`), ducked under the
voice, and small sounds for what happens on screen (a clack per cut, keys while text is
typed, a knock where something lands, air where something moves, a crack where Sentinel says
no). Every scene, rendered with `MX_SFX_DIR`, writes when each sound happens
(`media/sfx/<Scene>.json`). Synthesised from sines and filtered noise: no samples.

Machine-checked, not yet heard by a person: Whisper (large-v3-turbo) hears the script word for
word apart from numbers written as digits; 49 cues land a median 0.30 s before their word.
`assets/scorecard_osworld.png` is git-ignored like every PNG here: `git add -f` it with the film.

## Render

The sound-effects cut (render into its own media folder, so the narrated clips stay):

    MX_MEDIA_DIR=$PWD/media/silent MX_SFX_DIR=$PWD/media/silent/sfx ./render.sh full -q h
    MX_MEDIA_DIR=$PWD/media/silent ~/.cache/manimx/venv/bin/python ../../tools/sfx.py . --no-voice

The narrated cut (`MU_SILENT=0` on every command):

    ./render.sh own --quick --check                          # one view, 480p, edge scan + contact sheet
    ~/.cache/manimx/venv/bin/python ../../tools/narration/cue_times.py .   # after a script change
    <mlx python> ../../tools/narration/speak.py .            # the voice (Kokoro, local)
    MX_SFX_DIR=$PWD/media/sfx ./render.sh full -q h          # the film, 1080p60, with its sound events
    ~/.cache/manimx/venv/bin/python ../../tools/narration/place.py .      # the voice under the film
    ~/.cache/manimx/venv/bin/python ../../tools/sfx.py .                  # the bed: media/Muse_1080p60-final.mp4
