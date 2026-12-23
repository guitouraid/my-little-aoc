from collections import Counter
import re
from typing import NamedTuple


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
#1 @ 1,3: 4x4
#2 @ 3,1: 4x4
#3 @ 5,5: 2x2
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_3.txt"

RE_DIGITS = re.compile(r'\d+')

class Area(NamedTuple):
    id: int
    x: int
    y: int
    width: int
    height: int

def parse_areas(lines: list[str]) -> list[Area]:
    return [Area(*map(int, RE_DIGITS.findall(line))) for line in lines]

def counter(areas: list[Area]) -> Counter:
    return Counter(
        (x, y)
        for area in areas
        for x in range(area.x, area.x + area.width)
        for y in range(area.y, area.y + area.height)
    )

def exo1(data: list[str]) -> int:
    areas = parse_areas(data)
    c = counter(areas)
    return sum(count > 1 for count in c.values())

def exo2(data: list[str]) -> int:
    areas = parse_areas(data)
    c = counter(areas)
    for area in areas:
        if all(
            c[(x, y)] == 1
            for x in range(area.x, area.x + area.width)
            for y in range(area.y, area.y + area.height)
        ):
            return area.id
    raise ValueError("No non-overlapping area found")

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 4,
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