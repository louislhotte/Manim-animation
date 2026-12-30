from cmath import rect
from collections import Counter, defaultdict, deque
from dataclasses import dataclass
from math import ceil, floor, tau
from random import Random

from . import constants as c
from .genetics import inherit
from .physics import Body


@dataclass(frozen=True)
class Settings:
    seed: int = 17
    founders: tuple[int, ...] = c.FOUNDERS
    algae_rate: float = c.ALGAE_RATE
    mutation: float = c.MUTATION_RATE
    thinking: bool = True
    schooling: bool = True
    digestion: float = c.DIGEST_SECONDS

    def __post_init__(self):
        if type(self.seed) is not int or not -999999999 <= self.seed <= 999999999:
            raise ValueError("Seed must be an integer with up to nine digits")
        if type(self.thinking) is not bool or type(self.schooling) is not bool:
            raise ValueError("Behaviour settings must be boolean")
        if not 0.1 <= self.digestion <= 120:
            raise ValueError("Digestion must be between 0.1 and 120 seconds")
        if len(self.founders) != len(c.NAMES) or any(
            type(n) is not int or n < 0 for n in self.founders
        ):
            raise ValueError("Provide one nonnegative count per species")
        if not 0 <= self.mutation <= 1 or not 0 <= self.algae_rate <= 100:
            raise ValueError("Mutation must be in [0,1] and algae in [0,100]")
        if sum(self.founders) > c.MAX_POPULATION:
            raise ValueError("At most 400 founders")


@dataclass(slots=True, kw_only=True)
class Fish(Body):
    uid: int
    kind: int
    age: float
    lifespan: float
    capacity: float
    energy: float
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
    def fertile(self):
        return self.age >= self.ready_at and self.reserve >= c.COURTSHIP_RESERVE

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


def nearby(bins, key):
    x, y = key
    return [
        item
        for i in range(x - 1, x + 2)
        for j in range(y - 1, y + 2)
        for item in bins.get((i, j), ())
    ]


class World:
    def __init__(self, settings=None, *, breeding=True):
        settings = settings or Settings()
        self.settings = settings
        self.breeding = breeding
        self.rng = Random(settings.seed)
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
        self.algae = {}
        self.beds = [self.point(self.blooms, 75) for _ in range(c.BEDS)]
        for _ in range(min(c.ALGAE_LIMIT, round(11 * settings.algae_rate))):
            self.grow()
        for kind, count in enumerate(settings.founders):
            for i in range(count):
                pos = self.point(self.rng)
                if kind == 0:
                    if i % 7 == 0:
                        center = self.point(self.rng, 125)
                        angle = self.rng.random() * tau
                    pos = center + rect(self.rng.uniform(24, 94), tau * i / 7)
                fish = self.create(kind, c.ARCHETYPES[kind], pos)
                if kind == 0:
                    fish.angle = angle + self.rng.uniform(-0.42, 0.42)
                fish.age = self.rng.uniform(0.09, 0.50) * fish.lifespan
                fish.energy = fish.capacity * self.rng.uniform(0.46, 0.84)
                self.fish.append(fish)

    @staticmethod
    def point(rng, border=60):
        return complex(
            rng.uniform(border, c.WIDTH - border),
            rng.uniform(border, c.HEIGHT - border),
        )

    def grow(self):
        rng = self.blooms
        pos = self.point(rng, 30)
        if rng.random() < c.BED_CHANCE:
            candidate = rng.choice(self.beds) + complex(
                rng.gauss(0, c.BED_SPREAD), rng.gauss(0, c.BED_SPREAD)
            )
            if (
                25 < candidate.real < c.WIDTH - 25
                and 25 < candidate.imag < c.HEIGHT - 25
            ):
                pos = candidate
        self.algae[pos] = self.tick

    def create(self, kind, genes, pos):
        size = genes.length / c.REFERENCE_LENGTH
        capacity = c.CAPACITY * size**0.82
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
            lifespan=c.LIFESPAN * size**0.43 * self.rng.uniform(0.84, 1.16),
        )
        self.next_uid += 1
        return fish

    def event(self, fish, action):
        self.events.append(Event(self.tick, fish.pos, action, fish.kind, fish.uid))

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
        mate_distance = c.SIGHT
        prey_distance = c.SIGHT
        fish.neighbors = 0
        for other in others:
            if other is fish or other.energy <= 0:
                continue
            delta = other.pos - fish.pos
            distance = abs(delta)
            if distance > c.SIGHT:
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
                if d < distance:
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
            max(0, margin - x) - max(0, x + margin - c.WIDTH),
            max(0, margin - y) - max(0, y + margin - c.HEIGHT),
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
                if self.rng.random() * (1 + c.CONFUSION * crowd) > 1:
                    fish.hunt_from = self.tick + c.HZ
                    return
                fish.energy = min(
                    fish.capacity, fish.energy + c.PREY_YIELD * prey.capacity
                )
                fish.hunt_from = self.tick + ceil(self.settings.digestion * c.HZ)
                self.eaten[prey.kind] += 1
                self.event(prey, "caught")
                prey.energy = 0
                return
        elif fish.reserve < c.FULL:
            reach = (
                c.FILTER_REACH if fish.kind == c.FILTER else c.GRAZE_REACH
            ) * fish.genes.length + 4
            for pos in food:
                if abs(pos - fish.pos) <= reach and pos in self.algae:
                    del self.algae[pos]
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
        for _ in range(min(due, c.ALGAE_LIMIT - len(self.algae))):
            self.grow()
        schools = index(self.fish, lambda f: f.pos)
        blooms = index(self.algae, lambda pos: pos)
        regions = {key: (nearby(schools, key), nearby(blooms, key)) for key in schools}
        for fish in self.fish:
            if (self.tick + fish.uid) % 2 == 0 or self.tick == 1:
                self.decide(fish, *regions[cell(fish.pos)])
        for fish in self.fish:
            fish.swim(fish.heading, fish.effort)
            fish.contain()
            fish.age += c.DT
            fish.energy -= c.DT * fish.metabolism(self.settings.thinking)
            if fish.age >= fish.lifespan or fish.energy <= 0:
                cause = self.aged if fish.age >= fish.lifespan else self.starved
                cause[fish.kind] += 1
                self.event(fish, "aged" if cause is self.aged else "starved")
                fish.energy = 0
        order = self.fish.copy()
        self.rng.shuffle(order)
        for fish in order:
            if fish.energy <= 0:
                continue
            key = cell(fish.pos)
            if key not in regions:
                regions[key] = nearby(schools, key), nearby(blooms, key)
            self.eat(fish, *regions[key])
        self.fish = [fish for fish in self.fish if fish.energy > 0]
        if self.breeding:
            for fish in order:
                if len(self.fish) >= c.MAX_POPULATION:
                    break
                if fish.fertile:
                    for other in regions[cell(fish.pos)][0]:
                        child = self.pair(fish, other)
                        if child is not None:
                            self.fish.append(child)
                            break
