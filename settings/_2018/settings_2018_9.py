from collections import deque


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
10 players; last marble is worth 1618 points
13 players; last marble is worth 7999 points
17 players; last marble is worth 1104 points
21 players; last marble is worth 6111 points
30 players; last marble is worth 5807 points
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = """
446 players; last marble is worth 71522 points
"""


def parse(line: str) -> tuple[int, int]:
    parts = line.split()
    return int(parts[0]), int(parts[6])

def solve(n_players: int, last_marble: int) -> int:
    circle = deque([0])
    scores = [0] * n_players
    for m in range(1, last_marble + 1):
        if m % 23 == 0:
            circle.rotate(7)
            scores[m % n_players] += m + circle.pop()
            circle.rotate(-1)
        else:
            circle.rotate(-1)
            circle.append(m)
    return max(scores)

def exo1(data: list[str]) -> list[int]:
    return [solve(*parse(line)) for line in data]

def exo2(data: list[str]) -> int:
    p, m = parse(data[0])
    return solve(p, m * 100)

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': [8317, 146373, 2764, 54718, 37305],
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
            'expected': 0,
        },
        'real_data': {
            'type': 'raw',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)