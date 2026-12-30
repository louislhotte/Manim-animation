from evolution import constants as c
from evolution.ecology import majority
from films.demo.counts import SEED, TIMES, final_counts
from films.demo.tracks import references


def test_last_window_matches_both_published_censuses():
    rows = references()[SEED]
    assert TIMES == (3450, 3500, 3550, 3600)
    samples = final_counts()
    for second, counts in zip(TIMES, samples, strict=True):
        if second in rows:
            assert counts == tuple(int(rows[second][name]) for name in c.NAMES)
        assert majority(counts) == rows[3600]["dominant"] == "Shoal"


def test_intermediate_counts_are_the_replayed_populations():
    assert SEED == 7059
    assert final_counts()[1:3] == ((148, 0, 54, 0, 0), (160, 0, 49, 0, 0))
