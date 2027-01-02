"""Does another star hide in the pictures of Gaia? A companion closer than an arcsecond, which no catalogue lists, still stands in what Gaia saw.

  pictures.py FILE      what the pictures of one star say (EPOCH_IMAGE of Gaia DR4)
  pictures.py --fetch NUMBER FILE      asks Gaia's archive for the file of a star, by its number in DR4

* Gaia DR4 publishes for each of the 50 to 100 passages of a star, and for each of eight detectors, the light in a small window: 59 mas a sample along the scan, where the image of a star is 100 mas wide. The angle of the scan is another one each time.
* A companion at the distance d in the direction t adds the same image once more, at d cos(angle - t) along the scan. So its place moves with the angle, and nothing of the instrument does that (Shahaf et al. 2026).
* One equation for all windows: light = height x (own image at the shift + q x own image at the shift + d cos(angle - t)) + background. Height, shift and background are free in each window; the own image is learned from the star itself, and every change of it that all windows
  share is taken out of the data and of what a companion would add alike. For each place around the star this gives the light q of a companion there, as a share of the star's, with its error.
* That becomes a chance: how much better or worse do the pictures fit a companion of this distance and brightness than none, averaged over all directions? Below one they speak against it. The odds count every drawn companion with that number (fpp.py).
* They may speak only for a quiet star: nothing stands out, the fit is as good and the own image as narrow as for single stars. A companion about as bright as the star is swallowed by "the own image", and then that is wide. A star that is not quiet gets no limit.

What they are good for: they show companions down to .06 arcsec that no catalogue lists. For the odds they matter little: beside the law from RUWE they take away five per cent at most, for what is left there stands closer than .06 arcsec.
Of 173 pairs that a large telescope or two had seen they speak against 12. Those are most likely not there (planted into the same windows they show), but the odds count them at face value, as a floor.
The errors were learned, and the limits of quiet too, from stars that SOAR and other large telescopes saw single; the whole was tested on pairs that images have seen (.local/experiments/hidden: PLAN.md, result_test.txt). The numbers are in pictures.json."""
import json
import math
from pathlib import Path
import sys
import urllib.parse

import numpy as np

SOURCES = dict(
    method=("Shahaf2026", "sections 2 to 4", "a second source at rho cos(psi - phi) in every window, fitted to all windows together", "no search in single windows; the star's own image in place of a calibrated one; the result is a chance for each distance and brightness, not a detection"),
    surveys=("Ziegler2021", "tables of pairs and of single stars", "stars that SOAR saw single, and pairs", "the errors and the limits of a quiet star are learned from half of them"),
    kepler=("Furlan2017", "tables 3 and 8", "images of Kepler stars by many telescopes with their limits and companions", "the same, for fainter stars"))
KNOT, EDGE, STEP, REACH = 25., 540., 25., 1000.    # mas. The own image is a spline with a knot every 25 mas; places are 25 mas apart, a quarter of its width
AXIS = np.arange(-REACH-100, REACH+101, STEP)
FAR, NORTH = np.meshgrid(AXIS, AXIS)
WHERE = (np.hypot(FAR, NORTH) <= REACH+60) & (np.hypot(FAR, NORTH) >= 20)
EAST_, NORTH_ = FAR[WHERE], NORTH[WHERE]
AWAY = np.hypot(EAST_, NORTH_)
FINE = np.arange(-2400, 2401, 2.)
LAW = json.loads(Path(__file__).with_name("pictures.json").read_text()) if Path(__file__).with_name("pictures.json").is_file() else None
ADDRESS = "https://gea.esac.esa.int/data-server/data"


def fetch(number, path, kind="EPOCH_IMAGE"):
    """The file of one star, by its number in Gaia DR4, through the one gate to all archives."""
    import archives
    ask = dict(RETRIEVAL_TYPE=kind, ID=f"Gaia DR4 {number}", RELEASE="Gaia DR4", DATA_STRUCTURE="DATAMODEL_STANDARD", FORMAT="fits")
    try:
        got = archives.load(ADDRESS+"?"+urllib.parse.urlencode(ask), 180)
    except OSError as exc:
        raise ValueError(f"Gaia's archive gives no {kind} of {number}: {exc}") from None
    if got[:6] != b"SIMPLE":
        raise ValueError(f"Gaia's archive gave no FITS file for {number}")
    Path(path).write_bytes(got)
    return path


def spline(x):
    """Cubic B-splines on even knots: samples x knots, nothing beyond the edge."""
    n, u = int(2*EDGE/KNOT)+3, (x+EDGE)/KNOT
    i = np.floor(u).astype(int)
    t, B = u-i, np.zeros((len(x), n))
    k = np.where((u >= 0) & (i < n-3))[0]
    for a, w in enumerate(((1-t)**3/6, (3*t**3-6*t**2+4)/6, (-3*t**3+3*t**2+3*t+1)/6, t**3/6)):
        B[k, i[k]+a] = w[k]
    return B


def needle(y):
    """A sample that shines alone, because the gate of the detector switched. The image of a star is about two samples wide and cannot do that."""
    z = y-y.min()
    k = np.arange(1, len(z)-1)
    return bool(np.any((z[k] > .05*z.max()) & (np.maximum(z[k-1], z[k+1]) < .1*z[k])))


def windows(path):
    from astropy.io import fits
    out = []
    with fits.open(path) as h:
        rows = [{k: np.array(r[k]) for k in ("transit_id", "g_class", "gates", "af19_samples", "scan_pos_angle", "n_samp_al", "n_samp_ac", "sample_pos_al", "sample_size_al")} for r in h[1].data]
    for r in rows:
        s, at = r["af19_samples"].astype(float), 0
        if len(r["n_samp_al"]) < 10:
            continue
        for a in range(1, 10):
            along, across = int(r["n_samp_al"][a]), int(r["n_samp_ac"][a])
            q = s[at:at+along*across]
            at += along*across
            if a < 2 or along < 10 or len(q) < along*across or not (np.isfinite(q).all() and np.isfinite(r["scan_pos_angle"][a]) and np.isfinite(r["sample_pos_al"][a])):
                continue
            y = q.reshape(along, across).sum(1)
            k = int(np.argmax(y))
            gate = int(r["gates"][a]) if len(r["gates"]) > a else 0
            if y.max() <= 0 or not 1 <= k < along-1 or gate >= 100 or needle(y):
                continue
            x, noise = r["sample_pos_al"][a]+np.arange(along)*r["sample_size_al"][a], np.maximum(q, 0).reshape(along, across).sum(1)+across*20.    # electrons, and those of the reading
            u, v, w = np.log(np.maximum(y[k-1:k+2], 1.))
            out.append(dict(detector=(a, int(r["transit_id"] >> 15 & 3) % 2), angle=math.radians(float(r["scan_pos_angle"][a])), x=x, y=y, clean=y, noise=noise, var=noise, shift=x[k]+(x[1]-x[0])*.5*(u-w)/min(u-2*v+w, -1e-6), height=y.max(), base=max(y.min(), 0.)))
    return out, len(rows), int(np.median([r["g_class"] for r in rows])) if rows else -1


def images(groups):
    """The star's own image for each detector and telescope."""
    out = {}
    for g, some in groups.items():
        B = spline(np.concatenate([p["x"]-p["shift"] for p in some]))
        y, w = np.concatenate([(p["clean"]-p["base"])/p["height"] for p in some]), np.concatenate([p["height"]**2/p["var"] for p in some])
        A = (B*w[:, None]).T@B
        out[g] = spline(FINE)@np.linalg.solve(A+np.eye(len(A))*A.trace()/len(A)*1e-7, (B*w[:, None]).T@y)
    return out


def lay(groups, own):
    """Height, shift and background of every window."""
    for g, some in groups.items():
        F, D = own[g], np.gradient(own[g], 2.)
        for p in some:
            u, w = p["x"]-p["shift"], np.sqrt(1/p["var"])
            h, ds, b = np.linalg.lstsq(np.stack([np.interp(u, FINE, F), -np.interp(u, FINE, D)*p["height"], np.ones(len(u))], 1)*w[:, None], p["clean"]*w, rcond=None)[0]
            p["height"], p["base"] = max(h, 1.), b
            p["shift"] += float(np.clip(ds, -30, 30))


def left(p, F):
    return (p["clean"]-p["height"]*np.interp(p["x"]-p["shift"], FINE, F)-p["base"])/p["height"]


def without_spoiled(groups, own):
    """Leaves out windows that miss star and companion by more than six times the middle of all, at most one in twenty, and detectors with fewer than six windows."""
    for g, some in groups.items():
        for p in some:
            p["miss"] = float(np.sqrt(np.mean(left(p, own[g])**2)))
    z = np.sort([p["miss"] for some in groups.values() for p in some])
    edge = max(6*np.median(z), z[-1-len(z)//20])
    kept = {g: [p for p in some if p["miss"] <= edge] for g, some in groups.items()}
    return {g: some for g, some in kept.items() if len(some) >= 6}


def spread(groups, own):
    """How far samples miss the model beyond the noise of the photons, by their place under the image."""
    at = np.arange(-EDGE, EDGE+1, 60.)
    for g, some in groups.items():
        miss = [[] for _ in at]
        for p in some:
            for a, b, c in zip(np.clip(np.rint((p["x"]-p["shift"]+EDGE)/60.).astype(int), 0, len(at)-1), left(p, own[g]), p["noise"]/p["height"]**2):
                miss[a].append((b*b, c))
        extra = [max(np.median([b for b, _ in m])/.455-np.median([c for _, c in m]), 0.) if len(m) > 8 else 1. for m in miss]    # .455: the middle of chi2 for one number
        for p in some:
            p["var"] = p["noise"]+p["height"]**2*np.interp(p["x"]-p["shift"], at, extra)


def around(groups, own):
    """The light q of a companion at every place and its error."""
    top, low, rest, free = np.zeros(len(EAST_)), np.zeros(len(EAST_)), 0., 0
    for g, some in groups.items():
        F, D, r_, B_, C_ = own[g], np.gradient(own[g], 2.), [], [], []
        for p in some:
            u = p["x"]-p["shift"]
            w = np.sqrt(1/p["var"])*(np.abs(u) < EDGE)
            m = np.interp(u, FINE, F)
            Q, _ = np.linalg.qr(np.stack([m, np.interp(u, FINE, D), np.ones(len(u))], 1)*w[:, None])
            there = EAST_*math.sin(p["angle"])+NORTH_*math.cos(p["angle"])
            C = F[np.clip(np.rint((u[:, None]-there[None]-FINE[0])/2.).astype(int), 0, len(FINE)-1)]
            for keep, z in ((r_, (p["y"]-p["height"]*m-p["base"])*w), (B_, spline(u)*p["height"]*w[:, None]), (C_, C*p["height"]*w[:, None])):
                keep.append(z-Q@(Q.T@z))
            free += (w > 0).sum()-3
        r, B, C = np.concatenate(r_), np.concatenate(B_), np.concatenate(C_)
        U, s, _ = np.linalg.svd(B, full_matrices=False)
        U = U[:, s > 1e-6*s[0]]
        r, C = r-U@(U.T@r), C-U@(U.T@C)
        free, rest, top, low = free-U.shape[1], rest+r@r, top+r@C, low+(C*C).sum(0)
    return np.where(low > 0, top/np.maximum(low, 1e-12), 0.), 1/np.sqrt(np.maximum(low, 1e-12)), rest/max(free, 1)


def look(path):
    """What the pictures of one star show: the light of a companion at every place, and what stands out most."""
    all_, passages, kind = windows(path)
    if len(all_) < 40:
        raise ValueError(f"only {len(all_)} windows of Gaia can be used")
    groups = {}
    for p in all_:
        groups.setdefault(p["detector"], []).append(p)
    groups = {g: some for g, some in groups.items() if len(some) >= 6}
    for turn in range(5):
        own = images(groups)
        lay(groups, own)
        if turn > 1:
            groups = without_spoiled(groups, own)
    found = []
    for _ in range(6):    # what stands out is taken out of what the star's own image is learned from
        spread(groups, own)
        own = images(groups)
        lay(groups, own)
        q, e, chi = around(groups, own)
        gain = np.where(q > 0, (q/e)**2/max(chi, 1.), 0.)
        k = int(np.argmax(gain))
        found.append((float(AWAY[k]), float(q[k]), float(gain[k])))
        if gain[k] < 100 or len(found) > 1 and abs(found[-1][1]/found[-2][1]-1) < .03 and abs(found[-1][0]-found[-2][0]) < 30:
            break
        for g, some in groups.items():
            for p in some:
                there = EAST_[k]*math.sin(p["angle"])+NORTH_[k]*math.cos(p["angle"])
                p["clean"] = p["y"]-p["height"]*min(q[k], 1.5)*np.interp(p["x"]-p["shift"]-there, FINE, own[g])
        for _ in range(2):
            own = images(groups)
            lay(groups, own)
        groups = without_spoiled(groups, own)
    wide = float(np.mean([np.ptp(FINE[F > F.max()/2]) for F in own.values()]))
    return dict(q=q, err=e, chi=float(chi), gain=found[-1][2], arcsec=found[-1][0]/1000, light=found[-1][1], width=wide, kind=kind, passages=passages, windows=sum(map(len, groups.values())))


def quiet(got, law=None):
    """(does nothing speak for a second star, the words for it)"""
    t = (law or LAW)["quiet"][str(min(max(got["kind"], 0), 2))]
    if got["gain"] > t["gain"]:
        return False, f"something stands out at {got['arcsec']:.2f} arcsec with {100*got['light']:.2g} per cent of the light"
    if got["chi"] > t["chi"]:
        return False, f"the windows do not fit one star: chi2 is {got['chi']:.1f} for each free number, and up to {t['chi']:.1f} for single stars"
    if not t["narrow"] <= got["width"] <= t["wide"]:
        return False, f"the star's own image is {got['width']:.0f} mas wide, and {t['narrow']:.0f} to {t['wide']:.0f} for single stars"
    return True, "nothing stands out, and the image is that of a single star"


def fits(got, mas, share, law=None):
    """ln of how much better the pictures fit a companion at this distance with this share of the light (array) than none, averaged over all directions."""
    from scipy.stats import t as student
    law = law or LAW
    k = np.abs(AWAY-mas) <= 15
    if k.sum() < 8:
        k = np.argsort(np.abs(AWAY-mas))[:8]
    e = got["err"][k]*math.sqrt(max(got["chi"], 1.))*np.interp(AWAY[k], law["at_mas"], law["wider"])
    a = got["q"][k]
    l = student.logpdf((np.atleast_1d(share)[:, None]-a)/e, law["feet"])-student.logpdf(a/e, law["feet"])
    return np.logaddexp.reduce(l, 1)-math.log(len(a))


def table(got, law=None):
    """How much each companion counts: rows are distances (arcsec), columns the contrast in red light as the surveys measure it, averaged over what that says about the contrast in Gaia's light."""
    from scipy.stats import t as student
    law = law or LAW
    away, fainter = np.array(law["from_arcsec"]*np.geomspace(1, law["to_arcsec"]/law["from_arcsec"], 25)), np.arange(0, 10.01, .25)
    g = np.linspace(-8, 8, 161)*law["band"][2]
    p = student.pdf(g/law["band"][2], 2.5)
    p /= p.sum()
    m = np.maximum(law["band"][0]+law["band"][1]*fainter[:, None]+g, -.5)
    rows = [np.exp(fits(got, 1000*d, 10**(-.4*m.ravel()), law)).reshape(m.shape)@p for d in away]
    return dict(floor=law["floor"], arcsec=away.tolist(), fainter=fainter.tolist(), counts=[[float(f"{v:.4g}") for v in r] for r in rows])


def main(argv=None):
    a = list(argv if argv is not None else sys.argv[1:])
    if a[:1] == ["--fetch"] and len(a) == 3:
        print(fetch(a[1], a[2]))
        return 0
    if len(a) != 1:
        print(__doc__)
        return 1
    got = look(a[0])
    ok, words = quiet(got)
    print(f"{got['windows']} windows of {got['passages']} passages; {words}")
    if ok:
        t = table(got)
        print("how much a companion counts (1: the pictures say nothing), by distance and contrast in magnitudes\n          "+"".join(f"{f:8.0f}" for f in t["fainter"][::4]))
        for d, r in list(zip(t["arcsec"], t["counts"]))[::4]:
            print(f"{d:6.2f}\"   "+"".join(f"{v:8.2g}" for v in r[::4]))
    return 0


if __name__ == "__main__":
    sys.exit(main())
