from itertools import count
from typing import NamedTuple


READ_MODE = "lines"

### test/real data as raw string ...
TEST_DATA_2 = TEST_DATA_1 = """
Step C must be finished before step A can begin.
Step C must be finished before step F can begin.
Step A must be finished before step B can begin.
Step A must be finished before step D can begin.
Step B must be finished before step E can begin.
Step D must be finished before step E can begin.
Step F must be finished before step E can begin.
"""

### ... or file (store file under `DATA_DIR`)

REAL_DATA_2 = REAL_DATA_1 = "2018_7.txt"

class Worker(NamedTuple):
    DELAY = {
        chr(i + 64): i for i in range(1, 27)
    }

    task: str
    finish_time: int

    @classmethod
    def start_from(cls, task: str, start_time: int) -> 'Worker ':
        return cls(task, cls.DELAY[task] + start_time)

class WorkerGroup:
    def __init__(self, workers: int, penalty: int) -> None:
        self.free_w = workers
        self.penalty = penalty
        self._working: list[Worker] = []

    def next_tick(self) -> int|None:
        return min(
            [worker.finish_time for worker in self._working],
            default=None
        )

    def check_finished(self, tick: int) -> Worker | None:
        return min(
            [
                worker for worker in self._working
                if worker.finish_time <= tick
            ],
            default=None
        )

    def try_work(self, task: str, start_time: int) -> bool:
        if self.free_w == 0:
            return False
        self.free_w -= 1
        worker = Worker.start_from(task, start_time + self.penalty)
        self._working.append(worker)
        return True

    def purge(self, worker: Worker) -> None:
        self._working.remove(worker)
        self.free_w += 1

    def check_pending(self) -> list[str]:
        return [worker.task for worker in self._working]

class DeepDict:
    def __init__(self, data: list[str]) -> None:
        self.rev_deps, self.all_deps = self._parse_deps(data)

    def _parse_deps(self,data: list[str]) -> tuple[dict[str, set[str]], set[str]]:
        rev_deps = {}
        all_deps = set()
        for line in data:
            parts = line.split()
            assert len(parts) > 7, f"Invalid line format: {line}"
            rev_deps.setdefault(parts[7], set()).add(parts[1])
            all_deps.add(parts[1])
            all_deps.add(parts[7])
        return rev_deps, all_deps

    def _find_candidates(self, deja: str) -> list[str]:
        return sorted({
            node for node in self.all_deps
            if node not in deja
            and all(dep in deja for dep in self.rev_deps.get(node, set()))
        })

    def order(self) -> str:
        result = ''
        while len(result) < len(self.all_deps):
            # Find the next valid node
            if not (candidates := self._find_candidates(result)):
                raise ValueError("Circular dependency detected")
            result += candidates[0]
        return result

    def timer(self, workers: int, delay: int) -> int:
        explen = len(self.all_deps)
        wg = WorkerGroup(workers, delay)
        result = ''
        tick = 0
        # init workers for tick
        for candidate in self._find_candidates(result):
            if not wg.try_work(candidate, 0):
                break
        while len(result) < explen:
            if not(tick := wg.next_tick()):
                break
            while (finished := wg.check_finished(tick)):
                result += finished.task
                wg.purge(finished)
            # if result == expected:
            #     return tick
            if wg.free_w == 0 or not (candidates := self._find_candidates(result)):
                continue
            pending = wg.check_pending()
            for candidate in candidates:
                if candidate not in pending:
                    if not wg.try_work(candidate, tick):
                        break
        if not tick:
            raise ValueError("Should not reach here")
        return tick



def exo1(data: list[str]) -> str:
    return DeepDict(data).order()

def exo2(data: list[str], workers: int, delay: int) -> int:
    return DeepDict(data).timer(workers, delay)

settings = (
    {
        'read_mode': READ_MODE,
        'test_data': {
            'type': 'raw',
            'from': TEST_DATA_1,
            'expected': 'CABDFE',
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
            'expected': 15,
            'kw_args': {
                'workers': 2,
                'delay': 0
            }
        },
        'real_data': {
            'type': 'file',
            'from': REAL_DATA_2,
            'kw_args': {
                'workers': 5,
                'delay': 60
            }
        },
        'runner': exo2,
    },
)