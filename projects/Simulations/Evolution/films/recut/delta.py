"""One repeated catch, a change of seed, then the sixty-four recorded histories."""

import pygame
from evolution.ecology import REEFS
from films.demo.counts import SEED, final_counts
from films.demo.layout import GOLD, PEARL, ease, gradient, lay, linger, mix, word
from films.demo.parallel import SLOTS, Wall, grid, wall_seconds
from films.predators.camera import ramp

from .design import canvas, cue_label


def count_overlay(out, t):
    pulse = linger(t, 121.34, 127.51, 0.91)
    if not pulse:
        return
    rect = grid(SLOTS.index(SEED))
    panel = pygame.Surface((848, 545), pygame.SRCALPHA)
    panel.fill((18, 38, 53, 243))
    pygame.draw.rect(panel, "#688699", panel.get_rect(), 2)
    word(panel, "Last four counts", 424, 64, 56, "book", PEARL)
    for i, counts in enumerate(final_counts()):
        x = 168 + i * 170
        amount = ease(t, 122.04 + 0.72 * i, 122.76 + 0.72 * i)
        total = sum(counts)
        mint = round(356 * counts[0] / total)
        if sum(counts[1:]) != counts[2] or 2 * counts[0] <= total:
            raise ValueError("Check the two-species census against the chart")
        h = round(356 * amount)
        pygame.draw.rect(panel, "#334956", (x - 50, 133, 100, 356))
        if h:
            pygame.draw.rect(
                panel, "#61efb3", (x - 50, 489 - min(h, mint), 100, min(h, mint))
            )
            if h > mint:
                pygame.draw.rect(panel, "#68bcff", (x - 50, 489 - h, 100, h - mint))
    for x in range(56, 795, 25):
        pygame.draw.line(panel, GOLD, (x, 311), (x + 14, 311), 3)
    word(panel, "Half", 61, 269, 36, "italic", GOLD)
    size = round(mix(rect.width, 848, pulse)), round(mix(rect.height, 545, pulse))
    center = round(mix(rect.centerx, 960, pulse)), round(mix(rect.centery, 540, pulse))
    view = pygame.transform.smoothscale(panel, size)
    lay(out, view, pulse, view.get_rect(center=center))


class Delta(Wall):
    def __init__(self):
        super().__init__()
        if REEFS["delta"].digestion != 12 or len(SLOTS) != 64:
            raise ValueError("Check the experiment settings before filming")

    def twins(self, t):
        out = self.frame
        out.fill("#0b1320")
        split = ease(t, 105.39, 108.02)
        virtual = ramp(
            t, [(100, 0), (107, 2.81), (112.6, 5.51), (114, 6.1), (114.5, 8)]
        )
        at = ramp(t, [(100, 0.04), (108, 0.62), (112.6, 1.2), (114.5, 2.1)])
        first = self.hero(0, virtual, at)
        if 112.6 <= t < 114:
            cam = self.cameras[0]
            if cam.world.pedigree[162].died_at != 12:
                raise ValueError("Opening encounter no longer matches")
            cam.flash(cam.pos(162), t, 112.6, 215, 76)
        left = round(1920 - 960 * split)
        pan = ease(virtual, 6.1, 8)
        offset = round(480 * (split + pan))
        out.blit(first, (-offset, 0))
        if split:
            out.blit(first, (left, 0), (960 - offset, 0, 1920 - left, 1080))
            if t >= 114:
                second = self.hero(1, virtual, at)
                width = round(960 * ease(t, 114, 114.48))
                out.blit(
                    second, (1920 - width, 0), (1920 - offset - width, 0, width, 1080)
                )
            pygame.draw.line(
                out, "#779aa9", (left, 0), (left, 1080), max(1, round(split * 3))
            )
        start, end = (100, 107) if t < 107 else (107, 114)
        if t < 114:
            f = linger(t, start + 0.38, end, 0.62)
            gradient(out, "top", 0.92 * f)
            word(
                out, cue_label(t), 960, 142, 95 if t < 107 else 68, "display", PEARL, f
            )
        return out

    def __call__(self, t):
        if t < 114.5:
            return self.twins(t)
        v = ramp(
            t,
            [
                (114.5, 8),
                (120.2, 16.76),
                (121.5, 20.54),
                (126.64, 27.1),
                (127.84, 29.12),
            ],
        )
        at = mix(2.1, 22.14, (v - 8) / (21.14 - 8)) if v < 21.14 else wall_seconds(v)
        z = ease(v, 8, 16.76)
        out = self.frame
        out.blit(canvas(t), (0, 0))
        for slot in range(len(SLOTS)):
            rect = grid(slot, z)
            if rect.colliderect(out.get_rect()):
                self.tile(slot, v, at, rect)
        start, end = (114.65, 121) if t < 121 else (121, 128)
        opacity = linger(t, start, end, 0.39)
        if z < 1:
            gradient(out, "top", opacity * (1 - z))
        word(out, cue_label(t), 960, 123 - 66 * z, 58, "book", PEARL, opacity)
        if t >= 121:
            count_overlay(out, t)
        return out
