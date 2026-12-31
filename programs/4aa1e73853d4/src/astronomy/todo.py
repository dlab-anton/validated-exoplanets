"""What is still open? Read from the records themselves, so nothing has to be remembered and nothing can be forgotten when the work changes hands.

  tools/todo FOLDER [FOLDER ...]      every record below these folders, grouped by what is missing
  tools/todo FOLDER --stars           with the stars of each item
  tools/todo FOLDER --go              asks the silent archives again, star by star, and works out anew what depends on them

Five kinds: what went wrong, what is not finished, what does not look right and somebody has to look at (tools/issues), what the programs can do as soon as an archive answers, and what only a person can do.
"""
import argparse
import collections
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import archives
import issues
import pipe as pp
import verdict

LATER, PERSON, BROKEN, WORK, SEE = "when it answers", "a person", "went wrong", "in work", "a look"
WHAT = {"spectra": "the catalogues of spectra at VizieR (APOGEE, GALAH, LAMOST, CKS)", "dust_3d": "the map of the dust in three dimensions (Green et al. 2019)"}


def item(kind, what, why="", stops=False):
    return dict(kind=kind, what=what, why=re.sub(r"\s+", " ", str(why))[:140], stops=stops)


def open_items(record):
    """Everything that is open for one star. `stops` says that a planet cannot be validated or a paper not be released before it is done."""
    record, out = Path(record), []
    for part, why in (verdict.open_parts(record) or {}).items():
        out.append(item(LATER, WHAT.get(part, f"the question {part}"), why, True))
    for part, why in verdict.spare_parts(record).items():
        out.append(item(LATER, WHAT.get(part, f"the question {part}"), why))
    for s in verdict.silent_sources(verdict.read(record/"prior.json")):
        out.append(item(LATER, f"earlier work: {s['name']}", s.get("reason"), bool(s.get("must", True)) and s["archive"] not in verdict.SPECTRA))
    timed_out = []
    for key, s in pp.state(record).items():
        if s["state"] == "FAILED":
            out.append(item(LATER if re.search(r"not reached|did not answer|gave no|timeout|HTTP [45]|URLError|name resolution", s.get("why") or "") else BROKEN, f"the step {key.split()[0]}", s.get("why"), True))
        elif s["state"] == "NOT DONE" and s.get("why") == pp.TIMED_OUT:
            timed_out.append(key)
            out.append(item(PERSON, f"the step {key.split()[0]} timed out", s.get("why"), True))
    if not (record/"verdict.json").is_file() and not timed_out:
        done = [k for k, s in pp.state(record).items() if s["state"] == "DONE"]
        out.append(item(WORK, "not worked through yet", f"{len(done)} steps are done", True))
    words = verdict.read(record/"words.json") or {}
    if words:
        if not words.get("author_checked"):
            out.append(item(PERSON, "what the author has checked", "author_checked in words.json is empty", True))
        if "/OWNER/" in str(words.get("repository") or "/OWNER/"):
            out.append(item(PERSON, "the address of the repository", "nobody has said where it will stand", True))
    old = verdict.read(record/"again.json")
    if old and any(p["state"] == "DIFFERENT" for p in old.values()):
        out.append(item(BROKEN, "the self-check of the package", ", ".join(n for n, p in old.items() if p["state"] == "DIFFERENT"), True))
    out += [item(SEE, i["kind"], i["what"], True) for i in issues.open_ones(record) if not i["kind"].startswith("steps")]
    if words and not (record/"twice.json").is_file():
        out.append(item(PERSON, "the independent repeat (tools/twice)", "before a release", True))
    return out


def records(folders):
    found = []
    for f in map(Path, folders):
        need(f.is_dir(), f"{f} is no folder")
        found += [f] if (f/"star.txt").is_file() else sorted(p.parent for p in f.glob("*/star.txt"))
    need(found, "no record is there")
    return found


def grouped(some):
    """{(kind, what): stars, reasons, whether it stops something}. The most frequent first."""
    out = {}
    for star, items in some.items():
        for i in items:
            g = out.setdefault((i["kind"], i["what"]), dict(stars=[], why=collections.Counter(), stops=False))
            g["stars"].append(star), g["why"].update([i["why"]] if i["why"] else [])
            g["stops"] |= i["stops"]
    return dict(sorted(out.items(), key=lambda x: ([BROKEN, WORK, SEE, LATER, PERSON].index(x[0][0]), not x[1]["stops"], -len(x[1]["stars"]))))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("folders", type=Path, nargs="+")
    ap.add_argument("--stars", action="store_true")
    ap.add_argument("--go", action="store_true")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    try:
        places = records(a.folders)
        some = {(p/"star.txt").read_text().strip(): open_items(p) for p in places}
        if a.json:
            print(json.dumps(some, indent=1))
            return 0
        head = {BROKEN: "WENT WRONG", WORK: "NOT FINISHED (tools/many or tools/pipe goes on with it)", SEE: "SOMEBODY HAS TO LOOK, AND AN AGENT CAN (tools/issues FOLDER --open)", LATER: "THE PROGRAMS DO IT WHEN THE ARCHIVE ANSWERS (tools/todo --go)", PERSON: "NEEDS A PERSON OR AN ORDER"}
        last = None
        for (kind, what), g in grouped(some).items():
            if kind != last:
                print(("\n" if last else "")+head[kind])
                last = kind
            print(f"  {len(g['stars']):4} stars  {'must ' if g['stops'] else 'spare'}  {what}"+(f" · {g['why'].most_common(1)[0][0]}" if g["why"] else ""))
            if a.stars:
                print("              "+", ".join(g["stars"]))
        print(f"\n{len(some)} records, {sum(not any(i['stops'] for i in x) for x in some.values())} with nothing that stops them")
        shut = [(n, s, w) for n, s, w in archives.lately() if s in ("silent", "refuses")]
        if shut:    # waiting does not help there. Somebody has to look: a login, a new address, an archive that was closed
            print("\nARCHIVES THAT GIVE NO ANSWER (tools/archives --ask looks at their front pages)")
            for name, state, why in shut:
                print(f"  {state:7} {name} · {why}")
        if a.go:
            for p in places:
                items = open_items(p)
                if any(i["kind"] in (LATER, WORK) for i in items) and not any(i["what"].endswith(" timed out") for i in items):
                    star = (p/"star.txt").read_text().strip()
                    print(f"{star:14} {' · '.join(map(str, pp.pipe(star, p, even_so=(p/'paper').is_dir(), again=('prior',) if any(i['what'].startswith('earlier work') for i in items) else (), say=lambda x: None)))}", flush=True)
        return 0
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
