import argparse
import subprocess
import sys
from pathlib import Path

SHOTS = (
    ("trial", "01-movement"),
    ("footage", "02-food-web"),
    ("family", "03-inheritance"),
    ("comparison", "04-experiment"),
    ("walkthrough", "05-laboratory"),
)


def main():
    parser = argparse.ArgumentParser(
        description="Join five silent 1080p replay clips in build order."
    )
    parser.add_argument(
        "--rebuild", action="store_true", help="Render all five clips again."
    )
    rebuild = parser.parse_args().rebuild
    directory = Path(__file__).resolve().parent
    listing = []
    for module, name in SHOTS:
        if rebuild or not (directory / "shots" / f"{name}.mp4").is_file():
            subprocess.run(
                [sys.executable, "-m", f"evolution.{module}"], cwd=directory, check=True
            )
        listing.append(f"file 'file:{name}.mp4'\n")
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
            "Evolution.mp4",
        ],
        input="".join(listing),
        text=True,
        cwd=directory / "shots",
        check=True,
    )


if __name__ == "__main__":
    main()
