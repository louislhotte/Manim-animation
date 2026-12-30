from dataclasses import replace

import pytest
from evolution.ecology import REEFS, majority, outcome, trial
from evolution.settings import Settings
from evolution.simulation import World
from run import parse


def test_preset_reuses_live_simulation_and_explicit_overrides():
    assert parse([])[1] == Settings()
    assert parse(["--reef", "inlet", "--seed", "7006"])[1] == replace(
        REEFS["inlet"], seed=7006
    )
    assert parse(["--reef", "cove", "--digestion", "13"])[1] == REEFS["fast"]
    assert replace(REEFS["inlet"], habitats=False) == REEFS["shared"]
    assert all(not spec.subsidy for spec in REEFS.values())


@pytest.mark.parametrize(
    "population", [(0, 0, 0, 0, 0), (3, 3, 0, 0, 0), (3, 2, 2, 0, 0)]
)
def test_extinction_ties_and_pluralities_are_not_dominance(population):
    assert not majority(population)


def test_late_breeding_requires_hunters_and_edible_prey_to_reproduce():
    world = World(Settings(founders=(0, 2, 3, 0, 6)))
    before = [0] * 5
    world.births = [0, 1, 1, 0, 1]
    world.eaten = [0, 0, 0, 0, 1]
    samples = [world.population()] * 4

    def measure():
        return outcome(world, samples, before, before)

    assert measure()["coexist"] == 1
    assert measure()["dominant"] == "Ember"
    assert measure()["breeding_prey"] == "Ember"
    world.births[-1] = 0
    assert not measure()["coexist"]
    world.births[-1] = 1
    world.eaten[-1] = 0
    assert not measure()["coexist"]
    world.eaten[-1] = 1
    world.births[1] = 0
    assert not measure()["coexist"]
    world.births[1] = 1
    samples[1] = (0, 1, 6, 0, 3)
    assert not measure()["coexist"] and not measure()["dominant"]
    samples[1] = world.population()
    world.capacity_ticks = 1
    assert not measure()["coexist"] and not measure()["dominant"]


def test_trial_checks_the_entire_window_and_excludes_partial_runs():
    with pytest.raises(ValueError):
        trial(("inlet", 7001, 149))
    (row,) = trial(("baseline", 7001, 150))
    assert row["seconds"] == 150
    assert row["Lance"] == 3 and row["coexist"] == 1 and row["hunter_births"] == 8
    assert row["kills"] == 85
