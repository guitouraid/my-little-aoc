from collections.abc import Generator
from enum import Enum
from functools import cache
import re
from typing import NamedTuple, Self, Set, final


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
0:
###
##.
##.

1:
###
##.
.##

2:
.##
###
##.

3:
##.
###
##.

4:
###
#..
###

5:
###
.#.
###

4x4: 0 0 0 0 2 0
12x5: 1 0 1 0 2 2
12x5: 1 0 1 0 3 2
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2025_12.txt"


class MinMax:
    def __init__(self, ip: tuple[int,int]) -> None:
        if ip[0] > ip[1]:
            raise ValueError(f'Invalid pair: {ip}')
        self.min: int = ip[0]
        self.max: int = ip[1]


class Size:
    def __init__(self, ip: tuple[int,int]) -> None:
        if ip[0] == 0 or ip[1] == 0:
            raise ValueError(f'Invalid pair: {ip}')
        self.width = ip[0]
        self.height = ip[1]

    def flip(self) -> Self:
        return self.__class__((self.height, self.width))

class Shape:
    _cache: dict[str,Self] = {}

    def __init__(
            self, lines: list[str],
            rough_size: Size,
            hmm: MinMax, vmm: MinMax,
            size: Size,
            options: Set[Self]|None = None
        ) -> None:
        """Rather use `from_lines` below"""
        self.shape = lines
        self.rough_size = rough_size
        self.hmm = hmm
        self.vmm = vmm
        self.size = size
        self._options = options

    @classmethod
    def from_lines(cls, lines: list[str]) -> Self:
        if shape := cls._cache.get(lk := cls.to_string(lines)):
            return shape
        rough_size = Size((len(lines[0]), len(lines)))
        hmm = cls._h_minmax(lines, rough_size.width - 1)
        vmm = cls._v_minmax(lines, rough_size.width, rough_size.height - 1)
        size = cls._size_me(lines, rough_size, hmm, vmm)
        shape = cls(lines, rough_size, hmm, vmm, size)
        cls._cache[lk] = shape
        return shape

    @property
    def options(self) -> Set[Self]:
        if self._options is None:
            self._options = self._compute_options()
        return self._options

    @property
    def h_offset(self) -> int:
        return self.hmm.min

    @property
    def v_offset(self) -> int:
        return self.vmm.min

    @property
    def h_len(self) -> int:
        return self.size.width

    @property
    def v_len(self) -> int:
        return self.size.height

    # utility
    @classmethod
    def _h_minmax(cls, lines: list[str], limit: int) -> MinMax:
        h_min = lines[0].find('#')
        h_max = lines[0].rfind('#')
        for line in lines:
            if (h_min, h_max) == (0, limit):
                break
            if min_h := line.find('#') < h_min:
                h_min = min_h
            if max_h := line.rfind('#') > h_max:
                h_max = max_h
        return MinMax((h_min, h_max))

    @classmethod
    def _v_minmax(cls, lines: list[str], hlen: int, limit: int) -> MinMax:
        l = [
            i for i, line in enumerate(lines)
            if line[0] == '#'
        ]
        v_min = min(l)
        v_max = max(l)
        for r in range(1, hlen):
            if (v_min, v_max) == (0, limit):
                break
            l = [
                i for i, line in enumerate(lines)
                if line[r] == '#'
            ]
            if min_v := min(l) < v_min:
                v_min = min_v
            if max_v := max(l) > v_max:
                v_max = max_v
        return MinMax((v_min, v_max))

    @classmethod
    def _size_me(cls, lines: list[str], rough_size: Size, hmm: MinMax, vmm: MinMax) -> Size:
        if rough_size.width == 0 or rough_size.height == 0:
            raise ValueError(f'Invalid shape: {lines}')
        for line in lines[1:]:
            if len(line) != rough_size.width:
                raise ValueError(f'Invalid shape: {lines}')
        return Size((hmm.max + 1 - hmm.min, vmm.max + 1 - vmm.min))

    def _hflip(self: Self) -> Self:
        nl = [l[::-1] for l in self.shape]
        hmm = MinMax((
            self.rough_size.width - self.hmm.max,
            self.rough_size.width - self.hmm.min
        ))
        ns = Size((hmm.max + 1 - hmm.min, self.size.height))
        return self.__class__(nl, self.rough_size, hmm, self.vmm, ns)

    def _vflip(self) -> Self:
        nl = self.shape[::-1]
        vmm = MinMax((
            self.rough_size.height - self.vmm.max,
            self.rough_size.height - self.vmm.min
        ))
        ns = Size((self.size.width, vmm.max + 1 - vmm.min))
        return self.__class__(nl, self.rough_size, self.hmm, vmm, ns)

    def _rotate(self) -> Self:
        lines = []
        for i in range(self.size.width):
            line = ''
            for j in range(self.size.height):
                line += self.shape[j][i]
            lines.append(line)
        return self.__class__(lines, self.rough_size.flip(), self.vmm, self.hmm, self.size.flip())

    def _compute_options(self) -> Set[Self]:
        options: Set[Self] = set()
        current = self
        for _ in range(4):
            options.add(current)
            hflip = current._hflip()
            options.add(hflip)
            vflip = current._vflip()
            options.add(vflip)
            current = current._rotate()
        for opt in options:
            opt._options = options
            self._cache[opt.as_string()] = opt
        return options

    def __int__(self) -> int:
        return sum(
            i + self.size.width * j
            for i in range(self.size.width)
            for j in range(self.size.height)
        )

    @classmethod
    def to_string(cls, lines: list[str]) -> str:
        return "\n".join(lines)

    def as_string(self) -> str:
        return self.to_string(self.shape)


class Constraint(NamedTuple):
    area: Size
    shapes: list[Shape]

    @cache
    def _area_as_ints(self, shape: Shape) -> Generator[int]:
        for h in range(self.area.width):
            for v in range(self.area.height):
                yield v * self.area.width + h

    def complies(self):
        pass

class LinesParser:
    class State(Enum):
        EXPECTING = 0
        SHAPE = 1
        AREA = 2

    RE_SHAPE = re.compile(r'(\d+):')
    RE_IN_SHAPE = re.compile(r'([\.#]+)')
    RE_AREA = re.compile(r'(\d+)x(\d+): ([\d\s]+)')

    @classmethod
    def _check_shape(cls, shape: list[str]|None) -> Shape:
        if not shape:
            raise ValueError(f'Invalid shape: {shape}')
        return Shape.from_lines(shape)

    @classmethod
    def _check_area(cls, shapes: list[Shape], ws: str, hs: str, sls: str) -> Constraint:
        size: Size = Size((int(ws), int(hs)))
        os: list[Shape] = []
        splitted = sls.split()
        if len(splitted) != len(shapes):
            raise ValueError(f'')
        for i, si in enumerate(sls.split()):
            for _ in range(int(si)):
                os.append(shapes[i])
        return Constraint(size, os)

    @classmethod
    def parse(cls, lines: list[str]) -> list[Constraint]:
        state: LinesParser.State = cls.State.EXPECTING
        shapes: list[Shape] = []
        shape: list[str]|None = None
        exs: int = 0
        areas: list[Constraint] = []
        for line in lines:
            match state:
                case cls.State.EXPECTING:
                    if m := cls.RE_SHAPE.match(line):
                        if not (sidx := int(m.group(1))) == exs:
                            raise ValueError(f'[state: {state.name}] Unxepected line: {line}')
                        shape = []
                        state = cls.State.SHAPE
                    elif m := cls.RE_AREA.match(line):
                        areas.append(cls._check_area(shapes, *m.groups()))
                        state = cls.State.AREA
                    else:
                        raise ValueError(f'[state: {state.name}] Unxepected line: {line}')
                case cls.State.SHAPE:
                    if m := cls.RE_IN_SHAPE.match(line):
                        shape.append(line)
                    elif line == '':
                        shapes.append(cls._check_shape(shape))
                        exs += 1
                        state = cls.State.EXPECTING
                    else:
                        raise ValueError(f'[state: {state.name}] Unxepected line: {line}')
                case cls.State.AREA:
                    if not (m := cls.RE_AREA.match(line)):
                        raise ValueError(f'[state: {state.name}] Unxepected line: {line}')
                    areas.append(cls._check_area(shapes, *m.groups()))
                case _:
                    raise ValueError(f'[line: {line}] Unxepected state: {state}')
        return areas

def exo1(data: list[str]) -> int:
    constraints = LinesParser().parse(data)
    return 0

def exo2(data: list[str]) -> int:
    return 0

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 0,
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