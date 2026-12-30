"""Measure changes in inherited shapes when no new variation enters the reef."""

from statistics import fmean

from . import constants as c
from .settings import Settings
from .simulation import World

TIMES = (0, 150, 300, 450)
WINDOW = 150


def condition(seed, schooling):
    return Settings(
        seed=seed,
        founders=(48, 0, 0, 0, 0),
        map_scale=1,
        variation=0.2,
        mutation=0,
        habitats=False,
        algae_rate=10,
        schooling=schooling,
    )


def sample(world):
    end = world.tick
    start = end - WINDOW * c.HZ
    members = [f for f in world.pedigree.values() if start < f.born_at <= end]
    if any(f.changes for f in members):
        raise RuntimeError("Shape selection requires zero mutation")
    return {
        "seed": world.settings.seed,
        "schooling": int(world.settings.schooling),
        "seconds": end // c.HZ,
        "cohort": len(members),
        "alive": len(world.fish),
        "capacity_ticks": world.capacity_ticks,
        **{
            name: fmean(getattr(f.genes, name) for f in members) if members else None
            for name in c.SHAPE
        },
    }


def replicate(seed):
    for schooling in (False, True):
        world = World(condition(seed, schooling))
        for seconds in TIMES:
            while world.tick < seconds * c.HZ:
                world.step()
            yield sample(world)
