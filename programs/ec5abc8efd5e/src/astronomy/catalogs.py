"""Is every catalogue value in the bundle what the live catalogue has under that very ID? No model takes part.

Every record in the bundle's JSON and CSV files that carries a Gaia or TIC number is held against the live row of that
number: Gaia DR4, DR3 and DR2 at ESA, the TIC at MAST. So each neighbour and each control star is checked too, not only the host.
The host is checked as a whole: do its TOI, TIC and Gaia numbers belong to one star?

  OK        equal to the last digit the file gives, in the release it names, or in one of them if it names none
  DIFFERS   the catalogue has another value under this number
  HOST      the numbers of the host do not belong together
  GONE      the live catalogue has no such number

What a file calls a difference, a corrected value or an own estimate is no catalogue value and is left out. tools/numbers
then carries the values from the files to the paper.
"""
import argparse
import collections
import csv
import datetime
import json
import math
from pathlib import Path
import re
import sqlite3
import sys
import urllib.parse

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import archives

KEPT = HERE.parents[1]/".local/catalogs.sqlite"
FRESH, PART = 30, 2000    # days, and numbers in one question
ESA, MAST, NEA = "https://gea.esac.esa.int/tap-server/tap/sync", "https://mast.stsci.edu/api/v0/invoke", "https://exoplanetarchive.ipac.caltech.edu/TAP/sync"
GAIA = ("ra", "dec", "parallax", "parallax_error", "pmra", "pmra_error", "pmdec", "pmdec_error", "ruwe", "phot_g_mean_mag", "phot_bp_mean_mag", "phot_rp_mean_mag", "bp_rp", "radial_velocity", "radial_velocity_error",
        "ipd_frac_multi_peak", "ipd_gof_harmonic_amplitude", "astrometric_excess_noise", "rv_nb_transits")
TIC = ("ra", "dec", "Tmag", "GAIAmag", "gaiabp", "gaiarp", "Vmag", "Jmag", "Hmag", "Kmag", "plx", "pmRA", "pmDEC", "GAIA")
OLD = GAIA[:8]+GAIA[9:15]+GAIA[17:18]    # what DR2 has under the same name
NAMES = {"plx": "parallax", "g": "phot_g_mean_mag", "gmag": "phot_g_mean_mag", "phot_g_mean": "phot_g_mean_mag", "bp": "phot_bp_mean_mag", "phot_bp_mean": "phot_bp_mean_mag", "rp": "phot_rp_mean_mag", "phot_rp_mean": "phot_rp_mean_mag",
         "ipd": "ipd_frac_multi_peak", "mp": "ipd_frac_multi_peak", "ipd_harm": "ipd_gof_harmonic_amplitude", "rv": "radial_velocity"}
EPOCH = {"DR4": 2017.5, "DR3": 2016.0, "DR2": 2015.5, "TIC": 2000.0}
NUMBER = re.compile(r"[0-9]{15,19}$")


def column(key):
    """The catalogue column a key of a file means and the release it names, or None. "e_pmra_dr3" and "pmra3_err" are both pmra_error of DR3."""
    k = key.lower().strip()
    if re.search(r"delta|^d_?(?:pm|g|rp|ra|dec|plx)|diff|corr|minus|sig|snr|floor|adopt|total|resid|mean_|median|field|bias|zpt|ratio|j20|offset|sep|est|_n_|pred", k) and not re.match(r"phot_(?:g|bp|rp)_mean_mag", k):
        return None
    k = re.sub(r"^(?:gaia_?)?(?:tic_)?(?=[a-z])", "", k) if k.startswith("gaia_") else k
    release = None
    m = re.search(r"(?:^|_)e?dr([234])(?=_|$)", k)
    if m:
        release, k = "DR"+m[1], (k[:m.start()]+k[m.end():]).strip("_")
    k = re.sub(r"_?(?:mas_?yr|mas_per_yr|mas|kms|km_s|deg|mag)$", "", k)
    wrong = False
    for pattern in (r"^e_", r"^err_", r"_(?:err|error|e)$", r"^e(?=pm(?:ra|dec)[34]?$)"):
        if re.search(pattern, k):
            k, wrong = re.sub(pattern, "", k), True
    m = re.fullmatch(r"([a-z_]+?)_?([34])(?:_([a-z]+))?", k)
    if m and release is None:
        release, k = "DR"+m[2], m[1]+("_"+m[3] if m[3] else "")
    k = re.sub(r"_?(?:mas_?yr|mas|kms|deg|mag)$", "", k)
    k = NAMES.get(k, k)
    k += "_error" if wrong else ""
    return (k, release) if k in GAIA else None


def records(folder):
    """Every record with a catalogue number: (file, kind, number, {key: value as written})."""
    out = []
    def walk(x, name):
        if isinstance(x, dict):
            flat = {k: v for k, v in x.items() if not isinstance(v, (dict, list, bool)) and v is not None}
            ids = {k: str(v) for k, v in flat.items() if re.search(r"(?i)source_?id|gaia", k) and NUMBER.match(str(v))}
            # The record of a star that also names its neighbour. The values are not the neighbour's.
            ids = {k: v for k, v in ids.items() if not re.search(r"(?i)neighbou?r|nearest|companion|rival|dominant|secondary", k)}
            if any(re.fullmatch(r"(?i)gaiamag|umag|rmag|imag|tmag|e_gmag", k) for k in flat):
                # Among the magnitudes of other surveys, g is the one of Sloan.
                flat = {k: v for k, v in flat.items() if k not in ("gmag", "gMag", "g_mag_sdss")}
            if ids:
                out.append((name, "GAIA", ids, flat))
            else:
                tic = [str(v).removesuffix(".0") for k, v in flat.items() if re.fullmatch(r"(?i)tic(?:[_ ]?id)?|id", k) and re.fullmatch(r"[0-9]{4,10}(?:\.0)?", str(v))]
                if tic and sum(k in TIC for k in flat) >= 3:
                    out.append((name, "TIC", {"TIC": tic[0]}, flat))
            for v in x.values():
                walk(v, name)
        elif isinstance(x, list):
            for v in x:
                walk(v, name)
    for p in sorted(Path(folder).rglob("*")):
        if not p.is_file() or "raw_inputs" in p.parts or "__pycache__" in p.parts or p.stat().st_size > 2e7:
            continue
        try:
            if p.suffix == ".json":
                # Kept as text, because the last digit a file gives says how exact it wants to be.
                walk(json.loads(p.read_text(), parse_float=str, parse_int=str), str(p.relative_to(folder)))
            elif p.suffix == ".csv":
                with p.open(newline="", errors="replace") as f:
                    for row in csv.DictReader(line for line in f if not line.startswith("#")):
                        walk({k: v for k, v in row.items() if k and isinstance(v, str) and v.strip()}, str(p.relative_to(folder)))
        except (ValueError, OSError, csv.Error):
            continue
    return out


# ---- live ----

def post(url, data, timeout=300):
    return archives.load(url, timeout, data=urllib.parse.urlencode(data), tries=5).decode()


def live(wanted, ask=post, today=None):
    """{(catalogue, number): row or None}. What was asked for in the last weeks comes from the disk."""
    today = (today or datetime.date.today())
    KEPT.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(KEPT)
    db.execute("CREATE TABLE IF NOT EXISTS live (catalogue TEXT, number TEXT, day TEXT, row TEXT, PRIMARY KEY (catalogue, number))")
    out, old = {}, (today-datetime.timedelta(days=FRESH)).isoformat()
    for cat, number, row in db.execute("SELECT catalogue, number, row FROM live WHERE day >= ?", (old,)):
        if (cat, number) in wanted:
            out[cat, number] = json.loads(row)
    for cat in ("DR4", "DR3", "DR2", "TIC"):
        missing = sorted(n for c, n in wanted-set(out) if c == cat)
        for i in range(0, len(missing), PART):
            part = missing[i:i+PART]
            if cat == "TIC":
                said = json.loads(ask(MAST, dict(request=json.dumps(dict(service="Mast.Catalogs.Filtered.Tic", format="json", pagesize=5000, page=1, params=dict(columns=",".join(("ID",)+TIC), filters=[dict(paramName="ID", values=part)]))))))
                need(said.get("status") == "COMPLETE", "MAST did not finish: "+str(said.get("msg") or said.get("status")))
                rows = {str(r["ID"]): {k: r.get(k) for k in TIC} for r in said["data"]}
            else:
                table = f"gaia{cat.lower()}.gaia_source"
                text = ask(ESA, dict(REQUEST="doQuery", LANG="ADQL", FORMAT="csv", MAXREC="5000", QUERY=f"SELECT source_id,{','.join(OLD if cat == 'DR2' else GAIA)} FROM {table} WHERE source_id IN ({','.join(part)})"))
                need(text.startswith("source_id"), "ESA did not answer with a table: "+" ".join(text.split())[:200])
                rows = {r.pop("source_id"): r for r in csv.DictReader(text.splitlines())}
            for n in part:
                out[cat, n] = rows.get(n)
                db.execute("INSERT OR REPLACE INTO live VALUES (?, ?, ?, ?)", (cat, n, today.isoformat(), json.dumps(rows.get(n))))
            db.commit()
    db.close()
    return out


# ---- compare ----

def number(x):
    try:
        v = float(x)
        return v if math.isfinite(v) else None
    except (TypeError, ValueError):
        return None


def same(text, real):
    """Equal to the last digit the file gives."""
    v, r = number(text), number(real)
    if v is None or r is None:
        return None
    digits = len(re.sub(r"[eE].*", "", str(text)).partition(".")[2]) if "e" not in str(text).lower() else 12
    # The catalogue keeps some values in single precision.
    return abs(v-r) <= max(.501*10**-digits, 2e-6*abs(r))


def place(ra, dec, row, cat, year=None):
    """How far the file's place is from the live one in arcseconds, at the best epoch between 1991 and 2032 or at the one named."""
    ra0, dec0 = number(row["ra"]), number(row["dec"])
    pr, pd = number(row.get("pmra", row.get("pmRA"))) or 0, number(row.get("pmdec", row.get("pmDEC"))) or 0
    dx, dy = ((ra-ra0+180) % 360-180)*math.cos(math.radians(dec0))*3600, (dec-dec0)*3600
    best = None
    for t in ([year-EPOCH[cat]] if year else [y/4-EPOCH[cat] for y in range(1991*4, 2032*4)]):
        off = math.hypot(dx-pr*t/1000, dy-pd*t/1000)
        best = off if best is None else min(best, off)
    return best


def compare(recs, rows):
    bad, good, skipped = [], collections.Counter(), collections.Counter()
    for name, kind, ids, flat in recs:
        if kind == "TIC":
            row = rows.get(("TIC", ids["TIC"]))
            if row is None:
                bad.append(("GONE", name, "TIC "+ids["TIC"], "", "", ""))
                continue
            for k in TIC[2:-1]:
                if k in flat and same(flat[k], row[k]) is not None:
                    if same(flat[k], row[k]):
                        good["TIC"] += 1
                    else:
                        bad.append(("DIFFERS", name, "TIC "+ids["TIC"], k, flat[k], row[k]))
            ra, dec = number(flat.get("ra")), number(flat.get("dec"))
            if ra is not None and dec is not None:
                off = place(ra, dec, row, "TIC")
                if off > .6:
                    bad.append(("DIFFERS", name, "TIC "+ids["TIC"], "place", f"{flat['ra']} {flat['dec']}", f"{off:.1f} arcsec away"))
                else:
                    good["TIC"] += 1
            continue
        # A record can carry the numbers of two releases. Each value is held against all rows it could come from.
        mine = {(cat, n): rows[cat, n] for n in set(ids.values()) for cat in ("DR4", "DR3", "DR2") if rows.get((cat, n))}
        if not mine:
            bad.append(("GONE", name, "Gaia "+"/".join(sorted(set(ids.values()))), "", "", ""))
            continue
        for k, v in flat.items():
            c = column(k)
            if not c or c[0] in ("ra", "dec"):
                continue
            names = ("ipd_frac_multi_peak", "ipd_gof_harmonic_amplitude") if re.match(r"(?i)ipd_?[34]?$", k) else c[:1]    # which of the two a file means
            reals = [(cat, r.get(name)) for name in names for (cat, _), r in mine.items() if c[1] in (None, cat) and number(r.get(name)) is not None]
            checks = [same(v, r) for _, r in reals]
            if not reals or None in checks:
                skipped["not in the catalogue"] += number(v) is not None
            elif any(checks):
                good["Gaia"] += 1
            else:
                bad.append(("DIFFERS", name, "Gaia "+"/".join(sorted(set(ids.values()))), k, v, " or ".join(f"{r} ({cat})" for cat, r in reals)))
        for a in flat:
            low = a.lower()
            if not re.match(r"(?:gaia_)?ra(?:$|_deg|_icrs|_j20|_dr[34]|j20)", low) or re.search(r"err|hms|sex|str", low):
                continue
            b = next((k for k in flat if k.lower() == re.sub(r"ra(?=$|_|j)", "dec", low, count=1)), None)
            ra, dec = number(flat[a]), number(flat.get(b))
            if ra is None or dec is None:
                continue
            m = re.search(r"j?(20[0-2][0-9])(?:[p._]?([0-9]))?", low)
            year = float(f"{m[1]}.{m[2] or 0}") if m else None
            off = min(place(ra, dec, r, cat, year) for (cat, _), r in mine.items())
            # JSON drops the zeros at the end, so the longer of the two says how exact they are.
            digits = max(len(str(flat[x]).partition(".")[2]) for x in (a, b))
            if off > .06+3600*10**-digits:
                bad.append(("DIFFERS", name, "Gaia "+"/".join(sorted(set(ids.values()))), a, f"{flat[a]} {flat[b]}", f"{off:.2f} arcsec away"+(f" at {year}" if year else "")))
            else:
                good["Gaia"] += 1
    return bad, good, skipped


def host(folder, rows_of, ask=post):
    """The TOI, TIC and Gaia numbers in the title and the abstract must be one star."""
    texs = [p for p in Path(folder).glob("*.tex") if "\\begin{document}" in p.read_text(errors="replace")]
    if len(texs) != 1:
        return [("NOT CHECKED", "needs one .tex")]
    text = re.sub(r"[~{}\\$]|,(?=[0-9]{3})", " ", texs[0].read_text(errors="replace"))
    # The host is named first. A neighbour can be named more often.
    body = text[text.find("begin document"):] if "begin document" in text else text
    tic = [(x, 1) for x in re.findall(r"TIC\s*([0-9]{4,10})\b", body)[:1]]
    gaia = [(x, 1) for x in re.findall(r"(?<![0-9])(?!1237[0-9]{15}(?![0-9]))([0-9]{17,19})(?![0-9])", body)[:1]]
    if not tic or not gaia:
        return [("NOT CHECKED", "the paper does not name both a TIC and a Gaia number")]
    tic, gaia = tic[0][0], gaia[0][0]
    rows = rows_of({("TIC", tic), ("DR4", gaia), ("DR3", gaia)})
    t, g, cat = rows["TIC", tic], rows["DR4", gaia] or rows["DR3", gaia], "DR4" if rows["DR4", gaia] else "DR3"
    if not t or not g:
        return [("HOST", f"{'TIC '+tic if not t else 'Gaia '+gaia} is not in the live catalogue")]
    out, off = [], place(number(t["ra"]), number(t["dec"]), g, cat, 2000.)
    out.append(("OK" if off < 1.5 else "HOST", f"TIC {tic} and Gaia {gaia} are {off:.2f} arcsec apart"))
    toi = collections.Counter(m for m in re.findall(r"TOI[-\s]*([0-9]{3,5})(?:\.0[0-9])?\b", text)).most_common(1)
    if toi and re.search(r"TOI", text[:text.find("abstract")+3000] if "abstract" in text else text[:4000]):
        said = ask(NEA, dict(query=f"select distinct tid from toi where toi between {toi[0][0]} and {int(toi[0][0])+.99}", format="csv")).split()
        tids = [x for x in said[1:] if x.isdigit()]
        if tids:
            out.append(("OK" if tic in tids else "HOST", f"TOI-{toi[0][0]} is TIC {'/'.join(tids)} in the archive"))
    return out


def numbers(recs):
    return {(cat, n) for _, kind, ids, _ in recs for n in ids.values() for cat in (("DR4", "DR3") if kind == "GAIA" else ("TIC",))}


def check(folder, ask=post):
    recs = records(folder)
    rows = live(numbers(recs), ask)
    bad, good, skipped = compare(recs, rows)
    # DR2 is only asked where the other two do not explain a value.
    odd = {n for x in bad if x[2].startswith("Gaia") for n in x[2][5:].split("/")} | {n for _, kind, ids, flat in recs if kind == "GAIA" and any((column(k) or (0, 0))[1] == "DR2" or "dr2" in k.lower() for k in flat) for n in ids.values()}
    if odd:
        rows.update(live({("DR2", n) for n in odd}, ask))
        bad, good, skipped = compare(recs, rows)
    return dict(folder=str(folder), records=len(recs), bad=bad, good=dict(good), skipped=dict(skipped), host=host(folder, lambda w: live(w, ask), ask))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("bundle", nargs="+", type=Path)
    ap.add_argument("--json", action="store_true")
    args, worst = ap.parse_args(), 0
    if len(args.bundle) > 1:    # few large questions are much faster than many small ones
        try:
            live(set().union(*(numbers(records(b)) for b in args.bundle)))
        except (ValueError, OSError) as exc:
            print("not everything could be asked at once:", exc, file=sys.stderr)
    for b in args.bundle:
        try:
            r = check(b)
        except (ValueError, OSError, sqlite3.Error) as exc:
            print(b.name, "· HOLD", exc)
            worst = 2
            continue
        wrong = [h for h in r["host"] if h[0] == "HOST"]
        worst = max(worst, 1 if r["bad"] or wrong else 0 if r["good"] else 2)
        if args.json:
            print(json.dumps(r, ensure_ascii=False))
            continue
        print(b.name, "·", r["records"], "records ·", sum(r["good"].values()), "values OK ·", sum(x[0] == "DIFFERS" for x in r["bad"]), "DIFFERS ·", sum(x[0] == "GONE" for x in r["bad"]), "GONE · host", "WRONG" if wrong else "OK" if any(h[0] == "OK" for h in r["host"]) else "NOT CHECKED")
        for h in r["host"]:
            if h[0] != "OK":
                print("  "+": ".join(h))
        # The same mistake in a hundred rows is one mistake.
        seen = collections.OrderedDict()
        for x in r["bad"]:
            seen.setdefault((x[0], x[1], x[3]), []).append(x)
        for (state, name, key), some in list(seen.items())[:25]:
            _, _, who, _, a, z = some[0]
            print(f"  {state} {name} {who} {key}".rstrip()+(f": here {a} · live {z}" if a else "")+(f" · and {len(some)-1} more like it" if len(some) > 1 else ""))
    return worst


if __name__ == "__main__":
    raise SystemExit(main())
