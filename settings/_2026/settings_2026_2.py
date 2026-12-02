from collections import Counter


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_1 = """
obbvb
roygbv
vbgyor
vvvvvv
"""

TEST_DATA_2 = """
rybryb
vrvbvg
groovyyoyo
roygbvroygbvroygbv

"""

### real data as one raw string; adjacent literals are concatenated

REAL_DATA_2 = REAL_DATA_1 = (
    """brgvvbbrbvgbgbrggoogrrrgvborrbrrrogrvbgobrrrgrbgrbvgrvrrgbbbrgrvgbrgbbgoog"""
    """brgggrvrrrrrrvrbbogbbbvroovgrggvobrgbrorbogorbbbovoorogrrbgvrgrrroobrvro"""
    """rrgggvbovbrbgrgbroovrogogrbgbvgoggvobgrvbvgoogroorgbrrvvrbgrgvovbgggvooor"""
    """grrvbbrbgbgbbrogogbovrrbborvrgogrogovrrbvrgrbggrrggggrbgbrvogbggrvgvrrbob"""
    """rovgvbrvgbrobrrrrrbgrrbvrogrboogrorrbvbgrggrrbrrbborrrbgvgrbrgogvorrgbbgb"""
    """gobvgrgbbggrrbrrbggrvgggvrovrroggrorrrvgrvovvvrrbbbrbrvbbvrrorgborbbgrggr"""
    """bvvgvbbbgrbgoovvbgbvgogovrvrgggbggrorgggrrbboboobogrbbrrvgrbgbbvrbrogogbg"""
    """rbbgvgorogbvgrgobvrvgooovrgovgrvgrgvbbbvggggrrrggoobvvvvrorvbgogrrbgbbrgv"""
    """grvbvggogbogvrrgrvobborvbrorborbrvgrrrroggggvggvgggbgbvbbrooggvgbbovrovrb"""
    """rrroogobvobrvrggvgogororbggoobggbbooboovrvogorvvbggrbgrbrbgoggbbvrogoorog"""
    """rgbbggorgbggggogbovrrgrbrobrgroobbggbgbrrgrrrbgbrgbbrvggrbvgroogrrrrrbbrg"""
    """vgvgorovvvobbgoobovvrvgobroggbgbgbbbvrggbgorogogvrgggoboogvvvrrbbogorgrgr"""
    """rorrrgrrrrvrgbrbbgrrgvggvogogbvororrrobggrrogovbbrobogbbovrrgrgvgrrrorvgb"""
    """rbbgbgrvorrrbvoovrggbvbgrgvrorvobvgrrgvgrrovbrbgvbbobgrggogbborrrrbrrbbgo"""
    """govrrrogoggrovrrgrrvgvggvgrobbobvoovrggo"""
)


class PatternFollower:
    class CharNode:
        def __init__(self, char: str, next: 'PatternFollower.CharNode | None' = None) -> None:
            self.char = char
            self.next = next

        def set_next(self, next: 'PatternFollower.CharNode | None') -> None:
            self.next = next

        def __eq__(self, value: object) -> bool:
            if isinstance(value, PatternFollower.CharNode):
                return self.char == value.char
            if isinstance(value, str):
                return self.char == value
            return False

    def __init__(self, pattern: str) -> None:
        assert len(pattern) > 0
        assert len(set(pattern)) == len(pattern)
        self.unique = pattern
        self._build(pattern)

    def _build(self, pattern) -> None:
        self.start = current = self.CharNode(pattern[0])
        self.refs = {pattern[0]: current}
        for char in pattern[1:]:
            new_node = self.CharNode(char)
            self.refs[char] = new_node
            current.set_next(new_node)
            current = new_node
        current.set_next(self.start)
        self.pattern = self.start

    def follow(self, path: str, start: 'PatternFollower.CharNode|None' = None) -> int:
        current = start or self.start
        count = 0
        for c in path:
            while True:
                assert c in self.unique
                count += 1
                current = current.next # type: ignore
                if current == c:
                    break
        return count

    def follow_longest(self, path: str) -> int:
        count = 0
        current = self.start
        while path:
            longest = max({
                c : self.follow(c, start=current)
                for c in self.unique
                if c in path
            }.items(), key=lambda x: x[1])
            current = self.refs[longest[0]]
            path = path.replace(longest[0], '', 1)
            count += longest[1]
        return count

    def follow_longest_v2(self, path: str) -> int:
        count = 0
        current = self.start
        max_len = len(self.unique)
        while path:
            if occ := path.count(current.char):
                count += occ * max_len
                path = path.replace(current.char, '')
            else:
                longest = max({
                    c : self.follow(c, start=current)
                    for c in self.unique
                    if c in path
                }.items(), key=lambda x: x[1])
                current = self.refs[longest[0]]
                path = path.replace(longest[0], '', 1)
                count += longest[1]
        return count

class BetterFollower:
    def __init__(self, pattern: str) -> None:
        assert len(pattern) > 0
        assert len(set(pattern)) == len(pattern)
        self.single = pattern
        self.len = len(pattern)
        self.distances = self._distances()

    def _distances(self):
        doubled = self.single + self.single
        return {
            c: {
                doubled[i+j]: j
                for j in range(1, self.len + 1)
            }
            for i, c in enumerate(self.single)
        }

    def follow(self, path: str) -> int:
        return sum(
            self.distances[c0][c1]
            for c0, c1 in zip(self.single[0] + path, path)
        )

    def follow_longest(self, path: str) -> int:
        count = 0
        current = self.single[0]
        remaining = Counter(path)
        while remaining:
            if occ := remaining.pop(current, 0):
                count += occ * self.len
            else:
                char, dist = max(
                    (
                        item
                        for item in self.distances[current].items()
                        if item[0] in remaining
                    ),
                    key=lambda x: x[1]
                )
                current = char
                count += dist
                remaining[char] -= 1
                if remaining[char] == 0:
                    del remaining[char]
        return count

# 3883
def exo1(data: list[str]) -> list[int]:
    # p = PatternFollower("roygbv")
    # return [p.follow(d) for d in data]
    p = BetterFollower("roygbv")
    return [p.follow(d) for d in data]

# 6367
def exo2(data: list[str]) -> list[int]:
    # p = PatternFollower("roygbv")
    # # return [p.follow_longest(d) for d in data]
    # return [p.follow_longest_v2(d) for d in data]
    p = BetterFollower("roygbv")
    return [p.follow_longest(d) for d in data]

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': [16, 11, 30, 35],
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
            'expected': [32, 33, 55, 103],
        },
        'real_data': {
            'type': 'raw',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)