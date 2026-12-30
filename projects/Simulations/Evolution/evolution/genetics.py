from random import Random

from . import constants as c


def inherit(a: c.Traits, b: c.Traits, probability: float, rng: Random):
    """Sample each trait from either parent, then apply bounded mutations."""
    values = []
    changes = []
    for name, left, right in zip(c.Traits._fields, a, b, strict=True):
        original = rng.choice((left, right))
        value = original
        if rng.random() < probability:
            variation = rng.gauss(0, c.MUTATION_SIGMA)
            if name == "length":
                value = max(c.MIN_LENGTH, min(c.MAX_LENGTH, original * (1 + variation)))
            else:
                value = max(0, min(1, original + variation))
            if value != original:
                changes.append(name)
        values.append(value)
    return c.Traits(*values), tuple(changes)
