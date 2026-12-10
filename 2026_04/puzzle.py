from aoc.util import DebugPrinter, DIRECTION, Pos, Grid, memoize
import pytest


dp = DebugPrinter(enabled=False)


@pytest.mark.parametrize(
    "puzzle, answer",
    [
        ("rgbrgbrgbr", 3),
        ("r?b?g", 3),
        ("???", 1),
        ("?rv", 2),
        ("o??v???y", 5),
        ("??b?????", 1),
    ]
)
def test_solve1(puzzle, answer):
    assert solve1(puzzle) == answer


COLORS = "roygbv"


def test_match():
    puzzle = 'rgbr'
    assert match(puzzle, ['r', 'g', 'b'])


def test_match_with_questions():
    puzzle = 'r?br?'
    assert match(puzzle, ['r', 'g', 'b'])


def test_match_with_questions_too_short():
    puzzle = 'r?b?g'
    assert not match(puzzle, ['r', 'g'])


def test_match_with_questions2():
    puzzle = 'r?b?g'
    assert match(puzzle, ['r', 'g', 'b'])


def match(puzzle, candidates):
    repeat = len(candidates)
    for i in range(repeat):
        c = candidates[i]
        if not all([j + i >= len(puzzle) or
                c == "?" or
                puzzle[j + i] == c or
                puzzle[j + i] == '?'
                for j in range(0, len(puzzle), repeat)]):
            return False
    return True


def solve1(puzzle: str)->int:
    l = 1
    print(f'{puzzle=}')
    while l < len(puzzle):
        print(f'{l=}')
        candidate: list[str] = ['?'] * l
        for i in range(l):
            print(f'{i=} {puzzle[i]=}')
            if puzzle[i] == '?':
                for c in COLORS:
                    candidate[i] = c
                    print(f'{puzzle=}, {candidate=}')
                    if match(puzzle, candidate):
                        return l
            else:
                candidate[i] = puzzle[i]
                print(f'{candidate=}')
                if match(puzzle, candidate):
                    return l

        l += 1
    return -1


def puzzle1(lines: list[str]):
    return 0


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
