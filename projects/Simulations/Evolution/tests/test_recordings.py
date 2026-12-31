from evolution import constants as c
from evolution import habitat
from evolution.analysis import DEFAULT_REEF, life_groups, reef_groups, shape_groups
from evolution.settings import lifespan_trial
from films.retirement import timeline


def test_last_birth_and_first_meal_match_the_replay_cues():
    fish, energy, births, meals = timeline(lifespan_trial())
    assert births[-1] == 356
    assert meals[0] == 405
    assert len(meals) == fish.retired_bites == 10
    assert len(energy) == fish.died_at + 1
    assert fish.died_at == 1195 and energy[-1] == 0


def test_recorded_lives_account_for_every_fish_and_every_post_limit_meal():
    for (_, arm), group in life_groups().items():
        assert sorted(group) == list(range(1001, 1129))
        for row in group.values():
            assert 48 + row["births"] == row["alive"] + row["starved"] + row["aged"]
            assert (
                row["closed_a"] + row["closed_b"] + row["late_births"] == row["births"]
            )
            assert (
                row["retired_bites_a"] + row["retired_bites_b"] == row["retired_bites"]
            )
            assert row["external_bites"] == (
                row["retired_bites"] if arm == "supplemented" else 0
            )
            assert not row["capacity_ticks"]


def test_follow_up_only_loses_species_and_respects_the_ceiling():
    groups = reef_groups()
    assert all(
        not row["capacity_ticks"] for group in groups.values() for row in group.values()
    )
    start = groups[(*DEFAULT_REEF, habitat.TIMES[-1])]
    end = groups[(*DEFAULT_REEF, habitat.FOLLOW_UP)]
    assert sorted(end) == list(range(2001, 2049))
    for seed, late in end.items():
        assert late["species"] <= start[seed]["species"]
        assert late["peak"] >= start[seed]["peak"]
        assert all(not late[name] or start[seed][name] > 0 for name in c.NAMES)


def test_schooling_comparison_begins_with_identical_shapes():
    groups = shape_groups()
    assert groups[0, 0].keys() == set(range(3001, 3065))
    for seed, founders in groups[0, 0].items():
        assert founders["cohort"] == 48
        assert all(founders[name] == groups[1, 0][seed][name] for name in c.SHAPE)
    assert all(
        row["cohort"] and not row["capacity_ticks"]
        for group in groups.values()
        for row in group.values()
    )
