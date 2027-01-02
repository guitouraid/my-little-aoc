from collections import deque
from enum import Enum
from itertools import count, product
from typing import Iterable, NamedTuple

from numpy import iterable


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
#######
#.G...#
#...EG#
#.#.#G#
#..G#E#
#.....#
#######
"""

TD = [
"""
#######
#G..#E#
#E#E.E#
#G.##.#
#...#E#
#...E.#
#######
""",
"""
#######
#E..EG#
#.#G.E#
#E.##E#
#G..#.#
#..E#.#
#######
""",
"""
#######
#E.G#.#
#.#G..#
#G.#.G#
#G..#.#
#...E.#
#######
""",
"""
#######
#.E...#
#.#..G#
#.###.#
#E#G#G#
#...#G#
#######
""",
"""
#########
#G......#
#.E.#...#
#..##..G#
#...##..#
#...#...#
#.G...G.#
#.....G.#
#########
""",
]

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_15.txt"

DIRS = ((-1, 0),(0, -1),(0, 1),(1, 0))

class Position(NamedTuple):
    y: int
    x: int

    @property
    def neighbours(self) -> 'set[Position]':
        return {Position(self.y + d[0], self.x + d[1]) for d in DIRS}

    def filter_min_len(self, targets: set['Position'], include: set['Position'], maxi: int):
        visited = set()
        q = deque((n, 1, n) for n in sorted(self.neighbours))
        while q:
            ref, cd, cp = q.popleft()
            if cd > maxi:
                break
            if cp in targets:
                yield cp, ref
                maxi = cd
            elif cp in include and cp not in visited:
                visited.add(cp)
                for n in sorted(cp.neighbours):
                    q.append((ref, cd + 1, n))

class Warrior:
    LIFE = 200
    HIT = 3

    def __init__(self, clan: str, hit_malus: int = 0) -> None:
        self.clan = clan
        self.life = self.LIFE
        self.hit = self.HIT + hit_malus

    def dies_from_hit(self) -> bool:
        self.life -= self.hit
        return self.life <= 0


class Warriors:
    @staticmethod
    def sort_key_p(t: tuple[Position, Warrior]) -> Position:
        return t[0]

    @staticmethod
    def sort_key_lp(t: tuple[Position, Warrior]) -> tuple[int, Position]:
        return (t[1].life, t[0])

    def __init__(self) -> None:
        self.elves: set[Position] = set()
        self.goblins: set[Position] = set()
        self.all: dict[Position, Warrior] = {}
        self.direct: dict[str, set[Position]] = {
            'E': self.elves,
            'G': self.goblins
        }
        self.opponents: dict[str, set[Position]] = {
            'E': self.goblins,
            'G': self.elves
        }

    def addw(self, clan: str, pos: Position, hit_malus: int = 0) -> None:
        self.all[pos] = Warrior(clan, hit_malus)
        self.direct[clan].add(pos)

    def remove(self, w: Warrior, pos: Position) -> None:
        del self.all[pos]
        self.direct[w.clan].remove(pos)

    def move(self, fp: Position, tp: Position) -> None:
        w = self.all[fp]
        self.all[tp] = w
        del self.all[fp]
        d = self.direct[w.clan]
        d.remove(fp)
        d.add(tp)

class Cave:

    def __init__(self, data: list[str], elf_bonus: int = 0) -> None:
        self.height = len(data)
        self.width = len(data[0])
        self.max_dist = self.height * self.width
        self.warriors: Warriors = Warriors()
        self.free: set[Position] = set()
        self.elf_bonus = elf_bonus
        for y, line in enumerate(data):
            for x, char in enumerate(line):
                c = Position(y, x)
                match char:
                    case 'E':
                        self.warriors.addw(char, c)
                        self.free.add(c)
                    case 'E' | 'G':
                        self.warriors.addw(char, c, elf_bonus)
                        self.free.add(c)
                    case '.':
                        self.free.add(c)

    def take_round(self) -> tuple[bool, list[Warrior]]:
        incomplete: bool = False
        result: list[Warrior] = []
        for pos, w in sorted(
                self.warriors.all.items(),
                key=self.warriors.sort_key_p
        ):
            # might have been killed before taking turn
            if pos not in self.warriors.all:
                continue
            if not(opponents := self.warriors.opponents[w.clan]):
                return True, list(self.warriors.all.values())
            if not(close := opponents & (wn := pos.neighbours)):
                free = self.free - self.warriors.all.keys()
                victim, target = min(
                    sorted(pos.filter_min_len(opponents, free, self.max_dist)),
                    default=(None, None)
                )
                if victim and target:
                    self.warriors.move(pos, target)
                    pos = target
            if close := opponents & pos.neighbours:
                vp, vw = min(
                    [(c, self.warriors.all[c]) for c in close],
                    key=self.warriors.sort_key_lp
                )
                if vw.dies_from_hit():
                    self.warriors.remove(vw, vp)
                    if not self.warriors.opponents[vw.clan]:
                        result = list(self.warriors.all.values())
        return incomplete, result

    def print(self, round_num: int, inc: bool):
        print(f"Round {round_num} / Incomplete {inc})")
        for y in range(self.height):
            s = ""
            wl = []
            for i in range(self.width):
                p = Position(y, i)
                if p in self.warriors.all:
                    w = self.warriors.all[p]
                    s += w.clan
                    wl.append((w.clan, w.life))
                elif p in self.free:
                    s += "."
                else:
                    s += "#"
            if wl:
                s += "\t" + ", ".join(f"{clan}({life})" for clan, life in wl)
            print(s)
        print()

def do_part_1(cave: Cave, debug: bool = False) -> int:
    if debug:
        cave.print(0, False)
    for i in count(1):
        incomplete, result = cave.take_round()
        if debug:
            cave.print(i, incomplete)
        if result:
            return (i - incomplete) * sum(w.life for w in result)
    return 0

def do_part_2(data: list[str], debug: bool = False) -> int:
    for p in count(1):
        cave = Cave(data, p)
        exp_len = len(cave.warriors.elves)
        if debug:
            print(f"Power: {p}")
            cave.print(0, False)
        for i in count(1):
            incomplete, result = cave.take_round()
            if debug:
                cave.print(i, incomplete)
            if result:
                if len(result) == exp_len and result[0].clan == "E":
                    return (i - incomplete) * sum(w.life for w in result)
                break

    return 0

def exo1(data: list[str]) -> int:
    # for td in TD:
    #     print(f"Result: {do_part_1(Cave(td.strip().split()))}")

    cave = Cave(data)
    return do_part_1(cave)

def exo2(data: list[str]) -> int:
    # for td in TD[1:]:
    #     print(f"Result: {do_part_2(td.strip().split(), False)}")

    return do_part_2(data)

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 27730,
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
            'expected': 4988,
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)