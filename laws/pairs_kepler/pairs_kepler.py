"""The measured law of period ratios: ln(P_long/P_short) of all pairs of planets of one star, Kepler list (~/.cache/koi_plane.csv, NASA Exoplanet Archive, cumulative KOI, confirmed and candidate), as a density per unit of ln P. Width of the bins by the squared-error score of Rudemo (1982) with each pair left out.
Writes pairs.json; prints how full the places just beside the simple ratios are"""
import csv, os, math, collections, json, numpy as np
per = collections.defaultdict(list); [per[x["kepid"]].append(float(x["koi_period"])) for x in csv.DictReader(open(os.path.expanduser("~/.cache/koi_plane.csv"))) if x["koi_disposition"] in ("CONFIRMED", "CANDIDATE")]
d = np.sort([math.log(b/a) for v in per.values() for i, a in enumerate(sorted(v)) for b in sorted(v)[i+1:]]); N = len(d); top = d[-1]*(1+1e-9)
def risk(k): h = top/k; c = np.histogram(d, k, (0, top))[0]; return 2/((N-1)*h)-(N+1)/((N-1)*h)*((c/N)**2).sum()
k = min(range(4, 400), key=risk); c = np.histogram(d, k, (0, top))[0]; e = np.linspace(0, top, k+1); json.dump(dict(edges=e.tolist(), density=((c+.5)/(N+.5*k)/(top/k)).tolist(), pairs=N), open("pairs.json", "w")); print(N, "pairs,", k, "bins of", round(top/k, 3), "highest density", round(float(c.max()/N/(top/k)), 2))
g = lambda x: (c/N/(top/k))[min(int(x/top*k), k-1)]
for a in (1e-4, 3e-4, 1e-3, 3e-3, 1e-2, 3e-2):
    print(f"within {a:g} of 2:1, 3:2, 3:1, 4:3, 5:3, 5:2, 4:1: counted", [int((np.abs(d-math.log(r)) < a).sum()) for r in (2, 1.5, 3, 4/3, 5/3, 2.5, 4)], "smooth law expects", [round(g(math.log(r))*2*a*N, 1) for r in (2, 1.5, 3, 4/3, 5/3, 2.5, 4)])
