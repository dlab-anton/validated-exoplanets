"""Lets rented computers do whole stars: they fetch from the archives, measure, work out the odds and judge. Only what is worth keeping comes home, a fortieth of the raw data, and the papers are made here.

Why: on 25 December 2026 one file of the archive in Baltimore came to a desk in Thailand with half a megabyte a second and to a rented computer in Helsinki with sixteen. Towards that computer the desk could send
only a tenth of a megabyte a second. So nothing large may go there: it makes its own Pythons and its own library of lists, from the archives.

  tools/away add NAME USER@HOST            a computer that ssh reaches without a password
  tools/away ready NAME [--from OTHER]     sends the programs, makes the Pythons, brings the lists up to date (the first time for an hour or more, or minutes if another rented computer hands them over)
  tools/away run LIST.csv FOLDER --on NAME [NAME ...] [--lean]    shares the stars out and starts
  tools/away home FOLDER [--wait]          brings the finished stars, and with --wait goes on until all are here
  tools/away list                          who is there, and what runs

Nothing here rents or ends a computer. Whoever rents it says what it costs and gets a yes first, and makes sure that it ends by itself. If it does so when it looks idle, put a script `alive` into its folder autolab-away that
tells it otherwise. It is called every two minutes while stars are worked on, and not after that."""
import argparse
import csv
import datetime
import fcntl
import io
import json
import os
from pathlib import Path
import re
import shlex
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import many
import own
import pipe as pp

TOP = HERE.parents[1]
BOOK = Path(os.environ.get("AUTOLAB_AWAY") or TOP/".local/away.json")
THERE = "autolab-away"    # the folder there, below the home of that user
SENT = ("src/astronomy", "src/autolab", "tools", "autolab", "RECORD.md", "PUBLIC.md")
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=30", "-o", "ServerAliveInterval=30"]
DONE = ("DECIDED", "JUDGED", "SETTLED", "NO PAPER", "STOPPED", "BROKEN")
CORES = 5    # for each lane: one star at a time uses them for the fit and for the odds


def book():
    return json.loads(BOOK.read_text()) if BOOK.is_file() else {}


def save(rows):
    BOOK.parent.mkdir(parents=True, exist_ok=True)
    part = BOOK.with_suffix(".part")
    part.write_text(json.dumps(rows, indent=1)+"\n")
    part.replace(BOOK)


def enter(name, **what):
    """One entry of the book, by one program at a time. Three computers made ready side by side once wiped out what the others had written."""
    BOOK.parent.mkdir(parents=True, exist_ok=True)
    with open(BOOK.with_suffix(".lock"), "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        rows = book()
        rows[name] = dict(rows.get(name, {}), **what)
        save(rows)


def at(name, script, call=subprocess.run, give=None, limit=600, check=True):
    """Runs a script there. What it needs to know in secret goes in by its input and stands in no file and no list of processes."""
    rows = book()
    need(name in rows, f"no computer {name}: tools/away add")
    got = call([*SSH, rows[name]["ssh"], script], input=give, capture_output=True, timeout=limit)
    said = got.stdout.decode("utf-8", "replace") if isinstance(got.stdout, bytes) else got.stdout
    err = (got.stderr.decode("utf-8", "replace") if isinstance(got.stderr, bytes) else got.stderr or "").strip()
    need(not check or got.returncode == 0, f"{name}: {pp.ended_why(got.returncode, err)}")
    return said


def version(call=subprocess.run):
    """The programs as they are committed. What is not committed is not sent, for nobody could say later what ran."""
    git = lambda *a: call(["git", "-C", str(TOP), *a], capture_output=True).stdout.decode().strip()
    dirty = git("status", "--porcelain", "--", *SENT)
    need(not dirty, f"commit first, these programs are not: {', '.join(l[3:] for l in dirty.splitlines()[:4])}")
    return git("rev-parse", "HEAD")


def hand_over(name, other, say=print, call=subprocess.run):
    """The library goes from one rented computer to the next, and not over the line of this desk. The key for that is made there, opens only the new one, and ends with them."""
    rows = book()
    need(name != other and rows.get(other, {}).get("ready"), f"{other} has no library: tools/away ready {other}")
    key_ = at(other, "exec 9> ~/.ssh/autolab_away.lock; flock 9; test -f ~/.ssh/autolab_away.pub || ssh-keygen -q -t ed25519 -N '' -C autolab-away -f ~/.ssh/autolab_away; cat ~/.ssh/autolab_away.pub", call).strip()
    need(re.fullmatch(r"ssh-ed25519 [A-Za-z0-9+/=]+ autolab-away", key_), f"{other} made no key")
    at(name, f"mkdir -p -m 700 ~/.ssh && touch ~/.ssh/authorized_keys && grep -qF '{key_}' ~/.ssh/authorized_keys || echo '{key_}' >> ~/.ssh/authorized_keys; mkdir -p {THERE}/cli/.local/prior", call)
    begin = time.monotonic()
    # what each one knows about the archives is its own: they see another address
    at(other, f"rsync -a --exclude=hosts --exclude=known.json --exclude='new*.sqlite' -e 'ssh -i ~/.ssh/autolab_away -o BatchMode=yes -o StrictHostKeyChecking=accept-new' {THERE}/cli/.local/prior/ {rows[name]['ssh']}:{THERE}/cli/.local/prior/", call, limit=7200)
    say(f"{name}: the library came from {other} in {(time.monotonic()-begin)/60:.0f} minutes")


def ready(name, say=print, call=subprocess.run, other=None):
    v = version(call)
    if other:
        hand_over(name, other, say, call)
    pack = call(["git", "-C", str(TOP), "archive", "--format=tar.gz", v, *SENT], capture_output=True).stdout
    at(name, f"mkdir -p {THERE}/cli && cd {THERE}/cli && rm -rf src tools && tar xz && echo {v} > VERSION", call, pack)
    say(f"{name}: programs of {v[:7]} are there")
    lacks = [w for w in at(name, "for w in python3 git rsync tar gcc; do command -v $w >/dev/null || echo $w; done; python3 -c 'import sys; print(\"\" if sys.version_info >= (3, 12) else \"python3.12\")'", call).split() if w]
    need(not lacks, f"{name} lacks {', '.join(lacks)}")
    # Both steps take long, so they go on there when the line breaks, and are asked about.
    at(name, f"cd {THERE}/cli && (test -f ../ready.pid && kill -0 $(cat ../ready.pid) 2>/dev/null) || (rm -f ../ready.done; nohup sh -c './tools/setup --pythons; ./tools/archives --check; if test $? = 1; then echo 1 > ../ready.done; else ./tools/prior --refresh; echo $? > ../ready.done; fi' > ../ready.log 2>&1 < /dev/null & echo $! > ../ready.pid)", call)
    while not (end := at(name, f"cat {THERE}/ready.done 2>/dev/null || true", call).strip()):
        time.sleep(30)
    last = at(name, f"tail -n 4 {THERE}/ready.log", call).strip()
    need(int(at(name, f"grep -c '^ready   Python' {THERE}/ready.log || true", call)) == 2, f"{name} has not both Pythons: {THERE}/ready.log there")    # a name for papers and what sets them are missing there too, and nobody needs them
    need(end in ("0", "2"), f"{name} is not ready: {last}")    # 2: a list that nobody needs did not come
    enter(name, version=v, ready=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), cores=int(at(name, "nproc", call)))
    say(f"{name}: ready. {last.splitlines()[-1] if last else ''}")


def shares(names, rows):
    """The stars over the lanes of all computers, one by one, so that long and short ones mix. {computer: [[star, ...], ...]}"""
    lanes = [(n, k) for n, r in rows.items() for k in range(max(1, r.get("cores", CORES)//CORES))]
    lanes.sort(key=lambda x: x[1])
    out = {n: [[] for _ in range(max(1, r.get("cores", CORES)//CORES))] for n, r in rows.items()}
    for i, star in enumerate(names):
        n, k = lanes[i % len(lanes)]
        out[n][k].append(star)
    return {n: [l for l in some if l] for n, some in out.items()}


def key():
    """The key for OpenAlex, from the environment or from the file that the settings name. It goes over by the input of the program there, and is written down nowhere."""
    if os.environ.get("OPENALEX_API_KEY"):
        return os.environ["OPENALEX_API_KEY"]
    path = own.settings().get("keys")
    text = Path(path).expanduser().read_text() if path and Path(path).expanduser().is_file() else ""
    found = re.findall(r"(?m)^(?:export )?OPENALEX_API_KEY=(.*)$", text)
    return found[-1].strip().strip("\"'") if found else ""


def run(names, folder, on, say=print, call=subprocess.run, lean=False):
    v, rows = version(call), book()
    for n in on:
        need(rows.get(n, {}).get("version") == v, f"{n} has other programs than this computer: tools/away ready {n}")
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    id_ = f"{re.sub(r'[^A-Za-z0-9]+', '-', folder.resolve().name)}-{datetime.datetime.now():%m%d-%H%M%S}"
    told = json.loads((folder/"away.json").read_text()) if (folder/"away.json").is_file() else []
    slim = ' --lean' if lean else ''
    for n, lanes in shares(names, {n: rows[n] for n in on}).items():
        for k, some in enumerate(lanes):
            sheet = io.StringIO()
            csv.writer(sheet, lineterminator="\n").writerows([["signal"], *([s] for s in some)])
            at(n, f"mkdir -p {THERE}/runs/{id_} && cat > {THERE}/runs/{id_}/lane_{k}.csv", call, sheet.getvalue().encode())
            # the key is read from the input into the environment of this one program
            at(n, f"cd {THERE}/cli && IFS= read -r OPENALEX_API_KEY; export OPENALEX_API_KEY; R=../runs/{id_}; nohup ./tools/many --even-so --judge --tidy{slim} $R/lane_{k}.csv $R/stars > $R/lane_{k}.out 2>&1 < /dev/null & echo started", call, (key()+"\n").encode())
        # a computer that ends itself when nobody seems to need it would end in the middle: as long as stars are worked on, its own script `alive` says so every two minutes
        at(n, f"cd {THERE} && test -x alive && (nohup sh -c 'while pgrep -f \"[r]uns/{id_}/lane_\" > /dev/null; do ./alive; sleep 120; done' > /dev/null 2>&1 < /dev/null &); true", call)
        told.append(dict(id=id_, computer=n, version=v, stars=[s for l in lanes for s in l], lanes=len(lanes), at=datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), home=[]))
        say(f"{n}: {sum(map(len, lanes))} stars in {len(lanes)} lanes")
    (folder/"away.json").write_text(json.dumps(told, indent=1)+"\n")
    return id_


def finished(text):
    """The stars of which a lane says how they ended. A star that waits for an archive is not finished."""
    out = {}
    for line in text.splitlines():
        m = re.match(rf"(\S.*?)\s+({'|'.join(DONE)}) · (.*)$", line)
        if m:
            out[m[1].strip()] = (m[2], m[3])
    return out


def home(folder, say=print, call=subprocess.run):
    """Brings every star that is finished and not here. Returns how many are still out."""
    folder = Path(folder)
    p = folder/"away.json"
    need(p.is_file(), "nothing was sent away from this folder")
    told, out = json.loads(p.read_text()), 0
    for r in told:
        left = [s for s in r["stars"] if s not in r["home"]]
        if not left:
            continue
        try:
            done = finished(at(r["computer"], f"cat {THERE}/runs/{r['id']}/lane_*.out", call))
        except (ValueError, subprocess.TimeoutExpired) as exc:
            say(f"{r['computer']} does not answer: {exc}")
            out += len(left)
            continue
        for s in left:
            if s not in done:
                continue
            here = many.place(folder, s)
            got = call(["rsync", "-az", "--partial", "-e", shlex.join(SSH), "--exclude=*.fits", "--exclude=*.fits.gz", "--exclude=*.part", "--exclude=.lock", f"{book()[r['computer']]['ssh']}:{THERE}/runs/{r['id']}/stars/{here.name}/", f"{here}/"], capture_output=True, timeout=1800)
            if got.returncode == 0:
                r["home"].append(s)
                say(f"{s:12} {done[s][0]} · {done[s][1]}")
                p.write_text(json.dumps(told, indent=1)+"\n")
            else:
                say(f"{s:12} did not come home, it is tried again")
        out += sum(s not in r["home"] for s in r["stars"])
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    sub = ap.add_subparsers(dest="do", required=True)
    a = sub.add_parser("add")
    a.add_argument("name"), a.add_argument("ssh")
    d = sub.add_parser("ready")
    d.add_argument("name"), d.add_argument("--from", dest="other", metavar="OTHER", help="a computer that is ready and hands its library over")
    r = sub.add_parser("run")
    r.add_argument("list", type=Path), r.add_argument("folder", type=Path), r.add_argument("--on", nargs="+", required=True), r.add_argument("--most", type=int), r.add_argument("--lean", action="store_true", help="only the verdicts are asked for, and no paper will follow")
    h = sub.add_parser("home")
    h.add_argument("folder", type=Path), h.add_argument("--wait", action="store_true")
    sub.add_parser("list")
    a = ap.parse_args()
    try:
        if a.do == "add":
            need(re.fullmatch(r"[\w-]+", a.name) and re.fullmatch(r"[\w.@:-]+", a.ssh), "a plain name, and an address like user@host")
            enter(a.name, ssh=a.ssh)
            print(at(a.name, "uname -sm; nproc; df -h ~ | tail -1").strip())
        elif a.do == "ready":
            ready(a.name, other=a.other)
        elif a.do == "run":
            run(many.stars(a.list, a.most), a.folder, a.on, lean=a.lean)
        elif a.do == "home":
            while (left := home(a.folder)) and a.wait:
                time.sleep(120)
            print(f"{left} stars are still away" if left else "all stars are home. tools/many LIST FOLDER --even-so makes the papers, without any new measurement")
        else:
            for n, r in book().items():
                print(f"{n:12} {r['ssh']:28} programs {str(r.get('version'))[:7]}  ready {r.get('ready', 'not yet')}")
        return 0
    except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
