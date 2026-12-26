from itertools import count
import re
from typing import Iterable, NamedTuple


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
position=< 9,  1> velocity=< 0,  2>
position=< 7,  0> velocity=<-1,  0>
position=< 3, -2> velocity=<-1,  1>
position=< 6, 10> velocity=<-2, -1>
position=< 2, -4> velocity=< 2,  2>
position=<-6, 10> velocity=< 2, -2>
position=< 1,  8> velocity=< 1, -1>
position=< 1,  7> velocity=< 1,  0>
position=<-3, 11> velocity=< 1, -2>
position=< 7,  6> velocity=<-1, -1>
position=<-2,  3> velocity=< 1,  0>
position=<-4,  3> velocity=< 2,  0>
position=<10, -3> velocity=<-1,  1>
position=< 5, 11> velocity=< 1, -2>
position=< 4,  7> velocity=< 0, -1>
position=< 8, -2> velocity=< 0,  1>
position=<15,  0> velocity=<-2,  0>
position=< 1,  6> velocity=< 1,  0>
position=< 8,  9> velocity=< 0, -1>
position=< 3,  3> velocity=<-1,  1>
position=< 0,  5> velocity=< 0, -1>
position=<-2,  2> velocity=< 2,  0>
position=< 5, -2> velocity=< 1,  2>
position=< 1,  4> velocity=< 2,  1>
position=<-2,  7> velocity=< 2, -2>
position=< 3,  6> velocity=<-1, -1>
position=< 5,  0> velocity=< 1,  0>
position=<-6,  0> velocity=< 2,  0>
position=< 5,  9> velocity=< 1, -2>
position=<14,  7> velocity=<-2,  0>
position=<-3,  6> velocity=< 2, -1>
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_10.txt"


RE_NUMBER = re.compile(r"(-?\d+)")


class Pos(NamedTuple):
    x: int
    y: int


class Point(NamedTuple):
    pos: Pos
    vx: int
    vy: int

def parse(line: str) -> Point:
    m = RE_NUMBER.findall(line)
    assert m and len(m) == 4
    return Point(Pos(int(m[0]), int(m[1])), int(m[2]), int(m[3]))

class Text:
    def __init__(self, pos: Iterable[Pos]) -> None:
        self.pos = set(pos)
        self.min_x = min(p.x for p in self.pos)
        self.min_y = min(p.y for p in self.pos)
        self.max_x = max(p.x for p in self.pos)
        self.max_y = max(p.y for p in self.pos)
        self.size = abs(self.max_x - self.min_x) * abs(self.max_y - self.min_y)
        # self.distance = sum(
        #     abs(p.x - op.x) + abs(p.y - op.y)
        #     for p in self.pos
        #     for op in self.pos
        #     if p != op
        # )

    def print(self):
        rows = ""
        for j in range(self.min_y, self.max_y + 1):
            for i in range(self.min_x, self.max_x + 1):
                if any(p == Pos(i, j) for p in self.pos):
                    rows += "#"
                else:
                    rows += "."
            rows += "\n"
        print(rows)


class Texts:
    def __init__(self, points: list[Point]) -> None:
        self._points = points
        self._pos = {
            0: Text(p.pos for p in points)
        }

    def iter(self, it: int) -> Text:
        return self._pos.get(it, Text([
            p
            for p in map(
                lambda p: Pos(p.pos.x + it * p.vx, p.pos.y + it * p.vy),
                self._points
            )
        ]))

    def is_descending(self, it: int) -> bool:
        return self.iter(it).size > self.iter(it + 1).size

    def solve(self) -> int:
        end = start = 0
        assert self.is_descending(start)
        for i in count(1):
            end = 2**i
            if self.is_descending(end):
                start = end
            else:
                break
        while True:
            if (middle := (start + end) // 2) == start:
                if self.is_descending(start):
                    return end
                else:
                    return start
            if self.is_descending(middle):
                start = middle
            else:
                end = middle
        raise ValueError("No solution found")


def exo1(data: list[str]) -> str:
    points = [parse(line) for line in data]
    texts = Texts(points)
    sol = texts.solve()
    texts.iter(sol).print()
    return 'HI'

def exo2(data: list[str]) -> int:
    points = [parse(line) for line in data]
    texts = Texts(points)
    sol = texts.solve()
    return sol

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 'HI',
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_1,
        },
        'runner': exo1,
    },
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_2,
            'expected': 3,
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)