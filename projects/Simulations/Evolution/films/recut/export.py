"""Assemble the clean picture and a subtitled screening copy."""

import re
import subprocess
from itertools import pairwise

from films.demo import FPS
from films.demo.layout import PEARL, font
from PIL import Image, ImageDraw

from .design import CUES, GUIDE, NAVY
from .render import MEDIA, VIEWS

MASTER = GUIDE / "Evolution-Lab.mp4"
SCREENING = GUIDE / "Evolution-Lab-readthrough.mp4"
SUBS = MASTER.with_suffix(".srt")
CHAPTERS = {
    0: "The faster fish",
    16: "What does survival cost?",
    100: "Same rules, same winner?",
    152: "Can both keep breeding?",
    196: "Can tails evolve without mutation?",
    228: "The grandchildren",
}
BREAKS = {
    0: [10],
    8: [8, 14],
    16: [8],
    23: [4],
    28: [5, 12],
    36: [4, 10, 19],
    45: [3, 11, 17],
    55: [8, 12],
    63: [5],
    68: [5],
    72: [4],
    76: [4],
    81: [5],
    86: [],
    90: [6],
    95: [6],
    100: [8],
    107: [9],
    114: [7],
    121: [10],
    128: [4, 7],
    134: [6],
    140: [8],
    146: [6],
    152: [8],
    159: [8],
    166: [5],
    171: [4, 9],
    177: [5],
    182: [5, 13],
    189: [7],
    196: [7],
    202: [8, 12],
    209: [6, 12],
    216: [6],
    222: [11],
    228: [4, 8],
    234: [5, 9],
}


def sublines(words):
    line = " ".join(words)
    if len(line) <= 42:
        return line
    candidates = []
    for i in range(1, len(words)):
        first, second = " ".join(words[:i]), " ".join(words[i:])
        if max(len(first), len(second)) > 42:
            continue
        bonus = 12 if first[-1] in ".,?" else 0
        candidates.append((abs(len(first) - len(second)) - bonus, f"{first}\n{second}"))
    return min(candidates)[1]


def captions():
    for start, end, _, marked in CUES:
        speech, delivery = marked.split("<br>")
        words = speech.replace("[EMPHASIS] ", "").replace("**", "").split()
        pause = words.index("[BEAT]") if "[BEAT]" in words else -1
        if pause >= 0:
            words.pop(pause)
        period = 60 / int(re.search(r"(\d+) WPM", delivery)[1])
        spare = end - start - len(words) * period - 0.32 * (pause >= 0)
        if spare < -0.001:
            raise ValueError(f"Line at {start} s overruns by {-spare:.3f} s")
        cursor = start
        for first, last in pairwise([0, *BREAKS[start], len(words)]):
            stop = start + last * period + spare / 2 + 0.32 * (0 <= pause <= last)
            if last == len(words):
                stop = end
            yield round(cursor * FPS), round(stop * FPS), sublines(words[first:last])
            cursor = stop


def timestamp(frame):
    total, ms = divmod(round(frame * 1000 / FPS), 1000)
    return f"00:{total // 60:02}:{total % 60:02},{ms:03}"


def srt():
    return (
        "\n\n".join(
            f"{n}\n{timestamp(a)} --> {timestamp(b)}\n{line}"
            for n, (a, b, line) in enumerate(captions(), 1)
        )
        + "\n"
    )


def chapters():
    yield ";FFMETADATA1\ntitle=Evolution Lab\n"
    for start, end in pairwise([*CHAPTERS, CUES[-1][1]]):
        yield f"[CHAPTER]\nTIMEBASE=1/1000\nSTART={start * 1000}\nEND={end * 1000}\ntitle={CHAPTERS[start]}\n"


def ffmpeg(*args):
    subprocess.run(
        ["ffmpeg", "-hide_banner", "-loglevel", "error", "-y", *args], check=True
    )


def assemble():
    playlist = MEDIA / "clips.ffconcat"
    playlist.write_text("".join(f"file '{start:03d}.mp4'\n" for start in VIEWS))
    metadata = MEDIA / "chapters.ffmeta"
    metadata.write_text("".join(chapters()), encoding="utf-8")
    SUBS.write_text(srt(), encoding="utf-8")
    ffmpeg(
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        playlist,
        "-i",
        MEDIA / "effects.wav",
        "-i",
        SUBS,
        "-f",
        "ffmetadata",
        "-i",
        metadata,
        "-map",
        "0:v",
        "-map",
        "1:a",
        "-map",
        "2:s",
        "-map_metadata",
        "3",
        "-map_chapters",
        "3",
        "-c:v",
        "copy",
        "-c:a",
        "aac",
        "-b:a",
        "256k",
        "-c:s",
        "mov_text",
        "-metadata:s:s:0",
        "language=eng",
        "-disposition:s:0",
        "default",
        "-movflags",
        "+faststart",
        MASTER,
    )


def screening():
    face = font("book", 52)
    playlist = MEDIA / "captions.ffconcat"
    entries = []
    for a, b, line in captions():
        image = Image.new("RGB", (1920, 180), NAVY)
        draw = ImageDraw.Draw(image)
        draw.line((160, 1, 1760, 1), "#325468", 2)
        draw.multiline_text(
            (960, 88),
            line,
            font=face,
            fill=PEARL,
            anchor="mm",
            align="center",
            spacing=9,
        )
        image.save(MEDIA / f"caption-{a}.png")
        entry = f"file 'caption-{a}.png'\noption framerate {FPS}\n"
        entries.append(f"{entry}duration {(b - a) / FPS:.8f}\n")
    playlist.write_text("".join(entries) + entry)
    graph = (
        f"[0:v]scale=1600:900:flags=lanczos,pad=1920:900:160:0:color=0x{NAVY[1:]}[picture];"
        f"[1:v]fps={FPS},format=yuv420p[strip];[picture][strip]vstack=shortest=1[output]"
    )
    ffmpeg(
        "-i",
        MASTER,
        "-f",
        "concat",
        "-safe",
        "0",
        "-i",
        playlist,
        "-filter_complex",
        graph,
        "-map",
        "[output]",
        "-map",
        "0:a",
        "-map_chapters",
        "0",
        "-c:a",
        "copy",
        "-c:v",
        "libx264",
        "-preset",
        "veryfast",
        "-crf",
        "17",
        "-threads",
        "4",
        "-movflags",
        "+faststart",
        SCREENING,
    )


if __name__ == "__main__":
    assemble()
    screening()
