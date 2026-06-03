import re
import time
from copy import copy
from dataclasses import dataclass
from typing import TypeAlias


class DebugPrinter:
    def __init__(self, enabled=False, interval=0):
        self.enabled = enabled
        self.interval = interval
        if self.interval:
            self.start_ns = time.time_ns()
            self.last_ns = self.start_ns

    def print(self, *args, **kwargs):
        if self.enabled:
            print(*args, **kwargs)

    def at_interval(self) -> bool:
        if not self.enabled or not self.interval:
            return False
        if time.time_ns() - self.last_ns > self.interval:
            self.last_ns += self.interval
            return True

    def elapsed(self):
        return (time.time_ns() - self.start_ns) / (1000 * 1000 * 1000)


DIRECTION = {
    (0, -1): '^',
    (0, 1): 'v',
    (-1, 0): '<',
    (1, 0): '>',
}


@dataclass(frozen=True)
class Pos:
    x: int
    y: int


class Grid:
    NESW = [(0, -1), (1, 0), (0, 1), (-1, 0)]

    def __init__(self, grid: list[list[str]]):
        self.grid = [[c for c in l.strip()] for l in grid]
        self.height = len(self.grid)
        self.width = len(self.grid[0])

    def __getitem__(self, pos: Pos):
        if not self.is_point_on_grid(pos):
            return ''
        return self.grid[pos.y][pos.x]

    def __setitem__(self, pos, value):
        self.grid[pos.y][pos.x] = value

    def __copy__(self):
        return Grid([row[:] for row in self.grid])

    def is_point_on_grid(self, pos: Pos):
        x, y = pos.x, pos.y
        return 0 <= x < self.width and 0 <= y < self.height

    def find(self, char: str) -> Pos | None:
        for y, row in enumerate(self.grid):
            for x, c in enumerate(row):
                if c == char:
                    return Pos(x, y)
        return None

    def find_all(self, char: str) -> list[Pos]:
        for y, row in enumerate(self.grid):
            for x, c in enumerate(row):
                if c == char:
                    yield Pos(x, y)

    def dump(self, marks: dict[Pos, str] = None):
        print('-' * 10)
        for y, row in enumerate(self.grid):
            s = ''
            for x, c in enumerate(row):
                if marks and Pos(x, y) in marks:
                    s += marks[Pos(x, y)]
                else:
                    s += c
            print(s)
        print()

    def __iter__(self):
        for y, row in enumerate(self.grid):
            for x, c in enumerate(row):
                yield Pos(x, y), c


def memoize(func):
    memo = {}

    def wrapper(*args, **kwargs):
        key = (repr(args), repr(kwargs.items()))
        if key not in memo:
            memo[key] = func(*args, **kwargs)
        return copy(memo[key])

    return wrapper


dp = DebugPrinter(enabled=True)


@dataclass
class Pair:
    left = None
    right = None

    def __str__(self):
        return f'[{self.left},{self.right}]'

    def __repr__(self):
        return f'[{self.left},{self.right}]'

    def dump(self):
        return str(self)


class TestPair:
    def test_empty(self):
        sut = Pair()
        assert sut.left is None
        assert sut.right is None


class TestParse:
    def test_single(self):
        actual, _ = parse('[1,2]')
        assert (1, 2) == (actual.left, actual.right)

    def test_a_pair_in_pair_left(self):
        actual, _ = parse('[[1,2],3]')
        assert (1, 2) == (actual.left.left, actual.left.right)
        assert 3 == actual.right

    def test_a_pair_in_pair_right(self):
        actual, _ = parse('[1,[2,3]]')
        assert 1 == actual.left
        assert (2, 3) == (actual.right.left, actual.right.right)

    def test_two_pairs_in_pair(self):
        actual, _ = parse('[[1,2],[3,4]]')
        assert (1, 2) == (actual.left.left, actual.left.right)
        assert (3, 4) == (actual.right.left, actual.right.right)


def parse(line, idx = 0) -> Pair:
    current_p = p = Pair()
    step = 'START'
    while idx < len(line):
        c = line[idx]
        idx += 1
        match step:
            case 'START':
                if c == '[':
                    step = 'LEFT'
                    continue
                raise RuntimeError()
            case 'LEFT':
                if c == '[':
                    current_p.left, idx = parse(line, idx - 1)
                    step = 'COMMA'
                    continue
                if c in '0123456789':
                    current_p.left = int(c)
                    step = 'COMMA'
                    continue
                raise RuntimeError()
            case 'COMMA':
                if c == ',':
                    step = 'RIGHT'
                    continue
                raise RuntimeError()
            case 'RIGHT':
                if c == '[':
                    current_p.right, idx = parse(line, idx - 1)
                    step = 'CLOSE'
                    continue
                if c in '0123456789':
                    current_p.right = int(c)
                    step = 'CLOSE'
                    continue
                raise RuntimeError()
            case 'CLOSE':
                if c == ']':
                    return current_p, idx
                raise RuntimeError()
    raise RuntimeError()


class TestExplode:
    def test_simple_pair(self):
        p, _ = parse('[1,2]')
        assert not explode(p)

    def test_level_3(self):
        p, _ = parse('[[[1,2],[3,4]],[[5,6],[7,8]]]')
        assert not explode(p)

    def test_level_4(self):
        p, _ = parse('[[[[1,2],2],[3,4]],[[5,6],[7,8]]]')
        assert explode(p)
        assert p.dump() == '[[[0,4],[3,4]],[[5,6],[7,8]]]'


def explode(pair):
    stack = [(pair, 'S')]
    last = None
    while stack:
        n, d = stack[-1]
        dp.print(stack, n)
        if type(n) is not Pair:
            stack.pop()
        elif len(stack) >= 4:
            break
        elif d == 'S':
            nn, dd = stack.pop()
            stack.append((nn, 'L'))
            stack.append((n.left, 'S'))
        elif d == 'L':
            nn, dd = stack.pop()
            stack.append((nn, 'R'))
            stack.append((n.right, 'S'))
        elif d == 'R':
            stack.pop()  # 右側まで調べ終えた
    else:
        return False

    dp.print(f'pair to explode: {n}')
    return True

def puzzle1(lines: list[str]):
    for l in lines:
        p = parse(l)
        while True:
            if explode(p):
                continue
            if reduce(p):
                continue
            break
    return magnitude(p)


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
