# district-ld

Iterative **local-dominance (LD)** voting in **district-based (two-tier) Plurality elections** under strict uncertainty.

This extends R. Meir, *Plurality Voting under Uncertainty*, from one election to two tiers:

* Plurality in each of `K` districts, with the same `m` parties everywhere.
* Plurality over seats nationally.
* Atomic voters who care only about the **national** winner.
* Two uncertainty parameters per voter: `r_dist` for district vote counts and `r_nat` for seat counts. Both use the multiplicative distance with integer (inward-rounded) ranges.

The package computes each voter's possible winners, the seat relation, α-dominance and LD sets. It runs LD dynamics, searches for cycles, and checks the lemmas of the notes by brute force.

## Install

```bash
python -m pip install -e ".[test]"   # Python 3.9+, no runtime dependencies
python -m pytest                      # about 2 seconds
```

## Quick start

```python
from districtld import make_view, ld_set, w_dist, w_nat, possible_outcomes

# One voter's situation, written down directly (parties a, b, c = 0, 1, 2).
view = make_view(
    S=(0, 1, 2),        # district counts without her vote
    phi=(1, 0, 1),      # seats of the other districts
    pref=(0, 1, 2),     # a > b > c
    r_dist=0, r_nat=0,
    tie="fixed",        # or "neutral" (the paper's convention)
)
ld_set(view, 0)          # [1]   : from voting a, her LD move is to b
w_nat(view)              # {0, 2}: a and c are possible national winners
possible_outcomes(view, 1)   # {0}: voting b makes a the national winner
```

```python
from districtld import find_cycle
from districtld.examples import theorem_5_prime

election, start = theorem_5_prime()   # 4 districts, 3 parties, 12 voters
find_cycle(election, [start])         # the 4-step LD cycle
```

See `src/districtld/examples.py` for the other worked examples: stepping aside, the denial route, and the counterexamples to the paper's Lemmas 3 and 4.

## Experiments

```bash
python experiments/theorem5_grid.py                 # Theorem 5' game over a grid of (r_dist, r_nat)
python experiments/uncertainty_sweep.py --grid nat  # random games: effect of r_nat
python experiments/uncertainty_sweep.py --pairs 0,0 0,0.5 1,0.5 --sizes 3 3 3 3 3
```

Cycle percentages from `uncertainty_sweep.py` are lower bounds: a game counts as cycling only if one of its random walks finds a cycle.

## Layout

```
src/districtld/
  beliefs.py       belief ranges, belief boxes, Plurality with tie orders
  view.py          View: one voter's observations, uncertainty and tie convention
  dominance.py     W_dist, W_nat, seat relation, alpha-beats/dominates, LD sets, strict LD
  election.py      Election, Voter: profiles, seats, national winner, each voter's view, LD moves
  dynamics.py      random walks, reachability, exhaustive cycle search
  random_games.py  random elections and profiles
  examples.py      the worked examples from the notes
tests/             brute-force checks of the lemmas and examples
experiments/       scripts behind the simulation results
docs/model.md      the model, notation, and where each concept lives in the code
```

## Conventions to keep in mind

* **Ties.** `tie="neutral"`: in every belief state a tie can go either way (the paper's convention). `tie="fixed"`: one known order per district and one nationally. Results can differ between the two.
* **Actual outcome under neutral ties.** The real seats and winner still use a tie order: the election's, lexicographic by default.
* **Cost.** The number of belief states multiplies over parties, counts and tie orders. Keep `m` small (3–5) and counts modest, especially with neutral ties.
