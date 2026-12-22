READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
..#
#..
...
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2017_22.txt"


def exo1(data: list[str]) -> int:
    infected = {
        (x, y)
        for y, row in enumerate(data)
        for x, state in enumerate(row)
        if state == "#"
    }

    x = (len(data[0]) - 1) // 2
    y = (len(data) - 1) // 2
    directions = ((0, -1), (1, 0), (0, 1), (-1, 0))
    direction = 0
    infections = 0

    for _ in range(10_000):
        position = (x, y)
        if position in infected:
            direction = (direction + 1) % 4
            infected.remove(position)
        else:
            direction = (direction - 1) % 4
            infected.add(position)
            infections += 1

        dx, dy = directions[direction]
        x += dx
        y += dy

    return infections

def exo2(data: list[str]) -> int:
    states = {
        (x, y): "infected"
        for y, row in enumerate(data)
        for x, state in enumerate(row)
        if state == "#"
    }

    x = (len(data[0]) - 1) // 2
    y = (len(data) - 1) // 2
    directions = ((0, -1), (1, 0), (0, 1), (-1, 0))
    direction = 0
    infections = 0

    for _ in range(10000000):
        position = (x, y)
        state = states.get(position)

        if state is None:
            direction = (direction - 1) % 4
            states[position] = "weakened"
        elif state == "weakened":
            states[position] = "infected"
            infections += 1
        elif state == "infected":
            direction = (direction + 1) % 4
            states[position] = "flagged"
        else:
            direction = (direction + 2) % 4
            del states[position]

        dx, dy = directions[direction]
        x += dx
        y += dy

    return infections

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 5587,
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
            'expected': 2511944,
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)