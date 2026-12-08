"""A single voter's strategic view: what she observes, how uncertain she is, and how ties may go.

Everything about local dominance (LD) is computed from a :class:`View`. A view can be taken
from a full election profile (:meth:`districtld.election.Election.view`) or written down
directly, which is convenient for hand-made examples::

    view = make_view(S=(1, 2, 0), phi=(3, 0, 3), pref=(2, 0, 1),
                     tie="fixed", district_order=(0, 1, 2), national_order=(2, 0, 1))
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Optional, Sequence, Tuple

from .beliefs import Counts, Order, all_orders


@dataclass(frozen=True)
class View:
    """Voter i in district k.

    S               district-k vote counts **without her vote**  (S_{k,-i})
    phi             seat counts of the **other** districts        (phi_{-k})
    pref            her ranking of the parties, most preferred first
    r_dist, r_nat   multiplicative uncertainty for the district and the national tier
    district_orders tie orders she considers possible in the district
    national_orders tie orders she considers possible nationally

    Neutral tie-breaking (the paper's convention) means every order is possible;
    a fixed tie order means exactly one order is possible.
    """

    S: Counts
    phi: Counts
    pref: Tuple[int, ...]
    r_dist: float = 0.0
    r_nat: float = 0.0
    district_orders: Tuple[Order, ...] = ()
    national_orders: Tuple[Order, ...] = ()

    def __post_init__(self) -> None:
        m = len(self.S)
        if len(self.phi) != m or sorted(self.pref) != list(range(m)):
            raise ValueError("S, phi and pref must all cover the same parties 0..m-1")
        if not self.district_orders or not self.national_orders:
            raise ValueError("give at least one district and one national tie order")

    @property
    def m(self) -> int:
        return len(self.S)

    def rank(self, x: int) -> int:
        """0 for her favourite party, m-1 for her least preferred."""
        return self.pref.index(x)

    def prefers(self, x: int, y: int) -> bool:
        """x strictly preferred to y."""
        return self.rank(x) < self.rank(y)


def make_view(
    S: Sequence[int],
    phi: Sequence[int],
    pref: Sequence[int],
    r_dist: float = 0.0,
    r_nat: float = 0.0,
    tie: str = "neutral",
    district_order: Optional[Sequence[int]] = None,
    national_order: Optional[Sequence[int]] = None,
) -> View:
    """Build a :class:`View`.

    ``tie="neutral"``: every tie order is possible in every belief state (the paper's convention).
    ``tie="fixed"``: ties are broken by ``district_order`` / ``national_order``
    (default: lexicographic, party 0 first).
    """
    m = len(S)
    if tie == "neutral":
        d_orders = n_orders = all_orders(m)
    elif tie == "fixed":
        d_orders = (tuple(district_order) if district_order is not None else tuple(range(m)),)
        n_orders = (tuple(national_order) if national_order is not None else tuple(range(m)),)
    else:
        raise ValueError("tie must be 'neutral' or 'fixed'")
    return View(tuple(S), tuple(phi), tuple(pref), float(r_dist), float(r_nat), d_orders, n_orders)
