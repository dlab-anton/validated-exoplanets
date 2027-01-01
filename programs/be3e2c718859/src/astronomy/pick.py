"""Which candidates are worth a record? The strongest open ones, from the lists that tools/prior keeps here. No question goes out.

  tools/pick [--most 40] [--snr 20] [--out FILE.csv]
  tools/pick --exam 12 --out FILE.csv       as many settled planets and as many settled false alarms, drawn by lot: does the pipeline tell them apart?

  tools/pick --sizes FOLDER                 our sizes of settled planets against those that others published

A candidate is left out as soon as one reason is found, and every reason is counted: settled by somebody already, called a false alarm, too large to tell from a
small star, too weak, no sharp image, or already worked on in this project. What is left is ordered by how much evidence is there, because a strong
case for forty planets is worth more than a weak one for two hundred.
"""
import argparse
import collections
import csv
import datetime
import io
import json
from pathlib import Path
import random
import re
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need

LISTS = HERE.parents[1]/".local/prior/lists"
PROJECT = Path.home()/"Projects/exoplanet.md/data/exoplanet_registry.db"
SETTLED = r"(?i)\b(?:CP|KP)\b"
ALARM = r"(?i)\b(?:FP|FA|EB|NEB|SB[12]?|APC)\b"


def rows(shelf, name):
    """The rows of one list, each as a dictionary."""
    path = Path(shelf)/name/"index.sqlite"
    if not path.is_file():
        return []
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        out = []
        for head, text, place in db.execute("select head, text, place from row"):
            if head == "json":
                out.append(json.loads(text))
            elif head and head.startswith(","):
                keys = next(csv.reader(io.StringIO(head[1:])))
                out.append(dict(zip(keys, next(csv.reader(io.StringIO(text)))), _place=place))
        return out
    finally:
        db.close()


def number(x):
    try:
        v = float(x)
        return v if v == v else None
    except (TypeError, ValueError):
        return None


def digits(x):
    m = re.search(r"\d{4,}", str(x or ""))
    return m and str(int(m[0]))


def same(p, q):
    """The same period, or a simple ratio of it."""
    return bool(p and q) and any(abs(p/q/r-1) < .002 for r in (1, .5, 2, 1/3, 3))


def settled(shelf):
    """Every planet that a list calls confirmed or validated: number of the star in the TESS catalogue, period, and who says so."""
    out = collections.defaultdict(list)
    for r in rows(shelf, "nea_ps"):
        if "Candidate" not in r.get("soltype", "") and digits(r.get("tic_id")):
            out[digits(r["tic_id"])].append((number(r.get("pl_orbper")), "NASA Exoplanet Archive"))
    for r in rows(shelf, "auto_fpp"):
        if r.get("kind") == "validated":
            out[digits(r.get("tic_id"))].append((number(r.get("period_days")), "auto-fpp"))
    for r in rows(shelf, "raven"):
        if "val" in r.get("_place", "").rsplit("/", 1)[-1][:4]:
            k = next((k for k in r if re.fullmatch(r"(?i)tic(?:_?id)?", str(k))), None)
            p = next((k for k in r if re.search(r"(?i)^per|(?:^|_)per(?:iod)?$", str(k)) and not re.search(r"(?i)err|unc", str(k))), None)
            if k:
                out[digits(r[k])].append((number(r.get(p)), "RAVEN"))
    return out


def worked_on(path=PROJECT):
    """Stars of this project's own registry, whatever became of them."""
    if not Path(path).is_file():
        return set()
    db = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        text = " ".join(" ".join(map(str, r)) for r in db.execute("select wave_id, title from waves"))+" ".join(f" TIC {r[0]} {r[1]}" for r in db.execute("select tic, toi_label from planets"))
    finally:
        db.close()
    return {f"TIC {int(n)}" for n in re.findall(r"(?i)tic[ _-]?(\d{4,})", text)} | {f"TOI {int(n)}" for n in re.findall(r"(?i)toi[ _-]?(\d+)", text)}


def choose(table, known, own, snr=20.):
    """(chosen, reasons counted). The first reason found is the one that counts."""
    left, why = [], collections.Counter()
    many = collections.Counter(r["TIC ID"] for r in table if not re.search(ALARM, r.get("TFOPWG Disposition", "")))
    for r in table:
        tic, period, size, strong = r["TIC ID"], number(r["Period (days)"]), number(r["Planet Radius (R_Earth)"]), number(r["Planet SNR"])
        state = " ".join((r.get("TFOPWG Disposition", ""), r.get("TESS Disposition", "")))
        image, light, spec = (int(number(r[k]) or 0) for k in ("Imaging Observations", "Time Series Observations", "Spectroscopy Observations"))
        sectors = len([s for s in re.split(r"[,;]", r.get("Sectors", "")) if s.strip()])
        who = next((w for p, w in known.get(str(int(tic)), []) if same(period, p) or p is None), None)
        reason = ("called confirmed or known by TFOP" if re.search(SETTLED, state) else "called a false alarm" if re.search(ALARM, state) else f"settled in {who}" if who else "worked on in this project" if f"TIC {int(tic)}" in own or f"TOI {r['TOI'].split('.')[0]}" in own
                  else "no period" if not period else "larger than 8 Earth radii, or no size" if not size or size >= 8 else f"signal below {snr:g} times the noise, or not given" if not strong or strong < snr else "no sharp image" if not image else "fewer than two sectors" if sectors < 2 else None)
        if reason:
            why[reason] += 1
            continue
        heat = number(r.get("Planet Insolation (Earth Flux)"))
        mild = bool(heat and .2 <= heat <= 1.8)
        score = min(strong, 100)/10+2*min(image, 4)+min(light, 8)*.8+min(spec, 4)*.8+min(sectors, 12)*.3+(3 if many[tic] > 1 else 0)+(4 if mild else 0)+(2 if size < 1.8 else 0)
        left.append(dict(score=round(score, 1), signal=f"TOI-{r['TOI']}", tic=str(int(tic)), period_days=period, radius_earth=size, signal_to_noise=strong, images=image, ground=light, spectra=spec, sectors=sectors, tess_mag=number(r["TESS Mag"]), planets_listed=many[tic],
                         mild="yes" if mild else "", comment=" ".join(r.get("Comments", "").split())[:160]))
    return sorted(left, key=lambda x: (-x["score"], x["signal"])), why


def exam(table, n, snr=20., seed=1, below=None):
    """Settled cases that look alike on paper: small, strong, with a sharp image. Half are planets that others confirmed, half are false alarms. The answer stands in the list, and no program of the pipeline reads it."""
    kinds = {"planet": [], "false alarm": []}
    for r in table:
        state, size, strong = r.get("TFOPWG Disposition", ""), number(r["Planet Radius (R_Earth)"]), number(r["Planet SNR"])
        if size and size < 8 and strong and strong >= snr and (below is None or strong < below) and (number(r["Imaging Observations"]) or 0) >= 1 and number(r["Period (days)"]):
            kind = "planet" if re.fullmatch(r"(?:CP|KP)", state) else "false alarm" if re.fullmatch(r"(?:FP|FA)", state) else None
            if kind:
                kinds[kind].append(dict(signal=f"TOI-{r['TOI']}", tic=str(int(r["TIC ID"])), answer=kind, period_days=number(r["Period (days)"]), radius_earth=size, signal_to_noise=strong, comment=" ".join(r.get("Comments", "").split())[:160]))
    out = []
    for kind, some in kinds.items():
        stars = sorted({x["tic"] for x in some})
        random.Random(f"{seed} {kind}").shuffle(stars)
        out += [next(x for x in some if x["tic"] == s) for s in stars[:n]]
    random.Random(seed).shuffle(out)
    return out, {k: len(v) for k, v in kinds.items()}


def sizes(folder, published):
    """Our radius of each measured planet against every published one of the same star and period."""
    by, out = collections.defaultdict(list), []
    for r in published:
        if digits(r.get("tic_id")) and number(r.get("pl_rade")) and number(r.get("pl_orbper")):
            by[digits(r["tic_id"])].append(r)
    for p in sorted(Path(folder).glob("*/planet_[0-9][0-9].json")):
        v, who = json.loads(p.read_text())["values"], p.parent/"identity.json"
        tic = str(json.loads(who.read_text()).get("tic")) if who.is_file() else None
        size, period = v.get("planet_radius"), (v.get("period") or {}).get("value")
        theirs = sorted((number(r["pl_rade"]), r["pl_name"]) for r in by.get(tic, []) if period and abs(number(r["pl_orbper"])/period-1) < .005)
        if size and theirs:
            mid = theirs[len(theirs)//2][0]
            out.append(dict(planet=theirs[0][1], ours=size["value"], err=size["err_plus"], low=theirs[0][0], high=theirs[-1][0], middle=mid, count=len(theirs), off=size["value"]/mid-1))
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("--most", type=int, default=40)
    ap.add_argument("--snr", type=float, default=20.)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--sizes", type=Path, metavar="FOLDER")
    ap.add_argument("--exam", type=int, metavar="N")
    ap.add_argument("--below", type=float, help="with --exam: only signals weaker than this, to see how far down the rules can be trusted")
    a = ap.parse_args()
    try:
        table = rows(LISTS, "exofop_toi")
        need(table, "the TOI table is not here: tools/prior --refresh first")
        meta = json.loads((LISTS/"exofop_toi/meta.json").read_text())
        if a.sizes:
            got = sizes(a.sizes, rows(LISTS, "nea_ps"))
            need(got, "no planet here has a published size")
            for r in got:
                print(f"  {r['planet']:16} ours {r['ours']:5.2f} +-{r['err']:.2f}   others {r['low']:.2f} to {r['high']:.2f}, middle {r['middle']:.2f} of {r['count']}   {100*r['off']:+.0f} %")
            far = sorted(abs(r["off"]) for r in got)
            print(f"{len(got)} planets, half of them within {100*far[len(far)//2]:.0f} per cent of the middle published size, {sum(x < .1 for x in far)} within 10")
            return 0
        if a.exam:
            chosen, count = exam(table, a.exam, a.snr, below=a.below)
            print(f"drawn from {count['planet']} planets and {count['false alarm']} false alarms")
            for r in chosen:
                print(f"  {r['signal']:12} {r['answer']:12} {r['period_days']:9.4f} d {r['radius_earth']:5.2f} R_E {r['signal_to_noise']:5.0f} sigma  {r['comment'][:90]}")
            need(a.out, "--out FILE.csv keeps the list")
            with a.out.open("w", newline="") as f:
                w = csv.DictWriter(f, list(chosen[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(chosen)
            return 0
        chosen, why = choose(table, settled(LISTS), worked_on(), a.snr)
        print(f"{len(table)} candidates in the list of {meta['at'][:10]}, {len(chosen)} are open and strong")
        for k, n in why.most_common():
            print(f"  {n:5} left out: {k}")
        for r in chosen[:a.most]:
            print(f"  {r['score']:5} {r['signal']:12} {r['period_days']:9.4f} d {r['radius_earth']:5.2f} R_E  {r['signal_to_noise']:5.0f} sigma  {r['images']} images {r['ground']} ground {r['spectra']} spectra {r['sectors']:2} sectors{'  mild' if r['mild'] else ''}{'  several planets' if r['planets_listed'] > 1 else ''}")
        if a.out and chosen:
            with a.out.open("w", newline="") as f:
                w = csv.DictWriter(f, list(chosen[0]), lineterminator="\n")
                w.writeheader()
                w.writerows(chosen)
            print(a.out)
        return 0
    except (ValueError, OSError, sqlite3.Error) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
