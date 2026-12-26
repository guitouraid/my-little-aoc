READ_MODE = "all"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
2 3 0 3 10 11 12 1 1 0 1 99 2 1 1 2
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_8.txt"


class Node:
    def __init__(self, children: list['Node'], metadata: list[int]) -> None:
        self.children = children
        self.metadata = metadata

    @classmethod
    def from_list(cls, lst: list[int], start: int = 0) -> tuple['Node', int]:
        cc = lst[start]
        end = start + 1
        mc = lst[end]
        children = []
        metadata = []
        for _ in range(cc):
            child, end = cls.from_list(lst, end + 1)
            children.append(child)
        for _ in range(mc):
            end += 1
            metadata.append(lst[end])
        return cls(children, metadata), end

    def mds(self) -> int:
        return sum(self.metadata) + sum(child.mds() for child in self.children)

    def value(self) -> int:
        if not self.children:
            return sum(self.metadata)
        total = 0
        for i in self.metadata:
            if 1 <= i <= len(self.children):
                total += self.children[i - 1].value()
        return total

def exo1(data: str) -> int:
    root, ln = Node.from_list([int(x) for x in data.split()])
    assert ln == len(data.split()) - 1
    return root.mds()

def exo2(data: str) -> int:
    root, ln = Node.from_list([int(x) for x in data.split()])
    assert ln == len(data.split()) - 1
    return root.value()

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 138,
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
            'expected': 66,
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)