READ_MODE = "all"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
dabAcCaCBAcCcaDA
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_5.txt"

def reacted(polymer: str) -> str:
    stack = []
    for unit in polymer:
        if stack and stack[-1].swapcase() == unit:
            stack.pop()
        else:
            stack.append(unit)
    return ''.join(stack)

def unique(polymer: str) -> str:
    return ''.join(
        c for c in set(polymer)
        if c.islower()
    )

def remove_units(polymer: str) -> list[str]:
    return [
        polymer.replace(c, '').replace(c.upper(), '')
        for c in unique(polymer)
    ]

def exo1(data: str) -> int:
    return len(reacted(data))

def exo2(data: str) -> int:
    return min(len(reacted(unit)) for unit in remove_units(data))

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 10,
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
            'expected': 4
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)