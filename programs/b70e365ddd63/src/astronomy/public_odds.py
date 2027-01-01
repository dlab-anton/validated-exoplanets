"""What does the public TRICERATOPS say by itself about this light curve and this star? The value stands beside ours in the folder of a planet, so that a reader sees what our own steps change.

  tools/public_odds RECORD NN [--trials 20] [--workers N]      writes public_odds_NN.json into the record

The light curve, the star, the stars around, the aperture and the background stars are those of tools/fpp. Taken away is everything that tools/fpp does beyond the program of Giacalone et al. (2021):
  what Gaia would have shown of an unseen companion, and what speeds say against a pair of stars
  images (there are none in a record that may go out)
  the term for the light of a neighbour (correction in fpp.py)
  our colours of companions
Two values: with every known neighbour as a possible source, as the program does it when nobody tells it more, and without those that the pixels exclude, as its authors do it by hand (`remove_star`).
20 trials, as Collier et al. (2026, section 4.7) take the mean of 20 runs. The scoring is the faster one of fpp.py. Held against the untouched package (tests/check_public_odds.py; TOI-6558.01, one trial, 28 December 2026) the FPP was the same to 1 part in 10,000 and
the NFPP to 3 in 1,000: 0.016199 and 0.016198, 0.0012966 and 0.0012928.
"""
import argparse
from concurrent.futures.process import BrokenProcessPool
import json
from pathlib import Path
import statistics
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
from worker_pool import WorkerPool
import fpp

TRIALS = 20


def _has_orbits(obj):
    """True if any dict key named 'orbits' (or nested value under it) remains anywhere in obj."""
    if isinstance(obj, dict):
        return ("orbits" in obj) or any(_has_orbits(v) for v in obj.values())
    if isinstance(obj, (list, tuple)):
        return any(_has_orbits(v) for v in obj)
    return False


def _record_used_orbits(record, nn):
    """True if the star's saved fpp_NN.json used Gaia DR4 epoch astrometry (orbits.py)."""
    fp = Path(record) / f"fpp_{nn}.json"
    if not fp.is_file():
        return False
    d = json.loads(fp.read_text())
    for c in d.get("checks") or []:
        if isinstance(c, dict) and c.get("what") == "companions that Gaia would have shown":
            why = str(c.get("why") or "")
            if "passages of Gaia DR4" in why or "epoch astrometry" in why:
                return True
    return False


def _strip_orbits(job):
    """Remove orbits.py data from a job dict (stored in job['unseen']['orbits'], fpp.py:2697)
    and return the removed payload (or None if absent). Mutates shallow copies only."""
    job = dict(job)
    removed = job.pop("orbits", None)
    unseen = job.get("unseen")
    if isinstance(unseen, dict):
        unseen = dict(unseen)
        u_rem = unseen.pop("orbits", None)
        if u_rem is not None:
            removed = u_rem
        if unseen.get("only_pictures") and len(unseen) <= 2:
            job.pop("unseen", None)
        else:
            job["unseen"] = unseen
    return job, removed


def jobs(record, nn):
    """Three runs, in the words of fpp.py:
    1. every neighbour (public TRICERATOPS alone, no Gaia limits, no orbits.py)
    2. without excluded neighbours (public TRICERATOPS alone, pixel-excluded neighbours removed)
    3. with_gaia_limits (with Gaia published limits, WITHOUT our unpublished orbits.py step)"""
    rec = Path(record)
    lost = [n["file"] for k in (fpp.read(rec/"catalogues.json") or {}).values() if isinstance(k, dict) and isinstance(n := k.get("neighbours"), dict) and not (rec/n["file"]).is_file()]
    need(not lost, f"public_odds: {', '.join(lost)} named by catalogues.json, not in the record: the stars around would not all be counted")    # without the list of Gaia fpp.scene works with fewer stars and says nothing
    main = fpp.work(rec, nn, say=lambda text: None, only_main=True, gaia=False)
    main = {**main, "light": "T", "right": False, "curves": []}
    main.pop("unseen", None)
    main, _ = _strip_orbits(main)
    gaia_j = fpp.work(rec, nn, say=lambda text: None, only_main=True, gaia=True)
    gaia_j, removed = _strip_orbits(gaia_j)
    need(not _has_orbits(main), "public_odds: orbits still present in public TRICERATOPS job after removal")
    need(not _has_orbits(gaia_j), "public_odds: orbits still present in Gaia-limits job after removal")
    if _record_used_orbits(rec, nn):
        need(removed is not None, f"public_odds: {rec.name} signal {nn} used orbits.py in fpp_{nn}.json, but no orbits payload was found to remove (is gaia_dr4_epoch_astrometry.fits missing?)")
    out = [
        {**main, "name": "every neighbour", "out": []},
        {**main, "name": "without excluded neighbours"},
        {**gaia_j, "name": "with gaia limits"},
    ]
    return [{**j, "key": fpp.signature(j)} for j in out]


def run(record, nn, trials=TRIALS, workers=None):
    record, start = Path(record), time.time()
    all_j = jobs(record, nn)
    pub_all, pub_ex, gaia_j = all_j[0], all_j[1], all_j[2]
    some = [pub_all, gaia_j] if pub_ex["out"] == [] else [pub_all, pub_ex, gaia_j]
    todo = [(j, s) for j in some for s in range(1, trials+1)]
    if workers == 1:
        rows = [fpp.trial(t) for t in todo]
    else:
        with WorkerPool(workers or fpp.room(), "spawn") as pool:
            rows = pool(fpp.trial, todo)
    bad = [r["failed"] for r in rows if r.get("failed")]
    need(not bad, f"{len(bad)} trials failed: {bad[:1]}")
    mean = lambda name, key: statistics.fmean(r[key] for r in rows if r["run"] == name)
    a, b = pub_all["name"], (pub_all["name"] if pub_ex["out"] == [] else pub_ex["name"])
    from importlib.metadata import version
    out = dict(what_this_is="The odds of public TRICERATOPS alone and with Gaia published limits (without orbits.py), for the same light curve and star. Without images.", program=f"TRICERATOPS {version('triceratops')}", trials=trials, draws=pub_all["draws"], seeds=[1, trials],
               fpp=float(f"{mean(a, 'fpp_plain'):.6g}"), nfpp=float(f"{mean(a, 'nfpp_plain'):.6g}"),
               with_gaia_limits=float(f"{mean('with gaia limits', 'fpp'):.6g}"),
               nfpp_with_gaia_limits=float(f"{mean('with gaia limits', 'nfpp_plain'):.6g}"),
               without_excluded_neighbours=dict(fpp=float(f"{mean(b, 'fpp_plain'):.6g}"), nfpp=float(f"{mean(b, 'nfpp_plain'):.6g}"), excluded=len(pub_ex["out"])), seconds=round(time.time()-start, 1))
    (record/f"public_odds_{nn}.json").write_text(json.dumps(out, indent=1)+"\n")
    return out


def main():
    other = fpp.python()
    if other:
        return fpp._exit(subprocess.run([other, "-IB", str(Path(__file__).resolve()), *sys.argv[1:]]).returncode)
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter, allow_abbrev=False)
    ap.add_argument("record", type=Path)
    ap.add_argument("nn")
    ap.add_argument("--trials", type=int, default=TRIALS)
    ap.add_argument("--workers", type=int)
    a = ap.parse_args()
    try:
        d = run(a.record, a.nn, a.trials, a.workers)
        print(f"{a.record.name} {a.nn}: FPP {d['fpp']:.3g}, NFPP {d['nfpp']:.3g}; without excluded neighbours {d['without_excluded_neighbours']['fpp']:.3g}, {d['without_excluded_neighbours']['nfpp']:.3g}; {d['seconds']} s")
        return 0
    except (ValueError, OSError, BrokenProcessPool) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
