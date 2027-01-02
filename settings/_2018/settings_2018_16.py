from collections import deque
from typing import NamedTuple


READ_MODE = "all"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
Before: [3, 2, 1, 1]
9 2 1 2
After:  [3, 2, 2, 1]



# to be continued
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_16.txt"

class Instruct(NamedTuple):
    opcode: int
    a: int
    b: int
    c: int

    @classmethod
    def from_string(cls, s: str):
        opcode, a, b, c = map(int, s.split())
        return cls(opcode, a, b, c)

class RegVal(dict[int, int]):
    @classmethod
    def from_string(cls, s: str):
        return cls(enumerate(map(int, s.split(', '))))

class TestInstr(NamedTuple):
    before: RegVal
    after: RegVal
    ins: Instruct

    @classmethod
    def from_string(cls, input_str: str):
        lines = input_str.strip().split('\n')
        before = RegVal.from_string(lines[0].split('[')[1][:-1])
        after = RegVal.from_string(lines[2].split('[')[1][:-1])
        ins = Instruct.from_string(lines[1])
        return cls(before, after, ins)

class ASM:
    OPS = [
        '_addr', '_addi',
        '_mulr', '_muli',
        '_banr', '_bani',
        '_borr', '_bori',
        '_setr', '_seti',
        '_gtir', '_gtri', '_gtrr',
        '_eqir', '_eqri', '_eqrr'
    ]

    def __init__(self):
        self._reg = self._reg_zero()

    def _reg_zero(self) -> RegVal:
        return RegVal({i: 0 for i in range(4)})

    def set_regs(self, regs: RegVal):
            self._reg = regs

    def get_regs(self) -> RegVal:
        return RegVal(v for v in self._reg.values()) # type: ignore

    def _addr(self, a: int, b: int):
        return self._reg[a] + self._reg[b]

    def _addi(self, a: int, b: int):
        return self._reg[a] + b

    def _mulr(self, a: int, b: int):
        return self._reg[a] * self._reg[b]

    def _muli(self, a: int, b: int):
        return self._reg[a] * b

    def _banr(self, a: int, b: int):
        return self._reg[a] & self._reg[b]

    def _bani(self, a: int, b: int):
        return self._reg[a] & b

    def _borr(self, a: int, b: int):
        return self._reg[a] | self._reg[b]

    def _bori(self, a: int, b: int):
        return self._reg[a] | b

    def _setr(self, a: int, b: int):
        return self._reg[a]

    def _seti(self, a: int, b: int):
        return a

    def _gtir(self, a: int, b: int):
        return int(a > self._reg[b])

    def _gtri(self, a: int, b: int):
        return int(self._reg[a] > b)

    def _gtrr(self, a: int, b: int):
        return int(self._reg[a] > self._reg[b])

    def _eqir(self, a: int, b: int):
        return int(a == self._reg[b])

    def _eqri(self, a: int, b: int):
        return int(self._reg[a] == b)

    def _eqrr(self, a: int, b: int):
        return int(self._reg[a] == self._reg[b])

    def matching_ops(self, ti: TestInstr) -> list[str]:
        matching = []
        self.set_regs(ti.before)
        for op in self.OPS:
            method = getattr(self, op)
            result = method(ti.ins.a, ti.ins.b)
            if result == ti.after[ti.ins.c]:
                matching.append(op)
        return matching


class ASMRunner(ASM):
    def __init__(self, test_instrs: list[TestInstr]):
        super().__init__()
        self.mapping = self._map_instructions(test_instrs)
        self._reg = self._reg_zero()

    def _map_instructions(
            self, test_instrs: list[TestInstr]
    ) -> dict[int,str]:
        d = {}
        for ti in test_instrs:
            d[ti.ins.opcode] = d.get(ti.ins.opcode, set(self.OPS)).intersection(set(self.matching_ops(ti)))
        resolved = {opcode: next(iter(poss)) for opcode, poss in d.items() if len(poss) == 1}
        remaining = deque((opcode, poss) for opcode, poss in d.items() if len(poss) > 1)
        while remaining:
            opcode, poss = remaining.popleft()
            if opcode in resolved:
                continue
            for p in poss:
                if p in resolved.values():
                    poss = poss - {p}
            if len(poss) == 1:
                resolved[opcode] = next(iter(poss))
            else:
                remaining.append((opcode, poss))
        return resolved

    def exec_instr(self, instr: Instruct):
        method = getattr(self, self.mapping[instr.opcode])
        self._reg[instr.c] = method(instr.a, instr.b)


def parse_part_1(data: str) -> list[TestInstr]:
    return [TestInstr.from_string(line) for line in data.strip().split('\n\n') if line]

def exo1(data: str) -> int:
    asm = ASM()
    part_1, _ = data.strip().split("\n\n\n\n")
    test_instrs = parse_part_1(part_1)
    return len([ti for ti in test_instrs if len(asm.matching_ops(ti)) >= 3])

def exo2(data: str) -> int:
    part_1, part_2 = data.strip().split("\n\n\n\n")
    asm = ASMRunner(parse_part_1(part_1))
    instrs = [Instruct.from_string(line) for line in part_2.strip().split('\n') if line]
    for instr in instrs:
        asm.exec_instr(instr)
    return asm._reg[0]


settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 1,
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