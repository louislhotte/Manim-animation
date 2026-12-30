"""Measure persistence and dominance on matched reefs using the live simulation."""

import argparse
import csv
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from dataclasses import replace
from pathlib import Path

from . import constants as c
from .settings import Settings
from .simulation import World

WINDOW = 150
CENSUS = 50
INLET = Settings(map_scale=1, algae_rate=26, digestion=10)
COVE = Settings(
    founders=(0, 12, 0, 0, 140),
    algae_rate=36,
    map_scale=1,
    habitats=False,
    digestion=14.7,
    variation=0.04,
    mutation=0.02,
)
NURSERY = replace(COVE, founders=(0, 12, 0, 0, 120), algae_rate=32)
NARROW = replace(NURSERY, lifespan_min=115, lifespan_max=163)
LAGOON = replace(NARROW, mutation=0.005, variation=0.02, digestion=14.9)
REEFS = {
    "baseline": Settings(),
    "shared": replace(INLET, habitats=False),
    "inlet": INLET,
    "shallows": replace(INLET, digestion=13),
    "delta": replace(INLET, digestion=12),
    "sound": replace(INLET, digestion=12, algae_rate=22),
    "harbour": replace(INLET, digestion=13, algae_rate=32),
    "shelf": replace(INLET, map_scale=2),
    "offshore": replace(INLET, map_scale=3),
    "estuary": replace(INLET, algae_rate=38),
    "fast": replace(COVE, digestion=13),
    "cove": COVE,
    "inherited": replace(COVE, mutation=0),
    "mutating": replace(COVE, mutation=c.MUTATION_RATE),
    "slow": replace(COVE, digestion=16),
    "variable": replace(COVE, variation=c.FOUNDER_VARIATION, mutation=c.MUTATION_RATE),
    "sparse": replace(COVE, algae_rate=24),
    "nursery": NURSERY,
    "narrow": NARROW,
    "gradual": replace(NARROW, mutation=0.005),
    "lagoon": LAGOON,
    "lean": replace(LAGOON, algae_rate=26),
    "rich": replace(LAGOON, algae_rate=38),
    "bank": Settings(
        founders=(0, 12, 16, 0, 140),
        algae_rate=46,
        map_scale=1,
        variation=0.12,
        mutation=0.08,
        brood_limit=4,
    ),
}


def majority(counts):
    total = sum(counts)
    return next(
        (
            name
            for name, count in zip(c.NAMES, counts, strict=True)
            if 2 * count > total
        ),
        "",
    )


def outcome(world, samples, initial_births, initial_catches):
    """Report one window. Test reproduction in the same prey species that was eaten."""
    births = [a - b for a, b in zip(world.births, initial_births, strict=True)]
    catches = [a - b for a, b in zip(world.eaten, initial_catches, strict=True)]
    floor = list(map(min, zip(*samples, strict=True)))
    hunters = [fish for fish in world.fish if fish.kind == c.HUNTER]
    edible = Counter(
        fish.kind for fish in world.fish if any(h.can_eat(fish) for h in hunters)
    )
    prey = [
        name
        for i, name in enumerate(c.NAMES)
        if edible[i] >= 2 and floor[i] >= 2 and births[i] and catches[i]
    ]
    dominant = {majority(pop) for pop in samples}
    limited = world.capacity_ticks > 0
    return {
        "seconds": world.tick // c.HZ,
        **dict(zip(c.NAMES, samples[-1], strict=True)),
        "cap_ticks": world.capacity_ticks,
        "hunter_floor": floor[c.HUNTER],
        "hunter_births": births[c.HUNTER],
        "hunter_generation": max((h.generation for h in hunters), default=0),
        "kills": sum(catches),
        "breeding_prey": "+".join(prey),
        "coexist": int(
            not limited and floor[c.HUNTER] >= 2 and births[c.HUNTER] and bool(prey)
        ),
        "dominant": dominant.pop() if len(dominant) == 1 and not limited else "",
    }


def trial(job):
    name, seed, seconds = job
    if seconds <= 0 or seconds % WINDOW:
        raise ValueError(f"Use a positive multiple of {WINDOW} seconds")
    world = World(replace(REEFS[name], seed=seed))
    rows = []
    for _ in range(seconds // WINDOW):
        samples = [world.population()]
        births, catches = world.births.copy(), world.eaten.copy()
        for _ in range(WINDOW // CENSUS):
            for _ in range(CENSUS * c.HZ):
                world.step()
            samples.append(world.population())
        rows.append(
            {"reef": name, "seed": seed} | outcome(world, samples, births, catches)
        )
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--reefs",
        nargs="+",
        choices=REEFS,
        default=["baseline", "shared", "inlet", "shelf", "offshore", "estuary"],
    )
    parser.add_argument("--first", type=int, default=7001)
    parser.add_argument("--seeds", type=int, default=32)
    parser.add_argument("--workers", type=int, default=2)
    parser.add_argument("--seconds", type=int, default=900)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.seconds <= 0 or args.seconds % WINDOW:
        parser.error(f"Use a positive multiple of {WINDOW} seconds")
    if min(args.seeds, args.workers) < 1 or len(args.reefs) != len(set(args.reefs)):
        parser.error("Choose distinct reefs and positive worker and seed counts")
    jobs = [
        (name, seed, args.seconds)
        for seed in range(args.first, args.first + args.seeds)
        for name in args.reefs
    ]
    args.out.parent.mkdir(parents=True, exist_ok=True)
    totals = {name: Counter() for name in args.reefs}
    with (
        args.out.open("x", encoding="utf-8", newline="") as stream,
        ProcessPoolExecutor(args.workers) as pool,
    ):
        for i, rows in enumerate(pool.map(trial, jobs), 1):
            if i == 1:
                writer = csv.DictWriter(
                    stream, lineterminator="\n", fieldnames=list(rows[0])
                )
                writer.writeheader()
            writer.writerows(rows)
            stream.flush()
            last = rows[-1]
            counts = totals[last["reef"]]
            counts["coexist"] += last["coexist"]
            counts[last["dominant"] or "no majority"] += 1
            if i % len(args.reefs) == 0:
                print(f"{i}/{len(jobs)} reefs", flush=True)

    for name, counts in totals.items():
        surviving = counts.pop("coexist")
        leaders = ", ".join(f"{key} {n}" for key, n in counts.most_common())
        print(f"{name}   coexistence {surviving}/{args.seeds}   {leaders}")


if __name__ == "__main__":
    main()
