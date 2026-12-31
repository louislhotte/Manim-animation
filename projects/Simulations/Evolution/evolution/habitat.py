"""Reef area and access to resources, with an equal food input."""

from . import constants as c
from .settings import Settings
from .simulation import World

TIMES = (60, 180, 300, 600, 900)
FOLLOW_UP = 1800


def condition(seed, scale, varied):
    return Settings(
        seed=seed, map_scale=scale, habitats=varied, algae_rate=32, digestion=13
    )


def sample(world, peak):
    counts = world.population()
    total = sum(counts)
    expected = [
        n + b - e - s - a
        for n, b, e, s, a in zip(
            world.settings.founders,
            world.births,
            world.eaten,
            world.starved,
            world.aged,
            strict=True,
        )
    ]
    if tuple(expected) != counts:
        raise RuntimeError("Population accounting mismatch")
    return {
        "seed": world.settings.seed,
        "scale": world.settings.map_scale,
        "habitats": int(world.settings.habitats),
        "seconds": world.tick // c.HZ,
        "alive": total,
        "species": sum(n > 0 for n in counts),
        "with_pair": sum(n >= 2 for n in counts),
        "largest_share": max(counts) / total if total else None,
        "effective_species": total**2 / sum(n * n for n in counts) if total else 0,
        "peak": peak,
        "capacity_ticks": world.capacity_ticks,
        "max_generation": max((f.generation for f in world.fish), default=0),
        **dict(zip(c.NAMES, counts, strict=True)),
    }


def time_series(settings, times=TIMES):
    world = World(settings)
    peak = len(world.fish)
    for seconds in times:
        while world.tick < seconds * c.HZ:
            world.step()
            peak = max(peak, len(world.fish))
        yield sample(world, peak)


def replicate(seed):
    for scale in (1, 2):
        for varied in (False, True):
            yield from time_series(condition(seed, scale, varied))


def richer_reef(seed):
    for digestion in (13, 9):
        settings = Settings(
            seed=seed, map_scale=2, habitats=True, algae_rate=48, digestion=digestion
        )
        times = (*TIMES, FOLLOW_UP) if digestion == 13 else TIMES
        for snapshot in time_series(settings, times):
            yield {**snapshot, "food": settings.algae_rate, "digestion": digestion}
