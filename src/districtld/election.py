"""The two-tier election: K districts, the same m parties everywhere, Plurality at both tiers."""
from __future__ import annotations

from dataclasses import dataclass
from typing import List, NamedTuple, Optional, Sequence, Tuple

from .beliefs import Order, all_orders, plurality_winner
from .dominance import ld_set, strict_ld_choice
from .view import View

Profile = Tuple[int, ...]


@dataclass(frozen=True)
class Voter:
    district: int
    pref: Tuple[int, ...]  # most preferred first
    r_dist: float = 0.0
    r_nat: float = 0.0


class Move(NamedTuple):
    voter: int
    old: int
    new: int
    profile: Profile  # profile after the move


class Election:
    """A district-based Plurality election.

    tie="neutral": voters treat every tie as able to go either way (the paper's convention).
                   The *actual* outcome then uses ``district_orders`` / ``national_order``
                   if given, otherwise the lexicographic order (party 0 first).
    tie="fixed"  : ties are broken by the given orders, and voters know them.
    """

    def __init__(
        self,
        m: int,
        voters: Sequence[Voter],
        tie: str = "neutral",
        district_orders: Optional[Sequence[Order]] = None,
        national_order: Optional[Order] = None,
    ) -> None:
        if tie not in ("neutral", "fixed"):
            raise ValueError("tie must be 'neutral' or 'fixed'")
        self.m = m
        self.voters = tuple(voters)
        self.K = 1 + max(v.district for v in self.voters)
        self.tie = tie
        lex = tuple(range(m))
        self.district_orders = tuple(tuple(o) for o in district_orders) if district_orders else (lex,) * self.K
        self.national_order = tuple(national_order) if national_order else lex
        if len(self.district_orders) != self.K:
            raise ValueError("give one tie order per district")

    # ------------------------------------------------------------ outcomes
    def district_scores(self, profile: Profile) -> List[List[int]]:
        S = [[0] * self.m for _ in range(self.K)]
        for v, x in zip(self.voters, profile):
            S[v.district][x] += 1
        return S

    def seats(self, profile: Profile) -> List[int]:
        return [plurality_winner(S, o) for S, o in zip(self.district_scores(profile), self.district_orders)]

    def seat_vector(self, profile: Profile) -> List[int]:
        phi = [0] * self.m
        for d in self.seats(profile):
            phi[d] += 1
        return phi

    def national_winner(self, profile: Profile) -> int:
        return plurality_winner(self.seat_vector(profile), self.national_order)

    # ------------------------------------------------------------ strategic view
    def view(self, profile: Profile, i: int) -> View:
        """Voter i's view: her own vote removed from her district, her district's seat removed nationally."""
        v = self.voters[i]
        k = v.district
        S = self.district_scores(profile)
        Sk = list(S[k])
        Sk[profile[i]] -= 1
        phi = [0] * self.m
        for j, d in enumerate(self.seats(profile)):
            if j != k:
                phi[d] += 1
        if self.tie == "neutral":
            d_orders = n_orders = all_orders(self.m)
        else:
            d_orders, n_orders = (self.district_orders[k],), (self.national_order,)
        return View(tuple(Sk), tuple(phi), v.pref, v.r_dist, v.r_nat, d_orders, n_orders)

    def ld_moves(self, profile: Profile, strict: bool = True, rule: str = "sincere") -> List[Move]:
        """All single-voter LD moves available in ``profile``."""
        out = []
        for i, x in enumerate(profile):
            view = self.view(profile, i)
            targets = ([strict_ld_choice(view, x, rule)] if strict else ld_set(view, x))
            for y in targets:
                if y is not None:
                    new = list(profile)
                    new[i] = y
                    out.append(Move(i, x, y, tuple(new)))
        return out

    def is_equilibrium(self, profile: Profile, strict: bool = True) -> bool:
        return not self.ld_moves(profile, strict)

    def truthful_profile(self) -> Profile:
        return tuple(v.pref[0] for v in self.voters)
