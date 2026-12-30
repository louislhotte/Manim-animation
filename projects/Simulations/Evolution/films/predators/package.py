"""Collect the narrated chapter, edit tracks, shot guides and measurements."""

import json
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from . import MEDIA, ROOT, SCRIPT, SHOTS

TABLES = (
    "alternatives",
    "coexistence",
    "delta-hour",
    "dominance",
    "encounters",
    "feeding-cove",
    "feeding-fast",
    "feeding-slow",
    "foraging",
    "inlet-hour",
    "intermediate",
    "lagoon-17",
    "lagoon-food",
    "lagoon",
    "longevity",
    "mutation",
    "predators",
)


def files():
    yield SHOTS / "Evolution-III.mp4"
    yield SHOTS / "Evolution-III.srt"
    yield SHOTS / "chapter-three.md"
    yield SCRIPT
    for scene in json.loads(SCRIPT.read_text())["scenes"]:
        for extension in (".mp4", ".md"):
            yield SHOTS / (scene["scene"] + extension)
    for name in (
        "picture.mp4",
        "narration.wav",
        "effects.wav",
        "mix.wav",
        "chapters.ffmeta",
    ):
        yield MEDIA / name
    yield ROOT / "results/predators.md"
    for table in TABLES:
        yield ROOT / f"results/{table}.csv"


def main():
    target = ROOT / "output/The-Last-Hunter.zip"
    intro = (
        "# The Last Hunter\n\n"
        "[Watch the film](shots/Evolution-III.mp4) · "
        "[Edit the nine shots](shots/chapter-three.md) · "
        "[Explore the results](results/predators.md)\n\n"
        "The video contains nine chapter markers. The silent picture and stereo "
        "audio tracks in `output/predators` share a four-minute timeline. "
        "The reproduction commands in the guides run in the Python project.\n"
    )
    with ZipFile(target, "w", compression=ZIP_DEFLATED) as kit:
        for path in files():
            mode = ZIP_STORED if path.suffix == ".mp4" else ZIP_DEFLATED
            kit.write(path, path.relative_to(ROOT), compress_type=mode)
        extra = MEDIA / "delta-15min.mp4"
        guide = extra.with_suffix(".md")
        if extra.exists() and guide.exists():
            kit.write(extra, extra.name, compress_type=ZIP_STORED)
            kit.write(guide, guide.name)
            intro += "\n[Bonus cut at 15 minutes](delta-15min.mp4) · [Guide](delta-15min.md)\n"
        kit.writestr("README.md", intro)
    with ZipFile(target) as kit:
        damaged = kit.testzip()
        if damaged:
            raise ValueError(f"Unable to read {damaged}")
        print(
            f"{target}   {len(kit.namelist())} files   {target.stat().st_size:,} bytes"
        )


if __name__ == "__main__":
    main()
