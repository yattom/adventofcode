from aoc.util import DebugPrinter, DIRECTION, Pos, Grid, memoize
from typing import Tuple


dp = DebugPrinter(enabled=False)


type Waypoint = str
type PairOfWaypoints = str


WAYPOINTS: list[Waypoint] = list("roygbv")


def pair(s: Waypoint, g: Waypoint) -> PairOfWaypoints:
    return f'{s}-{g}'


DISTANCES: dict[PairOfWaypoints, int] = {
        pair(s, g): d if (d := (WAYPOINTS.index(g) - WAYPOINTS.index(s)) % len(WAYPOINTS)) > 0 else len(WAYPOINTS)
    for s in WAYPOINTS
    for g in WAYPOINTS
}

def puzzle1(lines: list[str]):
    s = 'r'
    distance = 0
    for c in lines[0].strip():
        g = c
        distance += DISTANCES[pair(s, g)]
        s = c
    return distance


def puzzle2(lines: list[str]):
    FARTHESTS: dict[Waypoint, list[Tuple[Waypoint, int]]] = {
        c: sorted([(g, DISTANCES[pair(c, g)])
                       for g in WAYPOINTS],
                  key=lambda v: v[1],
                  reverse=True)
        for c in WAYPOINTS
    }

    candidates: dict[Waypoint, int] = {}
    for c in lines[0].strip():
        if c not in candidates:
            candidates[c] = 0
        candidates[c] += 1

    s = 'r'
    distance = 0
    while any([v > 0 for v in candidates.values()]):
        for g, d in FARTHESTS[s]:
            if g not in candidates or candidates[g] == 0:
                continue
            distance += d
            candidates[g] -= 1
            s = g
            break
    return distance


def main():
    import sys
    if len(sys.argv) == 1:
        lines = sys.stdin.readlines()
    else:
        with open(sys.argv[1]) as f:
            lines = f.readlines()
    print(puzzle1(lines))
    print(puzzle2(lines))


if __name__ == "__main__":
    main()
