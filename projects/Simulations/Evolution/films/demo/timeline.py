"""Assemble the clean picture and three synchronized stems at the shot cuts."""

import json
from pathlib import Path
from urllib.parse import unquote, urlparse

import opentimelineio as otio

from . import ACTS, FPS, MEDIA, SCRIPT, SHOTS

TRACKS = (
    ("Picture", "picture.mp4", otio.schema.TrackKind.Video),
    ("Narration", "narration.wav", otio.schema.TrackKind.Audio),
    ("Effects", "effects.wav", otio.schema.TrackKind.Audio),
    ("Atmosphere", "atmosphere.wav", otio.schema.TrackKind.Audio),
)
LOCAL = MEDIA.parent / "Evolution-Lab.otio"
PORTABLE = MEDIA / "Evolution-Lab.otio"


def frames(first, seconds):
    return otio.opentime.TimeRange(
        otio.opentime.RationalTime(first * FPS, FPS),
        otio.opentime.RationalTime(seconds * FPS, FPS),
    )


def project(scenes, portable):
    timeline = otio.schema.Timeline(
        name="Evolution Lab", global_start_time=otio.opentime.RationalTime(0, FPS)
    )
    duration = sum(s["seconds"] for s in scenes)
    for track_name, file, kind in TRACKS:
        path = MEDIA / file
        if not path.is_file():
            raise FileNotFoundError(path)
        location = file if portable else path.as_uri()
        track = otio.schema.Track(name=track_name, kind=kind)
        start = 0
        for scene in scenes:
            ref = otio.schema.ExternalReference(
                target_url=location, available_range=frames(0, duration)
            )
            shot = scene["scene"]
            title = (
                (SHOTS / f"{shot}.md")
                .read_text(encoding="utf-8")
                .splitlines()[0]
                .removeprefix("# ")
            )
            name = (
                title
                if kind == otio.schema.TrackKind.Video
                else f"{track_name} · {shot}"
            )
            track.append(
                otio.schema.Clip(
                    name=name,
                    media_reference=ref,
                    source_range=frames(start, scene["seconds"]),
                )
            )
            start += scene["seconds"]
        timeline.tracks.append(track)
    index = 0
    for name, n in ACTS:
        timeline.tracks[0][index].markers.append(
            otio.schema.Marker(
                name=name,
                marked_range=frames(sum(s["seconds"] for s in scenes[:index]), 0),
                color=otio.schema.MarkerColor.CYAN,
            )
        )
        index += n
    return timeline


def verify(path, scenes):
    cut = otio.adapters.read_from_file(str(path))
    if len(cut.tracks) != len(TRACKS):
        raise ValueError(f"Missing tracks in {path}")
    for track, (name, file, kind) in zip(cut.tracks, TRACKS, strict=True):
        if track.kind != kind or name != track.name:
            raise ValueError(f"Expected {name}")
        start = 0
        for clip, scene in zip(track, scenes, strict=True):
            expected = frames(start, scene["seconds"])
            ref = Path(unquote(urlparse(clip.media_reference.target_url).path))
            if (path.parent / ref).resolve() != (MEDIA / file).resolve():
                raise ValueError(f"Wrong media for {clip.name}")
            if clip.source_range != expected or clip.range_in_parent() != expected:
                raise ValueError(f"Misaligned {clip.name}")
            start += scene["seconds"]
    acts = [
        (
            m.name,
            clip.transformed_time(m.marked_range.start_time, cut.tracks).to_seconds(),
        )
        for clip in cut.tracks[0]
        for m in clip.markers
    ]
    remaining = iter(scenes)
    expected = []
    start = 0
    for title, count in ACTS:
        expected.append((title, start))
        start += sum(next(remaining)["seconds"] for _ in range(count))
    if acts != expected:
        raise ValueError("Missing or mistimed chapter markers")
    print(f"{path}   {len(cut.tracks)} tracks   {cut.duration().to_frames()} frames")


def main():
    scenes = json.loads(SCRIPT.read_text())["scenes"]
    for path in (LOCAL, PORTABLE):
        otio.adapters.write_to_file(project(scenes, path == PORTABLE), str(path))
        verify(path, scenes)


if __name__ == "__main__":
    main()
