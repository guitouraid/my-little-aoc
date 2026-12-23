from itertools import count


READ_MODE = "all"

### test/real data as raw string ...
TEST_DATA_1 = """
+1
-2
+3
+1

+1
+1
+1

+1
+1
-2

-1
-2
-3
"""

TEST_DATA_2 = """
+1
-2
+3
+1

+1
-1

+3
+3
+4
-2
-4

-6
+3
+8
+5
-6

+7
+7
-2
-7
-4
"""
### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_1.txt"

def find_repeat(frequencies: list[int]) -> int:
    flen = len(frequencies)
    current = 0
    seen = set([current])
    for i in count():
        current += frequencies[i % flen]
        if current in seen:
            return current
        seen.add(current)
    raise ValueError('Should never happen')

def exo1(data: str) -> list[int]:
    return [sum(map(int, line.split('\n'))) for line in data.split('\n\n')]

def exo2(data: str) -> list[int]:
    return [find_repeat(list(map(int, line.split('\n')))) for line in data.split('\n\n')]

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': [3,3,0,-6],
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
            'expected': [2,0,10,5,14],
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)