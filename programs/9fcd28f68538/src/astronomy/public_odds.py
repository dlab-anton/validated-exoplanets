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
import json
import multiprocessing
from pathlib import Path
import statistics
import subprocess
import sys
import time

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent/"autolab")]
from core import need
import fpp

TRIALS = 20


def jobs(record, nn):
    """The two runs, in the words of fpp.py."""
    main = fpp.work(Path(record), nn, say=lambda text: None, only_main=True, gaia=False)
    main = {**main, "light": "T", "right": False, "curves": []}
    main.pop("unseen", None)
    out = [{**main, "name": "every neighbour", "out": []}, {**main, "name": "without excluded neighbours"}]
    return [{**j, "key": fpp.signature(j)} for j in out]


def run(record, nn, trials=TRIALS, workers=None):
    record, start = Path(record), time.time()
    some = jobs(record, nn)
    if some[1]["out"] == []:
        some = some[:1]    # nothing is excluded, so both are one
    todo = [(j, s) for j in some for s in range(1, trials+1)]
    with multiprocessing.get_context("spawn").Pool(workers or fpp.room()) as pool:
        rows = list(pool.imap(fpp.trial, todo))
    bad = [r["failed"] for r in rows if r.get("failed")]
    need(not bad, f"{len(bad)} trials failed: {bad[:1]}")
    mean = lambda name, key: statistics.fmean(r[key] for r in rows if r["run"] == name)
    a, b = some[0]["name"], some[-1]["name"]
    from importlib.metadata import version
    out = dict(what_this_is="The odds of the public TRICERATOPS by itself, for the same light curve and the same star: nothing of what our programs add. Without images.", program=f"TRICERATOPS {version('triceratops')}", trials=trials, draws=some[0]["draws"], seeds=[1, trials],
               fpp=float(f"{mean(a, 'fpp_plain'):.6g}"), nfpp=float(f"{mean(a, 'nfpp_plain'):.6g}"), without_excluded_neighbours=dict(fpp=float(f"{mean(b, 'fpp_plain'):.6g}"), nfpp=float(f"{mean(b, 'nfpp_plain'):.6g}"), excluded=len(some[-1]["out"])), seconds=round(time.time()-start, 1))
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
    except (ValueError, OSError) as exc:
        print("HOLD", exc)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
