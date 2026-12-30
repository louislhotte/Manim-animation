"""Build the portable edit with one timed voice marker per spoken passage."""

from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

import opentimelineio as otio
from films.demo import FPS, ROOT
from films.demo.package import check
from films.demo.timeline import frames

from .design import CUES, GUIDE
from .export import MASTER, SCREENING, SUBS
from .render import MEDIA, VIEWS

TIMELINE = MEDIA / "Evolution-Lab-recut.otio"
KIT = MEDIA.parent / "Evolution-Lab-recut.zip"
WELCOME = """# Evolution Lab · Four-minute edit

[Watch with captions](shots/recut/Evolution-Lab-readthrough.mp4) · [Read the script](shots/recut/voiceover.md) · [Follow the shots](shots/recut/direction.md) · [Open the timeline](output/recut/Evolution-Lab-recut.otio)

Extract the complete folder first. The timeline has eight silent clips at 60 fps, one continuous stereo effects track and 38 markers for the new voiceover. Relink to the files next to the timeline if your editor requests them. Put the new voice on a separate track. The [English subtitles](shots/recut/Evolution-Lab.srt) start at zero.

The [full-frame film](shots/recut/Evolution-Lab.mp4) includes effects and selectable captions. The time windows in the script refer to that film. Rebuild commands in the shot guide run in the original Python project.
"""


def project():
    cut = otio.schema.Timeline(
        name="Evolution Lab", global_start_time=otio.opentime.RationalTime(0, FPS)
    )
    picture = otio.schema.Track(name="Picture", kind=otio.schema.TrackKind.Video)
    sound = otio.schema.Track(name="Effects", kind=otio.schema.TrackKind.Audio)
    for start, (end, view) in VIEWS.items():
        span = frames(0, end - start)
        source = otio.schema.ExternalReference(
            target_url=f"{start:03d}.mp4", available_range=span
        )
        clip = otio.schema.Clip(
            name=view.__name__, media_reference=source, source_range=span
        )
        for a, b, label, script in CUES:
            if start <= a < end:
                line, delivery = script.replace("**", "").split("<br>")
                clip.markers.append(
                    otio.schema.Marker(
                        name=label,
                        marked_range=frames(a - start, b - a),
                        color=otio.schema.MarkerColor.CYAN,
                        metadata={"speech": line, "delivery": delivery.strip("*")},
                    )
                )
        picture.append(clip)
    span = frames(0, CUES[-1][1])
    audio = otio.schema.ExternalReference(
        target_url="effects.wav", available_range=span
    )
    sound.append(
        otio.schema.Clip(
            name="Reef ambience and effects", media_reference=audio, source_range=span
        )
    )
    cut.tracks.extend([picture, sound])
    otio.adapters.write_to_file(cut, str(TIMELINE))
    saved = otio.adapters.read_from_file(str(TIMELINE))
    if any(track.duration() != span.duration for track in saved.tracks):
        raise ValueError("The picture and effects must both last four minutes")
    markers = [
        (
            clip.transformed_time(
                mark.marked_range.start_time, saved.tracks
            ).to_seconds(),
            mark.marked_range.duration.to_seconds(),
            mark.name,
        )
        for clip in saved.tracks[0]
        for mark in clip.markers
    ]
    if markers != [(a, b - a, label) for a, b, label, _ in CUES]:
        raise ValueError("Voice markers drifted from their picture cues")
    return [
        MEDIA / clip.media_reference.target_url
        for track in saved.tracks
        for clip in track
    ]


def main():
    files = project() + [
        TIMELINE,
        MASTER,
        SCREENING,
        SUBS,
        GUIDE / "voiceover.md",
        GUIDE / "direction.md",
        ROOT / "films/demo/counts.csv",
    ]
    files.extend((ROOT / "films/recut").glob("*.py"))
    files.extend(
        ROOT / "results" / f"{name}.csv"
        for name in ("coexistence", "selection", "delta-hour", "intermediate")
    )
    with NamedTemporaryFile(dir=KIT.parent, suffix=".zip", delete=False) as pending:
        path = Path(pending.name)
    try:
        with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=2) as archive:
            archive.writestr("README.md", WELCOME)
            for item in files:
                archive.write(
                    item,
                    item.relative_to(ROOT),
                    compress_type=ZIP_STORED if item.suffix == ".mp4" else ZIP_DEFLATED,
                )
        count = check(path)
        path.replace(KIT)
    finally:
        path.unlink(missing_ok=True)
    print(f"{count} files, {len(CUES)} markers, {KIT.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
