from aoc.util import DebugPrinter, DIRECTION, Pos, Grid, memoize


dp = DebugPrinter(enabled=False)


def puzzle1(lines: list[str]):
    ids = {}
    for l in lines:
        elem = l.strip()
        if elem not in ids:
            ids[elem] = 0
        ids[elem] += 1
    top3 = [int(v[0])
            for v in
            sorted(list(ids.items()), key=lambda v: v[1], reverse=True)[:3]]
    return top3[0] * top3[1] * top3[2]


def puzzle2(lines: list[str]):
    ids = {}
    for l in lines:
        elem = l.strip()
        if elem not in ids:
            ids[elem] = 0
        ids[elem] += 1
    bottom3 = [int(v[0])
            for v in
            sorted(list(ids.items()), key=lambda v: v[1], reverse=False)[:3]]
    return bottom3[0] * bottom3[1] * bottom3[2]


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
