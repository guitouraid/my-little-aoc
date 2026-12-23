from collections import Counter


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_1 = """
abcdef
bababc
abbcde
abcccd
aabcdd
abcdee
ababab
"""

TEST_DATA_2 = """
abcde
fghij
klmno
pqrst
fguij
axcye
wvxyz
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_2.txt"


def exo1(data: list[str]) -> int:
    has_2 = has_3 = 0
    for line in data:
        counts = Counter(line)
        if 2 in counts.values():
            has_2 += 1
        if 3 in counts.values():
            has_3 += 1
    return has_2 * has_3

def exo2(data: list[str]) -> str:
    for i, ll in enumerate(data):
        for lr in data[i + 1:]:
            ps = ['', '']
            diff = 0
            for c1, c2 in zip(ll, lr):
                if c1 == c2:
                    ps[diff] += c1
                else:
                    diff += 1
                    if diff > 1:
                        break
            if diff == 1:
                return ''.join(ps)
    raise ValueError('Should never happen')

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 12,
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
            'expected': 'fgij',
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)