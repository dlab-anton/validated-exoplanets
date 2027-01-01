"""Shared by the flow queue and list processes on the same filesystem."""
from contextlib import contextmanager, ExitStack
import fcntl
import hashlib
import json
import os
from pathlib import Path
import re
import tempfile


def lane(folder):
    root = Path("/mnt/storage/autolab")
    path = Path(folder).resolve()
    if path.is_relative_to(root/"flow/odds_queue"):
        return None  # the parent queue already holds the reservation
    if path.is_relative_to(root/"in"):
        return root/"flow/run/busy/odds"
    override = os.environ.get("AUTOLAB_ODDS_LOCKS")
    return Path(override) if override else None


def name(row):
    return re.sub(r"[\s_-]", "", row["signal"].lower())


def star(row):
    return re.sub("[^a-z0-9]", "", name(row).rsplit(".", 1)[0])


def exclusive(stack, path):
    f = stack.enter_context(path.open("a"))
    fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)


def marker(root, row):
    return root/(hashlib.sha256(name(row).encode()).hexdigest()+".json")


def remember(root, record, line):
    """A pointer to evidence, never a permanent 'busy' bit. Caller holds the lane."""
    if root is None or not (line["stage"] in ("odds", "earlier") and line["end"] in ("PASSED", "STOPPED")
                            or (line["stage"], line["end"]) == ("gates", "PASSED")):
        return
    with tempfile.NamedTemporaryFile("w", dir=root, delete=False) as f:
        json.dump([str(record.resolve()), line["signal"], line["at"]], f)
    os.replace(f.name, marker(root, line))


def covered(root, row, record, queue):
    try:
        folder, signal, at = json.loads(marker(root, row).read_text())
        owner = Path(folder)
        history = json.loads((owner/"bulk.json").read_text())[signal]
        last = history[-1] if isinstance(history, list) else history
        if last["at"] != at or name(last) != name(row):
            return False
        nn = str(last["number"]).zfill(2)
        if last["stage"] == "gates":
            # The queue may take a gate while the list is still collecting its lot.
            return (not queue and record.resolve() != owner and last["end"] == "PASSED"
                    and (owner/f"planet_{nn}.json").is_file())
        if (last["stage"] in ("odds", "earlier") and last["end"] in ("PASSED", "STOPPED")
                and (owner/f"fpp_{nn}.json").is_file()):
            return last
        return False
    except (FileNotFoundError, KeyError, IndexError, ValueError, TypeError):
        return False


@contextmanager
def claim(root, record, rows, *, queue=False, reopen=()):
    """Do not wait behind another star. Release all locks even on a partial claim."""
    if root is None:
        yield rows
        return
    root.mkdir(parents=True, exist_ok=True)
    with ExitStack() as stack:
        try:
            for slug in sorted({record.name, *(star(r) for r in rows)}):
                exclusive(stack, root/(slug+".lock"))
        except BlockingIOError:
            yield None
            return
        yield [r for r in rows if r["signal"] in reopen or not covered(root, r, record, queue)]


# Largest MEMORY_PEAK (bytes) of the 18 odds-toi* and autolab-odds-*
# services in the user journal, 24 Dec 2026 to 1 Jan 2027 15:05 +07.
PEAK = 1_385_082_880
SLICE = Path(f"/sys/fs/cgroup/user.slice/user-{os.getuid()}.slice/user@{os.getuid()}.service/autolab.slice")


def headroom():
    """As in runner.slice_free_kb, discount reclaimable file cache, not shmem."""
    try:
        limit = int((SLICE/"memory.max").read_text())
        held = dict(row.split() for row in (SLICE/"memory.stat").read_text().splitlines())
        return limit - sum(int(held[k]) for k in ("anon", "shmem", "kernel"))
    except (OSError, ValueError, KeyError):
        return 0  # no reading is not evidence of room


def capacity_root(folder, lane):
    """Non-list paths in the same slice share the budget too. Queue children
    already own a reservation via their parent, including the fallback CLI."""
    root = Path("/mnt/storage/autolab")
    if lane is not None or Path(folder).resolve().is_relative_to(root/"flow/odds_queue"):
        return lane
    membership = Path("/proc/self/cgroup")
    if membership.is_file() and "/autolab.slice/" in membership.read_text():
        return root/"flow/run/busy/odds"
    return None


def reserve(stack, root, folder=None):
    """Charge a whole peak until exit, even while the new child still looks small.

    Serialize only admission. Locks, not file contents, are the reservations:
    a crash frees them. Both the runner and lists use the same directory.
    """
    if root is None:
        return True  # standalone CLI, or a queue child already charged by its parent
    pool = root/"capacity"
    pool.mkdir(parents=True, exist_ok=True)
    with (pool/"admit").open("a") as gate, ExitStack() as hold:
        fcntl.flock(gate, fcntl.LOCK_EX)
        if folder is not None:
            # Also cap concurrent starts of the same list in different processes.
            for i in range(2):
                try:
                    exclusive(hold, folder/f".odds-{i}.lock")
                    break
                except BlockingIOError:
                    pass
            else:
                return False
        busy = 0
        free = None
        for path in pool.glob("slot-*"):
            with path.open("a") as slot:
                try:
                    fcntl.flock(slot, fcntl.LOCK_EX | fcntl.LOCK_NB)
                    free = path
                except BlockingIOError:
                    busy += 1
        if headroom() < (busy + 1) * PEAK:
            return False
        exclusive(hold, free or pool/f"slot-{busy}")
        stack.enter_context(hold.pop_all())
        return True
