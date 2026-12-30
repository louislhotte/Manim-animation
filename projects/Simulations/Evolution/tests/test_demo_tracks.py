from dataclasses import replace
from math import pi

import numpy as np
import pytest
from evolution.ecology import REEFS
from evolution.simulation import World
from films.demo.tracks import (
    COLUMNS,
    TICKS,
    Track,
    _metadata,
    _read,
    _snapshot,
    references,
)


def test_window_coverage_and_no_interpolation_across_the_gap():
    assert TICKS == (*range(321), *range(35800, 36001))
    rows = references()
    assert set(rows) == set(range(7001, 7065))
    assert all(
        sorted(windows) == list(range(150, 3601, 150)) for windows in rows.values()
    )
    poses = np.zeros((len(TICKS), len(COLUMNS)), dtype=np.float32)
    poses[:, 0] = TICKS
    track = Track(poses, np.arange(len(TICKS) + 1))
    for tick in TICKS:
        assert track.pose(tick / 10)[0, 0] == tick
    assert track.pose(3599.95)[0, 0] == pytest.approx(35999.5)
    for seconds in (-0.01, 32.01, 900, 3579.99, 3600.01):
        with pytest.raises(ValueError):
            track.pose(seconds)


def test_interpolation_tracks_ids_across_a_death_birth_and_angle_wrap():
    poses = np.zeros((4, len(COLUMNS)), dtype=np.float32)
    poses[:, 5] = [1, 2, 2, 3]
    poses[1, [0, 1, 2, 3, 11]] = (3, 7, pi - 0.1, 6, 0.2)
    poses[2, [0, 1, 2, 3, 11]] = (5, 5, -pi + 0.1, 7, 0.6)
    track = Track(poses, np.array([0, 2, 4]))
    midway = track.pose(0.05)
    np.testing.assert_array_equal(midway[0], poses[0])
    np.testing.assert_allclose(
        midway[1, [0, 1, 2, 3, 5, 11]], [4, 6, pi, 6.5, 2, 0.4], atol=1e-6
    )
    np.testing.assert_array_equal(track.pose(0.1)[:, 5], [2, 3])
    np.testing.assert_array_equal(track.pose(0), poses[:2])


def test_snapshot_matches_live_swimmers_and_preserves_simulation_state():
    world = World(replace(REEFS["delta"], seed=7001))
    for _ in range(10):
        world.step()
    state = world.rng.getstate()
    poses = _snapshot(world)
    assert poses.shape == (len(world.fish), 12) and poses.dtype == np.float32
    assert (np.diff(poses[:, 5]) > 0).all()
    for pose, fish in zip(poses, world.fish, strict=True):
        np.testing.assert_allclose(
            pose,
            [
                fish.pos.real,
                fish.pos.imag,
                fish.angle,
                fish.stroke,
                fish.kind,
                fish.uid,
                fish.genes.length,
                fish.genes.streamline,
                fish.genes.depth,
                fish.genes.fins,
                fish.genes.tail,
                fish.reserve,
            ],
        )
    assert world.rng.getstate() == state


def test_resume_rejects_stale_or_truncated_recordings(tmp_path):
    path = tmp_path / "stale.npz"
    np.savez_compressed(path, metadata=_metadata(7001))
    with pytest.raises(ValueError, match="Outdated"):
        _read(path, 7002)
    world = World(replace(REEFS["delta"], seed=7001))
    np.savez_compressed(
        path,
        metadata=_metadata(7001),
        frames=_snapshot(world),
        offsets=np.array([0, len(world.fish)], dtype=np.int32),
    )
    with pytest.raises(ValueError, match="Invalid track arrays"):
        _read(path, 7001)
