"""Render editable native shots in separate processes."""

import argparse
from pathlib import Path
from time import perf_counter

from evolution.record import encode
from films.demo import FPS, SIZE

from .coves import Coves
from .delta import Delta
from .ending import Ending
from .family import Family
from .feeding import Feeding
from .majority import Majority
from .opening import Opening
from .tails import Tails
from .transitions import MOVES, Transition

MEDIA = Path(__file__).resolve().parents[2] / "output/recut"
VIEWS = {
    0: (16, Opening),
    16: (68, Feeding),
    68: (100, Family),
    100: (128, Delta),
    128: (152, Majority),
    152: (196, Coves),
    196: (228, Tails),
    228: (240, Ending),
}


def frames(start):
    end, cls = VIEWS[start]
    camera = cls()
    previous = None
    if start in MOVES:
        previous_class = next(make for stop, make in VIEWS.values() if stop == start)
        prior = previous_class()
        previous = prior(start - 1 / FPS).copy()
    transition = Transition(previous)
    for number in range(start * FPS, end * FPS):
        t = number / FPS
        yield transition.draw(camera(t), t)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("starts", nargs="*", type=int)
    args = parser.parse_args()
    for start in args.starts or VIEWS:
        when = perf_counter()
        encode(MEDIA / f"{start:03d}.mp4", frames(start), FPS, SIZE)
        print(
            f"{start}s–{VIEWS[start][0]}s ready in {perf_counter() - when:.2f}s",
            flush=True,
        )


if __name__ == "__main__":
    main()
