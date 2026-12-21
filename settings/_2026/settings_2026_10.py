from array import array
from collections import deque
from heapq import heappop, heappush
from itertools import count
from itertools import product as cartesian_product
from math import prod


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
###################
#@#...#@....#@....#
#.#.#.#.###.#.#####
#...#.#.#.#.#.#...#
#.#####.#.#.#.#.#.#
#....S#...#S#...#S#
###################

#########################
#@..#.#@....#@..#.#@....#
#.###.#.#####.#.#.#####.#
#.....#.#...#.#.#.#.#...#
#####.#.#.###.###.#.#.###
#....S#....S#....S#....S#
#########################

#########################
#@..#...#@....#.#@......#
#.#.#.#.#.#####.#.#.#####
#.#...#.#.#.....#.#.....#
#.#######.#.###.#.#####.#
#...#...#.#...#.#.#...#.#
#.#.#.###.###.#.#.###.#.#
#.#....S#.....#S#...#..S#
#########################
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2026_10.txt"


def parse_regions(data: list[str]) -> list[list[str]]:
    regions = []
    current = []
    for line in data:
        if line.strip():
            current.append(line)
        elif current:
            regions.append(current)
            current = []
    if current:
        regions.append(current)
    return regions


# def minimum_assignment_cost(costs: list[list[int]], unreachable: int) -> int:
#     robot_count = len(costs)
#     if robot_count == 0:
#         return 0
#     shelter_count = len(costs[0])
#     if robot_count > shelter_count:
#         raise ValueError("A region has fewer shelters than robots")

#     row_potential = [0] * (robot_count + 1)
#     column_potential = [0] * (shelter_count + 1)
#     matched_robot = [0] * (shelter_count + 1)
#     previous_column = [0] * (shelter_count + 1)

#     for robot in range(1, robot_count + 1):
#         matched_robot[0] = robot
#         current_column = 0
#         minimum_reduced_cost = [unreachable * (robot_count + 1)] * (shelter_count + 1)
#         used = [False] * (shelter_count + 1)

#         while True:
#             used[current_column] = True
#             current_robot = matched_robot[current_column]
#             delta = unreachable * (robot_count + 1)
#             next_column = 0
#             for column in range(1, shelter_count + 1):
#                 if used[column]:
#                     continue
#                 reduced_cost = (
#                     costs[current_robot - 1][column - 1]
#                     - row_potential[current_robot]
#                     - column_potential[column]
#                 )
#                 if reduced_cost < minimum_reduced_cost[column]:
#                     minimum_reduced_cost[column] = reduced_cost
#                     previous_column[column] = current_column
#                 if minimum_reduced_cost[column] < delta:
#                     delta = minimum_reduced_cost[column]
#                     next_column = column

#             if next_column == 0:
#                 raise ValueError("No complete robot-to-shelter assignment exists")
#             for column in range(shelter_count + 1):
#                 if used[column]:
#                     row_potential[matched_robot[column]] += delta
#                     column_potential[column] -= delta
#                 else:
#                     minimum_reduced_cost[column] -= delta
#             current_column = next_column
#             if matched_robot[current_column] == 0:
#                 break

#         while True:
#             next_column = previous_column[current_column]
#             matched_robot[current_column] = matched_robot[next_column]
#             current_column = next_column
#             if current_column == 0:
#                 break

#     assignment = [-1] * robot_count
#     for column in range(1, shelter_count + 1):
#         if matched_robot[column]:
#             assignment[matched_robot[column] - 1] = column - 1
#     if any(
#         shelter < 0 or costs[robot][shelter] >= unreachable
#         for robot, shelter in enumerate(assignment)
#     ):
#         raise ValueError("No complete robot-to-shelter assignment exists")
#     return sum(costs[robot][shelter] for robot, shelter in enumerate(assignment))


def minimum_assignment_cost(costs: list[list[int]], unreachable: int) -> int:
    robot_count = len(costs)
    if robot_count == 0:
        return 0

    shelter_count = len(costs[0])
    if robot_count != shelter_count:
        raise ValueError("Each robot must have one distinct shelter")

    reachable_options = [
        [
            (shelter, distance)
            for shelter, distance in enumerate(robot_costs)
            if distance < unreachable
        ]
        for robot_costs in costs
    ]
    minimum_cost = None
    for assignment in cartesian_product(*reachable_options):
        shelters = {shelter for shelter, _ in assignment}
        if len(shelters) != shelter_count:
            continue
        total_cost = sum(distance for _, distance in assignment)
        if minimum_cost is None or total_cost < minimum_cost:
            minimum_cost = total_cost

    if minimum_cost is None:
        raise ValueError("No complete robot-to-shelter assignment exists")
    return minimum_cost


def region_minimum_distance(rows: list[str]) -> int:
    height = len(rows)
    width = len(rows[0]) if rows else 0
    if not width or any(len(row) != width for row in rows):
        raise ValueError("Each region must be a non-empty rectangle")
    if any(char not in "@S.#" for row in rows for char in row):
        raise ValueError("A region contains an unsupported cell")

    robots = [
        (y, x)
        for y, row in enumerate(rows)
        for x, char in enumerate(row)
        if char == "@"
    ]
    shelters = [
        (y, x)
        for y, row in enumerate(rows)
        for x, char in enumerate(row)
        if char == "S"
    ]
    if len(robots) > len(shelters):
        raise ValueError("A region has fewer shelters than robots")
    if not robots:
        return 0

    unreachable = len(robots) * height * width + 1
    costs = []
    for robot in robots:
        distances = {robot: 0}
        pending = deque([robot])
        while pending:
            y, x = pending.popleft()
            for dy, dx in ((-1, 0), (1, 0), (0, -1), (0, 1)):
                neighbour = (y + dy, x + dx)
                ny, nx = neighbour
                if (
                    rows[ny][nx] != "#"
                    and neighbour not in distances
                ):
                    distances[neighbour] = distances[(y, x)] + 1
                    pending.append(neighbour)
        costs.append([distances.get(shelter, unreachable) for shelter in shelters])

    return minimum_assignment_cost(costs, unreachable)

# a little complicated, but OK
def exo1(data: list[str]) -> int:
    return prod(region_minimum_distance(region) for region in parse_regions(data))


def region_instruction_length(rows: list[str]) -> int:
    width = len(rows[0]) if rows else 0
    if not width or any(len(row) != width for row in rows):
        raise ValueError("Each region must be a non-empty rectangle")
    if any(char not in "@S.#" for row in rows for char in row):
        raise ValueError("A region contains an unsupported cell")

    directions = ((-1, 0), (0, -1), (1, 0), (0, 1))
    remaining = {
        (y, x)
        for y, row in enumerate(rows)
        for x, char in enumerate(row)
        if char != "#"
    }
    components = []
    while remaining:
        seed = min(remaining)
        remaining.remove(seed)
        component = {seed}
        pending = [seed]
        while pending:
            y, x = pending.pop()
            for dy, dx in directions:
                neighbour = (y + dy, x + dx)
                if neighbour in remaining:
                    remaining.remove(neighbour)
                    component.add(neighbour)
                    pending.append(neighbour)
        components.append(sorted(component))

    models = []
    component_by_cell = {}
    for component_index, cells in enumerate(components):
        cell_index = {cell: index for index, cell in enumerate(cells)}
        moves = []
        for y, x in cells:
            moves.append([
                cell_index.get((y + dy, x + dx), cell_index[(y, x)])
                for dy, dx in directions
            ])

        predecessors = [[[] for _ in cells] for _ in directions]
        for position, next_positions in enumerate(moves):
            for direction, next_position in enumerate(next_positions):
                predecessors[direction][next_position].append(position)

        shelters = frozenset(
            cell_index[cell]
            for cell in cells
            if rows[cell[0]][cell[1]] == "S"
        )
        models.append((moves, predecessors, shelters))
        for cell in cells:
            component_by_cell[cell] = component_index

    agents = []
    for y, row in enumerate(rows):
        for x, char in enumerate(row):
            if char == "@":
                component_index = component_by_cell[(y, x)]
                cell_index = {
                    cell: index for index, cell in enumerate(components[component_index])
                }
                agents.append((models[component_index], cell_index[(y, x)]))
    if not agents:
        return 0
    if any(not model[2] for model, _ in agents):
        raise ValueError("A robot cannot reach any shelter in its region")

    pair_distances = []
    for first in range(len(agents)):
        for second in range(first + 1, len(agents)):
            first_model, second_model = agents[first][0], agents[second][0]
            first_moves, first_predecessors, first_shelters = first_model
            second_moves, second_predecessors, second_shelters = second_model
            second_size = len(second_moves)
            distances = array("i", [-1]) * (len(first_moves) * second_size)
            pending = deque()
            for first_shelter in first_shelters:
                for second_shelter in second_shelters:
                    shelter_pair = first_shelter * second_size + second_shelter
                    if distances[shelter_pair] == -1:
                        distances[shelter_pair] = 0
                        pending.append(shelter_pair)

            while pending:
                state = pending.popleft()
                first_position, second_position = divmod(state, second_size)
                previous_distance = distances[state] + 1
                for direction in range(len(directions)):
                    for first_previous in first_predecessors[direction][first_position]:
                        offset = first_previous * second_size
                        for second_previous in second_predecessors[direction][second_position]:
                            previous_state = offset + second_previous
                            if distances[previous_state] == -1:
                                distances[previous_state] = previous_distance
                                pending.append(previous_state)
            pair_distances.append((first, second, second_size, distances))

    def heuristic(state: tuple[int, ...]) -> int | None:
        lower_bound = 0
        for first, second, second_size, distances in pair_distances:
            distance = distances[state[first] * second_size + state[second]]
            if distance < 0:
                return None
            lower_bound = max(lower_bound, distance)
        return lower_bound

    start = tuple(position for _, position in agents)
    initial_bound = heuristic(start)
    if initial_bound is None:
        raise ValueError("No common instruction sequence reaches all shelters")

    serial = count()
    options = [(initial_bound, 0, next(serial), start)]
    best_distance = {start: 0}
    while options:
        _, negative_distance, _, state = heappop(options)
        distance = -negative_distance
        if best_distance.get(state) != distance:
            continue
        if all(state[index] in model[2] for index, (model, _) in enumerate(agents)):
            return distance

        for direction in range(len(directions)):
            next_state = tuple(
                model[0][state[index]][direction]
                for index, (model, _) in enumerate(agents)
            )
            next_distance = distance + 1
            if next_distance >= best_distance.get(next_state, float("inf")):
                continue
            lower_bound = heuristic(next_state)
            if lower_bound is None:
                continue
            best_distance[next_state] = next_distance
            heappush(
                options,
                (
                    next_distance + lower_bound,
                    -next_distance,
                    next(serial),
                    next_state,
                ),
            )
    raise ValueError("No common instruction sequence reaches all shelters")

# very complicated: A* is beyond my understanding
def exo2(data: list[str]) -> int:
    return prod(
        region_instruction_length(region)
        for region in parse_regions(data)
    )

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 48384,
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
            'expected': 21*16*34,
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)