from dataclasses import dataclass

from . import constants as c


@dataclass
class Camera:
    size: tuple[int, int]
    map_scale: int = c.MAP_SCALE
    zoom: float = 1
    origin: complex = 0j

    @property
    def extent(self):
        return complex(c.WIDTH, c.HEIGHT) * self.map_scale

    @property
    def scale(self):
        return self.size[0] * self.zoom / self.extent.real

    @property
    def window(self):
        span = 1 / self.zoom
        return (
            self.origin.real / self.extent.real,
            self.origin.imag / self.extent.imag,
            span,
            span,
        )

    def frame(self, center, zoom=None):
        if zoom is not None:
            self.zoom = min(12, max(1, zoom))
        lower = center - self.extent / (2 * self.zoom)
        limit = self.extent * (1 - 1 / self.zoom)
        self.origin = complex(
            min(limit.real, max(0, lower.real)), min(limit.imag, max(0, lower.imag))
        )

    def zoom_at(self, factor, cursor):
        point = self.world(cursor)
        self.zoom = max(1, min(12, self.zoom * factor))
        shift = (complex(*self.size) / 2 - complex(*cursor)) / self.scale
        self.frame(point + shift)

    def pan(self, delta):
        self.frame(
            self.origin + self.extent / (2 * self.zoom) - complex(*delta) / self.scale
        )

    def world(self, point):
        return self.origin + complex(*point) / self.scale

    def screen(self, pos):
        pixel = (pos - self.origin) * self.scale
        return round(pixel.real), round(pixel.imag)

    def visible(self, pos, padding=0):
        local = pos - self.origin
        return (
            -padding <= local.real <= self.extent.real / self.zoom + padding
            and -padding <= local.imag <= self.extent.imag / self.zoom + padding
        )
