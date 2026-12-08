"""Atomic plausible ranges under the multiplicative distance, and Plurality with tie orders."""
from __future__ import annotations

import itertools
import math
from typing import Iterator, Sequence, Tuple

Counts = Tuple[int, ...]
Order = Tuple[int, ...]

_EPS = 1e-9


def belief_range(s: int, r: float) -> Tuple[int, int]:
    """Integers inside the multiplicative ball of radius ``r`` around the count ``s``.

    Inward rounding: ``[ceil(s / (1 + r)), floor(s * (1 + r))]``.
    A count of 0 is always believed exactly, and a positive count is never believed to be 0.
    """
    if s < 0:
        raise ValueError("counts must be non-negative")
    if r < 0:
        raise ValueError("uncertainty parameter r must be non-negative")
    return math.ceil(s / (1 + r) - _EPS), math.floor(s * (1 + r) + _EPS)


def belief_box(v: Sequence[int], r: float) -> Iterator[Counts]:
    """All plausible count vectors: the product of the per-party ranges (a box)."""
    ranges = [range(lo, hi + 1) for lo, hi in (belief_range(s, r) for s in v)]
    return itertools.product(*ranges)


def plurality_winner(v: Sequence[int], order: Order) -> int:
    """Party with the largest count in ``v``; ties go to the party earliest in ``order``."""
    top = max(v)
    for x in order:
        if v[x] == top:
            return x
    raise ValueError("tie order must list every party")


def add_one(v: Sequence[int], x: int) -> Counts:
    """``v + e_x``."""
    return tuple(c + (j == x) for j, c in enumerate(v))


def all_orders(m: int) -> Tuple[Order, ...]:
    """Every strict order on ``m`` parties (used for neutral tie-breaking)."""
    return tuple(itertools.permutations(range(m)))
