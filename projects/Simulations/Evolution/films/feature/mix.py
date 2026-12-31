"""Lay the measured voice takes over the reef and export a chaptered film."""

import json
import subprocess
import wave
from pathlib import Path
from tempfile import TemporaryDirectory

from films.audio import ffmpeg, place_lines
from films.demo import FPS, ROOT, SIZE
from sfx import RATE

MEDIA = ROOT / "output/feature"
MASTER = ROOT / "shots/feature/Evolution-Lab.mp4"
SCRIPT = Path(__file__).parent / "narration/cues.json"
CHAPTERS = {
    "overture": "Evolution Lab · Five species, one reef",
    "rules": "Four rules · 1. Food",
    "hunt-map": "2. Hunting",
    "swim-map": "3. Swimming",
    "breed-map": "4. Breeding",
    "experiments": "Three experiments · 1. Who wins?",
    "delta": "64 reefs · One hour at 25×",
    "winners": "A majority or a survivor?",
    "cove-map": "2. Can both species keep breeding?",
    "coves": "72 coves · Thirty minutes at 25×",
    "finish-coves": "Rewind to fifteen minutes",
    "tail-map": "3. What gets passed on?",
    "tails": "64 pairs · Seven and a half minutes at 25×",
    "finish-tails": "Count the newborns",
    "return": "The last catch",
}


def speech(scenes, path):
    takes = iter(json.loads((MEDIA / "narration/takes.json").read_text())["takes"])
    with wave.open(str(path), "wb") as track:
        track.setparams((2, 2, RATE, 0, "NONE", "NONE"))
        for scene in scenes:
            block = place_lines(scene, takes, 0, None, MEDIA)
            track.writeframesraw((block.T * 32767).round().astype("<i2").tobytes())
    if next(takes, None) is not None:
        raise ValueError("Unused takes after the last line")


def mix(scenes):
    with TemporaryDirectory(dir=MEDIA) as scratch:
        raw = Path(scratch) / "raw.wav"
        speech(scenes, raw)
        ffmpeg(
            "-i",
            raw,
            "-i",
            "effects.wav",
            "-filter_complex",
            "[0:a]highpass=f=65,acompressor=threshold=0.16:ratio=2:attack=10:"
            "release=100:makeup=1.28,alimiter=limit=0.72:level=false:latency=true,"
            "asplit=2[voice][speech];[speech]apad=pad_dur=1,asetnsamples=n=1024[key];[1:a]volume=0.39,asetnsamples=n=1024:p=0[bed];"
            "[bed][key]sidechaincompress=threshold=0.034:ratio=2:attack=20:"
            "release=380[ambience]",
            "-map",
            "[voice]",
            "voice.wav",
            "-map",
            "[ambience]",
            "ambience.wav",
            cwd=MEDIA,
        )
    for name in ("voice", "ambience"):
        with wave.open(str(MEDIA / f"{name}.wav")) as track:
            if track.getparams()[:4] != (
                2,
                2,
                RATE,
                sum(s["seconds"] for s in scenes) * RATE,
            ):
                raise ValueError(f"{name} must span the picture at 48 kHz stereo")
    ffmpeg(
        "-i",
        "voice.wav",
        "-i",
        "ambience.wav",
        "-filter_complex",
        "amix=inputs=2:normalize=0,alimiter=limit=0.79:level=false:latency=true",
        "mix.wav",
        cwd=MEDIA,
    )


def probe(path):
    command = ["ffprobe", "-v", "error", "-show_streams", "-of", "json", path]
    return json.loads(subprocess.check_output(command))["streams"]


def check_picture(stream, seconds):
    if (
        stream["codec_name"] != "h264"
        or stream["pix_fmt"] != "yuv420p"
        or (stream["width"], stream["height"]) != SIZE
        or stream["r_frame_rate"] != f"{FPS}/1"
        or int(stream["nb_frames"]) != seconds * FPS
        or float(stream["duration"]) != seconds
    ):
        raise ValueError(f"Expected {seconds} seconds of 1080p picture at {FPS} fps")


def playlist(scenes):
    entries = ["ffconcat version 1.0"]
    titles = []
    elapsed = 0
    for scene in scenes:
        name = scene["scene"]
        path = MEDIA / f"{name}.mp4"
        (video,) = probe(path)
        check_picture(video, scene["seconds"])
        entries.append(f"file '{path.name}'")
        if name in CHAPTERS:
            titles.append((elapsed, CHAPTERS[name]))
        elapsed += scene["seconds"]
    metadata = [";FFMETADATA1", "title=Evolution Lab"]
    for (start, title), (end, _) in zip(
        titles, titles[1:] + [(elapsed, "")], strict=True
    ):
        metadata.extend(
            [
                "[CHAPTER]",
                "TIMEBASE=1/1",
                f"START={start}",
                f"END={end}",
                f"title={title}",
            ]
        )
    (MEDIA / "chapters.txt").write_text("\n".join(metadata) + "\n", encoding="utf-8")
    (MEDIA / "clips.ffconcat").write_text("\n".join(entries) + "\n")
    return elapsed


def main():
    scenes = json.loads(SCRIPT.read_text())["scenes"]
    duration = playlist(scenes)
    mix(scenes)
    MASTER.parent.mkdir(exist_ok=True, parents=True)
    with TemporaryDirectory(dir=MASTER.parent) as scratch:
        film = Path(scratch) / MASTER.name
        ffmpeg(
            "-f",
            "concat",
            "-i",
            "clips.ffconcat",
            "-i",
            "mix.wav",
            "-f",
            "ffmetadata",
            "-i",
            "chapters.txt",
            "-map",
            "0:v:0",
            "-map",
            "1:a:0",
            "-map_chapters",
            "2",
            "-map_metadata",
            "2",
            "-sn",
            "-c:v",
            "copy",
            "-c:a",
            "aac",
            "-b:a",
            "256k",
            "-metadata:s:a:0",
            "language=eng",
            "-movflags",
            "+faststart",
            film,
            cwd=MEDIA,
        )
        tracks = {item["codec_type"]: item for item in probe(film)}
        check_picture(tracks["video"], duration)
        if (
            "subtitle" in tracks
            or abs(float(tracks["audio"]["duration"]) - duration) > 1 / FPS
        ):
            raise ValueError("Expected synchronized narration without subtitles")
        film.replace(MASTER)
    print(
        f"{MASTER.name} · {duration} s · {len(scenes)} shots · {len(CHAPTERS)} chapters"
    )


if __name__ == "__main__":
    main()
