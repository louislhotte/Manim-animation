"""tools/sfx.py: the sound bed of a film: small synthesised sounds under the voice.

A port of the sound bed of the Lean French Law film (~/docs/editorai-film,
scripts/build-lean-french-law-sound.mjs) to numpy: a slow pad, one chord per scene, and
small sounds for what happens on screen. The small sounds are things heard, not notes
played: the shutter of a slide projector for a cut, a key, paper, air for what moves, a
soft blow where something lands. Everything is made here from sines and filtered noise:
no samples, no network.

The film says what happens and when. Each scene, rendered with ``MX_SFX_DIR=<dir>``,
writes ``<dir>/<Scene>.json``: ``{"scene", "end", "events": [{"t", "kind", ...}]}``
(``t`` in seconds from the scene's start; see ``sfx()`` in animations/Muse/muse.py).
The scenes' offsets in the stitched film are the lengths of their rendered clips, as in
tools/narration/place.py. The film's ``narration/sound.json`` gives the chords::

    {"pad": {"Intro": [38, 45, 50, 53, 57, 64], ...},   # MIDI notes per scene
     "bed_lu": -3,                                      # the bed, against the voice (LU)
     "duck_db": -7,                                     # the bed under a spoken line
     "lufs": -16}                                       # the finished mix

    ~/.cache/manimx/venv/bin/python tools/sfx.py animations/Muse

writes ``media/narration/sfx.wav`` (the bed alone, 48 kHz stereo, as long as the film)
and, when the narrated film exists (``<Film>_1080p60-narrated.mp4``, from place.py),
``media/<Film>_1080p60-final.mp4``: its video stream copied, its voice, and the bed at
``bed_lu`` against the voice, ducked ``duck_db`` under every spoken line (the Lean French
Law mix), the whole at ``lufs``, with no subtitle stream.

Event kinds (each takes ``gain`` and ``pan``: -1 left, 1 right, or [from, to]):
clack (tone), blow (weight), riser (dur), whoosh (f0, f1, dur, shape: swell | ebb |
rush), tick (f), knock (pitch), paper, pop (pitch), tap (pitch), switch, jingle (n, dur), zip
(dur, f0, f1), sub (weight), puff (dur), confirm, crack, typing (dur, keys), counting (dur,
steps), scatter (dur, n, spread, lo, hi).

``--no-voice``: a film with sound effects only. The bed is mastered on its own (a gentle top
cut, a glue compressor, ``lufs``, a look-ahead limiter) and joined to the stitched film as
``media/<Film>_1080p60-sound.mp4``.
"""

from __future__ import annotations

import argparse
import json
import math
import subprocess
import sys
import tempfile
import wave
from pathlib import Path

import numpy as np
from scipy.signal import fftconvolve, lfilter

sys.path.insert(0, str(Path(__file__).resolve().parent / "narration"))
from film import Film  # noqa: E402

RATE = 48000
TAU = 2 * math.pi
rng = np.random.default_rng(1958)


def smooth(v):
    t = np.clip(v, 0, 1)
    return t * t * t * (t * (t * 6 - 15) + 10)


def n_of(seconds):
    return max(1, int(round(seconds * RATE)))


# ---- sources ------------------------------------------------------------------------ #
def breath(seconds, f0, f1, q, env):
    """Noise through a band-pass whose centre glides from f0 to f1: air, a page, a swipe.
    The filter is a biquad updated every 64 samples (its state carried across)."""
    n = n_of(seconds)
    x = rng.uniform(-1, 1, n)
    out = np.empty(n)
    zi = np.zeros(2)
    block = 64
    for s in range(0, n, block):
        p = s / n
        f = f0 * (f1 / f0) ** p
        w = TAU * min(f, RATE * 0.45) / RATE
        alpha = math.sin(w) / (2 * q)
        b = np.array([alpha, 0, -alpha])
        a = np.array([1 + alpha, -2 * math.cos(w), 1 - alpha])
        y, zi = lfilter(b / a[0], a / a[0], x[s:s + block], zi=zi)
        out[s:s + block] = y
    p = np.arange(n) / n
    return out * env(p) * 2.2


def swell(p):
    return np.sin(np.pi * p) ** 2


def rush(p):
    return p ** 2.4 * (1 - smooth((p - 0.9) / 0.1))


def ebb(p):
    return (1 - p) ** 2 * smooth(p / 0.06)


def snap(rate):
    return lambda p: np.exp(-p * rate) * smooth(p / 0.02)


SHAPES = {"swell": swell, "ebb": ebb, "rush": rush}


def drop(seconds, f_from, f_to, fall, decay):
    """A sine whose pitch falls as it dies: the weight of something landing."""
    t = np.arange(n_of(seconds)) / RATE
    f = f_to + (f_from - f_to) * np.exp(-t * fall)
    phase = np.cumsum(TAU * f / RATE)
    return np.sin(phase) * np.exp(-t * decay) * np.minimum(1, t / 0.003)


def layer(*sounds):
    out = np.zeros(max(len(s) for s in sounds))
    for s in sounds:
        out[: len(s)] += s
    return out


def delayed(sound, seconds):
    return np.concatenate([np.zeros(n_of(seconds)), sound])


def tick(f=3200, seconds=0.018):
    return breath(seconds, f, f * 0.8, 2.2, lambda p: np.exp(-p * 7))


def clack(tone=1.0):
    return layer(1.4 * breath(0.012, 5200, 3200, 1.2, snap(9)),
                 1.9 * breath(0.045, 1250 * tone, 820 * tone, 1.6, snap(7)),
                 0.5 * drop(0.09, 170, 88, 60, 48))


def key():
    return layer(tick(3200 + rng.random() * 1800, 0.014), (0.38 + rng.random() * 0.2) * drop(0.035, 260, 170, 90, 110))


def knock(pitch=170):
    return layer(1.6 * breath(0.035, pitch * 2.6, pitch * 1.5, 1.0, snap(6)),
                 0.72 * drop(0.06, pitch * 1.4, pitch, 80, 62), 0.5 * tick(2400, 0.012))


def paper(seconds=0.14, brightness=2600):
    out = breath(seconds, brightness, brightness * 1.5, 0.8, lambda p: (1 - p) ** 1.5 * smooth(p / 0.08))
    grain = np.zeros(len(out))
    g = 0.0
    hits = rng.random(len(out)) < 0.012
    amps = 0.6 + rng.random(len(out)) * 1.6
    for i in range(len(out)):
        if hits[i]:
            g = amps[i]
        g *= 0.992
        grain[i] = g
    return out * (0.35 + grain)


def blow(weight=1.0):
    return layer(0.8 * weight * drop(1.1, 68, 38, 16, 5.4), 0.5 * weight * drop(0.5, 132, 74, 22, 9),
                 1.3 * weight * breath(0.09, 170, 90, 0.7, snap(6)),
                 0.26 * weight * breath(1.1, 700, 240, 0.7, lambda p: (1 - p) ** 3 * smooth(p / 0.03)))


def crack():
    rough = breath(0.09, 1700, 800, 0.9, snap(5))
    rough *= 0.55 + 0.45 * np.sign(np.sin(TAU * 95 * np.arange(len(rough)) / RATE))
    return 0.8 * layer(0.9 * rough, 0.8 * drop(0.4, 100, 46, 30, 11))


def riser(seconds):
    cut = lambda p: 1 - smooth((p - 0.975) / 0.025)  # noqa: E731
    return layer(breath(seconds, 240, 5200, 1.1, lambda p: p ** 2.6 * cut(p)),
                 0.9 * breath(seconds, 70, 190, 0.9, lambda p: p ** 2 * cut(p)))


def pop(pitch=1.0):
    """Something small appearing (a chat bubble): a short, round, rising blip on a soft knock."""
    t = np.arange(n_of(0.06)) / RATE
    f = (600 + 700 * (t / t[-1])) * pitch
    blip = np.sin(np.cumsum(TAU * f / RATE)) * np.exp(-t * 60) * np.minimum(1, t / 0.0015)
    return layer(0.45 * blip, 0.5 * knock(240 * pitch), 0.25 * tick(5200, 0.006))


def tap(pitch=1.0):
    """A fingertip on glass: a tiny click, the knock of the screen, a little body under it."""
    return layer(0.7 * breath(0.004, 4200 * pitch, 3000 * pitch, 1.0, snap(5)),
                 0.6 * drop(0.03, 1100 * pitch, 700 * pitch, 140, 150),
                 0.38 * drop(0.055, 260 * pitch, 180 * pitch, 80, 85))


def switch():
    """A toggle: two taps, the second a little duller."""
    return layer(tap(1.0), delayed(0.85 * tap(0.8), 0.05))


def metal(f0, decay):
    """One small metal object touching another: inharmonic partials that die in a breath."""
    t = np.arange(n_of(0.25)) / RATE
    out = np.zeros(len(t))
    for r, a in zip((1, 1.59, 2.14, 2.76, 3.91), (1, 0.6, 0.5, 0.35, 0.25), strict=True):
        f = f0 * r * (1 + rng.uniform(-0.01, 0.01))
        out += a * np.sin(TAU * f * t + rng.random() * TAU) * np.exp(-t * decay * (1 + 0.4 * r))
    out *= np.minimum(1, t / 0.0008)
    return layer(0.25 * out, 0.5 * breath(0.006, 6000, 4000, 0.9, snap(5)))


def jingle(n=6, dur=0.32):
    """A few keys on a ring: small clinks, close together, none of them ringing on."""
    out = np.zeros(n_of(dur + 0.3))
    for _ in range(n):
        s0 = int(rng.random() ** 1.3 * dur * RATE)
        h = metal(rng.uniform(2300, 3600), rng.uniform(22, 38)) * rng.uniform(0.5, 1.0)
        out[s0:s0 + len(h)] += h[: len(out) - s0]
    return out


def zipline(dur=0.35, f0=1400, f1=5200):
    """A line being drawn: a narrow band of air that rises and thins out."""
    return breath(dur, f0, f1, 1.8, lambda p: smooth(p / 0.12) * (1 - p) ** 1.3)


def sub_hit(weight=1.0):
    """Weight under a big moment: a deep sine that falls and dies slowly, and its thump."""
    return layer(0.9 * weight * drop(1.5, 64, 36, 5, 2.8), 0.5 * weight * breath(0.12, 220, 90, 0.7, snap(5)))


def puff(dur=0.3):
    """Something arriving quietly: a soft breath of air."""
    return breath(dur, 700, 1700, 0.9, swell)


def confirm():
    """A yes: two ticks, the second brighter, and a breath out."""
    return layer(0.8 * tick(2600, 0.016), delayed(0.9 * tick(3800, 0.016), 0.1),
                 0.4 * drop(0.08, 900, 640, 60, 45), delayed(0.35 * drop(0.08, 1250, 900, 60, 45), 0.1),
                 delayed(0.2 * breath(0.3, 3000, 5000, 0.9, ebb), 0.1))


# ---- the bed -------------------------------------------------------------------------- #
class Bed:
    def __init__(self, seconds):
        self.n = n_of(seconds)
        self.dry = np.zeros((2, self.n))
        self.send = np.zeros((2, self.n))
        self.pad = np.zeros((2, self.n))

    def place(self, sound, at, gain=1.0, pan=0.0, room=0.2):
        start = int(round(at * RATE))
        a, b = (pan, pan) if not isinstance(pan, (list, tuple)) else pan
        k = np.arange(len(sound))
        lo, hi = max(0, -start), min(len(sound), self.n - start)
        if hi <= lo:
            return
        k = k[lo:hi]
        where = a + (b - a) * (k / len(sound))
        left = np.cos((where + 1) * np.pi / 4) * gain
        right = np.sin((where + 1) * np.pi / 4) * gain
        s = sound[lo:hi]
        idx = slice(start + lo, start + hi)
        self.dry[0, idx] += s * left
        self.dry[1, idx] += s * right
        self.send[0, idx] += s * left * room
        self.send[1, idx] += s * right * room

    def air(self, level=0.004, t1=None):
        """A room tone under the whole film: soft, dark, slowly breathing noise."""
        n = self.n
        t = np.arange(n) / RATE
        for c in range(2):
            x = np.random.default_rng(11 + c).standard_normal(n)
            x = lfilter([0.02], [1, -0.98], x)  # dark
            x = lfilter([1, -1], [1, -0.995], x)  # nothing below hearing
            breathe = 0.75 + 0.25 * np.sin(TAU * (0.045 + 0.01 * c) * t + c)
            self.pad[c] += x / (np.abs(x).max() + 1e-9) * level * breathe * smooth(t / 2.0)

    def chord(self, notes, t0, t1, level=0.02):
        """One chord, fading in over 2.4 s and out over the last 2.8 s, gently breathing."""
        s0, s1 = max(0, int(t0 * RATE)), min(self.n, int(t1 * RATE))
        if s1 <= s0:
            return
        t = np.arange(s0, s1) / RATE
        fade = smooth((t - t0) / 2.4) * (1 - smooth((t - (t1 - 2.8)) / 2.8))
        root = notes[0] - 12
        if 440 * 2 ** ((root - 69) / 12) >= 38:  # the root an octave down, where speakers still reach
            f = 440 * 2 ** ((root - 69) / 12)
            v = np.sin(TAU * f * t) * level * 0.9 * fade
            self.pad[0, s0:s1] += v * 0.7071
            self.pad[1, s0:s1] += v * 0.7071
        for i, midi in enumerate(notes):
            for cents in (-6, 0, 5):
                f = 440 * 2 ** ((midi + cents / 100 - 69) / 12)
                drift = 0.07 + rng.random() * 0.16
                off = rng.random() * TAU
                lvl = level / (1 + i * 0.22)
                side = (rng.random() - 0.5) * 1.1
                ph = TAU * f * t + rng.random() * TAU
                v = (np.sin(ph) + 0.08 * np.sin(2 * ph)) * lvl * fade * (0.8 + 0.2 * np.sin(TAU * drift * t + off))
                self.pad[0, s0:s1] += v * math.cos((side + 1) * math.pi / 4)
                self.pad[1, s0:s1] += v * math.sin((side + 1) * math.pi / 4)


def play_event(bed, e, at):
    kind = e["kind"]
    g, pan = e.get("gain", 0.1), e.get("pan", 0.0)
    if kind == "clack":
        bed.place(clack(e.get("tone", 1.0)), at, g, pan, 0.22)
    elif kind == "blow":
        bed.place(blow(e.get("weight", 1.0)), at, g, pan, 0.3)
    elif kind == "riser":
        bed.place(riser(e["dur"]), at, g, pan, 0.25)
    elif kind == "whoosh":
        bed.place(breath(e["dur"], e["f0"], e["f1"], e.get("q", 1.1), SHAPES[e.get("shape", "swell")]), at, g, pan, 0.35)
    elif kind == "tick":
        bed.place(tick(e.get("f", 3200), 0.016), at, g, pan, 0.15)
    elif kind == "knock":
        bed.place(knock(e.get("pitch", 170)), at, g, pan, 0.28)
    elif kind == "paper":
        for i in range(5):
            bed.place(paper(0.1 + rng.random() * 0.08, 2000 + rng.random() * 1400), at + i * 0.05 + rng.random() * 0.1,
                      g * (0.6 + rng.random() * 0.5), pan, 0.2)
    elif kind == "pop":
        bed.place(pop(e.get("pitch", 1.0)), at, g, pan, 0.2)
    elif kind == "tap":
        bed.place(tap(e.get("pitch", 1.0)), at, g, pan, 0.12)
    elif kind == "switch":
        bed.place(switch(), at, g, pan, 0.12)
    elif kind == "jingle":
        bed.place(jingle(int(e.get("n", 6)), e.get("dur", 0.32)), at, g, pan, 0.25)
    elif kind == "zip":
        bed.place(zipline(e.get("dur", 0.35), e.get("f0", 1400), e.get("f1", 5200)), at, g, pan, 0.25)
    elif kind == "sub":
        bed.place(sub_hit(e.get("weight", 1.0)), at, g, pan, 0.2)
    elif kind == "puff":
        bed.place(puff(e.get("dur", 0.3)), at, g, pan, 0.3)
    elif kind == "confirm":
        bed.place(confirm(), at, g, pan, 0.25)
    elif kind == "crack":
        bed.place(crack(), at, g, pan, 0.3)
    elif kind == "typing":
        keys, dur = max(1, int(e.get("keys", 10))), e["dur"]
        for i in range(keys):
            bed.place(key(), at + (i + rng.random() * 0.6) / keys * dur, g * (0.7 + rng.random() * 0.5), pan, 0.08)
    elif kind == "counting":
        steps, dur = int(e.get("steps", 30)), e["dur"]
        for k in range(1, steps + 1):
            bed.place(tick(3600 + rng.random() * 1400, 0.008), at + dur * (1 - (1 - k / steps) ** (1 / 3)),
                      g * (0.7 + rng.random() * 0.6), pan, 0.05)
    elif kind == "scatter":
        lo, hi, spread = e.get("lo", 2800), e.get("hi", 5600), e.get("spread", 1.2)
        for _ in range(int(e.get("n", 50))):
            bed.place(tick(lo + rng.random() * (hi - lo), 0.01), at + math.sqrt(rng.random()) * e["dur"],
                      g * (0.6 + rng.random() * 0.8), (rng.random() - 0.5) * spread, 0.2)
    else:
        raise ValueError(f"unknown sound {kind!r}")


def room(x, seconds=1.5, seed=7):
    """A small room: the send bus through a decaying, darkened noise (one per side)."""
    r = np.random.default_rng(seed)
    n = n_of(seconds)
    t = np.arange(n) / RATE
    out = np.zeros_like(x)
    for c in range(2):
        ir = r.standard_normal(n) * np.exp(-t / 0.32)
        ir = lfilter([0.25], [1, -0.75], ir)  # darker as it rings
        ir[: n_of(0.012)] = 0  # a little pre-delay
        out[c] = fftconvolve(x[c], ir)[: x.shape[1]] * 0.02
    return out


# ---- io ----------------------------------------------------------------------------------- #
def run(args, **kw):
    return subprocess.run([str(a) for a in args], check=True, capture_output=True, text=True, **kw)


def seconds_of(path):
    return float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", path]).stdout)


def save(path, pcm):
    pcm = np.clip(pcm, -1, 1)
    with wave.open(str(path), "wb") as f:
        f.setparams((2, 2, RATE, 0, "NONE", "not compressed"))
        f.writeframes(np.round(pcm.T * 32767).astype("<i2").tobytes())


def decode(path):
    """Any audio (or the audio of a video) as float stereo at RATE."""
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", str(path), "-vn", "-ac", "2", "-ar", str(RATE), "-f", "f32le", "-"],
                         check=True, capture_output=True).stdout
    return np.frombuffer(raw, dtype="<f4").reshape(-1, 2).T.astype(np.float64)


def loudness(path):
    """Integrated loudness (LUFS) of a file, as ffmpeg's loudnorm measures it."""
    err = subprocess.run(["ffmpeg", "-hide_banner", "-i", str(path), "-af", "loudnorm=print_format=json", "-f", "null", "-"],
                         capture_output=True, text=True).stderr
    return float(json.loads(err[err.rindex("{"): err.rindex("}") + 1])["input_i"])


def master(x, lufs=-16.0, ceiling=0.8):
    """A film with no voice: a gentle top cut, a slow glue compressor, the loudness, and a
    look-ahead limiter so the loudest moments are turned down, never clipped."""
    from scipy.ndimage import maximum_filter1d, minimum_filter1d, uniform_filter1d
    from scipy.signal import butter

    b, a = butter(2, 15000 / (RATE / 2), "low")
    x = lfilter(b, a, x, axis=1)
    # glue: 1.6:1 above -20 dBFS of short-term level, eased over 80 ms (only the loudest moments)
    rms = np.sqrt(uniform_filter1d((x ** 2).mean(axis=0), n_of(0.05)) + 1e-12)
    thr = 10 ** (-20 / 20)
    gain = np.where(rms > thr, (rms / thr) ** (1 / 1.6 - 1), 1.0)
    x = x * uniform_filter1d(gain, n_of(0.08))
    with tempfile.TemporaryDirectory() as tmp:
        w = Path(tmp) / "m.wav"
        save(w, np.clip(x, -1, 1))
        x = x * 10 ** ((lufs - loudness(w)) / 20)
    # look-ahead limiter: the gain falls 5 ms before a peak and comes back over 60 ms
    peak = maximum_filter1d(np.abs(x).max(axis=0), n_of(0.01))
    g = np.minimum(1.0, ceiling / (peak + 1e-12))
    g = uniform_filter1d(minimum_filter1d(g, n_of(0.06)), n_of(0.01))
    return np.clip(x * g, -ceiling, ceiling)


def envelope(x, attack=0.08, release=0.4):
    """How loud ``x`` is, sample by sample (mono), with a follower's attack and release."""
    level = np.abs(x).max(axis=0)
    hop = 240
    blocks = level[: len(level) // hop * hop].reshape(-1, hop).max(axis=1)
    out = np.zeros_like(blocks)
    a_up, a_down = math.exp(-hop / (attack * RATE)), math.exp(-hop / (release * RATE))
    v = 0.0
    for i, b in enumerate(blocks):
        v = b + (v - b) * (a_up if b > v else a_down)
        out[i] = v
    env = np.repeat(out, hop)
    return np.concatenate([env, np.full(len(level) - len(env), env[-1] if len(env) else 0)])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("film", type=Path)
    ap.add_argument("--events", type=Path, help="where the scenes wrote their sounds (default media/sfx)")
    ap.add_argument("--res", default="1080p60")
    ap.add_argument("--no-voice", action="store_true",
                    help="a film with sound effects only: master the bed and join it to the stitched film")
    args = ap.parse_args()
    info = Film(args.film)
    cfg = json.loads((info.narr / "sound.json").read_text())
    events_dir = args.events or info.media / "sfx"

    offsets, total = {}, 0.0
    for sc in info.scenes:
        clip = info.clips(args.res) / f"{sc}.mp4"
        offsets[sc] = total
        length = seconds_of(clip)
        rec = json.loads((events_dir / f"{sc}.json").read_text())
        assert abs(rec["end"] - length) < 0.05, (sc, "the sound events and the rendered clip disagree", rec["end"], length)
        total += length
    bed = Bed(total)

    bed.air(cfg.get("air_level", 0.004))
    pads = cfg.get("pad", {})
    for sc in info.scenes:
        rec = json.loads((events_dir / f"{sc}.json").read_text())
        for e in rec["events"]:
            play_event(bed, e, offsets[sc] + e["t"])
        if sc in pads:
            t0 = offsets[sc] - (0.4 if offsets[sc] > 0 else 0)
            t1 = offsets[sc] + rec["end"] + 1.2
            bed.chord(pads[sc], t0, t1, cfg.get("pad_level", 0.02))
        print(f"  {sc:10s} at {offsets[sc]:6.2f} s, {len(rec['events'])} sounds")

    voice_mp4 = info.media / f"{info.narrated(args.res)}.mp4"
    voice = decode(voice_mp4) if voice_mp4.exists() and not args.no_voice else None

    mix = bed.dry + bed.pad + room(bed.send + bed.pad * 0.5)
    # below hearing goes; the film starts on a cut (no fade in), and fades out at the end
    mix = lfilter([1, -1], [1, -0.9965], mix, axis=1)
    t = np.arange(bed.n) / RATE
    mix *= 1 - smooth((t - (total - 1.3)) / 1.3)
    mix = np.tanh(mix * (1.12 / (np.abs(mix).max() + 1e-12)))
    out_dir = info.media / "narration"
    out_dir.mkdir(parents=True, exist_ok=True)
    bed_wav = out_dir / "sfx.wav"
    if args.no_voice:
        mix = master(mix, cfg.get("lufs", -16))
    save(bed_wav, mix)
    print(f"{bed_wav} ({total:.2f} s)")
    if args.no_voice:
        film = info.video(args.res)
        final = info.media / f"{info.stitched_name}_{args.res}-sound.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-i", film, "-i", bed_wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "256k", "-shortest", "-sn", final])
        print(f"{final}: sound effects only, {loudness(bed_wav):.1f} LUFS")
        return

    if voice is None:
        print(f"no narrated film yet ({voice_mp4.name}): the bed alone was written")
        return
    # The Lean French Law mix: the bed a few LU under the voice, turned down under every
    # spoken line (opened fast, closed slowly) and back up in the gaps; the whole at -16 LUFS.
    voice = np.pad(voice, ((0, 0), (0, max(0, bed.n - voice.shape[1]))))[:, : bed.n]
    env = envelope(voice, attack=0.03, release=0.45)
    speaking = np.clip(env / (np.percentile(env[env > 0], 90) * 0.25 + 1e-9), 0, 1) if env.any() else env
    duck = 10 ** (cfg.get("duck_db", -7) * speaking / 20)
    with tempfile.TemporaryDirectory() as tmp:
        v_wav, b_wav, m_wav = (Path(tmp) / f"{n}.wav" for n in ("voice", "bed", "mix"))
        save(v_wav, voice)
        lv, lb = loudness(v_wav), loudness(bed_wav)
        gain = 10 ** ((lv + cfg.get("bed_lu", -3) - lb) / 20)
        both = voice + mix * gain * duck
        save(m_wav, np.tanh(both))
        lm = loudness(m_wav)
        both *= 10 ** ((cfg.get("lufs", -16) - lm) / 20)
        peak = np.abs(both).max()
        if peak > 0.84:  # -1.5 dBFS: the loudest moments are rounded off, never clipped
            both = 0.84 * np.tanh(both / 0.84)
        save(m_wav, both)
        final = info.media / f"{info.stitched_name}_{args.res}-final.mp4"
        run(["ffmpeg", "-y", "-v", "error", "-i", voice_mp4, "-i", m_wav, "-map", "0:v", "-map", "1:a", "-c:v", "copy",
             "-c:a", "aac", "-b:a", "192k", "-shortest", "-sn", final])
        print(f"{final}: {loudness(m_wav):.1f} LUFS; the bed {cfg.get('bed_lu', -3)} LU against the voice, "
              f"{cfg.get('duck_db', -7)} dB under it while it speaks")

if __name__ == "__main__":
    main()
