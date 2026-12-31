"""A continuous 48 kHz stereo underwater effects stem for Evolution Lab."""

import json
import subprocess
from math import ceil, pi
from pathlib import Path

import numpy as np
import sfx
from films.demo import ROOT
from films.demo.foley import RATE, render
from films.demo.score import cue, dots, opening, shaker, sonar, sweep, water
from films.recut import sound

SCRIPT = Path(__file__).parent / "narration" / "cues.json"
OUTPUT = ROOT / "output/feature/effects.wav"
BLOCK = 10


def remap(events, points):
    """Time the contact or center of a pass, preserving the natural decay."""
    local, old = zip(*points, strict=True)
    for event in events:
        kind = event["kind"]
        duration = event.get("dur", 0)
        lead = {"pass": 0.48, "dive": 0.22, "whoosh": 0.5, "bubbles": 0.5}.get(kind, 0)
        contact = 0.006 if kind in ("strike", "plink") else 0
        center = event["at"] + lead * duration + contact
        if not old[0] <= center < old[-1]:
            continue
        result = event.copy()
        if lead or kind in ("riser", "counting", "scatter"):
            start = event["at"]
            end = start + duration
            scale = (np.interp(end, old, local) - np.interp(start, old, local)) / (
                min(end, old[-1]) - max(start, old[0])
            )
            result["dur"] = duration * scale
        result["at"] = (
            np.interp(center, old, local) - lead * result.get("dur", 0) - contact
        )
        yield result


def chapter(view, index, seconds):
    sides = (-0.39, 0.39, -0.39, 0.39) if view == "rules" else (-0.62, 0, 0.62)
    pan = sides[index]
    choice = 7.31 if not index else 1.63
    if not index:
        yield dots(0.06, 1.17, 47, 0.039)
        for i, side in enumerate(sides):
            yield water(0.51 + 0.095 * i, "glass", 0.28, 0.072, side)
        yield water(2.07, "bubbles", 3.32, 0.051, -0.3)
    else:
        yield sweep(0, 1.25, 1092, 166, 0.091, (0, sides[index - 1]))
    yield cue(choice, "switch", 0.122, pan)
    yield water(choice + 0.04, "plink", 0.36, 0.112, pan)
    yield sweep(seconds - 1.5, 1.65, 162, 1285, 0.093, (pan, 0))
    yield water(seconds - 0.76, "pass", 1.39, 0.104, pan * 0.45)


def launch(name, seconds):
    yield sweep(0, 1.28, 1097, 182, 0.086, (-0.7, 0.7))
    yield cue(1.23, "knock", 0.102, 0.37, pitch=153)
    yield dots(1.37, 1.48, {"delta": 64, "coves": 72, "tails": 128}[name], 0.038)
    for at in np.arange(1.46, seconds - 1, 0.6):
        yield cue(at, "tick", 0.059, 0.43, f=1920)
    yield sweep(seconds - 1.02, 1.03, 176, 1074, 0.094, (0.32, -0.27), "rush")
    yield water(seconds - 0.39, "dive", 1.76, 0.119)


def finish(name, seconds):
    yield sweep(0, 0.89, 936, 213, 0.091, (0.64, -0.24))
    yield cue(0.88, "knock", 0.118, pitch=146)
    if name == "coves":
        yield sweep(1.4, 3, 1510, 172, 0.099, (0.59, -0.55))
        yield shaker(1.4, 2.98, 36, 0.052)
        yield cue(4.4, "switch", 0.114)
    yield water(seconds - 1.15, "pass", 1.26, 0.114, -0.27)


def delta():
    for at, side in ((24, -0.19), (42, -0.68), (72, -0.57), (108, 0.11)):
        yield sweep(at - 0.55, 1.1, 281, 1450, 0.081, (side, 0.64))
        yield cue(at + 0.1, "switch", 0.093, 0.57)
    yield water(2.12, "pass", 2.14, 0.107, 0.34)
    yield dots(3.43, 2.61, 93, 0.045)
    yield sweep(8.23, 1.84, 850, 96, 0.081, (0.47, 0.21))
    yield cue(10.067, "sub", 0.111, 0.28)
    yield sonar(12.17, 0.074)
    yield water(19.09, "bubbles", 2.86, 0.057, -0.39)
    yield water(25.95, "plink", 0.39, 0.136, 0.53)
    yield water(30.47, "pass", 2.39, 0.084, -0.24)
    yield cue(36, "knock", 0.106, 0.54)
    yield water(43.83, "bubbles", 2.5, 0.059, -0.65)
    yield cue(48.567, "sub", 0.115, -0.61)
    yield water(55.01, "pass", 2.67, 0.112, 0.4)
    yield cue(61.433, "sub", 0.092, -0.4)
    yield dots(66.56, 2.2, 51, 0.034)
    yield water(72.81, "bubbles", 2.71, 0.053, -0.45)
    yield water(79.61, "pass", 2.03, 0.103, 0.23)
    yield sweep(85.57, 3.68, 308, 1104, 0.077, (-0.55, 0.63), "rush")
    yield water(89.244, "plink", 0.45, 0.169, 0.58)
    yield water(94.12, "bubbles", 2.31, 0.051, -0.6)
    yield sonar(102, 0.094)
    yield dots(108.11, 0.91, 64, 0.046)
    yield water(115.06, "pass", 2.9, 0.095, -0.38)
    yield sweep(124.79, 1.67, 342, 1273, 0.079, (-0.52, 0.46))
    yield dots(126.03, 0.63, 64, 0.048)
    yield water(131.12, "bubbles", 3.11, 0.055, 0.34)
    yield cue(138.05, "switch", 0.103, 0.49)
    yield dots(138.09, 0.92, 64, 0.039)


def coves():
    yield water(1.21, "pass", 2.1, 0.102, -0.62)
    yield dots(2.61, 2.14, 62, 0.039)
    yield sweep(5.03, 2.92, 1018, 92, 0.096, (-0.27, -0.68))
    yield cue(7.95, "sub", 0.121, -0.61)
    yield water(14.86, "pass", 2.41, 0.102, 0.57)
    yield sweep(15.82, 3.08, 804, 111, 0.079, (0.69, 0.23))
    yield cue(18.9, "sub", 0.109, 0.61)
    yield water(24.18, "bubbles", 2.41, 0.057, 0.13)
    yield water(31.19, "pass", 2.17, 0.079)
    yield sonar(36, 0.062)
    yield cue(36.167, "tap", 0.087, -0.21)
    yield cue(38.567, "tap", 0.092)
    yield water(42.08, "plink", 0.47, 0.118, 0.19)
    yield sweep(43.31, 2.47, 531, 77, 0.071)
    yield cue(45.783, "sub", 0.127, 0.21)
    yield water(53.13, "bubbles", 2.62, 0.043, 0.32)
    yield water(61.14, "pass", 2.86, 0.082, 0.57)
    yield water(66.12, "bubbles", 2.73, 0.053, 0.26)


def tails():
    yield dots(0.24, 1.12, 64, 0.038)
    yield water(1.83, "bubbles", 2.78, 0.048)
    yield water(5.91, "pass", 1.96, 0.098, -0.57)
    yield water(9.02, "pass", 2.08, 0.098, 0.57)
    yield sweep(12.36, 2.49, 219, 941, 0.073, (-0.61, 0.62))
    yield water(15.27, "bubbles", 2.14, 0.046, -0.24)


def live(name, seconds):
    yield from {"delta": delta, "coves": coves, "tails": tails}[name]()
    for at in range(6, seconds + 1, 6):
        yield cue(at, "knock", 0.064, 1.36 * (at / seconds - 0.5), pitch=162)


def timeline(scenes):
    original = (
        sound.reef()
        + sound.family()
        + sound.experiments()
        + sound.coves()
        + sound.inheritance()
        + sound.last_hunt()
    )
    events = []
    levels = []
    start = 0
    for scene in scenes:
        view, source, seconds = scene["view"], scene["source"], scene["seconds"]
        if view == "overture":
            sounds = opening()
        elif isinstance(source, list):
            sounds = remap(original, source)
        elif view in ("rules", "experiments"):
            sounds = chapter(view, source, seconds)
        else:
            sounds = {"launch": launch, "live": live, "finish": finish}[view](
                source, seconds
            )
        for effect in sounds:
            events.append({**effect, "at": start + effect["at"]})
        level = {
            "feeding": 0.082,
            "overture": 0.0,
            "live": 0.078,
            "ending": 0.082,
        }.get(view, 0.064)
        levels.append((start + 0.8, level))
        if view == "overture":
            levels.extend([(start + 13, 0), (start + seconds, 0.064)])
        elif view == "ending":
            levels.extend(
                [(start + 5.3, 0.053), (start + 9.1, 0.029), (start + 16, 0.048)]
            )
        elif view == "live" and source == "coves":
            levels.extend(
                [(start + 42, level), (start + 48, 0.048), (start + 66, 0.067)]
            )
        else:
            levels.append((start + seconds - 0.8, level))
        start += seconds
    if any(not 0 <= e["at"] < start or e.get("dur", 0) + 1.6 > BLOCK for e in events):
        raise ValueError("An effect falls outside the timeline or overlap")
    return start, sorted(events, key=lambda e: e["at"]), levels


def blocks(seconds, events, levels):
    """Carry wakes and reverb across blocks, crossfading only the water bed."""
    fade = np.sin(np.linspace(0, pi / 2, 2 * RATE))
    times, gains = np.asarray(levels).T
    stride = RATE * BLOCK
    tail = np.zeros((2, stride))
    for start in range(0, ceil(seconds), BLOCK):
        bed = sfx.Bed(2 * BLOCK)
        ambient = render("ambience", BLOCK + 2, 8000 + start)
        if start:
            ambient[:, : len(fade)] *= fade
        ambient[:, -len(fade) :] *= fade[::-1]
        ambient *= np.interp(start + np.arange(ambient.shape[1]) / RATE, times, gains)
        bed.dry[:, : ambient.shape[1]] += ambient
        bed.dry[:, :stride] += tail
        for i, effect in enumerate(events):
            at = effect["at"] - start
            if not 0 <= at < BLOCK:
                continue
            if effect.get("water"):
                pcm = render(effect["kind"], effect["dur"], 37000 + i)
                pan = effect["pan"]
                pcm *= np.sqrt([[1 - pan], [1 + pan]]) * effect["gain"]
                j = round(at * RATE)
                bed.dry[:, j : j + pcm.shape[1]] += pcm
            else:
                sfx.play_event(bed, effect, at)
        if np.any(bed.send):
            bed.dry += sfx.room(bed.send, seed=1710 + start)
        tail = bed.dry[:, stride:].copy()
        n = min(stride, round((seconds - start) * RATE))
        end = seconds - start - np.arange(n) / RATE
        bed.dry[:, :n] *= np.sin(np.minimum(end / 1.22, 1) * pi / 2) ** 2
        yield bed.dry[:, :n].T.astype("<f4").tobytes()


def main():
    if RATE != sfx.RATE:
        raise ValueError("Incompatible effects sample rates")
    seconds, events, levels = timeline(
        json.loads(SCRIPT.read_text(encoding="utf-8"))["scenes"]
    )
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    print(f"{len(events)} effects over {seconds} seconds", flush=True)
    command = [
        "ffmpeg",
        "-v",
        "error",
        "-y",
        "-f",
        "f32le",
        "-ar",
        str(RATE),
        "-ac",
        "2",
        "-i",
        "pipe:0",
        "-af",
        "highpass=f=31,lowpass=f=15000,volume=4.2,alimiter=limit=0.41:release=78:level=false:latency=true",
        "-c:a",
        "pcm_s16le",
        str(OUTPUT),
    ]
    with subprocess.Popen(command, stdin=subprocess.PIPE) as process:
        with process.stdin as stream:
            for chunk in blocks(seconds, events, levels):
                stream.write(chunk)
        if process.wait():
            raise RuntimeError("Could not encode the effects stem")
    print(f"{OUTPUT}  {sfx.loudness(OUTPUT):.2f} LUFS")


if __name__ == "__main__":
    main()
