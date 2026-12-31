from dataclasses import replace

import pytest
from evolution.experiments import load_experiment
from evolution.settings import lifespan_trial
from run import main, parse


def test_preset_and_replay_allow_explicit_overrides(tmp_path):
    main(
        [
            "--headless",
            "--out",
            str(tmp_path),
            "--seconds",
            "0",
            "--seed",
            "0",
            "--lifespan-trial",
            "--map-scale",
            "3",
            "--habitats",
            "--subsidy",
            "--mutation",
            "0.12",
            "--variation",
            "0.1",
            "--lifespan-min",
            "45",
            "--lifespan-max",
            "90",
            "--brood-limit",
            "0",
        ]
    )
    expected = replace(
        lifespan_trial(0),
        map_scale=3,
        habitats=True,
        subsidy=True,
        mutation=0.12,
        variation=0.1,
        lifespan_min=45,
        lifespan_max=90,
        brood_limit=0,
    )
    assert load_experiment(tmp_path) == (expected, 0, 5)
    _, replay, duration, interval = parse(
        [
            "--replay",
            str(tmp_path),
            "--no-split-lifespan",
            "--no-subsidy",
            "--no-habitats",
            "--seconds",
            "10",
            "--digestion",
            "9",
            "--no-thinking",
            "--no-schooling",
        ]
    )
    assert replay == replace(
        expected,
        subsidy=False,
        habitats=False,
        split_lifespan=False,
        digestion=9,
        thinking=False,
        schooling=False,
    )
    assert (duration, interval) == (10, 5)


def test_refuse_to_overwrite_an_existing_pedigree(tmp_path):
    path = tmp_path / "lineage.csv"
    path.write_text("saved")
    with pytest.raises(SystemExit, match="already exists"):
        main(["--headless", "--out", str(tmp_path), "--seconds", "0"])
    assert path.read_text() == "saved"
