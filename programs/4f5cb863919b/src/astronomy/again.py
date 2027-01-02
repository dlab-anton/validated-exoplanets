"""Does a repository say what its own data say? Anybody can ask, with nothing but Python and without a network.

  tools/again REPOSITORY      the folder that tools/short made, or a copy of it from GitHub

It works out again what can be worked out from the files alone, and compares:
  files      every checksum, and no file more or less
  fit        middle and errors of each fitted value, from its samples
  chance     the false-positive probability of every run, from its single trials
  rules      the verdict, from the measurements, by the fixed rules
  outcome    result.json, from the record
  program    every program of the repository, from the commit of the CLI that it names (only where the CLI with its history is at hand)
  text       every number of the paper and of the first page, from the place in the record that it names. The folder of a star in a repository of findings has no paper: there the page, the pictures and the
             tables are drawn once more from the record and have to be the same, letter by letter
A part that could not be checked says so and is no pass.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import re
import statistics
import subprocess
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import draft
import short
import verdict

GOOD, BAD, OPEN = "SAME", "DIFFERENT", "NOT CHECKED"
LIST_GONE = re.compile(r"cannot judge: (\w+/[\w.]+) is missing")    # answer.missing about a list of this computer (folder/file). A file of the record has no folder in its name, and without it the record itself is at fault
NOT_HERE = "cannot be checked here"
COLUMNS = dict(period_d="period", epoch_bjd="epoch", radius_ratio="radius_ratio", impact_parameter="impact_parameter", orbit_over_star="orbit_over_star", duration_h="duration", depth_ppm="depth")
PLANETS = verdict.PLANET_SCENARIOS
OWN = verdict.OWN_SCENARIOS
SHARES = verdict.SHARES
COMPANION = verdict.COMPANION


def table(path):
    with Path(path).open(newline="") as f:
        return list(csv.DictReader(f))


def close(a, b, by=1e-5):
    return abs(a-b) <= by*max(abs(a), abs(b))+1e-12


def files(repo):
    want = dict(reversed(x.split("  ", 1)) for x in (repo/"SHA256SUMS.txt").read_text().splitlines())
    have = {str(p.relative_to(repo)) for p in repo.rglob("*") if p.is_file() and ".git" not in p.relative_to(repo).parts and "__pycache__" not in p.parts}-{"SHA256SUMS.txt"}
    wrong = [f"{n} is missing" for n in sorted(set(want)-have)]+[f"{n} is not in the list" for n in sorted(have-set(want))]
    wrong += [f"{n} was changed" for n in sorted(have & set(want)) if hashlib.sha256((repo/n).read_bytes()).hexdigest() != want[n]]
    return len(want), wrong


def fit(record, n):
    path = record/f"planet_{n}_chain.csv"
    if not path.is_file():
        return None if (json.loads((record/f"planet_{n}.json").read_text())["values"].get("period") or {}).get("err_plus") else (0, [])    # too weak for a fit, so nothing was fitted
    rows, values, count, wrong = table(path), json.loads((record/f"planet_{n}.json").read_text())["values"], 0, []
    if not rows:
        return None
    for column, name in COLUMNS.items():
        if column in rows[0] and (values.get(name) or {}).get("err_plus"):
            x, v = sorted(float(r[column]) for r in rows), values[name]
            low, mid, high = (x[round(q*(len(x)-1))] for q in (.1587, .5, .8413))
            size = (v["err_plus"]+v["err_minus"])/2
            count += 1
            # The file holds a part of the samples, so its middle moves a little. An error that reaches every period of the dips (measure.py) may be larger than theirs, never smaller.
            own = (high-low)/2
            reaches = (v.get("how") or "").endswith("the error reaches every period of these dips")
            spread = own > 1.1*size if reaches else abs(own-size) > .1*size
            if abs(mid-v["value"]) > .1*min(own, size) or spread:
                wrong.append(f"{name} of signal {n}: the samples give {mid:.8g} with an error of {(high-low)/2:.2g}, the record {v['value']:.8g} with {size:.2g}")
    return count, wrong


left_out = verdict.left_out
share = verdict.trial_share


def chance(record, n):
    odds, wrong, n_trials = verdict.odds_record(record, n)
    if odds is not None:
        return n_trials, []
    if wrong == [f"signal {n}: no odds file"] and json.loads((record/"verdict.json").read_text())["signals"][n]["verdict"] != "UNDECIDED":
        return 0, []    # the light itself showed another cause, or was too weak, and no odds were asked for
    if wrong == [f"signal {n}: trials file is missing — work the odds out again"]:
        return None
    return n_trials, wrong


def _reprinted_rules(record):
    """A reprint changes VERSION for the renderer, but keeps the old rule table."""
    if not of_findings(record.parent):
        return None
    how = json.loads((record/"how.json").read_text())
    edition = how.get("findings_edition")
    if not edition or how.get("supplementary_odds"):
        return None
    import source_sentences
    original = source_sentences.seal(record)
    if not original:
        return None
    need(edition == original["version"] and re.fullmatch("[0-9a-f]{12}", edition), "invalid historical edition")
    programs = record.parents[2]/"programs"/edition
    import findings
    need(not findings.sealed(programs), "the historical programs changed")
    run = subprocess.run([sys.executable, "-IBS", "-c",
                          "import sys,json,pathlib; sys.path.insert(0,sys.argv[1]); import again; "
                          "print(json.dumps(again.rules(pathlib.Path(sys.argv[2]))))",
                          str(programs/"src/astronomy"), str(record)], capture_output=True, text=True, timeout=600)
    need(run.returncode == 0, "could not repeat the historical rules")
    return json.loads(run.stdout)


def rules(record):
    count, wrong = 0, []
    historical = _reprinted_rules(record)
    if historical:
        wrong.extend(historical[1])
    for n, old in json.loads((record/"verdict.json").read_text())["signals"].items():
        given = verdict.inputs(record, n)
        need(not LIST_GONE.search(" ".join(given["odds_why"] or ())), "; ".join(given["odds_why"] or ()))    # without the list these odds count as broken, and the verdict would look wrong
        new = verdict.judge(**given)
        count += len(new["rules"])
        # Only the original program can reproduce the switches of its own
        # rule set. Also check today's verdict and every added rule below.
        if not historical and json.loads(json.dumps(verdict.switched(given, new))) != old.get("switched_off"):
            wrong.append(f"signal {n}: with a piece switched off the rules give something else than the record says")
        if (new.get("odds") or {}).get("giant_mass") != (old.get("odds") or {}).get("giant_mass"):
            wrong.append(f"signal {n}: Gaia mass limit or probabilities differ from the record")
        if new["verdict"] != old["verdict"]:
            wrong.append(f"signal {n}: the rules give {new['verdict']}, the record says {old['verdict']}")
        was = {r["rule"]: r["state"] for r in old["rules"]}
        for r in new["rules"]:
            expected = was.get(r["rule"], verdict.YES if historical else None)
            if expected != r["state"]:
                wrong.append(f"signal {n}, {r['rule']}: {r['state']}, expected {expected}")
    return count, wrong


def of_findings(repo):
    """Is it the folder of a star in a repository of findings (starfolder.py), and not a package with a paper?"""
    return (repo/"record/how.json").is_file()


def drawn_again(repo):
    """What follows from the record, against what stands in the folder."""
    import starfolder
    want = starfolder.drawn(repo)
    strange = [str(p.relative_to(repo)) for p in repo.rglob("*") if p.is_file() and "__pycache__" not in p.parts and not starfolder.allowed(str(p.relative_to(repo)))]
    return len(want), [f"{n} is not what the record gives" for n, text in want.items() if not (repo/n).is_file() or (repo/n).read_bytes() != text.encode()]+[f"{n} is not on the list of what belongs here" for n in strange]


def outcome(repo):
    old = json.loads((repo/"result.json").read_text())
    new = short.result(repo/"record", old.get("title"), old.get("repository"))
    return len(new["signals"]), [] if json.loads(json.dumps(new)) == old else [f"result.json: {k} is not what the record gives" for k in new if json.loads(json.dumps(new[k])) != old.get(k)]


def text(repo):
    """Every passage of the words, with its numbers filled in from the record, has to stand on the first page and in the source of the paper."""
    words, values, wrong, count = json.loads((repo/"record/words.json").read_text()), draft.Values(repo/"record"), [], 0
    flat = lambda x: re.sub(r"\s+", " ", x)
    page, paper = flat((repo/"README.md").read_text()), flat((repo/"paper/paper.tex").read_text())
    fill = lambda x: draft.together(draft.resolve(x, values, wrong, "words.json"))
    parts = [words["finding"], *words["evidence"], *words["open"], *words["checked"], *(x for r in words["table"]["rows"] for x in r)]
    for x in parts+[c for r in (words.get("tests") or {}).get("rows", []) for c in r]+[words["context"], *(r["text"] for r in words["results"])]:
        count += len(re.findall(r"@\{", x))
        new = fill(x)
        if flat(new) not in paper:
            wrong.append(f"not in the paper as the record gives it: {new[:110]}")
        if x in parts and flat(short.simple(new)) not in page:
            wrong.append(f"not on the first page as the record gives it: {short.simple(new)[:110]}")
    return count, wrong


def program(repo):
    """Are these the programs of the CLI? A repository whose own rules were loosened agrees with itself. None if this is a copy without the history of the CLI."""
    root, here = HERE.parents[1], repo/"program"
    if of_findings(repo):    # the programs lie beside the stars, once for each version, and the log of the repository has their checksums (tools/findings check)
        name = (repo/"VERSION").read_text().strip()
        there = repo.parents[1]/"programs"/name
        if not there.is_dir():
            return None
        import findings
        return len((there/"SHA256SUMS.txt").read_text().splitlines()), findings.sealed(there)
    if not (root/".git").exists():
        return None
    made = json.loads((here/"MADE_WITH.json").read_text()) if (here/"MADE_WITH.json").is_file() else {}
    if not made.get("commit"):
        return 0, ["it does not say which version of the CLI made it"]
    if subprocess.run(["git", "-C", str(root), "merge-base", "--is-ancestor", made["commit"], "HEAD"], capture_output=True).returncode:
        return 0, [f"the CLI has no version {made['commit'][:12]} in its history"]
    wrong, own = [], {"README.md", "MADE_WITH.json"}
    names = sorted(str(p.relative_to(here)) for p in here.rglob("*") if p.is_file() and "__pycache__" not in p.parts)
    for n in names:
        text = (here/n).read_bytes()
        good = n in own or (text == short.wrapper(n[6:]).encode() if n.startswith("tools/") else text == short.committed(root, made["commit"], n))
        if not good:
            wrong.append(f"program/{n} is not that of version {made['commit'][:12]}")
    return len(names), wrong


def again(repo):
    repo = Path(repo).resolve()
    record = repo/"record"
    need((repo/"SHA256SUMS.txt").is_file() and record.is_dir(), "this is no repository of tools/short, and no folder of a star from a repository of findings")
    numbers = sorted(json.loads((record/"verdict.json").read_text())["signals"])
    out = []

    def part(name, unit, work):
        try:
            got = work()
        except (ValueError, OSError, KeyError, TypeError) as exc:
            got = None, [f"{type(exc).__name__}: {str(exc)[:160]}"]
        if gone := LIST_GONE.search(" ".join(got[1])) if got else None:
            out.append((name, OPEN, "a list is not here", [f"{NOT_HERE}: list {gone[1]} missing"]))
            return
        out.append((name, OPEN if got is None else BAD if got[1] else GOOD, "its file is not here" if got is None else f"{got[0]} {unit}" if got[0] is not None else "", [] if got is None else got[1]))
    part("files", "files", lambda: files(repo))
    for n in numbers:
        part(f"fit {n}", "fitted values", lambda: fit(record, n))
        part(f"chance {n}", "trials", lambda: chance(record, n))
    part("rules", "rules", lambda: rules(record))
    if of_findings(repo):
        part("text", "files drawn once more", lambda: drawn_again(repo))
    else:
        part("outcome", "signals", lambda: outcome(repo))
        part("text", "numbers", lambda: text(repo))
    part("program", "programs", lambda: program(repo))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("repository", type=Path)
    ap.add_argument("--out", type=Path, help="write the outcome there as well")
    a = ap.parse_args()
    try:
        out = again(a.repository)
    except (ValueError, OSError, KeyError) as exc:
        print("HOLD", exc)
        return 2
    for name, state, much, wrong in out:
        print(f"{name:12} {state:12} {much}")
        for x in list(dict.fromkeys(wrong))[:12]:
            print("    "+x)
    if a.out:
        a.out.write_text(json.dumps({n: dict(state=s, checked=m, wrong=w) for n, s, m, w in out}, indent=1)+"\n")
    return int(any(s != GOOD and not (n == "program" and s == OPEN) for n, s, _, _ in out))    # a copy from GitHub has not the history of the CLI, and says so


if __name__ == "__main__":
    raise SystemExit(main())
