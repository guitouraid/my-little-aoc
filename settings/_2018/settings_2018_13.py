from typing import Counter, NamedTuple


READ_MODE = "nostrip"

### test/real data as raw string ...
TEST_DATA_1 = r"""
/->-\        
|   |  /----\
| /-+--+-\  |
| | |  | v  |
\-+-/  \-+--/
  \------/   
"""

TEST_DATA_2 = r"""
/>-<\  
|   |  
| /<+-\
| | | v
\>+</ |
  |   ^
  \<->/
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_13.txt"

def clear_input(data: str) -> list[str]:
    return data.strip('\n').split('\n')

class Coord(NamedTuple):
    x: int
    y: int

    def move(self, direction: 'Direction') -> 'Coord':
        return Coord(self.x + direction.move.x, self.y + direction.move.y)

    def stringify(self) -> str:
        return f"{self.x},{self.y}"

class Direction:
    DIRS = (
        Coord(0, -1), Coord(1, 0), Coord(0, 1), Coord(-1, 0)
    )
    BY_SYMBOL = {
        "^": 0, ">": 1, "v": 2, "<": 3
    }
    SYMBOLS = "^>v<"

    def __init__(self, index: int):
        self._index = index

    @classmethod
    def from_symbol(cls, char: str) -> 'Direction | None':
        if (idx := cls.BY_SYMBOL.get(char)) is not None:
            return cls(index=idx)
        return None

    def turn_left(self) -> None:
        self._index = (self._index - 1) % 4

    def turn_right(self) -> None:
        self._index = (self._index + 1) % 4

    @property
    def symbol(self) -> str:
        return self.SYMBOLS[self._index]

    @property
    def move(self) -> Coord:
        return self.DIRS[self._index]

    @property
    def expected_rail(self) -> str:
        if self._index in (0, 2):
            return '|'
        return '-'

class Cart:
    def __init__(self, pos: Coord, direction: Direction) -> None:
        self.pos = pos
        self.direction = direction
        self.counter = 0

    def _move(self) -> None:
        self.pos = self.pos.move(self.direction)

    def _intersect(self) -> None:
        match self.counter:
            case 0:
                self.direction.turn_left()
            case 1:
                pass
            case 2:
                self.direction.turn_right()
        self.counter = (self.counter + 1) % 3

    def take_turn(self, rail: str) -> None:
        match rail, self.direction.symbol:
            case '-', '<' | '>':
                self._move()
            case '|', '^' | 'v':
                self._move()
            case '/', '^' | 'v':
                self.direction.turn_right()
                self._move()
            case '/', '<' | '>':
                self.direction.turn_left()
                self._move()
            case '\\', '^' | 'v':
                self.direction.turn_left()
                self._move()
            case '\\', '<' | '>':
                self.direction.turn_right()
                self._move()
            case '+', _:
                self._intersect()
                self._move()
            case _:
                raise ValueError(f"Invalid rail symbol: {rail}")

class Network:
    def __init__(self, state: list[str], carts: list[Cart]) -> None:
        self.state = state
        self.carts = carts

    @classmethod
    def from_data(cls, data: str):
        state = []
        carts = []
        for j, line in enumerate(data.strip('\n').split('\n')):
            sline = ""
            for i, char in enumerate(line):
                if (dir := Direction.from_symbol(char)) is None:
                    sline += char
                else:
                    carts.append(Cart(Coord(i, j), dir))
                    sline += dir.expected_rail
            state.append(sline)
        return cls(state=state, carts=carts)

    def take_turn(self, stop_on_first: bool = True) -> Coord | None:
        last_cart = None
        for cart in sorted(self.carts, key=lambda c: (c.pos.y, c.pos.x)):
            cart.take_turn(self.state[cart.pos.y][cart.pos.x])
            c = Counter(c.pos for c in self.carts)
            if c[cart.pos] > 1:
                if stop_on_first:
                    return cart.pos
                self.carts = [c for c in self.carts if c.pos != cart.pos]
                if len(self.carts) == 1:
                    last_cart = self.carts[0]
        return last_cart.pos if last_cart else None


def exo1(data: str) -> str:
    network = Network.from_data(data)
    while (first_col := network.take_turn()) is None:
        pass
    return first_col.stringify()

def exo2(data: str) -> str:
    network = Network.from_data(data)
    while (first_col := network.take_turn(False)) is None:
        pass
    return first_col.stringify()

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': '7,3',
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
            'expected': '6,4',
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)