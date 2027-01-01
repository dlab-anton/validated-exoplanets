"""Process maps that fail if a worker disappears midway through a task."""
from concurrent.futures import ProcessPoolExecutor, as_completed
from concurrent.futures.process import BrokenProcessPool
from multiprocessing import get_context


class WorkerPool:
    def __init__(self, workers, method):
        self._workers = workers
        self._context = get_context(method)
        self._crew = None

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        if self._crew is not None:
            self._crew.shutdown(wait=True, cancel_futures=True)
            self._crew = None

    def __call__(self, f, tasks):
        return list(self.results(f, tasks))

    def results(self, f, tasks, *, unordered=False):
        # Measure checks its kernels before the first fork, then reuses the crew.
        if self._crew is None:
            self._crew = ProcessPoolExecutor(self._workers, mp_context=self._context)
        try:
            if unordered:
                pending = [self._crew.submit(f, task) for task in tasks]
                for future in as_completed(pending):
                    yield future.result()
            else:
                yield from self._crew.map(f, tasks, chunksize=1)
        except BrokenProcessPool as exc:
            raise BrokenProcessPool("a worker died or was killed before finishing (possibly out of memory)") from exc
