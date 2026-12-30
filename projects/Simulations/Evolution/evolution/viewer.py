from collections import deque
from datetime import datetime
from math import sin
from pathlib import Path
from time import monotonic

import pygame

from . import constants as c
from .aquarium import Aquarium
from .charts import plot
from .dialog import Dialog
from .experiments import observations, save_series
from .graphics import DARK, DIM, MINT, PANEL, RULE, WHITE, label
from .physics import top_speed
from .simulation import Settings, World
from .swimmers import draw_swimmer

SIZE = (1600, 900)
REEF = pygame.Rect(28, 98, 1184, 666)
PANE = pygame.Rect(1232, 98, 340, 774)
SPEEDS = (0.5, 1, 2, 5, 10, 25)
HOVER = "#244651"
ACTIONS = {
    "save": pygame.Rect(1184, 22, 139, 49),
    "new": pygame.Rect(1336, 22, 236, 49),
    "play": pygame.Rect(28, 800, 123, 54),
    "step": pygame.Rect(162, 800, 80, 54),
    "restart": pygame.Rect(253, 800, 111, 54),
    "energy": pygame.Rect(1040, 800, 172, 54),
}
RATES = [pygame.Rect(508 + 75 * i, 804, 71, 46) for i in range(len(SPEEDS))]
ROWS = [pygame.Rect(1246, 352 + 65 * i, 312, 64) for i in range(len(c.NAMES))]
BACK = pygame.Rect(1248, 114, 307, 45)


def button(surface, box, title, mouse, active=False):
    hovered = box.collidepoint(mouse)
    bg = ("#a6ffdb" if hovered else MINT) if active else (HOVER if hovered else PANEL)
    pygame.draw.rect(surface, bg, box, border_radius=10)
    label(
        surface,
        title,
        *box.center,
        18,
        DARK if active else WHITE,
        bold=active,
        anchor="center",
    )


def logo(surface):
    for i in range(3):
        points = [(30 + j, 39 + i * 8 + round(4 * sin(j * 0.143))) for j in range(44)]
        pygame.draw.lines(surface, MINT, False, points, 3)
        pygame.draw.aalines(surface, MINT, False, points)
    label(surface, "Evolution Lab", 93, 47, 30, WHITE, bold=True)


class Viewer:
    def __init__(self, settings, seconds=None):
        self.reef = Aquarium(REEF.size)
        self.dialog = None
        self.energy = False
        self.speed = 1
        self.notice = ""
        self.notice_until = 0
        self.reset(settings, seconds)

    def reset(self, settings, seconds=None):
        self.notice_until = 0
        self.world = World(settings)
        self.duration = seconds
        self.reef.before.clear()
        self.paused = seconds == 0
        self.instant = 0
        self.selected = None
        self.focus = None
        self.history = deque([(0, self.world.population())], maxlen=121)
        self.rows = list(observations(self.world))

    def advance_to(self, instant):
        if self.duration is not None and instant >= self.duration * c.HZ:
            instant = self.duration * c.HZ
            self.paused = True
        self.instant = instant
        while self.world.tick < instant:
            self.reef.advance(self.world)
            if self.world.tick % c.HZ == 0:
                self.history.append((self.world.tick // c.HZ, self.world.population()))
                self.rows.extend(observations(self.world))
        if self.selected and not any(f.uid == self.selected for f in self.world.fish):
            self.tell(f"Swimmer {self.selected} died")
            self.selected = None

    def tell(self, message):
        self.notice = message
        self.notice_until = monotonic() + 3.5

    def save(self):
        stamp = datetime.now().strftime("%Y%m%d-%H%M%S-%f")
        path = Path("output") / f"reef-{stamp}"
        try:
            save_series(path, self.world.settings, self.history[-1][0], 1, self.rows)
        except OSError as exc:
            self.tell(f"Save failed · {exc.strerror}")
        else:
            self.tell(f"Saved through {self.history[-1][0]} s   /   {path}")
            print(f"Saved {path.resolve()}", flush=True)

    def command(self, key):
        if key == "play":
            if self.duration is not None and self.instant >= self.duration * c.HZ:
                self.reset(self.world.settings, self.duration)
            else:
                self.paused = not self.paused
        elif key == "new":
            self.dialog = Dialog(self.world.settings)
        elif key == "step":
            self.paused = True
            self.advance_to(self.instant + 1)
        elif key == "restart":
            self.reset(self.world.settings, self.duration)
        elif key == "energy":
            self.energy = not self.energy
        elif key == "save":
            self.save()

    def click(self, pos):
        for key, box in ACTIONS.items():
            if box.collidepoint(pos):
                self.command(key)
                return
        for speed, box in zip(SPEEDS, RATES, strict=True):
            if box.collidepoint(pos):
                self.speed = speed
                return
        if REEF.collidepoint(pos):
            mouse = complex(pos[0] - REEF.x, pos[1] - REEF.y) / self.reef.scale
            fish = min(self.world.fish, key=lambda f: abs(mouse - f.pos), default=None)
            self.selected = (
                fish.uid
                if fish and abs(mouse - fish.pos) < max(18, fish.genes.length * 0.6)
                else None
            )
            self.focus = None
        elif self.selected:
            if BACK.collidepoint(pos):
                self.selected = None
        else:
            for i, box in enumerate(ROWS):
                if box.collidepoint(pos):
                    self.focus = None if self.focus == i else i

    def handle(self, event):
        if self.dialog is not None:
            result = self.dialog.handle(event)
            if result is not None:
                self.dialog = None
                if isinstance(result, Settings):
                    self.reset(result)
            return
        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.selected = self.focus = None
            keys = {
                pygame.K_n: "new",
                pygame.K_r: "restart",
                pygame.K_SPACE: "play",
                pygame.K_RIGHT: "step",
                pygame.K_e: "energy",
                pygame.K_s: "save",
            }
            self.command(keys.get(event.key))
        elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            self.click(event.pos)

    def controls(self, surface, mouse):
        logo(surface)
        world = self.world
        pygame.draw.line(surface, RULE, (324, 27), (324, 67))
        label(surface, f"Seed {world.settings.seed}", 354, 47, 20, DIM, mono=True)
        if REEF.collidepoint(mouse):
            label(surface, "Click a swimmer to inspect", 579, 47, 17, DIM)
        elif any(rect.collidepoint(mouse) for rect in ROWS) and not self.selected:
            label(surface, "Click to highlight a species", 579, 47, 17, DIM)
        minutes, seconds = divmod(round(self.instant) / c.HZ, 60)
        label(
            surface,
            f"{int(minutes):02d}:{seconds:04.1f}",
            1140,
            48,
            25,
            WHITE,
            mono=True,
            anchor="midright",
        )
        state = (
            "PAUSED"
            if self.paused
            else ("REPLAY" if self.duration is not None else "LIVE")
        )
        pygame.draw.circle(surface, DIM if self.paused else MINT, (885, 47), 5)
        label(
            surface,
            state,
            900,
            47,
            16,
            DIM if self.paused else MINT,
            mono=True,
            bold=True,
        )
        titles = {
            "save": "Save run",
            "new": "+  New experiment",
            "play": "Play" if self.paused else "Pause",
            "step": "Step",
            "restart": "Restart",
            "energy": "Energy bars",
        }
        for key, rect in ACTIONS.items():
            button(
                surface,
                rect,
                titles[key],
                mouse,
                key in ("new", "play") or (key == "energy" and self.energy),
            )
        label(surface, "Speed", 413, 827, 18, DIM)
        for rate, rect in zip(SPEEDS, RATES, strict=True):
            button(surface, rect, f"{rate:g}x", mouse, rate == self.speed)

    def population(self, surface, mouse):
        w = self.world
        label(surface, "Population", 1257, 139, 24, WHITE, bold=True)
        label(surface, len(w.fish), 1547, 139, 31, WHITE, bold=True, anchor="midright")
        plot(
            surface,
            pygame.Rect(1293, 192, 250, 109),
            self.history,
            max(30, self.history[-1][0]),
            14,
        )
        for i, count in enumerate(w.population()):
            box = ROWS[i]
            y = box.centery
            if box.collidepoint(mouse) or self.focus == i:
                pygame.draw.rect(surface, HOVER, box, border_radius=10)
            draw_swimmer(
                surface,
                i,
                (1285, y),
                -0.12,
                57,
                c.ARCHETYPES[i].streamline,
                self.instant * 0.25 + i,
            )
            label(surface, c.NAMES[i], 1331, y - 11, 19, c.COLORS[i], bold=True)
            label(surface, c.ROLES[i], 1331, y + 12, 15, DIM)
            label(
                surface,
                str(count),
                1545,
                y,
                22,
                WHITE if count else DIM,
                mono=True,
                anchor="midright",
            )
        pygame.draw.line(surface, RULE, (1256, 695), (1548, 695))
        metrics = (
            ("Births", sum(w.births)),
            ("Caught", sum(w.eaten)),
            ("Algae", len(w.algae)),
            ("Max generation", max((f.generation for f in w.fish), default=0)),
        )
        for i, (name, value) in enumerate(metrics):
            x, y = 1258 + 150 * (i % 2), 726 + 72 * (i // 2)
            label(surface, name, x, y, 16, DIM)
            label(surface, value, x, y + 29, 22, WHITE, mono=True, bold=True)

    def inspector(self, surface, mouse):
        fish = next(f for f in self.world.fish if f.uid == self.selected)
        button(surface, BACK, "<   Population", mouse)
        draw_swimmer(
            surface,
            fish.kind,
            (1400, 240),
            -0.18,
            160,
            fish.genes.streamline,
            fish.stroke,
        )
        label(
            surface,
            f"{c.NAMES[fish.kind]}  #{fish.uid}",
            1402,
            322,
            25,
            c.COLORS[fish.kind],
            bold=True,
            anchor="center",
        )
        label(surface, fish.action, 1402, 355, 19, DIM, anchor="center")
        tracking = (
            ("Energy", f"{fish.reserve:.0%}"),
            ("Age", f"{fish.age:.1f} s"),
            ("Generation", str(fish.generation)),
            ("Parents", " + ".join(map(str, fish.parents)) or "Founder"),
            ("Top speed", f"{top_speed(fish.genes):.1f}"),
        )
        for i, (name, value) in enumerate(tracking):
            label(surface, name, 1257, 407 + i * 34, 17, DIM)
            label(
                surface,
                value,
                1548,
                407 + i * 34,
                17,
                WHITE,
                mono=True,
                anchor="midright",
            )
        pygame.draw.line(surface, RULE, (1257, 579), (1548, 579))
        label(surface, "Traits", 1257, 613, 21, WHITE, bold=True)
        if fish.changes:
            label(
                surface, "Gold = mutation", 1548, 613, 15, "#ffca72", anchor="midright"
            )
        for i, (field, value) in enumerate(fish.genes._asdict().items()):
            color = "#ffca72" if field in fish.changes else MINT
            y = 659 + 42 * i
            label(surface, field.capitalize(), 1257, y, 17, DIM)
            ratio = value / c.MAX_LENGTH if not i else value
            pygame.draw.rect(surface, RULE, (1360, y - 3, 99, 6), border_radius=3)
            pygame.draw.rect(
                surface, color, (1360, y - 3, round(99 * ratio), 6), border_radius=3
            )
            label(
                surface,
                f"{value:.2f}",
                1547,
                y,
                17,
                color,
                mono=True,
                anchor="midright",
            )

    def draw(self, surface, mouse=(-1, -1)):
        surface.fill(DARK)
        self.controls(surface, mouse)
        self.reef.draw(
            surface.subsurface(REEF),
            self.world,
            self.instant - self.world.tick + 1,
            self.selected,
            self.energy,
            self.focus,
        )
        pygame.draw.rect(surface, PANEL, PANE, border_radius=18)
        if self.selected:
            self.inspector(surface, mouse)
        else:
            self.population(surface, mouse)
        if monotonic() < self.notice_until or not self.world.fish:
            message = (
                self.notice
                if monotonic() < self.notice_until
                else "All lineages extinct   /   Start a new experiment"
            )
            pygame.draw.rect(surface, DARK, (250, 679, 740, 52), border_radius=12)
            label(surface, message, 620, 705, 18, MINT, anchor="center")
        if self.dialog:
            self.dialog.draw(surface, mouse)


def watch(settings, seconds=None):
    pygame.display.init()
    pygame.display.set_caption("Evolution Lab")
    width, height = pygame.display.get_desktop_sizes()[0]
    scale = min((width - 60) / SIZE[0], (height - 120) / SIZE[1], 1)
    screen = pygame.display.set_mode(
        (int(SIZE[0] * scale), int(SIZE[1] * scale)), pygame.RESIZABLE
    )
    canvas = pygame.Surface(SIZE)
    app = Viewer(settings, seconds)
    clock = pygame.time.Clock()
    running = True
    while running:
        elapsed = min(0.2, clock.tick(60) / 1000)
        bounds = canvas.get_rect().fit(screen.get_rect())
        factor = SIZE[0] / max(bounds.width, 1)
        mouse = (pygame.Vector2(pygame.mouse.get_pos()) - bounds.topleft) * factor
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
                break
            if event.type == pygame.MOUSEBUTTONDOWN:
                event.pos = tuple((pygame.Vector2(event.pos) - bounds.topleft) * factor)
            app.handle(event)
        if not app.paused and not app.dialog:
            app.advance_to(app.instant + elapsed * c.HZ * app.speed)
        app.draw(canvas, tuple(mouse))
        screen.fill(DARK)
        screen.blit(pygame.transform.smoothscale(canvas, bounds.size), bounds)
        pygame.display.flip()
    pygame.quit()
