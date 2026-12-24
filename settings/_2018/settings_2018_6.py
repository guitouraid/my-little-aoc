from typing import NamedTuple


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
1, 1
1, 6
8, 3
3, 4
5, 5
8, 9
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_6.txt"

class Coord(NamedTuple):
    x: int
    y: int

    def neighbours(self) -> list['Coord']:
        return [
            Coord(self.x + dx, self.y + dy)
            for dx in (-1, 0, 1)
            for dy in (-1, 0, 1)
            if (dx, dy) != (0, 0)
        ]

    def dist(self, other: 'Coord') -> int:
        if self == other:
            return 0
        return abs(self.x - other.x) + abs(self.y - other.y)

class Coordinator:
    def __init__(self, lines: list[str]) -> None:
        self.coords = [
            Coord(*map(int, line.split(', ')))
            for line in lines
        ]
        self.xmin, self.xmax, self.ymin, self.ymax = self._min_max()
        self.dmax = self.xmax - self.xmin + self.ymax - self.ymin

    def _min_max(self) -> tuple[int, int, int, int]:
        first = self.coords[0]
        xmin = xmax = first.x
        ymin = ymax = first.y

        for coord in self.coords:
            xmin = min(xmin, coord.x)
            xmax = max(xmax, coord.x)
            ymin = min(ymin, coord.y)
            ymax = max(ymax, coord.y)

        return xmin, xmax, ymin, ymax

    def _closest(self, coord: Coord) -> int|None:
        distances = {i: coord.dist(c) for i, c in enumerate(self.coords)}
        by_dist = {} 
        for k, v in distances.items():
            by_dist.setdefault(v, []).append(k)
        md = min(by_dist)
        if len(by_dist[md]) == 1:
            return by_dist[md][0]
        return None

    def _list_closest(self) -> list[int|None]:
        return [
            self._closest(Coord(x, y))
            for x in range(self.xmin, self.xmax + 1)
            for y in range(self.ymin, self.ymax + 1)
        ]

    def _finite(self) -> list[int]:
        return [i for i, c in enumerate(self.coords) if 0 < c.x < self.xmax - 1 and 0 < c.y < self.ymax - 1]

    def largest_area(self) -> int:
        finite = self._finite()
        areas = {i: 0 for i in finite}
        for coord in self._list_closest():
            if coord in finite:
                areas[coord] += 1
        return max(areas.values())

    def refined_area(self, max_dist: int) -> int:
        return sum(
            1
            for x in range(self.xmin, self.xmax + 1)
            for y in range(self.ymin, self.ymax + 1)
            if sum(Coord(x, y).dist(c) for c in self.coords) < max_dist
        )

def exo1(data: list[str]) -> int:
    coordinator = Coordinator(data)
    return coordinator.largest_area()

def exo2(data: list[str], max_dist: int) -> int:
    coordinator = Coordinator(data)
    return coordinator.refined_area(max_dist)

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 17,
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
            'expected': 16,
            'kw_args': {'max_dist': 32}
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
            'kw_args': {'max_dist': 10000}
        },
        'runner': exo2,
    },
)