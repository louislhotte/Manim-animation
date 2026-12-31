"""One simulated hour on sixty-four simultaneous reef cameras."""

from functools import cache
from math import sin, tau
from time import perf_counter

import numpy as np
import pygame
from evolution import constants as c
from evolution.ecology import WINDOW
from evolution.record import encode
from evolution.water import Water
from films.demo import SIZE
from films.demo.layout import GOLD, PEARL, circle, color, ease, fish, word
from films.demo.parallel import SLOTS
from films.recut.design import NAVY, SLATE, canvas

from .capture import END, FPS, ROOT, SPEED, frame_at, load, references

DURATION = END["delta"]
FRAMES = frame_at(DURATION)
OUTPUT = ROOT / "output" / "feature"
SOFT = "#abbfd0"
RULE = "#426076"
REEF = (160, 90)
WALL = pygame.Rect(52, 220, 1336, 804)


def digits(frame, value, right, y, size, tint=PEARL):
    pitch = round(size * 0.605)
    for i, glyph in enumerate(reversed(str(value))):
        word(frame, glyph, right - (i + 0.5) * pitch, y, size, "mono", tint)


def header(frame, number, title, seconds, duration, speed=25):
    """Draw the shared experiment title, elapsed simulation clock and playhead."""
    word(frame, f"{number:02}   /   03", 52, 64, 29, "mono", GOLD, anchor="midleft")
    pygame.draw.line(frame, RULE, (277, 39), (277, 88), 2)
    word(frame, title, 310, 64, 67, "display", PEARL, anchor="midleft")
    word(frame, f"{speed:g}×", 1656, 65, 36, "sans", GOLD, anchor="midright")
    minute, second = divmod(round(seconds), 60)
    digits(frame, f"{minute:02}:{second:02}", 1868, 63, 54)
    stop = 52 + round(1816 * min(1, max(0, seconds / duration)))
    pygame.draw.line(frame, RULE, (52, 124), (1868, 124), 2)
    pygame.draw.line(frame, GOLD, (52, 124), (stop, 124), 3)
    circle(frame, (stop, 124), 6, GOLD)
    circle(frame, (stop, 124), 3, PEARL)


def tile(slot):
    row, column = divmod(slot, 8)
    return pygame.Rect(52 + column * 168, 220 + row * 102, *REEF)


@cache
def swimmers(close):
    """Sample animated silhouettes above display resolution to keep the fins."""
    sizes = (13, 21, 25, 17, 15) if close else (7, 11, 11, 9, 8)
    atlas = []
    for kind, length in enumerate(sizes):
        for heading in range(32):
            for phase in range(4):
                side = 2 * length
                image = pygame.Surface((3 * side, 3 * side), pygame.SRCALPHA)
                fish(
                    image,
                    kind,
                    side * 1.5,
                    side * 1.5,
                    length * 3,
                    0,
                    angle=heading * tau / 32,
                    phase=phase * tau / 4,
                )
                stamp = pygame.transform.smoothscale(image, (side, side))
                if kind == c.FILTER:
                    stamp.fill((205, 225, 255), special_flags=pygame.BLEND_RGB_MULT)
                light = stamp.copy()
                light.fill(
                    (20, 32, 24) if close else (48, 71, 39),
                    special_flags=pygame.BLEND_RGB_MULT,
                )
                stamp.blit(light, (0, 0), special_flags=pygame.BLEND_RGB_ADD)
                box = stamp.get_bounding_rect()
                atlas.append((stamp.subsurface(box), box.x - length, box.y - length))
    return atlas


@cache
def water(size):
    bed = pygame.transform.smoothscale(Water(size).atlas, size)
    bed.fill(
        (186, 168, 202) if size == REEF else (224, 214, 235),
        special_flags=pygame.BLEND_RGB_MULT,
    )
    return bed


def reef(target, pose, index):
    size = target.get_size()
    target.blit(water(size), (0, 0))
    close = size != REEF
    atlas = swimmers(close)
    points = np.rint(pose[:, :2] * (size[0] / c.WIDTH)).astype(np.int32)
    headings = np.rint(pose[:, 2] * (32 / tau)).astype(np.int32) % 32
    keys = (pose[:, 3].astype(np.int32) * 32 + headings) * 4
    stamps = []
    for i, ((x, y), key) in enumerate(zip(points.tolist(), keys.tolist(), strict=True)):
        image, dx, dy = atlas[key + ((i + index // 5) & 3)]
        stamps.append((image, (x + dx, y + dy), None, pygame.BLEND_PREMULTIPLIED))
    target.blits(stamps, doreturn=False)


def majority_table():
    table = np.full((1 + DURATION // WINDOW, len(SLOTS)), -1, dtype=int)
    for slot, seed in enumerate(SLOTS):
        for second, row in references()["delta", seed].items():
            if row["dominant"]:
                table[second // WINDOW, slot] = c.NAMES.index(row["dominant"])
    return table


def stroke(frame, rect, tint, strength=1):
    if strength < 0.01:
        return
    pygame.draw.rect(frame, color(SLATE, tint, strength), rect.inflate(6, 6), 3, 5)


def label(frame, text, x, y, size=26, tint=SOFT, anchor="midleft", opacity=1):
    word(frame, text, x, y, size, "sans", tint, opacity, anchor)


def heading(frame, text, y=174):
    word(frame, text, 1436, y, 42, "book", PEARL, anchor="midleft")


def history(frame, counts, index, minutes, top, bottom, ceiling):
    """Draw a running history at one sample per half pixel plus the live endpoint."""
    left, right = 1490, 1864
    end = frame_at(minutes * 60)
    now = left + (right - left) * index / end
    step = max(1, end // (2 * (right - left)))
    samples = np.r_[0:index:step, index]
    x = left + (right - left) * samples / end
    y = bottom - (bottom - top) * counts[samples] / ceiling
    for level in range(5):
        value = round(ceiling * level / 4)
        row = round(bottom - (bottom - top) * level / 4)
        tick = f"{value // 1000}k" if value >= 1000 else str(value)
        label(frame, tick, left - 14, row, 21, anchor="midright")
        pygame.draw.line(frame, RULE, (left, row), (right, row))
    for tick in range(5):
        suffix = " min" if tick == 4 else ""
        value = int(tick * minutes / 4)
        label(
            frame,
            f"{value}{suffix}",
            left + (right - left) * tick / 4,
            bottom + 27,
            21,
            anchor="midright" if tick == 4 else "center",
        )
    pygame.draw.line(frame, SOFT, (round(now), top), (round(now), bottom))
    for k, tint in enumerate(c.COLORS):
        extinct = np.flatnonzero(counts[samples, k] == 0)
        stop = extinct[0] + 1 if len(extinct) else len(x)
        if stop > 1:
            pts = list(zip(x[:stop].tolist(), y[:stop, k].tolist(), strict=True))
            pygame.draw.lines(frame, tint, False, pts, 3)
            pygame.draw.aalines(frame, tint, False, pts)
        if counts[index, k]:
            circle(frame, (now, y[-1, k]), 7, NAVY)
            circle(frame, (now, y[-1, k]), 5, tint)


def icon(frame, k, y, time, size=49):
    fish(frame, k, 1460, y, size, time, phase=4.7 * time + k)
    word(frame, c.NAMES[k], 1494, y, 28, "book", c.COLORS[k], anchor="midleft")


def rule(frame, y):
    pygame.draw.line(frame, RULE, (1436, y), (1868, y))


def overview(frame, time, index, totals, occupied, majorities):
    heading(frame, "Population")
    digits(frame, totals[index].sum(), 1868, 174, 42)
    history(frame, totals, index, 12 if time < 40 else 60, 244, 512, 8000)
    for x, title in ((1667, "Fish"), (1755, "Reefs"), (1868, "Majority")):
        label(frame, title, x, 611, 23, anchor="midright")
    rule(frame, 641)
    for k, tint in enumerate(c.COLORS):
        y = 680 + 78 * k
        icon(frame, k, y, time, 55)
        digits(frame, totals[index, k], 1667, y, 28)
        digits(
            frame,
            occupied[k],
            1755,
            y,
            28,
            tint
            if (time < 12 and k == c.HUNTER) or (126 <= time < 138 and k == c.FILTER)
            else PEARL,
        )
        digits(
            frame,
            majorities[k],
            1868,
            y,
            31,
            tint
            if (12 <= time < 24 and k == c.FILTER) or 108 <= time < 126 or time >= 138
            else PEARL,
        )
        if k < 4:
            rule(frame, y + 39)


def portrait(frame, track, seed, index, y):
    heading(frame, f"Reef {seed}", y)
    digits(frame, track.counts[index].sum(), 1868, y, 40)
    area = pygame.Rect(1436, y + 46, 432, 243)
    reef(frame.subsurface(area), track.pose(index), index)
    stroke(frame, area, GOLD, 0.84)


def study(frame, time, index, track, seed):
    portrait(frame, track, seed, index, 174)
    history(frame, track.counts, index, 20 if seed == 7001 else 48, 510, 688, 140)
    for k in range(len(c.NAMES)):
        y = 787 + 54 * k
        icon(frame, k, y, time)
        value = track.counts[index, k]
        pygame.draw.line(frame, RULE, (1607, y), (1786, y), 2)
        if value:
            pygame.draw.line(
                frame, c.COLORS[k], (1607, y), (1607 + round(value * 179 / 140), y), 6
            )
        digits(frame, value, 1868, y, 29)


def pair(frame, time, index, tracks):
    for i, seed in enumerate((7028, 7029)):
        portrait(frame, tracks[seed], seed, index, 174 + i * 324)
        x = 1736 + i * 132
        label(frame, f"Reef {seed}", x, 816, 23, anchor="midright")
        for k in range(len(c.NAMES)):
            digits(frame, tracks[seed].counts[index, k], x, 853 + k * 39, 27)
    for k in range(len(c.NAMES)):
        icon(frame, k, 853 + 39 * k, time, 44)


BEATS = (
    (0, "Lance present", c.COLORS[c.HUNTER]),
    (12, "Baleen majority", c.COLORS[c.FILTER]),
    (24, "Row 4   ·   Column 4", GOLD),
    (42, "Row 1   ·   Columns 1 & 2", GOLD),
    (72, "Row 7   ·   Column 2", GOLD),
    (108, "Majority", PEARL),
    (126, "Baleen present", c.COLORS[c.FILTER]),
    (138, "Majority", PEARL),
)


class Delta:
    def __init__(self):
        self.tracks = {seed: load("delta", seed) for seed in SLOTS}
        self.totals = sum(track.counts for track in self.tracks.values())
        self.occupied = sum(
            (track.counts > 0).astype(np.int16) for track in self.tracks.values()
        )
        self.majorities = majority_table()
        self.lost = {
            seed: np.flatnonzero(track.counts[:, c.HUNTER] == 0)[0] / FPS
            for seed, track in self.tracks.items()
        }

    def emphasis(self, beat, seed, winner, time):
        if beat == 0:
            return c.COLORS[c.HUNTER], 1 - ease(
                time, self.lost[seed], self.lost[seed] + 0.26
            )
        if beat == 1:
            return c.COLORS[c.FILTER], float(winner == c.FILTER)
        if beat in (2, 3, 4):
            selected = ((7001,), (7028, 7029), (7050,))[beat - 2]
            return GOLD, float(seed in selected)
        if beat == 6:
            return c.COLORS[c.FILTER], 1.0
        return c.COLORS[winner], float(winner >= 0)

    def wall(self, frame, time, index, winners, beat):
        word(frame, "64 reefs", 52, 174, 42, "book", PEARL, anchor="midleft")
        start, title, tint = BEATS[beat]
        amount = ease(time, start, start + 0.54) if start else 1.0
        if beat + 1 < len(BEATS):
            stop = BEATS[beat + 1][0]
            amount *= 1 - ease(time, stop - 0.38, stop)
        box = word(frame, title, WALL.right, 174, 32, "sans", tint, amount, "midright")
        if box and amount > 0.1:
            keys = (
                (tint,)
                if beat not in (5, 7)
                else tuple(c.COLORS[k] for k in (0, 2, 3, 4))
            )
            for n, key in enumerate(reversed(keys)):
                stroke(
                    frame, pygame.Rect(box.left - 46 - n * 36, 166, 25, 16), key, amount
                )
        for slot, seed in enumerate(SLOTS):
            area = tile(slot)
            reef(frame.subsurface(area), self.tracks[seed].pose(index), index)
            tint, level = self.emphasis(beat, seed, winners[slot], time)
            if level > 0:
                stroke(frame, area, tint, amount * level)
                if beat in (2, 3, 4):
                    length = round((20 + 4 * sin(3 * time)) * amount)
                    for x, dx in ((area.left - 4, 1), (area.right + 3, -1)):
                        for y, dy in ((area.top - 4, 1), (area.bottom + 3, -1)):
                            pygame.draw.lines(
                                frame,
                                color(SLATE, PEARL, amount),
                                False,
                                ((x + dx * length, y), (x, y), (x, y + dy * length)),
                                3,
                            )

    def rail(self, frame, time, index, winners, beat):
        if beat in (2, 4):
            seed = 7001 if beat == 2 else 7050
            study(frame, time, index, self.tracks[seed], seed)
        elif beat == 3:
            pair(frame, time, index, self.tracks)
        else:
            majorities = np.bincount(winners[winners >= 0], minlength=len(c.NAMES))
            overview(frame, time, index, self.totals, self.occupied[index], majorities)

    def __call__(self, index):
        if not 0 <= index <= FRAMES:
            raise IndexError(index)
        time = index / FPS
        frame = canvas(time)
        header(frame, 1, "Majority", time * SPEED, DURATION, SPEED)
        beat = max(i for i, (start, _, _) in enumerate(BEATS) if time >= start)
        winners = self.majorities[index // frame_at(WINDOW)]
        self.wall(frame, time, index, winners, beat)
        for new in (2, 3, 4, 5):
            boundary = BEATS[new][0]
            if abs(time - boundary) < 0.55:
                fade = ease(time, boundary - 0.55, boundary + 0.55)
                entering = frame.copy()
                self.rail(frame, time, index, winners, new - 1)
                self.rail(entering, time, index, winners, new)
                panel = entering.subsurface((1412, 140, 496, 906))
                panel.set_alpha(round(255 * fade))
                frame.blit(panel, (1412, 140))
                return frame
        self.rail(frame, time, index, winners, beat)
        return frame


def main():
    start = perf_counter()
    scene = Delta()
    for name, index in (("first", 0), ("last", FRAMES)):
        pygame.image.save(scene(index), OUTPUT / f"delta-{name}.png")

    def render():
        for index in range(FRAMES):
            if index % 360 == 0:
                print(
                    f"{index}/{FRAMES} frames in {perf_counter() - start:.1f}s",
                    flush=True,
                )
            yield scene(index)

    encode(OUTPUT / "delta.mp4", render(), FPS, SIZE)
    print(f"{FRAMES} frames in {perf_counter() - start:.1f}s")


if __name__ == "__main__":
    main()
