from aoc.util import DebugPrinter, DIRECTION, Pos, Grid, memoize


dp = DebugPrinter(enabled=False)


def puzzle1(lines: list[str]):
    grid = Grid(lines)
    trees_by_x: dict[int, list[int]] = {}
    for pos in grid.find_all("#"):
        if pos.x not in trees_by_x:
            trees_by_x[pos.x] = []
        trees_by_x[pos.x].append(pos.y)
    print(trees_by_x)

    count_of_rect = 0
    for x in trees_by_x:
        for idx_y, y in enumerate(trees_by_x[x][:-1]):
            print(f'{x=}, {y=}')
            for next_y in trees_by_x[x][idx_y + 1:]:
                edge = next_y - y
                if (grid[Pos(x + edge, y)] == '#' and
                    grid[Pos(x + edge, y + edge)] == '#'):
                    count_of_rect += 1

    return count_of_rect


def puzzle2(lines: list[str]):
    return 0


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
