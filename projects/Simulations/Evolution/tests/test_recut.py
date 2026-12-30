import re
from itertools import pairwise

from evolution import constants as c
from evolution.ecology import REEFS
from films.demo import FPS
from films.demo.hunters import census
from films.demo.majority import victories
from films.demo.selection import cohorts
from films.recut.design import CUES, GUIDE, cue_label, seconds
from films.recut.export import SUBS, captions, srt
from films.recut.render import VIEWS


def test_script_direction_and_clips_share_one_four_minute_timeline():
    timeline = (
        (GUIDE / "direction.md")
        .read_text(encoding="utf-8")
        .split("## What the pictures measure")[0]
    )
    ranges = re.findall(r"^\| (\d\d:\d\d)–(\d\d:\d\d) \|", timeline, re.MULTILINE)
    assert [(seconds(a), seconds(b)) for a, b in ranges] == [
        (a, b) for a, b, _, _ in CUES
    ]
    assert list(pairwise([*VIEWS, 240])) == [(a, b) for a, (b, _) in VIEWS.items()]
    for a, b, label, delivery in CUES:
        assert cue_label(a) == cue_label(b - 1 / FPS) == label
        assert "[EMPHASIS]" in delivery
        assert 145 <= int(re.search(r"(\d+) WPM", delivery)[1]) <= 155
        for species in c.NAMES:
            if species in label:
                assert species in delivery.split("<br>")[0]


def test_screening_captions_follow_every_spoken_word_inside_its_window():
    lines = list(captions())
    assert lines[0][0] == 0 and lines[-1][1] == 240 * FPS
    assert all(a[1] == b[0] for a, b in pairwise(lines))
    assert all(
        end - start >= FPS and max(map(len, line.splitlines())) <= 42
        for start, end, line in lines
    )
    assert SUBS.read_text(encoding="utf-8") == srt()
    for start, end, _, script in CUES:
        expected = re.sub(r"\[(BEAT|EMPHASIS)\] |\*\*", "", script.split("<br>")[0])
        words = [
            word
            for a, b, line in lines
            if start * FPS <= a < b <= end * FPS
            for word in line.split()
        ]
        assert words == expected.split()


def test_minimum_wait_is_fixed_per_experiment_and_separate_from_elapsed_minutes():
    assert cue_label(8).split() == [
        str(sum(c.FOUNDERS)),
        "fish",
        "·",
        str(len(c.NAMES)),
        "species",
    ]
    for start, name, minutes in [
        (63, "baseline", None),
        (107, "delta", None),
        (171, "fast", 5),
        (177, "slow", 15),
        (182, "cove", 15),
    ]:
        rule, clock = cue_label(start).split("   ·   ")
        assert rule == f"{REEFS[name].digestion:g} s"
        assert clock == (f"{minutes} min" if minutes else "Minimum wait")
    assert cue_label(159).split() == ["12", "Lance", "·", "140", "Ember"]
    assert REEFS["cove"].founders == (0, 12, 0, 0, 140)
    assert cue_label(81).startswith(f"{c.COURTSHIP_RESERVE:.0%}")
    assert cue_label(86).startswith(f"{c.DONATION:.0%}")


def test_outcomes_match_the_population_and_paired_records():
    winners = victories()
    displayed = "   ·   ".join([cue_label(128), cue_label(134)]).split("   ·   ")
    assert len(displayed) == len(c.NAMES)
    for result in displayed:
        name, count = result.split()
        assert len(winners.get(c.NAMES.index(name), [])) == int(count)
    data = census()
    assert set(data["fast", 300].values()) == {(False, False, False)}
    assert set(data["slow", 900].values()) == {(False, True, False)}
    mixed = [
        breeding
        for hunter, prey, breeding in data["cove", 900].values()
        if hunter and prey
    ]
    assert sorted(mixed) == [False, True, True]
    for wait, count in (("fast", 0), ("slow", 24), ("cove", 11)):
        final = data[wait, 1800].values()
        assert not any(hunter for hunter, _, _ in final)
        assert sum(prey for _, prey, _ in final) == count
    on, off = cohorts()
    larger = sum(a[-1] > b[-1] for a, b in zip(on, off, strict=True))
    assert cue_label(216) == f"{larger} of {len(on)} pairs"
