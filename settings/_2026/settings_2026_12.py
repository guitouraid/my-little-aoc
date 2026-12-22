from heapq import heappop, heappush


READ_MODE = "all"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
Room "T":

92tt9
2929t
TTt2T
ttt29
99t9t

##.##
##..#
..#..
#...#
##.##


Room "t":

t9tt9
9t2tt
t9t9t
tt22t
9tt29

##.##
##..#
..#..
#..##
##.##


Room "9":

92229
ttt9t
t2ttt
t9t29
9tt9t

##.##
###.#
..#..
#.###
##.##


Room "2":

92299
222t2
222t2
9t222
29229

##.##
#..##
..#..
##..#
##.##
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2026_12.txt"

START_ROOM = "T"
RECURSE = 8

class Room:
    def __init__(self, recurse: list[str], mundane: list[str]) -> None:
        self.recurse = recurse
        self.mundane = mundane


class LazyGrid:
    def __init__(
        self,
        rooms: dict[str, Room],
        start_grid: list[str],
        recurse_count: int,
    ) -> None:
        self.rooms = rooms
        self.start_grid = tuple(start_grid)
        self.recurse_count = recurse_count
        self.tile_size = len(self.start_grid)
        if not self.tile_size or any(
            len(row) != self.tile_size for row in self.start_grid
        ):
            raise ValueError("The starting room must contain a non-empty square grid")
        for room_name, room in rooms.items():
            for grid in (room.recurse, room.mundane):
                if len(grid) != self.tile_size or any(
                    len(row) != self.tile_size for row in grid
                ):
                    raise ValueError(
                        f"Room {room_name!r} must contain "
                        f"{self.tile_size}x{self.tile_size} grids"
                    )
        self.levels = recurse_count + 2
        self.height = self.tile_size**self.levels
        self.width = self.height

    def char_at(self, y: int, x: int) -> str:
        if not (0 <= y < self.height and 0 <= x < self.width):
            raise IndexError("Grid coordinates are out of range")

        symbol = ""
        for level in range(self.levels):
            place_value = self.tile_size ** (self.levels - level - 1)
            row, y = divmod(y, place_value)
            column, x = divmod(x, place_value)

            if level == 0:
                tile = self.start_grid
            elif level == self.levels - 1:
                tile = self.rooms[symbol].mundane
            else:
                tile = self.rooms[symbol].recurse

            symbol = tile[row][column]

        return symbol


class Maze:
    DIRECTIONS = ((-1, 0), (0, 1), (1, 0), (0, -1))
    UP, RIGHT, DOWN, LEFT = range(4)

    def __init__(self, rooms: dict[str, Room], start: str = 'T', recurse: int = 8) -> None:
        self.rooms = rooms
        if recurse < 0:
            raise ValueError("Recursion depth cannot be negative")
        try:
            start_grid = self.rooms[start].recurse
        except KeyError as error:
            raise ValueError(f"Unknown starting room {start!r}") from error
        self.start = start
        self.grid = LazyGrid(rooms, start_grid, recurse)

    def _simplify_room(
        self,
        room: list[str],
        transitions: dict[str, dict[tuple[int, int], int]],
    ) -> dict[tuple[int, int], int]:
        size = len(room)
        middle = size // 2
        doors = (
            (0, middle),
            (middle, size - 1),
            (size - 1, middle),
            (middle, 0),
        )
        result = {}

        for entry, (start_y, start_x) in enumerate(doors):
            start = (start_y, start_x, entry)
            distances = {start: 0}
            pending = [(0, *start)]
            exit_costs = {}

            while pending:
                cost, y, x, incoming = heappop(pending)
                state = (y, x, incoming)
                if distances[state] != cost:
                    continue
                if not (0 <= y < size and 0 <= x < size):
                    outgoing = (incoming + 2) % 4
                    if outgoing not in exit_costs:
                        exit_costs[outgoing] = cost
                    continue

                symbol = room[y][x]
                if symbol == "#":
                    continue
                try:
                    options = transitions[symbol]
                except KeyError as error:
                    raise ValueError(f"Unknown room tile {symbol!r}") from error

                for (from_direction, to_direction), step_cost in options.items():
                    if from_direction != incoming:
                        continue
                    dy, dx = self.DIRECTIONS[to_direction]
                    next_y, next_x = y + dy, x + dx
                    if 0 <= next_y < size and 0 <= next_x < size:
                        if room[next_y][next_x] == "#":
                            continue
                    elif (y, x) != doors[to_direction]:
                        raise ValueError(
                            "Expanded room has an exit outside its center door"
                        )

                    next_state = (
                        next_y,
                        next_x,
                        (to_direction + 2) % 4,
                    )
                    next_cost = cost + step_cost
                    if next_cost < distances.get(next_state, float("inf")):
                        distances[next_state] = next_cost
                        heappush(pending, (next_cost, *next_state))

            result.update(
                ((entry, outgoing), cost)
                for outgoing, cost in exit_costs.items()
            )
        return result

    def shortest_lr_path(self) -> int:
        transitions = {
            ".": {
                (entry, outgoing): 1
                for entry in range(4)
                for outgoing in range(4)
                if entry != outgoing
            }
        }

        for name, room in self.rooms.items():
            transitions[name] = self._simplify_room(room.mundane, transitions)

        # The center-door property reduces each room to its four door-to-door costs.
        for _ in range(self.grid.recurse_count + 1):
            transitions = {
                name: self._simplify_room(room.recurse, transitions)
                for name, room in self.rooms.items()
            }

        path_length = transitions[self.start].get((self.LEFT, self.RIGHT))
        if path_length is None:
            raise ValueError("No left-to-right path exists")
        return path_length - 1

def parse_rooms(data: str) -> dict[str, Room]:
    return {
        room[0][6]: Room(room[1].split('\n'), room[2].split('\n'))
        for room in (room_def.split('\n\n') for room_def in data.split('\n\n\n'))
    }

def exo1(data: str) -> int:
    rooms = parse_rooms(data)
    maze = Maze(rooms)
    return maze.shortest_lr_path()

def exo2(data: list[str]) -> int:
    # No part 2 this day!
    return 0

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 19472200,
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