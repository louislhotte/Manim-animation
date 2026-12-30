from dataclasses import replace
from random import Random

import pytest
from evolution import constants as c
from evolution.genetics import inherit
from evolution.physics import Body, top_speed
from evolution.settings import Settings, lifespan_trial
from evolution.simulation import World


def test_mixed_founders_differ_only_in_lifespan_and_start_at_the_same_ages():
    treatment = lifespan_trial()
    sample = World(treatment)
    reference = World(replace(treatment, lifespan_min=110, lifespan_max=110))
    assert sorted(f.lifespan for f in sample.fish) == [75] * 24 + [150] * 24
    assert {f.genes._replace(longevity=0) for f in sample.fish} == {
        c.ARCHETYPES[0]._replace(longevity=0)
    }
    assert sample.algae == reference.algae
    for f, control in zip(sample.fish, reference.fish, strict=True):
        assert (f.age, f.pos, f.energy, f.genes) == (
            control.age,
            control.pos,
            control.energy,
            control.genes,
        )
        assert f.metabolism(True) == control.metabolism(True)
        assert f.ready_at == control.ready_at


def test_equal_lifespan_marker_labels_have_no_effect_on_ecology():
    settings = replace(lifespan_trial(), lifespan_min=110, lifespan_max=110)
    a, b = World(settings), World(settings)
    for fish in b.fish:
        fish.genes = fish.genes._replace(longevity=1 - fish.genes.longevity)
    for _ in range(120 * c.HZ):
        a.step()
        b.step()
    assert a.births == b.births and a.births[0] > 0
    assert a.algae == b.algae
    for f, g in zip(a.pedigree.values(), b.pedigree.values(), strict=True):
        assert (f.uid, f.pos, f.broods, f.died_at) == (
            g.uid,
            g.pos,
            g.broods,
            g.died_at,
        )
        assert f.genes.longevity + g.genes.longevity == 1


@pytest.mark.parametrize("subsidy", [False, True])
def test_both_parents_spend_breedings_and_keep_eating(subsidy):
    world = World(replace(lifespan_trial(), brood_limit=2, subsidy=subsidy))
    a, b = world.fish[:2]
    for _ in range(2):
        for f in (a, b):
            f.energy = f.capacity
            f.pos = 200 + 200j
            f.age = max(f.ready_at, f.age) + 1
        child = world.pair(a, b)
        assert child and child.broods == 0 and not child.retired
        assert child.lifespan in (a.lifespan, b.lifespan)
    assert a.broods == b.broods == 2
    for f in (a, b):
        f.energy = f.capacity
        f.age = f.ready_at + 1
        assert f.retired and not f.fertile
    assert world.pair(a, b) is None
    a.energy = 5
    world.algae[a.pos] = 0
    world.eat(a, [], [a.pos])
    assert (a.pos in world.algae) == subsidy
    assert a.bites == a.retired_bites == 1
    assert a.subsidized_bites == int(subsidy)
    assert a.energy == 5 + c.ENERGY_PER_BITE


def test_unlimited_broods_and_exact_age_exit():
    w = World(replace(lifespan_trial(), brood_limit=0))
    fish = w.fish[0]
    fish.broods = 24
    fish.energy = fish.capacity
    fish.age = fish.lifespan - 0.2
    assert fish.fertile
    w.step()
    assert fish in w.fish
    w.step()
    assert fish not in w.fish
    assert w.pedigree[fish.uid].died_at == 2 and fish.cause == "aged"


def test_heritable_anatomy_affects_cost_thrust_turning_and_storage():
    base = c.ARCHETYPES[0]
    genes = base._replace(fins=1, depth=1, tail=1)
    rng = Random(72)
    assert top_speed(base._replace(tail=1)) > top_speed(base._replace(tail=0))
    assert top_speed(base._replace(depth=1)) < top_speed(base._replace(depth=0))
    a, b = Body(base, 0j), Body(genes, 0j)
    a.swim(1j, 1)
    b.swim(1j, 1)
    assert b.angle > a.angle
    w = World()
    thin = w.create(0, base, 0j)
    broad = w.create(0, genes, 0j)
    thin.speed = broad.speed = 65
    assert broad.capacity > thin.capacity
    assert broad.metabolism(True) > thin.metabolism(True)
    changed = [inherit(base, base, 1, rng)[0] for _ in range(12)]
    for field in (*c.SHAPE, "longevity"):
        assert any(
            abs(getattr(g, field) - getattr(base, field)) > 0.07 for g in changed
        )


def test_no_mutation_still_allows_recombination_of_founder_anatomy():
    w = World(Settings(mutation=0))
    traits = {(f.kind, field): set() for f in w.fish for field in c.SHAPE}
    for f in w.fish:
        for field in c.SHAPE:
            traits[f.kind, field].add(getattr(f.genes, field))
    assert all(len(values) > 1 for values in traits.values())
    for _ in range(250):
        w.step()
    assert sum(w.births) > 0
    for f in w.fish:
        assert not f.changes
        for field in c.SHAPE:
            assert getattr(f.genes, field) in traits[f.kind, field]
