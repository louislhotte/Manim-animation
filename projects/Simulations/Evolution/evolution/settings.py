from dataclasses import dataclass

from . import constants as c


@dataclass(frozen=True)
class Settings:
    seed: int = 17
    founders: tuple[int, ...] = c.FOUNDERS
    algae_rate: float = c.ALGAE_RATE
    mutation: float = c.MUTATION_RATE
    thinking: bool = True
    schooling: bool = True
    digestion: float = c.DIGEST_SECONDS
    map_scale: int = c.MAP_SCALE
    habitats: bool = True
    variation: float = c.FOUNDER_VARIATION
    brood_limit: int = c.BROOD_LIMIT
    lifespan_min: int = c.MIN_LIFESPAN
    lifespan_max: int = c.MAX_LIFESPAN
    split_lifespan: bool = False
    subsidy: bool = False

    def __post_init__(self):
        if type(self.seed) is not int or not -999999999 <= self.seed <= 999999999:
            raise ValueError("Seed must be an integer with up to nine digits")
        flags = (
            self.thinking,
            self.schooling,
            self.habitats,
            self.split_lifespan,
            self.subsidy,
        )
        if not all(type(flag) is bool for flag in flags):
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
        if type(self.map_scale) is not int or self.map_scale not in (1, 2, 3):
            raise ValueError("Choose map scale 1, 2 or 3")
        if type(self.brood_limit) is not int or not 0 <= self.brood_limit <= 50:
            raise ValueError("Brood limit must be a whole number from 0 to 50")
        if not 0 <= self.variation <= 0.4:
            raise ValueError("Founder variation must be between 0% and 40%")
        if not (
            type(self.lifespan_min) is type(self.lifespan_max) is int
            and 10 <= self.lifespan_min <= self.lifespan_max <= 600
        ):
            raise ValueError("Choose ordered lifespan bounds from 10 to 600 seconds")

    @property
    def width(self):
        return c.WIDTH * self.map_scale

    @property
    def height(self):
        return c.HEIGHT * self.map_scale

    def lifespan(self, genes):
        return round(
            self.lifespan_min
            + genes.longevity * (self.lifespan_max - self.lifespan_min)
        )


def lifespan_trial(seed=17):
    """Match the two founder cohorts in every trait except longevity."""
    return Settings(
        seed=seed,
        founders=(48, 0, 0, 0, 0),
        map_scale=1,
        variation=0,
        mutation=0,
        habitats=False,
        brood_limit=4,
        algae_rate=6,
        split_lifespan=True,
        lifespan_min=75,
        lifespan_max=150,
    )
