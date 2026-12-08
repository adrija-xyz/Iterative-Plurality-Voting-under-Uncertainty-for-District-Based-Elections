# The model, and how the code maps to it

## Election

* Parties `M = {0, ..., m-1}`; districts `1..K`; each voter belongs to one district.
* **District tier:** Plurality on votes; ties broken by a tie order.
* **National tier:** Plurality on seats; ties broken by a tie order.
* Voter `i` in district `k` has a strict preference over parties (`pref`, most preferred first) and cares **only about the national winner**.

Code: `Election`, `Voter` (`election.py`).

## What a voter sees (self-exclusion at both tiers)

| Math | Code |
|---|---|
| `S_{k,-i}`: district-k vote counts without her vote | `View.S` |
| `phi_{-k}`: seat counts of the other districts | `View.phi` |
| `r_i^dist`, `r_i^nat` | `View.r_dist`, `View.r_nat` |

`Election.view(profile, i)` builds this from a full profile; `make_view(...)` writes one down by hand.

## Beliefs

* Each count `s` may be any integer in `[ceil(s/(1+r)), floor(s(1+r))]` (multiplicative distance, inward rounding): `belief_range`.
* The plausible vectors form a box: `belief_box`.
* Beliefs are a **product**: `beta_k x beta_{-k}`. Any district state combines with any national background.
* **Tie convention.**
  * `tie="neutral"` (the paper's): every belief state may carry any tie order.
  * `tie="fixed"`: one known order per district and one national order.

## Outcomes

| Math | Code |
|---|---|
| `f_dist(S', x)`: seat-holder when she votes `x` | `DistrictState.seat_for_vote[x]` |
| `D_0(S')`: seat-holder without her vote | `DistrictState.leader` |
| `g(phi', d)`: national winner when the seat goes to `d` | `Background.winner_for_seat[d]` |
| `f_winner(omega, x) = g(phi', f_dist(S', x))` | combine the two maps |
| `W_i^dist` | `w_dist(view)` |
| `W_i^nat` | `w_nat(view)` |
| `O_i(x)`: winners vote `x` can produce | `possible_outcomes(view, x)` |

## Local dominance

| Math | Code |
|---|---|
| `d \|>_seat e`: some background makes seat `d` strictly better than seat `e` | `seat_relation(view)[d][e]` |
| `x` alpha-beats `y`: some state makes `x` strictly better | `alpha_beats(view, x, y)` |
| `y` alpha-dominates `x`: never worse, sometimes better | `alpha_dominates(view, y, x)` |
| undominated | `is_undominated(view, y)` |
| `D_i(x)`: undominated votes that dominate `x` | `ld_set(view, x)` |
| strict LD (Option A: sincere among `D`) | `strict_ld_choice(view, x, "sincere")` |
| strict LD (Option B: best case, then sincere) | `strict_ld_choice(view, x, "best_case")` |

`alpha_beats` uses the decomposition (Fact 2):
`x` alpha-beats `y` iff some `S'` has `f_dist(S', x) |>_seat f_dist(S', y)`.
`alpha_beats_direct` computes it from the definition. The tests check that the two agree.

## Dynamics

* One voter moves at a time (singleton LD moves): `Election.ld_moves(profile, strict)`.
* `random_walk`, `reachable` and `find_cycle` (exhaustive DFS) are in `dynamics.py`.
* Under `tie="neutral"` the **actual** seats and national winner still need a tie rule. The code uses the election's orders, lexicographic by default. This only decides which profile is the real one; voters still treat ties as able to go either way.

## Results checked by the test suite

| Result | Test |
|---|---|
| Fact 1: `f_dist(S', x)` is `x` or `D_0(S')`; a hopeless vote always gives `D_0` | `test_fact1_...` |
| Fact 2: the decomposition | `test_fact2_decomposition` |
| Dominance is a strict partial order; an LD move exists iff the vote is dominated | `test_dominance_...`, `test_ld_move_exists_...` |
| Pivot Lemma (Lemma 2, district tier) | `test_pivot_lemma` |
| Lemma 3: general form and (A), (B), (C) | `test_lemma3` |
| Lemma 4 (i)-(iv) | `test_lemma4` |
| Two elements of `D` are equivalent or trade off | `test_equivalent_or_tradeoff_inside_D` |
| Theorem 5' cycle, and its robustness in `r` | `test_theorem_5_prime_*` |
| Proposition 5''(a): two parties converge | `test_two_parties_converge_...` |
| The counterexamples to the paper's Lemmas 3 and 4 | `test_examples.py` |

These are brute-force checks on random small instances, not proofs.
