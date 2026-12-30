"""All stars in one repository: a table that people read, the same table for programs, and one folder for each star.

  tools/catalogue FOLDER OUT      FOLDER: the records of tools/many. OUT: the repository, made new each time

Only a star whose repository says what its own data say goes in. Each is checked again here. The programs stand there once, for all.
"""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import shutil
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import again
import words
import short

COLUMNS = ("signal", "verdict", "period_days", "periods_that_fit", "radius_earth", "radius_err_plus", "radius_err_minus", "temperature_k", "fpp", "distance_pc", "tic", "gaia_dr4", "ra_deg", "dec_deg", "earlier_work", "what_stands_in_the_way", "folder")
ORDER = ("VALIDATED", "TO BE EXPLAINED", "CANDIDATE", "UNDECIDED", "FALSE POSITIVE")


def seal(folder):
    """The checksums of every file of one folder, written anew."""
    names = sorted(p for p in folder.rglob("*") if p.is_file() and p.name != "SHA256SUMS.txt")
    (folder/"SHA256SUMS.txt").write_text("".join(f"{hashlib.sha256(p.read_bytes()).hexdigest()}  {p.relative_to(folder)}\n" for p in names))


def rows(result, folder):
    """One row for each signal of a star, from its result.json."""
    star, out = result["star"], []
    value = lambda where, name, part="value": (where.get(name) or {}).get(part)
    for s in result["signals"]:
        v = s["values"]
        out.append(dict(signal=s["name"], verdict=s["verdict"], period_days=value(v, "period"), periods_that_fit=value(v, "period", "one_of"), radius_earth=value(v, "planet_radius"), radius_err_plus=value(v, "planet_radius", "err_plus"), radius_err_minus=value(v, "planet_radius", "err_minus"), temperature_k=None if value(v, "period", "one_of") else value(v, "temperature"), fpp=value(v, "fpp"),
                        distance_pc=value(star["values"], "star_distance"), tic=star["tic"], gaia_dr4=star["gaia_dr4"], ra_deg=star["ra_deg"], dec_deg=star["dec_deg"], earlier_work=result["earlier_work"], what_stands_in_the_way="; ".join(next((w for b, w in words.CAUSE.items() if r.startswith(b)), r.split(":")[0]) for r in s.get("reasons", [])) if s["verdict"] == "FALSE POSITIVE" else "; ".join(words.falls(dict(rule=r, state=k)) for r, k in s["rules"].items() if k != "HOLDS"), folder=folder, switched_off=s.get("switched_off", [])))
    return out


SIZES = ((0, 1.7), (1.7, 2.6), (2.6, 4), (4, 99))    # earth radii


def hangs(all_):
    """On what do the verdicts hang? One piece of evidence or one assumption switched off at a time, over all planets: how many of the validated ones would not be so without it."""
    good = [r for r in all_ if r["verdict"] == "VALIDATED" and r["switched_off"]]
    if len(good) < 2:
        return []
    out = ["## What the verdicts hang on", "", "One piece is switched off at a time, and the same rules judge again (`switched_off.csv` has every line). This is how many validated planets would no longer be validated.", "", "| Without, or with | No longer validated |", "|---|---|"]
    kinds = {}
    for r in good:
        for x in r["switched_off"]:
            if x["changes"] is not None and x["kind"] != "rule":
                kinds.setdefault((x["kind"], "two changed assumptions together" if x["off"].endswith(" together") else x["off"]), []).append((x["changes"], r["radius_earth"]))
    for (kind, what), some in sorted(kinds.items(), key=lambda t: (t[0][0] != "evidence", -sum(c for c, _ in t[1])/len(t[1]), t[0][1])):
        if kind == "evidence" or len(some) > 1:
            out.append(f"| {'without' if kind == 'evidence' else 'with'} {what.removeprefix('without ')} | {sum(c for c, _ in some)} of {len(some)} |")
    images = kinds.get(("evidence", "the sharp images"), [])
    if len(images) > 9:
        by = [(a, b, [c for c, size in images if size and a <= size < b]) for a, b in SIZES]
        out += ["", "Without the sharp images, by size: "+", ".join(f"{sum(c)} of {len(c)} {'below '+str(b) if not a else 'above '+str(a) if b == 99 else f'from {a} to {b}'} Earth radii" for a, b, c in by if c)+". Collier et al. (2026, doi:10.3847/1538-3881/aea4aa) found 49 of 68."]
    return out+[""]


def page(all_, out, programs="program", extra=()):
    """The first page: what this is, and every signal with its verdict."""
    kinds = [(k, [r for r in all_ if r["verdict"] == k]) for k in ORDER]
    n = lambda x, form: "" if x is None else format(x, form)
    days = lambda r: f"{r['period_days']:.1f}, one of {r['periods_that_fit']} that fit" if r.get("periods_that_fit") else n(r["period_days"], ".4f")
    text = ["# Planets of other stars, tested with public data", "", f"{len(all_)} signals of {len({r['folder'] for r in all_})} stars: "+", ".join(f"{len(some)} {k.lower()}" for k, some in kinds if some)+".", "",
            "Every star went through the same programs and the same fixed rules. No model decided anything, and no number was typed. None of this has been peer reviewed.", ""]
    title = {"VALIDATED": "Validated: every rule holds", "TO BE EXPLAINED": "To be explained: another refereed table gives higher odds than ours", "CANDIDATE": "Candidates: they may be planets, but at least one rule does not hold or could not be tested", "UNDECIDED": "Undecided: a step is missing", "FALSE POSITIVE": "False alarms: the data show another cause"}
    for k, some in kinds:
        if some:
            text += [f"## {title[k]}", "", *(["| Signal | Days | What causes the dip |", "|---|---|---|"] if k == "FALSE POSITIVE" else ["| Signal | Days | Earth radii | K | Chance of another cause | What stands in the way |", "|---|---|---|---|---|---|"])]
            text += [f"| [{r['signal']}]({r['folder']}/README.md) | {days(r)} | {r['what_stands_in_the_way']} |" if k == "FALSE POSITIVE" else f"| [{r['signal']}]({r['folder']}/README.md) | {days(r)} | {n(r['radius_earth'], '.2f')} | {n(r['temperature_k'], '.0f')} | {'' if r['fpp'] is None else 'below 0.01 %' if r['fpp'] < 1e-4 else format(100*r['fpp'], '.2g' if r['fpp'] < .1 else '.0f')+' %'} | {r['what_stands_in_the_way']} |" for r in sorted(some, key=lambda r: r["signal"])]+[""]
    text += hangs(all_)+["## For programs", "", "`results.json` and `results.csv` hold this table with errors, places and names. Each star has its own `result.json`, and `record/README.md` in its folder says what every file is.", "",
             "## Checking it", "", f"`{programs}/tools/again stars/NAME` works out again, from the files of a star alone, every fitted value, every chance, every rule and every number of its text. It needs Python and nothing else.", "",
             "## Doing it again", "", f"`{programs}/tools/pipe STAR FOLDER` makes a record from the public archives. `{programs}/README.md` says what it needs.", "", *extra]
    (out/"README.md").write_text("\n".join(text))


def catalogue(folder, out, say=print):
    folder, out = Path(folder).resolve(), Path(out).resolve()
    need(not out.exists() or (out/"results.json").is_file(), f"{out} holds something else")
    shutil.rmtree(out, ignore_errors=True)
    (out/"stars").mkdir(parents=True)
    all_, left = [], []
    for repo in sorted(folder.glob("*/paper/repository")):
        name = repo.parents[1].name
        bad = [f"{n}: {(w or [s])[0]}" for n, s, _, w in again.again(repo) if s != again.GOOD and not (n == "program" and s == again.OPEN)]    # without the history of the CLI nobody can say more about the programs
        if bad:
            left.append(f"{name}: {bad[0]}")
            continue
        to = out/"stars"/name
        shutil.copytree(repo, to, ignore=lambda where, names: {"program"} if Path(where) == repo else set())
        for f in (to/"README.md", to/"record/README.md"):
            if f.is_file():
                f.write_text(f.read_text().replace("`program/tools/again .` in this folder", "`../../program/tools/again .` in this folder").replace("`program/`", "`../../program/`"))
        seal(to)
        all_ += rows(json.loads((to/"result.json").read_text()), f"stars/{name}")
    need(all_, "no star of this folder has a finished repository"+(f" ({left[0]})" if left else ""))
    short.programs(out/"program")
    tables(all_, out)
    for x in left:
        say(f"  left out: {x[:200]}")
    say(f"{out}: {len(all_)} signals of {len({r['folder'] for r in all_})} stars, {sum(p.stat().st_size for p in out.rglob('*') if p.is_file())/1e6:.0f} MB. Nothing was uploaded")
    return all_, left


def tables(all_, out, programs="program", extra=()):
    """The same signals for people and for programs."""
    (out/"results.json").write_text(json.dumps(dict(what_this_is="Every signal of this repository, one entry each. The folder of the star holds the rest.", format="1", signals=all_), indent=1, ensure_ascii=False)+"\n")
    with (out/"results.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, COLUMNS, lineterminator="\n", extrasaction="ignore")
        w.writeheader()
        w.writerows(all_)
    with (out/"switched_off.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, ("signal", "verdict", "off", "kind", "fpp", "verdict_then", "changes"), lineterminator="\n")
        w.writeheader()
        w.writerows(dict(signal=r["signal"], verdict=r["verdict"], **{k: x[k] for k in ("off", "kind", "fpp", "changes")}, verdict_then=x["verdict"]) for r in all_ for x in r["switched_off"])
    page(all_, out, programs, extra)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("folder", type=Path)
    ap.add_argument("out", type=Path)
    a = ap.parse_args()
    try:
        catalogue(a.folder, a.out)
        return 0
    except (ValueError, OSError, KeyError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
