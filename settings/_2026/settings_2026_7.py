from sympy import Eq, Symbol, linsolve

READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
A is at 10606,13707
B is +17,-161 from A
C is -91,+60 from D
E is at 10379,13888
G is +0,-0 from H
SHOVEL is between F and C
F is at 9960,13817
D is between E and B
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2026_7.txt"


def coordinates(input_str: str) -> tuple[int, int]:
    try:
        t = tuple(map(int, input_str.split(",")))
        assert len(t) == 2
    except (ValueError, AssertionError):
        raise ValueError(f"Invalid coordinates format for string '{input_str}'")
    return t

class ShovelFinder:
    def __init__(self, data: list[str]):
        self.instructions = {k: v for k, v in (line.split(" is ") for line in data if " is " in line)}
        self.computed = {}

    def _cache_result(self, mark: str, result: tuple[int, int]) -> tuple[int, int]:
        self.computed[mark] = result
        return result

    def compute(self, mark: str = 'SHOVEL') -> tuple[int, int]:
        if result := self.computed.get(mark):
            return result
        if not (instruct_s := self.instructions.get(mark)):
            raise ValueError(f"Instruction for mark '{mark}' not found")
        instruct_l = instruct_s.split()
        match len(instruct_l):
            case 2 if instruct_l[0] == 'at':
                try:
                    return self._cache_result(mark, coordinates(instruct_l[1]))
                except ValueError as e:
                    raise ValueError(f'Invalid instruction {instruct_s}') from e
            case 3 if instruct_l[1] == "from":
                try:
                    opl = coordinates(instruct_l[0])
                    opr = self.compute(instruct_l[2])
                    return self._cache_result(mark, (opl[0] + opr[0], opl[1] + opr[1]))
                except ValueError as e:
                    raise ValueError(f'Invalid instruction {instruct_s}') from e
            case 4 if instruct_l[0] == "between" and instruct_l[2] == "and":
                try:
                    opl = self.compute(instruct_l[1])
                    opr = self.compute(instruct_l[3])
                    return self._cache_result(mark, ((opl[0] + opr[0]) // 2, (opl[1] + opr[1]) // 2))
                except ValueError as e:
                    raise ValueError(f'Invalid instruction {instruct_s}') from e
            case _:
                raise ValueError(f"Unhandled instruction format for mark '{mark}'")

class ShovelSolver:
    # 1 solver per axis is much more efficient
    def __init__(self, data: list[str]) -> None:
        unique = set(word for line in data for word in line.split() if word.isupper())
        self.coords = {mark: Symbol(mark, integer=True) for mark in unique}
        self.vars = tuple(symbol for symbol in self.coords.values())
        self.eq_x, self.eq_y = self._gen_equations(data)
        self._solutions = None

    def _gen_equations(self, data: list[str]):
        equations = ([],[])
        for line in data:
            splitted = line.split()
            # always in the form "A is at x,y"
            if "is at" in line:
                x, y = map(int, splitted[3].split(','))
                equations[0].append(Eq(self.coords[splitted[0]], x))
                equations[1].append(Eq(self.coords[splitted[0]], y))
            # always in the form "A is x,y from B"
            elif "from" == splitted[3]:
                x, y = map(int, splitted[2].split(','))
                equations[0].append(Eq(self.coords[splitted[0]] - self.coords[splitted[4]], x)) # type: ignore
                equations[1].append(Eq(self.coords[splitted[0]] - self.coords[splitted[4]], y)) # type: ignore
            # always in the form "A is between B and C"
            elif "between" == splitted[2]:
                equations[0].append(Eq(2 * self.coords[splitted[0]], self.coords[splitted[3]] + self.coords[splitted[5]])) # type: ignore
                equations[1].append(Eq(2 * self.coords[splitted[0]], self.coords[splitted[3]] + self.coords[splitted[5]])) # type: ignore
            else:
                raise ValueError(f'Invalid instruction: {line}')
        return equations


    @property
    def solutions(self):
        if self._solutions is None:
            solx = linsolve(self.eq_x, self.vars)
            soly = linsolve(self.eq_y, self.vars)
            if not solx or not soly:
                raise ValueError("No solution found")
            sol_x = next(iter(solx)) # type: ignore
            sol_y = next(iter(soly)) # type: ignore
            self._solutions = {k: (x,y) for k, x, y in zip(self.vars, sol_x, sol_y)}
        return self._solutions

    def solve(self, mark: str):
        return self.solutions[self.coords[mark]]


def exo1(data: list[str]) -> tuple[int, int]:
    return ShovelFinder(data).compute()

def exo2(data: list[str]) -> tuple[int, int]:
    return ShovelSolver(data).solve('X')

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': (10185, 13797),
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