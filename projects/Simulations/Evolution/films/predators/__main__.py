import argparse
import json

from evolution.record import encode
from films.kit import FPS, SIZE

from . import MEDIA, SCRIPT
from .scenes import SCENES


def main():
    parser = argparse.ArgumentParser(
        description="Render the reef documentary from simulation events"
    )
    parser.add_argument("chapters", nargs="*")
    args = parser.parse_args()
    durations = {
        s["scene"]: s["seconds"] for s in json.loads(SCRIPT.read_text())["scenes"]
    }
    for name in args.chapters or durations:
        if name not in SCENES:
            parser.error(f"Unknown chapter {name!r}")
        print(f"Filming {name}", flush=True)
        encode(
            MEDIA / f"{name}.mp4",
            SCENES[name](durations[name]),
            FPS,
            SIZE,
        )


if __name__ == "__main__":
    main()
