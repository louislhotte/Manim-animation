from dataclasses import dataclass

import pygame

from . import constants as c
from .graphics import DARK, DIM, MINT, PANEL, RULE, WHITE, label, veil
from .simulation import Settings
from .swimmers import draw_swimmer

BOX = pygame.Rect(254, 113, 1092, 674)
START = pygame.Rect(1070, 705, 224, 52)
CANCEL = pygame.Rect(935, 705, 115, 52)
ROWS = range(324, 665, 80)
SWITCHES = ("Memory & prediction", "Schooling")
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
            raise ValueError(f"Enter a value for {self.name.lower()}.") from None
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


def switch_rect(i):
    return pygame.Rect(1240, ROWS[i + 3] - 15, 54, 30)


class Dialog:
    def __init__(self, settings: Settings):
        self.fields = [
            Field(
                "Seed",
                str(settings.seed),
                pygame.Rect(1052, 145, 242, 46),
                -999999999,
                999999999,
            )
        ]
        for i, count in enumerate(settings.founders):
            self.fields.append(
                Field(c.NAMES[i], str(count), pygame.Rect(586, ROWS[i] - 23, 164, 46))
            )
        for i, (name, value, low, high) in enumerate(
            (
                ("Mutation per trait (%)", settings.mutation * 100, 0, 100),
                ("Algae per second", settings.algae_rate, 0, 100),
                ("Digestion (seconds)", settings.digestion, 0.1, 120),
            )
        ):
            self.fields.append(
                Field(
                    name,
                    f"{value:g}",
                    pygame.Rect(1130, ROWS[i] - 23, 164, 46),
                    low,
                    high,
                    True,
                )
            )
        self.switches = [settings.thinking, settings.schooling]
        self.focus = None
        self.replace = True
        self.error = ""

    def submit(self):
        try:
            seed, *counts, mutation, algae, digestion = [
                field.read() for field in self.fields
            ]
            return Settings(
                seed=seed,
                founders=tuple(counts),
                mutation=mutation / 100,
                algae_rate=algae,
                digestion=digestion,
                thinking=self.switches[0],
                schooling=self.switches[1],
            )
        except ValueError as exc:
            self.error = str(exc)
            return None

    def handle(self, event: pygame.event.Event):
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if CANCEL.collidepoint(event.pos):
                return "cancel"
            if START.collidepoint(event.pos):
                return self.submit()
            self.focus = None
            self.replace = True
            for i, field in enumerate(self.fields):
                if field.rect.collidepoint(event.pos):
                    self.error = ""
                    self.focus = i
                    offset = event.pos[0] - field.rect.left
                    if offset < 42 or offset >= field.rect.width - 42:
                        field.adjust(-1 if offset < 42 else 1)
                    break
            for i in range(len(self.switches)):
                if switch_rect(i).inflate(20, 20).collidepoint(event.pos):
                    self.switches[i] = not self.switches[i]
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                return "cancel"
            if event.key in (pygame.K_RETURN, pygame.K_KP_ENTER):
                return self.submit()
            if event.key == pygame.K_TAB:
                delta = -1 if event.mod & pygame.KMOD_SHIFT else 1
                self.focus = (
                    (self.focus + delta) % len(self.fields)
                    if self.focus is not None
                    else 0
                )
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
                elif event.unicode and event.unicode in "0123456789.-":
                    text = "" if self.replace else field.text
                    if event.unicode == "." and (not field.decimal or "." in text):
                        return None
                    if event.unicode == "-" and (self.focus != 0 or text):
                        return None
                    if len(text) < (10 if self.focus == 0 else 6):
                        field.text = text + event.unicode
                        self.replace = False
        return None

    def draw(self, surface, mouse: tuple[int, int]):
        veil(surface, 198)
        pygame.draw.rect(surface, PANEL, BOX, border_radius=21)
        pygame.draw.rect(surface, HOVER, BOX, 1, border_radius=21)
        label(surface, "New experiment", 306, 167, 36, bold=True)
        label(surface, "Seed", 1029, 168, 22, DIM, anchor="midright")
        for y in (221, 675):
            pygame.draw.line(surface, RULE, (306, y), (1294, y))
        pygame.draw.line(surface, RULE, (800, 250), (800, 640))
        label(surface, "Starting population", 306, 262, 23, MINT, bold=True)
        label(surface, "Environment & behaviour", 850, 262, 23, MINT, bold=True)
        for i, y in enumerate(ROWS):
            draw_swimmer(
                surface, i, (339, y), -0.18, 62, c.ARCHETYPES[i].streamline, 1.8
            )
            label(surface, c.NAMES[i], 396, y - 10, 22, WHITE, bold=True)
            label(surface, c.ROLES[i], 396, y + 15, 17, DIM)
            label(
                surface,
                self.fields[6 + i].name if i < 3 else SWITCHES[i - 3],
                850,
                y,
                21,
            )
        for i, field in enumerate(self.fields):
            rect = field.rect
            selected = self.focus == i
            edge = MINT if selected else HOVER if rect.collidepoint(mouse) else RULE
            pygame.draw.rect(surface, DARK, rect, border_radius=9)
            pygame.draw.rect(surface, edge, rect, 2, border_radius=9)
            if selected and self.replace:
                pygame.draw.rect(
                    surface, HOVER, rect.inflate(-86, -10), border_radius=4
                )
            label(
                surface, field.text, *rect.center, 20, WHITE, mono=True, anchor="center"
            )
            for x, symbol in ((rect.left + 21, "−"), (rect.right - 21, "+")):
                hovered = abs(mouse[0] - x) < 21 and abs(mouse[1] - rect.centery) < 23
                label(
                    surface,
                    symbol,
                    x,
                    rect.centery,
                    25,
                    MINT if hovered else DIM,
                    anchor="center",
                )
        for i, enabled in enumerate(self.switches):
            rect = switch_rect(i)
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
        pygame.draw.rect(
            surface,
            HOVER if CANCEL.collidepoint(mouse) else RULE,
            CANCEL,
            border_radius=10,
        )
        label(surface, "Cancel", *CANCEL.center, 20, anchor="center")
        pygame.draw.rect(
            surface,
            "#adffda" if START.collidepoint(mouse) else MINT,
            START,
            border_radius=10,
        )
        label(
            surface,
            "Start experiment",
            *START.center,
            20,
            DARK,
            bold=True,
            anchor="center",
        )
