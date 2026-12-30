from dataclasses import replace

import pytest
from evolution.experiments import run_experiment
from evolution.settings import Settings, lifespan_trial
from films.kit import FPS, SIZE
from films.paired import frames, parameter, saved_pair


def test_replay_needs_one_changed_setting_and_same_seed():
    a = lifespan_trial()
    assert parameter(a, replace(a, brood_limit=0)) == "brood_limit"
    for b in (a, replace(a, algae_rate=12, brood_limit=3)):
        with pytest.raises(ValueError, match="one changed"):
            parameter(a, b)
    with pytest.raises(ValueError, match="same seed"):
        parameter(a, replace(a, seed=8, algae_rate=12))


def test_replay_rejects_mismatched_times(tmp_path):
    a = lifespan_trial()
    run_experiment(a, 1, tmp_path / "left")
    run_experiment(replace(a, subsidy=True), 2, tmp_path / "right")
    with pytest.raises(ValueError, match="same simulation second"):
        saved_pair(tmp_path / "left", tmp_path / "right")


@pytest.mark.parametrize(
    "a,setting", [(lifespan_trial(), "subsidy"), (Settings(), "schooling")]
)
def test_both_paired_panels_render_saved_runs(tmp_path, a, setting):
    b = replace(a, **{setting: not getattr(a, setting)})
    run_experiment(a, 1, tmp_path / "left")
    run_experiment(b, 1, tmp_path / "right")
    pair = saved_pair(tmp_path / "left", tmp_path / "right")
    assert pair == (a, b, 1)
    assert [s.get_size() for s in frames(*pair, length=1)] == [SIZE] * FPS
