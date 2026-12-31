"""Draw the narrated chapters and preserve the complete 25× camera runs."""

import argparse
import json
from time import perf_counter

import pygame
from evolution.record import encode
from films.demo import FPS, ROOT, SIZE
from films.demo.layout import PEARL, linger, word
from films.demo.opening import Overture
from films.predators.camera import ramp
from films.recut.coves import Coves
from films.recut.delta import Delta, count_overlay
from films.recut.design import cue_label
from films.recut.ending import Ending
from films.recut.family import Family
from films.recut.feeding import Feeding
from films.recut.majority import Majority
from films.recut.tails import Tails
from films.recut.transitions import MOVES, Transition

from .atlas import Atlas
from .bridges import Bridge

MEDIA = ROOT / "output/feature"
SCRIPT = ROOT / "films/feature/narration/cues.json"


class Example(Delta):
    def __init__(self):
        super().__init__()
        self.wall = None

    def __call__(self, t):
        if t < 121:
            return super().__call__(t)
        if self.wall is None:
            self.wall = super().__call__(121).copy()
        frame = self.wall.copy()
        word(frame, cue_label(t), 960, 57, 58, "book", PEARL, linger(t, 121, 128, 0.39))
        count_overlay(frame, t)
        return frame


VIEWS = {
    "overture": Overture,
    "feeding": Feeding,
    "family": Family,
    "setup": Example,
    "majority": Majority,
    "coves": Coves,
    "tails": Tails,
    "ending": Ending,
}


def read():
    return json.loads(SCRIPT.read_text(encoding="utf-8"))["scenes"]


def still(name, edge):
    return pygame.image.load(MEDIA / f"{name}-{edge}.png").convert(32)


def animation(scene):
    camera_type = VIEWS[scene["view"]]
    if camera_type is Overture:
        camera = camera_type(fade_out=False)
        for i in range(scene["seconds"] * FPS):
            yield camera(i / FPS)
        return
    camera = camera_type()
    keys = scene["source"]
    first = keys[0][1]
    previous = still("inheritance", "last") if first == 228 else None
    transition = Transition(previous)
    last = first - (1 if previous is not None else 0)
    for i in range(scene["seconds"] * FPS):
        t = ramp(i / FPS, keys)
        for edge in MOVES:
            if last < edge <= t:
                t = edge
                break
        if transition.image is not None and t in MOVES:
            transition.image = transition.image.copy()
        last = t
        img = camera(t)
        if transition.image is None:
            transition.image = img
        yield img if i == 0 and previous is None else transition.draw(img, t)


def chapter(scenes, i):
    scene = scenes[i]
    if scene["view"] in VIEWS:
        yield from animation(scene)
        return
    before = still(scenes[i - 1]["scene"], "last")
    after = still(scenes[i + 1]["scene"], "first")
    panel_type = Atlas if scene["view"] in ("rules", "experiments") else Bridge
    panel = panel_type(scene["view"], scene["source"], scene["seconds"], before, after)
    for frame in range(scene["seconds"] * FPS):
        yield panel(frame / FPS)


def draw(scenes, index):
    scene = scenes[index]
    name = scene["scene"]
    start = perf_counter()
    length = scene["seconds"] * FPS
    if scene["view"] == "live":
        raise ValueError(f"{name} must be rendered from the full camera data")

    def record():
        for number, frame in enumerate(chapter(scenes, index)):
            if number in (0, length - 1):
                edge = "first" if number == 0 else "last"
                pygame.image.save(frame, MEDIA / f"{name}-{edge}.png")
            yield frame

    encode(MEDIA / f"{name}.mp4", record(), FPS, SIZE)
    print(f"{name}   {length} frames    {perf_counter() - start:.1f}s", flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("names", nargs="*")
    args = parser.parse_args()
    scenes = read()
    index = {scene["scene"]: i for i, scene in enumerate(scenes)}
    if args.names:
        for name in args.names:
            draw(scenes, index[name])
        return
    for illustrations in (True, False):
        for i, scene in enumerate(scenes):
            view = scene["view"]
            if view != "live" and (view in VIEWS) == illustrations:
                draw(scenes, i)


if __name__ == "__main__":
    main()
