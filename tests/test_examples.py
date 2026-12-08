"""The worked examples behave as claimed in the notes."""
import itertools
import random

import pytest

from districtld import (
    find_cycle,
    is_ld_move,
    ld_set,
    possible_outcomes,
    random_election,
    reachable,
    strict_ld_choice,
    w_dist,
    w_nat,
)
from districtld import examples as ex

A, B, C, D, E = range(5)


def test_stepping_aside():
    v = ex.stepping_aside()
    assert is_ld_move(v, A, C)
    assert A in w_dist(v) and C not in w_dist(v)
    assert strict_ld_choice(v, A) == C


def test_paper_lemma3_fails():
    v = ex.paper_lemma3_counterexample()
    assert ld_set(v, A) == [B]
    Wn = w_nat(v)
    assert Wn == {A, C}
    assert A in Wn                       # (a) fails
    assert v.prefers(A, C)               # (b) fails: A is not least preferred
    assert B not in Wn                   # (c) fails: destination never wins


def test_less_preferred_destination():
    v = ex.less_preferred_destination()
    assert ld_set(v, A) == [C]
    assert v.prefers(A, C)
    assert {A, C} <= w_dist(v)
    assert w_nat(v) == {A, B, D}


def test_destination_not_possible_winner():
    v = ex.destination_not_possible_winner()
    assert is_ld_move(v, B, E)
    assert E not in w_nat(v)
    assert w_nat(v) == {A, B}


def test_not_least_preferred_with_uncertainty():
    v = ex.not_least_preferred_with_uncertainty()
    assert is_ld_move(v, 0, 1)
    assert w_nat(v) == {0, 1, 2}
    assert v.prefers(0, 2)


def test_denial_route():
    v = ex.denial_route()
    assert is_ld_move(v, B, A)
    assert B not in w_dist(v)
    assert possible_outcomes(v, A) == {B}
    assert possible_outcomes(v, B) == {C}


@pytest.mark.parametrize("strict", [True, False])
def test_theorem_5_prime_cycle(strict):
    election, start = ex.theorem_5_prime()
    graph = reachable(election, start, strict)
    assert len(graph) == 4
    assert all(len(moves) == 1 for moves in graph.values())
    assert {mv.voter for moves in graph.values() for mv in moves} == {8, 11}


@pytest.mark.parametrize("r_dist", [0, 0.6, 1.5])
@pytest.mark.parametrize("r_nat", [0, 0.4, 0.6, 0.99])
def test_theorem_5_prime_robust_to_uncertainty(r_dist, r_nat):
    election, start = ex.theorem_5_prime()
    election = ex.with_uncertainty(election, r_dist, r_nat)
    assert find_cycle(election, [start]) is not None


@pytest.mark.parametrize("r_nat", [1.0, 2.5])
def test_theorem_5_prime_freezes_under_high_national_uncertainty(r_nat):
    election, start = ex.theorem_5_prime()
    election = ex.with_uncertainty(election, 0.0, r_nat)
    assert election.is_equilibrium(start)


def test_two_parties_converge_and_move_to_favourite():
    """Proposition 5''(a): with m = 2 every LD move goes to the voter's favourite."""
    rng = random.Random(7)
    for _ in range(40):
        e = random_election(2, rng.choice([[3, 3, 3], [2, 2, 2, 2], [4, 3, 2]]), rng,
                            rng.choice([0, 0.5, 1]), rng.choice([0, 0.5, 1]))
        for prof in itertools.product(range(2), repeat=len(e.voters)):
            for mv in e.ld_moves(prof, strict=False):
                assert mv.new == e.voters[mv.voter].pref[0]
        assert find_cycle(e, strict=False) is None
