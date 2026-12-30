import csv

from evolution.experiments import load_experiment, run_experiment
from evolution.simulation import Settings, World


def test_replay_reproduces_population_and_traits(tmp_path):
    settings = Settings(seed=52, mutation=0.85, algae_rate=16.5, digestion=7)
    a, b = tmp_path / "run", tmp_path / "replay"
    first = run_experiment(settings, 17, a)
    restored, duration, interval = load_experiment(a)
    assert (restored, duration) == (settings, 17)
    assert first == run_experiment(restored, duration, b, interval)
    assert (a / "population.csv").read_bytes() == (b / "population.csv").read_bytes()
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
