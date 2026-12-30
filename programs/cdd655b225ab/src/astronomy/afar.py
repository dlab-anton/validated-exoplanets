"""Trials of tools/fpp on another computer. The result does not depend on where a trial ran.

  tools/afar list                       which computers are known, and which of them may work
  tools/afar add NAME COMMAND ...       a computer and the command that starts tools/fpp --answer there, for example: ssh root@1.2.3.4 autolab/tools/fpp
  tools/afar check NAME                 the same trials here and there. Only a computer that gives the same numbers may work
  tools/afar forget NAME

One trial is a packet that needs no light curve and no archive: the folded transit, the stars and the background as text. So the other computer has only this program and
the same versions of the same packages. Nothing about this rents or starts a computer, and nothing here holds a password or a key.
A computer that breaks off loses nothing: what it did not answer is worked out here.
"""
import argparse
import atexit
import contextlib
import fcntl
import hashlib
import json
import math
import multiprocessing
import os
from pathlib import Path
import subprocess
import sys
import tempfile
import threading
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need

BOOK = Path(os.environ.get("AUTOLAB_COMPUTERS") or HERE.parents[1]/".local/computers.json")
PACKAGES = ("triceratops", "numpy", "scipy", "pytransit", "numba", "pandas", "astropy")
ALIKE = 1e-6    # of a probability, or of its size. The numbers are kept with 8 digits; another processor may round the last ones otherwise
TALK = 2        # how the two sides speak. A change of ask() or answer() needs a new number
REST = 900      # seconds that a computer which broke off is left alone


def program():
    """What has to be the same on both sides: the program and the packages."""
    from importlib.metadata import version
    h = hashlib.sha256()
    for name in ("fpp.py", "unseen.json"):
        h.update(name.encode()+(HERE/name).read_bytes())
    for name in ("fast.py", "fpp_fast.py", "fpp_kernels.c"):
        if (HERE/name).is_file():
            h.update(name.encode()+(HERE/name).read_bytes())
    return dict(program=h.hexdigest()[:16], talk=TALK, **{p: version(p) for p in PACKAGES})


def book():
    return json.loads(BOOK.read_text()) if BOOK.is_file() else {}


def save(rows):
    BOOK.parent.mkdir(parents=True, exist_ok=True)
    part = BOOK.with_suffix(f".{os.getpid()}")
    part.write_text(json.dumps(rows, indent=1)+"\n")
    part.replace(BOOK)


def ready():
    """The computers that have proved, with this very program, that they give the same numbers."""
    rows = book()
    mine = program() if rows else None
    return [dict(r, name=n) for n, r in rows.items() if r.get("proved") == mine and time.time() > r.get("rests_until", 0)]


def plain(v):
    return v.tolist() if hasattr(v, "tolist") else str(v)


OPENED = {}    # one connection for each computer, kept until this program ends: starting there takes up to a minute and a half, and a signal has three or four rounds


def leave(name=None):
    """Ends the connection to a computer, or to all."""
    for n in [name] if name else list(OPENED):
        run = OPENED.pop(n, None)
        if run:
            with contextlib.suppress(OSError):
                run.kill()
            run.wait()
            for f in (run.stdin, run.stdout):
                with contextlib.suppress(OSError):
                    f.close()


atexit.register(leave)


def lines(run):
    """What the other computer says, line by line, without the greeting."""
    for line in run.stdout:
        with contextlib.suppress(ValueError):
            got = json.loads(line)
            if isinstance(got, dict):
                yield got


def reach(place):
    """The open connection, or a new one. None if the other side has another program or other packages."""
    name = place["name"]
    if name in OPENED and OPENED[name].poll() is None:
        return OPENED[name]
    leave(name)
    run = OPENED[name] = subprocess.Popen([*place["command"], "--answer"], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, text=True)
    if next(lines(run), {}).get("versions") != program():
        leave(name)
        return None
    return run


def ask(place, tasks):
    """Sends (job, seed) pairs and gives the rows as they come. Whatever goes wrong ends the answer early, and never makes a number."""
    jobs = {job["key"]: {k: v for k, v in job.items() if k != "_unseen_pre"} for job, _ in tasks}
    wanted, whole = {(job["key"], seed): job["name"] for job, seed in tasks}, False
    try:
        run = reach(place)
        if not run:
            return
        run.stdin.write(json.dumps(dict(jobs=jobs, tasks=[(job["key"], seed) for job, seed in tasks]), default=plain)+"\n")
        run.stdin.flush()
        for got in lines(run):
            if "end" in got:
                whole = True
                return
            name, row = wanted.pop((got.get("key"), got.get("seed")), None), got.get("row") or {}
            if name is not None and row.get("run") == name and row.get("seed") == got["seed"]:
                yield row
    except (OSError, ValueError):
        return
    finally:
        if not whole:    # something is left in the line, or it broke: the next question gets a new one
            leave(place["name"])


def answer(trial, pool, inp=None, out=None):
    """The other side: reads one packet after the other, works out every trial, and writes each row as soon as it is there."""
    inp, out = inp or sys.stdin, out or sys.stdout
    print(json.dumps(dict(versions=program())), file=out, flush=True)
    for line in inp:
        got = json.loads(line)
        tasks = [(got["jobs"][k], seed) for k, seed in got["tasks"]]
        for (k, seed), row in zip(got["tasks"], pool.imap(trial, tasks)):
            print(json.dumps(dict(key=k, seed=seed, row=row)), file=out, flush=True)
        print(json.dumps(dict(end=len(tasks))), file=out, flush=True)


def _diff(x, y):
    """Largest relative difference between two nested trial values, or a reason they cannot be compared."""
    if x is None or y is None:
        return 0. if x is y else "one side is missing a value"
    if isinstance(x, dict) and isinstance(y, dict):
        if set(x) != set(y):
            return "keys differ"
        worst = 0.
        for k in x:
            d = _diff(x[k], y[k])
            if isinstance(d, str):
                return f"{k}: {d}"
            worst = max(worst, d)
        return worst
    if isinstance(x, list) and isinstance(y, list):
        if len(x) != len(y):
            return "lengths differ"
        worst = 0.
        for a, b in zip(x, y):
            d = _diff(a, b)
            if isinstance(d, str):
                return d
            worst = max(worst, d)
        return worst
    if isinstance(x, (int, float)) and isinstance(y, (int, float)) and not isinstance(x, bool) and not isinstance(y, bool):
        if not (math.isfinite(x) and math.isfinite(y)):
            return 0. if (not math.isnan(x) and not math.isnan(y) and x == y) else "non-finite value"
        return abs(x-y)/max(1., abs(x))
    return 0. if x == y else "values differ"


def alike(a, b):
    """The largest difference of two rows, or why they cannot be compared."""
    keys_a = {k for k in a if k != "scorer"}
    keys_b = {k for k in b if k != "scorer"}
    if "failed" in a or "failed" in b or keys_a != keys_b:
        return "one of the two failed"
    worst = 0.
    for k in keys_a:
        if k in ("run", "seed"):
            if a[k] != b[k]:
                return f"{k} differs"
        else:
            d = _diff(a[k], b[k])
            if isinstance(d, str):
                return f"{k} {d}"
            worst = max(worst, d)
    return worst


def turn(say, beside=True):
    """Waits for a computer on which no other star works out its odds. The others first: this one also measures. Gives the lock and the computer, which is None for this one.
    Who came first goes first: each waits with a ticket that it holds locked, and a ticket that nobody holds belongs to a program that is gone. Without that one star waited 40 minutes while others passed it."""
    begin, told = time.time(), False
    queue = Path(tempfile.gettempdir())/f"autolab-odds-{os.getuid()}-queue"
    queue.mkdir(exist_ok=True)
    mine = queue/f"{begin:017.3f}-{os.getpid()}-{threading.get_ident()}"
    ticket = open(mine, "w")
    fcntl.flock(ticket, fcntl.LOCK_EX)
    try:
        while not first(queue, mine):
            told = True
            time.sleep(1)
        return place_for(say, beside, begin, told)
    finally:
        mine.unlink(missing_ok=True)
        ticket.close()


def first(queue, mine):
    """Does nobody wait who came earlier?"""
    for p in sorted(queue.iterdir()):
        if p.name >= mine.name:
            return True
        try:
            with open(p) as f:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
                p.unlink(missing_ok=True)
        except FileNotFoundError:
            continue
        except OSError:
            return False
    return True


def place_for(say, beside, begin, told):
    while True:
        places = [*(ready() if beside else []), None]
        for place in places:
            f = open(Path(tempfile.gettempdir())/f"autolab-odds-{os.getuid()}{'-'+place['name'] if place else ''}", "w")
            try:
                fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            except OSError:
                f.close()
                continue
            if told:
                say(f"waited {time.time()-begin:.0f} s for the odds of another star")
            return f, place
        told = True
        time.sleep(2)


def rests(name, why):
    """A computer that broke off is left alone for a while."""
    rows = book()
    if name in rows:
        rows[name].update(rests_until=time.time()+REST, last_trouble=why)
        save(rows)


def check(name, record, trials=4):
    """The same trials here and there."""
    import fpp
    rows = book()
    need(name in rows, f"no computer {name} is known")
    jobs = fpp.samples(Path(record))
    tasks = [(job, seed) for job in jobs for seed in range(1, trials+1)]
    begin = time.time()
    there = {(r["run"], r["seed"]): r for r in ask(dict(rows[name], name=name), tasks)}
    took = time.time()-begin
    need(there, "it gave no answer, or it has another program or other packages")
    need(len(there) == len(tasks), f"it answered {len(there)} of {len(tasks)} trials")
    with fpp._pool(min(len(tasks), 8)) as pool:
        here = {(r["run"], r["seed"]): r for r in pool.imap(fpp.trial, tasks)}
    worst = [alike(here[k], there[k]) for k in here]
    bad = [w for w in worst if not isinstance(w, float) or w > ALIKE]
    need(not bad, f"{len(bad)} of {len(tasks)} trials differ, the first: {bad[0] if bad else ''}")
    rows = book()
    rows[name].update(proved=program(), proved_with=f"{len(tasks)} trials of {Path(record).name}, largest difference {max(worst):.1g}", seconds=round(took, 1), rests_until=0)
    save(rows)
    return len(tasks), max(worst), took


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("what", choices=("list", "add", "check", "forget"))
    ap.add_argument("name", nargs="?")
    ap.add_argument("rest", nargs=argparse.REMAINDER)
    a = ap.parse_args()
    try:
        rows = book()
        if a.what == "list":
            may = {r["name"] for r in ready()}
            for n, r in rows.items():
                print(f"{n:16} {'may work' if n in may else 'rests' if r.get('proved') == program() else 'has to be checked':18} {r.get('proved_with', '')} {r.get('last_trouble', '')}")
            print(f"{len(rows)} computers beside this one")
        elif a.what == "add":
            need(a.name and a.rest, "a name and a command are needed")
            rows[a.name] = dict(command=a.rest)
            save(rows)
        elif a.what == "forget":
            need(rows.pop(a.name, None), f"no computer {a.name} is known")
            save(rows)
        else:
            need(a.rest, "a record with a measured planet is needed: tools/afar check NAME RECORD")
            n, worst, took = check(a.name, a.rest[0])
            print(f"SAME: {n} trials, largest difference {worst:.1g}, {took:.0f} s there")
        return 0
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
