from collections import deque
from enum import StrEnum
from typing import Literal, NamedTuple, Self


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
...#..
......
F...F.
L..7..
......
...#..

F-7
|#|
L-J

..........
.|.F..|...
..|....-..
...L.F-..J
L...#...-.
.....-...|
..7#L..|..
|.........
..||..-.-.
..........
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2026_9.txt"

class Wire(StrEnum):
    TRY = '.'
    HOLE = '#'
    UD = '|'
    LR = '-'
    DR = 'F'
    DL = '7'
    UR = 'L'
    UL = 'J'

    @staticmethod
    def cost(char: str) -> int:
        _COSTS = {
            Wire.UD.value: 2,
            Wire.LR.value: 3,
            Wire.DR.value: 5,
            Wire.DL.value: 7,
            Wire.UR.value: 11,
            Wire.UL.value: 13
        }
        return _COSTS.get(char, 0)


    @staticmethod
    def connectable() -> list[str]:
        return [w for w in Wire if w != Wire.HOLE and w != Wire.TRY]

    @staticmethod
    def connects_left(char: str) -> bool:
        return char in (Wire.LR.value, Wire.DL.value, Wire.UL.value)

    @staticmethod
    def connects_right(char: str) -> bool:
        return char in (Wire.LR.value, Wire.DR.value, Wire.UR.value)

    @staticmethod
    def connects_up(char: str) -> bool:
        return char in (Wire.UD.value, Wire.UL.value, Wire.UR.value)

    @staticmethod
    def connects_down(char: str) -> bool:
        return char in (Wire.UD.value, Wire.DL.value, Wire.DR.value)

    @staticmethod
    def blocks_left(char: str) -> bool:
        return char in (Wire.HOLE.value, Wire.UD.value, Wire.UR.value, Wire.DR.value)

    @staticmethod
    def blocks_right(char: str) -> bool:
        return char in (Wire.HOLE.value, Wire.UD.value, Wire.UL.value, Wire.DL.value)

    @staticmethod
    def blocks_up(char: str) -> bool:
        return char in (Wire.HOLE.value, Wire.LR.value, Wire.DL.value, Wire.DR.value)

    @staticmethod
    def blocks_down(char: str) -> bool:
        return char in (Wire.HOLE.value, Wire.LR.value, Wire.UL.value, Wire.UR.value)


class Position(NamedTuple):
    y: int
    x: int

class WireFrame:
    LINE_FACTOR = 1000
    COL_FACTOR = 1

    def __init__(self, data: list[str]) -> None:
        self.height = len(data)
        self.width = len(data[0]) if data else 0
        self.frame = data

    def char_at(self, pos: Position) -> str:
        y, x = pos
        if 0 <= y < self.height and 0 <= x < self.width:
            return self.frame[y][x]
        return Wire.HOLE

    def neighbours(self, pos: Position) -> dict[str, str]:
        y, x = pos
        return {
            'up': self.char_at(Position(y - 1, x)),
            'down': self.char_at(Position(y + 1, x)),
            'right': self.char_at(Position(y, x + 1)),
            'left': self.char_at(Position(y, x - 1))
        }

    def neighbouring(
        self, pos: Position, start: Position, exclude: set[Position]
    ) -> tuple[bool,list[Position],list[Position]]:
        y, x = pos
        cp = self.char_at(pos)
        wired = []
        empty = []
        connects_start = False
        neighbours = self.neighbours(pos)
        if neighbours['up'] != Wire.HOLE:
            np = Position(y - 1, x)
            if neighbours['up'] == Wire.TRY:
                if Wire.connects_up(cp):
                    empty.append(np)
            elif Wire.connects_up(cp) and Wire.connects_down(neighbours['up']):
                if np == start:
                    connects_start = True
                elif np not in exclude:
                    wired.append(np)
        if neighbours['down'] != Wire.HOLE:
            np = Position(y + 1, x)
            if neighbours['down'] == Wire.TRY:
                if Wire.connects_down(cp):
                    empty.append(np)
            elif Wire.connects_down(cp) and Wire.connects_up(neighbours['down']):
                if np == start:
                    connects_start = True
                elif np not in exclude:
                    wired.append(np)
        if neighbours['left'] != Wire.HOLE:
            np = Position(y, x - 1)
            if neighbours['left'] == Wire.TRY:
                if Wire.connects_left(cp):
                    empty.append(np)
            elif Wire.connects_left(cp) and Wire.connects_right(neighbours['left']):
                if np == start:
                    connects_start = True
                elif np not in exclude:
                    wired.append(np)
        if neighbours['right'] != Wire.HOLE:
            np = Position(y, x + 1)
            if neighbours['right'] == Wire.TRY:
                if Wire.connects_right(cp):
                    empty.append(np)
            elif Wire.connects_right(cp) and Wire.connects_left(neighbours['right']):
                if np == start:
                    connects_start = True
                elif np not in exclude:
                    wired.append(np)
        return (connects_start, wired, empty)

    def fill_holes(self) -> Self:
        filled = []
        for y in range(self.height):
            filled.append('')
            for x in range(self.width):
                if (current := self.char_at(Position(y, x))) == Wire.TRY:
                    neighbours = self.neighbours(Position(y, x))
                    empty = sum(1 for c in neighbours.values() if c == Wire.TRY)
                    if empty <= 2:
                        # exclusions
                        if Wire.blocks_down(neighbours['up']):
                            if Wire.blocks_left(neighbours['right']):
                                filled[y] += Wire.DL
                                continue
                            if Wire.blocks_up(neighbours['down']):
                                filled[y] += Wire.LR
                                continue
                            if Wire.blocks_right(neighbours['left']):
                                filled[y] += Wire.DR
                                continue
                        # done with neighbours['up']
                        if Wire.blocks_left(neighbours['right']):
                            if Wire.blocks_up(neighbours['down']):
                                filled[y] += Wire.UL
                                continue
                            if Wire.blocks_right(neighbours['left']):
                                filled[y] += Wire.UD
                                continue
                        # only remaining case to check
                        if Wire.blocks_up(neighbours['down'])\
                        and Wire.blocks_right(neighbours['left']):
                            filled[y] += Wire.UR
                            continue
                    # inclusions
                    if Wire.connects_down(neighbours['up']):
                        if Wire.connects_left(neighbours['right']):
                            filled[y] += Wire.UR
                            continue
                        if Wire.connects_up(neighbours['down']):
                            filled[y] += Wire.UD
                            continue
                        if Wire.connects_right(neighbours['left']):
                            filled[y] += Wire.UL
                            continue
                    # done with neighbours['up']
                    if Wire.connects_left(neighbours['right']):
                        if Wire.connects_up(neighbours['down']):
                            filled[y] += Wire.DR
                            continue
                        if Wire.connects_right(neighbours['left']):
                            filled[y] += Wire.LR
                            continue
                    # only remaining case to check
                    if Wire.connects_up(neighbours['down'])\
                    and Wire.connects_right(neighbours['left']):
                        filled[y] += Wire.DL
                        continue
                filled[y] += current
        return self.__class__(filled)

    def replace(self, pos: Position, char: str) -> Self:
        y, x = pos
        new_frame = [row[:] for row in self.frame]
        new_frame[y] = new_frame[y][:x] + char + new_frame[y][x + 1:]
        return self.__class__(new_frame)

    def cost(self) -> int:
        cost = 0
        for y in range(self.height):
            for x in range(self.width):
                cm = (1 + y) * self.COL_FACTOR + x * self.LINE_FACTOR
                cost += cm * Wire.cost(self.frame[y][x])
        return cost

    def circuit_length(self) -> int:
        return sum(1 for row in self.frame for cell in row if cell != Wire.HOLE)

    def first_wire(self) -> Position:
        for y in range(self.height):
            for x in range(self.width):
                if self.frame[y][x] not in [Wire.HOLE, Wire.TRY]:
                    return Position(y, x)
        raise ValueError('No wire found')

    def _first_segment(self) -> tuple[Position,Position,set[Position]]:
        before = after = self.first_wire()
        visited = set()
        segment = deque([before])
        while len(segment):
            pos = segment.popleft()
            if pos in visited:
                break
            visited.add(pos)
            _, wired, _ = self.neighbouring(pos, after, visited)
            if len(wired) > 0:
                before = wired.pop()
                segment.append(before)
        segment = deque([after])
        while len(segment):
            pos = segment.popleft()
            if pos in visited:
                break
            visited.add(pos)
            _, wired, _ = self.neighbouring(pos, before, visited)
            if len(wired) > 0:
                after = wired.pop()
                segment.append(after)        
        return before, after, visited

    def possibilities(self, epos: Position) -> list[str]:
        posse = []
        neighbours = self.neighbours(epos)
        for candidate in Wire.connectable():
            if Wire.connects_up(candidate) and Wire.blocks_down(neighbours['up']):
                continue
            if Wire.connects_down(candidate) and Wire.blocks_up(neighbours['down']):
                continue
            if Wire.connects_left(candidate) and Wire.blocks_right(neighbours['left']):
                continue
            if Wire.connects_right(candidate) and Wire.blocks_left(neighbours['right']):
                continue
            if Wire.blocks_up(candidate) and Wire.connects_down(neighbours['up']):
                continue
            if Wire.blocks_down(candidate) and Wire.connects_up(neighbours['down']):
                continue
            if Wire.blocks_left(candidate) and Wire.connects_right(neighbours['left']):
                continue
            if Wire.blocks_right(candidate) and Wire.connects_left(neighbours['right']):
                continue
            posse.append(candidate)
        return posse

class PCB:
    def __init__(self, data: list[str]) -> None:
        self.data = data

    def _fill_naive(self) -> WireFrame:
        current = WireFrame(self.data)
        while (filled := current.fill_holes()).frame != current.frame:
            current = filled
        return current

    def ms_cost_naive(self) -> int:
        return self._fill_naive().cost()

    def _fill_more(self):
        current_frame = self._fill_naive()
        target_length = current_frame.circuit_length()
        start_pos, current_pos, visited = current_frame._first_segment()
        candidates = []
        options = deque([(current_frame, current_pos, visited)])
        while len(options):
            cf, pos, visited = options.popleft()
            connects_start, wired, empty = cf.neighbouring(pos, start_pos, visited)
            if connects_start:
                if len(visited) == target_length:
                    candidates.append(cf)
            elif len(wired) > 0:
                # No matter the direction we take if first pos already has 2 connections
                # And later pos should have at most 1 wired not in visited
                wpos = wired.pop()
                visited.add(wpos)
                options.append((cf, wpos, visited))
            else:
                for epos in empty:
                    ev = visited | set([epos])
                    for possible in cf.possibilities(epos):
                        options.append((cf.replace(epos, possible), epos, ev))
        return candidates

    def ms_cost_more(self) -> int:
        return min(c.cost() for c in self._fill_more())


def parse_input(data: list[str]) -> list[list[str]]:
    tables = []
    rows = []
    for line in data:
        if line.strip():
            rows.append(line)
        elif rows:
            tables.append(rows)
            rows = []
    if rows:
        tables.append(rows)
    return tables

def exo1(data: list[str]) -> list[int]:
    return [PCB(mb).ms_cost_naive() for mb in parse_input(data)]

def exo2(data: list[str]) -> list[int]:
    return [PCB(mb).ms_cost_more() for mb in parse_input(data)]

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': [290521, 50104, 1853455],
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
            'expected': [662985, 50104, 2663193],
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)