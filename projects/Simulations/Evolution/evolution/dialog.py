from dataclasses import dataclass, replace

import pygame

from . import constants as c
from .graphics import DARK, DIM, MINT, PANEL, RULE, WHITE, label, veil
from .settings import Settings, lifespan_trial
from .swimmers import draw_swimmer

BOX = pygame.Rect(254, 44, 1092, 753)
START = pygame.Rect(1070, 705, 224, 52)
CANCEL = pygame.Rect(935, 705, 115, 52)
TABS = (pygame.Rect(306, 147, 234, 64), pygame.Rect(555, 147, 212, 64))
DEFAULTS = pygame.Rect(950, 154, 127, 46)
PRESET = pygame.Rect(1093, 154, 201, 46)
ROWS = range(324, 625, 75)
WORLD_ROWS = (324, 414, 504, 594)
SWITCHES = (
    pygame.Rect(1240, ROWS[3] - 15, 54, 30),
    pygame.Rect(1240, ROWS[4] - 15, 54, 30),
    pygame.Rect(696, WORLD_ROWS[2] - 15, 54, 30),
    pygame.Rect(696, WORLD_ROWS[3] - 15, 54, 30),
    pygame.Rect(1240, WORLD_ROWS[3] - 15, 54, 30),
)
HOVER = "#31515b"
ERROR = "#ffad94"


@dataclass
class Field:
    name: str
    text: str
    rect: pygame.Rect
    minimum: float = 0
    maximum: float = c.MAX_POPULATION
    decimal: bool = False

    def read(self):
        try:
            value = float(self.text) if self.decimal else int(self.text)
        except ValueError:
            kind = "number" if self.decimal else "whole number"
            raise ValueError(f"Enter a {kind} for {self.name.lower()}.") from None
        if not self.minimum <= value <= self.maximum:
            raise ValueError(
                f"{self.name} must be between {self.minimum} and {self.maximum}."
            )
        return value

    def adjust(self, step):
        try:
            current = float(self.text)
        except ValueError:
            current = 0
        value = min(self.maximum, max(self.minimum, current + step))
        self.text = f"{value:g}" if self.decimal else str(int(value))

    def draw(self, surface, mouse, focused, replace):
        edge = MINT if focused else HOVER if self.rect.collidepoint(mouse) else RULE
        pygame.draw.rect(surface, DARK, self.rect, border_radius=9)
        pygame.draw.rect(surface, edge, self.rect, 2, border_radius=9)
        if focused and replace:
            pygame.draw.rect(
                surface, HOVER, self.rect.inflate(-86, -10), border_radius=4
            )
        label(
            surface, self.text, *self.rect.center, 20, WHITE, mono=True, anchor="center"
        )
        for x, symbol in ((self.rect.left + 21, "−"), (self.rect.right - 21, "+")):
            hovered = abs(mouse[0] - x) < 21 and abs(mouse[1] - self.rect.centery) < 23
            label(
                surface,
                symbol,
                x,
                self.rect.centery,
                25,
                MINT if hovered else DIM,
                anchor="center",
            )


def button(surface, mouse, rect, text, primary=False):
    colors = (MINT, "#adffda") if primary else (RULE, HOVER)
    pygame.draw.rect(surface, colors[rect.collidepoint(mouse)], rect, border_radius=10)
    label(
        surface,
        text,
        *rect.center,
        20,
        DARK if primary else WHITE,
        anchor="center",
        bold=primary,
    )


class Dialog:
    def __init__(self, settings: Settings):
        self.select_tab(0)
        self.load(settings)

    def load(self, settings):
        self.fields = [
            Field(
                "Seed",
                str(settings.seed),
                pygame.Rect(1052, 74, 242, 46),
                -999999999,
                999999999,
            )
        ]
        for i, count in enumerate(settings.founders):
            self.fields.append(
                Field(c.NAMES[i], str(count), pygame.Rect(586, ROWS[i] - 23, 164, 46))
            )
        for name, value, low, high, x, y, decimal in (
            (
                "Mutation per trait (%)",
                settings.mutation * 100,
                0,
                100,
                1130,
                ROWS[0],
                True,
            ),
            ("Food per second", settings.algae_rate, 0, 100, 1130, ROWS[1], True),
            ("Digestion (seconds)", settings.digestion, 0.1, 120, 1130, ROWS[2], True),
            ("Map scale", settings.map_scale, 1, 3, 586, WORLD_ROWS[0], False),
            (
                "Shape variation (%)",
                settings.variation * 100,
                0,
                40,
                586,
                WORLD_ROWS[1],
                True,
            ),
            (
                "Minimum (seconds)",
                settings.lifespan_min,
                10,
                600,
                1130,
                WORLD_ROWS[0],
                False,
            ),
            (
                "Maximum (seconds)",
                settings.lifespan_max,
                10,
                600,
                1130,
                WORLD_ROWS[1],
                False,
            ),
            ("Brood limit", settings.brood_limit, 0, 50, 1130, WORLD_ROWS[2], False),
        ):
            self.fields.append(
                Field(
                    name,
                    f"{value:g}",
                    pygame.Rect(x, y - 23, 164, 46),
                    low,
                    high,
                    decimal,
                )
            )
        self.base = settings
        self.initial_text = tuple(field.text for field in self.fields)
        self.switches = [
            settings.thinking,
            settings.schooling,
            settings.habitats,
            settings.subsidy,
            settings.split_lifespan,
        ]

    @property
    def visible_fields(self):
        return (0, 9, 10, 11, 12, 13) if self.tab else tuple(range(9))

    @property
    def visible_switches(self):
        return (2, 3, 4) if self.tab else (0, 1)

    def select_tab(self, tab):
        self.tab = tab
        self.error = ""
        self.focus = None
        self.replace = True

    def preset(self, lifespan):
        try:
            seed = self.fields[0].read()
        except ValueError as exc:
            self.focus = 0
            self.replace = True
            self.error = str(exc)
            return
        self.load(lifespan_trial(seed) if lifespan else Settings(seed=seed))
        self.select_tab(int(lifespan))

    def submit(self):
        values = []
        for i, field in enumerate(self.fields):
            try:
                values.append(field.read())
            except ValueError as exc:
                self.select_tab(int(i >= 9))
                self.focus = i
                self.error = str(exc)
                return None
        if values[11] > values[12]:
            self.select_tab(1)
            self.focus = 11
            self.error = "Minimum lifespan cannot exceed maximum lifespan."
            return None
        rates = {}
        for i, key, scale in (
            (6, "mutation", 100),
            (7, "algae_rate", 1),
            (8, "digestion", 1),
            (10, "variation", 100),
        ):
            if self.fields[i].text != self.initial_text[i]:
                rates[key] = values[i] / scale
        try:
            return replace(
                self.base,
                seed=values[0],
                founders=tuple(values[1:6]),
                thinking=self.switches[0],
                schooling=self.switches[1],
                map_scale=values[9],
                lifespan_min=values[11],
                lifespan_max=values[12],
                brood_limit=values[13],
                habitats=self.switches[2],
                subsidy=self.switches[3],
                split_lifespan=self.switches[4],
                **rates,
            )
        except ValueError as exc:
            self.select_tab(0)
            self.error = str(exc)
            return None

    def click(self, pos):
        if CANCEL.collidepoint(pos):
            return "cancel"
        if START.collidepoint(pos):
            return self.submit()
        if PRESET.collidepoint(pos) or DEFAULTS.collidepoint(pos):
            return self.preset(PRESET.collidepoint(pos))
        for i, tab in enumerate(TABS):
            if tab.collidepoint(pos):
                return self.select_tab(i)
        self.focus = None
        self.replace = True
        for i in self.visible_fields:
            field = self.fields[i]
            if field.rect.collidepoint(pos):
                self.error = ""
                self.focus = i
                offset = pos[0] - field.rect.left
                if offset < 42 or offset >= field.rect.width - 42:
                    field.adjust(-1 if offset < 42 else 1)
                return None
        for i in self.visible_switches:
            if SWITCHES[i].inflate(20, 20).collidepoint(pos):
                self.switches[i] = not self.switches[i]
        return None

    def handle(self, event: pygame.event.Event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            return self.click(event.pos)
        if event.type != pygame.KEYDOWN:
            return None
        if event.key == pygame.K_ESCAPE:
            return "cancel"
        if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
            return self.submit()
        if event.key == pygame.K_TAB:
            if event.mod & pygame.KMOD_CTRL:
                return self.select_tab(1 - self.tab)
            fields = self.visible_fields
            delta = -1 if event.mod & pygame.KMOD_SHIFT else 1
            index = (
                fields.index(self.focus) + delta
                if self.focus is not None
                else (0 if delta > 0 else -1)
            )
            self.focus = fields[index % len(fields)]
            self.replace = True
        elif self.focus is not None:
            field = self.fields[self.focus]
            self.error = ""
            if event.key in (pygame.K_UP, pygame.K_DOWN):
                field.adjust(1 if event.key == pygame.K_UP else -1)
                self.replace = True
            elif event.key in (pygame.K_BACKSPACE, pygame.K_DELETE):
                field.text = "" if self.replace else field.text[:-1]
                self.replace = False
            elif getattr(event, "unicode", "") and event.unicode in "0123456789.-":
                text = "" if self.replace else field.text
                if event.unicode == "." and "." in text:
                    return None
                if event.unicode == "-" and text:
                    return None
                if len(text) < (10 if self.focus == 0 else 6):
                    field.text = text + event.unicode
                    self.replace = False
        return None

    def draw_population(self, surface):
        label(surface, "Starting population", 306, 262, 23, MINT, bold=True)
        label(surface, "Environment & behaviour", 850, 262, 23, MINT, bold=True)
        for i, y in enumerate(ROWS):
            draw_swimmer(
                surface,
                i,
                (339, y),
                -0.18,
                62,
                c.ARCHETYPES[i].streamline,
                1.8,
                genes=c.ARCHETYPES[i],
            )
            label(surface, c.NAMES[i], 396, y - 10, 22, WHITE, bold=True)
            label(surface, c.ROLES[i], 396, y + 15, 17, DIM)
            label(
                surface,
                self.fields[6 + i].name
                if i < 3
                else ("Memory & prediction", "Schooling")[i - 3],
                850,
                y,
                21,
            )

    def draw_world(self, surface):
        label(surface, "Reef", 306, 262, 23, MINT, bold=True)
        label(surface, "Lifespan & reproduction", 850, 262, 23, MINT, bold=True)
        scale = self.fields[9].text
        dimensions = (
            "Choose 1, 2 or 3"
            if scale not in ("1", "2", "3")
            else f"{c.WIDTH * int(scale)} × {c.HEIGHT * int(scale)} units"
        )
        for x, row, name, detail in (
            (306, 0, self.fields[9].name, dimensions),
            (306, 1, self.fields[10].name, "Spread among founders"),
            (306, 2, "Shallow reefs", "Separate algae and plankton habitats"),
            (
                306,
                3,
                "External food after brood limit",
                "Capped grazers leave shared food intact",
            ),
            (850, 0, self.fields[11].name, "Age limit at 0% longevity"),
            (850, 1, self.fields[12].name, "Age limit at 100% longevity"),
            (850, 2, self.fields[13].name, "Per parent · 0 for unlimited"),
            (
                850,
                3,
                "Split founders by lifespan",
                "Assign half to each lifespan at random",
            ),
        ):
            y = WORLD_ROWS[row]
            label(surface, name, x, y - 10, 21)
            label(surface, detail, x, y + 17, 17, DIM)

    def draw(self, surface, mouse: tuple[int, int]):
        veil(surface, 198)
        pygame.draw.rect(surface, PANEL, BOX, border_radius=21)
        pygame.draw.rect(surface, HOVER, BOX, 1, border_radius=21)
        label(surface, "New experiment", 306, 96, 36, bold=True)
        label(surface, "Seed", 1029, 97, 22, DIM, anchor="midright")
        for y in (211, 675):
            pygame.draw.line(surface, RULE, (306, y), (1294, y))
        for i, tab in enumerate(TABS):
            color = MINT if self.tab == i else WHITE if tab.collidepoint(mouse) else DIM
            label(
                surface,
                ("Population & food", "World & lifespan")[i],
                *tab.center,
                21,
                color,
                bold=True,
                anchor="center",
            )
            if self.tab == i:
                pygame.draw.line(surface, MINT, tab.bottomleft, tab.bottomright, 3)
        button(surface, mouse, PRESET, "Lifespan preset")
        button(surface, mouse, DEFAULTS, "Defaults")
        pygame.draw.line(surface, RULE, (800, 250), (800, 640))
        if self.tab:
            self.draw_world(surface)
        else:
            self.draw_population(surface)
        for i in self.visible_fields:
            self.fields[i].draw(surface, mouse, i == self.focus, self.replace)
        for i in self.visible_switches:
            enabled = self.switches[i]
            rect = SWITCHES[i]
            pygame.draw.rect(
                surface, MINT if enabled else HOVER, rect, border_radius=15
            )
            x = rect.right - 15 if enabled else rect.left + 15
            pygame.draw.circle(
                surface, DARK if enabled else WHITE, (x, rect.centery), 11
            )
        label(
            surface,
            self.error or "Select a value to type, or use the − and + buttons.",
            306,
            731,
            19,
            ERROR if self.error else DIM,
        )
        button(surface, mouse, CANCEL, "Cancel")
        button(surface, mouse, START, "Start experiment", True)
