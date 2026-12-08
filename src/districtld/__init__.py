"""districtld: iterative local-dominance voting in district-based Plurality elections under uncertainty.

Extends R. Meir, "Plurality Voting under Uncertainty", to two tiers: Plurality in each district,
Plurality over seats nationally, atomic voters who care only about the national winner.
"""
from .beliefs import belief_box, belief_range, plurality_winner
from .dominance import (
    alpha_beats,
    alpha_dominates,
    backgrounds,
    district_maps,
    district_states,
    is_ld_move,
    is_undominated,
    ld_set,
    national_maps,
    possible_outcomes,
    seat_relation,
    strict_ld_choice,
    w_dist,
    w_nat,
)
from .dynamics import find_cycle, random_walk, reachable
from .election import Election, Move, Voter
from .random_games import random_election, random_profile
from .view import View, make_view

__all__ = [
    "Election", "Move", "View", "Voter",
    "alpha_beats", "alpha_dominates", "backgrounds", "belief_box", "belief_range",
    "district_maps", "district_states", "find_cycle", "is_ld_move", "is_undominated",
    "ld_set", "make_view", "national_maps", "plurality_winner", "possible_outcomes",
    "random_election", "random_profile", "random_walk", "reachable", "seat_relation",
    "strict_ld_choice", "w_dist", "w_nat",
]
__version__ = "0.1.0"
