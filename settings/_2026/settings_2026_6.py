from collections import deque
from math import isqrt

READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
7-8
6-9,8
1-4,6
5-7,6,2
9-2,4
3-1
8-3
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2026_6.txt"

class SquareGrid:
    def __init__(self, data: list[str]) -> None:
        self.graph: dict[int, set[int]] = {}
        for line in data:
            one, others = line.split('-')
            for other in others.split(','):
                one_int = int(one)
                other_int = int(other)
                self.graph.setdefault(one_int, set()).add(other_int)
                self.graph.setdefault(other_int, set()).add(one_int)

    def find_middle(self) -> int:
        selected = list(self.graph)
        while len(selected) > 1:
            selected = [
                point
                for point in selected
                if sum(neighbour in selected for neighbour in self.graph[point]) == 4
            ]
        return selected[0]

class SquareGridCoordinates(SquareGrid):
    def __init__(
        self,
        data: list[str],
        fixed: dict[int, tuple[int, int]],
    ) -> None:
        super().__init__(data)
        self.fixed = fixed
        self.side = isqrt(len(self.graph))

    def _graph_distances(self, start: int) -> dict[int, int]:
        distances = {start: 0}
        queue = deque([start])
        while queue:
            current = queue.popleft()
            for neighbour in self.graph[current]:
                if neighbour not in distances:
                    distances[neighbour] = distances[current] + 1
                    queue.append(neighbour)
        return distances

    def build_squares(self) -> list[dict[int, tuple[int, int]]]:
        if self.side < 3 or self.side * self.side != len(self.graph):
            raise ValueError("The graph must be a square grid of side length at least 3")

        edge_count = sum(map(len, self.graph.values())) // 2
        if edge_count != 2 * self.side * (self.side - 1):
            raise ValueError("The graph must have the edges of a complete square grid")

        corners = [
            point for point, neighbours in self.graph.items()
            if len(neighbours) == 2
        ]
        if len(corners) != 4:
            raise ValueError("The graph must have exactly four corners")

        distances = {
            corner: self._graph_distances(corner)
            for corner in corners
        }
        if any(len(found) != len(self.graph) for found in distances.values()):
            raise ValueError("The graph must be connected")

        squares = []
        expected_cells = {
            (x, y)
            for x in range(self.side)
            for y in range(self.side)
        }

        for origin in corners:
            axis_corners = [
                corner
                for corner in corners
                if corner != origin and distances[origin].get(corner) == self.side - 1
            ]
            if len(axis_corners) != 2:
                raise ValueError("The corner distances do not describe a square grid")

            for x_corner, y_corner in (
                axis_corners,
                axis_corners[::-1],
            ):
                origin_distances = distances[origin]
                x_distances = distances[x_corner]
                y_distances = distances[y_corner]
                square = {}

                for point in self.graph:
                    x_numerator = (
                        origin_distances[point]
                        - x_distances[point]
                        + self.side - 1
                    )
                    y_numerator = (
                        origin_distances[point]
                        - y_distances[point]
                        + self.side - 1
                    )
                    if x_numerator % 2 or y_numerator % 2:
                        raise ValueError("Graph distances do not yield integer coordinates")
                    square[point] = (x_numerator // 2, y_numerator // 2)

                cells = set(square.values())
                if cells != expected_cells:
                    raise ValueError("Graph distances do not form a complete square")
                if any(
                    abs(square[point][0] - square[neighbour][0])
                    + abs(square[point][1] - square[neighbour][1]) != 1
                    for point, neighbours in self.graph.items()
                    for neighbour in neighbours
                ):
                    raise ValueError("Graph edges do not match square-grid neighbours")

                squares.append(square)

        if len(squares) != 8:
            raise ValueError("Expected eight square orientations")
        return squares

    def coordinates(self) -> dict[int, tuple[int, int]]:
        if len(self.fixed) < 3 or any(point not in self.graph for point in self.fixed):
            raise ValueError("At least three fixed points must belong to the graph")
        if len(set(self.fixed.values())) != len(self.fixed):
            raise ValueError("Fixed points must have distinct coordinates")

        solutions = []
        for square in self.build_squares():
            anchor = next(iter(self.fixed))
            offset = (
                self.fixed[anchor][0] - square[anchor][0],
                self.fixed[anchor][1] - square[anchor][1],
            )
            positioned = {
                point: (x + offset[0], y + offset[1])
                for point, (x, y) in square.items()
            }
            if all(positioned[point] == coordinate for point, coordinate in self.fixed.items()):
                solutions.append(positioned)

        if len(solutions) != 1:
            raise ValueError(
                f"Fixed points select {len(solutions)} square orientations; expected exactly one"
            )
        return solutions[0]


def exo1(data: list[str]) -> int:
    return SquareGrid(data).find_middle()

def exo2(
    data: list[str],
    fixed: dict[int, tuple[int, int]],
    search: int,
) -> tuple[int, int]:
    return SquareGridCoordinates(data, fixed).coordinates()[search]

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 6,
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
            'expected': (12,22),
            'kw_args': {
                'fixed': {
                    1: (11,20),
                    2: (10,22),
                    3: (12,20)
                },
                'search': 7
            }
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
            'kw_args': {
                'fixed': {
                    1: (47,30),
                    2: (29,59),
                    3: (56,35)
                },
                'search': 2026
            }
        },
        'runner': exo2,
    },
)