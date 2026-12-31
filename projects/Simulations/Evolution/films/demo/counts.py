"""Reproduce the four censuses used to illustrate a sustained majority."""

import csv
from dataclasses import replace
from functools import cache
from pathlib import Path

from evolution import constants as c
from evolution.ecology import REEFS, majority
from evolution.simulation import World

from . import ROOT

SEED = 7059
TIMES = (3450, 3500, 3550, 3600)
DATA = Path(__file__).with_suffix(".csv")


def _population(row):
    return tuple(int(row[name]) for name in c.NAMES)


@cache
def final_counts() -> tuple[tuple[int, ...], ...]:
    """Read the four recorded populations in species order without running the engine."""
    with DATA.open(encoding="utf-8", newline="") as stream:
        rows = list(csv.DictReader(stream))
    actual = [(row["reef"], int(row["seed"]), int(row["seconds"])) for row in rows]
    if actual != [("delta", SEED, second) for second in TIMES]:
        raise ValueError(f"Expected ordered delta censuses for seed {SEED}")
    return tuple(map(_population, rows))


def _replay():
    world = World(replace(REEFS["delta"], seed=SEED))
    counts = []
    for second in TIMES:
        while world.tick < second * c.HZ:
            world.step()
        counts.append(world.population())
    with (ROOT / "results/delta-hour.csv").open(encoding="utf-8", newline="") as stream:
        endpoints = [
            row
            for row in csv.DictReader(stream)
            if row["reef"] == "delta"
            and int(row["seed"]) == SEED
            and int(row["seconds"]) in (TIMES[0], TIMES[-1])
        ]
    if list(map(_population, endpoints)) != [counts[0], counts[-1]]:
        raise ValueError("Replayed endpoints disagree with the one-hour experiment")
    leader = endpoints[-1]["dominant"]
    if world.capacity_ticks or not leader or any(majority(p) != leader for p in counts):
        raise ValueError("The four censuses do not establish an uncapped majority")
    return tuple(counts)


def main():
    actual = _replay()
    if not DATA.exists():
        with DATA.open("x", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream, lineterminator="\n")
            writer.writerow(("reef", "seed", "seconds", *c.NAMES))
            for second, counts in zip(TIMES, actual, strict=True):
                writer.writerow(("delta", SEED, second, *counts))
    if actual != final_counts():
        raise ValueError(f"Saved counts disagree with the replay of delta {SEED}")
    for second, counts in zip(TIMES, actual, strict=True):
        print(
            f"Delta {SEED} at {second}s   {counts}   {majority(counts)} {max(counts)}/{sum(counts)}"
        )


if __name__ == "__main__":
    main()
