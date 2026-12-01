from collections import Counter
from functools import reduce
from operator import mul


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
57
57
55
57
76
78
57
45
43
78
43
76
43
78
57
45
57
76
43
43
76
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2026_1.txt"

def parse_input(data: list[str]) -> list[int]:
    return [int(x) for x in data if x.strip()]

def solve(data: list[int], count: int=3, reverse: bool=True) -> int:
    cpt = Counter(data)
    sc = sorted(cpt.items(), key=lambda x: x[1], reverse=reverse)
    return reduce(mul, [x[0] for x in sc[:count]])

def exo1(data: list[str]) -> int:
    parsed_data = parse_input(data)
    return solve(parsed_data)

def exo2(data: list[str]) -> int:
    parsed_data = parse_input(data)
    return solve(parsed_data, reverse=False)

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 186276,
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
            'expected': 193050,
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)