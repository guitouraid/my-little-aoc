from collections import deque
from typing import NamedTuple


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
0/2
2/2
2/3
3/4
3/5
0/1
10/1
9/10
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2017_24.txt"


class Component(tuple[int,int]):
    def __new__(cls, a: int, b: int):
        return super().__new__(cls, (a, b))

    def strength(self) -> int:
        return self[0] + self[1]

class BridgeInfo(NamedTuple):
    length: int # number of components
    strength: int # total strength of the bridge
    pin: int # expected pin
    mask: int # bitmask of used components

class BridgeBuilder:
    def __init__(self, components: list[Component]) -> None:
        self.components = components
        self.comp_dict: dict[int, list[tuple[Component, int]]] = {}
        for index, component in enumerate(components):
            for pin in set(component):
                self.comp_dict.setdefault(pin, []).append((component, index))

    # ~5s. pour 56 "components", pas top mais acceptable...
    def build_bridges(self) -> list[list[Component]]:
        bridges = []
        options = deque([(0, [], self.components)])
        while len(options):
            pin, bridge, components = options.popleft()
            last = True
            for i, component in enumerate(components):
                if component[0] == pin:
                    last = False
                    options.append((
                        component[1],
                        bridge + [component],
                        components[:i] + components[i+1:]
                    ))
                elif component[1] == pin:
                    last = False
                    options.append((
                        component[0],
                        bridge + [component],
                        components[:i] + components[i+1:]
                    ))
            if last:
                bridges.append(bridge)
        return bridges

    def bridge_info(self) -> list[BridgeInfo]:
        bi = []
        options = deque([
            BridgeInfo(0, 0, 0, 0)
        ])
        while len(options):
            info = options.popleft()
            last = True
            for component, i in self.comp_dict.get(info.pin, []):
                mask = 1 << i
                if info.mask & mask:
                    continue
                if component[0] == info.pin:
                    last = False
                    options.append(BridgeInfo(
                        length=info.length + 1,
                        strength=info.strength + component.strength(),
                        pin=component[1],
                        mask=info.mask | mask
                    ))
                elif component[1] == info.pin:
                    last = False
                    options.append(BridgeInfo(
                        length=info.length + 1,
                        strength=info.strength + component.strength(),
                        pin=component[0],
                        mask=info.mask | mask
                    ))
            if last:
                bi.append(info)
        return bi

def parse_data(data: list[str]) -> list[Component]:
    return [Component(*map(int, line.split('/'))) for line in data]


def exo1(data: list[str]) -> int:
    # return max(
    #     sum(component.strength() for component in bridge)
    #     for bridge in BridgeBuilder(parse_data(data)).build_bridges()
    # )
    return max(
        (bi for bi in BridgeBuilder(parse_data(data)).bridge_info()),
        key = lambda b: b[1]
    )[1]

# same...
def exo2(data: list[str]) -> int:
    # bls = [
    #     (len(bridge), sum(component.strength() for component in bridge))
    #     for bridge in BridgeBuilder(parse_data(data)).build_bridges()
    # ]
    # return max(bls)[1]
    return max(
        bi for bi in BridgeBuilder(parse_data(data)).bridge_info()
    )[1]

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 31,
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
            'expected': 19,
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)