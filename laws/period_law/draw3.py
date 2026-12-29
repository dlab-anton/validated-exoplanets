"""Planets of 8 to 25 sigma into the light of the old development stars, into every light that a version may read (exam2/plant.py: into, check). argv: SEED LIGHT OUT [N] [stars ...]
Each star gets three draws, each with 1 to 3 planets as in exam 1. The first one has a strength even in ln from 8 to 25 sigma: that is where the 1 per cent lies. The further ones have 6 to 200 sigma as in exam 1, because errors come from deep neighbours too.
p1, p3: every period even in ln from .5 d to twice the span (exam 1). p2: the further planets stand to the first one in a ratio that is taken from the 1,641 pairs of the Kepler list (../pairs_kepler.py), up or down at random: so real neighbours near 2:1 and 3:2 are there as often as in the sky.
Writes OUT/p1 .. p3/STAR.pkl, truth_p1.json .. (as collect.py reads it), jobs.json (as exam2/pack.py and work.py read it; version C)."""
import sys, json, zlib, math, csv, os, collections
from pathlib import Path
H = Path(__file__).resolve().parent; X = H.parents[1]; sys.path.insert(0, str(X/"exam2"))
from plant import np, pickle, sectors, keep, into, check, noise, orbit, strength, watched, EARTH_IN_SUN
def pairs():
    per = collections.defaultdict(list); [per[r["kepid"]].append(float(r["koi_period"])) for r in csv.DictReader(open(os.path.expanduser("~/.cache/koi_plane.csv"))) if r["koi_disposition"] in ("CONFIRMED", "CANDIDATE")]
    return np.array([b/a for k in sorted(per) for i, a in enumerate(sorted(per[k])) for b in sorted(per[k])[i+1:]])
def planets(sec, density, radius, avoid, rng, number, ratios=None):
    """As exam2/plant.py hard(), with the strengths and periods of this file"""
    stars = noise(sec); times = [(s.t, s.cad) for s in sec]; zero = min(s.t[0] for s in sec); span = max(s.t[-1] for s in sec)-zero; most = 16*EARTH_IN_SUN/radius; out = []; tries = 0; E = lambda a, b: math.exp(rng.uniform(math.log(a), math.log(b)))
    while len(out) < number and tries < 3000:
        tries += 1; first = not out; P = E(.5, 2*span) if first or ratios is None else out[0]["P"]*float(rng.choice(ratios))**rng.choice((-1, 1)); z = E(8, 25) if first else E(6, 200); place, (q1, q2), t0 = rng.random(), rng.random(2), zero+rng.uniform(0, P)
        if not .5 <= P <= 2*span or orbit(P, density) <= 1+most: continue    # an orbit that touches the star does not exist
        if any(1/1.25 <= P/p <= 1.25 or .48 <= P/p <= .52 or 1.92 <= P/p <= 2.08 for p in avoid) or any(max(P/q["P"], q["P"]/P) < (1.22 if ratios is None else 1.05) for q in out): continue
        def at(k): b = place*(1+k); a = orbit(P, density); return dict(P=P, t0=t0, k=k, b=b, u1=2*math.sqrt(q1)*q2, u2=math.sqrt(q1)*(1-2*q2), hours=24*P/math.pi*math.asin(min(1., math.sqrt(max((1+k)**2-b*b, 0)/max(a*a-b*b, 1e-9)))), z=z)
        if strength(sec, stars, at(most), density) < z: continue    # it would have to be larger than 16 Earth radii
        lo, hi = 1e-4, most
        while hi/lo > 1.001: m = math.sqrt(lo*hi); lo, hi = (m, hi) if strength(sec, stars, at(m), density) < z else (lo, m)
        if len(watched(P, t0, at(hi)["hours"], times)): out.append(at(hi))
    return out, tries
def one(a):
    star, seed, light, out = a; d = pickle.load(open(f"{light}/{star}.pkl", "rb")); sec = sectors(d); got = {}; R = pairs()
    for n in (1, 2, 3):
        rng = np.random.default_rng([seed, zlib.crc32(star.encode()), n]); want = int(rng.integers(1, 4)); q, tries = planets(sec, d["density"], d["radius"], d.get("known", []), rng, want, R if n == 2 else None); new = into(sec, q, d["density"]); seen = check(sec, new, q, d["density"])
        keep(new, d["density"], d["radius"], Path(out)/f"p{n}"/f"{star}.pkl", known=d.get("known", [])); got[f"p{n}"] = dict(planets=q, wanted=want, tries=tries, lights=seen)
    return star, got
if __name__ == "__main__":
    from multiprocessing import get_context
    seed, light, out = int(sys.argv[1]), sys.argv[2], Path(sys.argv[3]); K = ("p1", "p2", "p3"); [(out/k).mkdir(parents=True, exist_ok=True) for k in K]; stars = sys.argv[5:] or sorted(p.stem for p in Path(light).glob("*.pkl"))
    if (out/"jobs.json").exists(): raise SystemExit("drawn before: planets are drawn once")
    with get_context("fork").Pool(int(sys.argv[4]) if len(sys.argv) > 4 else 4) as p: r = dict(p.imap_unordered(one, [(s, seed, light, str(out)) for s in stars]))
    for k in K: json.dump({s: r[s][k] for s in stars}, open(out/f"truth_{k}.json", "w"), indent=0, default=float); q = [x for s in stars for x in r[s][k]["planets"]]; print(k, len(stars), "stars,", len(q), "planets,", sum(8 <= x["z"] < 25 for x in q), "of 8 to 25 sigma,", sum(r[s][k]["wanted"]-len(r[s][k]["planets"]) for s in stars), "not placed")
    json.dump([dict(star=s, kind=k, versions="C") for s in stars for k in ("untouched", *K)], open(out/"jobs.json", "w"), indent=0); L = [n for s in stars for n in (r[s]["p1"]["lights"],)]; print("lights with the dips:", {k: sum(n.get(k, 0) for n in L) for k in sorted({k for n in L for k in n})}, "in one draw;", 4*len(stars), "runs")
