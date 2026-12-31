"""Replay the 64 delta reefs and retain both camera windows at native tick rate."""

import argparse
import csv
import json
import zlib
from concurrent.futures import ProcessPoolExecutor, as_completed
from dataclasses import asdict, dataclass, replace
from functools import cache
from math import floor, pi, tau
from pathlib import Path
from tempfile import NamedTemporaryFile
from time import perf_counter
from zipfile import BadZipFile

import numpy as np
from evolution import constants as c
from evolution.ecology import CENSUS, REEFS, WINDOW, outcome
from evolution.simulation import World

from . import MEDIA, ROOT

DIRECTORY = MEDIA / "tracks"
SEEDS = range(7001, 7065)
END = 3600
TICKS = (*range(32 * c.HZ + 1), *range((END - 20) * c.HZ, END * c.HZ + 1))
INDEX = {tick: i for i, tick in enumerate(TICKS)}
COLUMNS = (
    "x",
    "y",
    "angle",
    "stroke",
    "kind",
    "uid",
    "length",
    "streamline",
    "depth",
    "fins",
    "tail",
    "reserve",
)


@cache
def references():
    rows = {seed: {} for seed in SEEDS}
    for name in ("intermediate.csv", "delta-hour.csv"):
        with (ROOT / "results" / name).open(encoding="utf-8", newline="") as stream:
            for row in csv.DictReader(stream):
                if row["reef"] != "delta":
                    continue
                seed, second = int(row["seed"]), int(row["seconds"])
                if second in rows[seed]:
                    raise ValueError(f"Duplicate delta reference at {seed}, {second}s")
                rows[seed][second] = row
    for seed, windows in rows.items():
        if set(windows) != set(range(WINDOW, END + 1, WINDOW)):
            raise ValueError(f"Incomplete delta reference for {seed}")
    return rows


def _snapshot(world):
    return np.asarray(
        [
            (
                fish.pos.real,
                fish.pos.imag,
                fish.angle,
                fish.stroke,
                fish.kind,
                fish.uid,
                fish.genes.length,
                fish.genes.streamline,
                fish.genes.depth,
                fish.genes.fins,
                fish.genes.tail,
                fish.reserve,
            )
            for fish in world.fish
        ],
        dtype=np.float32,
    ).reshape(-1, len(COLUMNS))


def _capture(seed):
    world = World(replace(REEFS["delta"], seed=seed))
    frames = [_snapshot(world)]
    for second, expected in sorted(references()[seed].items()):
        samples = [world.population()]
        births, catches = world.births.copy(), world.eaten.copy()
        for _ in range(WINDOW // CENSUS):
            for _ in range(CENSUS * c.HZ):
                world.step()
                if world.tick in INDEX:
                    frames.append(_snapshot(world))
            samples.append(world.population())
        observed = {"reef": "delta", "seed": seed} | outcome(
            world, samples, births, catches
        )
        actual = {key: str(value) for key, value in observed.items()}
        if actual != expected:
            differences = {
                k: (expected.get(k), actual.get(k))
                for k in actual.keys() | expected.keys()
                if actual.get(k) != expected.get(k)
            }
            raise ValueError(f"Delta mismatch at {seed}, {second}s: {differences}")
    return np.concatenate(frames), np.cumsum([0, *map(len, frames)], dtype=np.int32)


def _interpolate(left, right, fraction):
    """IDs stay sorted. Hold lost fish until the next tick and include newborns then."""
    result = left.copy()
    if not len(right):
        return result
    if np.array_equal(left[:, 5], right[:, 5]):
        target = right
    else:
        matches = np.searchsorted(right[:, 5], left[:, 5]).clip(max=len(right) - 1)
        target = right[matches]
        lost = target[:, 5] != left[:, 5]
        target[lost] = left[lost]
    delta = target[:, :4] - left[:, :4]
    delta[:, 2] = (delta[:, 2] + pi) % tau - pi
    result[:, :4] += fraction * delta
    result[:, 11] += fraction * (target[:, 11] - left[:, 11])
    return result


@dataclass(frozen=True)
class Track:
    frames: np.ndarray
    offsets: np.ndarray

    def _frame(self, index):
        return self.frames[self.offsets[index] : self.offsets[index + 1]]

    def pose(self, seconds: float) -> np.ndarray:
        """Return one row per living fish, in COLUMNS order, for a recorded instant."""
        instant = seconds * c.HZ
        tick = round(instant)
        if abs(instant - tick) > 1e-8:
            tick = floor(instant)
            if tick in INDEX and tick + 1 in INDEX:
                index = INDEX[tick]
                return _interpolate(
                    self._frame(index), self._frame(index + 1), instant - tick
                )
        elif tick in INDEX:
            return self._frame(INDEX[tick])
        raise ValueError("Choose a recorded time in [0, 32] or [3580, 3600] seconds")


def _metadata(seed):
    return json.dumps(
        {
            "seed": seed,
            "settings": asdict(replace(REEFS["delta"], seed=seed)),
            "columns": COLUMNS,
            "ticks": TICKS,
            "windows": references()[seed],
        },
        sort_keys=True,
    )


def _read(path, seed):
    with np.load(path, allow_pickle=False) as data:
        if data["metadata"].item() != _metadata(seed):
            raise ValueError(f"Outdated delta recording {seed}")
        frames, offsets = data["frames"], data["offsets"]
    if (
        frames.dtype != np.float32
        or frames.ndim != 2
        or frames.shape[1] != len(COLUMNS)
        or offsets.dtype != np.int32
        or offsets.shape != (len(TICKS) + 1,)
        or offsets[0] != 0
        or offsets[-1] != len(frames)
        or np.any(np.diff(offsets) <= 0)
        or np.any(np.diff(offsets) > c.MAX_POPULATION)
        or not np.isfinite(frames).all()
    ):
        raise ValueError(f"Invalid track arrays for {seed}")
    unordered = np.diff(frames[:, 5]) <= 0
    unordered[offsets[1:-1] - 1] = False
    if unordered.any():
        raise ValueError(f"Invalid swimmer order for {seed}")
    frames.flags.writeable = offsets.flags.writeable = False
    track = Track(frames, offsets)
    final = tuple(int(references()[seed][END][k]) for k in c.NAMES)
    for second, expected in ((0, REEFS["delta"].founders), (END, final)):
        counts = np.bincount(
            track.pose(second)[:, 4].astype(int), minlength=len(c.NAMES)
        )
        if tuple(counts) != expected:
            raise ValueError(f"Wrong census for {seed} at {second}s")
    return track


def load(seed: int) -> Track:
    """Load a verified recording of one delta reef."""
    return _read(DIRECTORY / f"{seed}.npz", seed)


def record(seed):
    path = DIRECTORY / f"{seed}.npz"
    if path.exists():
        try:
            load(seed)
            return "verified"
        except (BadZipFile, OSError, ValueError, KeyError, EOFError, zlib.error):
            pass
    frames, offsets = _capture(seed)
    DIRECTORY.mkdir(parents=True, exist_ok=True)
    with NamedTemporaryFile(dir=DIRECTORY, suffix=".npz", delete=False) as stream:
        temporary = Path(stream.name)
    try:
        np.savez_compressed(
            temporary, metadata=_metadata(seed), frames=frames, offsets=offsets
        )
        _read(temporary, seed)
        temporary.replace(path)
    finally:
        temporary.unlink(missing_ok=True)
    return "recorded"


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--workers", type=int, default=4)
    args = parser.parse_args()
    if args.workers < 1:
        parser.error("Choose at least one worker")
    start = perf_counter()
    with ProcessPoolExecutor(max_workers=args.workers) as pool:
        jobs = {pool.submit(record, seed): seed for seed in SEEDS}
        for i, job in enumerate(as_completed(jobs), start=1):
            print(
                f"{i}/{len(SEEDS)}  {jobs[job]} {job.result()}  {perf_counter() - start:.1f}s",
                flush=True,
            )


if __name__ == "__main__":
    main()
