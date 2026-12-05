READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_1 = """
rgbrgbrgbr
?rv
o??v???y
??bg?v??
??b?????
???
"""
TEST_DATA_2 = """
rro??
?g
?g???
??r?????
??g?
??
yy?v?o
???v
b?g??
?y??v?or
????r?o
??
?????
?r??v?r
"""
### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2026_4.txt"

COLORS = "rgbyov"
WILD = "?"

def solve(data: str) -> int:
    for period in range(1, len(data) + 1):
        assigned = [WILD] * period

        for i, char in enumerate(data):
            if char == WILD:
                continue

            slot = i % period
            if assigned[slot] not in (WILD, char):
                break
            assigned[slot] = char
        else:
            return period

    return len(data)


def exo1(data: list[str]) -> int:
    return sum(solve(line) for line in data)

def exo2(data: list[str]) -> int:
    return solve(''.join(data))

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 16,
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
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)