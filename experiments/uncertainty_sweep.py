"""How the uncertainty parameters affect convergence: random games, random LD walks.

For each (r_dist, r_nat) the script draws T random games (uniform random preferences, every
voter with the same r values), runs up to W random walks of strict LD moves from random starts,
and reports
  * the share of games in which a walk found a cycle (a lower bound on cycling games),
  * the share of random profiles with at least one LD move,
  * the average number of moves of walks that reached an equilibrium.

Examples:
  python experiments/uncertainty_sweep.py --grid nat
  python experiments/uncertainty_sweep.py --grid both --games 120 --walks 8 --sizes 3 3 3 3 3
  python experiments/uncertainty_sweep.py --pairs 0,0 0,0.5 1,0.5
"""
from __future__ import annotations

import argparse
import random

from districtld import random_election, random_profile, random_walk

GRIDS = {
    "both": [(r, r) for r in (0, 0.25, 0.5, 1, 2)],
    "dist": [(r, 0) for r in (0, 0.25, 0.5, 1, 2)],
    "nat": [(0, r) for r in (0, 0.25, 0.5, 1, 2)],
}


def sweep(r_dist, r_nat, games, walks, sizes, m, tie, seed):
    rng = random.Random(seed)
    cyc = active = states = steps = finished = 0
    for _ in range(games):
        e = random_election(m, sizes, rng, r_dist, r_nat, tie)
        for _ in range(walks):
            start = random_profile(e, rng)
            states += 1
            active += bool(e.ld_moves(start))
            res = random_walk(e, start, rng)
            if res.outcome != "equilibrium":
                cyc += 1
                break
            steps += len(res.path) - 1
            finished += 1
    print(f"r_dist={r_dist:<5} r_nat={r_nat:<5} | games with a cycle {100 * cyc / games:5.1f}%"
          f" | random states with a move {100 * active / states:5.1f}%"
          f" | avg moves to equilibrium {steps / max(finished, 1):.2f}", flush=True)


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--grid", choices=sorted(GRIDS), help="a predefined list of (r_dist, r_nat)")
    p.add_argument("--pairs", nargs="*", default=[], help="explicit r_dist,r_nat pairs, e.g. 0,0.5")
    p.add_argument("--games", type=int, default=120)
    p.add_argument("--walks", type=int, default=8)
    p.add_argument("--sizes", type=int, nargs="+", default=[3, 3, 3, 3, 3], help="voters per district")
    p.add_argument("--parties", type=int, default=3)
    p.add_argument("--tie", choices=["neutral", "fixed"], default="neutral")
    p.add_argument("--seed", type=int, default=1)
    a = p.parse_args()
    pairs = list(GRIDS[a.grid]) if a.grid else []
    pairs += [tuple(float(x) for x in s.split(",")) for s in a.pairs]
    if not pairs:
        p.error("give --grid or --pairs")
    for rd, rn in pairs:
        sweep(rd, rn, a.games, a.walks, a.sizes, a.parties, a.tie, a.seed)


if __name__ == "__main__":
    main()
