"""Align local narration and the repository's effects with the recorded frames."""

import json

import numpy as np
import sfx
from films.audio import ffmpeg, mux, place_lines, subtitles

from . import MEDIA, SCRIPT, SHOTS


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
        voice = place_lines(scene, takes, offset, captions, MEDIA)
        fx = effects(scene, voice)
        mix = sfx.master(voice + fx, lufs=-16, ceiling=0.76)
        stems["narration"].append(voice)
        stems["effects"].append(fx)
        stems["mix"].append(mix)
        track = MEDIA / f"{name}.wav"
        sfx.save(track, mix)
        mux(picture, track, SHOTS / f"{name}.mp4", media=MEDIA)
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
        cwd=MEDIA,
    )
    mux(
        "picture.mp4",
        "mix.wav",
        SHOTS / "Evolution-III.mp4",
        chapters=chapter_marks(scenes),
        media=MEDIA,
    )
    (SHOTS / "Evolution-III.srt").write_text(subtitles(captions), encoding="utf-8")


if __name__ == "__main__":
    main()
