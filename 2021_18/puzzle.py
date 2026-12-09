import re
import time
from copy import copy
from dataclasses import dataclass
from typing import TypeAlias
import pytest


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

    def test_larget_than_9(self):
        actual, _ = parse('[1,19]')
        assert (1, 19) == (actual.left, actual.right)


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
                    if line[idx] in '0123456789':
                        current_p.left = 10 * current_p.left + int(line[idx])
                        idx += 1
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
                    if line[idx] in '0123456789':
                        current_p.right = 10 * current_p.right + int(line[idx])
                        idx += 1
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
        assert not explode(p)

    def test_level_5(self):
        p, _ = parse('[[[[[1,2],3],4],[5,6]],[[7,8],[9,1]]]')
        assert explode(p)
        assert p.dump() == '[[[[0,5],4],[5,6]],[[7,8],[9,1]]]'

    @pytest.mark.parametrize('input,expected', [
        ('[1,2]', '[1,2]'),
        ('[[[[[9,8],1],2],3],4]', '[[[[0,9],2],3],4]'),
        ('[7,[6,[5,[4,[3,2]]]]]', '[7,[6,[5,[7,0]]]]'),
        ('[[6,[5,[4,[3,2]]]],1]', '[[6,[5,[7,0]]],3]'),
        ('[[3,[2,[1,[7,3]]]],[6,[5,[4,[3,2]]]]]', '[[3,[2,[8,0]]],[9,[5,[4,[3,2]]]]]'),
        ('[[3,[2,[8,0]]],[9,[5,[4,[3,2]]]]]', '[[3,[2,[8,0]]],[9,[5,[7,0]]]]'),
    ])
    def test_from_examples(self, input, expected):
        p, _ = parse(input)
        explode(p)
        assert p.dump() == expected

    class TestAddNumber:
        def test_add_left_1_level_up(self):
            p, _ = parse('[1,[2,3]]')
            stack = [(p, 'R'), (p.right, 'S')]
            target = p.right
            add_left(stack, 2)
            assert p.left == 3

        def test_add_left_1_level_up_in_the_middle(self):
            p, _ = parse('[1,[2,[3,4]]]')
            stack = [(p, 'R'), (p.right, 'R'), (p.right.right, 'S')]
            target = p.right.right
            add_left(stack, 3)
            assert p.right.left == 2 + 3

        def test_add_left_1_level_and_down(self):
            p, _ = parse('[1,[[2,3],[4,5]]]')
            stack = [(p, 'R'), (p.right, 'R'), (p.right.right, 'S')]
            target = p.right.right
            add_left(stack, 4)
            assert p.right.left.right == 3 + 4


def test_split():
    p, _ = parse('[1,[2,[11,4]]]')
    split(p)
    assert p.dump() == '[1,[2,[[5,6],4]]]'


class TestPairCursor:
    def test_leftmost_leaf(self):
        p, _ = parse('[1,[2,[3,4]]]')
        c = PairCursor(root=p)
        c.leftmost_leaf()
        assert 1 == c.value_at()

    def test_traverse_leaf_right(self):
        p, _ = parse('[1,[2,[3,4]]]')
        c = PairCursor(root=p)
        c.leftmost_leaf()
        c.traverse_leaf_right()
        assert 2 == c.value_at()


class PairCursor:
    def __init__(self, root: Pair):
        self._root = self.current = root

    def leftmost_leaf(self):
        while True:
            self.current = self.current.left
            if is_number(self.current):
                break

    def value_at(self):
        return self.current

    def traverse_leaf_right(self):
        self.current = self.current.right




def is_number(target):
    return type(target) is not Pair


def split(pair):
    p = Pair()
    p.left = 5
    p.right = 6
    pair.right.right.left = p


def add_left(stack, add_num):
    # go up until target's in the right
    for idx in range(len(stack) - 2, -1, -1):
        if stack[idx][1] == 'R':
            pair_under_cursor = stack[idx][0]
            break
    else:
        return  # no left number to add

    # if the pair's left is a number, add here
    if is_number(pair_under_cursor.left):
        pair_under_cursor.left += add_num
        return

    # go down right to find a number
    pair_under_cursor = pair_under_cursor.left
    while True:
        if is_number(pair_under_cursor.right):
            pair_under_cursor.right += add_num
            return
        pair_under_cursor = pair_under_cursor.right


def add_right(stack, add_num):
    # go up until target's in the left
    for idx in range(len(stack) - 2, -1, -1):
        if stack[idx][1] == 'L':
            pair_under_cursor = stack[idx][0]
            break
    else:
        return  # no left number to add

    # if the pair's right is a number, add here
    if is_number(pair_under_cursor.right):
        pair_under_cursor.right += add_num
        return

    # go down left to find a number
    pair_under_cursor = pair_under_cursor.right
    while True:
        if is_number(pair_under_cursor.left):
            pair_under_cursor.left += add_num
            return
        pair_under_cursor = pair_under_cursor.left


def replace_with_zero(stack, target):
    if stack[-1][0] != target:
        raise RuntimeError()

    if stack[-2][1] == 'L':
        stack[-2][0].left = 0
    elif stack[-2][1] == 'R':
        stack[-2][0].right = 0
    else:
        raise RuntimeError()


def explode(pair):
    stack = [(pair, 'S')]
    need = need_to_explode(stack)
    if not need:
        return False

    target = stack[-1][0]
    dp.print(f'pair to explode: {target}')
    add_left(stack, target.left)
    add_right(stack, target.right)
    replace_with_zero(stack, target)
    return True


def need_to_explode(stack: list[tuple[Pair, str]]):
    last = None
    while stack:
        n, d = stack[-1]
        dp.print(stack, n)
        if type(n) is not Pair:
            stack.pop()
        elif len(stack) >= 5:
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

    return True


def puzzle1(lines: list[str]):
    for l in lines:
        p = parse(l)
        while True:
            if explode(p):
                continue
            if split(p):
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
