# Did Anthropic Break RSA?

What AI found in the maths that guards the internet. A short, narrated, house-style
Manim film built on `manimx`, about the **5 December 2026 joint statement by Anthropic
and OpenAI**: while testing unreleased models, both labs "separately found weaknesses in
some of the cryptography that protects the internet". The film explains what RSA is, why
the world runs on it, what would break it, what actually happened, and why the answer to
the title is no.

The film has a voice (Kokoro, a text-to-speech model run on this machine) and no music;
it is cut to the voice. Each scene keeps one caption, its takeaway.

## What it teaches, scene by scene

1. **The lock.** RSA on a clock of 3233 hours: 61 × 53 = 3233 is public, the primes are
   secret. The message 65 is locked by raising it to the power 17 on that clock: it hops
   and lands on 2790. The private number 2753 (17 × 2753 = 15 × 60 × 52 + 1, so it comes
   from 61 and 53) unlocks it: 2753 hops land back on 65. Then the real thing: the two
   135-digit primes of RSA-896, multiplied in under a millionth of a second on this Mac
   (the measured time is on screen); going back took 30 GPU-years (Stephen Weis, an
   Anthropic engineer, with Claude, 19 Sep 2026). The keys in use today have 617 digits,
   like RSA-2048, which nobody has ever split.
   *The whole secret: which two primes make the number.*
2. **Everywhere.** Real TLS 1.3 handshakes with 14 banks, payment networks and big sites,
   measured on 7 Dec 2026. Key exchange: 12 use X25519 + ML-KEM (a hybrid with a
   post-quantum half), 2 X25519 alone. Certificate: 6 RSA 2048, 8 EC P-256.
   *Every connection: a shared secret, then a proof of identity.*
3. **Two ways in.** Every RSA factoring record since 1991 (330 bits) to 2026 (RSA-260,
   862 bits, Cognition with Devin; RSA-896, Anthropic with Claude), against the 2048-bit
   line: by the number field sieve's standard rough estimate, 2048 bits is tens of
   billions of times the work of 896 (2^35). Then Shor's idea on the toy clock: 11^x
   repeats every 52 steps; 11^26 = 2439 on the clock, and 2438 and 2440 share the primes
   53 and 61 with 3233. A big quantum computer would find that rhythm for real keys, and
   would break elliptic curves too; Gidney (2025) estimates under a million noisy qubits
   for under a week (one estimate, for RSA-2048); none exists. Traffic protected only by
   RSA or curves can be recorded now and read later, by a quantum computer or a better
   attack (the NSA: adversaries are already collecting it).
   *Two threats: a faster method, or a quantum computer.*
4. **What actually happened.** A timeline. 19 Sep: RSA-896, no new method; Weis: "It does
   not impact the security of deployed RSA-2048 keys", but RSA-1024 keys "are vulnerable
   to many actors with data center-level fleets of GPUs". 30 Nov: Anthropic's lattice
   papers, a quantum attack whose scale the Cryptography Incident Review Group calls
   "galactic", and which the joint statement calls "unrelated". 2 Dec: the NSA tells
   national security systems to "immediately accelerate the transition to post-quantum
   cryptography", while ONCD, NSA and CISA say recent advances "do not present an
   immediate and widespread threat". 5 Dec: the joint statement, its phrases lit as the
   narrator names them, including that the weaknesses were reported to the US
   government. Then what is not confirmed: which maths, whether it needs a quantum
   computer (experts think not), what it costs; the methods are not published.
   *Real weaknesses, always there. No algorithm named.*
5. **Which lock?** The evidence: the FT's sources say RSA-2048 is intact; the NSA
   checklist, shown at length, flags "elliptic curves other than P-384 or P-521" and
   still names "RSA 3K" for roots. Elliptic curves as hops on a toy curve
   (y² = x³ + 7 mod 97, 79 points, 29 hops from G to Q). The ladder of security bits
   (NIST SP 800-57: RSA-2048 112, P-256 128, P-384 192; minimum 112) and the unconfirmed
   rumour that the attack cuts N-bit curves to N/3 bits (P-256 to about 85, P-384 to 128).
   *Probably not RSA. If the rumour holds: weaker, not broken.*
6. **What now.** The TLS table again, with who signed each certificate: the curve half of
   every key exchange dims, the ML-KEM half holds (12 of 14); the 2 curve-only exchanges
   and the 4 certificates signed by P-256 authorities are flagged (Chrome plans to stop
   trusting P-256 CA keys from 15 March 2027); both labs are moving their own systems in
   the first half of 2027.
   The three pictures in miniature with their verdicts: RSA-2048 not broken (1024-bit
   keys now within reach), 256-bit curves probably weaker, ML-KEM not affected
   (post-quantum certificates come next).
   *RSA-2048 stands. Half the fix is already in your browser.*

Visual conventions: public numbers and RSA sky, secrets (primes, the private key) gold,
the message amber, elliptic curves lilac, post-quantum (ML-KEM, lattices) mint.

## What is real, and what is drawn

**Real** (`python3 -I data/bake.py` writes `data/facts.json` and asserts every claim):

- The RSA challenge numbers, their factors and the dates they fell: Wikipedia, "RSA
  numbers" (raw wikitext, 7 Dec 2026, `data/raw/`). Every factored number is re-checked
  (p × q = N, both prime, digits and bits as listed). RSA-896's N, p, q also match
  Weis's own page (`data/raw/rsa-896.html`), whose sentences on Claude, the GPUs, the 30
  GPU-years and RSA-2048 are asserted verbatim.
- The multiplication time: Python multiplying RSA-896's two primes on this Mac (Apple M4
  Max, best of 7 × 200,000; about 170 ns, a little different on every bake).
- "Tens of billions of times the work": the ratio of the number field sieve's heuristic
  cost L(n) = exp((64/9)^(1/3) (ln n)^(1/3) (ln ln n)^(2/3)) at 2048 and 896 bits
  (3.5 × 10^10, 2^35). It is the standard rough estimate, not a measurement.
- The toy key (p = 61, q = 53, e = 17, d = 2753, m = 65, c = 2790), its hops, the period
  of 11 (52) and the factors it yields; the toy curve, its 79 points and the 29 hops.
- The TLS table: `data/tls.py`, one OpenSSL 3.6.3 handshake per site, 7 Dec 2026 21:48
  UTC, offering Chrome's key exchanges (X25519MLKEM768, X25519, P-256, P-384). The site
  list was fixed before anything was measured. Results can differ by client, location
  and day.
- Quotations are verbatim (joint statement, NSA, CIRG, Weis), cut only with "...".

**Drawn or simplified:**

- "A clock of 3233 hours" is arithmetic modulo 3233; real RSA also pads messages and
  uses much larger e and d. The toy key is the textbook one.
- Which cryptography the labs found weak is not public, nor whether the attack needs a
  quantum computer or what it costs; the film says so. It shows the evidence (FT's
  sources, the NSA checklist, Chrome) and says "probably not RSA"; the 85-bit figure is
  labelled a rumour, and "weaker, not broken" is said of the rumour, not as a finding.
- Not checked by `bake.py` (typed from the cited sources): the NIST security levels,
  Gidney's estimate, Chrome's date, the labs' migration date, the FT report, and the
  quotations, which have no local copy.
- The qubit figure is one published estimate (Gidney, 2025), not a requirement.

## Sources

- Anthropic and OpenAI, *Joint statement on recent advances in cryptography*, 5 Dec 2026:
  anthropic.com/news/joint-statement-cryptography, openai.com/index/joint-statement-recent-advances-cryptography
- ONCD, NSA, CISA, *Joint Statement on Recent Advances in Cryptographic and Cybersecurity
  Capabilities*, 2 Dec 2026 (cisa.gov); NSA press release and advisory *Immediate Actions
  to Push Toward Post-Quantum*, 1-2 Dec 2026 (quoted via words.filippo.io/nsa-advisory and
  schneier.com)
- Cryptography Incident Review Group, *Initial Assessment of Anthropic's Findings on
  Lattice Cryptography*, 30 Nov 2026 (cirg.org/statements/1); the papers:
  github.com/anthropics/formal-math/tree/main/lattices
- S. A. Weis, *RSA-896*, 19 Sep 2026 (saweis.net/posts/rsa-896.html); Wikipedia, *RSA numbers*
- Financial Times, 3 Dec 2026, citing two people familiar with the matter (via
  postquantum.com and decrypt.co)
- Google, *Keeping HTTPS connections safe in Chrome*, Dec 2026 (P-256 CA keys distrusted
  from 15 Mar 2027)
- J. D. Cook, *Cryptography rumors are getting more specific*, 5 Dec 2026 (the N/3 rumour)
- C. Gidney, *How to factor 2048 bit RSA integers with less than a million noisy qubits*, 2025
- NIST SP 800-57 Part 1 Rev. 5, security strengths
- S. Goldwasser, Fortune, 4 Dec 2026 (context)

## Scenes

`Intro · Lock · Everywhere · Ways · Happened · Which · Now · Outro`, each renderable
alone; `BreakRSAFilm` is the whole film.

## Render

```bash
./render.sh lock --quick --check      # layout pass + edge scan + contact sheet
./render.sh full -q h                 # final 1080p60 (slow: run in background)
```

`BR_VOICE=0` paces the film for a reader (`BR_WPS` words a second) instead of the
recorded voice; `BR_QUICK=1` / `--quick` collapses holds.

## The voice

Kokoro `af_heart`, speed 0.95, through the shared pipeline in `tools/narration/`
(`narration/config.json` says how numbers and names are handed to the voice):

```bash
~/.cache/manimx/venv/bin/python tools/narration/cue_times.py animations/BreakRSA
~/docs/mlx-audio/.venv/bin/python tools/narration/speak.py animations/BreakRSA
~/.cache/manimx/venv/bin/python tools/narration/cue_times.py animations/BreakRSA
# render every scene at 1080p60, stitch to media/BreakRSAFilm_1080p60.mp4, then:
~/.cache/manimx/venv/bin/python tools/narration/place.py animations/BreakRSA
~/docs/mlx-audio/.venv/bin/python tools/narration/listen.py animations/BreakRSA
```

**Measured runtime:** 5 min 57 s (357.3 s) for `media/BreakRSA_1080p60-narrated.mp4`
(1080p60, voice at -16 LUFS, subtitles in `BreakRSA_1080p60-narrated.srt`), of which
4 min 53 s is speech (755 words). Checked by machine, not yet by ear: Whisper heard 765
of 770 words (the rest are spellings, e.g. "5th" for "fifth"), the 93 cues land a median
0.30 s before their word, and nothing outside the title cards stands still for 3 s.

**Review.** Two independent fact-checks (the whole film, then the rewritten script)
changed the framing: the government's "no immediate and widespread threat", what is not
confirmed, RSA-1024, the certificates half of the post-quantum move, and hedges on
everything that rests on a rumour or an expert reading.
