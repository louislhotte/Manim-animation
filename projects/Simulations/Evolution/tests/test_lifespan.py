from evolution.lifespan import cohort, condition
from evolution.simulation import World


def test_endpoint_assignment_and_matched_conditions():
    arms = [
        World(condition(7, 6, arm))
        for arm in (
            "capped",
            "uncapped",
            "neutral",
            "supplemented",
            "short_only",
            "long_only",
        )
    ]
    for w in arms:
        assert w.algae == arms[0].algae
        for f, base in zip(w.fish, arms[0].fish, strict=True):
            assert f.genes == base.genes and f.age == base.age and f.pos == base.pos
    assert {f.lifespan for f in arms[0].fish} == {75, 150}
    assert [w.settings.brood_limit for w in arms] == [4, 0, 4, 4, 4, 4]
    assert [w.settings.subsidy for w in arms] == [
        False,
        False,
        False,
        True,
        False,
        False,
    ]
    assert all(f.lifespan == 75 for f in arms[4].fish)
    assert all(f.lifespan == 150 for f in arms[5].fish)


def test_late_cohort_includes_deaths_and_excludes_founders_and_early_births():
    w = World(condition(7, 6, "capped"))
    a, b = w.fish[:2]
    for tick in (10, 11, 20, 21):
        w.tick = tick
        for f in (a, b):
            f.energy = f.capacity
            f.age = max(f.ready_at, f.age) + 1
        a.pos = b.pos
        child = w.pair(a, b)
        child.genes = child.genes._replace(longevity=int(tick == 11))
        w.die(child, "starved")
    assert cohort(w, 20, 10) == (2, 1)
