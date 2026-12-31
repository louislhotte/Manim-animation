"""Place local voice takes, time captions and mux a chaptered picture."""

import subprocess

import numpy as np
import sfx
from scipy.io import wavfile
from scipy.signal import resample_poly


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


def place_lines(scene, takes, offset, captions, media):
    voice = np.zeros((2, scene["seconds"] * sfx.RATE))
    last = 0
    for line in scene["lines"]:
        take = next(takes)
        if take["text"] != line["text"]:
            raise ValueError(f"Stale recording for line {take['n']}")
        start, end = take["speech"]
        rate, pcm = wavfile.read(media / "narration/takes" / take["wav"])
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
        if captions is None:
            continue
        words = take["words"]
        for group in balanced(line["text"], 68):
            part, words = words[: len(group.split())], words[len(group.split()) :]
            base = offset + line["at"] - start
            a = max(0, base + part[0]["start"] - 0.05)
            b = min(base + part[-1]["end"] + 0.18, offset + scene["seconds"])
            body = "\n".join(balanced(group, 42))
            captions.append((a, b, body))
    return voice


def ffmpeg(*args, cwd):
    subprocess.run(["ffmpeg", "-v", "error", "-y", *args], check=True, cwd=cwd)


def mux(picture, audio, destination, *, media, chapters=None):
    chapter_input = ["-f", "ffmetadata", "-i", chapters] if chapters else []
    chapter_map = ["-map_chapters", "2", "-map_metadata", "2"] if chapters else []
    ffmpeg(
        "-i",
        picture,
        "-i",
        audio,
        *chapter_input,
        *chapter_map,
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
        cwd=media,
    )
