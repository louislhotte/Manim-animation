"""Did Anthropic Break RSA? What AI found in the maths that guards the internet.

A short film made to be narrated (``voice`` / ``cue``), about the 5 December 2026 joint
statement by Anthropic and OpenAI ("while testing unreleased models, researchers ...
found weaknesses in some of the cryptography that protects the internet"). It explains
what RSA is, why the world runs on it, what would break it, what actually happened,
and why the answer to the title is no. Every number is computed or measured in
``data/bake.py`` (sources in its docstring and in the README).

STORYBOARD (question | hero visual | what moves | takeaway)

    1 lock        what is RSA?             a clock of 3233 hours; 61 x 53 = 3233;
                  then the real RSA-896 primes, their product, and the 617-digit RSA-2048
                  | the message 65 hops around the clock and lands on 2790; the private
                  key spins 2753 hops and lands back on 65; two 135-digit walls fuse into
                  one in well under a microsecond, and coming back took 30 GPU-years; the
                  270-digit wall grows into RSA-2048
                  | "The whole secret: which two primes make the number."
    2 everywhere  who relies on it?        the TLS table, measured on 7 Dec 2026: 14 banks,
                  payment networks and big sites; key exchange and certificate
                  | rows connect one by one; the key-exchange column lights (X25519 lilac,
                  ML-KEM mint), then the certificate column (RSA sky, P-256 lilac); tallies
                  count up
                  | "Every connection: a shared secret, then a proof of identity."
    3 ways        what would break it?     every factoring record since 1991, against the
                  2048-bit line; then 11^x on the clock of 3233, repeating every 52 steps
                  | the record staircase climbs to 896 (2026: Cognition, Anthropic); the
                  gap to 2048 opens (tens of billions of times the work); the dots of 11^x sweep
                  in, the first period slides onto the next two; the rhythm yields 61, 53;
                  packets flow into "recorded now"
                  | "Two threats: a faster method, or a quantum computer."
    4 happened    what did they do?        a timeline Sep -> Dec 2026 and, for each event,
                  its real artifact (the RSA-896 digits, a lattice, the NSA's words, the
                  joint statement itself)
                  | the timeline lights event by event; the statement's phrases light up
                  as the narrator names them
                  | "Real weaknesses, always there. No algorithm named."
    5 which       was it RSA?              the evidence (FT, NSA checklist); a toy elliptic
                  curve, y^2 = x^3 + 7 mod 97; the bits-of-security ladder
                  | clues attach to RSA (intact) and to curves (flagged); a point hops 29
                  times across the curve; the P-256 bar drops to a dashed 85 (rumour),
                  under the NIST line at 112
                  | "Probably not RSA. If the rumour holds: weaker, not broken."
    6 now         so, what now?            the TLS table again, with who signed each
                  certificate; then the three pictures in miniature
                  | the curve half of each key exchange dims, the ML-KEM half holds; two
                  curve-only rows and four P-256 authorities are flagged; verdicts land
                  | "RSA-2048 stands. Half the fix is already in your browser."

Persistent motif: the clock of 3233 (scenes 1 and 3) and hops on a finite world (the
clock, the curve); the walls of real digits (1, 4, 6); the TLS table (2 and 6).

Data: ``data/facts.json`` (``python3 -I data/bake.py``; the TLS rows from
``data/tls.py``). Scenes render alone (``./render.sh lock --quick --check``).
Pacing: ``BR_VOICE=0`` (pace for a reader at ``BR_WPS``), ``BR_QUICK``.
"""

from __future__ import annotations

import json
import os
import sys
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

import numpy as np
from manimx import *

from kit import *  # noqa: F403

F = json.loads((HERE / "data" / "facts.json").read_text())
VOICE = load_voice(HERE / "narration" / "voice.json", "BR")
T = F["toy"]
TLS = F["tls"]
NS = round(F["multiply"]["seconds"] * 1e9)  # ns to multiply the two RSA-896 primes
RATIO = F["nfs"]["ratio"]  # the 2048-bit job over the 896-bit one: "tens of billions"
assert 1e10 <= RATIO < 1e11 and len(TLS["hybrid"]) == 12 and len(TLS["plain"]) == 2
assert len(TLS["rsa_leaf"]) == 6 and len(TLS["ec_leaf"]) == 8 and T["c"] == 2790 and T["d"] == 2753
assert TLS["measured"].startswith("2026-12-07")  # "On December 7th"
assert NS < 1000  # "under a millionth of a second"

NOTES = {
    "lock": f"Toy key: the textbook 61 × 53. RSA-896: S. A. Weis, 19 Sep 2026, with Claude. "
            f"Timing: this Mac ({F['multiply']['machine'].split(',')[0]})",
    "everywhere": "Measured on 7 Dec 2026: TLS 1.3 handshakes with OpenSSL 3.6, offering what Chrome offers",
    "ways": "Records: Wikipedia, \"RSA numbers\". Work: the number field sieve's standard rough estimate. "
            "Qubits: Gidney, 2025",
    "happened": "Sources: saweis.net · cirg.org · NSA and CISA, 2 Dec · Anthropic and OpenAI joint statement, 5 Dec 2026",
    "which": "FT, 3 Dec, two sources · NSA advisory, Dec 2026 · NIST SP 800-57 · the 85 bits is a rumour, not a finding",
    "now": "Measured on 7 Dec 2026. Chrome: Google, 3 Dec 2026. Migration dates: joint statement, 5 Dec 2026",
}

# ---- the narration (one entry per beat) ---------------------------------------------- #
INTRO_VO = ("On December fifth, Anthropic and OpenAI said their researchers, testing unreleased AI models, "
            "found weaknesses in some of the internet's cryptography. Did they break RSA?")
VO = {
    "lock": [
        "RSA is a lock made of two prime numbers. Multiply 61 by 53, and you get 3233. "
        "That product is public.",
        "Anyone can lock a message: raise 65 to the power 17, on a clock with that many hours. "
        "It lands on 2790.",
        "Only the owner can unlock it, with a number worked out from 61 and 53. "
        "Raise 2790 to that power, and 65 comes back.",
        "Real keys use far bigger primes. Here are two with 135 digits each: this Mac multiplies them "
        "in under a millionth of a second.",
        "Going back took 30 GPU-years: a record, set in September by an Anthropic engineer, "
        "with Claude's help.",
        "Today's RSA keys usually have 617 digits, like this one. No one has ever split it.",
    ],
    "everywhere": [
        "That lock, or a cousin of it, is in almost every connection you make. On December 7th, "
        "we connected to fourteen banks, payment networks and big sites.",
        "Each uses this maths twice. First, to agree on a secret key in public: an elliptic curve, "
        "X25519, now mostly paired with ML-KEM, built to resist quantum computers.",
        "Second, to prove who is answering: a certificate, vouched for by an authority. Six sites "
        "sign with RSA, eight with an elliptic curve, P-256.",
        "Payments, transfers, software updates, messages: all of it assumes these problems stay hard.",
    ],
    "ways": [
        "There are two ways to pick this lock. One is a faster way to split numbers. "
        "Records have climbed since 1991.",
        "This year, AI agents ran the old method on fleets of GPUs to reach 896 bits. But 2048 bits "
        "is still tens of billions of times more work, unless someone finds a new idea.",
        "The other way is a quantum computer. Powers of 11, on the same clock, repeat every 52 steps.",
        "That rhythm gives away 61 and 53. For real keys, only a big quantum computer could find it, "
        "with Shor's algorithm, which breaks elliptic curves too.",
        "One estimate: under a million noisy qubits, and none exists yet. But traffic protected only by "
        "RSA or curves can be recorded now and read later, by a quantum computer or a better attack. "
        "The NSA says it is being collected.",
    ],
    "happened": [
        "So what did Anthropic do? In September, the record you saw: no new method, though its author "
        "warns that 1024-bit keys are now within reach.",
        "On November 30th, Anthropic's lattice papers: a quantum attack on the maths of the new standards, "
        "so costly that reviewers called it galactic. Unrelated, the labs say.",
        "Then the real news. Testing unreleased models, both labs found weaknesses in widely used "
        "cryptography, and reported them to the US government.",
        "On December 2nd, the NSA urged those running national security systems to speed up their move to "
        "post-quantum cryptography, while the government saw no immediate, widespread threat.",
        "The joint statement names no algorithm. The weaknesses are in the mathematics, always existed, "
        "spare the post-quantum standards, and are no immediate threat to the public.",
        "Not confirmed: which maths, whether it needs a quantum computer, though experts think not, "
        "and what it costs. The labs aren't publishing their methods.",
    ],
    "which": [
        "Was it RSA? Probably not: the Financial Times' sources say RSA-2048 is intact, and experts "
        "read the NSA's checklist as pointing at 256-bit elliptic curves.",
        "Elliptic curves are RSA's cousin. Hopping between a curve's points is easy; counting the hops, "
        "from where you landed, is the hard problem.",
        "Security is counted in bits, and each bit doubles the work. RSA-2048 is rated 112 bits, the "
        "usual 256-bit curves 128. An unconfirmed rumour says about 85 now.",
        "That would be weaker, not broken: still a huge computation per key, but below the 112-bit "
        "minimum. P-384, the NSA's choice, would still clear it.",
    ],
    "now": [
        "Back to our fourteen connections. Twelve already mix ML-KEM into their key exchange: if the "
        "curve half weakens, the lattice half still guards the secret.",
        "Two rely on the curve alone, and four certificates hang on P-256 authorities, which Chrome plans "
        "to drop in March. Both labs are moving their own systems in the first half of 2027.",
        "So, did Anthropic break RSA? By every account so far, no. What is new is where a weakness turned up: "
        "in maths trusted for decades, while testing AI models, reported to the government first.",
        "Cryptography earns trust by surviving attacks. The 256-bit curves seem to have bent. Half of the "
        "replacement is already in your browser; the half for certificates is on its way.",
    ],
}

STATEMENT = [
    "In recent months, while testing unreleased models, researchers at Anthropic and OpenAI",
    "separately found weaknesses in some of the cryptography that protects the internet.",
    "The weaknesses are in the underlying mathematics and have always existed.",
    "These findings do not affect NIST's post-quantum standards",
    "and they aren't an immediate threat to the public.",
    "We promptly reported these weaknesses to the US government ...",
]


def year_of(d):
    """'2026-09-19' or '1992-04' -> a fractional year."""
    parts = [int(x) for x in d.split("-")]
    y, m, dd = parts[0], parts[1] if len(parts) > 1 else 6, parts[2] if len(parts) > 2 else 15
    return y + (date(y, m, dd) - date(y, 1, 1)).days / 365.25


def chain_sign(*pairs, fs=30, buff=0.22):
    """A row like 61 × 53 = 3233 from (text, colour) pairs; chips for numbers."""
    items = []
    for s, c in pairs:
        if c is None:
            items.append(line_txt(s, fs=fs, color=MUTED))
        else:
            items.append(chip(s, c, fs=fs, h=0.72, fill=0.16, weight="BOLD"))
    return VGroup(*items).arrange(RIGHT, buff=buff)


class _Common(NarratedMixin):
    pace = Pace.from_env("BR", read=2.6, delay=1.0, anim_slow=1.0, end_hold=2.0)
    TITLE = "Did Anthropic Break RSA?"
    SUBTITLE = "What AI found in the maths that guards the internet"
    TAGLINE = "the December 2026 disclosure, from first principles"
    RECAP = "RSA-2048 stands. Half the fix is already in your browser."
    RULE_COLOR = GOLD
    TRACE_ENV = "BR_TRACE"
    VOICE = VOICE
    WPS = VOICE["words_a_second"] if VOICE else float(os.environ.get("BR_WPS", 2.6))
    VO_PAD = 0.6
    SCENES = ("lock", "everywhere", "ways", "happened", "which", "now")

    def intro_emblem(self):
        ring = Circle(radius=0.22, color=MUTED).set_stroke(MUTED, 3)
        dot = Dot(ring.point_at_angle(np.pi / 2 - 2 * np.pi * 65 / 3233), radius=0.06, color=MSG_C)
        return VGroup(ring, dot)

    def say(self, text, color=INK, fs=None, y=CAPTION_Y + 0.12, weight="MEDIUM"):
        """The caption, a little higher: clear of the source line under it."""
        return super().say(text, color=color, fs=fs, y=y, weight=weight)

    def chapter(self, label, color, note):
        h = self.section_header(label, color)
        foot = self.note(note)
        self.play(FadeIn(h, shift=DOWN * 0.2), FadeIn(foot), run_time=0.5)
        return h

    def amb(self, *mobs, amp=0.06):
        return lambda rt: throbs(list(mobs), rt, amp=amp)

    # ---- what the waits show: the thing under discussion pulses ---------------- #
    def setup(self):
        super().setup()
        self._ambient = None

    def watch(self, *mobs, color=GOLD, every=1.4, style="ring"):
        """From now on, every wait for the narrator (cue, hold, settle) shows ``mobs``
        as the thing being talked about: a ring that leaves it (``ring``), its outline
        lighting up (``glow``, for cells packed in a table) or a swell (``throb``, for
        markers with labels close by). Mobjects that have left the stage are skipped."""
        self._ambient = self.pulse(*mobs, color=color, every=every, style=style)

    def watch_with(self, ambient):
        self._ambient = ambient

    def on_stage(self, m):
        return any(m is x or m in x.get_family() for x in self.mobjects)

    def pulse(self, *mobs, color=GOLD, every=1.4, style="ring"):
        def ping(m):
            if style == "glow":
                return glow(m, color, width=6, rt=0.9)
            if style == "throb":
                return Throb(m, 0.9, period=0.9, amp=0.35)
            if style == "halo":  # a ring that stays inside the gap to the labels around it
                ring = Circle(radius=max(m.width, m.height) / 2 + 0.01).move_to(m)
                ring.set_stroke(color, 3.5).set_fill(opacity=0)
                return Succession(FadeIn(ring, run_time=0.1),
                                  ring.animate(run_time=0.8, rate_func=rate_functions.ease_out_cubic)
                                  .scale(1.95).set_stroke(opacity=0),
                                  FadeOut(ring, run_time=0.01))
            if max(m.width, m.height) < 0.7:
                ring = Circle(radius=max(m.width, m.height) / 2 + 0.1).move_to(m)
                ring.set_stroke(color, 4).set_fill(opacity=0)
                return Succession(FadeIn(ring, run_time=0.12),
                                  ring.animate(run_time=0.75, rate_func=rate_functions.ease_out_cubic)
                                  .scale(2.2).set_stroke(opacity=0),
                                  FadeOut(ring, run_time=0.01))
            return ripple(m, color=color, run_time=0.9)

        def amb(rt):
            live = [m for m in mobs if self.on_stage(m)]
            if not live:
                return [Wait(rt)]
            n = max(1, int(rt // every))
            seq = []
            for _ in range(n):
                seq += [AnimationGroup(*[ping(m) for m in live]), Wait(max(0.01, every - 0.9))]
            left = rt - n * every
            if left > 0.02:
                seq.append(Wait(left))
            return [Succession(*seq)]

        return amb

    def cue(self, phrase, lead=0.3, ambient=None):
        return super().cue(phrase, lead, ambient if ambient is not None else self._ambient)

    def hold(self, extra=0.0, floor=0.3, ambient=None):
        return super().hold(extra, floor, ambient if ambient is not None else self._ambient)

    def wipe(self, rt=None):
        self._ambient = None
        return super().wipe(rt)

    def show(self, *anims, rt=0.6):
        self.play(*anims, run_time=rt)

    # ====================================================================== #
    # 1 · The lock
    # ====================================================================== #
    def scene_lock(self):
        self.chapter("1 · The lock", SKY, NOTES["lock"])
        vo = VO["lock"]
        n = T["n"]
        ring = Ring(n, center=(-3.55, -0.35), radius=2.3)
        hours = line_txt(f"a clock of {n} hours", fs=20, color=MUTED).move_to(ring.c + DOWN * (ring.r + 0.34))

        # the panel on the right: 61 × 53 = 3233, the public key, the private key
        X = 3.35
        eq = chain_sign(("61", SEC_C), ("×", None), ("53", SEC_C), ("=", None), (str(n), PUB_C))
        eq.move_to([X, 1.95, 0])
        p_chip, q_chip, n_chip = eq[0], eq[2], eq[4]
        sec_tag = line_txt("secret: the primes", fs=19, color=SEC_C).next_to(VGroup(p_chip, q_chip), DOWN, buff=0.16)
        pub_tag = line_txt("public", fs=19, color=PUB_C).next_to(n_chip, DOWN, buff=0.16)

        pub_key = VGroup(line_txt("public key", fs=21, color=MUTED),
                         chip(f"{n}, {T['e']}", PUB_C, fs=26, h=0.6, weight="BOLD")).arrange(RIGHT, buff=0.3)
        pub_key.move_to([X, 0.7, 0])
        lock_f = power("65", "17", f"on the clock  =  {T['c']}", base_c=MSG_C, exp_c=PUB_C)
        lock_f.move_to([X, 0.0, 0])
        priv_key = VGroup(line_txt("private key", fs=21, color=MUTED),
                          chip(str(T["d"]), SEC_C, fs=26, h=0.6, weight="BOLD")).arrange(RIGHT, buff=0.3)
        priv_key.move_to([X, -0.95, 0])
        unlock_f = power(str(T["c"]), str(T["d"]), "on the clock  =  65", exp_c=SEC_C)
        unlock_f.move_to([X, -1.65, 0])
        why = line_txt(f"17 × 2753 = 15 × (60 × 52) + 1", fs=21, color=MUTED, font=MONO)
        why.move_to([X, -2.45, 0])
        why_lab = line_txt("60 = 61 − 1,  52 = 53 − 1", fs=19, color=MUTED).next_to(why, DOWN, buff=0.1)

        # beat 1: two primes, their product, the clock
        self.voice(vo[0])
        self.cue("two prime")
        self.play(FadeIn(p_chip, scale=0.8), FadeIn(q_chip, scale=0.8), FadeIn(eq[1]), run_time=0.6)
        self.watch(p_chip, q_chip, color=SEC_C)
        self.play(FadeIn(sec_tag, shift=UP * 0.1), run_time=0.4)
        self.cue("Multiply")
        self.play(FadeIn(eq[3]), run_time=0.4)
        self.cue("you get")
        self.play(FadeIn(n_chip, shift=LEFT * 0.2), run_time=0.6)
        self.cue("public", ambient=self.amb(n_chip))
        self.play(FadeIn(pub_tag, shift=UP * 0.1), Create(ring.face), FadeIn(ring.marks), FadeIn(ring.zero),
                  FadeIn(hours), run_time=1.0)
        self.watch(n_chip, color=PUB_C)
        self.hold(ambient=self.amb(n_chip, p_chip, q_chip, amp=0.05))

        # beat 2: lock a message: 65, sixteen more multiplications, 2790
        self.voice(vo[1])
        hops = Hops([ring.at(v) for v in T["hops"]], MSG_C)
        m_lab = ring.label_at(T["m"], "65", MSG_C)
        c_lab = ring.label_at(T["c"], str(T["c"]), INK)
        self.cue("Anyone")
        self.play(FadeIn(pub_key, shift=LEFT * 0.2), run_time=0.5)
        self.cue("raise 65")
        self.play(FadeIn(hops.dot, scale=0.5), FadeIn(m_lab), FadeIn(lock_f[:2]), run_time=0.5)
        self.add(hops)
        self.play(hops.t.animate.set_value(len(T["hops"]) - 1), run_time=self.span("lands", floor=2.0),
                  rate_func=linear)
        self.play(FadeIn(lock_f[2:], shift=LEFT * 0.1), FadeIn(c_lab, scale=0.8), run_time=0.5)
        self.watch(c_lab, color=INK)
        self.hold(ambient=self.amb(c_lab, amp=0.08))

        # beat 3: unlock: 2753 hops land back on 65
        self.voice(vo[2])
        self.cue("Only the owner")
        self.play(FadeIn(priv_key, shift=LEFT * 0.2), run_time=0.5)
        self.watch(priv_key[1], color=SEC_C)
        self.cue("worked out")
        self.play(FadeIn(why), FadeIn(why_lab), glow(priv_key[1].box, SEC_C, rt=0.9), run_time=0.9)
        back = [pow(T["c"], k, n) for k in range(1, T["d"] + 1)]
        assert back[-1] == T["m"]
        spin = Hops([ring.at(v) for v in back], SEC_C, trail=6, r=0.08)
        self.cue("Raise 2790")
        hops.clear_updaters()
        self.play(FadeOut(hops.lines), FadeIn(unlock_f[:2]), run_time=0.4)
        self.remove(hops.dot)
        self.add(spin)
        self.play(spin.t.animate.set_value(len(back) - 1), run_time=self.span("comes back", floor=2.2),
                  rate_func=rate_functions.ease_out_cubic)
        spin.clear_updaters()
        self.play(FadeOut(spin.lines), FadeIn(unlock_f[2:], shift=LEFT * 0.1), ripple(m_lab, color=MSG_C),
                  run_time=0.6)
        self.watch(m_lab, color=MSG_C)
        self.hold(ambient=self.amb(m_lab, priv_key[1], amp=0.06))

        # beat 4: real primes: two 135-digit walls, multiplied in well under a microsecond
        self.voice(vo[3])
        toy = VGroup(ring, hours, m_lab, c_lab, spin.dot, eq, sec_tag, pub_tag, pub_key, lock_f, priv_key,
                     unlock_f, why, why_lab)
        P = digit_block(F["rsa896"]["p"], 27, fs=18, color=SEC_C, frame=SEC_C)
        Q = digit_block(F["rsa896"]["q"], 27, fs=18, color=SEC_C, frame=SEC_C)
        VGroup(P, Q).arrange(RIGHT, buff=1.4).move_to([0, 1.45, 0])
        times = line_txt("×", fs=40, color=MUTED).move_to(VGroup(P, Q))
        p_lab = line_txt("prime · 135 digits", fs=20, color=SEC_C).next_to(P, UP, buff=0.14)
        q_lab = line_txt("prime · 135 digits", fs=20, color=SEC_C).next_to(Q, UP, buff=0.14)
        N = digit_block(F["rsa896"]["n"], 45, fs=18, color=PUB_C, frame=PUB_C).move_to([0, -1.45, 0])
        n_lab = line_txt("their product: RSA-896 · 270 digits", fs=20, color=PUB_C)
        n_lab.next_to(N, DOWN, buff=0.14)
        down_x = -0.0
        fuse = arr([down_x, P.get_bottom()[1] - 0.08, 0], [down_x, N.get_top()[1] + 0.06, 0], color=PUB_C, sw=4)
        t_lab = line_txt(f"{NS} ns on this Mac", fs=22, color=INK, weight="BOLD").next_to(fuse, RIGHT, buff=0.25)
        self.play(FadeOut(toy), run_time=0.5)
        self.cue("far bigger")
        self.play(LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in P.rows], lag_ratio=0.15),
                  LaggedStart(*[FadeIn(r, shift=RIGHT * 0.15) for r in Q.rows], lag_ratio=0.15),
                  FadeIn(P.box), FadeIn(Q.box), FadeIn(times), FadeIn(p_lab), FadeIn(q_lab), run_time=1.0)
        self.watch(P.box, Q.box, color=SEC_C, style="glow", every=1.6)
        self.cue("multiplies")
        self.play(GrowArrow(fuse), run_time=0.3)
        self.play(FadeIn(N, scale=0.97), FadeIn(n_lab), run_time=0.35)
        self.play(FadeIn(t_lab, shift=LEFT * 0.1), run_time=0.4)
        self.watch(t_lab, color=PUB_C)
        self.watch_with(lambda rt: self.pulse(t_lab, color=PUB_C)(rt) + self.pulse(N.box, color=PUB_C,
                                                                                    style="glow", every=1.6)(rt))
        self.hold(ambient=self.amb(t_lab, amp=0.07))

        # beat 5: going back took 30 GPU-years
        self.voice(vo[4])
        up_x = 2.6
        back_arr = arr([up_x, N.get_top()[1] + 0.06, 0], [up_x, Q.get_bottom()[1] - 0.08, 0], color=SEC_C, sw=4)
        prog = Rectangle(width=2.7, height=0.18).set_stroke(SEC_C, 1.5).set_fill(opacity=0)
        prog.move_to([N.get_right()[0] + 0.3 + 1.35, N.get_y(), 0])
        fill = Rectangle(width=2.7, height=0.18).set_stroke(width=0).set_fill(SEC_C, 0.8)
        fill.move_to(prog).stretch(0.001, 0, about_edge=LEFT)
        g_lab = line_txt("30 GPU-years", fs=26, color=SEC_C, weight="BOLD").next_to(prog, UP, buff=0.16)
        g_sub = line_txt("10 days, up to 2,048 GPUs", fs=18, color=MUTED).next_to(prog, DOWN, buff=0.12)
        rec = line_txt("record · 19 Sep 2026 · Anthropic, with Claude", fs=20, color=INK)
        rec.next_to(N, DOWN, buff=0.14).align_to(n_lab, LEFT)
        self.play(FadeOut(t_lab), FadeOut(fuse), run_time=0.3)
        self.cue("Going back")
        self.play(GrowArrow(back_arr), FadeIn(prog), FadeIn(g_lab), FadeIn(g_sub), run_time=0.5)
        self.play(fill.animate.stretch(1000, 0, about_edge=LEFT), run_time=self.span("a record", floor=1.2),
                  rate_func=linear)
        self.add(fill)
        self.watch(g_lab, color=SEC_C)
        self.cue("a record")
        self.play(FadeOut(n_lab), self.then(FadeIn(rec), 0.25), run_time=0.6)
        self.hold(ambient=self.amb(g_lab, amp=0.06))

        # beat 6: today's keys: 617 digits, never split
        self.voice(vo[5])
        W = digit_block(F["numbers"]["RSA-2048"]["n"], 52, fs=17, color=PUB_C, frame=PUB_C).move_to([0, -0.3, 0])
        w_lab = line_txt("RSA-2048 · 617 digits · the product of two primes nobody knows", fs=21, color=PUB_C)
        w_lab.next_to(W, UP, buff=0.16)
        self.play(FadeOut(VGroup(P, Q, times, p_lab, q_lab, back_arr, prog, fill, g_lab, g_sub, rec)),
                  N.animate.move_to(W).set_opacity(0.0), run_time=0.6)
        self.remove(N)
        self.cue("617 digits")
        self.play(FadeIn(W.box), LaggedStart(*[FadeIn(r, shift=DOWN * 0.08) for r in W.rows], lag_ratio=0.08),
                  FadeIn(w_lab), run_time=1.2)
        self.play(self.keep("The whole secret: which two primes make the number."), run_time=0.6)
        self.settle(ambient=lambda rt: [self.scan(W, rt), *self.pulse(W.box, color=PUB_C, style="glow", every=1.6)(rt)])
        self.wipe()

    def scan(self, wall, rt):
        """A soft band that sweeps down a wall of digits (someone, somewhere, trying)."""
        band = Rectangle(width=wall.box.width - 0.1, height=0.34).set_stroke(width=0).set_fill(PUB_C, 0.22)
        band.move_to(wall.box.get_top() + DOWN * 0.2)
        span_y = wall.box.height - 0.4
        return Succession(FadeIn(band, run_time=0.2),
                          band.animate(run_time=max(0.3, rt - 0.4), rate_func=linear).shift(DOWN * span_y),
                          FadeOut(band, run_time=0.2))

    # ====================================================================== #
    # 2 · Everywhere
    # ====================================================================== #
    def tallies(self, x=4.0):
        def row(num, label, color, y):
            nm = line_txt(str(num), fs=40, color=color, weight="BOLD")
            nm.move_to([x - 0.1, y, 0], aligned_edge=RIGHT)
            lb = line_txt(label, fs=20, color=INK)
            put(lb, x + 0.15, y)
            return VGroup(nm, lb)

        kex_t = line_txt("key exchange", fs=20, color=MUTED, weight="BOLD")
        put(kex_t, x - 0.7, 1.95)
        hyb = row(len(TLS["hybrid"]), "X25519 + ML-KEM", PQ_C, 1.35)
        hyb[1].body[:6].set_color(EC_C)
        hyb[1].body[7:].set_color(PQ_C)
        pla = row(len(TLS["plain"]), "X25519 only", EC_C, 0.6)
        cert_t = line_txt("certificate", fs=20, color=MUTED, weight="BOLD")
        put(cert_t, x - 0.7, -0.4)
        rsa = row(len(TLS["rsa_leaf"]), "RSA 2048", PUB_C, -1.0)
        ecc = row(len(TLS["ec_leaf"]), "EC P-256", EC_C, -1.75)
        return kex_t, hyb, pla, cert_t, rsa, ecc

    def scene_everywhere(self):
        self.chapter("2 · Everywhere", SKY, NOTES["everywhere"])
        vo = VO["everywhere"]
        tab = TLSTable(TLS["rows"])
        kex_t, hyb, pla, cert_t, rsa, ecc = self.tallies()

        self.voice(vo[0])
        self.cue("every connection")
        self.play(FadeIn(tab.heads), Create(tab.rule), run_time=0.5)
        rows = [Succession(FadeIn(r[0], shift=RIGHT * 0.15, run_time=0.3),
                           AnimationGroup(*[FadeIn(c, shift=LEFT * 0.1) for c in r[1:]], run_time=0.3))
                for r in tab.rows]
        self.play(LaggedStart(*rows, lag_ratio=0.25), run_time=self.span(floor=3.0))
        self.watch_with(lambda rt: [self.wave(tab, rt)])  # only once every row is on stage
        self.hold()

        self.voice(vo[1])
        kbox = tab.column_box("kex", EC_C)
        self.cue("agree on")
        self.play(FadeIn(kbox), run_time=0.5)
        self.cue("an elliptic curve")
        ec_parts = [tab.ec_part[i] for i in range(len(tab.rows))]
        self.play(*[Indicate(p, color=EC_C, scale_factor=1.12) for p in ec_parts], FadeIn(kex_t), run_time=0.9)
        self.cue("paired with")
        self.play(*[Indicate(tab.pq_part[i], color=PQ_C, scale_factor=1.12) for i in tab.pq_part],
                  FadeIn(hyb), FadeIn(pla), run_time=0.9)
        self.hold()

        self.voice(vo[2])
        cbox = tab.column_box("cert", PUB_C)
        self.cue("prove who")
        self.play(ReplacementTransform(kbox, cbox), FadeIn(cert_t), run_time=0.6)
        self.cue("Six sites")
        rsa_cells = [c for c in tab.cert if c.body.text.startswith("RSA")]
        ec_cells = [c for c in tab.cert if not c.body.text.startswith("RSA")]
        self.play(*[Indicate(c, color=PUB_C, scale_factor=1.12) for c in rsa_cells], FadeIn(rsa), run_time=0.8)
        self.cue("eight")
        self.play(*[Indicate(c, color=EC_C, scale_factor=1.12) for c in ec_cells], FadeIn(ecc), run_time=0.8)
        self.hold()

        self.voice(vo[3])
        self.play(FadeOut(cbox), self.keep("Every connection: a shared secret, then a proof of identity."),
                  run_time=0.6)
        self.settle(ambient=lambda rt: [self.wave(tab, rt)])
        self.wipe()

    def wave(self, tab, rt):
        """A light that runs down the rows: connections, one after another."""
        n = len(tab.rows)
        per = max(0.2, rt / (n + 2))
        return LaggedStart(*[Indicate(r[0], color=SKY, scale_factor=1.04, run_time=per * 2.2) for r in tab.rows],
                           lag_ratio=0.45, run_time=rt)

    # ====================================================================== #
    # 3 · Two ways in
    # ====================================================================== #
    def scene_ways(self):
        self.chapter("3 · Two ways in", AMBER, NOTES["ways"])
        vo = VO["ways"]
        plot = Plot((-5.0, -2.55, 5.4, 2.25), (1989, 2028), (0, 2200))
        for v in (512, 1024, 1536, 2048):
            plot.ytick(v, f"{v}")
        for y in (1990, 2000, 2010, 2020):
            plot.xtick(y, str(y))
        y_lab = line_txt("bits", fs=18, color=MUTED).next_to([plot.x0, plot.y1, 0], UP, buff=0.12)
        recs = F["records"]
        pts = [plot.P(year_of(r["date"]), r["bits"]) for r in recs]
        stair = [pts[0]]
        for a, b in zip(pts, pts[1:]):
            stair += [np.array([b[0], a[1], 0]), b]
        stair_line = VMobject().set_points_as_corners(stair).set_stroke(GOLD, 3)
        rec_dots = VGroup(*[Dot(p, radius=0.06, color=GOLD) for p in pts])
        others = VGroup(*[Dot(plot.P(year_of(r["date"]), r["bits"]), radius=0.045, color=MUTED)
                          for r in F["factored"] if r["name"] not in {x["name"] for x in recs}])
        first = line_txt("330 bits, 1991", fs=19, color=INK).next_to(pts[0], DOWN, buff=0.16).shift(RIGHT * 0.5)
        call = VGroup(line_txt("2026, with AI agents:", fs=19, color=MUTED),
                      line_txt("862 bits · Cognition, with Devin", fs=19, color=INK),
                      line_txt("896 bits · Anthropic, with Claude", fs=19, color=INK, weight="BOLD"),
                      ).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        call.move_to([plot.X(2025.4), plot.Y(1090), 0], aligned_edge=RIGHT)
        lead = Line(call.get_corner(DR) + RIGHT * 0.08 + UP * 0.12, pts[-1] + LEFT * 0.1 + UP * 0.08).set_stroke(MUTED, 1.5)
        line2048 = DashedLine(plot.P(1989, 2048), plot.P(2028, 2048), dash_length=0.12).set_stroke(PUB_C, 3)
        lab2048 = line_txt("2048 bits: the keys in use today", fs=21, color=PUB_C, weight="BOLD")
        lab2048.next_to(plot.P(1990, 2048), UP, buff=0.1).align_to(plot.P(1990, 0), LEFT)
        gx = plot.X(2027.0)
        gap = DoubleArrow([gx, plot.Y(896) + 0.08, 0], [gx, plot.Y(2048) - 0.06, 0], buff=0, color=AMBER,
                          stroke_width=4, tip_length=0.18)
        gap_lab = VGroup(line_txt("tens of billions", fs=24, color=AMBER, weight="BOLD"),
                         line_txt("of times the work", fs=21, color=AMBER)).arrange(DOWN, buff=0.04, aligned_edge=RIGHT)
        gap_lab.next_to(gap, LEFT, buff=0.22).set_y(plot.Y(1850))
        idea = line_txt("unless someone finds a new idea", fs=20, color=INK).next_to(gap_lab, DOWN, buff=0.14)
        idea.align_to(gap_lab, RIGHT)

        # A: a faster way to split numbers
        self.voice(vo[0])
        self.play(Create(plot.xaxis), Create(plot.yaxis), FadeIn(plot.ticks), FadeIn(y_lab), run_time=0.8)
        self.watch(y_lab, color=GOLD, every=1.6)
        self.cue("Records have")
        self.play(FadeIn(others), FadeIn(first, shift=UP * 0.1), run_time=0.4)
        self.play(Create(stair_line), LaggedStart(*[FadeIn(d, scale=0.5) for d in rec_dots[:-2]], lag_ratio=0.3),
                  run_time=self.span(floor=1.6, cap=3.0), rate_func=linear)
        self.watch(rec_dots[-3], color=GOLD)
        self.hold()

        self.voice(vo[1])
        self.cue("This year")
        self.play(FadeIn(rec_dots[-2], scale=0.5), FadeIn(call[:2]), Create(lead), run_time=0.6)
        self.watch(rec_dots[-2], color=GOLD)
        self.cue("896")
        self.play(FadeIn(rec_dots[-1], scale=0.5), FadeIn(call[2]), ripple(rec_dots[-1], color=GOLD), run_time=0.6)
        self.watch(rec_dots[-1], color=GOLD)
        self.cue("2048 bits")
        self.play(Create(line2048), FadeIn(lab2048), run_time=0.7)
        self.watch(lab2048, color=PUB_C)
        self.cue("tens of billions")
        self.play(GrowFromCenter(gap), FadeIn(gap_lab, shift=LEFT * 0.1), run_time=0.6)
        self.watch(gap_lab, color=AMBER)
        self.cue("new idea")
        self.play(FadeIn(idea, shift=UP * 0.1), glow(gap, AMBER), run_time=0.8)
        self.hold()

        # B: a quantum computer, and the rhythm it would find
        self.voice(vo[2])
        chart = VGroup(plot, y_lab, stair_line, rec_dots, others, first, call, lead, line2048, lab2048,
                       gap, gap_lab, idea)
        self.play(FadeOut(chart), run_time=0.5)
        per = F["period"]
        r, seq = per["r"], per["seq"][: 3 * per["r"]]
        pp = Plot((-5.9, -2.35, 1.35, 2.0), (0, 3 * r), (0, T["n"]))
        for v in (0, r, 2 * r, 3 * r):
            pp.xtick(v, str(v))
        pp.ytick(T["n"], str(T["n"]), grid=False)
        title = power("11", "x", "on the clock of 3233, step by step", fs=24, base_c=PUB_C, exp_c=PUB_C)
        title.move_to([pp.x0, pp.y1 + 0.32, 0], aligned_edge=LEFT)
        dots = VGroup(*[Dot(pp.P(x, v), radius=0.045, color=PUB_C) for x, v in enumerate(seq)])
        RX = 4.3
        every = line_txt(f"it repeats every {r} steps", fs=26, color=GOLD, weight="BOLD").move_to([RX, 2.1, 0])
        self.cue("Powers of 11")
        self.play(Create(pp.xaxis), Create(pp.yaxis), FadeIn(pp.ticks), FadeIn(title), run_time=0.6)
        self.play(LaggedStart(*[FadeIn(d, scale=0.4) for d in dots], lag_ratio=0.6),
                  run_time=self.span("repeat", floor=1.5), rate_func=linear)
        self.cue("repeat")
        band = Rectangle(width=pp.X(r) - pp.X(0), height=pp.y1 - pp.y0).set_stroke(GOLD, 2, opacity=0.8)
        band.set_fill(GOLD, 0.06).move_to([(pp.X(0) + pp.X(r)) / 2, (pp.y0 + pp.y1) / 2, 0])
        ghost = VGroup(*[d.copy().set_color(GOLD) for d in dots[:r]])
        self.play(FadeIn(band), *[d.animate.set_color(GOLD) for d in dots[:r]], run_time=0.5)
        dx = pp.X(r) - pp.X(0)
        self.add(ghost)
        self.play(ghost.animate.shift(RIGHT * dx), band.animate.shift(RIGHT * dx), FadeIn(every), run_time=0.8)
        self.play(ghost.animate.shift(RIGHT * dx), band.animate.shift(RIGHT * dx), run_time=0.8)
        self.play(FadeOut(ghost), band.animate.move_to([(pp.X(0) + pp.X(r)) / 2, band.get_y(), 0]).set_stroke(opacity=0.4),
                  run_time=0.5)
        self.watch(band, color=GOLD)
        self.hold()

        self.voice(vo[3])
        h = per["half"]
        h_ring = Circle(radius=0.15, color=AMBER).set_stroke(AMBER, 3).move_to(pp.P(r // 2, h))
        found = VGroup(
            power("11", str(r // 2), f"on the clock  =  {h}", fs=24, exp_c=AMBER),
            line_txt(f"{h - 1} and 3233 share the prime 53", fs=21, color=INK),
            line_txt(f"{h + 1} and 3233 share the prime 61", fs=21, color=INK),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.2)
        panel = SurroundingRectangle(found, buff=0.24, corner_radius=0.12).set_stroke(AMBER, 2).set_fill(PANEL, 0.96)
        foundg = VGroup(panel, found).move_to([RX, 0.62, 0])
        primes = chain_sign(("61", SEC_C), ("×", None), ("53", SEC_C), fs=26).move_to([RX, -0.88, 0])
        shor = VGroup(line_txt("Shor's algorithm, 1994:", fs=21, color=AMBER, weight="BOLD"),
                      line_txt("a big quantum computer finds", fs=21, color=INK),
                      line_txt("the rhythm fast, even for real keys,", fs=21, color=INK),
                      line_txt("and breaks elliptic curves too", fs=21, color=EC_C)).arrange(DOWN, aligned_edge=LEFT, buff=0.06)
        shor.move_to([RX, -2.12, 0])
        self.cue("rhythm gives")
        self.play(Create(h_ring), FadeIn(panel), FadeIn(found[0]), run_time=0.6)
        self.watch(h_ring, color=AMBER)
        self.cue("61 and 53")
        self.play(FadeIn(found[1], shift=UP * 0.1), run_time=0.35)
        self.play(FadeIn(found[2], shift=UP * 0.1), FadeIn(primes, shift=UP * 0.1), run_time=0.45)
        self.watch(primes[0], primes[2], color=SEC_C)
        self.cue("only a big")
        self.play(FadeIn(shor[:3], shift=UP * 0.1), run_time=0.5)
        self.watch(h_ring, color=AMBER)
        self.cue("elliptic curves too")
        self.play(FadeIn(shor[3], shift=UP * 0.1), run_time=0.4)
        self.hold()

        # C: no such machine yet; but what is recorded today keeps
        self.voice(vo[4])
        rhythm = VGroup(pp, title, dots, band, every, h_ring, foundg, primes, shor)
        need = VGroup(line_txt("under 1,000,000 noisy qubits, for under a week", fs=26, color=INK, weight="BOLD"),
                      line_txt("estimate for 2048-bit RSA: C. Gidney, Google, 2025", fs=19, color=MUTED)
                      ).arrange(DOWN, buff=0.1).move_to([0, 2.05, 0])
        none_yet = line_txt("no such machine exists yet", fs=22, color=AMBER).next_to(need, DOWN, buff=0.2)
        none_yet.shift(UP * 0.04)
        vault = RoundedRectangle(width=3.4, height=1.5, corner_radius=0.14).set_stroke(SKY, 2).set_fill(PANEL, 1)
        vault.move_to([-0.6, -0.4, 0])
        v_lab = line_txt("recorded now", fs=21, color=SKY, weight="BOLD").next_to(vault, UP, buff=0.1)
        cells = VGroup(*[padlock(SKY, w=0.24) for _ in range(18)]).arrange_in_grid(3, 6, buff=(0.22, 0.1))
        cells.move_to(vault)
        later = RoundedRectangle(width=3.1, height=1.5, corner_radius=0.14).set_stroke(AMBER, 2).set_fill(PANEL, 1)
        later.move_to([4.55, -0.4, 0])
        l_lab = line_txt("read later", fs=21, color=AMBER, weight="BOLD").next_to(later, UP, buff=0.1)
        opened = padlock(AMBER, open_=True, w=0.46).move_to(later.get_top() + DOWN * 0.48)
        how = VGroup(line_txt("by a quantum computer,", fs=17, color=INK),
                     line_txt("or a better attack", fs=17, color=INK)).arrange(DOWN, buff=0.04)
        how.move_to(later.get_bottom() + UP * 0.38)
        toward = DashedLine(vault.get_right() + RIGHT * 0.1, later.get_left() + LEFT * 0.1, dash_length=0.1)
        toward.set_stroke(AMBER, 3).add_tip(tip_length=0.18)
        path = Line([-6.6, -0.4, 0], vault.get_left() + RIGHT * 0.05)
        quote = QuoteCard(["Adversaries are already collecting encrypted information",
                           "to decrypt once the capabilities become available."], "NSA, 2 December 2026", fs=20,
                          pad=0.42)
        quote.move_to([0, -2.12, 0])
        self.play(FadeOut(rhythm), run_time=0.5)
        self.cue("One estimate")
        self.play(FadeIn(need, shift=UP * 0.1), run_time=0.6)
        self.watch(need[0], color=AMBER, every=1.6)
        self.cue("none exists")
        self.play(FadeIn(none_yet), run_time=0.4)
        self.cue("recorded now")
        self.play(FadeIn(vault), FadeIn(v_lab), run_time=0.4)
        self.watch_with(lambda rt: [stream(path, SKY, n=max(2, int(rt * 2.2)), run_time=rt, r=0.06, lag=0.12)])
        self.play(stream(path, SKY, n=6, run_time=1.4, r=0.06, lag=0.15),
                  LaggedStart(*[FadeIn(c, scale=0.6) for c in cells[:6]], lag_ratio=0.3, run_time=1.4))
        self.cue("read later")
        self.play(Create(toward), FadeIn(later), FadeIn(l_lab), FadeIn(opened, scale=0.8), FadeIn(how), run_time=0.7)
        self.cue("The NSA says")
        self.play(FadeIn(quote, shift=UP * 0.1), run_time=0.5)
        self.play(self.keep("Two threats: a faster method, or a quantum computer."), run_time=0.6)
        rest = list(cells[6:])

        def piling(rt):
            return [stream(path, SKY, n=max(3, int(rt * 2.2)), run_time=rt, r=0.06, lag=0.12),
                    LaggedStart(*[FadeIn(c, scale=0.6) for c in rest], lag_ratio=0.5, run_time=rt)]

        self.settle(ambient=piling)
        self.wipe()

    # ====================================================================== #
    # 4 · What actually happened
    # ====================================================================== #
    def scene_happened(self):
        self.chapter("4 · What actually happened", GOLD, NOTES["happened"])
        vo = VO["happened"]
        y = 1.95
        axis = Line([-6.3, y, 0], [6.3, y, 0]).set_stroke(MUTED, 2)
        brk = VGroup(*[Line([x - 0.07, y - 0.13, 0], [x + 0.07, y + 0.13, 0]).set_stroke(MUTED, 2) for x in (-2.95, -2.8)])
        cut = Line([-2.95, y, 0], [-2.8, y, 0]).set_stroke(BG, 6)
        events = [("19 Sep", "RSA-896 factored", -4.8, GOLD), ("30 Nov", "lattice papers", -0.9, PQ_C),
                  ("2 Dec", "NSA and CISA", 2.2, AMBER), ("5 Dec", "joint statement", 5.0, AMBER)]
        marks = []
        for d, name, x, c in events:
            dot = Dot([x, y, 0], radius=0.11, color=c)
            dl = line_txt(d, fs=18, color=MUTED).next_to(dot, DOWN, buff=0.14)
            nl = line_txt(name, fs=20, color=c, weight="BOLD").next_to(dot, UP, buff=0.14)
            marks.append(VGroup(dot, dl, nl))
        dots = [m[0] for m in marks]

        # September: the record, and what its author says about it
        self.voice(vo[0])
        self.play(Create(axis), FadeIn(cut), FadeIn(brk), run_time=0.6)
        self.add(cut, brk)
        self.play(LaggedStart(*[FadeIn(m, shift=DOWN * 0.1) for m in marks], lag_ratio=0.25), run_time=1.0)
        self.watch(*dots, style="halo")
        wall = digit_block(F["rsa896"]["n"], 30, fs=16, color=PUB_C, frame=PUB_C).move_to([-3.6, -0.75, 0])
        w_lab = line_txt("RSA-896: 270 digits, split in September", fs=19, color=PUB_C).next_to(wall, UP, buff=0.12)
        q1 = QuoteCard(["It does not impact the security", "of deployed RSA-2048 keys. However, ...",
                        "RSA-1024 keys are vulnerable to many", "actors with data center-level fleets of GPUs."],
                       "Stephen A. Weis, who factored it with Claude", fs=21)
        q1.move_to([3.2, -0.75, 0])
        self.cue("In September")
        self.play(Indicate(dots[0], color=GOLD, scale_factor=1.6), FadeIn(wall), FadeIn(w_lab), run_time=0.7)
        self.watch(dots[0], color=GOLD, style="halo")
        self.cue("no new method")
        self.play(FadeIn(q1, shift=UP * 0.1), run_time=0.5)
        self.play(FadeIn(q1.mark("deployed RSA-2048 keys", GOOD)), run_time=0.3)
        self.cue("1024-bit")
        self.play(FadeIn(q1.mark("RSA-1024 keys are vulnerable", AMBER)), run_time=0.4)
        self.hold()

        # 30 November: the lattice papers
        self.voice(vo[1])
        lat = lattice((-3.6, -0.55))
        lat_lab = line_txt("a lattice: the maths of ML-KEM", fs=20, color=PQ_C).move_to([-3.6, 1.05, 0])
        q2 = QuoteCard(["Those earlier attacks are already far beyond", "practical reach, and the scale of the new",
                        "attack is galactic."], "Cryptography Incident Review Group, 30 Nov 2026", fs=21)
        q2.move_to([3.0, 0.2, 0])
        q3 = QuoteCard(["These weaknesses are also unrelated to", "Anthropic's recent papers on lattice cryptography."],
                       "Joint statement, 5 Dec 2026", fs=19, frame=AMBER, pad=0.42)
        q3.move_to([3.0, -1.95, 0])
        clear(self, wall, w_lab, q1)
        self.cue("November")
        self.play(Indicate(dots[1], color=PQ_C, scale_factor=1.6), FadeIn(lat), FadeIn(lat_lab), run_time=0.7)
        self.watch(dots[1], color=PQ_C, style="halo")
        self.cue("a quantum attack")
        self.play(FadeIn(q2, shift=UP * 0.1), run_time=0.5)
        self.cue("galactic")
        self.play(FadeIn(q2.mark("far beyond", PQ_C)), FadeIn(q2.mark("galactic", PQ_C)), run_time=0.4)
        self.cue("Unrelated")
        self.play(FadeIn(q3, shift=UP * 0.1), run_time=0.5)
        self.play(FadeIn(q3.mark("unrelated", AMBER)), run_time=0.3)
        self.hold(extra=0.4, ambient=lambda rt: [Rotate(lat, angle=0.12 * rt, about_point=lat[1].get_start(),
                                                        run_time=rt, rate_func=there_and_back)])

        # December: the disclosure, and the government's two messages
        self.voice(vo[2])
        st = QuoteCard(STATEMENT, fs=19, frame=AMBER, pad=0.44)
        st.move_to([0, -1.6, 0])
        gov = QuoteCard(["NSA: \"... immediately accelerate the transition to post-quantum cryptography\"",
                         "ONCD, NSA, CISA: \"... do not present an immediate and widespread threat ...\""],
                        fs=19, frame=AMBER, pad=0.4)
        gov.move_to([0, 0.62, 0])
        clear(self, lat, lat_lab, q2, q3)
        self.cue("real news")
        self.play(Indicate(dots[3], color=AMBER, scale_factor=1.6), FadeIn(st, shift=UP * 0.1), run_time=0.7)
        self.watch(dots[3], color=AMBER, style="halo")
        self.cue("both labs")
        self.play(FadeIn(st.mark("found weaknesses in some of the cryptography", AMBER)), run_time=0.4)
        self.cue("reported them")
        self.play(FadeIn(st.mark("reported these weaknesses to the US government", AMBER)), run_time=0.4)
        self.hold()

        self.voice(vo[3])
        self.cue("December 2nd")
        self.play(Indicate(dots[2], color=AMBER, scale_factor=1.6), FadeIn(gov, shift=DOWN * 0.1), run_time=0.6)
        self.watch(dots[2], color=AMBER, style="halo")
        self.cue("speed up")
        self.play(FadeIn(gov.mark("immediately accelerate", AMBER)), run_time=0.4)
        self.cue("no immediate")
        self.play(FadeIn(gov.mark("do not present an immediate and widespread threat", GOOD)), run_time=0.4)
        self.hold()

        self.voice(vo[4])
        self.watch(dots[3], color=AMBER, style="halo")
        self.cue("names no")
        self.play(*gov.gone(), Indicate(st.chars("some of the cryptography"), color=AMBER, scale_factor=1.08),
                  run_time=0.8)
        for phrase, key, c in (("in the underlying mathematics", "in the mathematics", AMBER),
                               ("have always existed", "always existed", AMBER),
                               ("do not affect NIST's post-quantum standards", "spare", GOOD),
                               ("aren't an immediate threat to the public", "no immediate", GOOD)):
            self.cue(key)
            self.play(FadeIn(st.mark(phrase, c)), run_time=0.4)
        self.hold()

        # what nobody outside knows yet
        self.voice(vo[5])
        unknown = VGroup(*[chip(s, AMBER, fs=21, h=0.62) for s in ("which maths?", "quantum? experts think not",
                                                                    "what it costs?")],
                         chip("methods not published", MUTED, fs=21, h=0.62)).arrange(RIGHT, buff=0.3)
        unknown.move_to([0, 0.62, 0])
        self.cue("Not confirmed")
        self.play(FadeIn(unknown[0], shift=DOWN * 0.1), run_time=0.4)
        self.cue("whether it needs")
        self.play(FadeIn(unknown[1], shift=DOWN * 0.1), run_time=0.4)
        self.cue("what it costs")
        self.play(FadeIn(unknown[2], shift=DOWN * 0.1), run_time=0.4)
        self.cue("aren't publishing")
        self.play(FadeIn(unknown[3], shift=DOWN * 0.1), run_time=0.4)
        self.play(self.keep("Real weaknesses, always there. No algorithm named."), run_time=0.6)
        self.watch(*unknown[:3], color=AMBER, style="glow")
        self.settle()
        self.wipe()

    # ====================================================================== #
    # 5 · Which lock?
    # ====================================================================== #
    def scene_which(self):
        self.chapter("5 · Which lock?", LILAC, NOTES["which"])
        vo = VO["which"]

        def suspect(title, sub, color, x):
            t = line_txt(title, fs=36, color=color, weight="BOLD")
            s = line_txt(sub, fs=22, color=MUTED)
            g = VGroup(t, s).arrange(DOWN, buff=0.12)
            box = RoundedRectangle(width=5.6, height=g.height + 0.5, corner_radius=0.14)
            box.set_stroke(color, 2.5).set_fill(color, 0.07).move_to(g)
            return VGroup(box, g).move_to([x, 1.75, 0])

        rsa = suspect("RSA", "splitting a number into its primes", PUB_C, -3.4)
        ecc = suspect("Elliptic curves", "P-256, X25519, Ed25519", EC_C, 3.4)
        ft = VGroup(make_tick(GOOD, scale=1.0),
                    VGroup(line_txt("RSA-2048 not compromised", fs=26, color=INK, weight="BOLD"),
                           line_txt("Financial Times, 3 Dec, citing two people", fs=19, color=MUTED))
                    .arrange(DOWN, aligned_edge=LEFT, buff=0.1)).arrange(RIGHT, buff=0.3)
        ft.next_to(rsa, DOWN, buff=0.38)
        nsa = QuoteCard(["... particularly checking for algorithms not approved in CNSA 2.0 or CNSA 1.0 (e.g., DSA,",
                         "elliptic curves other than P-384 or P-521 for ECDH or ECDSA, EdDSA, ...)",
                         "... Verify the use of RSA 3K or P-384 as the base size for roots ..."],
                        "NSA advisory, December 2026", fs=20, frame=EC_C, pad=0.46)
        nsa.move_to([0, -1.6, 0])

        self.voice(vo[0])
        self.cue("Was it RSA")
        self.play(FadeIn(rsa, shift=DOWN * 0.1), FadeIn(ecc, shift=DOWN * 0.1), run_time=0.6)
        self.watch(rsa[0], color=PUB_C, every=1.6)
        self.cue("Financial")
        self.play(FadeIn(ft, shift=UP * 0.1), run_time=0.5)
        self.watch(ft[0], color=GOOD)
        self.cue("NSA's checklist")
        self.play(FadeIn(nsa, shift=UP * 0.1), run_time=0.5)
        self.watch(nsa.box, color=EC_C, every=1.6, style="glow")
        self.cue("256-bit elliptic")
        self.play(FadeIn(nsa.mark("elliptic curves other than P-384 or P-521", EC_C)), glow(ecc[0], EC_C), run_time=0.6)
        self.play(FadeIn(nsa.mark("RSA 3K", PUB_C)), run_time=0.4)
        self.watch(ecc[0], color=EC_C, every=1.6)
        self.hold()

        # the cousin: hops on a curve
        self.voice(vo[1])
        C = F["curve"]
        p = C["p"]
        side = 4.9
        cp = Plot((-6.3, -2.6, -6.3 + side, -2.6 + side), (0, p), (0, p))
        cdots = VGroup(*[Dot(cp.P(x, y), radius=0.05, color=EC_C) for x, y in C["points"]])
        frame = Rectangle(width=side, height=side).move_to([cp.x0 + side / 2, cp.y0 + side / 2, 0])
        frame.set_stroke(FAINT, 2)
        eqn = sup_line([("y", 0), ("2", 1), ("= x", 0), ("3", 1), ("+ 7, on a clock of 97", 0)], fs=24)
        eqn.next_to(frame, UP, buff=0.12).align_to(frame, LEFT)
        walk = [cp.P(*C["G"])] + [cp.P(*w) for w in C["walk"][1:]]
        hop = Hops(walk, GOLD)
        g_lab = line_txt("G", fs=24, color=GOLD, weight="BOLD").next_to(walk[0], UR, buff=0.06)
        q_lab = line_txt("Q", fs=24, color=GOLD, weight="BOLD").next_to(walk[-1], UP, buff=0.12)
        Gx, Gy = C["G"]
        Qx, Qy = C["walk"][-1]
        facts = VGroup(
            line_txt(f"start: G = ({Gx}, {Gy}), public", fs=24, color=INK),
            line_txt(f"hops: {C['k']}, the secret", fs=24, color=GOLD, weight="BOLD"),
            line_txt(f"landing: Q = ({Qx}, {Qy}), public", fs=24, color=INK),
            line_txt(f"given G and Q, find {C['k']}: hard", fs=24, color=EC_C, weight="BOLD"),
        ).arrange(DOWN, aligned_edge=LEFT, buff=0.34).move_to([2.6, 0.0, 0])
        real = line_txt("real curves: numbers 78 digits long", fs=19, color=MUTED).next_to(facts, DOWN, buff=0.4)
        real.align_to(facts, LEFT)
        clear(self, rsa, ecc, ft, nsa)
        self.cue("RSA's cousin")
        self.play(FadeIn(frame), FadeIn(eqn), LaggedStart(*[FadeIn(d, scale=0.4) for d in cdots], lag_ratio=0.04),
                  run_time=1.0)
        self.watch(cdots[0], cdots[len(cdots) // 2], cdots[-1], color=EC_C)
        self.cue("Hopping between")
        self.play(FadeIn(hop.dot, scale=0.5), FadeIn(g_lab), FadeIn(facts[0]), run_time=0.4)
        self.add(hop)
        self.play(hop.t.animate.set_value(len(walk) - 1), FadeIn(facts[1], run_time=0.6),
                  run_time=self.span("counting the hops", floor=2.0), rate_func=linear)
        self.play(FadeIn(q_lab), FadeIn(facts[2]), run_time=0.4)
        self.cue("counting the hops")
        self.play(FadeIn(facts[3], shift=UP * 0.1), FadeIn(real), run_time=0.5)
        self.watch(q_lab, g_lab, color=GOLD)
        self.hold()

        # the ladder of bits
        self.voice(vo[2])
        hop.clear_updaters()
        S = F["security"]
        lad = Ladder([("RSA-2048", S["RSA-2048"], PUB_C), ("P-256", S["P-256"], EC_C), ("P-384", S["P-384"], EC_C)],
                     x0=-3.4, x1=3.5, top=1.45, pitch=1.05)
        ax_lab = line_txt("bits of security: each extra bit doubles the work", fs=20, color=MUTED)
        ax_lab.next_to(lad.ticks, DOWN, buff=0.12)
        R = F["rumour"]
        ghosts = VGroup(lad.bar(R["P-256"], lad.y["P-256"], AMBER, dashed=True),
                        lad.bar(R["P-384"], lad.y["P-384"], AMBER, dashed=True))
        g_vals = VGroup()
        for name, old, tail in (("P-256", lad.values[1], " (rumour)"), ("P-384", lad.values[2], "")):
            gv = line_txt(f"→ about {R[name]:.0f}?{tail}", fs=22, color=AMBER, weight="BOLD")
            gv.next_to(old, RIGHT, buff=0.15)
            g_vals.add(gv)
        self.play(FadeOut(VGroup(frame, eqn, cdots, hop, g_lab, q_lab, facts, real)), run_time=0.5)
        self.cue("Security is")
        self.play(FadeIn(lad.axis), FadeIn(lad.ticks), FadeIn(ax_lab), FadeIn(lad.labels), run_time=0.5)
        self.watch(ax_lab, color=MUTED, every=1.6)
        self.cue("RSA-2048 is rated")
        self.play(GrowFromEdge(lad.bars[0], LEFT), FadeIn(lad.values[0]), run_time=0.6)
        self.watch(lad.bars[0], color=PUB_C, every=1.6)
        self.cue("256-bit curves")
        self.play(*[GrowFromEdge(b, LEFT) for b in lad.bars[1:]], *[FadeIn(v) for v in lad.values[1:]], run_time=0.7)
        self.watch(lad.bars[1], color=EC_C, every=1.6)
        self.cue("rumour")
        self.play(lad.bars[1].animate.set_fill(opacity=0.1).set_stroke(opacity=0.4),
                  lad.bars[2].animate.set_fill(opacity=0.1).set_stroke(opacity=0.4),
                  Create(ghosts), FadeIn(g_vals), run_time=0.8)
        self.watch(ghosts[0], color=AMBER, every=1.6)
        self.hold()

        self.voice(vo[3])
        nx = lad.X(S["NIST minimum"])
        nist = DashedLine([nx, lad.y["RSA-2048"] + 0.55, 0], [nx, lad.ybot, 0], dash_length=0.1).set_stroke(GOLD, 3)
        n_lab = line_txt("NIST minimum: 112 bits", fs=20, color=GOLD, weight="BOLD")
        n_lab.next_to([nx, lad.y["RSA-2048"] + 0.55, 0], UP, buff=0.08)
        self.cue("weaker, not broken")
        self.play(Indicate(g_vals[0], color=AMBER), run_time=0.6)
        self.cue("112-bit minimum")
        self.play(Create(nist), FadeIn(n_lab), run_time=0.6)
        self.play(glow(ghosts[0], BAD, rt=0.8), run_time=0.8)
        self.watch(ghosts[0], color=BAD, every=1.6)
        self.cue("P-384")
        self.play(Indicate(g_vals[1], color=GOOD), glow(ghosts[1], GOOD, rt=0.8), run_time=0.8)
        self.play(self.keep("Probably not RSA. If the rumour holds: weaker, not broken."), run_time=0.6)
        self.settle()
        self.wipe()

    # ====================================================================== #
    # 6 · What now
    # ====================================================================== #
    def scene_now(self):
        self.chapter("6 · What now", MINT, NOTES["now"])
        vo = VO["now"]
        rows = TLS["rows"]
        tab = TLSTable(rows, with_ca=True)
        hy = [i for i, r in enumerate(rows) if r["group"] == "X25519MLKEM768"]
        pl = [i for i, r in enumerate(rows) if r["group"] == "X25519"]
        p256_ca = [i for i, r in enumerate(rows) if r["cas"][0] == "EC P-256"]
        assert len(hy) == 12 and len(pl) == 2 and [rows[i]["label"] for i in p256_ca] == TLS["p256_ca"]

        self.voice(vo[0])
        self.play(FadeIn(tab.heads), Create(tab.rule), FadeIn(tab.rows, lag_ratio=0.03), run_time=0.9)
        self.watch_with(lambda rt: [self.wave(tab, rt)])
        self.cue("Twelve")
        self.play(*[Indicate(tab.pq_part[i], color=PQ_C, scale_factor=1.12) for i in hy], run_time=0.8)
        self.cue("if the curve")
        self.play(*[tab.ec_part[i].animate.set_opacity(0.3) for i in range(len(rows))], run_time=0.6)
        self.cue("lattice half")
        self.play(*[tab.pq_part[i].animate.set_color(GOOD) for i in hy], run_time=0.6)
        self.play(LaggedStart(*[Indicate(tab.pq_part[i], color=GOOD, scale_factor=1.1) for i in hy], lag_ratio=0.1),
                  run_time=1.0)
        self.hold()

        self.voice(vo[1])

        def cell_box(m, color=AMBER):
            return RoundedRectangle(width=m.body.width + 0.16, height=tab.pitch * 0.92, corner_radius=0.06
                                    ).move_to([m.body.get_x(), m.get_y(), 0]).set_stroke(color, 2.5)

        weak = VGroup(*[cell_box(tab.kex[i]) for i in pl])
        ca_boxes = VGroup(*[cell_box(tab.ca[i]) for i in p256_ca])
        chrome = VGroup(line_txt("Chrome plans:", fs=21, color=INK, weight="BOLD"),
                        line_txt("no P-256 authorities", fs=21, color=EC_C),
                        line_txt("from 15 March 2027", fs=21, color=INK)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        put(chrome, 3.75, 1.15)
        labs = VGroup(line_txt("Anthropic, OpenAI:", fs=21, color=INK, weight="BOLD"),
                      line_txt("their own systems", fs=21, color=PQ_C),
                      line_txt("first half of 2027", fs=21, color=INK)).arrange(DOWN, aligned_edge=LEFT, buff=0.08)
        put(labs, 3.75, -0.85)
        self.cue("Two rely")
        self.play(Create(weak), *[tab.ec_part[i].animate.set_opacity(1).set_color(AMBER) for i in pl], run_time=0.6)
        self.watch(*weak, color=AMBER, style="glow")
        self.cue("four certificates")
        self.play(Create(ca_boxes), run_time=0.6)
        self.watch(*ca_boxes, color=AMBER, style="glow")
        self.cue("Chrome plans")
        self.play(FadeIn(chrome, shift=LEFT * 0.1), run_time=0.6)
        self.cue("Both labs")
        self.play(FadeIn(labs, shift=LEFT * 0.1), run_time=0.5)
        self.hold()

        # the answer, with the three pictures in miniature
        self.voice(vo[2])
        mini_w = digit_block(F["numbers"]["RSA-2048"]["n"][: 24 * 8 - 3] + "...", 24, fs=17, color=PUB_C, frame=PUB_C)
        C = F["curve"]
        mp = Plot((-1.4, -1.4, 1.4, 1.4), (0, C["p"]), (0, C["p"]))
        mini_c = VGroup(*[Dot(mp.P(x, y), radius=0.04, color=EC_C) for x, y in C["points"]])
        mini_c.add(Rectangle(width=2.8, height=2.8).set_stroke(FAINT, 2))
        mini_l = lattice((0, 0), color=PQ_C, half=(1.7, 1.3))
        minis = [mini_w, mini_c, mini_l]
        verdict = [("RSA-2048", PUB_C, "not broken", GOOD, True, "1024-bit keys: now within reach"),
                   ("256-bit curves", EC_C, "probably weaker", AMBER, False, ""),
                   ("ML-KEM", PQ_C, "not affected", GOOD, True, "post-quantum certificates: next")]
        cols, subs = VGroup(), []
        for x, m, (name, nc, state, sc, tick, sub) in zip((-4.55, 0.0, 4.55), minis, verdict):
            st = line_txt(state, fs=24, color=sc, weight="BOLD")
            st_row = VGroup(make_tick(GOOD, sw=5, scale=0.55), st).arrange(RIGHT, buff=0.14) if tick else VGroup(st)
            row = VGroup(line_txt(name, fs=24, color=nc, weight="BOLD"), st_row).arrange(DOWN, buff=0.1)
            m.move_to([x, 0.75, 0])
            row.move_to([x, -1.35, 0])
            cols.add(VGroup(m, row))
            subs.append(line_txt(sub, fs=19, color=MUTED).move_to([x, -1.98, 0]) if sub else None)
        how = line_txt("found while testing AI models · reported to the US government first", fs=21, color=INK)
        how.move_to([0, -2.55, 0])
        self.play(FadeOut(VGroup(tab, weak, ca_boxes, chrome, labs)), run_time=0.5)
        self.cue("did Anthropic")
        self.play(FadeIn(cols[0][0]), FadeIn(cols[1][0]), FadeIn(cols[2][0]), run_time=0.6)
        self.watch(cols[0][0], color=PUB_C, every=1.6)
        self.cue("so far, no")
        self.play(FadeIn(cols[0][1], shift=UP * 0.1), FadeIn(subs[0]), ripple(cols[0][0], color=GOOD), run_time=0.6)
        self.cue("where a weakness")
        self.play(FadeIn(cols[1][1], shift=UP * 0.1), glow(cols[1][0][-1], AMBER, rt=0.9), run_time=0.9)
        self.watch(cols[1][0], color=AMBER, every=1.6)
        self.cue("while testing")
        self.play(FadeIn(how, shift=UP * 0.1), run_time=0.5)
        self.hold()

        self.voice(vo[3])
        self.cue("seem to have bent")
        self.play(Indicate(cols[1][1], color=AMBER, scale_factor=1.05), run_time=0.6)
        self.cue("Half of the")
        self.play(FadeIn(cols[2][1], shift=UP * 0.1), ripple(cols[2][0], color=PQ_C), FadeOut(how), run_time=0.7)
        self.watch(cols[2][0], color=PQ_C, every=1.6)
        self.cue("for certificates")
        self.play(FadeIn(subs[2], shift=UP * 0.1),
                  self.keep("RSA-2048 stands. Half the fix is already in your browser."), run_time=0.7)
        self.settle(ambient=lambda rt: [Rotate(mini_l, angle=0.1 * rt, run_time=rt, rate_func=there_and_back)])
        self.wipe()


def clear(scene, *mobs):
    """Leave before the next picture arrives (quotation cards take their highlights)."""
    anims = []
    for m in mobs:
        anims += m.gone() if isinstance(m, QuoteCard) else [FadeOut(m, run_time=0.4)]
    scene.play(*anims)


class _Flat(_Common, Scene):
    pass


class Intro(_Flat):
    def construct(self):
        self.over_card(INTRO_VO)
        self.play_intro()


class Lock(_Flat):
    def construct(self):
        self.scene_lock()


class Everywhere(_Flat):
    def construct(self):
        self.scene_everywhere()


class Ways(_Flat):
    def construct(self):
        self.scene_ways()


class Happened(_Flat):
    def construct(self):
        self.scene_happened()


class Which(_Flat):
    def construct(self):
        self.scene_which()


class Now(_Flat):
    def construct(self):
        self.scene_now()


class Outro(_Flat):
    def construct(self):
        self.play_outro()


class BreakRSAFilm(_Flat):
    def construct(self):
        self.play_all()
