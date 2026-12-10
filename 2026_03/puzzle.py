from aoc.util import DebugPrinter, DIRECTION, Pos, Vector, Grid, memoize


dp = DebugPrinter(enabled=False)


def test_pos_minus_pos():
    vector = Pos(4, 2) - Pos(0, 2)
    assert vector == Vector(4, 0)


class TestSkewedSquare:
    def test_真横(self):
        grid = Grid(['#...#', '.....', '.....', '.....', '#...#'])
        p1, p2 = list(grid.find_all('#'))[0:2]
        assert is_part_of_a_rect(p1, p2, grid)

    def test_真横_下がない(self):
        grid = Grid(['#...#', '.....', '.....', '.....', '....#'])
        p1, p2 = list(grid.find_all('#'))[0:2]
        assert not is_part_of_a_rect(p1, p2, grid)

    def test_真横_対角がない(self):
        grid = Grid(['#...#', '.....', '.....', '.....', '#....'])
        p1, p2 = list(grid.find_all('#'))[0:2]
        assert not is_part_of_a_rect(p1, p2, grid)

    def test_時計回りに傾く(self):
        grid = Grid(['.#...', '....#', '.....', '#....', '...#.'])
        p1 = Pos(1, 0)
        assert is_there_a_rect(p1, grid)

    def test_半時計回りに傾く(self):
        grid = Grid(['...#.', '#....', '.....', '....#', '.#...'])
        p1 = Pos(3, 0)
        assert is_there_a_rect(p1, grid)

    def test_半時計回りに傾く_y最小から始めないと見つからない(self):
        grid = Grid(['...#.', '#....', '.....', '....#', '.#...'])
        p1 = Pos(0, 1)
        assert not is_there_a_rect(p1, grid)


def is_there_a_rect(pos:Pos, grid:Grid)->bool:
    points_in_right_to_bottom = [p for p in grid.find_all('#') if p.x > pos.x and p.y >= pos.y]
    return any([is_part_of_a_rect(pos, pp, grid) for pp in points_in_right_to_bottom])


def is_part_of_a_rect(p1:Pos, p2:Pos, grid:Grid)->bool:
    v1 = p2 - p1
    v2 = Vector(-v1.y, v1.x)
    if grid[p1 + v2] != '#':
        return False
    if grid[p1 + v1 + v2] != '#':
        return False
    return True


def puzzle1(lines: list[str]):
    grid = Grid(lines)
    trees_by_x: dict[int, list[int]] = {}
    for pos in grid.find_all("#"):
        if pos.x not in trees_by_x:
            trees_by_x[pos.x] = []
        trees_by_x[pos.x].append(pos.y)
    dp.print(trees_by_x)

    count_of_rect = 0
    for x in trees_by_x:
        for idx_y, y in enumerate(trees_by_x[x][:-1]):
            dp.print(f'{x=}, {y=}')
            for next_y in trees_by_x[x][idx_y + 1:]:
                edge = next_y - y
                if (grid[Pos(x + edge, y)] == '#' and
                    grid[Pos(x + edge, y + edge)] == '#'):
                    count_of_rect += 1

    return count_of_rect


def puzzle2(lines: list[str]):
    grid = Grid(lines)
    count_of_rect = 0
    for p1 in grid.find_all('#'):
        for p2 in [p for p in grid.find_all('#') if p.x > p1.x and p.y >= p1.y]:
            if is_part_of_a_rect(p1, p2, grid):
                count_of_rect += 1

    return count_of_rect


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
