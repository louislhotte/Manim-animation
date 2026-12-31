from typing import NamedTuple

# World dimensions are in movement units, independent of the window resolution.
WIDTH = 1280
HEIGHT = 720
MAP_SCALE = 2
HZ = 10
DT = 1 / HZ
NAMES = ("Shoal", "Lance", "Baleen", "Oracle", "Ember")
COLORS = ("#61efb3", "#ff786b", "#68bcff", "#c39bff", "#ffc36a")
ROLES = ("Schooling grazer", "Hunter", "Filter feeder", "Navigator", "Reef grazer")
FOUNDERS = (72, 12, 18, 30, 44)


class Traits(NamedTuple):
    length: float
    streamline: float
    muscle: float
    social: float
    cognition: float
    depth: float = 0.5
    fins: float = 0.5
    tail: float = 0.5
    longevity: float = 0.5


# The species set the initial trait centres and feeding mode. Every trait can move.
ARCHETYPES = (
    Traits(27, 0.49, 0.56, 0.93, 0.26, 0.36, 0.34, 0.68, 0.21),
    Traits(57, 0.96, 0.99, 0.14, 0.56, 0.34, 0.59, 0.82, 0.42),
    Traits(88, 0.22, 0.17, 0.41, 0.34, 0.71, 0.47, 0.55, 0.61),
    Traits(46, 0.64, 0.62, 0.35, 0.97, 0.44, 0.86, 0.27, 0.37),
    Traits(35, 0.34, 0.64, 0.53, 0.42, 0.69, 0.58, 0.34, 0.29),
)
HUNTER = 1
FILTER = 2
SHAPE = ("depth", "fins", "tail")
FOUNDER_VARIATION = 0.20

# Deeper bodies store more energy but increase drag. Broad fins buy manoeuvrability.
# A larger tail supplies more thrust at a higher energy cost while swimming.
REFERENCE_LENGTH = 34
SPEED_BASE = 42
SHAPE_GAIN = 80
DRAG_EXPONENT = 0.37
TURN_RATE = 4.1
INERTIA = 0.28
BODY_DRAG = 0.40
FIN_DRAG = 0.13
TAIL_THRUST = 0.32
FIN_TURN = 0.90
DEPTH_STORAGE = 0.50
TAIL_COST = 0.55

# The supply is an absolute rate per reef. Expanding the map keeps the same budget.
# In varied habitats, attached algae dominate the west and plankton the east.
ALGAE_RATE = 48.0
# Unused food decays so one unconsumed diet cannot block all new growth.
FOOD_LIFETIME = 32
FOOD_RESERVE_SECONDS = 11
BEDS = 19
BED_CHANCE = 0.68
BED_SPREAD = 49
ENERGY_PER_BITE = 13
FILTER_REACH = 0.54
GRAZE_REACH = 0.33
PLANKTON_WEST = 0.04
PLANKTON_EAST = 0.48
SHALLOWS = 0.34
# Only bodies that fit through gaps can graze and hide inside shallow kelp.
# The opening widens gradually away from the reef edge.
KELP_GAP = 23
REEF_EDGE_GAP = 47
SHELTER_CONFUSION = 2.5

# Storage grows faster than resting cost. A giant can fast longer per unit of mass.
# Active swimming costs roughly the square of speed, and large muscles need upkeep.
CAPACITY = 94
REST_COST = 0.86
MUSCLE_COST = 0.65
BRAIN_COST = 0.65
SWIM_COST = 1.8
MIN_LIFESPAN = 45
MAX_LIFESPAN = 225

# Perception is local. Hunters cannot swallow fish close to their own length.
# Digestion and confusion in dense schools keep a hunter from vacuuming a shoal.
SIGHT = 150
# Solitary hunters sense motion farther than grazers can see individual plants.
HUNTER_SIGHT = 295
FEAR_DISTANCE = 93
SCHOOL_RADIUS = 74
MAX_PREY_RATIO = 0.84
STRIKE_RANGE = 0.42
DIGEST_SECONDS = 13
PREY_YIELD = 0.70
FULL = 0.92
HUNT_BELOW = 0.79
CONFUSION = 0.24

# Both parents spend a breeding event on each child. Capped adults keep feeding.
# Longevity sets the age ceiling only. It never directly alters fertility or cost.
BROOD_LIMIT = 6
MATURE_AT = 10
COURTSHIP_RESERVE = 0.73
DONATION = 0.34
TRANSFER = 0.90
RECOVERY = 11
PAIR_RANGE = 34
MUTATION_RATE = 0.22
MUTATION_SIGMA = 0.08
SHAPE_SIGMA = 0.18
MIN_LENGTH = 16
MAX_LENGTH = 116
MAX_POPULATION = 400
