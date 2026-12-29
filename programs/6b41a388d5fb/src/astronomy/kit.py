"""What every judge would work out anew, made once by programs. No model takes part.

  tools/kit PACKAGE FOLDER       makes the kit. If it is there already for this very package, says so. If it is being made, waits for it

Three judges of one paper spent nearly half of their effort on finding out what is where, and each of them read the same files piece by
piece, looked for a Python that has the packages, and ran the same programs. A judge is needed for what no program can do.

  README.txt     what is here, how large it is, and what the programs found
  paper.txt      the text, lines numbered        pages/ figures/   every page and figure as a picture
  values.txt     the values of the data files with their names, to read        every.tsv   all of them, to search in
  decision.txt   the signed decision of the analysis, in full
  searches.txt   every search the package keeps: what was asked, where, and what came back, in the words of the record
  runs.txt       every false-positive run: its inputs, its trials, the mean and how sure it is
  items.txt      what there is to check: sentences, numbers, sources and strong words, line by line
  sources.txt    the works cited        code.txt   what each script does, and which Python can run it
  checks.txt     what the checking programs say, in full in checks/
  again/         the measurement and the false-positive runs, each to be started again in one line

It says what is there, and never what to think of it. A kit is the same for every judge, so nobody learns from it what another one found.
"""
import argparse
import ast
from concurrent.futures import ThreadPoolExecutor
import collections
import contextlib
import csv
import datetime
import fcntl
import hashlib
import json
import os
from pathlib import Path
import random
import re
import shlex
import shutil
import sqlite3
import statistics
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import pipe as pp
import dossier

PROJECT = Path.home()/"Projects/exoplanet.md"
CHECKS = (    # name, script, words before the package, what it does
    ("fits", "fit_check.py", (), "are the fitted values what the saved chains give?"),
    ("equations", "equations.py", (), "do the values obey the physics between them?"),
    ("numbers", "numbers_check.py", (), "is every printed number in a file of the package? UNTRACED: in none, so it was worked out or looked up"),
    ("facts", "facts.py", ("check",), "does each cited equation, table or section hold what it is cited for? Only places that were read twice are known"),
    ("references", "references.py", (), "does each reference carry what its live record says?"),
    ("catalogs", "catalogs.py", (), "is each Gaia and TIC value what the live catalogue has?"),
    ("listed", "listed.py", ("check",), "do lists of candidates have this star?"),
    ("queries", "queries.py", (), "did a search that failed end up as a search without a match?"),
    ("rules", "rules.py", (), "does the analysis keep the rules of earlier mistakes?"),
    ("replay", "replay.py", (), "does the package unpack, build, run and verify, without network?"))
FINE = re.compile(r"\s+(?:OK|PROVED|PLAIN|HOLDS|TRACED|FOLLOWS)\b")
HASH = re.compile(r"(?i)sha256|md5|digest|checksum|traceback|request_key|pin$|commit$")
STRONG = r"confirm|exclud|rule[sd]? out|show[sn]?\b|prove|demonstrat|establish|first\b|best\b|only\b|never|\bnone\b|\bno\b|cannot|must\b|every|\ball\b"
# How a module is called where its package has another name.
CALLED = dict(yaml="PyYAML", PIL="pillow", sklearn="scikit-learn", batman="batman-package")


def sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def package(bundle):
    """The one manuscript, its PDF, and one number that changes with any file of the package."""
    texs = [p for p in sorted(bundle.glob("*.tex")) if "\\begin{document}" in p.read_text(errors="replace")]
    need(len(texs) == 1, f"needs exactly one manuscript, found {len(texs)}")
    pdfs = sorted(bundle.glob("*.pdf"))
    need(len(pdfs) == 1, f"needs exactly one PDF beside the manuscript, found {len(pdfs)}")
    h = hashlib.sha256()
    for p in sorted(p for p in bundle.rglob("*") if p.is_file()):
        h.update(f"{p.relative_to(bundle)} {sha(p)}\n".encode())
    return texs[0], pdfs[0], h.hexdigest()


def started(command, seconds):
    """One slow or broken program must not cost the whole kit."""
    try:
        return subprocess.run(command, capture_output=True, text=True, timeout=seconds)
    except subprocess.TimeoutExpired:
        return subprocess.CompletedProcess(command, 124, "", f"it did not end within {seconds/60:.0f} minutes\n")


# Which Python has what

def pythons(home, deep=9):
    """Every virtual environment below the home folder with the packages it has. Nothing is started, only folders are read."""
    out, base = [], len(Path(home).parts)
    for at, folders, files in os.walk(home):
        if "pyvenv.cfg" in files:
            folders[:] = []
            at = Path(at)
            has = {}
            for d in at.glob("lib/python3*/site-packages/*.dist-info"):
                name, _, version = d.name.removesuffix(".dist-info").rpartition("-")
                has[name.lower().replace("_", "-")] = version
            exe = at/"bin/python3"
            if has and os.access(exe, os.X_OK):
                version = re.search(r"(?m)^version(?:_info)?\s*=\s*([0-9]+\.[0-9]+(?:\.[0-9]+)?)", (at/"pyvenv.cfg").read_text(errors="replace"))
                out.append((str(exe), version[1] if version else "?", has))
        elif len(Path(at).parts)-base >= deep:
            folders[:] = []
        else:
            folders[:] = [f for f in folders if f not in ("node_modules", ".git", "__pycache__", ".cache")]
    return out


def imports(path):
    """The modules a script needs that are neither its neighbours nor part of Python."""
    try:
        tree = ast.parse(path.read_text(errors="replace"))
    except SyntaxError:
        return set()
    # What is imported only if it is there, the script can do without.
    spare = {id(x) for t in ast.walk(tree) if isinstance(t, (ast.Try, ast.If)) for b in t.body for x in ast.walk(b)}
    nodes = [n for n in ast.walk(tree) if id(n) not in spare]
    names = {a.name.split(".")[0] for n in nodes if isinstance(n, ast.Import) for a in n.names}
    names |= {n.module.split(".")[0] for n in nodes if isinstance(n, ast.ImportFrom) and n.module and not n.level}
    return {n for n in names if n not in sys.stdlib_module_names and not (path.parent/f"{n}.py").exists()}


def fits(names, some, versions=()):
    """Of these environments the one with all the packages. The closer to the versions of the first run, the better."""
    want = {CALLED.get(n, n).lower().replace("_", "-") for n in names}
    good = [e for e in some if want <= set(e[2])]
    same = lambda e: sum((e[1] if k == "python" else e[2].get(k)) == v for k, v in dict(versions).items())
    return max(good, key=lambda e: (same(e), len(e[2]), e[0]), default=None)


def code(bundle, some, project):
    out = []
    for p in sorted(bundle.rglob("*.py")):
        text = p.read_text(errors="replace")
        needs = imports(p)
        ours = {n for n in needs if any((project/"scripts"/d/f"{n}.py").exists() for d in ("", "v24"))}
        e = fits(needs-ours, some)
        out.append(f"== {p.relative_to(bundle)} · {text.count(chr(10))} lines · needs {', '.join(sorted(needs)) or 'nothing'}"
                   + (f" · {', '.join(sorted(ours))}: in {project}/scripts" if ours else "")+(f" · {e[0]}" if e and needs-ours else "" if e else " · no Python here has all of it"))
        try:
            tree = ast.parse(text)
        except SyntaxError:
            out.append("  cannot be read as Python")
            continue
        say = lambda n: " ".join((ast.get_docstring(n) or "").split())
        out += ["  "+say(tree)[:300]] if say(tree) else []
        out += [f"  {n.lineno}: {n.name}({', '.join(a.arg for a in n.args.args)}) {say(n)[:140]}".rstrip() for n in tree.body if isinstance(n, ast.FunctionDef)]
    return "\n".join(out)


# The files

def leaves(x, at=""):
    """Every value of a JSON file with its place, as it is written there."""
    if isinstance(x, dict):
        for k, v in x.items():
            yield from leaves(v, f"{at}/{k}")
    elif isinstance(x, list) and any(isinstance(v, (dict, list)) for v in x):
        for i, v in enumerate(x):
            yield from leaves(v, f"{at}/{i}")
    else:
        yield at, json.dumps(x, ensure_ascii=False)


def every(bundle, most=4e7):
    """All values of all JSON files, one on a line. Too long to read, made to be searched."""
    for p in sorted(bundle.rglob("*.json")):
        if "/authority/" in str(p) or p.stat().st_size > most:
            continue
        try:
            for k, v in leaves(json.loads(p.read_text(errors="replace"))):
                yield f"{p.relative_to(bundle)}\t{k}\t{v[:2000]}"
        except ValueError:
            yield f"{p.relative_to(bundle)}\t\tcannot be read as JSON"


def record(x, at="", wide=260, many=25, line=4000):
    """A record as it was kept: what stands beside each other stays on one line, so an answer is not parted from its question."""
    cut = lambda v: s if len(s := " ".join((f"{v:.9g}" if isinstance(v, float) else str(v)).split())) <= wide else s[:wide]+" …"
    if isinstance(x, list) and all(not isinstance(v, (dict, list)) for v in x):
        return [f"{at}: {cut(', '.join(map(str, x)))}"] if x else [f"{at}: []"]
    if not isinstance(x, (dict, list)):
        return [f"{at}: {cut(x)}"]
    pairs = [(k, v) for k, v in (x.items() if isinstance(x, dict) else enumerate(x)) if not HASH.search(str(k))]
    single = [(k, v) for k, v in pairs if not isinstance(v, (dict, list)) or isinstance(v, list) and len(v) < 9 and all(not isinstance(w, (dict, list)) for w in v)]
    if isinstance(x, dict) and len(single) > 40:
        return [f"{at}: a row of {len(single)} columns, see every.tsv"]
    out = [f"{at or '/'}: "+"; ".join(f"{k}={cut(v)}" for k, v in single)] if single else []
    out = [x if len(x) <= line else x[:line]+" …" for x in out]
    rest = [(k, v) for k, v in pairs if (k, v) not in single]
    for n, (k, v) in enumerate(rest):
        if n == many and isinstance(x, list):
            out.append(f"{at}: … {len(rest)-n} more of these, see every.tsv")
            break
        out += record(v, f"{at}/{k}", wide, many, line)
    return out


SEARCH = re.compile(r"(?i)gate0|step0|prior_art|openalex|skydex|search|literature|archive")


def once(lines):
    """A block that stands in several places of a file is said once, and then only where it was."""
    seen, out, last = {}, [], None
    for x in lines:
        at, _, body = x.partition(": ")
        old = seen.setdefault(body, at) if len(body) > 60 else at
        if old == at:
            out.append(x)
        elif old == last:
            out[-1] += ", so is "+at.rsplit("/", 1)[-1]
        else:
            out.append(f"{at}: the same as {old}")
        last = old if old != at else None
    return out


def searches(bundle, most=70000):
    """Every search in the words of its own record. Nothing is marked: what an answer means is for the judge to say.
    Where the record is long, its long texts and long lists are cut shorter, and it says where."""
    files = [p for p in sorted(bundle.rglob("*.json")) if SEARCH.search(p.name) and p.stat().st_size < 2e7]
    for wide, many, line in ((260, 25, 900), (200, 12, 600), (160, 6, 450), (120, 4, 350), (90, 3, 260)):
        out, seen = [], set()
        for p in files:
            try:
                lines = once(record(json.loads(p.read_text(errors="replace")), "", wide, many, line))
            except ValueError:
                lines = ["cannot be read as JSON"]
            fresh = [x for x in lines if x not in seen]
            seen.update(fresh)
            out += [f"== {p.relative_to(bundle)}"+("" if len(fresh) == len(lines) else ", without what is above already"), *("  "+x for x in fresh)]
        if sum(map(len, out))+len(out) < most:
            break
    n, size = 0, 0
    while n < len(out) and size+len(out[n]) < most:
        size, n = size+len(out[n])+1, n+1
    return "\n".join(out[:n]+([f"… {len(out)-n} more lines, which are only in every.tsv"] if n < len(out) else [])) or "the package keeps no record of a search"


def decision(bundle):
    p = bundle/"release_contract.json"
    return "\n".join(once(record(json.loads(p.read_text()), wide=900))) if p.exists() else "the package has no release_contract.json"


def items(lines):
    """What there is to check, line by line. A list of checks can then name lines instead of copying the paper."""
    out, total, strong = [], collections.Counter(), collections.defaultdict(list)
    for n, x in enumerate(lines, 1):
        count = dict(sentences=len(re.findall(r"[.!?](?:\s|$)", x)), numbers=len(re.findall(r"(?<![A-Za-z_0-9.])[0-9]+(?:\.[0-9]+)?", x)), sources=len(re.findall(r"\[[A-Z][A-Za-z]+[0-9]{4}[^\]]*\]", x)))
        total.update(count)
        if any(count.values()):
            out.append(f"{n}: "+" ".join(f"{v} {k}" for k, v in count.items() if v))
        for w in re.findall(rf"(?i)[A-Za-z]*(?:{STRONG})[a-z]*", x):
            strong[w.lower()].append(n)
    head = [" · ".join(f"{v} {k}" for k, v in total.items()), "", "Strong words and the lines of paper.txt they stand in"]
    return "\n".join(head+[f"  {w}: {', '.join(map(str, dict.fromkeys(v)))}" for w, v in sorted(strong.items(), key=lambda t: -len(t[1]))]+["", "Per line", *out])


# The false-positive runs

def mean_range(v, draws=4000):
    """The mean of the trials and how far it would move with other trials."""
    rng = random.Random(1)
    m = sorted(statistics.fmean(rng.choices(v, k=len(v))) for _ in range(draws))
    return statistics.fmean(v), m[int(.025*draws)], m[int(.975*draws)]


def trials(bundle):
    """label -> [(seed, FPP, NFPP, scenarios, inputs)], for the calculation each label stood for last."""
    out = {}
    for p in sorted(bundle.rglob("*.sqlite")):
        with contextlib.closing(sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
            if not {"trial_slot", "label_history"} <= {r[0] for r in db.execute("SELECT name FROM sqlite_master")}:
                continue
            of = collections.defaultdict(dict)
            for label, c in db.execute("SELECT label, calculation_id FROM label_history ORDER BY id"):
                of[label][c] = None
            rows = collections.defaultdict(list)
            for c, seed, asked, got in db.execute("SELECT calculation_id, seed, request_json, payload_json FROM trial_slot WHERE state='committed' ORDER BY seed"):
                got = json.loads(got)
                sums = collections.Counter()
                for s in got.get("raw", {}).get("scenarios", []):
                    sums[s["scenario"]] += s["prob"]
                rows[c].append((seed, got["fpp"], got["nfpp"], sums, json.loads(asked)))
            for label, ids in of.items():
                sets = [rows[c] for c in ids if rows[c]]
                # The same trials under a new version of the runner are one set.
                sets = [r for n, r in enumerate(sets) if not any({x[:3] for x in r} <= {x[:3] for x in later} for later in sets[n+1:])]
                for n, r in enumerate(sets):
                    out[label+(f" ({n+1} of {len(sets)} sets of inputs)" if len(sets) > 1 else "")] = r
    return out


def runs(bundle):
    all_ = trials(bundle)
    if not all_:
        return "the package keeps no trials of a false-positive run"
    inputs = {k: dict(leaves({x: y for x, y in v[0][4].items() if x != "rng"})) for k, v in all_.items()}
    same = {a for a in set().union(*inputs.values()) if len({p.get(a) for p in inputs.values()}) == 1}
    first = next(iter(inputs.values()))
    out = ["The mean of a run, and in brackets the 95 per cent range of that mean when its trials are drawn again.", "",
           "The same in every run: "+"; ".join(f"{a[1:]}={first[a]}" for a in sorted(same) if not HASH.search(a) and first[a] not in ("null", "[]"))]
    for label, rows in all_.items():
        f, nf = [r[1] for r in rows], [r[2] for r in rows]
        m, lo, hi = mean_range(f)
        mine = inputs[label]
        # What only other runs were given is said too, unless a part or the whole of it stands here.
        own = {a: mine.get(a, "not given") for a in sorted(set().union(*inputs.values())-same) if not a.startswith("/runtime")
               and (a in mine or not any(b.startswith(a+"/") or a.startswith(b+"/") for b in mine))}
        out += ["", f"== {label} · {len(rows)} trials · FPP {m:.4g} ({lo:.4g} to {hi:.4g}) · median {statistics.median(f):.4g} · {min(f):.4g} to {max(f):.4g} · above 0.015: {sum(x > .015 for x in f)} · NFPP {statistics.fmean(nf):.3g}",
                "  not the same in every run: "+("; ".join(f"{a[1:]}={v if not HASH.search(a) or a not in mine else v[1:9]}" for a, v in own.items()) or "nothing"),
                "  mean share of each scenario: "+", ".join(f"{s} {v/len(rows):.3g}" for s, v in sum((r[3] for r in rows), collections.Counter()).most_common() if v/len(rows) > 1e-6),
                "  FPP by seed: "+", ".join(f"{r[0]}={r[1]:.4g}" for r in rows)]
    return "\n".join(out)


AGAIN = '''"""Runs the package's own false-positive calculation again, with the package's own script, inputs and seeds.

  fpp.py                                        the runs there are, and how many trials each has
  fpp.py LABEL --seeds 101-104                  the same trials again. They have to give the saved values to the last digit
  fpp.py LABEL --seeds 5001-5020                new trials of the same run
  fpp.py LABEL --seeds 5001-5020 --change X.py  with one assumption changed. X.py has a function change(target, options, ml):
         target    the scene. target.stars is the table of the stars, the first one is the host
         options   what calc_probs gets: time, flux_0, flux_err_0, P_orb, contrast_curve_file, filt, N, exptime, nsamples ...
         ml        the module triceratops.marginal_likelihoods. The functions that draw from the priors are looked up in it, so each can be replaced there
Every trial becomes a line of --out (default: fpp.jsonl in the folder you are in). It works in a copy and changes nothing in the package.
A file that the script needs and the package does not have is taken from the project's own folders, and that is said.
"""
import argparse, contextlib, copy, io, json, multiprocessing, os, shutil, sqlite3, statistics, subprocess, sys, tempfile, time
from pathlib import Path
from unittest import mock
for v in ("OMP", "OPENBLAS", "MKL", "NUMEXPR", "NUMBA"):
    os.environ[v+"_NUM_THREADS"] = "1"
sys.dont_write_bytecode = True
BUNDLE, PROJECT = Path(%(bundle)r), Path(%(project)r)


def caught(copy_):
    """Starts each script of the package that runs TRICERATOPS, and takes down what it would have run."""
    import numpy as np
    for name, kind in (("int", int), ("float", float), ("bool", bool)):    # older packages ask NumPy for these
        name in np.__dict__ or setattr(np, name, kind)
    sys.path[:0] = [str(PROJECT/"scripts"), str(PROJECT/"scripts/v24")]
    import triceratops_runner_v24 as runner
    found, why, lent = {}, [], []

    def suite(specs, *, base_target, **_):
        for s in specs:
            found[s.label] = (s, base_target)
        return mock.MagicMock()

    def borrowed(path):
        inside = Path(path or "/").resolve()
        if copy_.resolve() not in inside.parents or inside.exists():
            return False
        name = inside.relative_to(copy_.resolve())
        old = sorted(PROJECT.glob(f"waves/*/{name}"), key=lambda p: p.stat().st_mtime)
        if not old:
            return False
        inside.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy(old[-1], inside)
        lent.append(f"{name}, from {old[-1].parent}")
        return True
    for script in sorted(copy_.glob("*.py")):
        text = script.read_text(errors="replace")
        if "run_triceratops_suite(" not in text:
            continue
        with mock.patch.object(runner, "run_triceratops_suite", suite), mock.patch.object(subprocess, "run", lambda *a, **k: mock.MagicMock(returncode=0, stdout="", stderr="")), \\
                mock.patch.object(sys, "argv", [str(script)]), contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            for _ in range(20):
                try:
                    exec(compile(text, str(script), "exec"), {"__file__": str(script), "__name__": "__main__"})
                except FileNotFoundError as exc:
                    if borrowed(exc.filename):
                        continue
                    why.append(f"{script.name}: there is no {Path(exc.filename or '?').name}")
                except (Exception, SystemExit) as exc:    # it goes on with results that this did not make
                    why.append(f"{script.name}: {type(exc).__name__} {exc}"[:200])
                break
    return found, runner, why, lent


def saved():
    out = {}
    for p in BUNDLE.rglob("*.sqlite"):
        db = sqlite3.connect(p.resolve().as_uri()+"?mode=ro&immutable=1", uri=True)
        for label, seed, got in db.execute("SELECT l.label, t.seed, t.payload_json FROM label_history l JOIN trial_slot t USING (calculation_id) WHERE t.state='committed'"):
            out.setdefault(label, {})[seed] = json.loads(got)["fpp"]
    return out


READY = None


def trial(job):
    global READY
    at, label, seed, change = job
    import numpy as np
    if READY is None:
        found, runner, *_ = caught(Path(at))
        spec, base = found[label]
        READY = runner, spec, runner.prepare_target_scene(base, host_overrides=spec.host_overrides, tdepth_input=spec.tdepth_input, aperture=spec.aperture)
    runner, spec, ready = READY
    target, options = copy.deepcopy(ready), dict(spec.calc_probs_kwargs)
    if change:
        import triceratops.marginal_likelihoods as ml
        names = {}
        exec(compile(Path(change).read_text(), change, "exec"), names)
        names["change"](target, options, ml)
    start = time.time()
    np.random.seed(seed)
    with contextlib.redirect_stdout(io.StringIO()):
        target.calc_probs(**options)
    raw = runner._extract_raw_from_target(target, seed)
    share = {}
    for s in raw["scenarios"]:
        share[s["scenario"]] = share.get(s["scenario"], 0)+s["prob"]
    return dict(label=label, seed=seed, change=change, FPP=raw["FPP"], NFPP=raw["NFPP"], seconds=round(time.time()-start, 1), **share)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("label", nargs="?", help="a run, or a part of its name that no other run has")
    ap.add_argument("--seeds", default="", help="101-104 or 101,105")
    ap.add_argument("--change", help="a file with change(target, options, ml)")
    ap.add_argument("--workers", type=int, default=8)
    ap.add_argument("--out", default="fpp.jsonl")
    a = ap.parse_args()
    old = saved()
    with tempfile.TemporaryDirectory() as tmp:
        at = Path(tmp)/"waves"/"package"
        shutil.copytree(BUNDLE, at, ignore=shutil.ignore_patterns("*.zip", "*.pdf"), copy_function=shutil.copy)
        for p in [at, *at.rglob("*")]:
            p.chmod(0o755 if p.is_dir() else 0o644)
        (Path(tmp)/"scripts").symlink_to(PROJECT/"scripts")
        with multiprocessing.get_context("spawn").Pool(1) as pool:    # in a process of its own, which then ends
            labels, why, lent = pool.apply(names, (str(at),))
        if not a.label:
            for x in labels:
                print(f"{x} · {len(old.get(x, {}))} saved trials")
            left = sorted(set(old)-set(labels))
            if left:
                print("The scripts did not get as far as", ", ".join(left)+".", *dict.fromkeys(why), sep="\\n    ")
            for x in lent:
                print("The package lacks", x)
            return 0
        hit = [x for x in labels if a.label == x] or [x for x in labels if a.label in x]
        if len(hit) != 1:
            return print("HOLD name one of:", *labels) or 2
        seeds = [n for part in a.seeds.split(",") for lo, _, hi in [part.partition("-")] for n in range(int(lo), int(hi or lo)+1)] if a.seeds else []
        if not seeds:
            return print("HOLD name the seeds") or 2
        change = str(Path(a.change).resolve()) if a.change else None
        with multiprocessing.get_context("spawn").Pool(min(a.workers, len(seeds))) as pool, open(a.out, "a") as out:
            rows = []
            for r in pool.imap_unordered(trial, [(str(at), hit[0], s, change) for s in seeds]):
                out.write(json.dumps(r)+"\\n")
                out.flush()
                rows.append(r)
    f = [r["FPP"] for r in rows]
    import random
    m = sorted(statistics.fmean(random.Random(n).choices(f, k=len(f))) for n in range(4000))
    print(f"{hit[0]}{' with '+a.change if a.change else ''} · {len(f)} trials · FPP {statistics.fmean(f):.4g} (95 per cent range of the mean {m[100]:.4g} to {m[3900]:.4g}) · {min(f):.4g} to {max(f):.4g} · {statistics.median(r['seconds'] for r in rows):.0f} s each")
    again = [(r["FPP"], old[hit[0]][r["seed"]]) for r in rows if r["seed"] in old.get(hit[0], {})]
    if again and not a.change:
        print(f"{sum(x == y for x, y in again)} of {len(again)} saved trials came out the same to the last digit"+("" if all(x == y for x, y in again) else ". Largest difference %%.3g" %% max(abs(x-y) for x, y in again)))
    return 0


def names(at):
    found, _, why, lent = caught(Path(at))
    return list(found), why, lent


if __name__ == "__main__":
    raise SystemExit(main())
'''


def fpp_again(bundle, out, some, project):
    """Writes the program, and proves it with one trial of each run."""
    all_ = trials(bundle)
    script = out/"again/fpp.py"
    if not all_:
        return "FALSE-POSITIVE RUNS: the package keeps no trials, so there is nothing to start again."
    script.write_text(AGAIN % dict(bundle=str(bundle), project=str(project)))
    versions = next(iter(all_.values()))[0][4].get("runtime", {}).get("versions", {})
    e = fits({"triceratops", "pandas", "astropy", "numpy"}, some, versions)
    if not e:
        return "FALSE-POSITIVE RUNS: no Python here has TRICERATOPS, so they cannot be started again on this computer. Their trials are in runs.txt."
    other = {k: (v, e[1] if k == "python" else e[2].get(k)) for k, v in versions.items() if (e[1] if k == "python" else e[2].get(k)) != v}
    listed = started([e[0], "-B", str(script)], 900)
    labels = [x.split(" · ")[0] for x in listed.stdout.splitlines() if x.endswith(" saved trials")]
    lacks = [x for x in listed.stdout.splitlines() if x.startswith("The package lacks")]
    (out/"again/runs.txt").write_text(listed.stdout+listed.stderr[-2000:])
    seeds = {k.split(" (")[0]: v[0][0] for k, v in all_.items()}
    labels = [x for x in labels if x in seeds]

    def one(label):
        return started([e[0], "-B", str(script), label, "--seeds", str(seeds[label]), "--out", str(out/f"again/proof-{labels.index(label)}.jsonl")], 1800)
    with ThreadPoolExecutor(8) as pool:
        proved = list(pool.map(one, labels))
    (out/"again/proof.txt").write_text("\n".join(p.stdout+p.stderr[-1500:] for p in proved))
    good = sum("1 of 1 saved trials came out the same" in p.stdout for p in proved)
    took = [float(m[1]) for p in proved for m in [re.search(r"· ([0-9.]+) s each", p.stdout)] if m]
    return "\n".join([f"FALSE-POSITIVE RUNS: {shlex.quote(e[0])} -B {shlex.quote(str(script))} LABEL --seeds 5001-5020 [--change X.py] --workers 8 --out FILE", f"  Run it with --help first. {len(labels)} of {len(seeds)} runs can be started again: {', '.join(labels) or 'none'}.",
                      f"  Proof: one saved trial of each was run again, {good} of {len(proved)} gave the saved value to the last digit: {out}/again/proof.txt."+(f" A trial takes about {statistics.median(took):.0f} s on one core, so 24 trials with 8 workers take {statistics.median(took)*3/60:.0f} minutes." if took else "")
                      + (f" Versions that differ from the first run: {', '.join(f'{k} {b} for {a}' for k, (a, b) in other.items())}." if other else ""),
                      *(f"  {x}" for x in lacks), *([f"  The others could not be prepared: see {out}/again/runs.txt."] if len(labels) < len(seeds) else [])])


def fit_again(bundle, out, some):
    """The measurement, done again once for all, and the line that does it."""
    script, old = bundle/"remeasure.py", bundle/"remeasured.json"
    if not script.exists() or not old.exists():
        return "MEASUREMENT: the package has no remeasure.py with its remeasured.json. code.txt says what its own scripts need."
    e = fits(imports(script), some)
    if not e:
        return "MEASUREMENT: no Python here has all that remeasure.py needs."
    start, new = time.time(), out/"again/measured"
    done = started([e[0], "-B", str(script), str(bundle), str(new)], 2400)
    (out/"again/measured.log").write_text(done.stdout+done.stderr)
    line = f"MEASUREMENT: {shlex.join([e[0], '-B', str(script), str(bundle)])} NEW_FOLDER"
    got = new if new.is_file() else new/"remeasured.json"    # the first versions of the program wrote one file
    if done.returncode or not got.exists():
        return line+f"\n  It stopped when the kit ran it so. See {out}/again/measured.log. It may need the options it was first run with, or more time."
    a, b = (json.loads(p.read_text())["values"] for p in (old, got))
    keys = ("value", "err_minus", "err_plus")
    other = [k for k in sorted(set(a) | set(b)) if {q: a.get(k, {}).get(q) for q in keys} != {q: b.get(k, {}).get(q) for q in keys}]
    return line+f"\n  The kit ran it: {len(set(a) | set(b))-len(other)} of {len(set(a) | set(b))} values and errors came out the same to the last digit, in {time.time()-start:.0f} s."+(
        " Not the same: "+"; ".join(f"{k} {a.get(k, {}).get('value')} then, {b.get(k, {}).get('value')} now" for k in other[:12]) if other else "")+" With --help it says what can be changed."


# What the programs say

def check(bundle, out, name, script, before):
    done = started([sys.executable, "-IBS", str(HERE/script), *before, str(bundle)], 1800)
    said = ("HOLD " if done.returncode == 124 else "")+done.stdout+done.stderr
    if done.returncode and (not said.strip() or pp.is_signal(done.returncode)):
        said = (f"HOLD {pp.ended_why(done.returncode, said)}\n"+said) if said.strip() else f"HOLD {pp.ended_why(done.returncode)}\n"
    (out/f"checks/{name}.txt").write_text(said)
    return said


def digest(name, said, does, most=2600):
    """The verdict and all that is not plainly fine."""
    lines = [x for x in said.splitlines() if x.strip()]
    keep, on = [], False
    for x in lines[1:]:
        if re.match(r"\s{1,3}[A-Za-z]", x):
            on = not FINE.match(x) and not re.search(r"UNTRACED -?(?:20[0-9]{2}|[0-9]{8,})$", x)
        if on and x not in keep:
            keep.append(x[:330])
    n = 0
    while n < len(keep) and sum(map(len, keep[:n+1])) < most:
        n += 1
    state = "NOT DONE. " if not lines or lines[0].startswith(("HOLD", "Traceback", "usage")) else ""
    return [f"== {name}: {does}", f"  {state}{lines[0] if lines else 'no answer'}", *("  "+x for x in keep[:n]), *([f"    … {len(keep)-n} more lines in checks/{name}.txt"] if n < len(keep) else [])]


def parts(text, most=46000):
    """A file that fits into one look of a reader. What is longer is cut between two lines."""
    out, size = [[]], 0
    for x in text.rstrip("\n").split("\n"):
        if out[-1] and size+len(x.encode()) > most:
            out.append([])
            size = 0
        out[-1].append(x)
        size += len(x.encode())+1
    return ["\n".join(p)+"\n" for p in out]


def pages(pdf, out):
    (out/"pages").mkdir()
    subprocess.run(["pdftoppm", "-png", "-r", "110", str(pdf), str(out/"pages/page")], check=True, capture_output=True, timeout=300)


def build(bundle, out, project, home):
    tex, pdf, whole = package(bundle)
    (out/"checks").mkdir(parents=True)
    (out/"again").mkdir()
    text, bib = tex.read_text(errors="replace"), (bundle/"references.bib").read_text(errors="replace") if (bundle/"references.bib").exists() else ""
    some = pythons(home)
    lines = dossier.paper(text)
    names = {}

    def write(name, x, cut=True):
        some_ = parts(x) if cut else [x.rstrip("\n")+"\n"]
        names[name] = [name] if len(some_) == 1 else [name.replace(".", f"-{n}.") for n in range(1, len(some_)+1)]
        for f, p in zip(names[name], some_):
            (out/f).write_text(p)
    write("paper.txt", "\n".join(f"{n}: {x}" for n, x in enumerate(lines, 1)))
    write("values.txt", dossier.data(bundle, 130000, 30000))
    write("sources.txt", dossier.sources(text, bib))
    write("every.tsv", "\n".join(every(bundle)), cut=False)
    for name, make in (("decision", decision), ("searches", searches), ("runs", runs)):
        write(name+".txt", make(bundle))
    write("items.txt", items(lines))
    write("code.txt", code(bundle, some, project))
    with ThreadPoolExecutor(12) as pool:
        jobs = [pool.submit(check, bundle, out, n, s, b) for n, s, b, _ in CHECKS]
        others = [pool.submit(pages, pdf, out), pool.submit(dossier.pictures, bundle, out)]
        fit, fpp = pool.submit(fit_again, bundle, out, some), pool.submit(fpp_again, bundle, out, some, project)
        said = [j.result() for j in jobs]
        for j in others:
            j.result()
        fit, fpp = fit.result(), fpp.result()
    write("checks.txt", "\n".join(["What the programs say about this package. A check that is fine has one line. What they cannot see is not here.", "",
                                   *(x for (n, _, _, does), s in zip(CHECKS, said) for x in digest(n, s, does))]))
    need(package(bundle)[2] == whole, "the package was changed while the kit was made. Make it again in a new folder")
    best = fits({"numpy", "scipy", "astropy"}, some)
    line = lambda name, what: f"  {', '.join(names[name]):40} {sum((out/f).stat().st_size for f in names[name])/1000:5.0f} kB  {what}"
    readme = [f"The kit of {bundle}", f"PDF {pdf.name}, SHA-256 {sha(pdf)}",
              f"Made by programs on {datetime.datetime.now(datetime.timezone.utc):%Y-%m-%d %H:%M} UTC. It is the same for every judge, and nothing in it comes from one.", "", "To read",
              line("paper.txt", "the text, lines numbered: the words of the PDF. Its pages are pictures in pages/, its figures, larger, in figures/"),
              line("values.txt", "the values of the data files with their names. Of a list or table: how many, smallest, largest, median, 16 and 84 per cent"),
              line("decision.txt", "the signed decision, release_contract.json in full"), line("runs.txt", "every false-positive run: inputs, trials, mean and its range"),
              line("searches.txt", "every search the package keeps: what was asked and what came back, in the words of the record"),
              line("checks.txt", "what the checking programs say. Each in full in checks/"), line("items.txt", "what there is to check, line by line of paper.txt, with the strong words"),
              line("sources.txt", "the works cited"), line("code.txt", "the scripts: what they do, their functions with line numbers, and which Python can run each"),
              "To search in, not to read", line("every.tsv", "file, place, value: every value of every JSON file. grep in it instead of opening files"), "",
              "To run again", f"  Python with NumPy, SciPy and Astropy: {best[0]} (Python {best[1]}, {', '.join(f'{k} {best[2][k]}' for k in ('numpy', 'scipy', 'astropy', 'batman-package', 'emcee', 'matplotlib', 'lightkurve') if k in best[2])})" if best else "  No Python here has NumPy, SciPy and Astropy.",
              *("  "+x for x in (fit+"\n"+fpp).splitlines()), "", "What the programs said"]
    readme += [f"  {n}: "+digest(n, s, "")[1].strip().removeprefix(f"{bundle.name} · ")[:200] for (n, *_), s in zip(CHECKS, said)]
    write("README.txt", "\n".join(readme), cut=False)
    write("kit.json", json.dumps(dict(package=whole, pdf_sha256=sha(pdf), made=datetime.datetime.now(datetime.timezone.utc).isoformat())))


def make(bundle, out, project=PROJECT, home=None):
    """One kit for one state of the package. Many judges may ask at once: the first one makes it, the others wait."""
    bundle, out = Path(bundle).resolve(), Path(out).resolve()
    need(bundle.is_dir(), f"{bundle} is no folder")
    need(bundle not in [out, *out.parents], "the kit cannot be inside the package")
    out.parent.mkdir(parents=True, exist_ok=True)
    with open(out.parent/f".{out.name}.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if out.exists():
            need((out/"kit.json").exists(), f"{out} exists and is no finished kit")
            old = json.loads((out/"kit.json").read_text())["package"]
            if old == package(bundle)[2]:
                return False
            out.rename(out.parent/f"{out.name}.before-{int(time.time())}-{old[:8]}")    # the package was repaired since. Nothing is deleted
        half = out.parent/f".{out.name}.half"
        shutil.rmtree(half, ignore_errors=True)
        half.mkdir()
        try:
            build(bundle, half, Path(project), Path(home or Path.home()))
            for p in [p for p in half.rglob("*") if p.is_file() and p.suffix in (".txt", ".py", ".log") and str(half) in p.read_text(errors="replace")]:
                p.write_text(p.read_text(errors="replace").replace(str(half), str(out)))
            half.rename(out)
        finally:
            shutil.rmtree(half, ignore_errors=True)
    return True


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("package", type=Path, help="the folder with the finished paper and its files, which is only read")
    ap.add_argument("folder", type=Path, help="where the kit goes, outside of the package")
    ap.add_argument("--project", type=Path, default=PROJECT, help="the project whose scripts the package uses")
    args = ap.parse_args()
    try:
        start = time.time()
        new = make(args.package, args.folder, args.project)
        print(f"made in {time.time()-start:.0f} s" if new else "was there already, for this very package", "·", args.folder.resolve()/"README.txt")
    except (ValueError, OSError, sqlite3.Error, subprocess.SubprocessError) as exc:
        print("HOLD", exc)
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
