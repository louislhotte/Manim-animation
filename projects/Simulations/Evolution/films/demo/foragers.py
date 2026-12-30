"""Close-ups of the four feeding strategies on the default reef."""

from math import sin

from evolution import constants as c
from films.predators.camera import ramp

from .kelp import Kelp
from .layout import PEARL, circle, ease, fade, linger, mix, ripple, word
from .reef import Reef, heading_line, nameplate


class Shallows:
    def __init__(self):
        self.meal = Reef()
        self.school = Reef()
        self.ember = Reef()
        self.kelp = Kelp()

    def __call__(self, t):
        if t < 5.43:
            cam = self.meal
            cam.seek(ramp(t, [(0, 29.9), (3.1, 31.2), (4.16, 32), (5.43, 32.62)]))
            zoom = mix(11.25, 17.4, ease(t, 0, 4.32))
            pos = mix(1320, 1000, ease(t, 2.7, 4.5))
            frame = cam.feed(t, 6, 4.16, 1580.116824 + 233.305612j, "algae", zoom, pos)
            nameplate(frame, 0, t, 3.54, "Algae")
            fade(frame, 1 - ease(t, 0, 0.4))
        elif t < 9.91:
            cam = self.school
            cam.seek(ramp(t, [(5.43, 5.55), (6.92, 6.7), (7.7, 6.85), (9.91, 8.48)]))
            cam.focus_on(cam.pos(195), mix(9.1, 3.7, ease(t, 5.43, 8.94)))
            school = [
                f.uid
                for f in cam.world.fish
                if f.kind == 0 and abs(cam.pos(f.uid) - cam.pos(195)) < c.SCHOOL_RADIUS
            ]
            frame = cam.image(t, school, 0.36)
            center = cam.xy(195)
            strength = linger(t, 5.69, 9.52, 0.62)
            for uid in school:
                if uid == 195:
                    continue
                end = cam.xy(uid)
                for step in range(3, 13):
                    f = step / 16
                    circle(
                        frame,
                        (mix(center[0], end[0], f), mix(center[1], end[1], f)),
                        1.65 * strength,
                        "#8bf1dc",
                    )
            ripple(frame, center, t - 6.68, 326, "#b5ffe4", 1.33)
        elif t < 13.54:
            cam = self.ember
            cam.seek(ramp(t, [(9.91, 1.19), (12.47, 2.9), (13.54, 3.46)]))
            frame = cam.feed(
                t,
                154,
                12.47,
                1811.694621 + 917.349370j,
                "algae",
                13.65 + 1.8 * ease(t, 10, 12.5),
                1215,
            )
            nameplate(frame, 4, t - 9.91, 3.46, "Algae")
        else:
            cam = self.ember
            cam.seek(31.3 + 0.92 * (t - 13.54))
            focus = cam.pos(157)
            cam.focus_on(focus, mix(4.5, 10, ease(t, 13.55, 17.92)), 998, 530)
            frame = cam.image(t, (157,), 0.24, front=1.1)
            self.kelp.draw(frame, t - 13.54)
            f = cam.world.pedigree[157]
            if (
                not cam.world.fits_kelp(f, focus)
                or focus.real >= c.SHALLOWS * cam.world.width
            ):
                raise ValueError("Selected Ember has left cover")
            x, y = cam.xy(157)
            ripple(frame, (x, y), t - 14.4, 228, "#eaffbd", 1.52)
            fade(frame, ease(t, 17.51, 18))
        return frame


class BlueWater:
    def __init__(self):
        self.oracle = Reef()
        self.baleen = Reef()

    def __call__(self, t):
        if t < 9.1:
            cam = self.oracle
            cam.seek(
                ramp(
                    t,
                    [
                        (0, 119.16),
                        (2.41, 120.9),
                        (4.75, 125.8),
                        (7.9, 128.8),
                        (8.44, 129.1),
                        (9.1, 129.45),
                    ],
                )
            )
            first = 1485.417831 + 914.446258j
            second = 1502.19 + 889.77j
            zoom = mix(10.3, 5.5, ease(t, 2, 4.8)) + 3 * ease(t, 6.3, 8.6)
            focus = mix(cam.pos(292), first, 0.38 * linger(t, 2, 8.1, 1.93))
            cam.focus_on(focus, zoom, mix(1300, 960, ease(t, 2.1, 4.9)))
            frame = cam.image(
                t, (292,), 0.35, targets=((first, "algae"),) if t < 2.41 else ()
            )
            cam.flash(first, t, 2.41, 137, 292)
            cam.flash(second, t, 8.44, 157, 1291)
            nameplate(frame, 3, t, 3.77, "Algae")
            opacity = linger(t, 3.18, 7.99, 0.53)
            if opacity:
                x, y = cam.tank.screen(first)
                for i in range(3):
                    age = (t - 3.18 + i * 0.47) % 1.41
                    ripple(frame, (x, y), age, 76, "#dbb9fb", 1.41)
                circle(frame, (x, y), 6 * opacity, "#f1cfff")
                word(frame, "Last bite", x, y + 97, 36, "italic", PEARL, opacity)
                if cam.world.pedigree[292].action == "Recalling":
                    heading_line(
                        frame, cam.xy(292), (x, y), ease(t, 4.82, 5.57), "#d0a8ff"
                    )
            fade(frame, 1 - ease(t, 0, 0.45))
        else:
            cam = self.baleen
            cam.seek(ramp(t, [(9.1, 87.29), (12.18, 89.4), (14, 90.13), (19, 93.86)]))
            zoom = 6.6 + 4.45 * ease(t, 9.1, 14.4) - 6.4 * ease(t, 15.2, 19)
            x = 1200 + 80 * sin(t * 0.71) - 275 * ease(t, 11.5, 15)
            frame = cam.feed(
                t,
                395,
                12.18,
                1701.940821 + 851.303124j,
                "plankton",
                zoom,
                x,
                638 - 110 * ease(t, 11, 13),
            )
            nameplate(frame, 2, t - 9.1, 4.32, "Plankton")
            fade(frame, ease(t, 18.55, 19))
        return frame
