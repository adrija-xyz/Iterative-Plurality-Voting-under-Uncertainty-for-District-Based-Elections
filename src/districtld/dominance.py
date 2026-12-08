"""Possible winners, the seat relation, alpha-beats / alpha-dominates and LD sets.

Notation (matching the notes):

* A belief state is omega = (S', phi') in beta_k x beta_{-k}, together with tie orders.
* ``f_dist(S', x)``  = seat-holder of district k when she votes x.
* ``g(phi', d)``     = national winner when district k's seat goes to d.
* ``f_winner(omega, x) = g(phi', f_dist(S', x))``.

Because beliefs are a product, it suffices to know the *set of maps* x -> f_dist(S', x)
over all district states, and the set of maps d -> g(phi', d) over all backgrounds.
"""
from __future__ import annotations

from functools import lru_cache
from typing import FrozenSet, Iterator, List, NamedTuple, Optional, Set, Tuple

from .beliefs import Counts, Order, add_one, belief_box, plurality_winner
from .view import View

Map = Tuple[int, ...]  # Map[x] = result when the input is x


class DistrictState(NamedTuple):
    """One district belief state: counts without her vote, a tie order, and what each vote does."""

    S: Counts
    order: Order
    leader: int  # D_0(S'): seat-holder if her vote changed nothing
    seat_for_vote: Map  # seat_for_vote[x] = f_dist(S', x)


class Background(NamedTuple):
    """One national belief state: other districts' seats, a tie order, and what each seat does."""

    phi: Counts
    order: Order
    winner_for_seat: Map  # winner_for_seat[d] = g(phi', d)


# ------------------------------------------------------------------ belief states
def district_states(view: View) -> Iterator[DistrictState]:
    for S in belief_box(view.S, view.r_dist):
        for o in view.district_orders:
            yield DistrictState(
                S, o, plurality_winner(S, o),
                tuple(plurality_winner(add_one(S, x), o) for x in range(view.m)),
            )


def backgrounds(view: View) -> Iterator[Background]:
    for phi in belief_box(view.phi, view.r_nat):
        for o in view.national_orders:
            yield Background(phi, o, tuple(plurality_winner(add_one(phi, d), o) for d in range(view.m)))


@lru_cache(maxsize=200_000)
def district_maps(view: View) -> FrozenSet[Map]:
    """Distinct maps x -> f_dist(S', x) over all district belief states."""
    return frozenset(s.seat_for_vote for s in district_states(view))


@lru_cache(maxsize=200_000)
def national_maps(view: View) -> FrozenSet[Map]:
    """Distinct maps d -> g(phi', d) over all national backgrounds."""
    return frozenset(b.winner_for_seat for b in backgrounds(view))


# ------------------------------------------------------------------ possible winners
def w_dist(view: View) -> Set[int]:
    """W_i^dist: parties she can make win district k in some belief state."""
    return {x for f in district_maps(view) for x in range(view.m) if f[x] == x}


def possible_outcomes(view: View, x: int) -> Set[int]:
    """O_i(x): national winners that vote x can produce in some belief state."""
    return {g[f[x]] for f in district_maps(view) for g in national_maps(view)}


def w_nat(view: View) -> Set[int]:
    """W_i^nat: national winners that some vote produces in some belief state."""
    return {g[f[x]] for f in district_maps(view) for g in national_maps(view) for x in range(view.m)}


# ------------------------------------------------------------------ relations
@lru_cache(maxsize=200_000)
def seat_relation(view: View) -> Tuple[Tuple[bool, ...], ...]:
    """``seat[d][e]`` is True iff  d |>_seat e : some background makes seat d strictly better than seat e."""
    m, maps = view.m, national_maps(view)
    return tuple(
        tuple(any(view.prefers(g[d], g[e]) for g in maps) for e in range(m)) for d in range(m)
    )


@lru_cache(maxsize=200_000)
def beats_matrix(view: View) -> Tuple[Tuple[bool, ...], ...]:
    """``beats[x][y]``: x alpha-beats y, via the decomposition
    x alpha-beats y  iff  exists S' with f_dist(S', x) |>_seat f_dist(S', y)."""
    m, seat, maps = view.m, seat_relation(view), district_maps(view)
    return tuple(tuple(any(seat[f[x]][f[y]] for f in maps) for y in range(m)) for x in range(m))


def alpha_beats(view: View, x: int, y: int) -> bool:
    return beats_matrix(view)[x][y]


def alpha_beats_direct(view: View, x: int, y: int) -> bool:
    """Same as :func:`alpha_beats`, straight from the definition (used to test the decomposition)."""
    return any(
        view.prefers(g[f[x]], g[f[y]]) for f in district_maps(view) for g in national_maps(view)
    )


def alpha_dominates(view: View, y: int, x: int) -> bool:
    """y alpha-dominates x: y is never worse than x in any state and strictly better in some."""
    b = beats_matrix(view)
    return y != x and b[y][x] and not b[x][y]


def is_undominated(view: View, y: int) -> bool:
    return not any(alpha_dominates(view, z, y) for z in range(view.m) if z != y)


def ld_set(view: View, current: int) -> List[int]:
    """D_i(current): undominated votes that alpha-dominate the current vote (weak LD destinations)."""
    return [
        y for y in range(view.m)
        if y != current and alpha_dominates(view, y, current) and is_undominated(view, y)
    ]


def strict_ld_choice(view: View, current: int, rule: str = "sincere") -> Optional[int]:
    """Destination of a strict LD move, or None if there is no LD move.

    rule="sincere"  : the party she ranks highest in D  (Option A)
    rule="best_case": first the best national winner the vote can produce, then sincere (Option B)
    """
    D = ld_set(view, current)
    if not D:
        return None
    if rule == "sincere":
        return min(D, key=view.rank)
    if rule == "best_case":
        return min(D, key=lambda y: (min(view.rank(c) for c in possible_outcomes(view, y)), view.rank(y)))
    raise ValueError("rule must be 'sincere' or 'best_case'")


def is_ld_move(view: View, x: int, y: int) -> bool:
    """x -> y is a (weak) LD move."""
    return y in ld_set(view, x)
