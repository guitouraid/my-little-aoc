import re
from collections.abc import Callable


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
acc = acc + 48 if acc < 460
acc = 1538 - acc
acc = 2109 - acc if acc > 1055
acc = acc + 513
acc = acc + -8 if acc > 1554
acc = 3937 - acc
acc = 4773 - acc if acc > 2385
acc = acc + 1 if acc > 2380
acc = 4765 - acc if acc < 2382
acc = acc + -1 if acc < 2384
acc = 4769 - acc if acc < 2385
acc = acc + -359
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2026_11.txt"

class Computer:
    def __init__(self, data: list[str]) -> None:
        self.instructions = [self._to_instruction(line) for line in data]

    def _to_instruction(self, line: str):
        if 'if' in line:
            line += ' else acc'
        return lambda acc: eval(line.split(' = ')[1])

    def compute(self, initial_acc: int = 0) -> int:
        acc = initial_acc
        for instruction in self.instructions:
            acc = instruction(acc)
        return acc

class ReversedComputer:
    def __init__(self, data: list[str]) -> None:
        self.instructions = [self._to_instruction(line) for line in data[::-1]]

    def _to_instruction(
        self, line: str
    ) -> Callable[[list[tuple[int, int]]], list[tuple[int, int]]]:
        instruction, _, condition = line.partition(" if ")
        add_match = re.fullmatch(r"acc = acc \+ (-?\d+)", instruction)
        subtract_match = re.fullmatch(r"acc = (-?\d+) - acc", instruction)
        condition_match = (
            re.fullmatch(r"acc ([<>]) (-?\d+)", condition) if condition else None
        )
        if add_match:
            operation = "add"
            operand = int(add_match.group(1))
        elif subtract_match:
            operation = "subtract"
            operand = int(subtract_match.group(1))
        else:
            raise ValueError(f"Invalid instruction: {line}")

        if condition and condition_match is None:
            raise ValueError(f"Invalid condition in instruction: {line}")
        condition_operator = condition_match.group(1) if condition_match else None
        condition_limit = int(condition_match.group(2)) if condition_match else 0

        def reverse(
            intervals: list[tuple[int, int]]
        ) -> list[tuple[int, int]]:
            predecessors = []
            for start, end in intervals:
                if operation == "add":
                    transformed = (start - operand, end - operand)
                else:
                    transformed = (operand - end, operand - start)

                if condition_operator is None:
                    predecessors.append(transformed)
                    continue

                if condition_operator == "<":
                    transformed = (transformed[0], min(transformed[1], condition_limit - 1))
                    identity = (max(start, condition_limit), end)
                else:
                    transformed = (max(transformed[0], condition_limit + 1), transformed[1])
                    identity = (start, min(end, condition_limit))

                if transformed[0] <= transformed[1]:
                    predecessors.append(transformed)
                if identity[0] <= identity[1]:
                    predecessors.append(identity)

            merged = []
            for start, end in sorted(predecessors):
                if merged and start <= merged[-1][1] + 1:
                    merged[-1] = (merged[-1][0], max(merged[-1][1], end))
                else:
                    merged.append((start, end))
            return merged

        return reverse

    def compute(self, initial_acc: int = 0) -> int:
        acc = [(initial_acc, initial_acc)]
        for instruction in self.instructions:
            acc = instruction(acc)
        return sum(end - start + 1 for start, end in acc)

def exo1(data: list[str]) -> int:
    computer = Computer(data)
    return computer.compute(2026)

def exo2(data: list[str]) -> int:
    return ReversedComputer(data).compute(2026)

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 3545,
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
            'expected': 40,
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)