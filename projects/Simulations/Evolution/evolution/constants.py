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
