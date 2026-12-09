from itertools import count


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
Seed: abcde
Password start: 60
Password length: 8
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = """
Seed: vpfbcgqd
Password start: 1400
Password length: 16
"""

def parse(data: list[str]) -> tuple[str, int, int]:
    seed = data[0].split(": ")[1]
    password_start = int(data[1].split(": ")[1])
    password_length = int(data[2].split(": ")[1])
    return seed, password_start, password_length

# def gen_pass(data: list[str]) -> str:
#     # as expected, does not fit large numbers
#     seed, password_start, password_length = parse(data)
#     pws = seed
#     pend = password_start + password_length
#     for i in count():
#         if len(pws) >= pend:
#             break
#         pws += pws[i:2*i+1][::-1]
#     return pws[password_start-1:pend-1]

def char_at(seed: str, position: int) -> str:
    """Retourne le caractère à l'index position dans seed."""
    seed_length = len(seed)

    while position >= seed_length:
        # Cherche l'itération i telle que le bloc contenant position
        # commence à seed_length + i * (i + 1) // 2.
        low, high = 0, 1
        while seed_length + high * (high + 1) // 2 <= position:
            high *= 2

        while low + 1 < high:
            middle = (low + high) // 2
            block_start = seed_length + middle * (middle + 1) // 2
            if block_start <= position:
                low = middle
            else:
                high = middle

        i = low
        block_start = seed_length + i * (i + 1) // 2

        # Le bloc ajouté est l'inverse de la tranche [i:2*i+1].
        position = 2 * i - (position - block_start)

    return seed[position]


def gen_pass(data: list[str], add: int = 0) -> str:
    seed, password_start, password_length = parse(data)

    start = password_start + add - 1
    return "".join(
        char_at(seed, position)
        for position in range(start, start + password_length)
    )

def exo1(data: list[str]) -> str:
    return gen_pass(data)

def exo2(data: list[str]) -> str:
    return gen_pass(data, 100000000000000)

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': "dceacbed",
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
            'expected': "edebcaac",
        },
        'real_data': {
            'type': 'raw',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)