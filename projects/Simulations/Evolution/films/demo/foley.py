"""Seeded stereo water effects for 48 kHz timelines."""

from math import ceil, isfinite, pi, tau

import numpy as np

RATE = 48_000


def _noise(rng, n, low, high, width):
    """Overlap independent pressure fields with equal-power crossfades."""
    block = min(65536, max(4096, 1 << (n - 1).bit_length()))
    hz = np.fft.rfftfreq(block, 1 / RATE)
    shape = hz**2 / np.sqrt((low**4 + hz**4) * (1 + (hz / high) ** 6))
    shape *= block / (2 * np.sqrt(np.sum(shape**2)))
    out = np.zeros((2, n))
    overlap = block // 8
    phase = np.linspace(0, pi / 2, overlap)
    for start in range(0, n, block - overlap):
        bins = rng.standard_normal((2, shape.size)) + 1j * rng.standard_normal(
            (2, shape.size)
        )
        mid, side = np.fft.irfft(bins * shape)
        stereo = np.array([mid + width * side, mid - width * side])
        count = min(n - start, block)
        if start:
            k = min(overlap, count)
            out[:, start : start + k] *= np.cos(phase[:k])
            stereo[:, :k] *= np.sin(phase[:k])
        out[:, start : start + count] += stereo[:, :count]
        if start + count == n:
            break
    return out


def _flow(rng, n, rate):
    points = 1 + ceil(n / RATE * rate)
    return np.interp(
        np.arange(n), np.linspace(0, n, points), rng.uniform(0.52, 1.0, points)
    )


def _bubble(out, rng, at, radius_mm, gain, spread=0.36):
    """A newly trapped air pocket contracts, raising its resonance as it decays."""
    start = round(at * RATE)
    frequency = 3260 / radius_mm
    decay = (0.003 + 6.4 / frequency) * rng.uniform(0.65, 1.12)
    count = min(round(7 * decay * RATE), out.shape[1] - start)
    if count <= 0:
        return
    t = np.arange(count) / RATE
    bend = rng.uniform(0.14, 0.39)
    phase = tau * frequency * (t + bend * (t + decay * np.expm1(-t / decay)))
    tone = np.sin(phase) + 0.21 * np.sin(1.86 * phase + 1.1) * np.exp(-3 * t / decay)
    tone += 0.07 * rng.standard_normal(count) * np.exp(-9 * t / decay)
    tone *= gain * np.exp(-t / decay) * -np.expm1(-t * frequency * 1.85)
    side = rng.uniform(-spread, spread)
    out[0, start : start + count] += tone * (1 + side)
    out[1, start : start + count] += tone * (1 - side)


def _foam(out, rng, start, duration, rate, gain):
    """Each larger pocket breaks into a small, irregular trail of satellites."""
    for i in range(ceil(duration * rate)):
        u = (i + rng.uniform(0.03, 0.95)) / (duration * rate)
        if u >= 1:
            break
        at = start + duration * u
        radius = rng.uniform(3.0, 12.5) * (1 - 0.42 * u)
        strength = gain * rng.uniform(0.4, 1) * (1 - u**3)
        _bubble(out, rng, at, radius, strength)
        for _ in range(rng.integers(2, 6)):
            _bubble(
                out,
                rng,
                at + rng.exponential(0.019),
                rng.uniform(0.85, 3.8),
                strength * rng.uniform(0.13, 0.48),
                0.63,
            )


def _spray(out, rng, start, duration, density, gain):
    for at in rng.uniform(start, start + duration, ceil(duration * density)):
        _bubble(out, rng, at, rng.uniform(0.68, 2.2), rng.uniform(0.22, 1) * gain, 0.74)


def _reflection(out, rng):
    """Short, scattered returns from the surface and nearby rock."""
    dry = out.mean(axis=0)
    for channel in out:
        for i in range(14):
            delay = round(RATE * rng.uniform(0.003, 0.009) * (1 + i))
            if delay < len(channel):
                level = (
                    (-1) ** i
                    * rng.uniform(0.09, 0.19)
                    * np.exp(-delay / (RATE * 0.043))
                )
                channel[delay:] += dry[:-delay] * level


def _bubbles(rng, n):
    u = np.arange(n) / n
    out = _noise(rng, n, 135, 530, 0.33) * 0.076
    out += _noise(rng, n, 720, 3740, 0.68) * 0.024
    out *= _flow(rng, n, 15) * (1 - u**3)
    _foam(out, rng, 0, n / RATE, 16, 0.71)
    return out


def _plink(rng, n):
    t = np.arange(n) / RATE
    out = _noise(rng, n, 1500, 6900, 0.34) * (0.125 * np.exp(-515 * t))
    out += _noise(rng, n, 370, 1400, 0.5) * (0.058 * np.exp(-58 * t))
    _bubble(out, rng, 0.001, rng.uniform(5.4, 6.8), 0.5, 0.04)
    _bubble(out, rng, 0.004, rng.uniform(1.7, 2.8), 0.99, 0.08)
    _bubble(out, rng, 0.015, rng.uniform(0.8, 1.4), 0.23)
    return out


def _swim_pass(rng, n):
    u = np.arange(n) / n
    offset = u - 0.48
    pressure = 1 / (1 + (offset / 0.15) ** 2)
    beats = 0.72 + 0.28 * np.cos(tau * (4.5 * offset - 1.8 * offset**2))
    out = _noise(rng, n, 57, 224, 0.16) * pressure
    out += _noise(rng, n, 290, 1140, 0.42) * (
        0.76 * beats * np.exp(-np.square((offset + 0.042) / 0.19))
    )
    out += _noise(rng, n, 1030, 3850, 0.68) * (
        0.43 * np.exp(-np.square(offset / 0.085))
    )
    wake = np.exp(-np.square((offset - 0.16) / 0.18))
    out += _noise(rng, n, 112, 618, 0.58) * (0.49 * beats * wake)
    out *= 0.4 + 0.6 * _flow(rng, n, 26)
    fins = np.exp(-np.square(offset / 0.034)) + 0.52 * np.exp(
        -np.square((offset - 0.104) / 0.048)
    )
    out += _noise(rng, n, 470, 2010, 0.38) * (0.34 * fins)
    _foam(out, rng, 0.48 * n / RATE, 0.45 * n / RATE, 21, 0.38)
    _spray(out, rng, 0.41 * n / RATE, 0.21 * n / RATE, 176, 0.22)
    return out


def _strike(rng, n):
    t = np.arange(n) / RATE
    snap = np.exp(-304 * t) + 0.83 * np.exp(-abs(t - 0.0058) * 1120)
    snap += 0.47 * np.exp(-abs(t - 0.0133) * 1170)
    out = _noise(rng, n, 1950, 8750, 0.17) * (0.45 * snap)
    out += _noise(rng, n, 690, 3110, 0.31) * (0.29 * np.exp(-87 * t))
    out += _noise(rng, n, 77, 359, 0.32) * (0.34 * np.exp(-16 * t))
    phase = tau * (67 * t - 1.82 * np.expm1(-95 * t))
    out += 0.83 * np.sin(phase) * np.exp(-24 * t)
    out += 0.28 * np.sin(2.42 * phase) * np.exp(-43 * t)
    _bubble(out, rng, 0.008, rng.uniform(4.0, 6.5), 0.41, 0.1)
    _foam(out, rng, 0.018, 0.18, 30, 0.19)
    _spray(out, rng, 0.003, 0.034, 440, 0.26)
    return out


def _dive(rng, n):
    u = np.arange(n) / n
    crossing = u - 0.22
    spray = np.exp(-np.square((crossing + 0.04) / 0.126)) / (1 + np.exp(145 * crossing))
    out = _noise(rng, n, 340, 6200, 0.60) * (0.47 * spray * _flow(rng, n, 34))
    out += _noise(rng, n, 92, 580, 0.42) * (0.91 * np.exp(-np.square(crossing / 0.084)))
    deep = np.exp(-np.square((crossing - 0.128) / 0.334))
    out += _noise(rng, n, 33, 166, 0.14) * (0.96 * deep)
    out += _noise(rng, n, 140, 740, 0.61) * (0.42 * deep * _flow(rng, n, 10))
    _foam(out, rng, 0.21 * n / RATE, 0.63 * n / RATE, 24, 1.22)
    _spray(out, rng, 0.13 * n / RATE, 0.13 * n / RATE, 270, 0.55)
    return out


def _ambience(rng, n):
    out = _noise(rng, n, 38, 174, 0.26) * _flow(rng, n, 0.32)
    out += _noise(rng, n, 123, 830, 0.54) * (0.53 * _flow(rng, n, 0.76))
    out += _noise(rng, n, 880, 4890, 0.86) * (0.108 * _flow(rng, n, 1.8))
    _foam(out, rng, 0, n / RATE, 1.6, 0.38)
    _spray(out, rng, 0, n / RATE, 8, 0.16)
    return out


def _sonar(rng, n):
    """One locator pulse, its reflected wavefront, and a diffuse stereo tail."""
    t = np.arange(min(round(0.234 * RATE), n)) / RATE
    phase = tau * rng.uniform(1070, 1085) * t - 0.42 * np.expm1(-160 * t)
    pulse = np.sin(phase) + 0.071 * np.sin(2.08 * phase) * np.exp(-51 * t)
    pulse *= -np.expm1(-680 * t) * np.exp(-np.maximum(t - 0.028, 0) / 0.019)
    out = np.zeros((2, n))
    out[:, : len(t)] = pulse
    returns = ((0.016, -0.13), (0.218, 0.24), (0.413, -0.068), (0.677, 0.026))
    for channel in out:
        taps = [(at + rng.uniform(-0.00013, 0.00013), level) for at, level in returns]
        taps.extend(
            (at, rng.normal(0, 0.033) * np.exp(-at / 0.29))
            for at in rng.uniform(0.014, 1.16, 136)
        )
        for at, level in taps:
            start = round(at * RATE)
            if start < n:
                channel[start : start + len(t)] += level * pulse[: n - start]
    return out


def _glass(rng, n):
    t = np.arange(n) / RATE
    out = _noise(rng, n, 1850, 7240, 0.32) * (0.23 * np.exp(-510 * t))
    out += _noise(rng, n, 209, 598, 0.14) * (0.18 * np.exp(-90 * t))
    for hz, gain, decay in (
        (924, 0.53, 38),
        (1634, 0.37, 45),
        (2861, 0.21, 66),
        (4209, 0.16, 96),
    ):
        phase = tau * rng.uniform(0.988, 1.012) * hz * t
        out += gain * np.sin(phase) * np.exp(-decay * t)
    return out


_EFFECTS = {
    "bubbles": _bubbles,
    "plink": _plink,
    "pass": _swim_pass,
    "strike": _strike,
    "dive": _dive,
    "ambience": _ambience,
    "glass": _glass,
    "sonar": _sonar,
}


def _fade_in(out, duration):
    count = min(out.shape[1] // 3, round(duration * RATE))
    out[:, :count] *= np.sin(np.linspace(0, pi / 2, count)) ** 2


def render(kind: str, seconds: float, seed: int = 17) -> np.ndarray:
    """Return channel-first stereo at 48 kHz and 0.85 peak, with silent endpoints."""
    if kind not in _EFFECTS:
        raise ValueError(f"Unknown water effect {kind!r}")
    if not isfinite(seconds) or seconds < 0.01:
        raise ValueError("Duration must be finite and at least 0.01 seconds")
    rng = np.random.default_rng(int(seed) % 2**64)
    n = round(seconds * RATE)
    out = _EFFECTS[kind](rng, n)
    attack, release = {
        "ambience": (0.24, 0.33),
        "dive": (0.06, 0.16),
        "pass": (0.025, 0.056),
        "bubbles": (0.018, 0.04),
    }.get(kind, (0.0007, 0.022))
    _fade_in(out, attack)
    if kind in {"plink", "strike", "glass", "bubbles"}:
        _reflection(out, rng)
    _fade_in(out[:, ::-1], release)
    out *= 0.85 / np.max(np.abs(out))
    return out
