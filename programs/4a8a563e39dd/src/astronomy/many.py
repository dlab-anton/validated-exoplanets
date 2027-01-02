"""Many stars, one after another, without anybody looking on.

  tools/many LIST.csv FOLDER [--most N]    the first N stars of a list from tools/pick, each in FOLDER/its name
  tools/many LIST.csv FOLDER --bulk        for hundreds of stars: the cheapest questions first, one line for each signal in FOLDER/bulk.jsonl (bulk.py)
  tools/many FOLDER                        what became of each, as a table and in FOLDER/many.csv

Collecting waits for archives and measuring keeps the processor busy, so the next stars are collected while one is measured. A star that fails is named
and costs nothing but itself. Calling it again goes on where it stopped. FOLDER/stop, an empty file, ends it after the star that is being measured.
"""
import argparse
from concurrent.futures import ThreadPoolExecutor
import csv
import json
from pathlib import Path
import re
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
if __name__ == "__main__":
    import seal
    seal.off_line()
from core import need
import pipe as pp
import ours
import fetch
import together
import raw
import verdict
import words

FEW = 5      # above that, the tables of Gaia are asked for all stars at once
ROUNDS = (60, 300, 900, 1800, 1800)    # seconds before the stars whose archives did not answer are tried again
AHEAD = 3    # stars that are collected at the same time


def stars(table, most=None):
    """The stars of a list, each once, in its order."""
    with Path(table).open(newline="") as f:
        rows = list(csv.DictReader(f))
    need(rows and "signal" in rows[0], "the list needs a column signal, as tools/pick writes it")
    names = list(dict.fromkeys(r["signal"].rsplit(".", 1)[0] if re.search(r"\.\d\d$", r["signal"]) else r["signal"] for r in rows))
    return names[:most] if most else names


def place(folder, star):
    return Path(folder)/re.sub(r"[^a-z0-9]", "", star.lower())


def doubtful(record):
    """Does the star itself already show a sign of a companion, or is it unknown? Then its planet cannot be validated today."""
    p = record/"star.json"
    star = json.loads(p.read_text()) if p.is_file() else {}
    return verdict.companion(star)[0] == "DIFFERS"


def lacks(end, why):
    """Is it an archive that keeps this star waiting? Then another hour may help."""
    return end == "WAITING" or end == "STOPPED" and "data of the star" in why or end == "NO PAPER" and bool(re.search(r"\b(?:followup|fpp|prior) ?\d*", why.split(". The verdict")[0]))


def answered(end, why):
    """Did the star come to an answer? A list with a star left out for an error is not done."""
    return end in ("DECIDED", "JUDGED", "SETTLED", "COLLECTED") or end == "STOPPED" and why.startswith("no signal is listed")


def many(names, folder, pipe=pp.pipe, say=print, only_collect=False, sleep=time.sleep, tidy=False, **how):
    """Collect ahead, measure one at a time. A star whose archives do not answer costs nobody a wait: it is tried again after the others, up to five times, and then measured
    with what is there. The rules do not let it be validated as long as an answer is missing. What each star came to."""
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    out = {}

    def one(star, **more):
        if (folder/"stop").exists():
            return "NOT STARTED", "the file stop is there"
        try:
            got = pipe(star, place(folder, star), say=lambda *_: None, **how, **more)
            if tidy and got[0] in ("DECIDED", "JUDGED"):
                raw.away(place(folder, star))
            return got
        except Exception as exc:    # one broken star may not end the night
            return "BROKEN", f"{type(exc).__name__}: {str(exc)[:200]}"
    new = [s for s in names if not (place(folder, s)/"catalogues.json").is_file()]
    if pipe is pp.pipe and len(new) > FEW:    # Gaia is asked once for all of them
        together.who_are_they(new, folder, fetch, place, say)
        together.together(folder, fetch, say=lambda x: say(x) if "NOT DONE" in x else None)
    last, late = [], list(names)

    def go(some, final=False):
        """One round. Gives the stars that still wait for an answer."""
        waits = []
        with ThreadPoolExecutor(AHEAD) as pool:
            ready = [(s, pool.submit(one, s, collect=True)) for s in some]
            for s, r in ready:
                end, why = r.result()
                if (folder/"ours.csv").is_file():    # planets of ours that no public list has
                    with (folder/"ours.csv").open(newline="") as f:
                        ours.feed(folder, list(csv.DictReader(f)))
                if lacks(end, why) and not final:
                    waits.append(s)
                    continue
                if end in ("COLLECTED", "WAITING") and not only_collect:
                    if doubtful(place(folder, s)):    # one rule fails already, so it can wait until the others are through
                        last.append(s)
                        continue
                    end, why = one(s)
                    if lacks(end, why) and not final:    # what the observers wrote, or the stars behind, did not come. All that is done stays done
                        waits.append(s)
                        continue
                out[s] = (end, why)
                say(f"{s:12} {end} · {why}")
        return waits
    for i, wait in enumerate((0, *ROUNDS)):
        if not late or (folder/"stop").exists():
            break
        if i:
            say(f"{len(late)} stars wait for an archive, next try in {wait//60} minutes: {', '.join(late)[:300]}")
            sleep(wait)
        late = go(late, final=i == len(ROUNDS))
    out.update({s: ("NOT STARTED", "the file stop is there") for s in late})
    again = []
    for s in last:
        out[s] = one(s)
        if lacks(*out[s]):    # they had no second chance: one file of an observer did not come, and the star stayed without a paper (TOI-918)
            again.append(s)
        else:
            say(f"{s:12} {out[s][0]} · {out[s][1]}")
    if again and not (folder/"stop").exists():
        say(f"{len(again)} stars wait for an archive, one more try in {ROUNDS[0]//60} minutes: {', '.join(again)[:300]}")
        sleep(ROUNDS[0])
    for s in again:
        out[s] = one(s)
        say(f"{s:12} {out[s][0]} · {out[s][1]}")
    return out


def row(record):
    """One line for each signal of a record: what it is, and what stands in the way."""
    record = Path(record)
    star, steps = (record/"star.txt").read_text().strip(), pp.state(record)
    minutes = round(sum(s.get("seconds") or 0 for s in steps.values())/60, 1)
    broken = "; ".join(f"{k}: {s.get('why', '')[:80]}" for k, s in steps.items() if s["state"] == "FAILED" and (" " not in k or k.split()[1] in ({n for n, _ in pp.signals(record)} or {k.split()[1]})))
    read = lambda n: json.loads((record/n).read_text()) if (record/n).is_file() else {}
    signals, prior = read("verdict.json").get("signals", {}), read("prior.json").get("code")
    base = dict(star=star, earlier_work={0: "nothing decisive", 2: "search not complete", 3: "settled by somebody"}.get(prior, "not searched"), minutes=minutes, failed=broken, paper="yes" if (record/"paper/repository").is_dir() else "")
    if not signals:
        return [dict(base, signal="", verdict="SETTLED" if prior == 3 else "NOT FINISHED", radius="", fpp_per_cent="", stands_in_the_way="")]
    out = []
    for n, s in signals.items():
        value = lambda f, k: ((read(f).get("values") or {}).get(k) or {}).get("value")
        size, odds = value(f"planet_{n}.json", "planet_radius"), value(f"fpp_{n}.json", "fpp")
        out.append(dict(base, signal=n, verdict=s["verdict"], radius="" if size is None else f"{size:.2f}", fpp_per_cent="" if odds is None else f"{100*odds:.2g}", stands_in_the_way="; ".join(words.falls(r) for r in s["rules"] if r["state"] != "HOLDS")))
    return out


def report(folder):
    rows = [r for p in sorted(Path(folder).glob("*/star.txt")) for r in row(p.parent)]
    need(rows, "no record in this folder")
    keys = ("star", "signal", "verdict", "radius", "fpp_per_cent", "earlier_work", "stands_in_the_way", "failed", "paper", "minutes")
    with (Path(folder)/"many.csv").open("w", newline="") as f:
        w = csv.DictWriter(f, keys, lineterminator="\n")
        w.writeheader()
        w.writerows({k: r[k] for k in keys} for r in rows)
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("list", type=Path)
    ap.add_argument("folder", nargs="?", type=Path)
    ap.add_argument("--most", type=int)
    ap.add_argument("--collect", action="store_true", help="only collect: data, earlier work and the star. The rest needs the processor and can wait")
    ap.add_argument("--even-so", action="store_true", help="measure a signal although somebody has settled it")
    ap.add_argument("--judge", action="store_true", help="stop after the verdict, without a paper")
    ap.add_argument("--lean", action="store_true", help="the odds without runs that only a paper needs: for a test of verdicts over many stars")
    ap.add_argument("--tidy", action="store_true", help="take the raw files of a star out when it is done. tools/raw brings the same ones back")
    ap.add_argument("--allow-slow", action="store_true", help="allow a list to run even if period search must use slow NumPy code")
    ap.add_argument("--bulk", action="store_true", help="for hundreds of stars: the cheapest questions first, each signal ends at the first one that fails, one line for each in FOLDER/bulk.jsonl (bulk.py)")
    ap.add_argument("--to", choices=("settle", "ready", "gates", "odds", "earlier"), default="earlier", help="with --bulk: how far. ready: up to the measuring, which another computer can do then")
    ap.add_argument("--judge-again", nargs="+", default=(), metavar="STAGE", help="with --bulk: signals that ended at this stage are judged once more, because the stage has changed")
    ap.add_argument("--all-stages", action="store_true", help="with --bulk: a star with a sign of a companion goes on to the period, to see what the other stages say")
    ap.add_argument("--workers", type=int, default=AHEAD, help="with --bulk: stars at the same time")
    ap.add_argument("--rounds", type=int, default=len(ROUNDS), help="with --bulk: retry rounds after interruptions or waits (default: 5, maximum: 5, 0: none). Bulk exits with the unanswered count capped at 125")
    a = ap.parse_args()
    try:
        if a.bulk:
            need(a.folder, "--bulk needs the list and the folder")
            need(a.rounds >= 0, "--rounds cannot be negative")
        if a.folder and (a.bulk or not a.collect) and not a.allow_slow:
            # tools/many runs without site packages. Check the very interpreter
            # and cache the pipeline will use, before even collecting a star.
            if subprocess.run([pp.TOOLS/"explain", "--check-fast"]).returncode:
                print("HOLD: fast period search unavailable. Use --allow-slow to proceed with NumPy.", file=sys.stderr)
                return 2
        if a.bulk:
            import bulk
            unanswered = set()
            table, _ = bulk.bulk(a.list, a.folder, place, a.to, a.workers, a.most, a.tidy, lambda x: print(x, flush=True), first=not a.all_stages, again=a.judge_again, rounds=ROUNDS[:a.rounds], unanswered=unanswered)
            for (stage, end), n in table:
                print(f"{n:6} {end:8} {stage}")
            print(f"{len(unanswered)} without an answer", flush=True)
            return min(125, len(unanswered))
        ends = {}
        if a.folder:
            ends = many(stars(a.list, a.most), a.folder, say=lambda x: print(x, flush=True), only_collect=a.collect, tidy=a.tidy, **{k: True for k in ("even_so", "judge") if getattr(a, k)}, **({"quick": "lean"} if a.lean else {}))
        for r in report(a.folder or a.list):
            print(f"{r['star']:12} {r['signal']:2} {r['verdict']:14} {r['radius']:>5} R_E  FPP {r['fpp_per_cent'] or '-':>7} %  {r['minutes']:5} min  {r['stands_in_the_way'][:150]}{'  FAILED '+r['failed'][:120] if r['failed'] else ''}")
        left = [star for star, x in ends.items() if not answered(*x)]
        if a.folder:
            print(f"{len(left)} without an answer", flush=True)
        return min(125, len(left))
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
