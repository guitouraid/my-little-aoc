READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
../.# => ##./#../...
.#./..#/### => #..#/..../..../#..#
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2017_21.txt"


class FractalGen:
    INIT = """
.#.
..#
###
"""

    def __init__(self, data: list[str]) -> None:
        self.pattern: list[str] = str(self.INIT.strip()).split('\n')
        self.transforms = self._parse_input(data)

    def _parse_input(self, data: list[str]) -> dict[tuple[str, ...], list[str]]:
        transforms: dict[tuple[str, ...], list[str]] = {}
        for line in data:
            matching, resulting = self._parse_line(line)
            for variant in self._variants(matching):
                transforms[tuple(variant)] = resulting
        return transforms

    def _parse_line(self, line: str) -> tuple[list[str],list[str]]:
        matching, resulting = line.split(' => ')
        return(matching.split('/'),resulting.split('/'))

    def _variants(self, matching: list[str]) -> list[list[str]]:
        variants: set[tuple[str, ...]] = set()
        current = matching
        for _ in range(4):
            variants.add(tuple(current))
            variants.add(tuple(row[::-1] for row in current))
            current = [''.join(row) for row in zip(*current[::-1])]
        return [list(variant) for variant in variants]

    def _split2_3(self, pattern: list[str]) -> list[list[list[str]]]:
        size = len(pattern)
        if any(len(row) != size for row in pattern):
            raise ValueError(f'Pattern must be square: {pattern}')

        if size % 2 == 0:
            block_size = 2
        elif size % 3 == 0:
            block_size = 3
        else:
            raise ValueError(f'Pattern size must be divisible by 2 or 3: {size}')

        blocks_per_side = size // block_size
        return [
            [
                [
                    pattern[y * block_size + dy][x * block_size:(x + 1) * block_size]
                    for dy in range(block_size)
                ]
                for x in range(blocks_per_side)
            ]
            for y in range(blocks_per_side)
        ]

    def _rejoin(self, patterns: list[list[list[str]]]) -> list[str]:
        joined: list[str] = []
        for block_row in patterns:
            output_height = len(block_row[0])
            for row_index in range(output_height):
                joined.append(''.join(block[row_index] for block in block_row))
        return joined

    def iterate(self):
        splitted = self._split2_3(self.pattern)
        for row in splitted:
            for i, block in enumerate(row):
                try:
                    row[i] = self.transforms[tuple(block)]
                except KeyError as error:
                    raise ValueError(f'No rule matches pattern {block}') from error
        self.pattern = self._rejoin(splitted)

def exo1(data: list[str], rounds: int) -> int:
    fg = FractalGen(data)
    for _ in range(rounds):
        fg.iterate()
    return sum(s.count('#') for s in fg.pattern)

def exo2(data: list[str], rounds: int) -> int:
    return exo1(data, rounds)

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 12,
            'kw_args': {'rounds': 2}
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_1,
            'kw_args': {'rounds': 5}
        },
        'runner': exo1,
    },
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_2,
            'expected': 12,
            'kw_args': {'rounds': 2}
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
            'kw_args': {'rounds': 18}
        },
        'runner': exo2,
    },
)