from cmath import phase, rect
from dataclasses import dataclass

from . import constants as c


def top_speed(genes: c.Traits) -> float:
    drag = (genes.length / c.REFERENCE_LENGTH) ** c.DRAG_EXPONENT
    thrust = (c.SPEED_BASE + c.SHAPE_GAIN * genes.streamline) * (
        0.7 + 0.5 * genes.muscle
    )
    return thrust / drag


@dataclass(slots=True)
class Body:
    genes: c.Traits
    pos: complex
    angle: float = 0
    speed: float = 0
    stroke: float = 0

    @property
    def velocity(self):
        return rect(self.speed, self.angle)

    def swim(self, direction: complex, effort: float):
        scale = self.genes.length / c.REFERENCE_LENGTH
        turn = c.TURN_RATE * c.DT / scale**0.65
        error = phase(direction * rect(1, -self.angle))
        self.angle += min(turn, max(-turn, error))
        target = top_speed(self.genes) * effort
        self.speed += (target - self.speed) * min(1, c.DT / (c.INERTIA * scale))
        self.pos += self.velocity * c.DT
        self.stroke += (3 + 3.4 * self.speed / self.genes.length) * c.DT

    def contain(self):
        radius = 0.43 * self.genes.length
        x, y = self.pos.real, self.pos.imag
        if x < radius or x > c.WIDTH - radius:
            x = max(radius, min(c.WIDTH - radius, x))
            self.angle = phase(-rect(1, -self.angle))
        if y < radius or y > c.HEIGHT - radius:
            y = max(radius, min(c.HEIGHT - radius, y))
            self.angle = -self.angle
        self.pos = complex(x, y)
