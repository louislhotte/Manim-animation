from random import Random

from . import constants as c
from .settings import Settings


def bounded(value):
    return min(1.0, max(0.0, value))


def founders(kind: int, settings: Settings, rng: Random):
    """Draw initial anatomy separately from the stream used for births."""
    count = settings.founders[kind]
    base = c.ARCHETYPES[kind]
    if settings.split_lifespan:
        endpoints = [0, 1] * (count // 2)
        if count % 2:
            endpoints.append(rng.randrange(2))
        rng.shuffle(endpoints)
    for i in range(count):
        genes = base
        if settings.variation:
            genes = genes._replace(
                **{
                    name: bounded(rng.gauss(getattr(base, name), settings.variation))
                    for name in c.SHAPE
                }
            )
        if settings.split_lifespan:
            genes = genes._replace(longevity=endpoints[i])
        yield genes


def inherit(a: c.Traits, b: c.Traits, probability: float, rng: Random):
    """Sample each trait from either parent, then apply bounded mutations."""
    values = []
    changes = []
    for name, left, right in zip(c.Traits._fields, a, b, strict=True):
        original = rng.choice((left, right))
        value = original
        if rng.random() < probability:
            sigma = c.SHAPE_SIGMA if name in c.SHAPE else c.MUTATION_SIGMA
            variation = rng.gauss(0, sigma)
            if name == "length":
                value = max(c.MIN_LENGTH, min(c.MAX_LENGTH, original * (1 + variation)))
            else:
                value = bounded(original + variation)
            if value != original:
                changes.append(name)
        values.append(value)
    return c.Traits(*values), tuple(changes)
