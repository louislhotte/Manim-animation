"""Say every line of the film with Kokoro, and write the timings the film is cut to.

    ~/docs/mlx-audio/.venv/bin/python narration/speak.py          # needs mlx-audio (Apple silicon)

One take per line goes to ``media/narration/takes`` (a take is kept as long as its
text, voice and speed do not change). ``narration/voice.json`` then holds, for every
line, how long it takes to say and when each of its words starts: the film reads
that file, gives each beat the length of its line and puts each cue on its word.
After a change of the narration: speak.py, render, place.py.
"""

from __future__ import annotations

import hashlib
import json
import os
import sys
import wave
from pathlib import Path

os.environ.setdefault("HF_HUB_OFFLINE", "1")
os.environ.setdefault("HF_HUB_DISABLE_TELEMETRY", "1")

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import FILM_DIR, RATE, VOICE_JSON, lines  # noqa: E402

MODEL = "mlx-community/Kokoro-82M-bf16"
VOICE = "af_heart"
SPEED = 0.92
LEAD, TAIL = 0.05, 0.12  # silence kept before the first sound and after the last, seconds
# Spellings for the voice only (the film's text is not changed): word -> what Kokoro reads.
SAY = {}

TAKES = Path(os.environ.get("MX_MEDIA_DIR") or FILM_DIR / "media") / "narration" / "takes"


def spoken(text):
    for word, how in SAY.items():
        text = text.replace(word, how)
    return text


def take(pipeline, text):
    """(samples, [(token text, start, end), ...]) for one line."""
    pieces, tokens, offset = [], [], 0.0
    for result in pipeline(spoken(text), voice=VOICE, speed=SPEED):
        a = np.asarray(result.audio, dtype=np.float32).reshape(-1)
        assert np.isfinite(a).all() and np.abs(a).max() < 1.0
        for t in result.tokens or []:
            if t.start_ts is not None:
                tokens.append((t.text, offset + float(t.start_ts), offset + float(t.end_ts)))
        pieces.append(a)
        offset += len(a) / RATE
    a = np.concatenate(pieces)
    loud = np.flatnonzero(np.abs(a) > 0.004)
    first = max(0, int(loud[0]) - int(LEAD * RATE))
    last = min(len(a), int(loud[-1]) + int(TAIL * RATE))
    cut = first / RATE
    return a[first:last], [(w, s - cut, e - cut) for w, s, e in tokens]


def marks(text, tokens):
    """``[[index of a word in the line, second it starts at], ...]``: the film asks
    "when does the narrator reach this phrase?" with the phrase's place in the text."""
    out, cursor = [], 0
    for word, start, _ in tokens:
        word = word.strip()
        i = text.find(word, cursor) if word else -1
        if i < 0:  # Kokoro rewrote it (a number, a symbol): no anchor here
            continue
        out.append([i, round(max(0.0, start), 3)])
        cursor = i + len(word)
    return out


def main():
    TAKES.mkdir(parents=True, exist_ok=True)
    pipeline = None
    voice = {"model": MODEL, "voice": VOICE, "speed": SPEED, "lines": {}}
    for ln in lines():
        key = hashlib.sha256(json.dumps([spoken(ln["text"]), VOICE, SPEED, MODEL]).encode()).hexdigest()[:12]
        wav, meta = TAKES / f"{ln['id']}-{key}.wav", TAKES / f"{ln['id']}-{key}.json"
        if not (wav.exists() and meta.exists()):
            if pipeline is None:
                from mlx_audio.tts.models.kokoro.pipeline import KokoroPipeline
                from mlx_audio.tts.utils import load_model

                pipeline = KokoroPipeline(lang_code="a", model=load_model(MODEL), repo_id=MODEL)
            audio, tokens = take(pipeline, ln["text"])
            with wave.open(str(wav), "wb") as f:
                f.setparams((1, 2, RATE, 0, "NONE", "not compressed"))
                f.writeframes(np.round(audio * 32767).astype("<i2").tobytes())
            meta.write_text(json.dumps({"text": ln["text"], "duration": len(audio) / RATE, "tokens": tokens}, indent=1))
        data = json.loads(meta.read_text())
        m = marks(ln["text"], data["tokens"])
        words = len(ln["text"].split())
        voice["lines"][ln["text"]] = {"id": ln["id"], "take": wav.name, "dur": round(data["duration"], 3), "marks": m}
        print(f"{ln['id']:14} {data['duration']:5.2f} s  {words:3d} words  {words / data['duration']:.2f} w/s  "
              f"{len(m)}/{words} anchors")  # fmt: skip
    VOICE_JSON.write_text(json.dumps(voice, indent=1))
    total = sum(v["dur"] for v in voice["lines"].values())
    print(f"wrote {VOICE_JSON} ({len(voice['lines'])} lines, {total:.1f} s of speech)")


if __name__ == "__main__":
    main()
