from dataclasses import replace

import pytest
from evolution import constants as c
from evolution import habitat, lifespan, selection
from evolution.analysis import difference, estimate, index, ratio, records, series
from evolution.simulation import World
from study import run


def test_seeds_are_equally_weighted_and_absent_cohorts_are_retained():
    group = {
        17: {"share": ratio(1, 1)},
        8: {"share": ratio(0, 100)},
        40: {"share": ratio(0, 0)},
    }
    values = series(group, "share")
    result = estimate(values)
    assert (result.mean, result.n, result.total) == (0.5, 2, 3)
    assert estimate(dict(reversed(values.items()))) == result
    assert estimate({2: None}).mean is None
    single = estimate({8: 9})
    assert single.low is None and single.high is None


def test_pairing_uses_seed_identity_before_resampling():
    a = {5: 20, 6: 40, 7: None}
    b = {6: 35, 5: 15, 7: 5}
    paired = estimate(difference(a, b))
    assert paired.mean == paired.low == paired.high == 5
    assert (paired.n, paired.total) == (2, 3)
    with pytest.raises(ValueError, match="matching seeds"):
        difference(a, {6: 35})


def test_duplicate_incomplete_or_unmatched_conditions_are_rejected():
    rows = [{"seed": 7, "arm": "capped"}, {"seed": 7, "arm": "uncapped"}]
    expected = [("capped",), ("uncapped",)]
    assert len(index(rows, ("arm",), expected)) == 2
    with pytest.raises(ValueError, match="Duplicate"):
        index(rows + [rows[0]], ("arm",), expected)
    with pytest.raises(ValueError, match="missing"):
        index(rows[:1], ("arm",), expected)
    with pytest.raises(ValueError, match="Unmatched"):
        index([*rows, dict(rows[0], seed=8)], ("arm",), expected)


def test_tighter_limits_only_change_per_parent_breeding_opportunities():
    base = lifespan.condition(7, 6, "capped")
    for arm, cap in lifespan.LOW_LIMITS.items():
        assert lifespan.condition(7, 6, arm) == replace(base, brood_limit=cap)


def test_selection_counts_only_newborns_at_the_window_boundary():
    w = World(selection.condition(7, True))
    assert selection.sample(w)["cohort"] == 48
    w.tick = selection.WINDOW * c.HZ
    assert selection.sample(w)["cohort"] == 0
    assert selection.sample(w)["depth"] is None
    newborn = w.create(0, c.ARCHETYPES[0], 100 + 200j)
    newborn.parents = (1, 2)
    w.die(newborn, "starved")
    assert selection.sample(w)["cohort"] == 1
    assert selection.sample(w)["depth"] == newborn.genes.depth


def test_diversity_metrics_allow_extinction_and_account_for_unequal_abundance():
    settings = habitat.condition(7, 2, True)
    empty = habitat.sample(World(replace(settings, founders=(0,) * 5)), 0)
    assert empty["largest_share"] is None and empty["effective_species"] == 0
    sample = habitat.sample(World(replace(settings, founders=(3, 1, 0, 0, 0))), 4)
    assert sample["species"] == 2 and sample["with_pair"] == 1
    assert sample["largest_share"] == 0.75 and sample["effective_species"] == 1.6


def test_study_preserves_completed_trials_and_reads_fresh_outputs(tmp_path):
    def trial(seed):
        yield {"seed": seed, "value": seed + 1}

    run(tmp_path / "check", trial, 8, 2)
    assert list(records(tmp_path, "check")) == [
        {"seed": 8, "value": 9},
        {"seed": 9, "value": 10},
    ]
    with pytest.raises(FileExistsError):
        run(tmp_path / "check", trial, 10, 1)
