from typing import NamedTuple

WIDTH = 1280
HEIGHT = 720
HZ = 10
DT = 1 / HZ
NAMES = ("Shoal", "Lance", "Baleen", "Oracle", "Ember")
COLORS = ("#61efb3", "#ff786b", "#68bcff", "#c39bff", "#ffc36a")
ROLES = ("Schooling grazer", "Hunter", "Filter feeder", "Navigator", "Reef grazer")
FOUNDERS = (42, 7, 6, 12, 21)


class Traits(NamedTuple):
    length: float
    streamline: float
    muscle: float
    social: float
    cognition: float


# Each row is a starting point. Only feeding mode and mating compatibility stay fixed.
ARCHETYPES = (
    Traits(27, 0.49, 0.56, 0.93, 0.26),
    Traits(57, 0.96, 0.99, 0.14, 0.56),
    Traits(88, 0.22, 0.17, 0.41, 0.34),
    Traits(46, 0.64, 0.62, 0.35, 0.97),
    Traits(35, 0.34, 0.64, 0.53, 0.42),
)
HUNTER = 1
FILTER = 2

# Equal effort favours narrow bodies. Length adds drag and inertia but also storage.
REFERENCE_LENGTH = 34
SPEED_BASE = 42
SHAPE_GAIN = 80
DRAG_EXPONENT = 0.37
TURN_RATE = 4.1
INERTIA = 0.28

# Growth is distributed among persistent beds and scattered individual blooms.
# A rate of zero starts a completely barren tank.
ALGAE_RATE = 12.0
ALGAE_LIMIT = 195
BEDS = 19
BED_CHANCE = 0.68
BED_SPREAD = 49
ENERGY_PER_BITE = 13
FILTER_REACH = 0.54
GRAZE_REACH = 0.33

# Storage grows faster than resting cost. A giant can fast longer per unit of mass.
# Active swimming costs roughly the square of speed, and large muscles need upkeep.
CAPACITY = 94
REST_COST = 0.86
MUSCLE_COST = 0.65
BRAIN_COST = 0.65
SWIM_COST = 1.8
LIFESPAN = 96

# Perception is local. Hunters cannot swallow fish close to their own length.
# Digestion and confusion in dense schools keep a hunter from vacuuming a shoal.
SIGHT = 150
FEAR_DISTANCE = 93
SCHOOL_RADIUS = 74
MAX_PREY_RATIO = 0.84
STRIKE_RANGE = 0.42
DIGEST_SECONDS = 13
PREY_YIELD = 0.64
FULL = 0.92
HUNT_BELOW = 0.79
CONFUSION = 0.24

# A clutch is one young. Parents transfer energy, losing 10% in development.
# Larger animals mature later and take longer to recover between births.
MATURE_AT = 10
COURTSHIP_RESERVE = 0.73
DONATION = 0.34
TRANSFER = 0.90
RECOVERY = 11
PAIR_RANGE = 34
MUTATION_RATE = 0.22
MUTATION_SIGMA = 0.08
MIN_LENGTH = 16
MAX_LENGTH = 116
MAX_POPULATION = 400
