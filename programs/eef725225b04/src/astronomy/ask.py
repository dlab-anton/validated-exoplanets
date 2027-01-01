"""Questions to all records at once, in SQL. The database is made from the records for each question and then thrown away, so it cannot be out of date and nobody can write into it.

  tools/ask sources [--check]          service health and waiting stars, optionally refresh due controls
  tools/ask FOLDER ... "select star, signal, radius from signals where verdict = 'VALIDATED' and radius < 1.6"
  tools/ask FOLDER ...                 which tables and columns there are, and how many rows
  tools/ask FOLDER ... "..." --csv     for another program

stars, signals, rules (every rule of every signal), numbers (every measured value), runs (the odds under each change), steps (what ran, when, how long), todo (what is open), files (the data and
their checksums), and earlier (what others say). A folder may hold one record or many.
"""
import argparse
import csv
import json
from pathlib import Path
import sqlite3
import sys

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import pipe as pp
import todo
import verdict

TABLES = dict(
    stars="star tic ra dec tmag distance temperature radius mass density verdicts paper folder",
    signals="star signal name verdict period radius radius_err depth duration transits signal_to_noise insolation temperature fpp fpp_alone nfpp helped_by first_reason periods_that_fit wrong_period period_basis",
    rules="star signal rule state why",
    numbers="star signal name value err_minus err_plus unit how",
    runs="star signal run kind fpp nfpp trials",
    steps="star step state at seconds why",
    todo="star kind what why stops",
    files="star file mission sector sha256 bytes at",
    earlier="star signals says source title url against own_work")


def number(v):
    return v.get("value") if isinstance(v, dict) else v


def rows(folder):
    """(table, row) for one record."""
    folder = Path(folder)
    get = lambda n: verdict.read(folder/f"{n}.json") or {}
    star, who, sun, said = (folder/"star.txt").read_text().strip(), get("identity"), get("star").get("values") or {}, get("verdict").get("signals") or {}
    s = lambda k: number(sun.get(k))
    names = {str(x.get("number")).zfill(2): x.get("name") for x in get("signals").get("signals", [])} if (folder/"signals.json").is_file() else {}
    yield "stars", (star, who.get("tic"), who.get("ra_deg"), who.get("dec_deg"), who.get("tess_mag"), s("star_distance"), s("star_temperature"), s("star_radius"), s("star_mass"), s("star_density"),
                    ", ".join(f"{n} {x['verdict']}" for n, x in said.items()) or None, int((folder/"paper/repository").is_dir()), str(folder))
    for k, v in sun.items():
        if isinstance(v, dict):
            yield "numbers", (star, "", k, v.get("value"), v.get("err_minus"), v.get("err_plus"), v.get("unit"), v.get("how"))
    for n in sorted({p.name[7:9] for p in folder.glob("planet_[0-9][0-9].json")} | set(said)):
        planet, odds, v = verdict.measured_times(get(f"planet_{n}")), get(f"fpp_{n}"), said.get(n) or {}
        p, o, told = planet.get("values") or {}, odds.get("values") or {}, v.get("odds") or {}
        g = lambda k: number(p.get(k))
        error, several = verdict.period_answer(planet, odds, get("prior"), n, get("settle")) if g("period") else (None, None)
        if error is not None:
            p = dict(p, periods_left=dict(value=1, how=verdict.PERIOD_BASIS))
        yield "signals", (star, n, names.get(n), v.get("verdict"), several["period"] if several else g("period"), g("planet_radius"), (p.get("planet_radius") or {}).get("err_plus"), g("depth"), g("duration"), g("transits_used"), verdict.number(planet, "signal_to_noise"),
                          g("insolation"), g("temperature"), told.get("used", number(o.get("fpp"))), number(o.get("fpp")), number(o.get("nfpp")), ", ".join(told.get("signals") or []) or None, next(iter(v.get("because") or []), None), several["count"] if several else None,
                          error, verdict.PERIOD_BASIS if error is not None else None)
        for r in v.get("rules") or []:
            yield "rules", (star, n, r["rule"], r["state"], r.get("why"))
        for k, x in p.items():
            if isinstance(x, dict):
                yield "numbers", (star, n, k, x.get("value"), x.get("err_minus"), x.get("err_plus"), x.get("unit"), x.get("how"))
        for r in odds.get("depends_on") or []:
            yield "runs", (star, n, r["what"], r.get("kind"), r.get("fpp"), r.get("nfpp"), r.get("trials"))
    for k, x in pp.state(folder).items():
        yield "steps", (star, k, x.get("state"), x.get("at"), x.get("seconds"), x.get("why"))
    for i in todo.open_items(folder):
        yield "todo", (star, i["kind"], i["what"], i["why"], int(i["stops"]))
    for f in get("data").get("files") or []:
        yield "files", (star, f["name"], f.get("mission"), f.get("no"), f.get("sha256"), f.get("bytes"), f.get("at"))
    for h in get("prior").get("hits") or []:
        if h.get("signal") == "this":
            yield "earlier", (star, ", ".join(h.get("planets") or []), h.get("what"), h.get("source_name") or h.get("source"), h.get("title"), h.get("url"), h.get("against_words"), int(bool(h.get("own_work"))))


def database(folders):
    db = sqlite3.connect(":memory:")
    for name, columns in TABLES.items():
        db.execute(f"create table {name} ({', '.join(columns.split())})")
    plain = lambda v: v if v is None or isinstance(v, (int, float, str)) else json.dumps(v)
    for p in todo.records(folders):
        for name, row in rows(p):
            db.execute(f"insert into {name} values ({','.join('?'*len(row))})", tuple(map(plain, row)))
    db.commit()
    db.execute("pragma query_only = on")    # a question changes nothing, whatever it says
    return db


def show(head, found, wide=60):
    text = lambda v: "" if v is None else f"{v:.6g}" if isinstance(v, float) else " ".join(str(v).split())
    cells = [[text(v)[:wide] for v in r] for r in found]
    size = [max(map(len, c)) for c in zip(head, *cells)]
    return "\n".join("  ".join(x.ljust(n) for x, n in zip(r, size)).rstrip() for r in [head, ["-"*n for n in size], *cells])


def main():
    if sys.argv[1:2] == ["sources"]:
        import source_watch
        return source_watch.main(sys.argv[2:])
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("folders", nargs="+", help="records or folders of records, and at the end the question")
    ap.add_argument("--csv", action="store_true")
    a = ap.parse_args()
    question = a.folders.pop() if not Path(a.folders[-1]).exists() else None
    try:
        need(a.folders, "a folder with records is needed")
        db = database(a.folders)
        if not question:
            for name, columns in TABLES.items():
                print(f"{name:9} {db.execute(f'select count(*) from {name}').fetchone()[0]:7} rows   {columns.replace(' ', ', ')}")
            return 0
        got = db.execute(question)
        head, found = [d[0] for d in got.description or []], got.fetchall()
        if a.csv:
            csv.writer(sys.stdout, lineterminator="\n").writerows([head, *found])
        else:
            print(show(head, found))
            print(f"{len(found)} rows")
        return 0
    except (ValueError, OSError, sqlite3.Error) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
