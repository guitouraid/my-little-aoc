from itertools import combinations, count

from shapely import area


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_1 = """
#...#
.....
.....
.....
#...#

.#..#
.....
.....
.#..#
.....

.....
.....
.##..
.##..
.....

#.###
.##.#
##.##
.#.#.
.##.#

#..#
.##.
.##.
#..#

#...#
.....
..#.#
.....
#.#.#

#...#..
.......
..#...#
.......
#...#..
.......
..#...#

.##..
.##.#
.....
#.##.
..##.

#.#.#
.....
#.#.#
.....
#.#.#

#####
#####
#####
#####
#####
"""

TEST_DATA_2 = """
#...#
.....
.....
.....
#...#

.#...
....#
.....
#....
...#.

..#..
.....
#...#
.....
..#..

....#..
.......
#......
.......
......#
.......
..#....

#..#..#
.......
.......
#..#..#
.......
.......
#..#..#

..#....
....#..
.#....#
...#...
#....#.
..#....
....#..

#.###
.##.#
##.##
.#.#.
.##.#

#######
#######
#######
#######
#######
#######
#######
"""


### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2026_3.txt"

def parse(data: list[str]) -> list[list[str]]:
    areas = []
    current = []
    for line in data:
        if line.strip() == "":
            if current:
                areas.append(current)
                current = []
        else:
            current.append(line)

    if current:
        areas.append(current)
    return areas

def other_corners(j: int, i: int, k: int) -> list[tuple[int, int]]:
    return [
        (j + k, i),
        (j, i + k),
        (j + k, i + k)
    ]

def count_squares(area: list[str]) -> int:
    cpt = 0
    height = len(area)
    assert height > 0
    width = len(area[0])
    assert width > 0
    for j in range(height - 1):
        for i in range(width - 1):
            if area[j][i] == '#':
                for k in count(1):
                    if j + k >= height or i + k >= width:
                        break
                    if all(area[jj][ii] == '#' for jj, ii in other_corners(j, i, k)):
                        cpt += 1
    return cpt

def count_all_squares(area: list[str]) -> int:
    cpt = 0
    points = [(j, i) for j in range(len(area)) for i in range(len(area[0])) if area[j][i] == '#']
    unique = set(points)
    assert len(unique) == len(points), "Duplicate points found"
    for (x1, y1), (x2, y2) in combinations(points, 2):
        (dx, dy) = (x2 - x1, y2 - y1)
        if (x1 - dy, y1 + dx) in unique and (x2 - dy, y2 + dx) in unique:
            cpt += 1
    return cpt // 2

def exo1(data: list[str]) -> list[int]:
    return [count_squares(area) for area in parse(data)]

def exo2(data: list[str]) -> list[int]:
    return [count_all_squares(area) for area in parse(data)]

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': [1, 1, 1, 1, 2, 2, 2, 2, 5, 30],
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
            'expected': [1, 1, 1, 1, 6, 6, 5, 196],
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)