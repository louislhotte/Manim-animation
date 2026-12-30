from evolution import constants as c
from evolution.simulation import Settings, World


def test_hunt_requires_contact_and_prevents_double_feeding():
    world = World(Settings(founders=(1, 2, 1, 0, 0), habitats=False))
    prey, a, b, whale = world.fish
    a.energy = b.energy = 20
    world.eat(a, [prey], [])
    assert prey.energy > 0
    a.pos = b.pos = prey.pos = whale.pos
    world.eat(a, [whale, prey], [])
    world.eat(b, [prey], [])
    assert a.energy > b.energy == 20
    assert prey.energy == 0 < whale.energy
    assert sum(world.eaten) == 1


def test_only_one_grazer_gets_the_bite():
    world = World(Settings(founders=(2, 0, 0, 0, 0)))
    a, b = world.fish
    a.pos = b.pos = next(iter(world.algae))
    a.energy = b.energy = 20
    for fish in (a, b):
        world.eat(fish, [], [fish.pos])
    assert a.energy == b.energy + c.ENERGY_PER_BITE
    assert a.pos not in world.algae


def test_no_food_eventually_leaves_no_grazers():
    world = World(Settings(founders=(5, 0, 0, 0, 0), algae_rate=0), breeding=False)
    for _ in range(120 * c.HZ):
        world.step()
    assert not world.fish and sum(world.aged) + sum(world.starved) == 5
    assert sum(world.starved) > 0


def test_cognition_has_a_cost_and_extends_food_memory():
    world = World()
    fish = world.fish[0]
    assert fish.metabolism(True) > fish.metabolism(False)
    fish.energy = 10
    origin = fish.pos
    world.algae[origin] = 0
    world.eat(fish, [], [origin])
    fish.pos = origin + 45
    world.decide(fish, [], [])
    assert fish.action == "Recalling"
    fish.age += 26
    world.decide(fish, [], [])
    assert fish.action != "Recalling"


def test_nearest_prey_and_exact_digestion_time():
    world = World(Settings(founders=(1, 1, 0, 0, 1), schooling=False, habitats=False))
    far, hunter, near = world.fish
    hunter.energy = 1
    hunter.pos = 200 + 300j
    far.pos = hunter.pos + 20
    near.pos = hunter.pos + 5
    world.eat(hunter, [far, near], [])
    assert far.energy > 0 == near.energy
    hunter.energy = 1
    world.tick = 13 * c.HZ - 1
    world.eat(hunter, [far], [])
    assert far.energy > 0
    world.tick += 1
    world.eat(hunter, [far], [])
    assert far.energy == 0


def test_algae_do_not_lose_a_tick_to_rounding():
    world = World(Settings(founders=(0,) * 5, algae_rate=1, habitats=False))
    start = len(world.algae)
    for _ in range(10 * c.HZ):
        world.step()
    assert len(world.algae) == start + 10
