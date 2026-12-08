"""Random district games, for simulation experiments."""
from __future__ import annotations

import random
from typing import Sequence

from .election import Election, Voter


def random_election(
    m: int,
    sizes: Sequence[int],
    rng: random.Random,
    r_dist: float = 0.0,
    r_nat: float = 0.0,
    tie: str = "neutral",
) -> Election:
    """Uniformly random preferences; every voter has the same (r_dist, r_nat).

    With ``tie="fixed"`` the district and national tie orders are random too.
    """
    voters = [
        Voter(k, tuple(rng.sample(range(m), m)), r_dist, r_nat)
        for k, n in enumerate(sizes) for _ in range(n)
    ]
    if tie == "fixed":
        return Election(
            m, voters, "fixed",
            [tuple(rng.sample(range(m), m)) for _ in sizes],
            tuple(rng.sample(range(m), m)),
        )
    return Election(m, voters, "neutral")


def random_profile(election: Election, rng: random.Random):
    return tuple(rng.randrange(election.m) for _ in election.voters)
