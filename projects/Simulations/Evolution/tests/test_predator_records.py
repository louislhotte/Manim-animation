import csv
import json
from collections import Counter
from dataclasses import replace
from statistics import median

import pytest
from evolution import constants as c
from evolution.ecology import REEFS, WINDOW
from films.predators import ROOT, SCRIPT
from films.predators.cove import BIRTHS
from films.predators.scenes import SCENES
from films.predators.supply import CHECKPOINTS, comparison


def read(name):
    with (ROOT / "results" / f"{name}.csv").open(encoding="utf-8") as source:
        return list(csv.DictReader(source))


def test_audit_and_film_agree_on_energy_and_extinction():
    rows = read("predators")
    assert [int(r["seed"]) for r in rows] == list(range(5001, 5033))
    assert median(float(r["extinction_s"]) for r in rows) == pytest.approx(197.4)
    assert max(float(r["extinction_s"]) for r in rows) == 224.7
    assert sum(int(r["starved"]) for r in rows) == 400
    assert all(float(r["metabolism"]) > float(r["food_energy"]) for r in rows)

    def total(field):
        return sum(float(row[field]) for row in rows)

    assert round(100 * total("food_energy") / total("metabolism")) == 92
    assert total("aged") + total("starved") == total("births") + 12 * len(rows) == 622


def test_paired_arms_reproduce_the_observed_hunter_counts():
    rows = read("coexistence")
    assert len(rows) == 3 * 24 * 12
    for reef in ("fast", "cove", "slow"):
        observers = {r["seed"]: r for r in read(f"feeding-{reef}")}
        for row in rows:
            if row["reef"] != reef or row["seconds"] not in (
                "300",
                "450",
                "600",
                "1800",
            ):
                continue
            assert row["Lance"] == observers[row["seed"]][f"alive_{row['seconds']}s"]
    assert sum(int(r["coexist"]) for r in rows if r["seconds"] == "900") == 2
    assert all(int(r["Lance"]) == 0 for r in rows if r["seconds"] == "1800")


def test_holdout_is_separate_from_selected_lagoon():
    rows = read("lagoon")
    assert {int(r["seed"]) for r in rows} == set(range(7301, 7333))
    assert sum(int(r["coexist"]) for r in rows if r["seconds"] == "900") == 8
    assert all(r["Lance"] == "0" for r in rows if r["seconds"] == "1800")
    selected = {int(r["seconds"]): r for r in read("lagoon-17")}
    assert selected[1800]["coexist"] == "1"
    assert selected[1800]["Lance"] == "4" and selected[1800]["Ember"] == "205"
    assert selected[2100]["Lance"] == "0"


def test_majorities_and_lineage_match_the_rendered_events():
    short = read("dominance")
    early = {
        r["seed"]: r["dominant"]
        for r in short
        if r["reef"] == "inlet" and r["seconds"] == "900"
    }
    late = {
        r["seed"]: r["dominant"] for r in read("inlet-hour") if r["seconds"] == "3600"
    }
    assert early == late
    assert Counter(late.values()) == {"Shoal": 17, "Baleen": 14, "Oracle": 1}
    delta = [
        r["dominant"]
        for r in read("intermediate")
        if r["reef"] == "delta" and r["seconds"] == "900" and r["seed"] in early
    ]
    assert Counter(delta) == {"Shoal": 17, "Baleen": 3, "Oracle": 3, "Ember": 1, "": 8}
    events = read("encounters")
    kills = [r for r in events if r["hunter"] == "74" and r["action"] == "capture"]
    assert len(kills) == 6 and kills[-1]["prey"] == "357"
    births = {
        int(r["hunter"]): r
        for r in events
        if r["reef"] == "cove" and r["action"] == "born"
    }
    for _, _, _, at, a, b, uid in BIRTHS:
        assert float(births[uid]["seconds"]) == at
        assert set(births[uid]["parents"].split("+")) == {str(a), str(b)}


@pytest.mark.parametrize(
    ("name", "n", "horizon"),
    [
        ("dominance", 192, 900),
        ("foraging", 128, 900),
        ("intermediate", 128, 900),
        ("alternatives", 72, 900),
        ("coexistence", 72, 1800),
        ("longevity", 72, 1800),
        ("mutation", 48, 1800),
        ("lagoon", 32, 1800),
        ("lagoon-food", 64, 1800),
    ],
)
def test_no_missing_or_duplicate_censuses_and_no_restocking(name, n, horizon):
    last = {}
    for row in read(name):
        key = row["reef"], row["seed"]
        at, previous = last.get(key, (0, REEFS[row["reef"]].founders))
        pop = tuple(int(row[k]) for k in c.NAMES)
        assert not int(row["cap_ticks"])
        assert int(row["seconds"]) == at + WINDOW
        assert all(was or not now for was, now in zip(previous, pop, strict=True))
        last[key] = at + WINDOW, pop
    assert len(last) == n and all(t == horizon for t, _ in last.values())


def test_each_shot_has_an_explanation_and_voice_cues():
    chapters = json.loads(SCRIPT.read_text())["scenes"]
    assert [s["scene"] for s in chapters] == list(SCENES)
    for scene in chapters:
        assert (ROOT / "shots" / (scene["scene"] + ".md")).is_file()
        assert scene["lines"] and scene["effects"]
        for cue in scene["lines"] + scene["effects"]:
            assert 0 < cue["at"] < scene["seconds"]


@pytest.mark.parametrize(
    ("short", "reef", "count", "winners"),
    [
        ("dominance", "inlet", 32, {"Shoal": 17, "Baleen": 14, "Oracle": 1}),
        (
            "intermediate",
            "delta",
            64,
            {"Shoal": 36, "Baleen": 5, "Oracle": 15, "Ember": 8},
        ),
    ],
)
def test_one_hour_followups_extend_the_same_population(short, reef, count, winners):
    early = [r for r in read(short) if r["reef"] == reef and r["seconds"] == "900"]
    last = {int(r["seed"]): r for r in early}
    assert set(last) == set(range(7001, 7001 + count))
    late = read(f"{reef}-hour")
    assert len(late) == count * 18
    for row in late:
        seed = int(row["seed"])
        previous = last[seed]
        assert row["reef"] == reef and row["cap_ticks"] == "0"
        assert int(row["seconds"]) == int(previous["seconds"]) + WINDOW
        assert all(int(previous[k]) or not int(row[k]) for k in c.NAMES)
        last[seed] = row
    assert all(r["seconds"] == "3600" for r in last.values())
    assert Counter(r["dominant"] for r in last.values()) == winners
    if reef == "delta":
        assert Counter(last[k]["dominant"] for k in range(7001, 7033)) == {
            "Shoal": 21,
            "Baleen": 3,
            "Oracle": 5,
            "Ember": 3,
        }
        assert [last[k]["dominant"] for k in (7004, 7003, 7001, 7028)] == [
            "Shoal",
            "Baleen",
            "Oracle",
            "Ember",
        ]


def test_delta_majorities_hold_through_the_last_fifteen_minutes():
    early = {
        row["seed"]: row["dominant"]
        for row in read("intermediate")
        if row["reef"] == "delta" and row["seconds"] == "900"
    }
    late = read("delta-hour")
    winners = {row["seed"]: row["dominant"] for row in late if row["seconds"] == "3600"}
    for row in late:
        seed = row["seed"]
        if early[seed]:
            assert row["dominant"] == early[seed]
        if int(row["seconds"]) > 2700:
            assert row["dominant"] == winners[seed]
    assert Counter(winners[k] for k, v in early.items() if not v) == {
        "Oracle": 6,
        "Shoal": 5,
        "Ember": 4,
    }


def test_lagoon_food_rates_are_paired_by_seed():
    results = comparison()
    assert replace(REEFS["lagoon"], algae_rate=26) == REEFS["lean"]
    assert replace(REEFS["lagoon"], algae_rate=38) == REEFS["rich"]
    for reef, counts in [
        ("lean", [24, 14, 5, 0]),
        ("lagoon", [26, 17, 8, 0]),
        ("rich", [32, 23, 8, 0]),
    ]:
        assert [sum(results[reef, t]) for _, t in CHECKPOINTS] == counts
    pairs = zip(results["lagoon", 900], results["rich", 900], strict=True)
    assert sum(a and b for a, b in pairs) == 2


def test_subtitles_match_the_final_narration_and_do_not_overlap():
    scenes = json.loads(SCRIPT.read_text())["scenes"]
    spoken = " ".join(line["text"] for scene in scenes for line in scene["lines"])
    subtitles = (ROOT / "shots/Evolution-III.srt").read_text().strip().split("\n\n")
    captioned = []
    end = 0

    def millis(stamp):
        hours, minutes, seconds = stamp.split(":")
        whole, frac = seconds.split(",")
        return (
            3600000 * int(hours) + 60000 * int(minutes) + 1000 * int(whole) + int(frac)
        )

    for n, entry in enumerate(subtitles, 1):
        index, interval, *body = entry.splitlines()
        start, finish = map(millis, interval.split(" --> "))
        assert int(index) == n and 1 <= len(body) <= 2
        assert end <= start < finish
        end = finish
        captioned.extend(body)
    assert end <= 1000 * sum(scene["seconds"] for scene in scenes)
    assert " ".join(captioned) == spoken
