from enum import Enum
from functools import cache
import re
from typing import NamedTuple, Set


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


class Shape(NamedTuple):
    lines: tuple[str, ...]

    @property
    def width(self) -> int:
        return len(self.lines[0])

    @property
    def height(self) -> int:
        return len(self.lines)

    @property
    def filled(self) -> int:
        return sum(line.count('#') for line in self.lines)

    def orientations(self) -> frozenset["Shape"]:
        options: Set[Shape] = set()
        current = self
        for _ in range(4):
            options.add(current)
            options.add(Shape(tuple(line[::-1] for line in current.lines)))
            options.add(Shape(tuple(reversed(current.lines))))
            current = current.rotate()
        return frozenset(options)

    def rotate(self) -> "Shape":
        return Shape(tuple(
            ''.join(self.lines[y][x] for y in range(self.height))
            for x in range(self.width)
        ))

    def placement_masks(self, area_width: int, area_height: int) -> tuple[int, ...]:
        masks: Set[int] = set()
        for option in self.orientations():
            for y in range(area_height - option.height + 1):
                for x in range(area_width - option.width + 1):
                    mask = 0
                    for dy, line in enumerate(option.lines):
                        for dx, cell in enumerate(line):
                            if cell == '#':
                                mask |= 1 << ((y + dy) * area_width + x + dx)
                    masks.add(mask)
        return tuple(masks)


@cache
def make_shape(lines: tuple[str, ...]) -> Shape:
    if not lines or not lines[0]:
        raise ValueError(f'Invalid shape: {lines}')
    width = len(lines[0])
    if any(len(line) != width for line in lines):
        raise ValueError(f'Invalid shape: {lines}')

    filled_positions = [
        (y, x)
        for y, line in enumerate(lines)
        for x, cell in enumerate(line)
        if cell == '#'
    ]
    if not filled_positions:
        raise ValueError(f'Invalid shape: {lines}')

    y_min = min(y for y, _ in filled_positions)
    y_max = max(y for y, _ in filled_positions)
    x_min = min(x for _, x in filled_positions)
    x_max = max(x for _, x in filled_positions)
    normalized = tuple(
        line[x_min:x_max + 1]
        for line in lines[y_min:y_max + 1]
    )
    return Shape(normalized)

class Constraint(NamedTuple):
    area_width: int
    area_height: int
    shapes: list[Shape]

    def complies(self) -> bool:
        if not self.shapes:
            return True

        if (self.area_width // 3) * (self.area_height // 3) >= len(self.shapes):
            return True

        if sum(s.filled for s in self.shapes) > self.area_width * self.area_height:
            return False

        counts: dict[Shape, int] = {}
        for shape in self.shapes:
            counts[shape] = counts.get(shape, 0) + 1

        types = list(counts)
        counts_list = [counts[shape] for shape in types]
        placements = [
            shape.placement_masks(self.area_width, self.area_height)
            for shape in types
        ]
        memo: dict[tuple[int, tuple[int, ...]], bool] = {}

        def search(occupied: int, remaining: tuple[int, ...]) -> bool:
            if not any(remaining):
                return True

            key = (occupied, remaining)
            if key in memo:
                return memo[key]

            chosen = -1
            chosen_masks: tuple[int, ...] = ()
            fewest = 0
            for i, count in enumerate(remaining):
                if count == 0:
                    continue
                candidates = tuple(
                    mask for mask in placements[i]
                    if occupied & mask == 0
                )
                if not candidates:
                    memo[key] = False
                    return False
                if chosen == -1 or len(candidates) < fewest:
                    chosen = i
                    chosen_masks = candidates
                    fewest = len(candidates)

            next_remaining = list(remaining)
            next_remaining[chosen] -= 1
            next_tuple = tuple(next_remaining)
            for mask in chosen_masks:
                if search(occupied | mask, next_tuple):
                    memo[key] = True
                    return True

            memo[key] = False
            return False

        return search(0, tuple(counts_list))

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
        return make_shape(tuple(shape))

    @classmethod
    def _check_area(cls, shapes: list[Shape], ws: str, hs: str, sls: str) -> Constraint:
        area_width = int(ws)
        area_height = int(hs)
        os: list[Shape] = []
        if len(sls.split()) != len(shapes):
            raise ValueError(f'')
        for i, si in enumerate(sls.split()):
            for _ in range(int(si)):
                os.append(shapes[i])
        return Constraint(area_width, area_height, os)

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
    return sum(c.complies() for c in constraints)

def exo2(data: list[str]) -> int:
    # no part 2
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