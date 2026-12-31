"""Write the editable cut with scene-local narration markers."""

import json
from math import isclose
from pathlib import Path
from tempfile import NamedTemporaryFile, TemporaryDirectory
from zipfile import ZIP_STORED, ZipFile

import opentimelineio as otio
from films.demo import FPS, ROOT
from films.demo.package import check
from films.demo.timeline import frames

MEDIA = ROOT / "output/feature"
TIMELINE = MEDIA / "Evolution-Lab.otio"
SCRIPT = ROOT / "films/feature/narration/cues.json"
KIT = MEDIA.parent / "Evolution-Lab-feature.zip"
STEMS = (("Voice", "voice.wav"), ("Ambience", "ambience.wav"))


def clip(name, filename, seconds):
    span = frames(0, seconds)
    source = otio.schema.ExternalReference(target_url=filename, available_range=span)
    return otio.schema.Clip(name=name, media_reference=source, source_range=span)


def project(scenes):
    cut = otio.schema.Timeline(
        name="Evolution Lab", global_start_time=otio.opentime.RationalTime(0, FPS)
    )
    picture = otio.schema.Track(name="Picture", kind=otio.schema.TrackKind.Video)
    for scene in scenes:
        name = scene["scene"]
        shot = clip(name, f"{name}.mp4", scene["seconds"])
        for line in scene["lines"]:
            if not 0 <= line["at"] < scene["seconds"]:
                raise ValueError(f"Narration marker outside {name}")
            shot.markers.append(
                otio.schema.Marker(
                    name=line["text"],
                    marked_range=frames(line["at"], 0),
                    color=otio.schema.MarkerColor.CYAN,
                )
            )
        picture.append(shot)
    cut.tracks.append(picture)
    duration = sum(scene["seconds"] for scene in scenes)
    for name, filename in STEMS:
        audio = otio.schema.Track(name=name, kind=otio.schema.TrackKind.Audio)
        audio.append(clip(name, filename, duration))
        cut.tracks.append(audio)
    return cut


def verify(path, scenes):
    cut = otio.adapters.read_from_file(str(path))
    picture, *audio = cut.tracks
    start = 0
    count = 0
    for shot, scene in zip(picture, scenes, strict=True):
        if (
            shot.media_reference.target_url != f"{scene['scene']}.mp4"
            or shot.source_range != frames(0, scene["seconds"])
            or shot.range_in_parent() != frames(start, scene["seconds"])
        ):
            raise ValueError(f"Incorrect media or timing for {shot.name}")
        for marker, line in zip(shot.markers, scene["lines"], strict=True):
            at = shot.transformed_time(marker.marked_range.start_time, cut.tracks)
            if marker.name != line["text"] or not isclose(
                at.to_seconds(), start + line["at"], abs_tol=1e-7
            ):
                raise ValueError(f"Misaligned narration marker on {shot.name}")
            count += 1
        start += scene["seconds"]
    for track, (name, filename) in zip(audio, STEMS, strict=True):
        (stem,) = track
        if (
            track.kind != otio.schema.TrackKind.Audio
            or stem.media_reference.target_url != filename
            or stem.source_range != frames(0, start)
        ):
            raise ValueError(f"Incorrect media or timing for {name}")
    return len(picture), count, start


def archive(scenes):
    with TemporaryDirectory(dir=KIT.parent) as scratch:
        path = Path(scratch) / KIT.name
        with ZipFile(path, "w", compression=ZIP_STORED) as kit:
            kit.write(TIMELINE, TIMELINE.name)
            for _, filename in STEMS:
                kit.write(MEDIA / filename, filename)
            for scene in scenes:
                filename = scene["scene"] + ".mp4"
                kit.write(MEDIA / filename, filename)
            kit.write(ROOT / "shots/feature/voiceover.md", "Voiceover.md")
        check(path)
        path.replace(KIT)


def main():
    scenes = json.loads(SCRIPT.read_text(encoding="utf-8"))["scenes"]
    MEDIA.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=MEDIA, suffix=".otio", delete=False) as pending:
        path = Path(pending.name)
    try:
        otio.adapters.write_to_file(project(scenes), str(path))
        shots, markers, duration = verify(path, scenes)
        path.replace(TIMELINE)
    finally:
        path.unlink(missing_ok=True)
    archive(scenes)
    print(f"{TIMELINE}   {shots} clips   {markers} markers   {duration} seconds")


if __name__ == "__main__":
    main()
