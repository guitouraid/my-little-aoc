from collections.abc import Generator
from enum import Enum
from functools import cache, reduce
from itertools import product
import re
from typing import FrozenSet, NamedTuple, Self, Set, final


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

class BaseShape:
    _cache: dict[str,Self] = {}

    def __init__(self, lines: list[str], size: Size) -> None:
        """ Rather not use: see `from_lines below` """
        self.shape = lines
        self.size = size

    @classmethod
    def from_lines(cls, lines: list[str]) -> Self:
        if shape := cls._cache.get(lk := cls.to_string(lines)):
            return shape
        size = Size((len(lines[0]), len(lines)))
        if size.width == 0 or size.height == 0 or size.height != len(lines):
            raise ValueError(f'Invalid shape or size: {lines} / {size}')
        for line in lines:
            if len(line) != size.width:
                raise ValueError(f'Invalid shape or size: {lines} / {size}')
        shape = cls(lines, size)
        cls._cache[lk] = shape
        return shape

    # useless for the exercise, but conforms to general case
    def resize(self) -> Self:
        mmh, mmv = self._h_minmax(), self._v_minmax()
        if mmh.min == mmv.min == 0\
        and mmh.max == self.size.width - 1\
        and mmv.max == self.size.height - 1:
            return self
        return self.from_lines([
            line[mmv.min:mmv.max + 1]
            for line in
            self.shape[mmv.min:mmv.max + 1]
        ])

    def hflip(self: Self) -> Self:
        return self.from_lines([l[::-1] for l in self.shape])

    def vflip(self) -> Self:
        return self.from_lines(self.shape[::-1])

    def rotate(self) -> Self:
        return self.from_lines(lines = [(
            ''.join(self.shape[j][i]
            for j in range(self.size.height))
            ) for i in range(self.size.width)
        ])

    # utility
    def _h_minmax(self) -> MinMax:
        h_min = self.shape[0].find('#')
        h_max = self.shape[0].rfind('#')
        for line in self.shape:
            if (h_min, h_max) == (0, self.size.width - 1):
                break
            if min_h := line.find('#') < h_min:
                h_min = min_h
            if max_h := line.rfind('#') > h_max:
                h_max = max_h
        return MinMax((h_min, h_max))

    def _v_minmax(self) -> MinMax:
        l = [
            i for i, line in enumerate(self.shape)
            if line[0] == '#'
        ]
        v_min = min(l)
        v_max = max(l)
        for r in range(1, self.size.width):
            if (v_min, v_max) == (0, self.size.height - 1):
                break
            l = [
                i for i, line in enumerate(self.shape)
                if line[r] == '#'
            ]
            if min_v := min(l) < v_min:
                v_min = min_v
            if max_v := max(l) > v_max:
                v_max = max_v
        return MinMax((v_min, v_max))

    def __int__(self) -> int:
        return sum(
            i + 1 + self.size.width * j
            for i in range(self.size.width)
            for j in range(self.size.height)
            if self.shape[j][i] == '#'
        )

    @classmethod
    def to_string(cls, lines: list[str]) -> str:
        return "\n".join(lines)

    def as_string(self) -> str:
        return self.to_string(self.shape)

    def options(self, area: Size) -> Generator[int]:
        base = int(self)
        for j in range(area.height - self.size.height):
            for i in range(area.width - self.size.width):
                yield base + i + 1 + area.width * j

class Shaper:
    def __init__(
            self,
            bare: BaseShape,
            real: BaseShape,
        ) -> None:
        self.bare = bare
        self.real = real
        self.options = self._compute_options()

    @classmethod
    def from_lines(cls, lines: list[str]) -> Self:
        bare = BaseShape.from_lines(lines)
        return cls(bare, bare.resize())

    def _compute_options(self) -> Set[BaseShape]:
        options: Set[BaseShape] = set()
        current = self.real
        for _ in range(4):
            options.add(current)
            options.add(current.hflip())
            options.add(current.vflip())
            current = current.rotate()
        return options

    def int_options(self, area: Size) -> Generator[int]:
        for option in self.options:
            yield from option.options(area)

    def filled(self) -> int:
        return sum(s.count('#') for s in self.real.shape)

class Constraint(NamedTuple):
    area: Size
    shapes: list[Shaper]

    def complies(self) -> bool:
        # happens quite often
        max_size = (max(max(s.real.size.width, s.real.size.height) for s in self.shapes))
        if self.area.width // max_size * self.area.height // max_size >= len(self.shapes):
            print("Obviously ok")
            return True
        # probably right for real data if line below uncommented
        # return False
        # never happens with my data
        area_size = self.area.width * self.area.height
        if sum(s.filled() for s in self.shapes) > area_size:
            print("Obviously wrong")
            return False
        print("Compute...")
        # quite long to process, but finally not as much as I thought
        return all(
            reduce(lambda a, b: a & b, ints) == 0
            for ints in product(
                *(s.int_options(self.area)
                for s in self.shapes)
            )
        )

class LinesParser:
    class State(Enum):
        EXPECTING = 0
        SHAPE = 1
        AREA = 2

    RE_SHAPE = re.compile(r'(\d+):')
    RE_IN_SHAPE = re.compile(r'([\.#]+)')
    RE_AREA = re.compile(r'(\d+)x(\d+): ([\d\s]+)')

    @classmethod
    def _check_shape(cls, shape: list[str]|None) -> Shaper:
        if not shape:
            raise ValueError(f'Invalid shape: {shape}')
        return Shaper.from_lines(shape)

    @classmethod
    def _check_area(cls, shapes: list[Shaper], ws: str, hs: str, sls: str) -> Constraint:
        size: Size = Size((int(ws), int(hs)))
        os: list[Shaper] = []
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
        shapes: list[Shaper] = []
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
    return sum(c.complies() for c in constraints)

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