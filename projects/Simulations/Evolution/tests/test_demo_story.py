import json
from collections import Counter

import pygame
import pytest
from evolution import constants as c
from evolution.aquarium import plankton, rosette
from evolution.ecology import REEFS
from evolution.physics import top_speed
from films.demo import ACTS, SCRIPT
from films.demo.__main__ import SCENES
from films.demo.coda import BITES
from films.demo.controls import COVES, WAITS
from films.demo.hunters import census
from films.demo.inheritance import CHILD, PARENTS
from films.demo.majority import victories
from films.demo.reef import nameplate
from films.demo.selection import Selection
from films.demo.tracks import references
from films.predators.encounters import Follow


def test_lance_inherits_a_shallower_body_and_dies_after_five_catches():
    world = Follow("baseline", 17, {CHILD})
    assert len(world.fish) == 176 and all(world.population())
    while world.tick < 54:
        world.step()
    child = world.pedigree[CHILD]
    assert child.uid == 200 and child.kind == c.HUNTER and child.born_at == 54
    assert child.parents == PARENTS == (77, 73)
    a, b = (world.pedigree[uid] for uid in PARENTS)
    assert a.action == b.action == "Courting"
    assert (c.COURTSHIP_RESERVE, c.DONATION) == (0.73, 0.34)
    assert child.energy == pytest.approx(0.9 * 0.34 * (a.capacity + b.capacity))
    assert child.changes == ("depth",)
    assert (child.genes.fins, child.genes.tail) == (a.genes.fins, a.genes.tail)
    assert child.genes.depth < min(a.genes.depth, b.genes.depth)
    speeds = [round(top_speed(f.genes), 1) for f in (a, b, child)]
    assert speeds == [119.4, 139.0, 157.5]

    while world.tick < 787:
        world.step()
    catches = [
        (r["seconds"], r["prey"]) for r in world.rows if r["action"] == "capture"
    ]
    assert len(catches) == 5
    assert catches == [(tick / c.HZ, prey) for _, tick, prey in BITES]
    assert child.cause == "starved" and child.died_at == 787
    assert child.hunt_from == 800 and child.broods == 0
    assert not any(CHILD in f.parents for f in world.pedigree.values())


def test_each_reef_has_one_sustained_majority_in_the_final_fifteen_minutes():
    groups = victories()
    assert {c.NAMES[k]: len(v) for k, v in groups.items()} == {
        "Shoal": 36,
        "Oracle": 15,
        "Ember": 8,
        "Baleen": 5,
    }
    winners = {seed: c.NAMES[k] for k, seeds in groups.items() for seed in seeds}
    assert sorted(winners) == list(range(7001, 7065))
    for seed, rows in references().items():
        for end in range(2850, 3601, 150):
            assert rows[end]["dominant"] == winners[seed]


def test_coves_distinguish_surviving_hunters_from_breeding_pairs():
    assert COVES == ("fast", "cove", "slow") and WAITS == (13, 14.7, 16)
    assert all(REEFS[name].founders == (0, 12, 0, 0, 140) for name in COVES)
    data = census()
    assert Counter(data["fast", 300].values()) == {(False, False, False): 24}
    assert Counter(data["slow", 900].values()) == {(False, True, False): 24}
    middle = data["cove", 900]
    assert middle[7104] == (True, True, False)
    assert {seed for seed, (_, _, pair) in middle.items() if pair} == {7108, 7112}
    assert not any(lance or pair for lance, _, pair in data["cove", 1800].values())


def test_tail_comparison_uses_paired_reefs_and_newborn_cohort_means():
    chart = Selection()
    assert len(chart.members) == 48
    assert len(chart.diffs) == 64 and sum(d > 0 for d in chart.diffs) == 47
    schooling, solitary = chart.means
    assert [round(x, 3) for x in schooling] == [0.672, 0.695, 0.715, 0.722]
    assert [round(x, 3) for x in solitary] == [0.672, 0.666, 0.648, 0.625]


def test_narration_covers_every_scene_in_order_and_fits_the_four_acts():
    scenes = json.loads(SCRIPT.read_text())["scenes"]
    assert [s["scene"] for s in scenes] == list(SCENES)
    assert sum(count for _, count in ACTS) == len(scenes)
    remaining = iter(scenes)
    lengths = [sum(next(remaining)["seconds"] for _ in range(n)) for _, n in ACTS]
    assert lengths == [18, 84, 52, 86]
    for scene in scenes:
        assert scene["lines"]
        previous = 0
        for line in scene["lines"]:
            assert set(line) == {"at", "text"}
            assert previous < line["at"] < scene["seconds"]
            assert line["text"].strip()
            previous = line["at"]


@pytest.mark.parametrize(("kind", "food"), [(0, rosette), (c.FILTER, plankton)])
def test_fading_a_diet_label_keeps_the_reef_food_visible(kind, food):
    frame = pygame.Surface((1920, 1080))
    sprite = food(20)
    nameplate(frame, kind, 3.35, 3.54, "Food")
    assert sprite.get_alpha() == 255
