from cmath import rect
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from math import ceil, floor, tau
from random import Random

from . import constants as c
from .genetics import founders, inherit
from .physics import Body
from .settings import Settings


@dataclass(slots=True, kw_only=True)
class Fish(Body):
    uid: int
    kind: int
    age: float
    lifespan: float
    capacity: float
    energy: float
    born_at: int = 0
    died_at: int | None = None
    cause: str = ""
    brood_limit: int = 0
    broods: int = 0
    bites: int = 0
    retired_bites: int = 0
    subsidized_bites: int = 0
    generation: int = 0
    hunt_from: int = 0
    action: str = "Cruising"
    heading: complex = 1
    effort: float = 0.5
    neighbors: int = 0
    memory: complex | None = None
    recall_until: float = 0

    ready_at: float = 0
    parents: tuple[int, ...] = ()
    changes: tuple[str, ...] = ()

    @property
    def retired(self):
        return 0 < self.brood_limit <= self.broods

    @property
    def fertile(self):
        return (
            not self.retired
            and self.age >= self.ready_at
            and self.reserve >= c.COURTSHIP_RESERVE
        )

    @property
    def reserve(self):
        return self.energy / self.capacity

    def can_eat(self, other):
        return (
            self.kind == c.HUNTER
            and other.kind != c.HUNTER
            and other.genes.length < self.genes.length * c.MAX_PREY_RATIO
        )

    def metabolism(self, thinking):
        g = self.genes
        size = g.length / c.REFERENCE_LENGTH
        rest = c.REST_COST + c.MUSCLE_COST * g.muscle**2
        brain = c.BRAIN_COST * g.cognition**2 if thinking else 0
        motion = c.SWIM_COST * (self.speed / 80) ** 2
        motion *= 1 + c.TAIL_COST * (g.tail - 0.5)
        return (rest + brain + motion) * size**0.34


@dataclass(frozen=True, slots=True)
class Event:
    tick: int
    pos: complex
    action: str
    kind: int
    uid: int


def unit(vector):
    return vector / abs(vector) if vector else 0j


def cell(pos):
    return floor(pos.real / c.SIGHT), floor(pos.imag / c.SIGHT)


def index(items, position):
    bins = defaultdict(list)
    for item in items:
        bins[cell(position(item))].append(item)
    return bins


def nearby(bins, key, reach=1):
    x, y = key
    return [
        item
        for i in range(x - reach, x + reach + 1)
        for j in range(y - reach, y + reach + 1)
        for item in bins.get((i, j), ())
    ]


class World:
    def __init__(self, settings=None, *, breeding=True):
        settings = settings or Settings()
        self.settings = settings
        self.breeding = breeding
        self.rng = Random(settings.seed)
        founder_rng = Random(settings.seed ^ 439)
        self.width = settings.width
        self.height = settings.height
        self.habitat_rng = Random(settings.seed ^ 9227)
        self.genetics = Random(settings.seed ^ 5321)
        self.blooms = Random(settings.seed ^ 711)
        self.tick = 0
        self.next_uid = 1
        self.births = [0] * len(c.NAMES)
        self.aged = [0] * len(c.NAMES)
        self.starved = [0] * len(c.NAMES)
        self.eaten = [0] * len(c.NAMES)
        self.events = deque(maxlen=256)
        self.fish = []
        self.pedigree = {}
        self.capacity_ticks = 0
        self.algae = {}
        self.plankton = {}
        self.expiry = deque()
        self.beds = [
            self.point(self.blooms, 75) for _ in range(c.BEDS * settings.map_scale**2)
        ]
        supply = round(c.FOOD_RESERVE_SECONDS * settings.algae_rate)
        for i in range(supply):
            self.grow(round((i - supply) * c.HZ / settings.algae_rate))
        for kind in range(len(c.NAMES)):
            for i, genes in enumerate(founders(kind, settings, founder_rng)):
                pos = self.point(self.rng)
                if kind == 0:
                    if i % 7 == 0:
                        center = self.point(self.rng, 125)
                        angle = self.rng.random() * tau
                    pos = center + rect(self.rng.uniform(24, 94), tau * i / 7)
                fish = self.create(kind, genes, pos)
                if kind == 0:
                    fish.angle = angle + self.rng.uniform(-0.42, 0.42)
                fish.age = self.rng.uniform(0.25, 1) * min(
                    26, settings.lifespan_min * 0.8
                )
                fish.energy = fish.capacity * self.rng.uniform(0.46, 0.84)
                self.fish.append(fish)

    @property
    def food_count(self):
        return len(self.algae) + len(self.plankton)

    def filter_feeds(self, fish):
        return self.settings.habitats and fish.kind == c.FILTER

    def fits_kelp(self, fish, pos):
        west = pos.real / (self.width * c.SHALLOWS)
        gap = c.KELP_GAP + west * (c.REEF_EDGE_GAP - c.KELP_GAP)
        return fish.genes.length * (0.6 + 0.8 * fish.genes.depth) <= gap

    def can_reach(self, fish, pos):
        return (
            not self.settings.habitats
            or fish.kind == c.FILTER
            or pos.real >= self.width * c.SHALLOWS
            or self.fits_kelp(fish, pos)
        )

    def point(self, rng, border=60):
        return complex(
            rng.uniform(border, self.width - border),
            rng.uniform(border, self.height - border),
        )

    def grow(self, born_at=None):
        rng = self.blooms
        pos = self.point(rng, 30)
        if rng.random() < c.BED_CHANCE:
            candidate = rng.choice(self.beds) + complex(
                rng.gauss(0, c.BED_SPREAD), rng.gauss(0, c.BED_SPREAD)
            )
            if (
                25 < candidate.real < self.width - 25
                and 25 < candidate.imag < self.height - 25
            ):
                pos = candidate
        fraction = (
            c.PLANKTON_WEST
            + (c.PLANKTON_EAST - c.PLANKTON_WEST) * pos.real / self.width
        )
        pelagic = self.settings.habitats and self.habitat_rng.random() < fraction
        resource = self.plankton if pelagic else self.algae
        resource[pos] = self.tick if born_at is None else born_at
        self.expiry.append((resource[pos] + c.FOOD_LIFETIME * c.HZ, pos))

    def create(self, kind, genes, pos):
        size = genes.length / c.REFERENCE_LENGTH
        capacity = c.CAPACITY * size**0.82 * (1 + c.DEPTH_STORAGE * (genes.depth - 0.5))
        fish = Fish(
            genes,
            pos,
            angle=self.rng.random() * tau,
            stroke=self.rng.random() * tau,
            kind=kind,
            uid=self.next_uid,
            capacity=capacity,
            age=0,
            energy=0,
            ready_at=c.MATURE_AT * size**0.7,
            lifespan=self.settings.lifespan(genes),
            brood_limit=self.settings.brood_limit,
            born_at=self.tick,
        )
        self.pedigree[fish.uid] = fish
        self.next_uid += 1
        return fish

    def event(self, fish, action):
        self.events.append(Event(self.tick, fish.pos, action, fish.kind, fish.uid))

    def die(self, fish, cause):
        fish.died_at = self.tick
        fish.cause = cause
        fish.energy = 0
        self.event(fish, cause)
        if cause == "caught":
            self.eaten[fish.kind] += 1
        elif cause == "aged":
            self.aged[fish.kind] += 1
        else:
            self.starved[fish.kind] += 1

    def population(self):
        counts = Counter(f.kind for f in self.fish)
        return tuple(counts[i] for i in range(len(c.NAMES)))

    def decide(self, fish, others, food):
        g = fish.genes
        brain = g.cognition if self.settings.thinking else 0
        social = g.social if self.settings.schooling else 0
        separation = alignment = cohesion = 0j
        fear = c.FEAR_DISTANCE * (0.8 + 0.5 * brain)
        danger = prey = mate = None
        courting = self.breeding and fish.fertile
        sight = c.HUNTER_SIGHT if fish.kind == c.HUNTER else c.SIGHT
        mate_distance = prey_distance = sight
        fish.neighbors = 0
        for other in others:
            if other is fish or other.energy <= 0:
                continue
            delta = other.pos - fish.pos
            distance = abs(delta)
            if distance > sight:
                continue
            if (
                courting
                and other.kind == fish.kind
                and distance < mate_distance
                and other.fertile
            ):
                mate, mate_distance = other, distance
            if other.kind == fish.kind and distance < c.SCHOOL_RADIUS:
                alignment += rect(1, other.angle)
                cohesion += delta
                fish.neighbors += 1
            if distance < fear and other.can_eat(fish):
                danger, fear = other, distance
            if fish.can_eat(other) and distance < prey_distance:
                prey, prey_distance = other, distance
            space = 0.36 * (g.length + other.genes.length)
            if distance < space and not fish.can_eat(other):
                separation -= unit(delta) * (1 - distance / space)

        group = social * (0.6 * unit(alignment) + 0.42 * unit(cohesion))
        aim = rect(0.52, fish.angle + self.rng.uniform(-0.65, 0.65)) + group
        effort, mode = 0.46, "Schooling" if social and fish.neighbors else "Cruising"
        if danger is not None:
            aim = (
                unit(fish.pos - danger.pos - danger.velocity * (0.25 * brain))
                + 0.2 * group
            )
            effort, mode = 1, "Escaping"
        elif mate is not None:
            aim = unit(mate.pos - fish.pos)
            effort, mode = 0.63, "Courting"
        elif prey and fish.reserve < c.HUNT_BELOW and self.tick >= fish.hunt_from:
            aim = unit(
                prey.pos
                + prey.velocity * min(0.75, prey_distance / 110) * brain
                - fish.pos
            )
            effort, mode = 1, "Hunting"
        elif fish.kind != c.HUNTER and fish.reserve < c.FULL:
            distance = c.SIGHT * (0.57 + 0.43 * brain)
            best = None
            for pos in food:
                d = abs(fish.pos - pos)
                if d < distance and self.can_reach(fish, pos):
                    best, distance = pos, d
            if best is not None:
                aim = unit(best - fish.pos) + 0.26 * group
                effort, mode = 0.67, "Grazing"
            elif fish.memory is not None and fish.age < fish.recall_until:
                if abs(fish.pos - fish.memory) < 30:
                    fish.memory = None
                else:
                    aim = unit(fish.memory - fish.pos) + 0.35 * group
                    effort, mode = 0.55, "Recalling"
        margin = 32 + g.length * 0.63
        x, y = fish.pos.real, fish.pos.imag
        edge = complex(
            max(0, margin - x) - max(0, x + margin - self.width),
            max(0, margin - y) - max(0, y + margin - self.height),
        )
        fish.heading = aim + 1.6 * separation + 2.4 * edge / margin
        fish.effort, fish.action = effort, mode

    def eat(self, fish, others, food):
        if fish.kind == c.HUNTER:
            if self.tick < fish.hunt_from or fish.reserve >= c.HUNT_BELOW:
                return
            prey = None
            nearest = float("inf")
            for candidate in others:
                if candidate.energy <= 0 or not fish.can_eat(candidate):
                    continue
                distance = abs(candidate.pos - fish.pos)
                reach = (
                    c.STRIKE_RANGE * fish.genes.length + 0.15 * candidate.genes.length
                )
                if distance <= reach and distance < nearest:
                    prey, nearest = candidate, distance
            if prey is not None:
                crowd = prey.neighbors if self.settings.schooling else 0
                cover = (
                    self.settings.habitats
                    and prey.pos.real < self.width * c.SHALLOWS
                    and self.fits_kelp(prey, prey.pos)
                )
                difficulty = (
                    1 + c.CONFUSION * crowd + (c.SHELTER_CONFUSION if cover else 0)
                )
                if self.rng.random() * difficulty > 1:
                    fish.hunt_from = self.tick + c.HZ
                    return
                fish.energy = min(
                    fish.capacity, fish.energy + c.PREY_YIELD * prey.capacity
                )
                fish.hunt_from = self.tick + ceil(self.settings.digestion * c.HZ)
                self.die(prey, "caught")
                return
        elif fish.reserve < c.FULL:
            reach = (
                c.FILTER_REACH if fish.kind == c.FILTER else c.GRAZE_REACH
            ) * fish.genes.length + 4
            resource = self.plankton if self.filter_feeds(fish) else self.algae
            for pos in food:
                if (
                    abs(pos - fish.pos) <= reach
                    and pos in resource
                    and self.can_reach(fish, pos)
                ):
                    fish.bites += 1
                    if fish.retired:
                        fish.retired_bites += 1
                    if self.settings.subsidy and fish.retired:
                        fish.subsidized_bites += 1
                    else:
                        del resource[pos]
                    fish.energy = min(fish.capacity, fish.energy + c.ENERGY_PER_BITE)
                    if self.settings.thinking:
                        fish.memory = pos
                        fish.recall_until = fish.age + 25 * fish.genes.cognition**2
                    self.event(fish, "fed")
                    return

    def pair(self, a, b):
        if a is b or a.kind != b.kind or not a.fertile or not b.fertile:
            return None
        if abs(a.pos - b.pos) > c.PAIR_RANGE + 0.16 * (a.genes.length + b.genes.length):
            return None
        genes, changes = inherit(
            a.genes, b.genes, self.settings.mutation, self.genetics
        )
        child = self.create(a.kind, genes, (a.pos + b.pos) / 2)
        child.generation = max(a.generation, b.generation) + 1
        child.parents = (a.uid, b.uid)
        child.changes = changes
        for parent in (a, b):
            contribution = c.DONATION * parent.capacity
            parent.energy -= contribution
            parent.broods += 1
            child.energy += contribution * c.TRANSFER
            parent.ready_at = (
                parent.age
                + c.RECOVERY * (parent.genes.length / c.REFERENCE_LENGTH) ** 0.7
            )
        child.energy = min(child.capacity, child.energy)
        self.births[a.kind] += 1
        self.event(child, "born")
        return child

    def step(self):
        self.tick += 1
        rate = self.settings.algae_rate
        due = floor(self.tick * rate / c.HZ) - floor((self.tick - 1) * rate / c.HZ)
        while self.expiry and self.expiry[0][0] <= self.tick:
            _, pos = self.expiry.popleft()
            self.algae.pop(pos, None)
            self.plankton.pop(pos, None)
        for _ in range(due):
            self.grow()
        schools = index(self.fish, lambda f: f.pos)
        blooms = index(self.algae, lambda pos: pos)
        plankton = index(self.plankton, lambda pos: pos)
        regions = {
            key: (
                nearby(schools, key),
                nearby(blooms, key),
                nearby(plankton, key) if plankton else (),
            )
            for key in schools
        }
        for fish in self.fish:
            if (self.tick + fish.uid) % 2 == 0 or self.tick == 1:
                others, greens, drifting = regions[cell(fish.pos)]
                if fish.kind == c.HUNTER:
                    others = nearby(
                        schools, cell(fish.pos), ceil(c.HUNTER_SIGHT / c.SIGHT)
                    )
                self.decide(
                    fish, others, drifting if self.filter_feeds(fish) else greens
                )
        for fish in self.fish:
            fish.swim(fish.heading, fish.effort)
            fish.contain(self.width, self.height)
            fish.age += c.DT
            fish.energy -= c.DT * fish.metabolism(self.settings.thinking)
            if fish.age >= fish.lifespan - 1e-8:
                self.die(fish, "aged")
            elif fish.energy <= 0:
                self.die(fish, "starved")
        order = self.fish.copy()
        self.rng.shuffle(order)
        for fish in order:
            if fish.energy <= 0:
                continue
            key = cell(fish.pos)
            if key not in regions:
                regions[key] = (
                    nearby(schools, key),
                    nearby(blooms, key),
                    nearby(plankton, key),
                )
            others, greens, drifting = regions[key]
            self.eat(fish, others, drifting if self.filter_feeds(fish) else greens)
        self.fish = [fish for fish in self.fish if fish.energy > 0]
        if self.breeding:
            for fish in order:
                if len(self.fish) >= c.MAX_POPULATION:
                    self.capacity_ticks += 1
                    break
                if fish.fertile:
                    for other in regions[cell(fish.pos)][0]:
                        child = self.pair(fish, other)
                        if child is not None:
                            self.fish.append(child)
                            break
