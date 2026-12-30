"""Controlled transmission and resource experiments."""

from dataclasses import replace

from . import constants as c
from .settings import lifespan_trial
from .simulation import World

DURATION = 450
COHORT_WINDOW = 150
RATES = (6, 14)
ARMS = ("uncapped", "capped", "supplemented", "neutral", "short_only", "long_only")
LOW_LIMITS = {"two": 2, "three": 3}


def condition(seed, rate, arm):
    base = replace(lifespan_trial(seed), algae_rate=rate)
    if arm in LOW_LIMITS:
        return replace(base, brood_limit=LOW_LIMITS[arm])
    if arm == "uncapped":
        return replace(base, brood_limit=0)
    if arm == "capped":
        return base
    if arm == "supplemented":
        return replace(base, subsidy=True)
    age = {
        "neutral": 110,
        "short_only": base.lifespan_min,
        "long_only": base.lifespan_max,
    }[arm]
    return replace(base, lifespan_min=age, lifespan_max=age)


def cohort(world, end, window):
    """Count inherited endpoint labels in (end - window, end], including young that died."""
    start = end - window
    born = [
        f for f in world.pedigree.values() if f.parents and start < f.born_at <= end
    ]
    return len(born), sum(f.genes.longevity == 1 for f in born)


def measurements(world):
    lives = list(world.pedigree.values())
    cutoff = world.tick - COHORT_WINDOW * c.HZ
    closed = [f for f in lives if f.parents and f.born_at <= cutoff]
    late_n, late_b = cohort(world, world.tick, COHORT_WINDOW * c.HZ)
    if any(f.died_at is None for f in closed):
        raise RuntimeError("The completed cohort contains a living individual")
    if sum(f.broods for f in lives) != 2 * sum(world.births):
        raise RuntimeError("Parental contributions do not match births")
    if (
        world.settings.brood_limit
        and max(f.broods for f in lives) > world.settings.brood_limit
    ):
        raise RuntimeError("Breeding limit exceeded")
    if any(f.changes or f.genes.longevity not in (0, 1) for f in lives):
        raise RuntimeError(
            "This test requires two inherited endpoints and zero mutation"
        )
    result = {
        "alive": len(world.fish),
        "alive_b": sum(f.genes.longevity == 1 for f in world.fish),
        "births": sum(world.births),
        "late_births": late_n,
        "late_b": late_b,
        "aged": sum(world.aged),
        "starved": sum(world.starved),
        "bites": sum(f.bites for f in lives),
        "retired_bites": sum(f.retired_bites for f in lives),
        "external_bites": sum(f.subsidized_bites for f in lives),
        "capacity_ticks": world.capacity_ticks,
    }
    for gene, label in enumerate(("a", "b")):
        completed = [f for f in closed if f.genes.longevity == gene]
        result[f"closed_{label}"] = len(completed)
        result[f"offspring_{label}"] = sum(f.broods for f in completed)
        result[f"reached_limit_{label}"] = sum(f.retired for f in completed)
        result[f"retired_bites_{label}"] = sum(
            f.retired_bites for f in lives if f.genes.longevity == gene
        )
    return result


def replicate(seed, arms=ARMS):
    for rate in RATES:
        for arm in arms:
            world = World(condition(seed, rate, arm))
            peak = len(world.fish)
            for _ in range(DURATION * c.HZ):
                world.step()
                peak = max(peak, len(world.fish))
            yield {
                "seed": seed,
                "algae": rate,
                "arm": arm,
                "peak": peak,
                **measurements(world),
            }


def low_limits(seed):
    yield from replicate(seed, LOW_LIMITS)
