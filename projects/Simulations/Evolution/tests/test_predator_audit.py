import pytest
from evolution import constants as c
from evolution.predator_audit import ObservedWorld, audit
from evolution.settings import Settings
from evolution.simulation import World


def test_observation_preserves_trajectory_and_accounts_for_energy():
    settings = Settings(seed=5001)
    control, observed = World(settings), ObservedWorld(settings)
    for _ in range(30 * c.HZ):
        control.step()
        observed.step()
    assert observed.pedigree == control.pedigree
    assert observed.algae == control.algae
    assert observed.plankton == control.plankton
    assert observed.rng.getstate() == control.rng.getstate()
    row = observed.summary()
    assert row["kills"] == sum(control.eaten) > 0
    assert row["alive"] == control.population()[c.HUNTER]
    assert (
        row["founders_child_shares"] + row["offspring_child_shares"]
        == row["births"]
        > 0
    )
    assert row["entry_energy"] + row["food_energy"] == pytest.approx(
        row["metabolism"] + row["donated"] + row["death_energy"] + row["living_energy"]
    )
    assert 0 < row["decisions_courting"] <= row["decisions_fertile"]
    assert row["decisions_prey_visible"] <= row["decisions_can_hunt"]


def test_early_extinction_and_censored_followup():
    settings = Settings(seed=5002, founders=(0, 1, 0, 0, 0), algae_rate=0)
    partial = audit(settings, seconds=1)
    assert partial["first_death_s"] is None and partial["extinction_s"] is None
    assert partial["alive_1s"] == 1
    row = audit(settings)
    assert row["starved"] == 1 and row["aged"] == 0
    assert row["first_death_s"] == row["last_death_s"] == row["extinction_s"] < 120
    assert row["kills"] == row["births"] == row["alive_600s"] == 0
