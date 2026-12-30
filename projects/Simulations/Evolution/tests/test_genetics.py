from random import Random

from evolution import constants as c
from evolution.genetics import inherit
from evolution.simulation import Settings, World


def test_reproduction_is_local_and_requires_two_well_fed_adults_of_one_species():
    world = World(Settings(founders=(2, 1, 0, 0, 0)))
    a, b, predator = world.fish
    for f in world.fish:
        f.pos = 100 + 100j
        f.age = 40
        f.energy = f.capacity
    assert world.pair(a, a) is None
    assert world.pair(a, predator) is None
    b.pos += 130
    assert world.pair(a, b) is None
    b.pos = a.pos
    b.age = 1
    assert world.pair(a, b) is None
    b.age = 40
    a.energy = 1
    assert world.pair(a, b) is None
    a.energy = a.capacity
    before = a.energy + b.energy
    child = world.pair(a, b)
    assert child.parents == (a.uid, b.uid) and child.generation == 1
    assert child.energy + a.energy + b.energy < before
    assert not child.fertile
    a.energy, b.energy = a.capacity, b.capacity
    assert world.pair(a, b) is None


def test_recombination_without_mutation_and_bounded_mutation():
    a, b = c.ARCHETYPES[:2]
    rng = Random(32)
    child, changes = inherit(a, b, 0, rng)
    assert not changes
    assert all(v in (a[i], b[i]) for i, v in enumerate(child))
    for _ in range(300):
        child, changes = inherit(child, child, 1, rng)
        assert changes
        assert c.MIN_LENGTH <= child.length <= c.MAX_LENGTH
        assert all(0 <= v <= 1 for v in child[1:])


def test_species_accounting_and_inheritance():
    w = World(Settings(mutation=0, variation=0))
    for _ in range(400):
        w.step()
    assert sum(w.births) > 0
    assert all(f.genes == c.ARCHETYPES[f.kind] for f in w.fish)
    assert len({f.uid for f in w.fish}) == len(w.fish)
    for i, n in enumerate(w.population()):
        assert (
            n
            == w.settings.founders[i]
            + w.births[i]
            - w.eaten[i]
            - w.starved[i]
            - w.aged[i]
        )
