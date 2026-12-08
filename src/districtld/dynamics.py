"""Iterative LD dynamics: random walks, exhaustive cycle search, reachability."""
from __future__ import annotations

import itertools
import random
from typing import Dict, Iterable, List, NamedTuple, Optional

from .election import Election, Profile


class WalkResult(NamedTuple):
    outcome: str  # "equilibrium", "cycle" or "cap"
    path: List[Profile]


def random_walk(
    election: Election,
    start: Profile,
    rng: Optional[random.Random] = None,
    strict: bool = True,
    cap: int = 3000,
) -> WalkResult:
    """Follow uniformly random single-voter LD moves until an equilibrium, a repeated profile, or ``cap`` steps."""
    rng = rng or random.Random(0)
    path = [tuple(start)]
    seen = {path[0]}
    while True:
        moves = election.ld_moves(path[-1], strict)
        if not moves:
            return WalkResult("equilibrium", path)
        nxt = rng.choice(moves).profile
        path.append(nxt)
        if nxt in seen:
            return WalkResult("cycle", path[path.index(nxt):])
        if len(path) > cap:
            return WalkResult("cap", path)
        seen.add(nxt)


def reachable(election: Election, start: Profile, strict: bool = True) -> Dict[Profile, list]:
    """Every profile reachable from ``start``, with its outgoing LD moves."""
    graph: Dict[Profile, list] = {}
    stack = [tuple(start)]
    while stack:
        a = stack.pop()
        if a in graph:
            continue
        graph[a] = election.ld_moves(a, strict)
        stack.extend(mv.profile for mv in graph[a] if mv.profile not in graph)
    return graph


def find_cycle(
    election: Election, starts: Optional[Iterable[Profile]] = None, strict: bool = True
) -> Optional[List[Profile]]:
    """Exhaustive search for a cycle of LD moves (DFS). ``starts`` defaults to every profile.

    Returns the cycle as a list of profiles whose last element equals the first, or None.
    """
    color: Dict[Profile, int] = {}  # 1 = on the current path, 2 = finished
    if starts is None:
        starts = itertools.product(range(election.m), repeat=len(election.voters))
    for s0 in starts:
        s0 = tuple(s0)
        if s0 in color:
            continue
        color[s0] = 1
        path = [s0]
        stack = [iter([mv.profile for mv in election.ld_moves(s0, strict)])]
        while stack:
            for w in stack[-1]:
                c = color.get(w, 0)
                if c == 1:
                    return path[path.index(w):] + [w]
                if c == 0:
                    color[w] = 1
                    path.append(w)
                    stack.append(iter([mv.profile for mv in election.ld_moves(w, strict)]))
                    break
            else:
                color[path.pop()] = 2
                stack.pop()
    return None
