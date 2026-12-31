from collections import deque
from datetime import datetime
from math import sin
from pathlib import Path
from time import monotonic

import pygame

from . import cohorts
from . import constants as c
from .aquarium import Aquarium
from .charts import plot
from .dialog import Dialog
from .experiments import observations, save_series
from .graphics import DARK, DIM, MINT, PANEL, RULE, WHITE, label
from .lineage import CLOSE, GOLD, TRAITS, Gallery, draw_portrait, trait_value
from .map_controls import REEF, Navigation
from .physics import top_speed
from .simulation import Settings, World
from .swimmers import draw_swimmer

SIZE = (1600, 900)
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
BACK = pygame.Rect(1248, 114, 162, 41)
FOLLOW = pygame.Rect(1419, 114, 136, 41)
COMPARE = pygame.Rect(1251, 807, 302, 45)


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
        self.reef = Aquarium(REEF.size, settings.map_scale)
        self.navigation = Navigation(self.reef)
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
        self.navigation.reset(settings.map_scale)
        self.gallery = None
        self.can_compare_ages = settings.split_lifespan and settings.mutation == 0
        self.compare_ages = self.can_compare_ages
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
        if self.selected and self.world.pedigree[self.selected].died_at is not None:
            self.tell(f"Swimmer {self.selected} died")
            self.navigation.follow = False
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
        if self.can_compare_ages and cohorts.TOGGLE.collidepoint(pos):
            self.compare_ages = not self.compare_ages
            self.selected = self.focus = None
            self.navigation.follow = False
            return
        if self.navigation.control(pos):
            return
        if REEF.collidepoint(pos):
            self.navigation.follow = False
            mouse = self.reef.camera.world((pos[0] - REEF.x, pos[1] - REEF.y))

            def distance(fish):
                return abs(mouse - self.reef.pose(fish, self.fraction)[0])

            fish = min(self.world.fish, key=distance, default=None)
            self.selected = (
                fish.uid
                if fish
                and distance(fish) < max(12 / self.reef.scale, fish.genes.length * 0.62)
                else None
            )
            self.focus = None
        elif self.selected:
            if BACK.collidepoint(pos):
                self.selected = None
                self.navigation.follow = False
            elif FOLLOW.collidepoint(pos):
                self.follow()
            elif (
                COMPARE.collidepoint(pos) and self.world.pedigree[self.selected].parents
            ):
                self.gallery = Gallery(self.world, self.selected, None)
        elif self.compare_ages:
            return
        elif (
            self.focus is not None
            and COMPARE.collidepoint(pos)
            and self.world.population()[self.focus]
        ):
            self.gallery = Gallery(self.world, None, self.focus)
        else:
            for i, box in enumerate(ROWS):
                if box.collidepoint(pos):
                    self.focus = None if self.focus == i else i

    @property
    def fraction(self):
        return 1 + self.instant - self.world.tick

    def follow(self):
        if self.selected:
            if self.navigation.follow:
                self.navigation.follow = False
            else:
                self.navigation.track(self.world.pedigree[self.selected], self.fraction)

    def handle(self, event):
        if self.gallery:
            if (event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE) or (
                event.type == pygame.MOUSEBUTTONDOWN and CLOSE.collidepoint(event.pos)
            ):
                self.gallery = None
            return
        if self.dialog is not None:
            result = self.dialog.handle(event)
            if result is not None:
                self.dialog = None
                if isinstance(result, Settings):
                    self.reset(result)
            return
        released = (
            self.navigation.drag is not None and event.type == pygame.MOUSEBUTTONUP
        )
        if self.navigation.handle(event):
            return
        if released and REEF.collidepoint(event.pos):
            self.click(event.pos)
        elif event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                self.selected = self.focus = None
                self.navigation.follow = False
            elif event.key == pygame.K_c and self.can_compare_ages:
                self.click(cohorts.TOGGLE.center)
            elif event.key == pygame.K_f:
                self.follow()
            elif event.key in (pygame.K_EQUALS, pygame.K_PLUS, pygame.K_KP_PLUS):
                self.navigation.zoom(1)
            elif event.key in (pygame.K_MINUS, pygame.K_KP_MINUS):
                self.navigation.zoom(-1)
            elif event.key == pygame.K_0:
                self.navigation.reset(self.world.settings.map_scale)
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
        if self.can_compare_ages:
            button(
                surface,
                cohorts.TOGGLE,
                "Show species" if self.compare_ages else "Show age limits",
                mouse,
            )
        elif REEF.collidepoint(mouse):
            tip = (
                "Drag to pan  /  0 to reset"
                if self.reef.camera.zoom > 1
                else "Scroll to zoom  /  Click a fish"
            )
            label(surface, tip, 568, 47, 16, DIM)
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
        if self.focus is not None:
            members = [f for f in w.fish if f.kind == self.focus]
            label(
                surface,
                c.NAMES[self.focus],
                1257,
                731,
                21,
                c.COLORS[self.focus],
                bold=True,
            )
            label(
                surface,
                f"{w.births[self.focus]} births",
                1546,
                731,
                17,
                DIM,
                anchor="midright",
            )
            if members:
                ages = [f.lifespan for f in members]
                label(
                    surface,
                    f"Lifespan range   {min(ages)}–{max(ages)} s",
                    1257,
                    771,
                    17,
                    WHITE,
                )
                button(surface, COMPARE, "Compare shapes", mouse, True)
            else:
                label(surface, "Extinct in this run", 1257, 771, 17, DIM)
            return
        metrics = (
            ("Births", sum(w.births)),
            ("Caught", sum(w.eaten)),
            ("Food", w.food_count),
            ("Max generation", max((f.generation for f in w.fish), default=0)),
        )
        for i, (name, value) in enumerate(metrics):
            x, y = 1258 + 150 * (i % 2), 726 + 72 * (i // 2)
            label(surface, name, x, y, 16, DIM)
            label(surface, value, x, y + 29, 22, WHITE, mono=True, bold=True)

    def inspector(self, surface, mouse):
        fish = self.world.pedigree[self.selected]
        button(
            surface,
            BACK,
            "<  Age limits" if self.compare_ages else "<  Population",
            mouse,
        )
        button(
            surface,
            FOLLOW,
            "Following" if self.navigation.follow else "Follow",
            mouse,
            self.navigation.follow,
        )
        draw_portrait(surface, fish, 1400, 245, 135, fish.stroke)
        label(
            surface,
            f"{c.NAMES[fish.kind]}  #{fish.uid}",
            1402,
            337,
            24,
            c.COLORS[fish.kind],
            bold=True,
            anchor="center",
        )
        action = "Retired" if fish.retired else fish.action
        label(
            surface,
            f"{action}    /    Gen {fish.generation}",
            1402,
            368,
            17,
            DIM,
            anchor="center",
        )
        total = fish.brood_limit or "∞"
        label(
            surface, f"Age  {int(fish.age)} / {fish.lifespan} s", 1252, 408, 16, WHITE
        )
        label(
            surface,
            f"Broods  {fish.broods} / {total}",
            1550,
            408,
            16,
            WHITE,
            anchor="midright",
        )
        label(surface, f"Energy  {fish.reserve:.0%}", 1252, 437, 16, WHITE)
        label(
            surface,
            f"Speed  {top_speed(fish.genes):.1f}",
            1550,
            437,
            16,
            WHITE,
            anchor="midright",
        )
        pygame.draw.line(surface, RULE, (1252, 462), (1550, 462))
        label(surface, "Traits", 1252, 489, 19, WHITE, bold=True)
        if fish.changes:
            label(surface, "Gold = mutation", 1550, 489, 15, GOLD, anchor="midright")
        for i, (name, field) in enumerate(TRAITS.items()):
            value = getattr(fish.genes, name)
            color = GOLD if name in fish.changes else MINT
            y = 525 + 30 * i
            label(surface, field, 1252, y, 16, DIM)
            ratio = value / c.MAX_LENGTH if name == "length" else value
            pygame.draw.rect(surface, RULE, (1370, y - 3, 93, 6), border_radius=3)
            pygame.draw.rect(
                surface, color, (1370, y - 3, round(93 * ratio), 6), border_radius=3
            )
            label(
                surface,
                trait_value(fish, name),
                1550,
                y,
                16,
                color,
                mono=True,
                anchor="midright",
            )
        if fish.parents:
            button(surface, COMPARE, "Compare parents", mouse, True)
        else:
            label(surface, "Founding generation", 1400, 829, 17, DIM, anchor="center")

    def draw(self, surface, mouse=(-1, -1)):
        surface.fill(DARK)
        self.controls(surface, mouse)
        if self.selected and self.navigation.follow:
            self.navigation.track(self.world.pedigree[self.selected], self.fraction)
        self.reef.draw(
            surface.subsurface(REEF),
            self.world,
            self.fraction,
            self.selected,
            self.energy,
            self.focus,
        )
        if self.compare_ages and not self.selected:
            cohorts.markers(
                surface.subsurface(REEF), self.reef, self.world, self.fraction
            )
        self.navigation.draw(surface, self.world, mouse)
        pygame.draw.rect(surface, PANEL, PANE, border_radius=18)
        if self.selected:
            self.inspector(surface, mouse)
        elif self.compare_ages:
            cohorts.draw(surface, self.world)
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
        if self.gallery:
            self.gallery.draw(surface, mouse)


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
            if event.type == pygame.MOUSEWHEEL:
                event.pos = tuple(mouse)
            if event.type in (
                pygame.MOUSEBUTTONDOWN,
                pygame.MOUSEBUTTONUP,
                pygame.MOUSEMOTION,
            ):
                event.pos = tuple((pygame.Vector2(event.pos) - bounds.topleft) * factor)
            app.handle(event)
        if not app.paused and not app.dialog and not app.gallery:
            app.advance_to(app.instant + elapsed * c.HZ * app.speed)
        app.draw(canvas, tuple(mouse))
        screen.fill(DARK)
        screen.blit(pygame.transform.smoothscale(canvas, bounds.size), bounds)
        pygame.display.flip()
    pygame.quit()
