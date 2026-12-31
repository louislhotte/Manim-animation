"""Group the recorded outcomes, then compare majority with survival."""

from functools import lru_cache
from itertools import combinations
from math import atan2, cos, pi, sin, tau

import pygame
from evolution import constants as c
from evolution.water import Water
from films.demo.layout import (
    PEARL,
    circle,
    ease,
    fish,
    font,
    lay,
    mix,
    ripple,
    swoop,
    word,
)
from films.demo.majority import victories
from films.demo.parallel import CARD, MINI, SLOTS, draw_school, grid
from films.demo.tracks import END, load, references

from .design import canvas, cue_label

ORDER = (0, 3, 4, c.FILTER, c.HUNTER)
CENTERS = (422, 969, 1320, 1566, 1764)
COLUMNS = (6, 3, 2, 1, 1)


def _outcomes():
    groups = victories()
    rows = references()
    winners = [seed for group in groups.values() for seed in group]
    if sorted(winners) != sorted(SLOTS) or tuple(
        len(groups.get(k, ())) for k in ORDER
    ) != (36, 15, 8, 5, 0):
        raise ValueError("The recorded majority counts no longer match the film")
    for seed in SLOTS:
        if int(rows[seed][END]["Baleen"]) < 1:
            raise ValueError(f"Baleen absent at one hour on reef {seed}")
        if any(
            int(row["Lance"]) for second, row in rows[seed].items() if second >= 300
        ):
            raise ValueError(f"Lance survived the five-minute census on reef {seed}")
    return groups


def _end_tiles():
    background = pygame.transform.smoothscale(Water(MINI).atlas, MINI)
    background.fill((146, 170, 182), special_flags=pygame.BLEND_RGB_MULT)
    tiles = {}
    for seed in SLOTS:
        view = background.copy()
        draw_school(view, load(seed).pose(END))
        tiles[seed] = pygame.transform.smoothscale(view, CARD)
    return tiles


@lru_cache(maxsize=24)
def _aura(kind, size):
    glow = pygame.Surface(size, pygame.SRCALPHA)
    tint = pygame.Color(c.COLORS[kind])[:3]
    for i in range(120, 0, -1):
        alpha = round(84 * (1 - i / 120) ** 2)
        box = pygame.Rect(0, 0, *(round(x * i / 120) for x in size))
        box.center = glow.get_rect().center
        pygame.draw.ellipse(glow, (*tint, alpha), box)
    return glow


def _light(frame, kind, center, size, alpha):
    glow = _aura(kind, size)
    lay(frame, glow, alpha, glow.get_rect(center=center))


@lru_cache(maxsize=8)
def _pearl(kind):
    icon = pygame.Surface((112, 112), pygame.SRCALPHA)
    tint = pygame.Color(c.COLORS[kind])[:3]
    circle(icon, (56, 56), 49, (2, 18, 30, 133))
    circle(icon, (56, 56), 48, (*tint, 67), 1)
    for i in range(1, 7):
        circle(icon, (56, 56), 48 - i, (*tint, 28 - 4 * i), 1)
    return icon


def _label(frame, t, grouped):
    text = cue_label(t)
    start = 128 + int((t - 128) // 6) * 6
    end = start + 6
    alpha = ease(t, start, start + 0.38) * (1 - ease(t, end - 0.31, end))
    shift = ease(t, 146.75, 147.9)
    y = 55 + 54 * grouped + 10 * (1 - alpha) + 62 * shift
    zoom = 0.72 + 0.28 * max(grouped, shift)
    if t < 140:
        palette = ORDER[:2] if t < 134 else ORDER[2:]
        parts = text.split("   ·   ")
        face = font("display", 168)
        x = 960 - face.getlength(text) * zoom / 4
        gap = face.getlength("   ·   ") * zoom / 2
        for i, (part, kind) in enumerate(zip(parts, palette, strict=True)):
            width = face.getlength(part) * zoom / 2
            tint = pygame.Color(c.COLORS[kind]).lerp(PEARL, 0.19)
            word(
                frame,
                part,
                x + width / 2,
                y,
                84,
                "display",
                tuple(tint),
                alpha,
                zoom=zoom,
            )
            x += width
            if i < len(parts) - 1:
                circle(frame, (x + gap / 2, y + 2), 4 * zoom * alpha, PEARL)
                x += gap
    else:
        word(frame, text, 960, y, 84, "display", PEARL, alpha, zoom=zoom)
    subtitle = ease(t, 131.37, 131.96) * (1 - ease(t, 139.57, 140))
    if subtitle:
        word(frame, "Majorities", 960, 198, 36, "italic", "#a5c4d5", subtitle)


def _focus(t, group):
    beat = (131.4, 132.54, 134.24, 135.95, 137.63)[group]
    pulse = ease(t, beat - 0.38, beat + 0.21) * (1 - ease(t, beat + 0.6, beat + 1.31))
    primary = 1 - ease(t, 133.54, 134.43)
    return pulse, (primary if group < 2 else 1 - primary)


def _groups(frame, t, amount):
    for j, k in enumerate(ORDER):
        highlight, active = _focus(t, j)
        center = CENTERS[j], 597
        width = COLUMNS[j] * 106
        _light(
            frame,
            k,
            center,
            (width + 283, 934),
            amount * (0.39 + 0.26 * active + 0.29 * highlight),
        )
        line = pygame.Surface((width, 16), pygame.SRCALPHA)
        rgb = pygame.Color(c.COLORS[k])[:3]
        pygame.draw.line(line, (*rgb, 155), (0, 8), (width, 8), 1)
        circle(line, (width // 2, 8), 3 + highlight * 3, rgb)
        lay(frame, line, amount * (0.53 + 0.47 * active), (center[0] - width // 2, 959))
    pulse, active = _focus(t, 4)
    absent = pygame.Surface((178, 178), pygame.SRCALPHA)
    for i in range(32):
        angle = i * tau / 32 + t * 0.19
        circle(
            absent,
            (89 + 49 * cos(angle), 89 + 49 * sin(angle)),
            1.8 + pulse * 0.65,
            c.COLORS[c.HUNTER],
        )
    pygame.draw.line(absent, c.COLORS[c.HUNTER], (72, 89), (106, 89), 3)
    lay(frame, absent, amount * (0.55 + 0.45 * active), (CENTERS[-1] - 89, 508))


def _position(j, rank, count):
    columns = COLUMNS[j]
    row, col = divmod(rank, columns)
    x = CENTERS[j] + (col - (columns - 1) / 2) * 106
    y = 597 + (row - (count / columns - 1) / 2) * 116
    return x, y


def _pair(origins, destinations):
    """Uncross paths by exchanging endpoints when that shortens squared travel."""
    assigned = dict(zip(origins, destinations, strict=True))
    changed = True
    while changed:
        changed = False
        for a, b in combinations(origins, 2):
            x, y = origins[a]
            u, v = origins[b]
            p, q = assigned[a]
            s, r = assigned[b]
            if (x - u) * (p - s) + (y - v) * (q - r) < 0:
                assigned[a], assigned[b] = assigned[b], assigned[a]
                changed = True
    return assigned


def _lance(frame, t):
    swim = ease(t, 146.22, 148.72)
    if not swim:
        return
    settle = 1 - ease(t, 149.12, 151.83)
    x, y = swoop((-242, 632), (960, 540), swim, (78, -98))
    y += 11 * sin(1.9 * t) * settle
    halo = swim * settle
    _light(frame, c.HUNTER, (x, y), (1140, 840), halo * 0.82)
    clock = ease(t, 147.43, 148.71) * (1 - ease(t, 150.86, 151.68))
    if clock:
        dial = pygame.Surface((760, 760), pygame.SRCALPHA)
        elapsed = ease(t, 148.19, 151.37)
        for i in range(60):
            a = tau * i / 60 - pi / 2
            bright = 1 - ease(elapsed, (i - 1) / 60, (i + 1) / 60)
            length = 22 if i % 5 == 0 else 8
            radius = 319 + 8 * (1 - clock)
            pygame.draw.line(
                dial,
                (255, 158, 134, round(54 + 187 * bright)),
                (380 + (radius - length) * cos(a), 380 + (radius - length) * sin(a)),
                (380 + radius * cos(a), 380 + radius * sin(a)),
                4 if i % 5 == 0 else 2,
            )
        a = tau * elapsed - pi / 2
        circle(dial, (380 + 337 * cos(a), 380 + 337 * sin(a)), 6, "#ff9983")
        lay(frame, dial, clock, (580, 160))
    fish(
        frame,
        c.HUNTER,
        x,
        y,
        mix(224, 480, swim),
        t,
        -0.23 * sin(tau * swim) + 0.04 * sin(1.7 * t) * settle,
    )


class Majority:
    def __init__(self):
        groups = _outcomes()
        original = {seed: grid(i).center for i, seed in enumerate(SLOTS)}
        self.kinds = {seed: j for j, k in enumerate(ORDER[:-1]) for seed in groups[k]}
        self.grouped = {}
        for j, k in enumerate(ORDER[:-1]):
            seeds = groups[k]
            starts = {s: original[s] for s in seeds}
            self.grouped.update(
                _pair(starts, [_position(j, i, len(seeds)) for i in range(len(seeds))])
            )
        self.restored = _pair(self.grouped, original.values())
        self.tiles = _end_tiles()

    def _reef(self, frame, t, slot, seed):
        j = self.kinds[seed]
        destination = self.grouped[seed]
        finish = self.restored[seed]
        kind = ORDER[j]
        row, col = divmod(slot, 8)
        wave = (row + col) / 14
        rect = grid(slot)
        appear = ease(t, 128 + wave * 0.53, 128.75 + wave * 0.53)
        move = ease(t, 128.75 + wave * 0.85, 131.26 + wave * 0.85)
        restore = ease(t, 140 + wave * 0.33, 141.62 + wave * 0.33)
        grouped = move * (1 - restore)
        leave = ease(t, 146 + 0.37 * wave, 147.46 + 0.37 * wave)
        if leave == 1:
            return
        pulse, active = _focus(t, j)
        x, y = swoop(
            rect.center, destination, move, (34 * sin(seed * 0.7), 30 * cos(seed))
        )
        x, y = swoop((x, y), finish, restore, (8 * sin(seed), 10 * cos(seed)))
        transit = sin(pi * grouped)
        start, end = (rect.center, destination) if t < 140 else (destination, finish)
        bearing = atan2(end[1] - start[1], end[0] - start[0]) * ease(
            transit, 0.08, 0.89
        )
        x += 3 * grouped * sin(1.8 * t + seed)
        y += 3 * grouped * cos(1.43 * t + seed)
        x += (x - 960) * leave * 0.47
        y += (y - 540) * leave * 0.026
        sweep = (finish[0] - 253) / 1414 * 1.25 + (finish[1] - 164) / 826 * 0.58
        add = ease(t, 141.67 + sweep, 142.39 + sweep)
        tile = self.tiles[seed]
        show = ease(restore, 0.68, 1) * (1 - ease(t, 146, 146.65))
        opacity = (1 - appear) + show * 0.13
        if opacity > 0.001:
            lay(frame, tile, opacity, tile.get_rect(center=(round(x), round(y))))
        if show:
            rim = pygame.Color("#6c919c").lerp(c.COLORS[c.FILTER], add)
            outline = pygame.Rect(0, 0, *CARD)
            outline.center = round(x), round(y)
            pygame.draw.rect(
                frame,
                rim.lerp("#112434", 1 - show * (0.36 + add * 0.25)),
                outline,
                1,
                border_radius=5,
            )
        icon = _pearl(kind)
        lay(
            frame,
            icon,
            appear * (1 - restore) * (1 - transit) ** 2 * (0.64 + 0.36 * active),
            icon.get_rect(center=(round(x), round(y))),
        )
        if not appear:
            return
        companion = kind != c.FILTER
        target = 63 + 15 * active + 8 * pulse
        size = mix(85, target, grouped) * appear * (1 - leave) * (1 - 0.37 * transit)
        size = mix(size, (74 if companion else 98) * (1 - leave), add)
        xpos = x - 42 * add if companion else x
        if size > 2:
            fish(
                frame,
                kind,
                xpos,
                y,
                size,
                t,
                bearing + 0.07 * sin(2 * t + seed),
                phase=t * 5.2 + seed,
            )
        if add and show:
            center = x + 42 if companion else x, y
            _light(frame, c.FILTER, center, (157, 118), add * 0.59 * show)
            ripple(frame, center, t - 141.78 - sweep, 48, c.COLORS[c.FILTER], 0.87)
        if companion and 80 * add * (1 - leave) > 2:
            fish(
                frame,
                c.FILTER,
                x + 42,
                y,
                80 * add * (1 - leave),
                t,
                0.05 * cos(t + seed),
                phase=4.3 * t + seed,
            )

    def __call__(self, t):
        out = canvas(t)
        amount = ease(t, 130.36, 131.70) * (1 - ease(t, 140, 140.94))
        if amount:
            _groups(out, t, amount)
        if t < 148:
            for slot, seed in enumerate(SLOTS):
                self._reef(out, t, slot, seed)
        if t >= 146:
            _lance(out, t)
        _label(out, t, amount)
        return out
