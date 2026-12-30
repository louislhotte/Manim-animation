"""One continuous stereo effects stem for the four-minute cut."""

from math import pi

import numpy as np
import sfx
from films.demo import ROOT
from films.demo.foley import RATE, render
from films.demo.score import bell, cue, dots, shaker, sonar, sweep, turn, water

SECONDS = 240
OUTPUT = ROOT / "output/recut/effects.wav"


def reef():
    return [
        water(0, "bubbles", 2.4, 0.066, -0.5),
        water(0.75, "pass", 2.32, 0.13, -0.31),
        sweep(1.7, 2.68, 107, 745, 0.1, (-0.65, 0.65)),
        turn(3.24, 0.51),
        cue(3.85, "sub", 0.13),
        water(4.34, "bubbles", 1.65, 0.053, 0.39),
        sonar(4.98, 0.081),
        sweep(7.5, 1.46, 871, 215, 0.09, (0.32, -0.51)),
        dots(8.13, 1.55, 86, 0.055),
        water(9.12, "pass", 1.94, 0.134),
        dots(9.43, 2.16, 76, 0.046),
        sweep(10.73, 2.29, 492, 99, 0.109, (-0.61, 0.59)),
        cue(12.5, "sub", 0.111),
        water(13.93, "dive", 2.78, 0.184),
        water(16.08, "bubbles", 2.6, 0.077, -0.3),
        turn(18.52, 0.28),
        sweep(20.21, 1.02, 570, 2260, 0.067, 0.13, "rush"),
        cue(21.26, "pop", 0.089, -0.12, pitch=1.16),
        turn(23.01, -0.27),
        dots(23.43, 1.12, 31, 0.059),
        sonar(24.395, 0.086),
        water(25.02, "pass", 1.7, 0.105, 0.37),
        turn(28, 0.31),
        water(28.7, "bubbles", 1.23, 0.062, -0.33),
        water(31.19, "dive", 1.63, 0.124),
        water(32.514, "bubbles", 2.44, 0.073, 0.33),
        sweep(32.83, 2.54, 524, 104, 0.125, (0.47, -0.51)),
        turn(35.94, -0.33),
        water(38.45, "bubbles", 2.03, 0.055, -0.29),
        sonar(40.474, 0.111),
        sweep(40.79, 2.72, 383, 1560, 0.072, (0.36, -0.39)),
        dots(41.38, 2.2, 33, 0.042),
        sweep(44.39, 1.5, 527, 67, 0.142, (0.46, -0.43)),
        cue(45.03, "sub", 0.154),
        water(45.55, "bubbles", 3.2, 0.072, -0.44),
        water(48.31, "pass", 2.84, 0.134, 0.31),
        sweep(50.36, 3.48, 96, 238, 0.12, (-0.56, 0.62)),
        water(52.79, "bubbles", 2.18, 0.068, 0.48),
        turn(55.01, 0.43),
        sweep(56.82, 2.03, 1140, 211, 0.107, (0.36, -0.23)),
        cue(58.801, "switch", 0.14),
        sonar(59.377, 0.092),
        cue(60.927, "tap", 0.106, 0.37),
        water(61.13, "pass", 1.78, 0.167),
        sweep(62.03, 0.97, 198, 1294, 0.123, (0.42, 0), "rush"),
        water(62.994, "strike", 0.76, 0.312),
        cue(63.03, "sub", 0.147),
        water(63.09, "bubbles", 1.51, 0.095, 0.48),
        *[
            cue(68 - i * 4.237875 / 13, "knock", 0.072, -0.4, pitch=174)
            for i in range(1, 14)
        ],
        *[
            water(t - 0.006, "plink", 0.39, 0.207, pan)
            for t, pan in (
                (21.229, 0.04),
                (30.504, 0.34),
                (38.039, 0.28),
                (44.313, -0.17),
                (48.259, 0.35),
            )
        ],
    ]


def family():
    return [
        sweep(67.59, 3.72, 148, 746, 0.1, (-0.72, 0.38)),
        water(69.54, "pass", 2.31, 0.118, -0.28),
        turn(72, 0.38),
        sweep(72.04, 1.93, 231, 1738, 0.106, (-0.54, 0.72)),
        shaker(72.16, 1.71, 23, 0.066),
        cue(73.72, "knock", 0.122, 0.48),
        water(75.69, "bubbles", 2.32, 0.069, -0.29),
        water(77.81, "pass", 2.75, 0.124, 0.37),
        shaker(81.05, 0.79, 24, 0.072),
        bell(81.73, -0.51),
        bell(81.92, 0.51),
        water(82.57, "bubbles", 2.63, 0.058, -0.42),
        sweep(85.97, 2.42, 243, 1632, 0.107, 0, "rush"),
        dots(86.32, 2.05, 45, 0.073),
        water(88.394, "plink", 0.42, 0.238),
        cue(88.41, "sub", 0.144),
        water(88.51, "bubbles", 1.47, 0.097),
        sonar(88.52, 0.079),
        sweep(89.63, 1.33, 482, 1832, 0.081, (0.4, -0.38)),
        cue(91.07, "switch", 0.121, -0.49),
        sweep(91.15, 1.44, 1341, 514, 0.077, (-0.49, 0.4)),
        dots(91.63, 2.27, 49, 0.046),
        sweep(92.58, 1.34, 533, 1491, 0.071, (-0.52, 0.39)),
        sweep(95.07, 1.06, 308, 1658, 0.076, 0.38, "rush"),
        bell(96.2, 0.37),
        cue(96.203, "crack", 0.115, 0.37),
        water(97.02, "pass", 2.5, 0.126, 0.17),
    ]


def experiments():
    return [
        sweep(99.43, 2.97, 1092, 127, 0.108, (0.42, -0.52)),
        water(100.38, "bubbles", 2.63, 0.076, -0.45),
        water(103.76, "pass", 2.31, 0.137, 0.42),
        sweep(105.41, 2.56, 1288, 311, 0.109, (-0.38, 0.29)),
        bell(107.29, -0.43),
        cue(108.02, "switch", 0.154),
        sweep(109.26, 1.46, 234, 921, 0.09, (-0.54, 0.58)),
        water(110.42, "bubbles", 2.2, 0.069, 0.51),
        water(112.594, "strike", 0.62, 0.179, -0.62),
        water(112.594, "strike", 0.62, 0.179, 0.62),
        cue(114, "clack", 0.194, 0.54),
        water(114.1, "bubbles", 1.85, 0.077, 0.62),
        sweep(114.48, 5.72, 1018, 85, 0.139, (0.56, -0.31)),
        dots(115.36, 4.73, 164, 0.069),
        cue(117.75, "riser", 0.108, dur=2.45),
        cue(120.2, "blow", 0.217),
        sonar(120.26, 0.108),
        sweep(121.48, 4.82, 164, 1154, 0.103, (-0.61, 0.65)),
        shaker(121.58, 4.71, 49, 0.061),
        *[cue(122.76 + i * 0.72, "knock", 0.139, -0.5 + 0.33 * i) for i in range(4)],
        dots(128.16, 0.97, 64, 0.066),
        sweep(128.9, 2.71, 820, 163, 0.111, (0.37, -0.47)),
        *[
            bell(at, pan)
            for at, pan in (
                (131.4, -0.6),
                (132.54, -0.17),
                (134.24, 0.19),
                (135.95, 0.49),
            )
        ],
        cue(137.63, "knock", 0.151, 0.72, pitch=121),
        sweep(140.02, 2.3, 1082, 153, 0.092, (0.57, -0.45)),
        dots(141.88, 2.13, 64, 0.071),
        water(142.54, "bubbles", 2.59, 0.063, 0.22),
        sonar(144.07, 0.076),
        water(146.03, "pass", 2.73, 0.151, -0.28),
        shaker(148.27, 2.93, 37, 0.056),
        sweep(148.71, 2.94, 841, 92, 0.084),
    ]


def coves():
    return [
        turn(152.92, -0.48),
        turn(153.21, 0.46),
        *[cue(153.81 + i, "knock", 0.082, pitch=161) for i in range(5)],
        water(155.12, "bubbles", 2.86, 0.059, 0.44),
        sweep(158.38, 1.64, 356, 1314, 0.092, (0.47, -0.53)),
        shaker(159.52, 1.19, 12, 0.109),
        dots(159.94, 1.62, 140, 0.053),
        water(161.54, "pass", 2.07, 0.088, 0.34),
        water(163.63, "bubbles", 1.91, 0.049, -0.48),
        sweep(165.48, 1.53, 161, 1305, 0.13, (-0.61, 0.67)),
        *[
            water(166.64 + i * 0.088, "glass", 0.23, 0.064, -0.25 + 0.18 * i)
            for i in range(6)
        ],
        water(167.05, "bubbles", 2.43, 0.058, 0.33),
        *[cue(at, "switch", 0.131, -0.57) for at in (171.13, 177.12, 182.09)],
        sweep(172.15, 2.47, 970, 95, 0.104, (0.43, -0.25)),
        cue(174.65, "sub", 0.118),
        dots(177.19, 0.76, 24, 0.058),
        water(178.01, "pass", 2.07, 0.121, 0.36),
        bell(180.03, -0.51),
        dots(182.21, 0.54, 21, 0.063),
        sweep(182.84, 2.9, 187, 791, 0.086, (-0.51, 0.53)),
        sonar(185.97, 0.095),
        bell(185.98, -0.17),
        bell(186.05, 0.58),
        cue(186.72, "knock", 0.129, 0.44, pitch=121),
        sweep(188.85, 1.34, 912, 134, 0.126, (0.6, -0.51)),
        cue(190.16, "sub", 0.139),
        dots(190.36, 0.94, 48, 0.052),
        water(191.4, "bubbles", 2.84, 0.054, -0.37),
        sweep(193.96, 2.53, 483, 91, 0.095, (0.42, -0.24)),
    ]


def inheritance():
    return [
        turn(196.7, 0.17),
        water(198.61, "bubbles", 2.24, 0.059, -0.43),
        sweep(201.12, 1.74, 1241, 173, 0.094, (0.31, -0.55)),
        dots(201.53, 1.3, 48, 0.056),
        sweep(202.95, 1.62, 354, 1398, 0.089, (-0.66, 0.63)),
        cue(204.57, "switch", 0.122),
        water(205.13, "pass", 1.8, 0.104, -0.42),
        sweep(207.57, 2.04, 953, 185, 0.108, (0.67, -0.47)),
        cue(209.35, "tap", 0.169, -0.5),
        sweep(209.42, 4.85, 244, 1095, 0.068, (-0.59, 0.57)),
        dots(209.85, 4.29, 61, 0.043),
        bell(214.34, 0.4),
        sweep(215.55, 1.43, 1143, 328, 0.092),
        *[
            cue(216.53 + i * 0.033, "tick", 0.047, i / 42 - 0.75, f=2560)
            for i in range(64)
        ],
        water(218.21, "bubbles", 2.51, 0.058, 0.36),
        sweep(221.6, 1.54, 1575, 216, 0.084, (0.38, -0.41)),
        dots(222.1, 0.84, 48, 0.054),
        sonar(223.11, 0.089),
        sweep(223.67, 2.23, 241, 988, 0.071, (-0.59, 0.61)),
        dots(224.09, 1.88, 123, 0.048),
        water(226.31, "pass", 1.84, 0.127, 0.12),
    ]


def last_hunt():
    return [
        *[
            water(at - 0.006, "strike", 0.47, 0.21 + 0.016 * i, 0.045 * i)
            for i, at in enumerate((228.6, 229.24, 229.81, 230.31, 230.77))
        ],
        cue(230.81, "blow", 0.14),
        sweep(231.04, 0.68, 788, 126, 0.116, (0.27, -0.32)),
        cue(231.69, "knock", 0.145, -0.12, pitch=114),
        cue(232.58, "knock", 0.108, -0.12, pitch=96),
        cue(233.41, "sub", 0.184),
        water(233.42, "bubbles", 2.19, 0.079, 0.39),
        dots(233.44, 1.23, 116, 0.046),
        sweep(236.84, 1.17, 118, 674, 0.078, (0.29, -0.32)),
        cue(238, "blow", 0.143),
        water(238.08, "bubbles", 1.42, 0.043, 0.35),
    ]


def currents(mix):
    overlap = 2 * RATE
    fade = np.sin(np.linspace(0, pi / 2, overlap))
    for start in range(0, SECONDS, 20):
        duration = min(22, SECONDS - start)
        pcm = render("ambience", duration, 8000 + start)
        if start:
            pcm[:, :overlap] *= fade
        if start + duration < SECONDS:
            pcm[:, -overlap:] *= fade[::-1]
        i = start * RATE
        mix[:, i : i + pcm.shape[1]] += pcm
    at, gain = zip(
        (0, 0.078),
        (10, 0.061),
        (16, 0.092),
        (55, 0.084),
        (59, 0.042),
        (63, 0.080),
        (75, 0.063),
        (89, 0.078),
        (99, 0.059),
        (111, 0.079),
        (121, 0.060),
        (195, 0.062),
        (207, 0.059),
        (227, 0.084),
        (232, 0.054),
        (235, 0.029),
        (239, 0.045),
        strict=True,
    )
    mix *= np.interp(np.arange(mix.shape[1]), np.array(at) * RATE, gain)


def mixdown():
    if RATE != sfx.RATE:
        raise ValueError("Incompatible effects sample rates")
    events = reef() + family() + experiments() + coves() + inheritance() + last_hunt()
    if any(not 0 <= event["at"] < SECONDS for event in events):
        raise ValueError("An effect falls outside the cut")
    mix = np.zeros((2, SECONDS * RATE), dtype=np.float32)
    currents(mix)
    for offset in range(0, SECONDS, 30):
        bed = sfx.Bed(38)
        for i, event in enumerate(events):
            at = event["at"] - offset
            if not 0 <= at < 30:
                continue
            if event.get("water"):
                pcm = render(event["kind"], event["dur"], 37000 + i)
                pan = event["pan"]
                pcm *= np.sqrt([[1 - pan], [1 + pan]]) * event["gain"]
                start = round(at * RATE)
                bed.dry[:, start : start + pcm.shape[1]] += pcm
            else:
                sfx.play_event(bed, event, at)
        start = offset * RATE
        end = min(start + bed.n, mix.shape[1])
        bed.dry += sfx.room(bed.send, seed=1710 + offset)
        mix[:, start:end] += bed.dry[:, : end - start]
    fade = np.sin(np.linspace(0, pi / 2, RATE)) ** 2
    mix[:, -RATE:] *= fade[::-1]
    print(f"{len(events)} effects over {SECONDS} seconds", flush=True)
    return sfx.master(mix, lufs=-19.4, ceiling=0.46)


def main():
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    sfx.save(OUTPUT, mixdown())
    print(OUTPUT)


if __name__ == "__main__":
    main()
