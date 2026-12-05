from operator import le
from typing import Any


READ_MODE = "all"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
[9] [*9] [/2] [1->9] [oct] [bksp]
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = """
[*6] [4] [oct] [7] [bksp] [*9] [1->9] [/2] [0->9]
"""

class FancyOperation: # noop
    @staticmethod
    def as_int(operand: int|str) -> int:
        try:
            return int(operand)
        except TypeError:
            raise AssertionError(f"Invalid number: {operand}")

    @classmethod
    def as_digit(cls, operand: int|str) -> int:
        i = cls.as_int(operand)
        assert 0 <= i <= 9, f"Invalid digit: {operand}"
        return i

    def __init__(self, operands: list[int]|None = None) -> None:
        self.operands = operands or []

    def operate(self, value: int|str) -> int:
        return self.as_int(value)

class FancyOperationAppend(FancyOperation):
    def __init__(self, operand: int|str) -> None:
        super().__init__([self.as_digit(operand)])

    def operate(self, value: int|str) -> int:
        sv = str(value)
        return self.as_int(f"{'' if sv == '0' else sv}{self.operands[0]}")

class FancyOperationMul(FancyOperation):
    def __init__(self, operand: int|str) -> None:
        super().__init__([self.as_int(operand)])

    def operate(self, value: int|str) -> int:
        return self.as_int(value) * self.operands[0]

class FancyOperationDiv(FancyOperation):
    def __init__(self, operand: int|str) -> None:
        super().__init__([self.as_int(operand)])
        assert self.operands[0] != 0, "Invalid operand: 0"

    def operate(self, value: int|str) -> int:
        return self.as_int(value) // self.operands[0]

class FancyOperationTrans(FancyOperation):
    def __init__(
            self,
            operand1: int|str,
            operand2: int|str
    ) -> None:
        super().__init__([self.as_digit(operand1), self.as_digit(operand2)])

    def operate(self, value: int|str) -> int:
        sv = str(value)
        return self.as_int(sv.replace(str(self.operands[0]), str(self.operands[1])))

class FancyOperationOct(FancyOperation):
    def operate(self, value: int|str) -> int:
        return self.as_int(f"{self.as_int(value):o}")

class FancyOperationBS(FancyOperation):
    def operate(self, value: int|str) -> int:
        sv = str(value)
        if len(sv) == 1:
            return 0
        return self.as_int(sv[:-1])

class FancyOperationFactory:
    @staticmethod
    def create_operation(op: str) -> FancyOperation:
        assert op[0] == '[' and op[-1] == ']', "Invalid operation format: " + op
        op = op[1:-1]
        if len(op) == 0:
            return FancyOperation()
        if op == 'oct':
            return FancyOperationOct()
        if op == 'bksp':
            return FancyOperationBS()
        if (sign := op[0]) == '*':
            try:
                return FancyOperationMul(op[1:])
            except AssertionError as e:
                raise AssertionError("Invalid operation format: " + op) from e
        if sign == '/':
            try:
                return FancyOperationDiv(op[1:])
            except AssertionError as e:
                raise AssertionError("Invalid operation format: " + op) from e
        if len(ops := op.split('->')) == 2:
            try:
                return FancyOperationTrans(ops[0], ops[1])
            except AssertionError as e:
                raise AssertionError("Invalid operation format: " + op) from e
        try:
            return FancyOperationAppend(op)
        except AssertionError as e:
            raise AssertionError("Invalid operation format: " + op) from e

class FancyOperator:
    def __init__(self, ops: str, noop: bool = True) -> None:
        self.operators = [
            FancyOperationFactory.create_operation(op) for op in (ops + ' []' if noop else ops).split()
        ]

    def _compute_round(self, options: set[int]) -> set[int]:
        new_options = set()
        for option in options:
            for op in self.operators:
                new_options.add(op.operate(option))
        return new_options

    def compute(self, rounds: int = 1) -> int:
        options = set([0])
        for _ in range(rounds):
            options.update(self._compute_round(options))
        return sum(options)

    def _filter_round(self, options: set[int], limit: int, all_opts: set[int]) -> set[int]:
        return {option for option in self._compute_round(options) if 0 < option <= limit and option not in all_opts}

    def compute_all(self, limit: int) -> int:
        current = options = self._filter_round(set([0]), limit, set())
        while new_opts := self._filter_round(current, limit, options):
            options.update(new_opts)
            current = new_opts
        return sum(options)

def exo1(data: str) -> int:
    return FancyOperator(data).compute(3)

def exo2(data: str) -> int:
    return FancyOperator(data, noop=False).compute_all(9999)

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 4268,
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
            'expected': 35332647,
        },
        'real_data': {
            'type': 'raw',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)