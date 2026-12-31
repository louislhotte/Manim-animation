"""Print three aligned editing stems and combine the eleven takes with the picture."""

import argparse
import json
from itertools import islice

import numpy as np
import sfx
from films.audio import ffmpeg, mux, place_lines, subtitles
from scipy.signal import butter, sosfilt

from . import ACTS, MEDIA, SCRIPT, SHOTS
from .foley import RATE, render
from .score import SHEETS

ATMOSPHERE = (
    ((40, 47, 54), (38, 45, 52, 59), 11.8),
    ((38, 45, 52), (43, 50, 59), 9.78),
    ((43, 50, 57), (36, 43, 50, 59), 9.1),
    ((40, 47, 55), (45, 52, 59), 12.78),
    ((41, 48, 55), (43, 50, 54, 59), 12.84),
    ((40, 47, 54), (38, 45, 52, 57), 15.87),
    ((38, 45, 52), (43, 50, 57), 12.1),
    ((36, 43, 50), (41, 48, 55, 60), 15.86),
    ((40, 47, 55), (38, 45, 52), 14.97),
    ((38, 45, 54), (43, 50, 57), 15.89),
    ((40, 47, 55), (40, 47, 54), 7.73),
)
LAYERS = ("narration", "effects", "atmosphere")


def pool(seconds, index, events, tones, voice):
    bed = sfx.Bed(seconds)
    bed.air(0.032)
    a, b, pivot = tones
    bed.chord(a, 0.31 if index == 0 else -0.54, pivot + 1.6, 0.016)
    bed.chord(b, pivot - 1.11, seconds + 0.97, 0.014)
    for n, event in enumerate(events):
        t = event["at"]
        if not 0 <= t < seconds:
            raise ValueError(f"Effect outside shot at {t}s")
        if not event.get("water"):
            sfx.play_event(bed, event, t)
            continue
        pcm = render(event["kind"], event["dur"], 21700 + index * 301 + n)
        pan = event["pan"]
        pcm *= np.sqrt(np.array([[1 - pan], [1 + pan]])) * event["gain"]
        start = round(t * RATE)
        length = min(bed.n - start, pcm.shape[1])
        bus = bed.pad if event["kind"] == "ambience" else bed.dry
        bus[:, start : start + length] += pcm[:, :length]
    time = np.arange(bed.n) / RATE
    under = np.clip(sfx.envelope(voice, attack=0.053, release=0.28) / 0.19, 0, 1)
    fade = sfx.smooth(time / 0.008) * sfx.smooth((seconds - time) / 0.31)
    ambience = bed.pad * fade * (1 - 0.38 * under)
    effects = (
        (bed.dry + sfx.room(bed.send, seed=7001 + index)) * fade * (1 - 0.51 * under)
    )
    return effects, ambience


def mixdown(scenes):
    if sfx.RATE != RATE:
        raise ValueError("Incompatible sample rates")
    takes = iter(json.loads((MEDIA / "narration/takes.json").read_text())["takes"])
    seconds = sum(s["seconds"] for s in scenes)
    tracks = np.zeros((3, 2, seconds * RATE), dtype=np.float32)
    captions = []
    offset = 0
    highpass = butter(2, 67, "highpass", fs=RATE, output="sos")
    for j, (scene, sheet, tones) in enumerate(
        zip(scenes, SHEETS, ATMOSPHERE, strict=True)
    ):
        name = scene["scene"]
        voice = place_lines(scene, takes, offset, captions, MEDIA)
        voice = sosfilt(highpass, voice)
        events = sheet()
        fx, ambience = pool(scene["seconds"], j, events, tones, voice)
        end = offset + scene["seconds"]
        tracks[:, :, offset * RATE : end * RATE] = voice, fx, ambience
        offset = end
        print(f"{name}   {len(events)} sound cues", flush=True)
    if next(takes, None) is not None:
        raise ValueError("Unused takes in narration")
    for name, data in zip(LAYERS, tracks, strict=True):
        if not np.isfinite(data).all() or np.abs(data).max() >= 1:
            raise ValueError(f"Invalid stem {name}")
        sfx.save(MEDIA / f"{name}.wav", data)
    final = sfx.master(tracks.sum(axis=0), lufs=-16, ceiling=0.75)
    sfx.save(MEDIA / "mix.wav", final)
    (SHOTS / "Evolution-Lab.srt").write_text(subtitles(captions), encoding="utf-8")
    print(f"{len(captions)} captions   {seconds}s", flush=True)


def chapters(scenes):
    start = 0
    it = iter(scenes)
    titles = [";FFMETADATA1", "title=Evolution Lab"]
    for title, count in ACTS:
        end = start + 1000 * sum(s["seconds"] for s in islice(it, count))
        titles.extend(
            (
                "[CHAPTER]",
                "TIMEBASE=1/1000",
                f"START={start}",
                f"END={end}",
                f"title={title}",
            )
        )
        start = end
    path = MEDIA / "chapters.ffmeta"
    path.write_text("\n".join(titles) + "\n", encoding="utf-8")
    return path


def assemble(scenes):
    playlist = []
    offset = 0
    final = sfx.decode(MEDIA / "mix.wav")
    for scene in scenes:
        name = scene["scene"]
        picture = MEDIA / f"{name}.mp4"
        if abs(sfx.seconds_of(picture) - scene["seconds"]) > 0.001:
            raise ValueError(f"Unexpected duration for {name}")
        end = offset + scene["seconds"] * RATE
        wav = MEDIA / f"{name}.wav"
        sfx.save(wav, final[:, offset:end] * (32768 / 32767))
        mux(picture, wav, SHOTS / f"{name}.mp4", media=MEDIA)
        playlist.append(f"file '{picture.name}'")
        offset = end
    if offset != final.shape[1]:
        raise ValueError("Audio and picture disagree")
    (MEDIA / "clips.txt").write_text("\n".join(playlist) + "\n", encoding="utf-8")
    ffmpeg(
        "-f",
        "concat",
        "-i",
        "clips.txt",
        "-c",
        "copy",
        "-movflags",
        "+faststart",
        "picture.mp4",
        cwd=MEDIA,
    )
    mux(
        "picture.mp4",
        "mix.wav",
        SHOTS / "Evolution-Lab.mp4",
        media=MEDIA,
        chapters=chapters(scenes),
    )
    print(SHOTS / "Evolution-Lab.mp4", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument("--audio-only", action="store_true")
    mode.add_argument("--picture-only", action="store_true")
    args = parser.parse_args()
    scenes = json.loads(SCRIPT.read_text())["scenes"]
    if not args.picture_only:
        mixdown(scenes)
    if not args.audio_only:
        assemble(scenes)


if __name__ == "__main__":
    main()
