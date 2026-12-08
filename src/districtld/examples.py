"""The worked examples from the notes, as ready-made objects.

Parties are integers; each example names them in its docstring.
"""
from __future__ import annotations

from .election import Election, Voter
from .view import View, make_view

A, B, C, D, E = 0, 1, 2, 3, 4


def theorem_5_prime():
    """Theorem 5': 4 districts, 3 parties (A, B, C), 12 voters; every LD sequence from ``start`` cycles.

    Districts 1, 2: three C voters (C holds both seats).
    District 3: an A loyalist, a B loyalist and swing voter p (C > B > A).
    District 4: an A loyalist, a B loyalist and swing voter q (A > B > C).
    Neutral tie-breaking. Returns (election, start); voters p and q are indices 8 and 11.
    """
    def ward(k, prefs):
        return [Voter(k, p) for p in prefs]

    voters = (
        ward(0, [(C, A, B)] * 3) + ward(1, [(C, B, A)] * 3)
        + ward(2, [(A, C, B), (B, C, A), (C, B, A)])
        + ward(3, [(A, C, B), (B, C, A), (A, B, C)])
    )
    start = (C, C, C, C, C, C, A, B, B, A, B, B)
    return Election(3, voters, tie="neutral"), start


def with_uncertainty(election: Election, r_dist: float, r_nat: float) -> Election:
    """Copy of ``election`` with every voter's uncertainty replaced."""
    voters = [Voter(v.district, v.pref, r_dist, r_nat) for v in election.voters]
    return Election(election.m, voters, election.tie, election.district_orders, election.national_order)


def stepping_aside() -> View:
    """Parties a, b, c = 0, 1, 2. Preference c > a > b.
    District (without her): a 1, b 2, c 0, ties a > b > c. Other districts: a 3, b 0, c 3, ties c > a > b.
    a -> c is an LD move with a in W_dist and c not in W_dist (Lemma 3, case B).
    """
    return make_view(S=(1, 2, 0), phi=(3, 0, 3), pref=(2, 0, 1), tie="fixed",
                     district_order=(0, 1, 2), national_order=(2, 0, 1))


def paper_lemma3_counterexample() -> View:
    """Parties a, b, c = 0, 1, 2. Preference a > b > c. No uncertainty, ties a > b > c at both tiers.
    District (without her): a 0, b 1, c 2. Other districts: a 1, b 0, c 1.
    a -> b is an LD move although a is a possible national winner and a > c with c possible:
    she abandons her favourite, and (a), (b), (c) of the paper's Lemma 3 all fail.
    """
    return make_view(S=(0, 1, 2), phi=(1, 0, 1), pref=(0, 1, 2), tie="fixed")


def less_preferred_destination() -> View:
    """Parties a, b, c, d = 0..3. Preference b > a > c > d. No uncertainty, ties a > b > c > d.
    District (without her): a 1, b 0, c 1, d 1. Other districts: a 0, b 1, c 0, d 1.
    a -> c is the unique LD move, and c is less preferred than a (corrected Example 2).
    """
    return make_view(S=(1, 0, 1, 1), phi=(0, 1, 0, 1), pref=(1, 0, 2, 3), tie="fixed")


def destination_not_possible_winner() -> View:
    """Parties a..e = 0..4. Preference e > d > c > a > b. No uncertainty, ties a > b > c > d > e.
    District (without her): (2, 5, 0, 1, 5). Other districts: (4, 4, 4, 4, 1).
    b -> e is an LD move and e is not a possible national winner (Example 3; paper's Lemma 4(1) fails).
    """
    return make_view(S=(2, 5, 0, 1, 5), phi=(4, 4, 4, 4, 1), pref=(4, 3, 2, 0, 1), tie="fixed")


def not_least_preferred_with_uncertainty() -> View:
    """Parties a, a', z = 0, 1, 2. Preference a' > a > z. Ties a > a' > z at both tiers.
    District (without her, exact): a 1, a' 1, z 0. Other districts: a 1, a' 1, z 2 with r_nat = 0.5.
    a -> a' is an LD move, W_nat = {a, a', z} and a > z: the abandoned vote is not least preferred.
    """
    return make_view(S=(1, 1, 0), phi=(1, 1, 2), pref=(1, 0, 2), r_nat=0.5, tie="fixed")


def denial_route() -> View:
    """Parties a, b, c = 0, 1, 2. Preference b > c > a (a b-supporter).
    District (without her): a 1, b 0, c 2, ties a > c > b. Other districts: a 0, b 3, c 2, ties c > b > a.
    Voting b (hopeless) lets c take the seat and win; voting a denies c the seat and b wins.
    b -> a is an LD move.
    """
    return make_view(S=(1, 0, 2), phi=(0, 3, 2), pref=(1, 2, 0), tie="fixed",
                     district_order=(0, 2, 1), national_order=(2, 1, 0))
