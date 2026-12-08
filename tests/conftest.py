import random

import pytest

from districtld import make_view

R_VALUES = (0.0, 0.25, 0.5, 1.0)


def random_view(rng: random.Random, tie: str):
    m = rng.choice((3, 4)) if tie == "fixed" else 3
    return make_view(
        S=tuple(rng.randint(0, 4) for _ in range(m)),
        phi=tuple(rng.randint(0, 3) for _ in range(m)),
        pref=tuple(rng.sample(range(m), m)),
        r_dist=rng.choice(R_VALUES),
        r_nat=rng.choice(R_VALUES),
        tie=tie,
        district_order=tuple(rng.sample(range(m), m)),
        national_order=tuple(rng.sample(range(m), m)),
    )


@pytest.fixture(params=["fixed", "neutral"])
def views(request):
    rng = random.Random(12345)
    n = 400 if request.param == "fixed" else 150
    return [random_view(rng, request.param) for _ in range(n)]
