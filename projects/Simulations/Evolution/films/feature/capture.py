"""Record the live engine at the film's 25× clock and verify every survey."""

import argparse
import csv
import json
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, dataclass, replace
from functools import cache
from math import nan
from pathlib import Path
from statistics import fmean
from tempfile import NamedTemporaryFile
from time import perf_counter
from zipfile import BadZipFile

import numpy as np
from evolution import constants as c
from evolution import selection
from evolution.ecology import CENSUS, REEFS, WINDOW, outcome
from evolution.simulation import World

ROOT = Path(__file__).resolve().parents[2]
DIRECTORY = ROOT / "output/feature/data"
FPS = 60
SPEED = 25
SEEDS = {
    "delta": range(7001, 7065),
    **{name: range(7101, 7125) for name in ("fast", "slow", "cove")},
    **{name: range(3001, 3065) for name in ("on", "off")},
}
END = {"delta": 3600, "fast": 1800, "slow": 1800, "cove": 1800, "on": 450, "off": 450}


def settings(name, seed):
    if name not in SEEDS or seed not in SEEDS[name]:
        raise ValueError(f"Unknown experiment {name} {seed}")
    if name in ("on", "off"):
        return selection.condition(seed, name == "on")
    return replace(REEFS[name], seed=seed)


def frame_at(seconds):
    return seconds * FPS // SPEED


@cache
def ticks(name):
    return tuple(round(i * SPEED * c.HZ / FPS) for i in range(frame_at(END[name]) + 1))


@cache
def references():
    data = {(name, seed): {} for name, seeds in SEEDS.items() for seed in seeds}
    for path in ("intermediate", "delta-hour", "coexistence", "selection"):
        with (ROOT / "results" / f"{path}.csv").open(
            newline="", encoding="utf-8"
        ) as file:
            for row in csv.DictReader(file):
                if path == "selection":
                    name = "on" if int(row["schooling"]) else "off"
                else:
                    name = row["reef"]
                    if name not in SEEDS:
                        continue
                key = name, int(row["seed"])
                second = int(row["seconds"])
                if second in data[key]:
                    raise ValueError(f"Duplicate measurement for {key} at {second}s")
                data[key][second] = row
    for (name, seed), rows in data.items():
        first = 0 if name in ("on", "off") else WINDOW
        if set(rows) != set(range(first, END[name] + 1, WINDOW)):
            raise ValueError(f"Incomplete measurements for {name} {seed}")
    return data


def metadata(name, seed):
    return json.dumps(
        {
            "version": 1,
            "clock": [FPS, SPEED, c.HZ],
            "name": name,
            "settings": asdict(settings(name, seed)),
            "reference": references()[name, seed],
        },
        sort_keys=True,
    )


@dataclass(frozen=True)
class Track:
    frames: np.ndarray
    offsets: np.ndarray
    counts: np.ndarray
    births: np.ndarray
    tail: np.ndarray

    def pose(self, frame_index: int) -> np.ndarray:
        """Return living swimmers in UID order as x, y, angle, kind."""
        if frame_index < 0:
            frame_index += len(self.counts)
        if not 0 <= frame_index < len(self.counts):
            raise IndexError(frame_index)
        return self.frames[self.offsets[frame_index] : self.offsets[frame_index + 1]]


def capture(name, seed):
    world = World(settings(name, seed))
    times = ticks(name)
    frames = []
    counts = np.empty((len(times), len(c.NAMES)), dtype=np.int32)
    births = np.empty_like(counts)
    tail = np.empty(len(times))

    def snapshot():
        index = len(frames)
        if world.tick != times[index]:
            raise ValueError(f"Missing frame {index} at tick {world.tick}")
        members = world.fish
        last = 0
        for fish in members:
            if fish.uid <= last:
                raise ValueError("Swimmers out of creation order")
            last = fish.uid
        frames.append(
            np.asarray(
                [(f.pos.real, f.pos.imag, f.angle, f.kind) for f in members],
                dtype=np.float32,
            ).reshape(-1, 4)
        )
        counts[index] = world.population()
        births[index] = world.births
        tail[index] = fmean(f.genes.tail for f in members) if members else nan

    snapshot()
    for second, row in sorted(references()[name, seed].items()):
        samples = [world.population()]
        start_births, catches = world.births.copy(), world.eaten.copy()
        while world.tick < second * c.HZ:
            world.step()
            if world.tick == times[len(frames)]:
                snapshot()
            if world.tick % (CENSUS * c.HZ) == 0:
                samples.append(world.population())
        if name in ("on", "off"):
            observed = selection.sample(world)
        else:
            observed = {"reef": name, "seed": seed} | outcome(
                world, samples, start_births, catches
            )
        actual = {k: str(v) for k, v in observed.items()}
        if actual != row:
            diff = {
                k: (row.get(k), actual.get(k))
                for k in row.keys() | actual.keys()
                if actual.get(k) != row.get(k)
            }
            raise ValueError(f"Mismatch for {name} {seed} at {second}s: {diff}")
    return {
        "metadata": metadata(name, seed),
        "frames": np.concatenate(frames),
        "counts": counts,
        "births": births,
        "tail": tail,
    }


def read(path, name, seed):
    with np.load(path, allow_pickle=False) as data:
        if data["metadata"].item() != metadata(name, seed):
            raise ValueError(f"Stale recording {name} {seed}")
        frames, counts, births, tail = (
            data[key] for key in ("frames", "counts", "births", "tail")
        )
    length = len(ticks(name))
    if (
        counts.shape != (length, len(c.NAMES))
        or births.shape != counts.shape
        or counts.dtype != np.int32
        or births.dtype != np.int32
        or tail.shape != (length,)
        or tail.dtype != np.float64
        or frames.dtype != np.float32
        or frames.shape != (int(counts.sum()), 4)
        or np.any(counts < 0)
        or np.any(births[0])
        or np.any(np.diff(births, axis=0) < 0)
        or not np.isfinite(frames).all()
        or tuple(counts[0]) != settings(name, seed).founders
    ):
        raise ValueError(f"Invalid track arrays {name} {seed}")
    population = counts.sum(axis=1)
    if (
        np.any(population > c.MAX_POPULATION)
        or np.any(np.isnan(tail) != (population == 0))
        or np.any((tail < 0) | (tail > 1))
    ):
        raise ValueError(f"Invalid population or tail {name} {seed}")
    offsets = np.cumsum(np.r_[0, population], dtype=np.int32)
    for second, row in references()[name, seed].items():
        values = counts[frame_at(second)]
        if name in ("on", "off"):
            expected = (int(row["alive"]), 0, 0, 0, 0)
        else:
            expected = tuple(int(row[k]) for k in c.NAMES)
        if tuple(values) != expected:
            raise ValueError(f"Wrong population for {name} {seed} at {second}s")
    return Track(frames, offsets, counts, births, tail)


def load(name: str, seed: int) -> Track:
    settings(name, seed)
    return read(DIRECTORY / f"{name}-{seed}.npz", name, seed)


def record(name, seed):
    path = DIRECTORY / f"{name}-{seed}.npz"
    if path.exists():
        try:
            load(name, seed)
            return "verified"
        except (BadZipFile, OSError, ValueError, KeyError, EOFError):
            pass
    arrays = capture(name, seed)
    with NamedTemporaryFile(dir=DIRECTORY, suffix=".npz", delete=False) as file:
        temporary = Path(file.name)
    try:
        np.savez(temporary, **arrays)
        read(temporary, name, seed)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return "recorded"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=8)
    parser.add_argument("--names", nargs="+", choices=SEEDS, default=list(SEEDS))
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("Choose at least one worker")
    references()
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    start = perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = {
            pool.submit(record, name, seed): (name, seed)
            for name in dict.fromkeys(args.names)
            for seed in SEEDS[name]
        }
        for index, job in enumerate(as_completed(jobs), start=1):
            name, seed = jobs[job]
            print(
                f"{index}/{len(jobs)} {name} {seed} {job.result()} in {perf_counter() - start:.1f}s",
                flush=True,
            )


if __name__ == "__main__":
    main()
