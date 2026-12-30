import csv
from dataclasses import replace

import pytest
from evolution import constants as c
from evolution.experiments import load_experiment, run_experiment
from evolution.settings import Settings, lifespan_trial
from evolution.simulation import World


def test_replay_reproduces_population_and_traits(tmp_path):
    settings = Settings(seed=52, mutation=0.85, algae_rate=16.5, digestion=7)
    a, b = tmp_path / "run", tmp_path / "replay"
    first = run_experiment(settings, 17, a)
    restored, duration, interval = load_experiment(a)
    assert (restored, duration) == (settings, 17)
    assert first == run_experiment(restored, duration, b, interval)
    for name in ("population.csv", "lineage.csv"):
        assert (a / name).read_bytes() == (b / name).read_bytes()
    with (a / "population.csv").open() as stream:
        assert [
            int(r["seconds"]) for r in csv.DictReader(stream) if r["species"] == "Lance"
        ] == [0, 5, 10, 15, 17]


def test_simulation_is_independent_of_global_state():
    a, b = World(), World()
    different = World(Settings(seed=42))
    for _ in range(100):
        a.step()
        different.step()
        b.step()
    assert a.fish == b.fish != different.fish
    assert a.algae == b.algae


def test_lineage_accounts_for_births_deaths_and_living_retirees(tmp_path):
    settings = replace(
        lifespan_trial(), brood_limit=1, lifespan_min=20, lifespan_max=50, subsidy=True
    )
    run_experiment(settings, 30, tmp_path)
    with (tmp_path / "population.csv").open() as stream:
        samples = [r for r in csv.DictReader(stream) if r["species"] == "Shoal"]
    with (tmp_path / "lineage.csv").open() as stream:
        lives = {r["uid"]: r for r in csv.DictReader(stream)}
    final = samples[-1]
    living = [r for r in lives.values() if not r["died_tick"]]
    children = [r for r in lives.values() if r["parent_a"]]
    assert len(living) == int(final["population"])
    assert len(children) == int(final["births"]) > 0
    assert sum(int(r["broods"]) for r in lives.values()) == 2 * len(children)
    assert sum(r["cause"] == "aged" for r in lives.values()) == int(final["aged"]) > 0
    assert sum(int(r["broods"]) for r in living) == int(final["retired"]) > 0
    assert sum(int(r["subsidized_bites"]) for r in lives.values()) > 0
    assert float(samples[0]["mean_lifespan_seconds"]) == 35
    for child in children:
        parents = lives[child["parent_a"]], lives[child["parent_b"]]
        for parent in parents:
            assert int(parent["born_tick"]) < int(child["born_tick"])
        for gene in c.Traits._fields:
            assert child[gene] in {parent[gene] for parent in parents}


def test_v1_replay_points_to_compatible_engine(tmp_path):
    path = tmp_path / "settings.json"
    path.write_text('{"format_version": 1}')
    with pytest.raises(ValueError, match="Version 1.*fd0cba2"):
        load_experiment(path)
