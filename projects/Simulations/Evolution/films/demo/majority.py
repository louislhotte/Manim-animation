"""Translate the recorded population histories into majorities and durations."""

from math import cos, pi, sin

import pygame
from evolution import constants as c

from . import SIZE
from .counts import SEED, TIMES, final_counts
from .layout import (
    DARK,
    GOLD,
    INK,
    MUTE,
    NIGHT,
    PAPER,
    PEARL,
    color,
    ease,
    fade,
    fish,
    ground,
    linger,
    mix,
    swoop,
    word,
)
from .opening import crop, engraving
from .parallel import SLOTS, grid, history_chart
from .plates import EYES
from .tracks import END, references

KINDS = (0, 3, 4, 2)
ARRIVE = (8.53, 10.36, 11.86, 13.07)


def victories():
    result = {}
    for seed, rows in references().items():
        winner = rows[END]["dominant"]
        if not winner or any(
            r["dominant"] != winner for t, r in rows.items() if t > 2700
        ):
            raise ValueError(f"No sustained majority on {seed}")
        result[seed] = c.NAMES.index(winner)
    return {k: [s for s in SLOTS if result[s] == k] for k in KINDS}


def clock(second):
    return f"{second // 60:02}:{second % 60:02}"


def censuses(frame, t):
    frame.blit(ground(False), (0, 0))
    word(frame, f"Reef {SEED}", 960, 119, 78, "display", PEARL)
    top = 282
    h = 540
    threshold = top + h // 2
    word(frame, "50%", 238, threshold, 40, "book", GOLD, anchor="midright")
    for j, (second, counts) in enumerate(zip(TIMES, final_counts(), strict=True)):
        start = 3.12 + j * 0.74
        rise_t = ease(t, start, start + 0.85)
        x = 473 + 357 * j
        share = counts[0] / sum(counts)
        pygame.draw.rect(frame, "#172832", (x - 89, top, 178, h))
        if rise_t:
            height = round(rise_t * h)
            boundary = round(share * height)
            pygame.draw.rect(
                frame, c.COLORS[2], (x - 89, top + h - height, 178, height - boundary)
            )
            pygame.draw.rect(
                frame, c.COLORS[0], (x - 89, top + h - boundary, 178, boundary)
            )
            if rise_t > 0.86:
                a = (rise_t - 0.86) / 0.14
                word(frame, f"{share:.0%}", x, top + h - 74, 56, "book", INK, a)
        word(frame, clock(second), x, 918, 41, "mono", PEARL, rise_t)
    span = ease(t, 2.77, 3.98)
    for x in range(282, 282 + round(1440 * span), 22):
        pygame.draw.line(frame, GOLD, (x, threshold), (x + 12, threshold), 3)
    for k, x in ((0, 755), (2, 1075)):
        fish(frame, k, x, 213, 74, t)
        word(frame, c.NAMES[k], x + 64, 213, 42, "book", c.COLORS[k], anchor="midleft")


def gallery(frame, t):
    for j, k in enumerate(KINDS):
        local = t - 22.15 - 0.23 * j
        reveal = ease(local, 0, 0.98)
        if not reveal:
            continue
        x = 480 * j
        ex, ey = EYES[k]
        ey += 99 if k == 3 else 15
        ey += 51 * sin(0.9 * local)
        ex += (37 if k == 4 else -37) * cos(local * 0.71)
        panel = crop(engraving(k), (480, 1080), (ex, ey), 1.57 + 0.061 * local)
        h = round(reveal * 1080)
        if not h:
            continue
        y = 0 if j % 2 else 1080 - h
        frame.blit(panel, (x, y), (0, 1080 - h - y, 480, h))
        if j:
            pygame.draw.line(frame, NIGHT, (x, y), (x, y + h), 4)
    fade(frame, ease(t, 27.23, 28))


class Majority:
    def __init__(self):
        self.frame = pygame.Surface(SIZE)
        self.groups = victories()
        self.histories = [history_chart(seed) for seed in SLOTS]
        self.focus = SLOTS.index(SEED)
        self.ranks = {s: i for i, s in enumerate(SLOTS)}

    def find(self, t):
        out = self.frame
        out.blit(ground(False), (0, 0))
        f = ease(t, 1.58, 2.82)
        spotlight = ease(t, 0.83, 1.8)
        target = grid(self.focus).center
        for slot, img in enumerate(self.histories):
            rect = grid(slot)
            scale = 1 + 3.1 * f
            center = (
                round(mix(rect.centerx, 960, f) + (rect.centerx - target[0]) * 4.1 * f),
                round(mix(rect.centery, 540, f) + (rect.centery - target[1]) * 4.1 * f),
            )
            size = tuple(round(n * scale) for n in rect.size)
            bounds = pygame.Rect((0, 0), size)
            bounds.center = center
            if not out.get_rect().colliderect(bounds):
                continue
            tile = pygame.transform.smoothscale(img, size)
            if slot != self.focus:
                tile.set_alpha(round(255 - 190 * spotlight))
            out.blit(tile, bounds)
            if slot == self.focus and spotlight:
                pygame.draw.rect(
                    out, color(NIGHT, GOLD, spotlight), bounds.inflate(8, 8), 4
                )
        word(out, "After one hour", 960, 62, 54, "book", PEARL, 1 - f)
        fade(out, ease(t, 2.38, 2.83) + 1 - ease(t, 0, 0.46))

    def sweep(self, t):
        out = self.frame
        out.blit(ground(True), (0, 0))
        unroll = ease(t, 15.92, 17.92)
        trace = ease(t, 17.76, 21.98)
        left = 339
        span = 1404
        lead = left + span * trace
        amp = linger(t, 17.27, 23.14, 0.62)
        if amp:
            for j in range(7):
                x = left + j * span / 6
                word(out, clock(2700 + j * 150), x, 955, 36, "mono", MUTE, amp)
                pygame.draw.line(
                    out, color(PAPER, "#c0cbc7", amp), (x, 150), (x, 892), 2
                )
            word(out, "Final 15 minutes", 960, 83, 56, "book", INK, amp)
        header = linger(t, 7.53, 16.58, 0.65)
        word(out, "One fish per reef", 960, 132, 66, "book", INK, header)
        row = 0
        for j, (k, group) in enumerate(self.groups.items()):
            center = 306 + j * 436
            base = ARRIVE[j]
            n = len(group)
            if amp:
                word(
                    out,
                    c.NAMES[k],
                    286,
                    161 + (row + (n - 1) / 2) * 11.5,
                    40,
                    "book",
                    DARK[k],
                    amp,
                    "midright",
                )
            alpha = linger(t, base + 1.16, 16.52, 0.63)
            word(out, c.NAMES[k], center, 805, 59, "book", DARK[k], alpha)
            counter = ease(t, base + 1.1, base + 2.01)
            word(out, str(round(n * counter)), center, 931, 105, "display", INK, alpha)
            for i, seed in enumerate(group):
                slot = self.ranks[seed]
                r, m = divmod(slot, 8)
                enter = ease(t, 7.37 + 0.037 * (r + m), 7.99 + 0.037 * (r + m))
                start = (818 + m * 119, 284 + r * 69)
                cols = (6, 5, 4, 5)[j]
                a, b = divmod(i, cols)
                dx = (63, 74, 89, 75)[j]
                dy = (73, 100, 124, 80)[j]
                place = (
                    center + (b - (cols - 1) / 2) * dx,
                    498 + (a - (n / cols - 1) / 2) * dy,
                )
                q = base + 0.37 * i / n
                glide = ease(t, q, q + 1.67)
                u, v = swoop(start, place, glide, (55 * sin(i), 98 * cos(16 * seed)))
                line = 161 + row * 11.5
                if trace > 0:
                    pygame.draw.line(out, DARK[k], (left, line), (lead, line), 6)
                x, y = swoop((u, v), (lead, line), unroll, (100 * sin(i), 92 * cos(i)))
                size = mix(mix(72, dx * 0.85, glide) * enter, 16, unroll)
                x += 5 * (1 - unroll) * sin(i * 0.15 + t * 2.0)
                y += 4 * (1 - unroll) * cos(i + t * 2.35)
                if size > 1:
                    fish(
                        out,
                        k,
                        x,
                        y,
                        size,
                        t,
                        pi * (1 - ease(t, base + 0.65, base + 1.79)),
                        phase=t * 5 + i,
                    )
                row += 1
        fade(out, 1 - ease(t, 7.4, 7.97))

    def __call__(self, t):
        if t < 2.82:
            self.find(t)
        elif t < 7.4:
            censuses(self.frame, t)
            fade(self.frame, 1 - ease(t, 2.82, 3.2) + ease(t, 7, 7.4))
        else:
            if t < 23.96:
                self.sweep(t)
            gallery(self.frame, t)
        return self.frame
