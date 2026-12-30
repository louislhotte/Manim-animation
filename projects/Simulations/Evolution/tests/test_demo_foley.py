import numpy as np
import pytest
from films.demo.foley import RATE, render


@pytest.mark.parametrize(
    "kind", ["dive", "ambience", "bubbles", "plink", "pass", "strike", "glass", "sonar"]
)
def test_stereo_replay_is_seeded_and_has_silent_boundaries(kind):
    duration = 0.1637
    a = render(kind, duration, seed=3)
    b = render(kind, duration, seed=4)
    assert a.shape == (2, round(duration * 48_000))
    assert np.abs(a).max() == pytest.approx(0.85)
    assert not a[:, [0, -1]].any()
    assert not np.array_equal(a[0], a[1])
    assert not np.array_equal(a, b)
    np.testing.assert_array_equal(a, render(kind, duration, seed=3))


def test_sonar_has_a_quieter_reflection_then_falls_silent():
    signal = render("sonar", 1.5)

    def peak(start, stop):
        return np.abs(signal[:, round(start * RATE) : round(stop * RATE)]).max()

    assert peak(0, 0.05) > peak(0.218, 0.25) > peak(0.8, 1.2) > 0
    assert peak(1.4, 1.5) == 0


@pytest.mark.parametrize(("kind", "center"), [("pass", 0.48), ("dive", 0.22)])
def test_water_swells_peak_near_the_sync_point(kind, center):
    signal = render(kind, 2)
    power = np.mean(signal.reshape(2, 20, -1) ** 2, axis=(0, 2))
    peak_time = (np.argmax(power) + 0.5) / len(power)
    assert abs(peak_time - center) < 0.1


@pytest.mark.parametrize("duration", [-1, 0, np.inf, np.nan])
def test_unrenderable_duration_is_rejected(duration):
    with pytest.raises(ValueError):
        render("pass", duration)


def test_unknown_effect_is_rejected():
    with pytest.raises(ValueError):
        render("missing", 1)
