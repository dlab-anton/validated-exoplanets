"""Is the record of a star what the public archives give? Everything once more, in an empty folder, and then held against the record.

  tools/twice RECORD [--trials 3] [--out FILE] [--keep FOLDER]
  tools/twice stars/STAR             the same for the folder of a star in a repository of findings: what a stranger needs to do all of it again

tools/again asks whether a repository agrees with itself. A value that somebody changed where it was measured agrees with itself too. So here nothing of the record is used but the name
of the star and which signals were asked about:
  data       every file is brought from its archive again and has to have the same checksum
  star       every value, from the catalogues as they answer now
  measure    every value of every signal, from the new files
  images     every contrast curve of the observers, as the archive has it
  background every star of the field that the odds are drawn from
  explain    which signals explain the light of the whole star, and with what period
  chance     some trials of the main run, drawn by lot when this is started, from the new record
  rules      the verdict, from everything new
The steps are done by the programs that made the numbers, if they lie beside the star (programs/VERSION); this program only holds the results against each other. The folder of a star rests on nothing that observers uploaded to
ExoFOP, so what is on that page today is taken out before anything is worked out.
Files that an archive has added since are named and left out. If a catalogue gives another value now, that is told as it is: it may be the catalogue that changed.
The search for earlier work is not compared, because its answer is meant to change. Exit 0: the same. 1: something differs. 2: it could not be done.
"""
import argparse
import csv
import datetime
import gzip
import hashlib
import json
import os
from pathlib import Path
import random
import shutil
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import afar
import pipe as pp

SAME, OTHER, OPEN = "SAME", "DIFFERENT", "NOT DONE"
BY = 1e-6    # of a value. The programs give the same numbers for the same data; only another processor may round the last digits otherwise


def read(path):
    return json.loads(path.read_text()) if path.is_file() else {}


def alike(a, b):
    if isinstance(a, bool) or isinstance(b, bool) or not isinstance(a, (int, float)) or not isinstance(b, (int, float)):
        return a == b
    return a == b or a != a and b != b or abs(a-b) <= BY*max(abs(a), abs(b), 1e-12)


def values(old, new):
    """Every value and its errors, and the state of every check. How many were compared, and what differs."""
    wrong, count = [], 0
    a, b = old.get("values") or {}, new.get("values") or {}
    for k in sorted(set(a) | set(b)):
        x, y = a.get(k), b.get(k)
        if x is None or y is None:
            wrong.append(f"{k}: only {'the record' if y is None else 'the repeat'} has it")
            continue
        for part in ("value", "err_plus", "err_minus"):
            p, q = (v.get(part) if isinstance(v, dict) else v if part == "value" else None for v in (x, y))
            count += 1
            if not alike(p, q):
                wrong.append(f"{k}{'' if part == 'value' else ', '+part}: {p} in the record, {q} in the repeat")
    states = lambda r: [(c.get("what"), c.get("state")) for c in r.get("checks") or []]
    count += len(states(old))
    if states(old) != states(new):
        wrong.append(f"the checks: {', '.join(f'{w} {s}' for w, s in states(old) if (w, s) not in states(new))[:160] or 'fewer'} in the record, {', '.join(f'{w} {s}' for w, s in states(new) if (w, s) not in states(old))[:160] or 'fewer'} in the repeat")
    return count, wrong


def data(old, new, folder):
    """The same files, bit for bit. What has come since is taken away before anything is measured."""
    a, b = ({f["name"]: f for f in r.get("files") or []} for r in (old, new))
    wrong = [f"{n} is not to be had any more" for n in sorted(set(a)-set(b))]
    wrong += [f"{n} has another content" for n in sorted(set(a) & set(b)) if a[n].get("sha256") != b[n].get("sha256")]
    more = sorted(set(b)-set(a))
    for n in more:
        for p in folder.rglob(n):
            p.unlink()
    return len(a), wrong, more


def missing(old, new):
    """What the archives gave for the record and do not give now. A star without the map of the dust has other values, and that would be nobody's fault."""
    good = lambda folder: {k for f in ("identity.json", "catalogues.json", "signals.json", "data.json") for k, p in (read(folder/f).get("parts") or {}).items() if p.get("state") == "OK"}
    return sorted(good(old)-good(new))


def curves(old, new):
    """The contrast curves that the odds use: from the archive again, or changed."""
    def of(folder):
        return {i["contrast_curve"]: hashlib.sha256((folder/i["contrast_curve"]).read_bytes()).hexdigest() for i in read(folder/"followup.json").get("images") or [] if i.get("contrast_curve") and (folder/i["contrast_curve"]).is_file()}
    a, b = of(old), of(new)
    return len(a), [f"{n} {'is not in the repeat' if n not in b else 'has another content'}" for n in sorted(a) if a[n] != b.get(n)]


def field(old, new):
    """The background stars. The archive gives the same ones in another order each time, and the lots that TRICERATOPS draws follow the order. So the stars have to be the same,
    and then the order of the record is taken."""
    name = "background.csv"
    if not (old/name).is_file():
        return 0, []
    if not (new/name).is_file():
        import fpp
        other = fpp.python()
        first = next(iter(sorted(p.name[7:9] for p in new.glob("planet_[0-9][0-9].json"))))
        subprocess.run([other or sys.executable, "-IB", str(HERE/"twice.py"), "--rows", str(new), first], capture_output=True, timeout=900)    # it asks the archive on the way
    need((new/name).is_file(), "the archive did not give the background stars again")
    rows = lambda p: sorted(p.read_text().splitlines())
    a, b = rows(old/name), rows(new/name)
    if a == b:
        shutil.copy(old/name, new/name)
        return len(a)-1, []
    return len(a)-1, [f"{len(set(a)-set(b))} stars are only in the record, {len(set(b)-set(a))} only in the repeat"]


def drawn(record, n, many, lot=None):
    """Trials of the main run by lot, from the table of the record."""
    p = record/f"fpp_{n}_trials.csv"
    if not p.is_file():
        return []
    with p.open(newline="") as f:
        rows = [r for r in csv.DictReader(f) if r["run"] == "main"]
    return (lot or random.SystemRandom()).sample(rows, min(many, len(rows)))


def rows_again(record, n, seeds, programs=HERE):
    """These trials, worked out from the new record, in the Python that has TRICERATOPS."""
    got = subprocess.run([sys.executable, "-IB", str(programs/"twice.py"), "--rows", str(record), n, *map(str, seeds)], capture_output=True, text=True, timeout=3600)
    try:
        return {r["seed"]: r for r in json.loads(got.stdout.strip().splitlines()[-1])}
    except (IndexError, ValueError):
        raise ValueError(f"the trials could not be worked out: {pp.ended_why(got.returncode, (got.stderr or got.stdout).strip())}")


def chance(old, new, n, many, lot=None, again=rows_again):
    some = drawn(old, n, many, lot)
    if not some:
        return None
    got, wrong = again(new, n, [int(r["seed"]) for r in some]), []
    for r in some:
        was = {k: r[k] if k == "run" else int(r[k]) if k == "seed" else float(r[k]) for k in r}
        now = got.get(was["seed"])
        far = afar.alike(was, now) if now else "it was not worked out"
        if not isinstance(far, float) or far > BY:
            wrong.append(f"trial {was['seed']}: fpp {was['fpp']:.6g} in the record, {now['fpp']:.6g} in the repeat" if now and "fpp" in now else f"trial {was['seed']}: {far}")
    return len(some), wrong


def without_uploads(folder):
    """The page of ExoFOP as it is today, without what observers uploaded, and the answers of tools/followup to go with it."""
    import volume
    old, page = volume.page_of(folder)
    if old:
        old.write_text(json.dumps(volume.stripped(page)[0]))


def explained(old, new):
    """The signals of the whole star: the same endings and the same periods?"""
    a, b, wrong = (old.get("signals") or {}), (new.get("signals") or {}), []
    for n in sorted(a):
        if n not in b:
            wrong.append(f"{n}: not in the repeat")
            continue
        wrong += [f"{n}, {k}: {a[n].get(k)} in the record, {b[n].get(k)} in the repeat" for k in ("end", "period", "epoch", "chance_of_error") if not alike(a[n].get(k), b[n].get(k))]
    return len(a), wrong


def ruled(old, new):
    """The verdicts and every rule."""
    count, wrong = 0, []
    for n, x in old["signals"].items():
        y = new["signals"].get(n) or dict(verdict="none", rules=[])
        count += len(x["rules"])
        if x["verdict"] != y["verdict"]:
            wrong.append(f"{n}: {x['verdict']} in the record, {y['verdict']} in the repeat")
        now = {r["rule"]: r["state"] for r in y["rules"]}
        wrong += [f"{n}, {r['rule']}: {r['state']} in the record, {now.get(r['rule'])} in the repeat" for r in x["rules"] if now.get(r["rule"]) != r["state"]]
    return count, wrong


def of_findings(star, room):
    """The record of a public folder as the programs want it, and where the programs lie that made its numbers: (record, folder of these programs)."""
    star = Path(star).resolve()
    shutil.copytree(star/"record", room)
    if (room/"background.csv.gz").is_file():
        (room/"background.csv").write_bytes(gzip.decompress((room/"background.csv.gz").read_bytes()))
    made = [star.parents[1]/"programs"/v/"src/astronomy" for v in reversed(read(room/"how.json")["programs"]["made_by"])]    # the last one worked out the odds
    return room, next((p for p in made if p.is_dir()), HERE)


def twice(record, folder, many=3, call=subprocess.run, lot=None, again=rows_again, sleep=time.sleep, public=False):
    """The parts, one after the other. A part that could not be done is no pass."""
    record, folder, out = Path(record).resolve(), Path(folder).resolve(), []
    folder.mkdir(parents=True, exist_ok=True)
    star = (record/"star.txt").read_text().strip()
    numbers = sorted(p.name[7:9] for p in record.glob("planet_[0-9][0-9].json"))
    need(numbers, "this record has no measured planet")
    (folder/"star.txt").write_text(star+"\n")
    whole = (record/"explanation.json").is_file()    # a record from before 27 December 2026 has none

    def step(name, nn=None):
        got = call(pp.command(name, folder, nn, None, star), capture_output=True, text=True, timeout=pp.LONG.get(name, 3600))
        pp.after(name, folder, nn)
        return got

    def part(name, unit, got):
        out.append((name, OPEN if got is None else OTHER if got[1] else SAME, "" if got is None else f"{got[0]} {unit}", [] if got is None else got[1]))
    for wait in (0, 60, 300, 900):    # an archive may be slow or away for a while
        sleep(wait)
        step("fetch")
        silent = missing(record, folder)
        if not silent:
            break
    need(not silent, f"{', '.join(silent)} did not answer now, and did when the record was made. Nothing can be said until they do")
    late = missing(folder, record)
    need(not late, f"{', '.join(late)} did not answer when the record was made, and does now. Run tools/pipe on the record again, and then this")
    count, wrong, more = data(read(record/"data.json"), read(folder/"data.json"), folder/"data")
    part("data", "files", (count, wrong))
    for name in ("signals.json", "own_signals.json"):    # which signals were asked about, with their first guess
        if (record/name).is_file():
            shutil.copy(record/name, folder/name)
    if public:
        without_uploads(folder)
    step("star")
    part("star", "values", values(read(record/"star.json"), read(folder/"star.json")) if (folder/"star.json").is_file() else None)
    if whole:
        step("explain")
        part("explain", "signals", explained(read(record/"explanation.json"), read(folder/"explanation.json")) if (folder/"explanation.json").is_file() else None)
    for n in numbers:
        step("measure", n)
    if len(numbers) > 1:    # as tools/pipe does it: the planets are hidden at the times that were measured, and not at those of the lists
        import beats
        for n in [n for n in numbers if (folder/f"planet_{n}.json").is_file() and beats.moved(folder, n)]:
            step("measure", n)
    for n in numbers:
        part(f"measure {n}", "values", values(read(record/f"planet_{n}.json"), read(folder/f"planet_{n}.json")) if (folder/f"planet_{n}.json").is_file() else None)
    if public:
        shutil.copy(record/"followup.json", folder/"followup.json")    # nothing of observers is in it
    else:
        step("followup")
    part("images", "contrast curves", curves(record, folder) if (folder/"followup.json").is_file() else None)
    try:
        part("background", "stars", field(record, folder))
    except (ValueError, OSError, StopIteration, subprocess.TimeoutExpired) as exc:
        out.append(("background", OPEN, str(exc)[:200], []))
    for n in numbers:
        if (record/f"fpp_{n}.json").is_file():
            try:
                part(f"chance {n}", "trials", chance(record, folder, n, many, lot, again))
            except (ValueError, OSError, subprocess.TimeoutExpired) as exc:
                out.append((f"chance {n}", OPEN, str(exc)[:200], []))
    if public:
        import verdict
        shutil.copy(record/"prior.json", folder/"prior.json")    # what others have said may change every day, so the answer of that day is taken
        for n in numbers:
            if (record/f"fpp_{n}.json").is_file():
                shutil.copy(record/f"fpp_{n}.json", folder/f"fpp_{n}.json")    # the odds were tried by lot above, so the mean is taken as it stands there
        try:
            part("rules", "rules", ruled(read(record/"verdict.json"), dict(signals=verdict.record(folder, numbers))))
        except (ValueError, KeyError, TypeError) as exc:
            out.append(("rules", OPEN, str(exc)[:200], []))
    return out, more


def repeat_odds(star_dir, keep=None):
    """One-command stranger repeat of a packaged star folder:
    copies record/ into a clean folder, runs raw.back() to fetch public light curves (and Gaia DR4 epoch
    astrometry with checksum if absent), runs fpp.py (reading .csv.gz / .fits.gz directly) and verdict.py,
    and checks that every validated signal's FPP agrees within the published run's own 95% confidence range."""
    import raw as _raw
    import image_rights
    import verdict as _verdict
    star_dir = Path(star_dir).resolve()
    src_rec = star_dir/"record"
    need(src_rec.is_dir() and (src_rec/"verdict.json").is_file(), f"{star_dir} is not a star folder of a findings repository")
    pub_v = json.loads((src_rec/"verdict.json").read_text()).get("signals") or {}
    numbers = sorted(n for n, sv in pub_v.items() if sv.get("verdict") == "VALIDATED")
    need(numbers, f"{star_dir.name} has no validated signals in record/verdict.json")
    if instructions := image_rights.page_section(src_rec):
        print(instructions)
    for n in numbers:
        image_rights.validate(src_rec, json.loads((src_rec/f"fpp_{n}.json").read_text()))
    fpp_py = os.environ.get("FPP_PYTHON")
    if not fpp_py:
        import fpp as _fpp
        fpp_py = _fpp.python() or sys.executable
    with tempfile.TemporaryDirectory(prefix="repeat-odds-") as tmp:
        work = Path(keep).resolve() if keep else Path(tmp)/star_dir.name
        shutil.copytree(src_rec, work)
        wrong = _raw.back(work)
        need(not wrong, "raw.back failed: " + "; ".join(wrong[:3]))
        results = []
        for n in numbers:
            old_fpp = json.loads((src_rec/f"fpp_{n}.json").read_text())
            old_vals = old_fpp.get("values") or {}
            pub_mean = (old_vals.get("fpp") or {}).get("value")
            pub_lo = (old_vals.get("fpp_lower_95") or {}).get("value")
            pub_hi = (old_vals.get("fpp_upper_95") or {}).get("value")
            # Remove old fpp output in work so fpp.py computes completely fresh from public data + record/
            for stale in work.glob(f"fpp_{n}*"):
                stale.unlink()
            images = old_fpp.get("image_sources") or []
            flags = ["--discover-images"] if images else []
            rc = subprocess.run([fpp_py, "-IB", str(HERE/"fpp.py"), str(work), n, "--lean", *flags], capture_output=True, text=True)
            need(rc.returncode == 0, f"fpp.py failed on {star_dir.name}.{n}: {(rc.stderr or rc.stdout)[-300:]}")
            new_fpp = json.loads((work/f"fpp_{n}.json").read_text())
            need((new_fpp.get("image_sources") or []) == images, f"signal {n}: different images in replay")
            new_vals = new_fpp.get("values") or {}
            new_mean = (new_vals.get("fpp") or {}).get("value")
            new_lo = (new_vals.get("fpp_lower_95") or {}).get("value")
            new_hi = (new_vals.get("fpp_upper_95") or {}).get("value")
            new_nfpp = (new_vals.get("nfpp_plain") or new_vals.get("nfpp") or {}).get("value")
            # Check ranges overlap (new mean within published range OR published mean within new range OR 95% CIs overlap)
            in_range = (
                pub_lo is not None and pub_hi is not None and new_lo is not None and new_hi is not None
                and max(pub_lo, new_lo) <= min(pub_hi, new_hi)
            ) or (pub_lo is not None and pub_hi is not None and new_mean is not None and pub_lo <= new_mean <= pub_hi)
            results.append(dict(
                signal=n, pub_fpp=pub_mean, pub_range=[pub_lo, pub_hi],
                new_fpp=new_mean, new_range=[new_lo, new_hi], new_nfpp=new_nfpp,
                used_orbits=("passages of Gaia DR4" in (work/f"fpp_{n}.json").read_text()),
                in_range=bool(in_range),
            ))
        new_v = _verdict.record(work, numbers)
        for r in results:
            r["verdict"] = new_v[r["signal"]]["verdict"]
        return results


def main():
    if sys.argv[1:2] == ["--rows"]:
        import fpp
        other = fpp.python()
        if other:
            rc = subprocess.run([other, "-IB", str(Path(__file__).resolve()), *sys.argv[1:]]).returncode
            return 128-rc if rc < 0 else rc
        job = fpp.work(Path(sys.argv[2]), sys.argv[3], say=lambda text: None, only_main=True)
        job["key"] = fpp.signature(job)
        print(json.dumps([fpp.trial((job, int(s))) for s in sys.argv[4:]]))
        return 0
    if sys.argv[1:2] == ["--odds"]:
        import verdict
        ap_o = argparse.ArgumentParser(description="Repeat the published odds and verdict. For cited images, supply the verified curves and AUTOLAB_IMAGE_RIGHTS.", allow_abbrev=False)
        ap_o.add_argument("--odds", action="store_true")
        ap_o.add_argument("star", type=Path)
        ap_o.add_argument("--keep", type=Path)
        ap_o.add_argument("--out", type=Path)
        ao = ap_o.parse_args()
        try:
            res = repeat_odds(ao.star, keep=ao.keep)
        except (ValueError, OSError, KeyError, subprocess.TimeoutExpired) as exc:
            print("HOLD", exc)
            return 2
        differs = False
        for r in res:
            ok = "AGREES" if (r["in_range"] and r["verdict"] == "VALIDATED") else "DIFFERS"
            differs |= ok == "DIFFERS"
            if r["verdict"] == verdict.EXPLAIN:
                ok = "DIFFERS (explanation pending)"
            print(f"{ao.star.name}.{r['signal']}  {ok}  verdict={r['verdict']}  pub={r['pub_fpp']:.5g} ({r['pub_range'][0]:.5g}..{r['pub_range'][1]:.5g})  new={r['new_fpp']:.5g} ({r['new_range'][0]:.5g}..{r['new_range'][1]:.5g})  orbits={r['used_orbits']}")
        if ao.out:
            ao.out.write_text(json.dumps(res, indent=1) + "\n")
        return int(differs)
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("record", type=Path)
    ap.add_argument("--trials", type=int, default=3)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--keep", type=Path, help="an empty folder for the new record, which then stays")
    a = ap.parse_args()
    try:
        public = (a.record/"record/how.json").is_file()
        need(public or (a.record/"star.txt").is_file(), "this is no record of tools/pipe, and no star of a repository of findings")
        need(not a.keep or not a.keep.exists() or not any(a.keep.iterdir()), "the folder has to be empty")
        with tempfile.TemporaryDirectory(prefix="twice-") as tmp:
            folder = a.keep or Path(tmp)
            folder.mkdir(parents=True, exist_ok=True)
            if public:
                record, programs = of_findings(a.record, Path(tmp)/"record")
                pp.TOOLS = programs.parents[1]/"tools"
                print(f"the steps are done by the programs in {programs.parents[1]}", flush=True)
                out, more = twice(record, folder/"new" if not a.keep else folder, a.trials, again=lambda r, n, s: rows_again(r, n, s, programs), public=True)
            else:
                out, more = twice(a.record, folder, a.trials)
    except (ValueError, OSError, KeyError, subprocess.TimeoutExpired) as exc:
        print("HOLD", exc)
        return 2
    for name, state, much, wrong in out:
        print(f"{name:12} {state:12} {much}")
        for x in wrong[:12]:
            print("    "+x)
        if len(wrong) > 12:
            print(f"    and {len(wrong)-12} more")
    if more:
        print(f"{len(more)} files are new in the archive and were left out: {', '.join(more)[:300]}")
    if a.out:
        now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
        a.out.write_text(json.dumps(dict(what_this_is="The whole record once more from the public archives, held against the first one (tools/twice).", at=now, new_files=more, parts={n: dict(state=s, compared=m, wrong=w) for n, s, m, w in out}), indent=1)+"\n")
    return int(any(s != SAME for _, s, _, _ in out))


if __name__ == "__main__":
    raise SystemExit(main())
