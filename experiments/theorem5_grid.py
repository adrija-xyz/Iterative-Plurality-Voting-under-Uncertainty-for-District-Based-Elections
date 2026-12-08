"""The Theorem 5' game over a grid of uncertainty levels.

Prints, for each (r_dist, r_nat), whether LD dynamics from the cycling start state cycle (C)
or reach an equilibrium after n moves (E<n>), and lists the cycle once.

  python experiments/theorem5_grid.py
"""
from districtld import find_cycle, random_walk
from districtld.examples import theorem_5_prime, with_uncertainty

GRID = (0, 0.4, 0.6, 1.0, 1.5, 2.5)
NAMES = "ABC"


def main():
    base, start = theorem_5_prime()
    print("C = cycles forever, E<n> = equilibrium after n moves")
    print("rows: r_dist, columns: r_nat =", GRID)
    for rd in GRID:
        row = []
        for rn in GRID:
            e = with_uncertainty(base, rd, rn)
            if find_cycle(e, [start]):
                row.append("C")
            else:
                row.append(f"E{len(random_walk(e, start).path) - 1}")
        print(f"r_dist={rd:<4}", " ".join(f"{x:>4}" for x in row))

    print("\nThe cycle at r = 0 (seats of districts 3 and 4, and who moves):")
    cycle = find_cycle(base, [start])
    for a, b in zip(cycle, cycle[1:]):
        i = next(j for j in range(len(a)) if a[j] != b[j])
        s = base.seats(a)
        print(f"  seats ({NAMES[s[2]]},{NAMES[s[3]]})  voter {i} moves {NAMES[a[i]]} -> {NAMES[b[i]]}")


if __name__ == "__main__":
    main()
