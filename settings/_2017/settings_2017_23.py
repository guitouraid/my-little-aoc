from collections import defaultdict
from math import isqrt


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

    def step(self) -> None:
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

    def run(self) -> int:
        while 0 <= self.pc < len(self.program):
            self.step()

        return self.mul_count


def exo1(data: list[str]) -> int:
    return Coprocessor(data).run()

def exo2(data: list[str]) -> int:
    cpu = Coprocessor(data)
    cpu.registry['a'] = 1

    while 0 <= cpu.pc < len(cpu.program):
        if cpu.program[cpu.pc].startswith('set f '):
            break
        cpu.step()

    if cpu.pc >= len(cpu.program):
        return 0

    # 1 -> 8 / init reg b & c
    # partie 1 b = c = 81
    # partie 2 b = 108100, c = 125100
    start = cpu.registry['b']
    end = cpu.registry['c']

    # 27 -> 32 /    for b in range(start, end + 1, 17):
    #  9 -> 11 /        f = 1, d = e = 2
    # 21 -> 24 /        for d in range(2, b + 1):
    # 17 -> 20 /            for e in range(2, b + 1):
    # 12 -> 16 /                if d * e == b: f = 0
    # 25 -> 26 /        if f == 0: h += 1
    composite_count = 0
    for number in range(start, end + 1, 17):
        if number <= 2:
            continue
        if number % 2 == 0:
            composite_count += 1
            continue

        if any(number % divisor == 0
               for divisor in range(3, isqrt(number) + 1, 2)):
            composite_count += 1

    return composite_count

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