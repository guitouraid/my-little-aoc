from typing import NamedTuple


READ_MODE = "all"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
Begin in state A.
Perform a diagnostic checksum after 6 steps.

In state A:
  If the current value is 0:
    - Write the value 1.
    - Move one slot to the right.
    - Continue with state B.
  If the current value is 1:
    - Write the value 0.
    - Move one slot to the left.
    - Continue with state B.

In state B:
  If the current value is 0:
    - Write the value 1.
    - Move one slot to the left.
    - Continue with state A.
  If the current value is 1:
    - Write the value 1.
    - Move one slot to the right.
    - Continue with state A.
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2017_25.txt"

class StateOp(NamedTuple):
    value: int # value to write
    move: int # move direction
    next_state: str # next state

type State = tuple[StateOp, StateOp]

class TuringMachine:
    MOVE = {
        'right': 1,
        'left': -1
    }

    def __init__(self, data: list[list[str]], state: str):
        self.states = {sid: state for sid, state in map(self._state, data)}
        self.reset(state)

    def _state(self, data: list[str]) -> tuple[str, State]:
        last_by_line = [line.split()[-1] for line in data]
        sid = last_by_line[0]
        state_f = StateOp(int(last_by_line[2]), self.MOVE[last_by_line[3]], last_by_line[4])
        state_t = StateOp(int(last_by_line[6]), self.MOVE[last_by_line[7]], last_by_line[8])
        return sid, (state_f, state_t)

    def reset(self, state: str):
        assert state in self.states
        self.state = state
        self.index = 0
        self.ones = set()

    def current(self) -> int:
        return int(self.index in self.ones)

    def process(self, steps: int = 1):
        for _ in range(steps):
            # current_value = self.current()
            current_value = self.index in self.ones
            op = self.states[self.state][current_value]
            # Write value
            if op.value == 1:
                self.ones.add(self.index)
            else:
                self.ones.discard(self.index)
            # Move
            self.index += op.move
            # Change state
            self.state = op.next_state

def parse_input(data: str) -> tuple[TuringMachine, int]:
    lines_groups = [[line[:-1] for line in group.split('\n')] for group in data.split('\n\n')]
    start_state = lines_groups[0][0].split()[-1]
    steps = int(lines_groups[0][1].split()[-2])
    tm = TuringMachine(lines_groups[1:], start_state)
    return tm, steps


def exo1(data: str) -> int:
    tm, steps = parse_input(data)
    tm.process(steps)
    return len(tm.ones)

def exo2(data: str) -> int:
    raise ValueError('No part 2')
    return 0

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 3,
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
            'expected': 0,
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)