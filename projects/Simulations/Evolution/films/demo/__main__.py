"""Render individual silent pictures or the entire film at 60 fps."""

import argparse
import json
from time import perf_counter

from evolution.record import encode

from . import FPS, MEDIA, SCRIPT, SIZE
from .coda import Return
from .controls import Controls
from .foragers import BlueWater, Shallows
from .hunters import Hunters
from .inheritance import Offspring
from .majority import Majority
from .opening import Overture
from .parallel import Wall
from .pursuit import Pursuit
from .selection import Selection

SCENES = {
    "21-overture": Overture,
    "22-shallows": Shallows,
    "23-blue-water": BlueWater,
    "24-pursuit": Pursuit,
    "25-offspring": Offspring,
    "26-parallel": Wall,
    "27-controls": Controls,
    "28-majority": Majority,
    "29-hunters": Hunters,
    "30-selection": Selection,
    "31-return": Return,
}


def frames(name, seconds):
    camera = SCENES[name]()
    for i in range(seconds * FPS):
        yield camera(i / FPS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scenes", nargs="*")
    args = parser.parse_args()
    times = {s["scene"]: s["seconds"] for s in json.loads(SCRIPT.read_text())["scenes"]}
    for name in args.scenes or times:
        if name not in SCENES:
            parser.error(f"Unknown shot {name}")
        start = perf_counter()
        print(f"Filming {name}  {times[name] * FPS} frames", flush=True)
        encode(MEDIA / f"{name}.mp4", frames(name, times[name]), FPS, SIZE)
        print(f"{name} complete in {perf_counter() - start:.1f} s", flush=True)


if __name__ == "__main__":
    main()
