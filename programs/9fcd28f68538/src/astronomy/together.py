"""One question to the archive of Gaia for all the stars of a folder, instead of one for each star and each table.

  tools/together LIST.csv FOLDER     finds out who each star is, and then asks each table of Gaia once for all of them

The answers lie in FOLDER/gaia_together. tools/fetch looks there first: a star whose number was in the question takes its own rows from the answer, and
its record keeps them with the question as it was asked. The archive is spared: 25 questions for a hundred stars, and not 2500. What is not here, or
is older than thirty days, is asked for the star alone, as before.
"""
import argparse
import bisect
from concurrent.futures import ThreadPoolExecutor
import csv
import hashlib
import io
import json
from pathlib import Path
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need

SHELF, DAYS, MOST = "gaia_together", 30, 400    # stars in one question
RELEASES = ("dr3", "dr4")


def held(folder, release, table, star, now=None):
    """(what happened, the star's own rows as a table in text), or None when no shared answer speaks about this star."""
    for meta in sorted(Path(folder).glob(f"{release}_{table}_*.json"), reverse=True):
        about = json.loads(meta.read_text())
        body = meta.with_suffix(".csv")
        if star not in about["stars"] or (now or time.time())-about["time"] > DAYS*86400 or not body.is_file():
            continue
        text = body.read_bytes()
        need(hashlib.sha256(text).hexdigest() == about["sha256"], f"{body.name} is not the answer that was written down")
        rows = list(csv.reader(io.StringIO(text.decode())))
        at = rows[0].index("source_id")
        out = io.StringIO()
        csv.writer(out, lineterminator="\n").writerows([rows[0], *(r for r in rows[1:] if r[at] == star)])
        return dict(about["done"], together_with=len(about["stars"])-1, sha256_of_the_whole_answer=about["sha256"]), out.getvalue().encode()
    return None


def spoken(folder, release, table, now=None):
    """Of which stars does a shared answer speak? From what was asked, without a look into the answers: held() reads and checks those when a star takes its rows. To ask held() for a thousand stars and 27 tables took minutes."""
    out = set()
    for meta in Path(folder).glob(f"{release}_{table}_*.json"):
        about = json.loads(meta.read_text())
        if (now or time.time())-about["time"] <= DAYS*86400 and meta.with_suffix(".csv").is_file():
            out.update(about["stars"])
    return out


def ask(net, folder, release, table, stars, fetch):
    """One table, all stars. A row of a star that was not asked for, or a torn line, makes the whole answer void."""
    stars = sorted(set(stars)-spoken(folder, release, table), key=int)
    for i in range(0, len(stars), MOST):
        some = stars[i:i+MOST]
        sql = f"SELECT * FROM gaia{release}.{table} WHERE source_id IN ({', '.join(some)})"
        q = dict(fetch.prior.question(fetch.GAIA+"async", how="job", data="REQUEST=doQuery&LANG=ADQL&FORMAT=csv&PHASE=RUN&QUERY={q}", q=sql), timeout=900, tries=1, unsaved=True)
        done, body = net.ask_now(q, f"{release}_{table}")
        if body is None:
            raise fetch.Failed(f"gaia{release}.{table}: {done['error']}")
        rows = list(csv.reader(io.StringIO(body.decode())))
        if not rows or "source_id" not in rows[0] or any(len(r) != len(rows[0]) for r in rows) or not body.endswith(b"\n"):
            raise fetch.Failed(f"gaia{release}.{table}: the answer is no whole table: {body[:120].decode(errors='replace')!r}")
        at = rows[0].index("source_id")
        if {r[at] for r in rows[1:]}-set(some):
            raise fetch.Failed(f"gaia{release}.{table}: the answer has stars that nobody asked for")
        if table == "gaia_source":    # every star must be in it exactly once. One that is not is left out, and asked for alone
            count = [r[at] for r in rows[1:]]
            some = [s for s in some if count.count(s) == 1]
        digest = hashlib.sha256(body).hexdigest()
        base = Path(folder)/f"{release}_{table}_{digest[:8]}_{hashlib.sha256(' '.join(some).encode()).hexdigest()[:8]}"    # and the stars: a table that knows none of them gives the same empty answer each time, and the last question then took the place of all before (28 December 2026: every second star asked for itself)
        fetch.write(base.with_suffix(".csv"), body)
        keep = {k: v for k, v in done.items() if v not in (None, [], "") and k not in ("form", "file")}
        fetch.write(base.with_suffix(".json"), json.dumps(dict(time=time.time(), stars=some, sha256=digest, done=dict(keep, sent=q["data"]))))
    return len(stars)


def answered(folder, fetch, now=None):
    """A question: has Gaia said everything about the star of this record already, in answers for many stars or in the record itself? It reads what was asked and not the answers, so it is quick for a whole lot."""
    folder = Path(folder)
    has = {f"{r}_{t}": spoken(folder/SHELF, r, t, now) for r in RELEASES for t in ("gaia_source", *(fetch.DR4_TABLES if r == "dr4" else fetch.DR3_TABLES))}

    def ready(at):
        p = Path(at)/"identity.json"
        if not p.is_file():
            return False
        who, record = json.loads(p.read_text()), fetch.Record(p.parent)
        if record.state("identity") != "OK" or not any(who.get(f"gaia_{r}_source_id") for r in RELEASES):
            return False
        gaia_ok = all(not who.get(f"gaia_{r}_source_id") or record.state(f"gaia_{r}") == "OK" or kept(folder/SHELF, f"around_{r}_{who[f'gaia_{r}_source_id']}", now=now) is not None and
                      all(str(who[f"gaia_{r}_source_id"]) in has.get(f"{r}_{t}", ()) for t in ("gaia_source", *(fetch.DR4_TABLES if r == "dr4" else fetch.DR3_TABLES))) for r in RELEASES)
        mast_ok = not who.get("tic") or record.state("data") == "OK" or all(kept(folder/SHELF, fetch.name_of(kind, a), 1, now=now) is not None for kind, a in fetch.asks_of(dict(who)))
        return gaia_ok and mast_ok
    return ready


def together(folder, fetch, net=None, say=print):
    """All tables of both releases for every record in the folder that knows its star and still lacks that release."""
    folder, want = Path(folder), {r: set() for r in RELEASES}
    for p in sorted(folder.glob("*/identity.json")):
        who, record = json.loads(p.read_text()), fetch.Record(p.parent)
        for r in RELEASES:
            if who.get(f"gaia_{r}_source_id") and record.state(f"gaia_{r}") != "OK":
                want[r].add(str(who[f"gaia_{r}_source_id"]))
    net = net or fetch.Net(folder)
    todo = [(r, t) for r in RELEASES if len(want[r]) > 1 for t in ("gaia_source", *(fetch.DR4_TABLES if r == "dr4" else fetch.DR3_TABLES))]

    down = []

    def one(x):
        start = time.monotonic()
        if len(down) > 3:    # the archive does not answer today
            return False
        try:
            n = ask(net, folder/SHELF, *x, want[x[0]], fetch)
            say(f"  gaia{x[0]}.{x[1]}: {n} stars, {time.monotonic()-start:.0f} s")
            return True
        except Exception as exc:    # the star is then asked for alone
            down.append(x)
            say(f"  NOT DONE {type(exc).__name__}: {str(exc)[:240]}")
            return False
    with ThreadPoolExecutor(4) as pool:
        got = list(pool.map(one, todo))
    return sum(got), len(todo)


def who_are_they(names_, folder, fetch, place, say=print):
    """Only the part identity, for each star that has none yet."""
    shelf = fetch.prior.Shelf()
    fetch.prior.renew(fetch.prior.Net(), shelf, 24, None, only={"nea_toi", "exofop_toi", "exofop_ctoi", "nea_ps", "nea_k2", "nea_koi"})

    def one(star):
        at = place(folder, star)
        if (at/"identity.json").is_file() and fetch.Record(at).state("identity") == "OK":
            return
        try:
            fetch.fetch(star, at, again=("identity",), say=lambda *_: None, shelf=shelf)
        except Exception as exc:
            say(f"  {star}: {type(exc).__name__}: {str(exc)[:160]}")
    with ThreadPoolExecutor(6) as pool:
        list(pool.map(one, names_))


MANY = 40    # stars in one question to MAST, and places in one to Gaia: on 27 December 2026 one star took 50 to 270 seconds at MAST, and 40 stars took 18
FRESH = 24*3600    # new sectors come, so the list of observations is of the day


def kept(folder, name, days=DAYS, now=None):
    """What a question for many stars left for one of them: (what happened, body), or None."""
    p = Path(folder)/f"{name}.json"
    if not p.is_file():
        return None
    d = json.loads(p.read_text())
    if (now or time.time())-d["time"] > days*86400:
        return None
    need(hashlib.sha256(d["body"].encode()).hexdigest() == d["sha256"], f"{p.name} is not the answer that was written down")
    return dict(d["done"], bytes=len(d["body"]), sha256=d["sha256"], together_with=d["with"]-1), d["body"].encode()


def keep(folder, name, done, body, many_, fetch):
    fetch.write(Path(folder)/f"{name}.json", json.dumps(dict(time=time.time(), sha256=hashlib.sha256(body.encode()).hexdigest(), done={k: v for k, v in done.items() if v not in (None, [], "") and k not in ("form", "file", "names")}, body=body, **{"with": many_})))


def observations(folder, fetch, net=None, say=print):
    """Everything that MAST has of each star of the folder, 40 stars in one question."""
    folder, net, asks = Path(folder), net or fetch.Net(folder), {}
    for p in sorted(folder.glob("*/identity.json")):
        who, record = json.loads(p.read_text()), fetch.Record(p.parent)
        if who.get("tic") and record.state("data") != "OK":
            for kind, a in fetch.asks_of(dict(who)):
                if kept(folder/SHELF, fetch.name_of(kind, a), 1) is None:
                    asks.setdefault((kind, tuple(a["obs_collection"])), []).append(a["target_name"])
    lots = [(k, some[i:i+MANY]) for k, some in asks.items() for i in range(0, len(some), MANY)]
    good = []

    def one(x):
        (kind, where), some = x
        start = time.monotonic()
        try:
            q = json.dumps(dict(service="Mast.Caom.Filtered", format="json", pagesize=50000, page=1, params=dict(columns="*", filters=[dict(paramName="target_name", values=[n for names in some for n in names]), dict(paramName="obs_collection", values=list(where))])))
            done, body = net.ask_now(dict(fetch.prior.question("https://mast.stsci.edu/api/v0/invoke", data="request={q}", q=q), timeout=180, tries=3, unsaved=True), f"observations_{kind}")    # 40 stars take 1 to 18 seconds, so after three minutes nothing comes any more
            if body is None:
                raise fetch.Failed(done["error"])
            d = fetch.prior.js(body)
            if d.get("status") != "COMPLETE" or len(d["data"]) >= 50000 or (d.get("paging") or {}).get("rowsTotal", len(d["data"])) != len(d["data"]):
                raise fetch.Failed(f"MAST says {d.get('status')} with {len(d['data'])} rows of {(d.get('paging') or {}).get('rowsTotal')}")
            for names in some:
                want = {n.casefold() for n in names}
                rows = [r for r in d["data"] if str(r["target_name"]).casefold() in want]
                keep(folder/SHELF, fetch.name_of(kind, dict(target_name=names)), done, json.dumps(dict(status="COMPLETE", data=rows)), len(some), fetch)
            good.append(len(some))
            say(f"  MAST, observations of {len(some)} stars ({kind}): {len(d['data'])} rows, {time.monotonic()-start:.0f} s")
        except Exception as exc:    # then each star is asked for alone
            say(f"  NOT DONE observations {type(exc).__name__}: {str(exc)[:200]}")
    with ThreadPoolExecutor(2) as pool:
        list(pool.map(one, lots))
    return sum(good), sum(len(s) for _, s in lots)


def around(folder, fetch, net=None, say=print):
    """All stars of Gaia around each star of the folder, many places in one question, with the count of the archive as the proof that no row is missing."""
    folder, net = Path(folder), net or fetch.Net(folder)
    lots = []
    for release in RELEASES:
        want = []
        for p in sorted(folder.glob("*/identity.json")):
            who, record = json.loads(p.read_text()), fetch.Record(p.parent)
            star = who.get(f"gaia_{release}_source_id")
            if star and record.state(f"gaia_{release}") != "OK" and kept(folder/SHELF, f"around_{release}_{star}") is None:
                want.append((star, *fetch.place_for(fetch.person(who), release)))
        lots += [(release, want[i:i+MANY]) for i in range(0, len(want), MANY)]
    good = []

    def one(x):
        release, some = x
        start = time.monotonic()
        try:
            where = f"FROM gaia{release}.gaia_source WHERE "+" OR ".join(f"1=CONTAINS(POINT(ra, dec), CIRCLE({ra:.7f}, {dec:.7f}, {fetch.WIDE/3600:.7f}))" for _, ra, dec in some)
            columns = fetch.NEAR+(fetch.NEAR_DR4 if release == "dr4" else ["non_single_star"])

            def ask(sql):
                done, body = net.ask_now(dict(fetch.prior.question(fetch.GAIA+"async", how="job", data="REQUEST=doQuery&LANG=ADQL&FORMAT=csv&PHASE=RUN&QUERY={q}", q=sql), timeout=900, tries=2, unsaved=True), f"{release}_around")
                if body is None:
                    raise fetch.Failed(done["error"])
                return done, list(csv.reader(io.StringIO(body.decode())))
            done, rows = ask(f"SELECT {', '.join(columns)} {where}")
            _, count = ask(f"SELECT COUNT(*) AS n {where}")
            if rows[0] != columns or any(len(r) != len(columns) for r in rows) or len(rows)-1 != int(count[1][0]):
                raise fetch.Failed(f"{len(rows)-1} rows came, and the archive counts {count[1][0]}")
            a, d = columns.index("ra"), columns.index("dec")
            spots = sorted(((float(r[d]), float(r[a]), r) for r in rows[1:]), key=lambda x: x[0])
            decs = [x[0] for x in spots]
            for star, ra, dec in some:
                low, high = bisect.bisect_left(decs, dec-fetch.WIDE/3600-1e-6), bisect.bisect_right(decs, dec+fetch.WIDE/3600+1e-6)
                near = sorted(((fetch.prior.between(ra, dec, x[1], x[0]), x[2]) for x in spots[low:high]), key=lambda x: x[0])
                near = [(q, r) for q, r in near if q <= fetch.WIDE]
                out = io.StringIO()
                csv.writer(out, lineterminator="\n").writerows([[*columns, "arcsec"], *([*r, repr(q)] for q, r in near)])
                if star not in {r[0] for _, r in near[:200]}:    # it is asked for alone
                    continue
                keep(folder/SHELF, f"around_{release}_{star}", done, out.getvalue(), len(some), fetch)
                good.append(star)
            say(f"  gaia{release}, stars around {len(some)} places: {len(rows)-1} rows, {time.monotonic()-start:.0f} s")
        except Exception as exc:
            say(f"  NOT DONE stars around, {type(exc).__name__}: {str(exc)[:200]}")
    with ThreadPoolExecutor(3) as pool:
        list(pool.map(one, lots))
    return len(good), sum(len(s) for _, s in lots)


def places(stars, fetch, say=print, net=None):
    """Which star of Gaia is it? That is asked by place, twice for each star, and was the slowest question of all. Here once for fifty stars. What does not come is asked for alone later. stars: each with its number as the TESS catalogue is asked for it, dict(ID=...) or dict(KIC=...)."""
    prior, spots = fetch.prior, []
    net = net or prior.Net()

    def spot(star):
        try:
            row, _ = prior.input_catalogue(net, **star)
            return prior.moved(dict(ra=row["ra"], dec=row["dec"], pmra=row.get("pmRA"), pmdec=row.get("pmDEC"), year=2000), 2016) if row else None
        except Exception:
            return None
    with ThreadPoolExecutor(6) as pool:
        spots = [c for c in pool.map(spot, stars) if c]
    for release in ("gaiadr3", "gaiadr4"):
        start = time.monotonic()
        n, wrong = prior.all_at_once(net, spots, release)
        say(f"  {release}, who stands at {len(spots)} places: {n} answers, {time.monotonic()-start:.0f} s"+(f" · NOT DONE {wrong[0][:160]}" if wrong else ""))


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("list", type=Path)
    ap.add_argument("folder", type=Path)
    a = ap.parse_args()
    import fetch
    import many
    try:
        say = lambda x: print(x, flush=True)
        who_are_they(many.stars(a.list), a.folder, fetch, many.place, say)
        got, of = together(a.folder, fetch, say=say)
        print(f"{got} of {of} tables of Gaia answered for all stars at once")
        return 0 if got == of else 1
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
