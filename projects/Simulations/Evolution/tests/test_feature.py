import json
import re
from dataclasses import replace
from fractions import Fraction

import numpy as np
import pytest
from evolution import constants as c
from films.demo import SCRIPT as DEMO_SCRIPT
from films.demo.opening import Overture
from films.feature import capture, delta, render
from films.feature.atlas import LABELS
from films.feature.comparison import TREATMENTS, Coves, Tails


@pytest.mark.parametrize(
    ("names", "seconds", "frames"),
    [
        (("delta",), 3600, delta.FRAMES),
        (("fast", "cove", "slow"), 1800, Coves.frames),
        (("on", "off"), 450, Tails.frames),
    ],
)
def test_each_replay_starts_at_zero_and_captures_the_exact_endpoint(
    names, seconds, frames
):
    assert (capture.FPS, capture.SPEED) == (60, 25)
    assert frames == seconds // 25 * 60
    step = Fraction(25 * c.HZ, 60)
    expected = tuple(round(index * step) for index in range(frames + 1))
    for name in names:
        schedule = capture.ticks(name)
        assert schedule == expected
        for second in range(0, seconds + 1, 50):
            assert schedule[capture.frame_at(second)] == second * c.HZ


def test_paired_cameras_keep_the_same_founders_and_change_only_the_treatment():
    assert TREATMENTS == ("fast", "cove", "slow")
    for name, wait in zip(TREATMENTS, (13, 14.7, 16), strict=True):
        assert capture.SEEDS[name] == range(7101, 7125)
        for seed in capture.SEEDS[name]:
            base = capture.settings("cove", seed)
            assert capture.settings(name, seed) == replace(base, digestion=wait)
    assert capture.SEEDS["on"] == capture.SEEDS["off"] == range(3001, 3065)
    for seed in capture.SEEDS["on"]:
        off = capture.settings("off", seed)
        assert not off.schooling and off.mutation == 0
        assert capture.settings("on", seed) == replace(off, schooling=True)


def test_majorities_follow_the_camera_order_and_only_completed_windows():
    table = delta.majority_table()
    assert sorted(delta.SLOTS) == list(range(7001, 7065))
    assert table.shape == (25, 64)
    assert np.all(table[0] == -1)
    first = delta.SLOTS.index(7001)
    assert table[:3, first].tolist() == [-1, -1, c.NAMES.index("Shoal")]
    assert np.bincount(table[-1], minlength=len(c.NAMES)).tolist() == [36, 0, 5, 15, 8]


def test_extinction_preserves_empty_frames_and_does_not_repeat_the_last_swimmer():
    poses = np.array([[10, 20, 0, 1], [30, 40, 0, 4], [15, 20, 0, 1]], dtype=np.float32)
    counts = np.zeros((4, len(c.NAMES)), dtype=np.int32)
    counts[:2, c.HUNTER] = 1
    counts[0, c.NAMES.index("Ember")] = 1
    track = capture.Track(
        poses,
        np.array([0, 2, 3, 3, 3]),
        counts,
        np.zeros_like(counts),
        np.array([0.6, 0.8, np.nan, np.nan]),
    )
    np.testing.assert_array_equal(track.pose(0), poses[:2])
    np.testing.assert_array_equal(track.pose(1), poses[2:])
    assert track.pose(2).shape == track.pose(-1).shape == (0, 4)
    for index in (-5, 4):
        with pytest.raises(IndexError):
            track.pose(index)


def test_the_original_overture_leads_into_all_four_rules():
    original = json.loads(DEMO_SCRIPT.read_text(encoding="utf-8"))["scenes"][0]
    intro, gallery, first_rule, *_ = render.read()
    assert render.VIEWS[intro["view"]] is Overture
    assert intro["source"] == original["scene"]
    assert intro["seconds"] == original["seconds"]
    assert intro["lines"] == original["lines"]
    assert (gallery["view"], gallery["source"], first_rule["view"]) == (
        "rules",
        0,
        "feeding",
    )


def test_gallery_returns_before_each_topic_and_preserves_every_live_window():
    scenes = render.read()
    names = [s["scene"] for s in scenes]
    assert len(set(names)) == len(names)
    for group, labels in LABELS.items():
        assert [s["source"] for s in scenes if s["view"] == group] == list(
            range(len(labels))
        )
    replays = {"delta": delta.FRAMES, "coves": Coves.frames, "tails": Tails.frames}
    assert [s["scene"] for s in scenes if s["view"] == "live"] == list(replays)
    for name, length in replays.items():
        i = names.index(name)
        window = scenes[i - 1 : i + 2]
        assert [s["view"] for s in window] == ["launch", "live", "finish"]
        assert all(s["source"] == name for s in window)
        assert window[1]["seconds"] * capture.FPS == length


def test_spoken_lines_stay_inside_the_shots_read_by_the_voice_engine():
    config = json.loads(render.SCRIPT.with_name("config.json").read_text())
    assert config["subtitles"] is False
    commands = (render.SCRIPT.parents[1] / "render.sh").read_text()
    order = re.search(r"^SCENES=\(([^)]*)\)", commands, re.MULTILINE)[1].split()
    for name, scene in zip(order, render.read(), strict=True):
        assert name == scene["scene"]
        offsets = [line["at"] for line in scene["lines"]]
        assert 0 < offsets[0] < scene["seconds"]
        assert offsets == sorted(set(offsets))
        assert offsets[-1] < scene["seconds"]
        if isinstance(scene["source"], list):
            assert scene["source"][0][0] == 0
            assert scene["source"][-1][0] == scene["seconds"]


def test_montage_guide_and_voiceover_follow_the_timeline():
    guide = capture.ROOT / "shots/feature"
    clips = (
        (guide / "README.md")
        .read_text(encoding="utf-8")
        .split("## Assemble the film")[1]
    )
    source = (guide / "voiceover.md").read_text(encoding="utf-8")
    narration = [line for line in source.splitlines() if re.match(r"^\| \d", line)]
    expected = []
    start = 0
    for scene in render.read():
        end = start + scene["seconds"]
        label = f"{start // 60:02}:{start % 60:02}–{end // 60:02}:{end % 60:02}"
        target = f"(../../output/feature/{scene['scene']}.mp4)"
        assert any(
            row.startswith(f"| {label} |") and target in row
            for row in clips.splitlines()
        )
        for line in scene["lines"]:
            minute, second = divmod(start + line["at"], 60)
            expected.append(f"| {int(minute):02}:{second:05.2f} | {line['text']} |")
        start = end
    assert narration == expected
