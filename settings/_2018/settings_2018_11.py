from itertools import count
from typing import NamedTuple
import numpy


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
18
42
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = """
7315
"""

def power(x: numpy.ndarray, y: numpy.ndarray, serial: int) -> numpy.ndarray:
    rack = (x + 1) + 10
    power = rack * (y + 1)
    power += serial
    power *= rack
    return (power // 100 % 10) - 5


class Pos(NamedTuple):
    i: int
    j: int

    def power(self, serial: int) -> int:
        rack_id = self.i + 10
        power = (rack_id * self.j + serial) * rack_id
        return (power // 100) % 10 - 5

class PRS(NamedTuple):
    pos: Pos
    rank: int
    score: int

    def to_print(self):
        return f"{self.pos.i},{self.pos.j},{self.rank}|{self.score}"

def np_grid(serial: int) -> numpy.ndarray:
    def my_pow(i: numpy.ndarray, j: numpy.ndarray) -> numpy.ndarray:
        return power(i, j, serial)
    return numpy.fromfunction(my_pow, (300, 300))

def np_rank(grid: numpy.ndarray, rank: int) -> PRS:
    windows = sum(
        (
            grid[x:x-rank+1 or None, y:y-rank+1 or None]
            for x in range(rank)
            for y in range(rank)
        ),
        numpy.zeros_like(
            grid[: grid.shape[0] - rank + 1, : grid.shape[1] - rank + 1]
        ),
    )
    maximum = int(windows.max())
    location = numpy.where(windows == maximum)
    return PRS(Pos(location[0][0] + 1, location[1][0] + 1), rank, maximum)

def np_best(grid: numpy.ndarray) -> PRS:
    prm = PRS(Pos(0, 0), 0, 0)
    for rank in count(3):
        prs = np_rank(grid, rank)
        if prs[2] < 0:
            break
        if prs[2] > prm[2]:
            prm = prs
    return prm

def exo1(data: list[str]) -> str:
    serials = [int(line.strip()) for line in data]
    grids = [np_grid(serial) for serial in serials]
    return '/'.join(np_rank(grid, 3).to_print() for grid in grids)

def exo2(data: list[str]) -> str:
    serials = [int(line.strip()) for line in data]
    grids = [np_grid(serial) for serial in serials]
    return '/'.join([np_best(grid).to_print() for grid in grids])

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': '33,45,3|29/21,61,3|30',
        },
        'real_data': {
            'type': 'raw',
            'from': REAL_DATA_1,
        },
        'runner': exo1,
    },
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_2,
            'expected': '90,269,16|113/232,251,12|119',
        },
        'real_data': {
            'type': 'raw',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)