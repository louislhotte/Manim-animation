"""Export the edit, verify its source files and gather the montage kit."""

import json
import posixpath
import re
import wave
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

from . import MEDIA, ROOT, SCRIPT, SHOTS
from .timeline import PORTABLE
from .timeline import main as export_timelines

TARGET = ROOT / "output/Evolution-Lab.zip"
WELCOME = """# Evolution Lab

[Watch the four-minute film](shots/Evolution-Lab.mp4) · [Open the shot guide](shots/tech-demo.md) · [Edit the timeline](output/demo/Evolution-Lab.otio)

Extract the complete archive before editing. The portable OpenTimelineIO project uses the silent picture and three 48 kHz stereo tracks beside it. Relink to that directory if your editor asks for media. The finished mix is an alternative to the individual tracks.

The eleven numbered MP4 files in the shots folder each carry the released mix. Their Markdown guides list the exact edit points and explain the simulation events. The title image and five specimen plates are in output/demo. The 53 voice takes and their word timings are in output/demo/narration. Measurements from the experiments are in results.
"""


def files(scenes):
    yield SHOTS / "Evolution-Lab.mp4"
    yield SHOTS / "Evolution-Lab.srt"
    yield SHOTS / "tech-demo.md"
    yield SCRIPT
    yield SCRIPT.with_name("config.json")
    takes = MEDIA / "narration/takes.json"
    yield takes
    for take in json.loads(takes.read_text())["takes"]:
        path = takes.parent / "takes" / take["wav"]
        yield path
        yield path.with_suffix(".json")
    yield Path(__file__).with_name("counts.csv")
    for scene in scenes:
        for ext in (".mp4", ".md"):
            yield SHOTS / (scene["scene"] + ext)
    yield PORTABLE
    for name in ("picture.mp4", "cover.png", "chapters.ffmeta"):
        yield MEDIA / name
    for name in ("Shoal", "Ember", "Oracle", "Baleen", "Lance"):
        yield MEDIA / f"plates/{name}.png"
    for name in ("narration", "effects", "atmosphere", "mix"):
        path = MEDIA / f"{name}.wav"
        with wave.open(str(path)) as audio:
            seconds = sum(s["seconds"] for s in scenes)
            if audio.getparams()[:4] != (2, 2, 48000, seconds * 48000):
                raise ValueError(f"Misaligned source {name}")
        yield path
    for name in ("coexistence", "selection", "delta-hour", "intermediate"):
        yield ROOT / f"results/{name}.csv"


def check(path):
    with ZipFile(path) as kit:
        bad = kit.testzip()
        if bad:
            raise ValueError(f"Corrupt entry {bad}")
        names = set(kit.namelist())
        for file in names:
            if not file.endswith(".md"):
                continue
            for target in re.findall(r"\]\(([^)#]+)", kit.read(file).decode()):
                ref = posixpath.normpath(
                    posixpath.join(posixpath.dirname(file), target)
                )
                if ref not in names:
                    raise ValueError(f"Broken link from {file} to {target}")
        return len(names)


def main():
    scenes = json.loads(SCRIPT.read_text())["scenes"]
    export_timelines()
    with NamedTemporaryFile(dir=TARGET.parent, suffix=".zip", delete=False) as pending:
        path = Path(pending.name)
    try:
        with ZipFile(path, "w", compression=ZIP_DEFLATED, compresslevel=2) as kit:
            kit.writestr("README.md", WELCOME)
            for item in files(scenes):
                mode = ZIP_STORED if item.suffix in (".mp4", ".png") else ZIP_DEFLATED
                kit.write(item, item.relative_to(ROOT), compress_type=mode)
        count = check(path)
        path.replace(TARGET)
    finally:
        path.unlink(missing_ok=True)
    print(f"{TARGET}   {count} files   {TARGET.stat().st_size:,} bytes")


if __name__ == "__main__":
    main()
