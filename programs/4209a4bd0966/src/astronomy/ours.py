"""Our own earlier planets against the new pipeline. The registry of the project is only read, and nothing is published.

  tools/ours list FOLDER       stars.csv for tools/many and ours.csv with the values that the papers had
  tools/ours signals FOLDER    puts the planets that no public list knows into the record of their star (own_signals.json)
  tools/ours table FOLDER      old against new, as a table and in FOLDER/compared.csv. The largest differences stand first
"""
import argparse
import csv
import json
import math
from pathlib import Path
import re
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import verdict
import words

REGISTRY = Path.home()/"Projects/exoplanet.md/data/exoplanet_registry.db"
STATES = ("PUBLISHED", "SUBMITTED", "READY")


def number(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def planets(path=REGISTRY):
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        rows = db.execute(f"select w.status, w.wave_id, p.tic, p.toi_label, p.novelty_class, p.period_d, p.t0_bjd, p.rp_rearth, p.fpp_m20, p.snr_gp, p.notes, w.wave_dir from planets p join waves w on w.wave_id=p.wave_id where w.status in ({','.join('?'*len(STATES))})", STATES).fetchall()
    finally:
        db.close()
    keys = ("status", "wave", "tic", "label", "kind", "period", "t0", "radius", "fpp", "snr")
    return sorted((dict(zip(keys, r), hours=length(r[-2], Path(path).resolve().parents[1]/r[-1], number(r[5]))) for r in rows), key=lambda r: (STATES.index(r["status"]), r["wave"], str(r["label"])))


def tables(o):
    """Every table within a file, however deep."""
    if isinstance(o, dict):
        yield o
    for v in o.values() if isinstance(o, dict) else o if isinstance(o, list) else ():
        yield from tables(v)


def middle(v):
    """A saved number that stands alone, as [value, error], or as a summary with its median."""
    return number(next((v[k] for k in ("median", "value", "med", "p50", "q50") if k in v), None) if isinstance(v, dict) else v[0] if isinstance(v, list) and len(v) == 2 else None if isinstance(v, bool) else v)


def length(note, folder, period):
    """How many hours the dip lasts, as the earlier paper measured it, or None: from the note beside the planet in the registry, else from the fits in the folder of that paper (step3*.json). There a length only counts
    if it stands in one table with the period of this planet, and if the fits of the paper agree about it. Everything is only read."""
    said = {number(x) for x in re.findall(r"T_?14\s*=\s*(\d+(?:\.\d+)?)\s*h", note or "")}
    if len(said) == 1:
        return said.pop()
    found = []
    for p in sorted(folder.rglob("step3*.json")) if period and folder.is_dir() else ():
        try:
            saved = json.loads(p.read_text())
        except (ValueError, OSError):
            continue
        for t in tables(saved):
            if any(re.fullmatch(r"(?i)(?:orbital_)?p(?:er|eriod)?(?:_(?:d|days?|orb))*", k) and same(middle(v), period) for k, v in t.items()):
                found += [middle(v)*(24 if re.search(r"(?i)_d(?:ays)?$", k) else 1) for k, v in t.items() if re.fullmatch(r"(?i)(?:t_?14|duration|dur)_(?:h|hrs?|hours|d|days)", k) and middle(v)]
    found.sort()
    return round(found[len(found)//2], 3) if found and found[0] > 0 and found[-1] < 1.25*found[0] else None


def star_of(r):
    m = re.search(r"(?<![A-Z])(TOI|KOI)[- ]?(\d+)|(EPIC)[- ]?(\d+)", r["label"] or "")    # CTOI-404736082.01 is no TOI: the star had two records for that
    return f"TIC {r['tic']}" if not m else f"{m[1]}-{int(m[2])}" if m[1] else f"EPIC {m[4]}"


def one_name(own):
    """Each star once, by its best known name, in the order of the papers."""
    best = {}
    for r in own:
        s, tic = star_of(r), str(r["tic"])
        if tic not in best or best[tic].startswith("TIC ") and not s.startswith("TIC "):
            best[tic] = s
    return list(best.values())


def records(folder):
    """The records of this folder by the number of the star in the TESS catalogue."""
    out = {}
    for p in sorted(Path(folder).glob("*/identity.json")):
        tic = json.loads(p.read_text()).get("tic")
        if tic:
            out[str(tic)] = p.parent
    return out


def same(p, q, by=.003):
    return bool(p and q) and abs(p/q-1) < by


def missing(record, mine):
    """The planets of ours that the public lists of this star do not have, in the form of signals.json. The length is the one that the paper measured. Where it cannot be found it is that of a transit through the middle
    of the star, as the depth is a first guess from the star of the TESS catalogue; the fit replaces them. Before, every length was such a guess, and TOI-6460.02 was looked for with 6.2 hours where its paper has 2.7."""
    listed = [s for s in json.loads((record/"signals.json").read_text())["signals"] if s.get("listed_by") != "this project"]
    star = ((json.loads((record/"catalogues.json").read_text()).get("tic") or {}).get("star") or {}) if (record/"catalogues.json").is_file() else {}
    radius, mass = number(star.get("rad")) or 1., number(star.get("mass")) or 1.
    taken, out = {str(s["number"]).zfill(2) for s in listed}, []
    for r in mine:
        P, t0, size = number(r["period"]), number(r["t0"]), number(r["radius"])
        if any(same(P, number(s.get("period"))) for s in listed):
            continue
        # Until 25 December 2026 a planet without a size was left out here without a word, and TOI-7356 c, which is published, was never measured. The size is only a first guess of the depth. Without a period or a day nothing can be looked for.
        need(P and t0, f"{r['label']} has no {'period' if not P else 'day of a transit'} in the registry, so it cannot be measured. It has to be entered there")
        m = re.search(r"\.(\d\d)$", r["label"] or "")
        no = m[1] if m and m[1] not in taken else next(f"{k:02d}" for k in range(1, 99) if f"{k:02d}" not in taken)
        taken.add(no)
        around = 4.2083*(mass*P**2)**(1/3)/radius    # orbit over radius of the star, from Kepler's third law
        whole, paper = 24*P/math.pi*math.asin(min(1., 1/around)), number(r.get("hours"))
        paper = paper if paper and .05*whole < paper < 2*whole else None    # beyond that it is a slip, or the length of something else
        out.append(dict(number=no, name=r["label"], names=[r["label"]], period=P, epoch=t0 if t0 > 2.4e6 else t0+2457000, duration_hours=round(paper or whole, 3), length_from="measured in the earlier paper" if paper else "a transit through the middle of the star", depth_ppm=round(1e6*(size/(109.1*radius))**2, 1) if size else None, listed_by="this project"))
    return out


def feed(folder, own):
    count = 0
    by = records(folder)
    for tic in sorted({str(r["tic"]) for r in own} & set(by)):
        if not (by[tic]/"signals.json").is_file():
            continue
        extra = missing(by[tic], [r for r in own if str(r["tic"]) == tic])
        if extra:
            (by[tic]/"own_signals.json").write_text(json.dumps(dict(what_this_is="Planets of this project that no public list has. Period and epoch are those of the earlier paper, and length_from says whose the length is.", signals=extra), indent=1)+"\n")
            count += len(extra)
    return count


def compared(folder, own):
    """One row for each earlier planet: what the paper had, what comes out now."""
    by, out = records(folder), []
    for r in own:
        d, P = by.get(str(r["tic"])), number(r["period"])
        row = dict(planet=r["label"], status=r["status"], paper=r["wave"], old_radius=number(r["radius"]), old_fpp=number(r["fpp"]), old_snr=number(r["snr"]), verdict="not done yet", radius=None, radius_err=None, change=None, off=None, fpp=None, snr=None, stands_in_the_way="", record="" if d is None else d.name)
        v = verdict.read(d/"verdict.json") if d else None
        for n, s in (v or {}).get("signals", {}).items():
            planet = verdict.read(d/f"planet_{n}.json") or {}
            now = verdict.number(planet, "period") or next((number(x.get("period")) for x in (verdict.read(d/"signals.json") or {}).get("signals", []) if str(x["number"]).zfill(2) == n), None)
            if same(P, now):
                size, err = verdict.number(planet, "planet_radius"), ((planet.get("values") or {}).get("planet_radius") or {}).get("err_plus")
                snr = next((number(x["why"].split()[0]) for x in s["rules"] if x["rule"].startswith("the signal is at least")), None)
                row.update(verdict=s["verdict"], radius=size, radius_err=err, fpp=verdict.number(verdict.read(d/f"fpp_{n}.json"), "fpp"), snr=snr, stands_in_the_way="; ".join(words.falls(x) for x in s["rules"] if x["state"] != verdict.YES))
                if size and row["old_radius"]:
                    row.update(change=size/row["old_radius"]-1, off=abs(size-row["old_radius"])/err if err else None)
        out.append(row)
    rank = {"FALSE POSITIVE": 0, "UNDECIDED": 1, "TO BE EXPLAINED": 2, "CANDIDATE": 3, "VALIDATED": 4, "not done yet": 5}
    return sorted(out, key=lambda r: (rank[r["verdict"]], -abs(r["change"] or 0)))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("what", choices=("list", "signals", "table"))
    ap.add_argument("folder", type=Path)
    a = ap.parse_args()
    try:
        own = planets()
        need(own, "the registry has no planet that was published, submitted or is ready")
        a.folder.mkdir(parents=True, exist_ok=True)
        if a.what == "list":
            for name, head, rows in (("ours.csv", list(own[0]), [list(r.values()) for r in own]), ("stars.csv", ["signal"], [[s] for s in one_name(own)])):
                with (a.folder/name).open("w", newline="") as f:
                    csv.writer(f, lineterminator="\n").writerows([head, *rows])
            print(f"{len(own)} planets of {len(set(r['tic'] for r in own))} stars")
        elif a.what == "signals":
            print(f"{feed(a.folder, own)} planets that no public list has were put into their records")
        else:
            rows = compared(a.folder, own)
            with (a.folder/"compared.csv").open("w", newline="") as f:
                w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(rows)
            done = [r for r in rows if r["verdict"] != "not done yet"]
            n = lambda x, form: "-" if x is None else format(x, form)
            for r in done:
                print(f"{str(r['planet']):18} {r['status'][:9]:9} {r['verdict']:14} radius {n(r['old_radius'], '.2f'):>5} -> {n(r['radius'], '.2f'):>5} ({n(r['change'] and 100*r['change'], '+.0f')} %)  FPP {n(r['old_fpp'], '.2g')} -> {n(r['fpp'], '.2g')}  {r['stands_in_the_way'][:130]}")
            print(f"{len(done)} of {len(rows)} planets done: "+", ".join(f"{sum(r['verdict'] == k for r in done)} {k.lower()}" for k in ("VALIDATED", "CANDIDATE", "TO BE EXPLAINED", "FALSE POSITIVE", "UNDECIDED")))
        return 0
    except (ValueError, OSError, KeyError, sqlite3.Error) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
