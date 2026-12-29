"""Does the star move as one star does, or does an unseen companion pull it? The path of a star over the five and a half years of Gaia DR4.

  orbits.py FILE MASS PARALLAX      what the path of one star says (EPOCH_ASTROMETRY of Gaia DR4; mass in suns, parallax in mas)
  orbits.py --fetch NUMBER FILE      asks Gaia's archive for the file of a star, by its number in DR4

* Gaia DR4 publishes for every passage of a star its measured place along the scan. Quiet stars scatter by some hundredths of a milliarcsecond around the path of a single star.
* One equation: place = five parameters (place, motion, parallax; free) + orbit of the centre of light + noise. A companion of the mass share B and the light share F moves the centre of light by (F - B) times the distance of the two. So two equal stars hide their orbit, and the equation knows that.
* The form of the orbit follows Moe & Di Stefano (2017), its direction, tilt and phase are any. Mass and light of a companion are tied as TRICERATOPS ties them.
* Noise of a passage: its formal error, a scatter that all passages of a star share, and a slow wander. How large they are was learned from quiet stars of the same brightness; each star may have more or less within that law, and it is integrated over.
* What comes out is a chance: how much better or worse does the path fit a companion of this period and brightness than none, averaged over all orbits? The odds count every drawn companion with that number (fpp.py), where it stands closer than .06 arcsec: farther out Gaia does not measure the centre of light.
  There the law from RUWE and the pictures stay. The two are never multiplied.

Tested on binaries with known orbits and on single stars whose speeds were followed: .local/experiments/orbits (PLAN.md, result.txt). The numbers are in orbits.json."""
import json
import math
from pathlib import Path
import sys

import numpy as np

SOURCES = dict(
    forms=("Moe2017", "equations 3 and 17", "how long and round orbits are: p(e) as e to the power of .6 - .7/(log P - .5), up to 1-(P/2 days)^(-2/3)", "for all masses below 3 suns"),
    known=("Pourbaix2004", "the catalogue SB9", "spectroscopic orbits", "as pairs that are known to be there, for the test"))
LAW = json.loads(Path(__file__).with_name("orbits.json").read_text()) if Path(__file__).with_name("orbits.json").is_file() else None
NEAR = 60.    # mas
MIDDLE = 2017.5    # the middle of DR4
FAINTER = np.arange(0., 10.01, .5)
MAX_PERIOD = float(LAW["floor_up_to"][-1]) if LAW and LAW.get("floor_up_to") else 29840.925
PERIODS = np.append(10**np.arange(3.05, 4.46, .15), MAX_PERIOD)    # days. Known near-dwarf pairs tested the path from 1,001 to 29,840.9 days (result.txt). Shorter or longer than tested: weight 1


def floor_at(periods):
    """Monotone binomial-posterior mean (failures + 1/2)/(pairs + 1) over tested near-dwarf pairs of period >= P; 1 beyond the longest tested pair."""
    p = np.asarray(periods, float)
    up, val = np.asarray(LAW["floor_up_to"], float), np.asarray(LAW["floor_value"], float)
    i = np.searchsorted(up, p, side="left")
    out = np.where(i < len(val), val[np.minimum(i, len(val)-1)], 1.)
    return float(out) if np.ndim(periods) == 0 else out


def fetch(number, path):
    import pictures
    return pictures.fetch(number, path, kind="EPOCH_ASTROMETRY")


def read(path):
    """One place along the scan for each passage, from the detectors that Gaia's own solution used."""
    from astropy.io import fits
    out = []
    with fits.open(path) as h:
        names = ("obs_time_tcb", "scan_pos_angle", "parallax_factor_al", "centroid_pos_al", "centroid_pos_error_al", "used_by_agis_al", "multipeak", "blended", "g_mag")
        rows = [{k: np.array(r[k]) for k in names} for r in h[1].data]
    for r in rows:
        n = min(len(r[k]) for k in ("obs_time_tcb", "scan_pos_angle", "centroid_pos_al", "centroid_pos_error_al", "used_by_agis_al"))
        t_, a_, x, e = (r[k][:n].astype(float) for k in ("obs_time_tcb", "scan_pos_angle", "centroid_pos_al", "centroid_pos_error_al"))
        pf = float(r["parallax_factor_al"])
        u_agis = r["used_by_agis_al"][:n]
        used = u_agis if u_agis.dtype == bool else (u_agis.astype(int) == ord("T"))
        ok = used & np.isfinite(t_) & np.isfinite(a_) & np.isfinite(x) & np.isfinite(e) & (e > 0)
        if r["multipeak"] or r["blended"] or not math.isfinite(pf) or ok.sum() < 3:
            continue
        a, t, w = np.radians(a_[ok]), t_[ok]*1e-9/86400/365.25+2010., 1/e[ok]**2
        out.append((w@t/w.sum(), math.atan2(w@np.sin(a), w@np.cos(a)), pf, w@x[ok]/w.sum(), w.sum()**-.5))
    if len(out) < 15:
        raise ValueError(f"only {len(out)} passages of Gaia can be used")
    gs = [float(r["g_mag"]) for r in rows if math.isfinite(float(r["g_mag"]))]
    if not gs:
        raise ValueError("the passages of Gaia have no brightness in G")
    t, angle, factor, x, e = np.array(out).T
    return dict(t=t-MIDDLE, angle=angle, factor=factor, x=x, err=e, g=float(np.median(gs)), passages=len(rows))


def light(mass):
    """Red magnitude of a star of this mass, as TRICERATOPS has it (counted from .9 suns)."""
    return np.interp(mass, LAW["mass"], LAW["red"])


def companion(M1, fainter):
    """(mass, share of the light in G) of a companion that is so many magnitudes fainter in red light."""
    m = float(np.interp(-(light(M1)+fainter), -np.array(LAW["red"]), LAW["mass"]))
    return m, 1/(1+10**(.4*(LAW["band"][1]*fainter+(LAW["band"][0] if fainter > .3 else .1*fainter))))


def kepler(M, e):
    """E of E - e sin(E) = M, for M from 0 to a whole turn. Begun at pi, Newton's steps come from one side and cannot run away, however flat the orbit is."""
    E = np.full(np.broadcast(M, e).shape, np.pi)
    for _ in range(100):
        step = (E-e*np.sin(E)-M)/(1-e*np.cos(E))
        E = E-step
        if np.abs(step).max() < 1e-9:    # the next step would be its square. Below 1e-10 the rounding of a very flat orbit never lets it end
            return E
    raise ValueError("Kepler's equation was not solved")


def places(P, n, rng, t):
    """n orbits of this period and size 1: the companion seen from the star, east and north, at the times t, and the distance on the sky in the middle of the mission."""
    eta, top, y = .6-.7/(math.log10(P)-.5), 1-(P/2.)**(-2/3), P/365.25
    e = top*rng.random(n)**(1/(1+eta))
    (w, node, start), c = rng.uniform(0, 2*np.pi, (3, n)), rng.uniform(-1, 1, n)
    M = np.remainder(start[:, None]+2*np.pi*np.r_[0., t]/y, 2*np.pi)
    e = e[:, None]
    E = kepler(M, e)
    X, Y = np.cos(E)-e, np.sqrt(1-e*e)*np.sin(E)
    u, v = X*np.cos(w)[:, None]-Y*np.sin(w)[:, None], (X*np.sin(w)[:, None]+Y*np.cos(w)[:, None])*c[:, None]
    east, north = u*np.sin(node)[:, None]+v*np.cos(node)[:, None], u*np.cos(node)[:, None]-v*np.sin(node)[:, None]
    return east[:, 1:], north[:, 1:], np.hypot(east[:, 0], north[:, 0])


class Path_:
    """The path of a star with everything taken out that is free, for eleven sizes of its scatter."""
    def __init__(self, p):
        if not (math.isfinite(p["g"]) and all(np.isfinite(p[k]).all() for k in ("t", "angle", "factor", "x", "err"))):
            raise ValueError("non-finite values in the path of Gaia")
        if len(p["t"]) < 6 or (np.asarray(p["err"], float) <= 0).any():
            raise ValueError("too few passages or non-positive errors in the path of Gaia")
        s, c, t = np.sin(p["angle"]), np.cos(p["angle"]), p["t"]
        X, W = np.stack([s, c, t*s, t*c, p["factor"]], 1), np.stack([t*t*s, t*t*c, t**3*s, t**3*c], 1)
        at = lambda k: float(np.interp(p["g"], LAW["g"], LAW[k]))
        z = np.linspace(-2.5, 2.5, 11)
        two, three = at("wander2")**2, at("wander3")**2
        self.p, self.parts = p, []
        for k, scatter in zip(z, np.exp(at("ln_s")+at("wide_s")*z)):
            C = np.diag(p["err"]**2+scatter**2)+(W*[two, two, three, three])@W.T
            Ci = np.linalg.inv(C)
            A = X.T@Ci@X
            M = Ci-Ci@X@np.linalg.solve(A, X.T@Ci)
            self.parts.append((M, math.log(math.exp(-.5*k*k)+LAW["feet"])-.5*(p["x"]@M@p["x"]+np.linalg.slogdet(C)[1]+np.linalg.slogdet(A)[1])))
        self.alone = np.logaddexp.reduce([l for _, l in self.parts])

    def gain(self, east, north, sizes):
        """ln p(path | orbit) - ln p(path | no companion), orbits x sizes (mas)."""
        u, out = east*np.sin(self.p["angle"])+north*np.cos(self.p["angle"]), -np.inf
        for M, l in self.parts:
            out = np.logaddexp(out, l+np.outer(u@(M@self.p["x"]), sizes)-.5*np.outer(((u@M)*u).sum(1), sizes**2))
        return out-self.alone


def table(p, M1, parallax, orbits=1000):
    """How much each companion counts: rows are periods, columns the contrast in red light. share: how many of these orbits stand closer than .06 arcsec; counts: the mean weight of those."""
    path, rng, twos = Path_(p), np.random.default_rng(20261228), [companion(M1, f) for f in FAINTER]
    share, counts = [], []
    for P in PERIODS:
        east, north, far = places(P, orbits, rng, p["t"])
        whole = np.array([((M1+m)*(P/365.25)**2)**(1/3)*parallax for m, _ in twos])    # mas
        g = path.gain(east, north, whole*np.array([F-m/(M1+m) for m, F in twos]))
        near = np.outer(far, whole) < NEAR
        n = near.sum(0)
        got = np.exp(np.minimum(np.logaddexp.reduce(np.where(near, g, -np.inf), 0)-np.log(np.maximum(n, 1)), 600.))
        share.append(near.mean(0).tolist())
        counts.append([float(f"{v:.4g}") if k else 1. for v, k in zip(got, n)])
    return dict(period=PERIODS.tolist(), fainter=FAINTER.tolist(), share=share, counts=counts, floor=LAW["floor"],
                floor_up_to=LAW["floor_up_to"], floor_value=LAW["floor_value"], near=NEAR/1000, mass=M1, parallax=parallax, passages=len(p["t"]))


def best(t):
    """(the companion that the path likes best, how many times better it fits than none)"""
    c = np.where(np.array(t["share"]) > .02, t["counts"], 0.)
    i, j = np.unravel_index(int(np.argmax(c)), c.shape)
    return (t["period"][i], t["fainter"][j]), float(c[i, j])


def main(argv=None):
    a = list(argv if argv is not None else sys.argv[1:])
    if a[:1] == ["--fetch"] and len(a) == 3:
        print(fetch(a[1], a[2]))
        return 0
    if len(a) != 3:
        print(__doc__)
        return 1
    t = table(read(a[0]), float(a[1]), float(a[2]))
    (P, f), times = best(t)
    print(f"{t['passages']} passages. "+(f"The path of the star is that of a pair: a companion of about {P/365.25:.0f} years and {f:.1f} mag fits {times:.3g} times better than none" if times > 100 else "The path is that of a single star"))
    print("how much a companion closer than .06 arcsec counts (1: the path says nothing), by period in years and contrast in magnitudes\n         "+"".join(f"{f:8.0f}" for f in t["fainter"][::2]))
    for P, s, c in list(zip(t["period"], t["share"], t["counts"]))[::2]:
        print(f"{P/365.25:8.0f} "+"".join(f"{v:8.2g}" if k else "       -" for v, k in zip(c[::2], s[::2])))
    return 0


if __name__ == "__main__":
    sys.exit(main())
