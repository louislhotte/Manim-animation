from dataclasses import replace

from evolution import constants as c
from evolution.settings import Settings
from evolution.simulation import World


def test_greater_extent_does_not_change_physics_or_resource_rate():
    small = Settings(map_scale=1, algae_rate=9, founders=(0,) * 5)
    for factor in (1, 2, 3):
        w = World(replace(small, map_scale=factor))
        assert w.width == c.WIDTH * factor and w.height == c.HEIGHT * factor
        fish = w.create(0, c.ARCHETYPES[0], complex(w.width - 1, w.height + 2))
        fish.contain(w.width, w.height)
        assert 0 < fish.pos.real < w.width and 0 < fish.pos.imag < w.height
        if factor > 1:
            assert fish.pos.real > c.WIDTH and fish.pos.imag > c.HEIGHT
        initial = w.food_count
        for _ in range(10 * c.HZ):
            w.step()
        assert w.food_count == initial + 90


def test_food_without_a_consumer_cannot_crowd_out_the_other_diet():
    w = World(Settings(founders=(0,) * 5, habitats=True, algae_rate=20))
    for _ in range((c.FOOD_LIFETIME + 4) * c.HZ):
        w.step()
    assert w.food_count == c.FOOD_LIFETIME * 20
    assert all(tick > 0 for tick in w.algae.values())
    assert all(tick > 0 for tick in w.plankton.values())
    assert w.algae and w.plankton
    grazer = w.create(0, c.ARCHETYPES[0], next(iter(w.plankton)))
    giant = w.create(2, c.ARCHETYPES[2], grazer.pos)
    w.eat(grazer, [], [grazer.pos])
    assert grazer.bites == 0
    w.eat(giant, [], [giant.pos])
    assert giant.bites == 1


def test_mixed_and_uniform_reefs_get_identical_food_locations_and_founders():
    a, b = World(), World(Settings(habitats=False))
    assert a.fish == b.fish
    assert (a.algae | a.plankton) == b.algae and not b.plankton
    for _ in range(100):
        a.grow()
        b.grow()
    assert (a.algae | a.plankton) == b.algae


def test_shallow_food_selects_by_anatomy_within_a_species():
    w = World()
    pos = 12 + 220j
    shallow = w.create(0, c.ARCHETYPES[0]._replace(depth=0), pos)
    broad = w.create(0, c.ARCHETYPES[0]._replace(depth=1), pos)
    assert w.can_reach(shallow, pos)
    assert not w.can_reach(broad, pos)
    assert w.can_reach(broad, pos + 1000)
    w.algae[pos] = w.tick
    w.eat(broad, [], [pos])
    assert broad.bites == 0
    w.eat(shallow, [], [pos])
    assert shallow.bites == 1


def test_hunters_sense_moving_prey_beyond_grazer_perception():
    w = World(Settings(founders=(1, 1, 0, 0, 0)))
    prey, hunter = w.fish
    prey.pos = 950 + 250j
    hunter.pos = prey.pos - 210
    hunter.energy = 20
    w.step()
    assert hunter.action == "Hunting"
    assert prey.action != "Escaping"


def test_plankton_access_is_independent_of_fitting_under_kelp():
    w = World(Settings(founders=(0,) * 5))
    pos = 80 + 120j
    fish = w.create(c.FILTER, c.ARCHETYPES[c.FILTER]._replace(length=52), pos)
    assert w.can_reach(fish, pos)
    assert not w.fits_kelp(fish, pos)
    predator = w.create(c.HUNTER, c.ARCHETYPES[c.HUNTER]._replace(length=70), pos)
    assert predator.can_eat(fish)
    fish.energy = fish.capacity
    w.eat(predator, [fish], [])
    assert fish.cause == "caught"
