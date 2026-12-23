from collections import Counter


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
[1518-11-01 00:00] Guard #10 begins shift
[1518-11-01 00:05] falls asleep
[1518-11-01 00:25] wakes up
[1518-11-01 00:30] falls asleep
[1518-11-01 00:55] wakes up
[1518-11-01 23:58] Guard #99 begins shift
[1518-11-02 00:40] falls asleep
[1518-11-02 00:50] wakes up
[1518-11-03 00:05] Guard #10 begins shift
[1518-11-03 00:24] falls asleep
[1518-11-03 00:29] wakes up
[1518-11-04 00:02] Guard #99 begins shift
[1518-11-04 00:36] falls asleep
[1518-11-04 00:46] wakes up
[1518-11-05 00:03] Guard #99 begins shift
[1518-11-05 00:45] falls asleep
[1518-11-05 00:55] wakes up
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_4.txt"

def parse_guard_times(data: list[str]) -> dict[int, list[range]]:
    gt = {}
    guard = None
    sleep_start = None
    for splitted in map(lambda l: l.split(" "), sorted(data)):
        match splitted[2]:
            case "Guard":
                if sleep_start is not None:
                    raise ValueError('Unexpected guard change while asleep')
                guard = int(splitted[3][1:])
                sleep_start = None
            case "falls":
                sleep_start = int(splitted[1][:-1].split(":")[1])
            case "wakes":
                assert guard is not None and sleep_start is not None
                gt.setdefault(guard, []).append(range(
                    sleep_start,
                    int(splitted[1][:-1].split(":")[1])
                ))
                sleep_start = None
            case _:
                raise ValueError(f"Unexpected line format: {' '.join(splitted)}")
    return gt

def gt_to_tm(gt: dict[int, list[range]]) -> dict[int, tuple[int, tuple[int, int]]]:
    return {
        guard: (
            sum(r.stop - r.start for r in sleep_times),
            max(
                (t for t in Counter(
                    i
                    for r in sleep_times
                    for i in range(r.start, r.stop)).items()
                ),
                key=lambda t: (t[1],t[0])
            )
        )
        for guard, sleep_times in gt.items()
    }


def exo1(data: list[str]) -> int:
    gtr = parse_guard_times(data)
    gtm = gt_to_tm(gtr)
    g, st = max(gtm.items(), key=lambda x: x[1][0])
    return g * st[1][0]


def exo2(data: list[str]) -> int:
    gtr = parse_guard_times(data)
    gtm = gt_to_tm(gtr)
    g, st = max(gtm.items(), key=lambda x: x[1][1][1])
    return g * st[1][0]

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 240,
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
            'expected': 4455,
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
        },
        'runner': exo2,
    },
)