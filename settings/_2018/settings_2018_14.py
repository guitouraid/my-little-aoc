from typing import NamedTuple

from sympy import div


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_1 = """
9
5
18
2018
"""

TEST_DATA_2 = """
51589
01245
92510
59414
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = """
556061
"""


MASK = 10


class Pattern:
    def __init__(self, pattern: str) -> None:
        self.pattern: str = pattern
        self.first = len(pattern) -1
        r = range(self.first, 0, -1)
        self.matches: dict[int, int | None] = {i: None for i in r}
        self.range = r[1:]
        self.found: int | None = None
        self.idx: int = 0

    def feed(self, c: str):
        if self.found is not None:
            return
        if (m := self.matches[self.first]) is not None:
            if self.pattern[self.first] == c:
                self.found = m
                return
        for idx in self.range:
            self.matches[idx + 1] = m\
                if (m := self.matches[idx]) is not None\
                and self.pattern[idx] == c\
                else None
        self.matches[1] = self.idx if self.pattern[0] == c else None
        self.idx += 1

class Patterns:
    def __init__(self, patterns: list[str]) -> None:
        self.patterns = {p: Pattern(p) for p in patterns}

    def feed(self, s: str) -> bool:
        for c in s:
            if self._feed(c):
                return False
        return True

    def _feed(self, c):
        for pattern in self.patterns.values():
            pattern.feed(c)
        return all(pattern.found is not None for pattern in self.patterns.values())

class Recipes:
    def __init__(self) -> None:
        self.recipes = [3, 7]
        self.cooks = (0,1)

    @property
    def len(self) -> int:
        return len(self.recipes)

    def as_string(self) -> str:
        return "".join(str(x) for x in self.recipes)

    def _next_step(self) -> str:
        cr = tuple(self.recipes[c] for c in self.cooks)
        d, u = divmod(sum(cr), 10)
        ret = ''
        if d:
            self.recipes.append(d)
            ret += str(d)
        self.recipes.append(u)
        ret += str(u)
        self.cooks = tuple(
            (c + 1 + cr[i]) % self.len
            for i, c in enumerate(self.cooks)
        )
        return ret

    def check_len(self, check_list: list[int]) -> list[str]:
        ml = max(check_list) + MASK
        ref = self.as_string()
        while self.len < ml:
            ref = (ref + self._next_step())[-MASK:]
        s = self.as_string()
        return [s[i:i + 10] for i in check_list]

    # works but slow
    def check_match(self, check_list: list[str]) -> list[int]:
        cf = len(check_list)
        found = {}
        ref = self.as_string()
        while not (len(found) == cf):
            ref = (ref + self._next_step())[-MASK:]
            for check in check_list:
                if (idx := ref.find(check)) != -1:
                    found[check] = self.len - len(ref) + idx
        return [found[check] for check in check_list]


def exo1(data: list[str]) -> list[str]:
    recipes = Recipes()
    return recipes.check_len([int(d) for d in data])

# Your puzzle answer was 20307394.
def exo2(data: list[str]) -> list[int]:
    recipes = Recipes()
    # patterns = Patterns(data)
    # patterns.feed(recipes.as_string())
    # while patterns.feed(recipes._next_step()):
    #     pass
    # return [patterns.patterns[p].found for p in data]
    return recipes.check_match(data)

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': ['5158916779', '0124515891', '9251071085', '5941429882'],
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
            'expected': [9, 5, 18, 2018],
        },
        'real_data': {
            'type': 'raw',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)