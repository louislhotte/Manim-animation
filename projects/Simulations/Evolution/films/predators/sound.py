"""Align local narration and the repository's effects with the recorded frames."""

import json
import subprocess

import numpy as np
import sfx
from scipy.io import wavfile
from scipy.signal import resample_poly

from . import MEDIA, SCRIPT, SHOTS


def stamp(seconds):
    millis = round(1000 * seconds)
    minutes, rest = divmod(millis, 60000)
    hours, minutes = divmod(minutes, 60)
    return f"{hours:02}:{minutes:02}:{rest // 1000:02},{rest % 1000:03}"


def balanced(text, width):
    if len(text) <= width or " " not in text:
        return [text]
    breaks = [i for i, char in enumerate(text) if char == " "]
    split = min(
        breaks,
        key=lambda i: abs(i - len(text) / 2) - (8 if text[i - 1] in ".,?" else 0),
    )
    return balanced(text[:split], width) + balanced(text[split + 1 :], width)


def subtitles(captions):
    entries = []
    for i, (start, end, body) in enumerate(captions):
        if i + 1 < len(captions):
            end = min(end, captions[i + 1][0] - 0.04)
        if start >= end:
            raise ValueError(f"Invalid caption at {start}")
        entries.append(f"{i + 1}\n{stamp(start)} --> {stamp(end)}\n{body}\n")
    return "\n".join(entries)


def place_lines(scene, takes, offset, captions):
    voice = np.zeros((2, scene["seconds"] * sfx.RATE))
    last = 0
    for line in scene["lines"]:
        take = next(takes)
        if take["text"] != line["text"]:
            raise ValueError(f"Stale recording for line {take['n']}")
        start, end = take["speech"]
        rate, pcm = wavfile.read(MEDIA / "narration/takes" / take["wav"])
        first = max(0, round((start - 0.085) * rate))
        signal = pcm[first : round((end + 0.12) * rate)].astype(float) / 32768
        signal = resample_poly(signal, sfx.RATE, rate)
        signal *= min(
            0.103 / np.sqrt(np.mean(signal**2)), 0.85 / np.max(np.abs(signal))
        )
        begin = round((line["at"] - start + first / rate) * sfx.RATE)
        finish = begin + len(signal)
        if begin < last or finish > voice.shape[1]:
            raise ValueError(f"Speech overlap at {scene['scene']} line {take['n']}")
        voice[:, begin:finish] = signal
        last = finish
        words = take["words"]
        for group in balanced(line["text"], 68):
            part, words = words[: len(group.split())], words[len(group.split()) :]
            base = offset + line["at"] - start
            a = max(0, base + part[0]["start"] - 0.05)
            b = min(base + part[-1]["end"] + 0.18, offset + scene["seconds"])
            body = "\n".join(balanced(group, 42))
            captions.append((a, b, body))
    return voice


def effects(scene, voice):
    bed = sfx.Bed(scene["seconds"])
    bed.air(0.045)
    for cue in scene["effects"]:
        sfx.play_event(bed, cue, cue["at"])
    audio = bed.dry + bed.pad + sfx.room(bed.send)
    t = np.arange(bed.n) / sfx.RATE
    duck = 1 - 0.54 * np.clip(sfx.envelope(voice) / 0.16, 0, 1)
    return (
        audio * duck * sfx.smooth(t / 0.16) * sfx.smooth((scene["seconds"] - t) / 0.4)
    )


def ffmpeg(*args):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True, cwd=MEDIA)


def chapter_marks(scenes):
    lines = [";FFMETADATA1", "title=The Last Hunter"]
    start = 0
    for scene in scenes:
        guide = SHOTS / (scene["scene"] + ".md")
        title = guide.read_text().splitlines()[0].removeprefix("# ")
        end = start + scene["seconds"] * 1000
        lines.extend(
            [
                "[CHAPTER]",
                "TIMEBASE=1/1000",
                f"START={start}",
                f"END={end}",
                f"title={title}",
            ]
        )
        start = end
    path = MEDIA / "chapters.ffmeta"
    path.write_text("\n".join(lines) + "\n")
    return path


def mux(picture, audio, destination, *, chapters=None):
    marks = (
        ["-f", "ffmetadata", "-i", chapters, "-map_chapters", "2", "-map_metadata", "2"]
        if chapters
        else []
    )
    ffmpeg(
        "-i",
        picture,
        "-i",
        audio,
        *marks,
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-movflags",
        "+faststart",
        destination,
    )


def main():
    scenes = json.loads(SCRIPT.read_text())["scenes"]
    takes = iter(json.loads((MEDIA / "narration/takes.json").read_text())["takes"])
    captions = []
    offset = 0
    playlist = []
    stems = {"narration": [], "effects": [], "mix": []}
    for scene in scenes:
        name = scene["scene"]
        picture = MEDIA / f"{name}.mp4"
        if abs(sfx.seconds_of(picture) - scene["seconds"]) > 0.02:
            raise ValueError(f"Unexpected duration for {name}")
        voice = place_lines(scene, takes, offset, captions)
        fx = effects(scene, voice)
        mix = sfx.master(voice + fx, lufs=-16, ceiling=0.76)
        stems["narration"].append(voice)
        stems["effects"].append(fx)
        stems["mix"].append(mix)
        track = MEDIA / f"{name}.wav"
        sfx.save(track, mix)
        mux(picture, track, SHOTS / f"{name}.mp4")
        playlist.append(f"file '{picture.name}'")
        offset += scene["seconds"]
        print(name, offset, flush=True)
    for name, layers in stems.items():
        sfx.save(MEDIA / f"{name}.wav", np.hstack(layers))
    (MEDIA / "clips.txt").write_text("\n".join(playlist) + "\n")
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
    )
    mux(
        "picture.mp4",
        "mix.wav",
        SHOTS / "Evolution-III.mp4",
        chapters=chapter_marks(scenes),
    )
    (SHOTS / "Evolution-III.srt").write_text(subtitles(captions), encoding="utf-8")


if __name__ == "__main__":
    main()
