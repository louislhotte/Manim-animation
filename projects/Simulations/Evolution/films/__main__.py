"""Render, assemble and package the Evolution replays."""

import argparse
import json
import subprocess
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile
from zipfile import ZIP_DEFLATED, ZIP_STORED, ZipFile

import montage

from .kit import FPS, OUTPUT, SIZE

ROOT = OUTPUT.parent
SHOTS = (
    ("reef", "06-reef", 19),
    ("forms", "07-shapes", 26),
    ("retirement", "08-last-birth", 21),
    ("limits", "09-lifespan", 47),
    ("diversity", "10-diversity", 41),
    ("selection", "11-selection", 24),
    ("lab", "12-laboratory", 26),
    ("paired", "13-paired", 30),
)
CHAPTER = OUTPUT / "Evolution-II.mp4"


def check(path, seconds):
    data = subprocess.check_output(
        [
            "ffprobe",
            "-v",
            "error",
            "-select_streams",
            "v:0",
            "-show_entries",
            "stream=codec_name,width,height,r_frame_rate,nb_frames",
            "-of",
            "json",
            str(path),
        ]
    )
    stream = json.loads(data)["streams"][0]
    if (
        stream["codec_name"],
        stream["width"],
        stream["height"],
        stream["r_frame_rate"],
        int(stream["nb_frames"]),
    ) != ("h264", *SIZE, f"{FPS}/1", seconds * FPS):
        raise ValueError(f"Unexpected clip format or duration for {path.name}")


def join(clips, target, seconds):
    listing = "".join(f"file 'file:{clip.name}'\n" for clip in clips)
    with NamedTemporaryFile(dir=OUTPUT, suffix=".mp4", delete=False) as pending:
        temp = Path(pending.name)
    try:
        subprocess.run(
            [
                "ffmpeg",
                "-v",
                "error",
                "-y",
                "-protocol_whitelist",
                "file,pipe",
                "-f",
                "concat",
                "-safe",
                "0",
                "-i",
                "pipe:0",
                "-c",
                "copy",
                "-movflags",
                "+faststart",
                str(temp),
            ],
            input=listing,
            text=True,
            cwd=OUTPUT,
            check=True,
        )
        check(temp, seconds)
        temp.replace(target)
    finally:
        temp.unlink(missing_ok=True)
    print(target)


def pack():
    target = ROOT / "output" / "Evolution-II.zip"
    target.parent.mkdir(exist_ok=True)
    with ZipFile(target, "w", compression=ZIP_DEFLATED) as archive:
        for _, name, _ in SHOTS:
            archive.write(
                OUTPUT / f"{name}.mp4", f"shots/{name}.mp4", compress_type=ZIP_STORED
            )
            archive.write(OUTPUT / f"{name}.md", f"shots/{name}.md")
        archive.write(OUTPUT / "chapter-two.md", "shots/chapter-two.md")
        for path in sorted((ROOT / "results").iterdir()):
            if path.suffix in (".csv", ".md"):
                archive.write(path, "results/" + path.name)
    print(target)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--rebuild", action="store_true", help="Render all eight new clips again."
    )
    parser.add_argument(
        "--full", action="store_true", help="Also join the two chapters."
    )
    parser.add_argument(
        "--pack",
        action="store_true",
        help="Save an editing kit with footage, narration cues and data.",
    )
    args = parser.parse_args()
    clips = []
    for module, name, seconds in SHOTS:
        path = OUTPUT / f"{name}.mp4"
        if args.rebuild or not path.is_file():
            subprocess.run(
                [sys.executable, "-m", f"films.{module}"], cwd=ROOT, check=True
            )
        check(path, seconds)
        clips.append(path)
    duration = sum(seconds for _, _, seconds in SHOTS)
    join(clips, CHAPTER, duration)
    if args.full:
        first = OUTPUT / "Evolution.mp4"
        if not first.is_file():
            montage.assemble(ROOT)
        check(first, 82)
        join([first, CHAPTER], OUTPUT / "Evolution-Full.mp4", 82 + duration)
    if args.pack:
        pack()


if __name__ == "__main__":
    main()
