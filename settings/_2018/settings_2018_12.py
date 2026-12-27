from typing import NamedTuple


READ_MODE = "all"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
initial state: #..#.#..##......###...###

...## => #
..#.. => #
.#... => #
.#.#. => #
.#.## => #
.##.. => #
.#### => #
#.#.# => #
#.### => #
##.#. => #
##.## => #
###.. => #
###.# => #
####. => #
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_12.txt"

class State(NamedTuple):
    val: str
    offset: int

    @classmethod
    def from_str(cls, val: str, start: int = 0) -> "State":
        i = 0
        for i in range(len(val)):
            if val[i] == '#':
                return State(val[i:].strip('.'), start + i)
        raise ValueError(f"Invalid state string {val}")

    def sum(self):
        return sum(i + self.offset for i, c in enumerate(self.val) if c == '#')

class Pots:
    def __init__(self, rules: dict[str,str]) -> None:
        self.rules = rules

    def next_gen(self, state: State) -> State:
        ws = '...' + state.val + '...'
        ns = ''.join(
            self.rules.get(ws[i-2:i+3], '.')
            for i in range(2, len(ws) - 2)
        )
        return State.from_str(ns, state.offset - 1)

def parse(data: str) -> tuple[Pots, State]:
    parts = data.split('\n\n')
    state = parts[0].split(': ')[1]
    rules = {}
    for line in parts[1].split('\n'):
        pattern, result = line.split(' => ')
        rules[pattern] = result
    return Pots(rules), State.from_str(state)

def exo1(data: str) -> int:
    pots, state = parse(data)
    for _ in range(20):
        state = pots.next_gen(state)
    return state.sum()

def exo2(data: str) -> int:
    pots, state = parse(data)
    previous = state
    for it in range(1, 1000):
        state = pots.next_gen(state)
        if previous.val == state.val and previous.offset + 1 == state.offset:
            return State(state.val, state.offset + 50000000000 - it).sum()
        previous = state
    raise ValueError("No cycle found")


settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 325,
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
            'expected': 999999999374,
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)