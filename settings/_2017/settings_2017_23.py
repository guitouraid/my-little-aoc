from collections import defaultdict


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
set a 2
mul a 3
jnz a 2
set b 1
mul b 2
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2017_23.txt"


class Coprocessor:
    def __init__(self, program: list[str]) -> None:
        self.program = program
        self.registry: defaultdict[str, int] = defaultdict(int)
        self.pc = 0
        self.mul_count = 0

    def get_value(self, arg: str) -> int:
        try:
            return int(arg)
        except ValueError:
            return self.registry[arg]

    def run(self) -> int:
        while 0 <= self.pc < len(self.program):
            instr, *args = self.program[self.pc].split()

            match instr:
                case 'set':
                    self.registry[args[0]] = self.get_value(args[1])
                    self.pc += 1
                case 'sub':
                    self.registry[args[0]] -= self.get_value(args[1])
                    self.pc += 1
                case 'mul':
                    self.registry[args[0]] *= self.get_value(args[1])
                    self.mul_count += 1
                    self.pc += 1
                case 'jnz':
                    if self.get_value(args[0]) != 0:
                        self.pc += self.get_value(args[1])
                    else:
                        self.pc += 1
                case _:
                    raise ValueError(f'Invalid instruction: {instr}')

        return self.mul_count


def exo1(data: list[str]) -> int:
    return Coprocessor(data).run()

def exo2(data: list[str]) -> int:
    return 0

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 2,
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