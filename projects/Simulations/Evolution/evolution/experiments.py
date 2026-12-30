import csv
import json
from dataclasses import asdict
from pathlib import Path
from statistics import fmean

from . import constants as c
from .settings import Settings
from .simulation import World

FORMAT_VERSION = 2
COLUMNS = (
    "seconds",
    "species",
    "population",
    "births",
    "eaten",
    "starved",
    "aged",
    "max_generation",
    *(f"mean_{field}" for field in c.Traits._fields),
    "mean_lifespan_seconds",
    "retired",
)
LINEAGE_COLUMNS = (
    "uid",
    "species",
    "generation",
    "parent_a",
    "parent_b",
    "born_tick",
    "died_tick",
    "cause",
    "age_seconds",
    "lifespan_seconds",
    "broods",
    "bites",
    "retired_bites",
    "subsidized_bites",
    *c.Traits._fields,
    "mutations",
)


def observations(world: World):
    groups = [[] for _ in c.NAMES]
    for fish in world.fish:
        groups[fish.kind].append(fish)
    for kind, members in enumerate(groups):
        yield (
            world.tick // c.HZ,
            c.NAMES[kind],
            len(members),
            world.births[kind],
            world.eaten[kind],
            world.starved[kind],
            world.aged[kind],
            max((fish.generation for fish in members), default=None),
            *(
                round(fmean(fish.genes[i] for fish in members), 6) if members else None
                for i in range(len(c.Traits._fields))
            ),
            round(fmean(fish.lifespan for fish in members), 6) if members else None,
            sum(fish.retired for fish in members),
        )


def _duration(seconds: int) -> int:
    if type(seconds) is not int or seconds < 0:
        raise ValueError("Duration must be a nonnegative integer in seconds")
    return seconds


def run_experiment(
    settings: Settings, seconds: int, output: Path, interval: int = 5
) -> dict[str, int]:
    """Sample founders, regular intervals and the exact final tick."""
    end = _duration(seconds) * c.HZ
    if type(interval) is not int or interval < 1:
        raise ValueError("Sample interval must be a positive integer in seconds")
    world = World(settings)

    def samples():
        while True:
            yield from observations(world)
            if world.tick == end:
                return
            for _ in range(min(interval * c.HZ, end - world.tick)):
                world.step()

    save_series(output, settings, seconds, interval, samples())
    _save_lineage(output, world)
    return dict(zip(c.NAMES, world.population(), strict=True))


def _save_lineage(output: Path, world: World):
    """Founders enter at tick zero with a nonzero initial age."""
    with (output / "lineage.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(LINEAGE_COLUMNS)
        for fish in world.pedigree.values():
            writer.writerow(
                (
                    fish.uid,
                    c.NAMES[fish.kind],
                    fish.generation,
                    *(fish.parents or (None, None)),
                    fish.born_at,
                    fish.died_at,
                    fish.cause,
                    round(fish.age, 6),
                    fish.lifespan,
                    fish.broods,
                    fish.bites,
                    fish.retired_bites,
                    fish.subsidized_bites,
                    *fish.genes,
                    ",".join(fish.changes),
                )
            )


def save_series(output, settings, seconds, interval, rows):
    output.mkdir(parents=True, exist_ok=True)
    metadata = {
        "format_version": FORMAT_VERSION,
        "ticks_per_second": c.HZ,
        "settings": asdict(settings),
        "seconds": seconds,
        "interval": interval,
    }
    (output / "settings.json").write_text(
        json.dumps(metadata, indent=2, allow_nan=False) + "\n", encoding="utf-8"
    )
    with (output / "population.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(COLUMNS)
        writer.writerows(rows)


def load_experiment(path: Path) -> tuple[Settings, int, int]:
    """Read the inputs for a deterministic replay."""
    source = path / "settings.json" if path.is_dir() else path
    metadata = json.loads(source.read_text(encoding="utf-8"))
    if not isinstance(metadata, dict):
        raise ValueError("Invalid experiment file")
    if metadata.get("format_version") == 1:
        raise ValueError(
            "Version 1 runs used different genetics and feeding rules. "
            "Replay with Manim-animation revision fd0cba2 or start a fresh run."
        )
    if (
        metadata.get("format_version") != FORMAT_VERSION
        or metadata.get("ticks_per_second") != c.HZ
    ):
        raise ValueError("Incompatible experiment format or simulation tick rate")
    values = metadata["settings"]
    values["founders"] = tuple(values["founders"])
    interval = metadata["interval"]
    if type(interval) is not int or interval < 1:
        raise ValueError("Invalid sample interval")
    return Settings(**values), _duration(metadata["seconds"]), interval
