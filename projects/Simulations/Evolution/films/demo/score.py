"""Frame-timed projector, instrument and underwater cues for the eleven shots."""

from . import CUTS, FPS


def cue(time, kind, gain, pan=0, **params):
    return {"at": time, "kind": kind, "gain": gain, "pan": pan, **params}


def sweep(time, duration, start, end, level, pan=0, shape="swell"):
    return cue(time, "whoosh", level, pan, dur=duration, f0=start, f1=end, shape=shape)


def water(time, kind, seconds, level, pan=0):
    return cue(time, kind, level, pan, dur=seconds, water=True)


def dots(time, dur, n, level=0.079):
    return cue(time, "scatter", level, dur=dur, n=n, spread=1.58)


def shaker(time, duration, count, level=0.08):
    return cue(time, "counting", level, dur=duration, steps=count)


def turn(time, pan=0):
    return water(time - 0.47, "pass", 0.94, 0.163, pan)


def bite(time, pan=0):
    return water(time - 0.016, "plink", 0.39, 0.245, pan)


def bell(time, pan=0):
    return water(time, "glass", 0.25, 0.126, pan)


def sonar(time, level=0.105):
    return water(time, "sonar", 1.58, level)


def opening():
    cuts = [frame / FPS for frame in CUTS]
    events = [
        cue(0.028, "riser", 0.21, dur=cuts[-1] - 0.03),
        sweep(0.135, 1.87, 74, 515, 0.132, [-0.5, 0.25], "rush"),
    ]
    for j, time in enumerate(cuts[:-1]):
        at = max(0.009, time)
        side = 0.19 if j % 2 else -0.19
        events.extend(
            (
                cue(at, "clack", 0.32, side, tone=1.12 if j % 2 else 0.91),
                cue(at + 0.016, "knock", 0.175, -side, pitch=148 + 13 * j),
            )
        )
        if j == 5:
            events.append(cue(at, "typing", 0.148, dur=0.205, keys=5))
        elif j < 4:
            events.append(cue(at + 0.001, "paper", 0.009, side))
    events.extend(
        (
            cue(cuts[-1], "blow", 0.49),
            cue(cuts[-1] + 0.018, "crack", 0.11),
            cue(cuts[-1] + 0.018, "sub", 0.14),
            sweep(1.979, 1.52, 1500, 174, 0.078, [0.24, -0.24], "ebb"),
            sweep(4.09, 0.57, 555, 3300, 0.16, [-0.35, 0.61], "rush"),
            cue(4.6, "paper", 0.057, [-0.77, 0.5]),
            dots(4.61, 0.91, 125, 0.127),
            sweep(5.94, 1.56, 520, 132, 0.12, [-0.7, 0.7]),
            shaker(6.52, 0.83, 26, 0.1),
            *[
                cue(
                    6.97 + 0.086 * i,
                    "tap",
                    0.14,
                    -0.6 + 0.3 * i,
                    pitch=0.74 + 0.086 * i,
                )
                for i in range(5)
            ],
            water(8.67, "pass", 2, 0.195),
            dots(9, 1.45, 64, 0.079),
            cue(10.49, "sub", 0.087),
            water(11.62, "dive", 3.67, 0.24),
            water(13.13, "ambience", 4.87, 0.064),
            water(14.5, "bubbles", 2.5, 0.074, 0.21),
            sweep(14.14, 3.55, 120, 1650, 0.142, [0.25, -0.6]),
            turn(16.99, 0.23),
        )
    )
    return events


def shallows():
    return [
        water(0, "ambience", 18, 0.063),
        water(0.21, "bubbles", 2.67, 0.081, -0.3),
        cue(0.79, "puff", 0.14, -0.37, dur=0.44),
        sweep(2.94, 1.19, 795, 2990, 0.075, 0.22, "rush"),
        bite(4.16, 0.22),
        cue(4.2, "pop", 0.094, -0.3, pitch=1.4),
        turn(5.41, -0.27),
        dots(5.74, 1.34, 34, 0.079),
        sonar(6.68, 0.083),
        water(7.21, "pass", 1.59, 0.104),
        turn(9.92, 0.28),
        cue(10.58, "puff", 0.115, -0.32, dur=0.38),
        water(11.03, "bubbles", 1, 0.068, -0.36),
        bite(12.47, 0.15),
        water(13.25, "dive", 1.52, 0.14),
        water(14.45, "bubbles", 2.16, 0.062, 0.36),
        sweep(15.06, 2.38, 470, 104, 0.154, [0.47, -0.51]),
        turn(17.23, -0.33),
    ]


def blue_water():
    return [
        water(0, "ambience", 19, 0.059),
        water(0.07, "pass", 1.82, 0.12),
        bite(2.41, 0.2),
        water(2.8, "bubbles", 2.21, 0.06, -0.34),
        sonar(4.76, 0.122),
        sweep(5.09, 2.52, 420, 1630, 0.089, [-0.4, 0.28]),
        dots(5.48, 2.37, 36, 0.064),
        bite(8.44, -0.16),
        sweep(8.59, 1.51, 566, 71, 0.189, [0.46, -0.43]),
        cue(9.12, "sub", 0.2),
        water(9.63, "bubbles", 3.51, 0.093, -0.54),
        sonar(12.17, 0.071),
        bite(12.18, 0.21),
        water(12.21, "pass", 2.81, 0.128),
        sweep(14.12, 3.7, 96, 226, 0.124, [-0.53, 0.61]),
        water(16.17, "bubbles", 2.54, 0.064, 0.38),
    ]


def pursuit():
    return [
        water(0, "ambience", 12.93, 0.071),
        cue(0.07, "sub", 0.176),
        turn(0.5, 0.4),
        water(1.67, "bubbles", 1.35, 0.078, -0.43),
        sweep(2.29, 1.89, 1160, 210, 0.117, [0.36, -0.28]),
        cue(4.13, "switch", 0.173),
        cue(4.34, "zip", 0.116, [-0.34, 0.33], dur=0.59, f0=730, f1=2570),
        sonar(5.07, 0.102),
        cue(6.16, "tap", 0.144, 0.41),
        water(6.4, "pass", 1.69, 0.176),
        sweep(7.19, 0.96, 214, 1240, 0.148, [0.39, 0], "rush"),
        water(8.125, "strike", 0.8, 0.43),
        cue(8.14, "crack", 0.263),
        cue(8.17, "sub", 0.207),
        water(8.2, "bubbles", 1.32, 0.132, 0.53),
        *[
            cue(8.8 + i * 3.67 / 13, "knock", 0.085, -0.31, pitch=170 if i % 2 else 204)
            for i in range(13)
        ],
        bell(12.47, -0.3),
        turn(12.99, 0.15),
        sweep(13, 3.89, 170, 714, 0.113, [-0.79, 0.32]),
        cue(13.6, "zip", 0.105, -0.54, dur=0.63),
        cue(14.98, "zip", 0.111, 0.52, dur=0.55, f0=1820, f1=870),
        water(16.2, "pass", 1.84, 0.177),
        shaker(17.48, 0.93, 21, 0.092),
        cue(18.47, "blow", 0.149),
        sweep(18.49, 2.02, 626, 245, 0.13, [-0.72, 0.44]),
    ]


def offspring():
    return [
        water(0, "ambience", 13, 0.067),
        water(0.23, "bubbles", 2.1, 0.059, -0.32),
        water(2.38, "pass", 2.21, 0.138, 0.3),
        shaker(3.74, 0.61, 20),
        bell(4.19, -0.45),
        bell(4.36, 0.45),
        water(5.67, "bubbles", 2.61, 0.047, 0.55),
        sweep(7.86, 2.82, 275, 1668, 0.123, 0, "rush"),
        dots(9.97, 0.91, 42, 0.108),
        water(10.698, "plink", 0.43, 0.31),
        cue(10.73, "sub", 0.16),
        water(10.84, "bubbles", 1.41, 0.105),
        sonar(10.75, 0.106),
        sweep(12.39, 0.67, 460, 1990, 0.11, [-0.48, 0.3]),
        cue(13.01, "paper", 0.051),
        cue(13.58, "puff", 0.15, [0.32, -0.52], dur=0.9),
        cue(14.21, "switch", 0.133, -0.55),
        cue(14.47, "zip", 0.085, [-0.54, 0.33], dur=1.29, f0=1850, f1=800),
        dots(14.88, 2.19, 61, 0.062),
        cue(15.53, "zip", 0.081, [-0.44, 0.45], dur=1.1, f0=945, f1=2130),
        sweep(17.33, 0.96, 315, 1593, 0.122, 0.43, "rush"),
        cue(18.22, "crack", 0.178, 0.38),
        bell(18.24, 0.36),
        water(19.32, "pass", 1.86, 0.137),
        cue(21.33, "knock", 0.151, -0.41, pitch=201),
        sweep(21.36, 2.93, 207, 1225, 0.143, [-0.7, 0.78]),
        shaker(21.37, 2.86, 58, 0.076),
        bell(24.26, 0.66),
    ]


def parallel():
    return [
        water(0, "ambience", 20.95, 0.067),
        water(0.09, "bubbles", 1.79, 0.066, -0.45),
        sweep(1.24, 1.48, 1250, 370, 0.159, [0.76, -0.22]),
        cue(2.81, "switch", 0.177),
        water(3.19, "pass", 1.62, 0.132),
        cue(5.51, "clack", 0.31, 0.53, tone=0.95),
        cue(5.52, "crack", 0.222, 0.34),
        water(5.6, "bubbles", 2.96, 0.122, 0.59),
        sweep(6.06, 3.74, 1264, 123, 0.19, [-0.56, 0.63]),
        water(7.38, "pass", 3.18, 0.19, -0.23),
        cue(10.07, "sub", 0.12),
        sweep(9.39, 5.08, 96, 669, 0.185, [0.52, -0.72]),
        *[
            cue(10.63 + 1.09 * i, "knock", 0.15, -0.29 + 0.17 * i, pitch=118 + 35 * i)
            for i in range(4)
        ],
        dots(10.48, 4.87, 188, 0.083),
        cue(13.69, "riser", 0.178, dur=2.98),
        cue(16.67, "blow", 0.49),
        cue(16.71, "sub", 0.174),
        sonar(16.77, 0.165),
        sweep(16.65, 1.84, 1498, 213, 0.121, [-0.3, 0.28], "ebb"),
        water(17.57, "bubbles", 1.82, 0.042, 0.4),
        sweep(20.37, 1.31, 1080, 171, 0.148, [0.37, -0.69]),
        cue(21.19, "clack", 0.164, -0.47, tone=0.77),
        *[
            cue(
                21.14 + (i + 0.5) * 5.85 / 24,
                "tap",
                0.12,
                -0.56 + i * 0.05,
                pitch=0.88 + (0.18 if i % 4 == 0 else 0),
            )
            for i in range(24)
        ],
        sweep(21.21, 5.89, 157, 1138, 0.143, [-0.73, 0.7]),
        dots(21.21, 5.74, 152, 0.054),
        cue(25.57, "riser", 0.113, dur=1.58),
        water(26.56, "dive", 2.97, 0.213),
        cue(27.15, "sub", 0.21),
        sonar(27.23, 0.131),
        bell(29.13, 0.53),
    ]


def controls():
    return [
        cue(0.32, "paper", 0.055, -0.43),
        cue(0.69, "paper", 0.06, 0.55),
        cue(1.02, "knock", 0.15, -0.49),
        cue(1.42, "knock", 0.15, 0.49, pitch=229),
        sweep(2.99, 0.91, 330, 1820, 0.134, [-0.52, 0.63]),
        cue(3.94, "clack", 0.167, -0.55),
        shaker(4.21, 0.76, 12, 0.123),
        cue(4.69, "clack", 0.158, 0.44),
        dots(4.79, 1.85, 142, 0.09),
        water(7.21, "dive", 2.28, 0.177),
        water(7.95, "ambience", 13.65, 0.063),
        *[bell(8.63 + i * 0.38, (i - 1) * 0.52) for i in range(3)],
        water(9.3, "bubbles", 2.41, 0.065, 0.37),
        turn(12.06),
        cue(12.18, "sub", 0.094),
        sweep(13.17, 2.79, 163, 1054, 0.137, [0.61, -0.47]),
        cue(14.95, "switch", 0.166),
        cue(15.92, "tap", 0.146, -0.52),
        cue(16.31, "switch", 0.174, 0.52),
        water(16.6, "pass", 1.7, 0.112),
        water(18.12, "bubbles", 2.21, 0.077, -0.44),
        sonar(19.03, 0.076),
        sweep(20.34, 1.42, 513, 128, 0.106),
    ]


def majority():
    return [
        dots(0.02, 1.09, 64, 0.09),
        cue(1.31, "tap", 0.172, -0.46),
        sweep(1.64, 1.14, 240, 2463, 0.143, [-0.5, 0]),
        cue(2.8, "sub", 0.172),
        cue(2.91, "zip", 0.1, [-0.54, 0.42], dur=0.95),
        *[
            cue(3.63 + i * 0.74, "knock", 0.18, -0.5 + i * 0.32, pitch=176 + i * 28)
            for i in range(4)
        ],
        sonar(6.24, 0.071),
        sweep(6.95, 0.51, 458, 1989, 0.12, [0.57, -0.41]),
        cue(7.48, "paper", 0.046),
        dots(7.64, 0.76, 64, 0.1),
        *[
            water(s, "pass", 1.87, 0.122, -0.57 + 0.32 * i)
            for i, s in enumerate((8.54, 10.36, 11.86, 13.07))
        ],
        *[
            shaker(t + 1, 1, n, 0.085)
            for t, n in zip((8.54, 10.36, 11.86, 13.07), (36, 15, 8, 5), strict=True)
        ],
        *[
            bell(t, -0.58 + 0.39 * i)
            for i, t in enumerate((10.52, 12.37, 13.87, 15.08))
        ],
        sweep(15.93, 2.13, 1270, 162, 0.131, [0.76, -0.78]),
        dots(16.32, 1.61, 64, 0.08),
        cue(17.87, "clack", 0.146, -0.58),
        sweep(17.8, 4.19, 221, 1205, 0.125, [-0.77, 0.85]),
        dots(17.97, 3.88, 149, 0.058),
        cue(21.98, "knock", 0.17, 0.64),
        *[cue(22.33 + i * 0.23, "paper", 0.05, -0.65 + 0.42 * i) for i in range(4)],
        *[
            cue(
                22.76 + i * 0.23, "clack", 0.162, -0.65 + 0.42 * i, tone=0.94 + i * 0.09
            )
            for i in range(4)
        ],
        cue(23.61, "blow", 0.16),
        sweep(25.56, 2.25, 390, 98, 0.133, [0.31, -0.42]),
    ]


def hunters():
    events = [
        water(0, "ambience", 3.82, 0.073),
        turn(0.59, 0.38),
        cue(0.44, "sub", 0.153),
        water(1.87, "bubbles", 1.63, 0.068),
        sweep(3.19, 0.77, 460, 2123, 0.131, [-0.32, 0.48]),
        cue(7.59, "blow", 0.221),
        bell(13.48, 0.38),
        sonar(18.42, 0.107),
        bell(18.54, -0.24),
        bell(18.72, 0.62),
        sweep(20.14, 1.2, 1167, 204, 0.135, [0.67, -0.37]),
        cue(20.91, "sub", 0.188),
        cue(22.12, "knock", 0.138, pitch=126),
    ]
    for base in (3.87, 10, 15.04):
        events.extend(
            (
                cue(base, "clack", 0.19, -0.4),
                dots(base, 0.81, 32, 0.137),
                water(base, "bubbles", 1.23, 0.092, 0.52),
            )
        )
    for at in (
        6.01,
        7.56,
        *(10.59 + 0.51 * i for i in range(6)),
        *(15.64 + 0.47 * i for i in range(6)),
        *(20.34 + 0.31 * i for i in range(6)),
    ):
        events.append(cue(at, "tap", 0.153, -0.26, pitch=0.88))
    return events


def selection():
    return [
        cue(0.15, "puff", 0.134, -0.5, dur=0.58),
        bell(0.46, -0.44),
        sweep(1.22, 1.94, 1280, 193, 0.147, [0.18, -0.59]),
        dots(1.55, 1.37, 48, 0.09),
        sweep(2.61, 1.61, 443, 1681, 0.112, [-0.65, 0.63]),
        cue(4.22, "switch", 0.136),
        cue(5.37, "sub", 0.134),
        cue(5.81, "zip", 0.089, [-0.56, 0.51], dur=3.12, f0=785, f1=1586),
        dots(6.66, 3.33, 64, 0.06),
        bell(9.94, 0.46),
        cue(11.33, "zip", 0.088, [-0.58, 0.57], dur=3.17, f0=1284, f1=488),
        dots(11.74, 3.02, 64, 0.06),
        bell(14.78, 0.53),
        sweep(15.4, 0.7, 378, 1641, 0.114, [-0.2, 0.43]),
        cue(16.04, "paper", 0.047),
        cue(16.11, "knock", 0.142),
        shaker(16.31, 3.21, 64, 0.083),
        water(16.45, "pass", 1.38, 0.103, -0.42),
        sweep(17.48, 2.93, 731, 155, 0.111, 0.52),
        cue(20.42, "sub", 0.078),
    ]


def coda():
    events = []
    for i, time in enumerate((0.6, 1.24, 1.81, 2.31, 2.77)):
        events.extend(
            (
                water(time - 0.019, "strike", 0.47, 0.228 + 0.022 * i, 0.07 * i),
                cue(time, "clack", 0.136, tone=0.85 + i * 0.09),
            )
        )
    events.extend(
        (
            water(0, "ambience", 5.5, 0.081),
            cue(2.8, "blow", 0.232),
            sweep(3.03, 0.68, 812, 147, 0.163, [0.27, -0.32]),
            cue(3.69, "knock", 0.157, -0.2, pitch=111),
            cue(4.58, "knock", 0.111, -0.22, pitch=93),
            cue(5.41, "sub", 0.218),
            water(5.39, "bubbles", 2.27, 0.113, 0.39),
            dots(5.35, 1.18, 121, 0.068),
            sonar(6.47, 0.058),
            sweep(8.1, 1.34, 107, 747, 0.119, [0.27, -0.42]),
            cue(9.21, "blow", 0.163),
            water(9.22, "ambience", 2.61, 0.054),
            bite(11.11, 0.09),
        )
    )
    return events


SHEETS = (
    opening,
    shallows,
    blue_water,
    pursuit,
    offspring,
    parallel,
    controls,
    majority,
    hunters,
    selection,
    coda,
)
