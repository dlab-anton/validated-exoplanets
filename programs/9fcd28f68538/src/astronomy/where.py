"""Which star loses the light of a dip? For the target and for each catalogue star that is bright enough the chance that it is the source, and one word: ON TARGET, OTHER STAR or NOT DECIDED.

measure.py has the images: what each pixel loses in transit, and the same at all places without one. There each neighbour is asked alone whether it can be excluded (3 sigma). Here all stars answer one question together, so the chances add up to one,
a faint star that would need a rare eclipse counts little, and nobody has to look.

    chance of star j  ~  prior_j(eclipse that it needs)  x  integral over the error of the place of  p(lost light | a loss at that place)

* The lost light at a place x is the star's own image there, as strong as the light curve says: the aperture has to lose depth x the light of the target. So a star outside of the aperture must lose more, and a place where no light reaches the aperture
  is no source. The noise is that of the same measurement without a transit, with its correlation from pixel to pixel (shrunk after Ledoit and Wolf 2004), and the misfit of the star's own image, which grows with the signal.
* The place is known less well than the noise says. The systematic error has two parts, one for all sectors of a star with wide feet (Student) and one for each, and a tail for a sector that points somewhere else altogether (where.json, learned on 59 confirmed planets).
* Beforehand: how often a star has a planet or an eclipsing companion that makes a dip of this depth with this period. For the target the depth of the dip, for another star the one it would need. Pairs by period: 2,863 for 206,150 stars of Kepler (Kirk et al. 2016),
  their depths: 4,584 pairs of TESS (Prsa et al. 2022). Planets: Hsu et al. (2019), times the chance of a transit.
* If a place without any star explains the light very much better than all stars, no star is named.

Tested twice, by plans written beforehand (.local/experiments/where: PLAN.md, PLAN2.md; at most 2 wrong of 120 were allowed in each set), on planets with a measured mass and on false alarms that observers traced to a neighbour. First: 0 of 120 planets
wrong, 3 of 120 neighbours (missed). Second, on stars never run before: 1 of 120 and 0 of 120 (held). That one planet, WASP-49 b, showed that the sum over the place was too coarse. With the finer sum, whose step comes from convergence alone and whose widths were
learned again on the same 59 planets (PLAN_G.md), the same 480 signals give: planets 203 right, 0 wrong, 37 undecided; neighbours 213 right, 3 wrong, 24 undecided. Of the three, the last word of the observers names two as pairs of stars on the target itself.
The verdict uses the word."""
import functools
import json
import math
from pathlib import Path

import numpy as np
from scipy.interpolate import RectBivariateSpline
from scipy.ndimage import gaussian_filter
from scipy.stats import norm

import measure as me
import verdict

HERE = Path(__file__).resolve().parent
SURE = 10.    # 2 ln B, "very strong" in Kass and Raftery (1995): 1 in 149
STEP, FINE = 2.625, .328125    # arcsec: places an eighth of a TESS pixel apart, and a sixty-fourth where the integral is taken. Accuracy: half of either moves no ln odds that matter by a tenth (.local/experiments/where/grid.py)
REACH = 40.    # arcsec around a star over which the error of its place is integrated. Accuracy
LEAST = 1e-6    # of a star's light in the aperture: less is none. Accuracy
WINGS = .2     # the wings of a star's image are known to a fifth, as measure.neighbour has it
MAGNITUDE = .1    # and how bright a catalogue star is in red light to a tenth, which moves the eclipse that it needs
LAW = json.loads((HERE/"where.json").read_text()) if (HERE/"where.json").is_file() else None


# Where each part comes from: (key in more.bib, place, what it says there, what is ours about it). Read in the original, but for Kass and Raftery, which explain.py uses already
SOURCES = dict(
    very_strong=("KassRaftery1995", "table of section 3.2", "2 ln B above 10 is very strong evidence", "that the three words hang on it"),
    correlated_pixels=("LedoitWolf2004", "lemmas 3.2 to 3.5, equation 14", "the sample covariance, shrunk towards a multiple of the identity by a weight that the sample itself gives", "every pixel is first divided by its own noise, so the multiple is taken as one; values beyond five times the noise are cut"),
    pairs_by_period=("Kirk2016", "abstract and section 10.1", "2878 eclipsing or ellipsoidal binaries, 1.3 % of the targets; 89 % of the eclipsing ones found; between 0.9 and 2.2 % by galactic latitude", "one rate for every latitude, not corrected for the 89 %; divided by the 206,150 stars that Kepler observed (Thompson et al. 2018, section 1)"),
    depths_of_pairs=("Prsa2022", "figure 9, section 5.1 and the table of the catalogue", "depths of the primary and secondary eclipses of 4584 pairs; complete to a signal of about 13 times the noise", "both eclipses count as dips of the listed period; the law of their depths is smoothed by 0.3 in ln depth, for four ranges of the period; shallow ones are missing from it"),
    planets=("Hsu2019", "table 2 and section 3.2", "planets for each star by period and radius; where one planet or none was seen the 84.13th percentile is given as an upper limit", "an upper limit counts half; every star but the target is taken as one like the Sun; the chance of a transit is that of a round orbit"),
    kepler_place=("Bryson2013", "sections 3 and 5", "the place of the lost light from the fit of one star's image to the difference image, averaged over the quarters; stars brighter than about magnitude 11.5 fill their pixels, and then every one of these methods fails", "that the place of a star outside of the pixels is drawn towards the target, and by how much"),
    named_parents=("Coughlin2014", "table 2 and its notes", "false KOIs with the object whose light they show, found by their common period; a flag of 1 means that the listed parent is likely not the true one", "the share of a star's light in the aperture of another, against their distance"))


# ---------------------------------------------------------------- beforehand

@functools.lru_cache(1)
def tables():
    return json.loads((HERE/"where_prior.json").read_text()), np.loadtxt(HERE/"hsu2019.csv", delimiter=",", skiprows=1)


def pairs(P, depth):
    """Eclipses of a companion star, for each star, for each unit of ln period and of ln depth. The law of the depths begins at 367 parts per million, for shallower ones were not looked for. They are taken to be as many as the shallowest that were counted, and not none."""
    t, _ = tables()
    a = np.interp(math.log(P), t["ln_period"], t["pairs_per_star"])
    row = min(np.searchsorted(t["period_edges"], P), len(t["depth_law"])-1)
    law = np.array(t["depth_law"][row])
    first = t["ln_depth"][int(np.argmax(law > 1e-4))]
    return a*np.interp(np.maximum(np.log(depth), first), t["ln_depth"], law, left=0., right=0.)


def planets(P, depth, radius=1., density=1.41):
    """The same for planets. radius and density of the star in the units of the Sun and of g/cm3. The table begins at half the size of the Earth. Smaller ones are taken to be as many, for each unit of ln radius, as the smallest that were counted, and not none:
    KOI-3184 d has .49 Earth radii by its depth, its own star got a chance of 0 for it, and a star 11 arcsec away was called the source. Above 16 Earth radii, where the table ends, they grow rare as the known transiting planets do (`larger` in where_prior.json), and above 25 there is none."""
    t, cells = tables()
    R = np.maximum(np.sqrt(depth)*radius*109.076, cells[:, 2].min())
    far = 4.2083*(P**2*density/1.41)**(1/3)
    out = np.zeros_like(R)
    p = min(max(P, .5), 499.9)
    for a, b, low, high, rate, limit in cells[(cells[:, 0] <= p) & (p < cells[:, 1])]:
        each = (rate/1.0 if not limit else rate/2)/math.log(b/a)/(2*math.log(high/low))/far
        out = np.where((R >= low) & (R < high), each, out)
        if high == cells[:, 3].max():
            size = t["larger"]["radius"]
            for lo, hi, less in zip(size, size[1:], t["larger"]["near" if P < t["larger"]["period"] else "far"]):
                out = np.where((R >= lo) & (R < hi), each*less, out)
    return out


def beforehand(P, needs, target=False, radius=1., density=1.41):
    """How often such a dip comes from a star that needs an eclipse of this depth. No star loses more than all of its light."""
    x = needs*(1. if target else np.exp(MAGNITUDE*.921*np.linspace(-2.5, 2.5, 21)))    # .4 ln 10 for each magnitude
    w = np.ones(1) if target else np.exp(-.5*np.linspace(-2.5, 2.5, 21)**2)
    x = np.atleast_1d(x)
    return float((np.where(x < 1, pairs(P, np.clip(x, 1e-7, 1))+planets(P, np.clip(x, 1e-7, 1), radius, density), 0)*w).sum()/w.sum())


# ---------------------------------------------------------------- one image

def noise_of(im):
    """The covariance of the pixels and its inverse: from the places without a transit, shrunk towards its own diagonal by as much as Ledoit and Wolf (2004) show to be best for this number of places."""
    ok = im.ok.ravel()
    X = np.nan_to_num(np.asarray(im.chance))[:, ok]
    err = im.err.ravel()[ok]
    Z = np.clip((X-np.median(X, 0))/err, -5, 5)
    n, p = Z.shape
    S = Z.T@Z/n
    d2 = ((S-np.eye(p))**2).sum()
    b2 = min(sum(((np.outer(z, z)-S)**2).sum() for z in Z)/n**2, d2)
    much = b2/d2 if d2 > 0 else 1.    # no difference, nothing to shrink
    return ok, err, much*np.eye(p)+(1-much)*S


class Place:
    """ln likelihood of the lost light of one sector for a loss at any place on the sky, on a grid of arcsec around the target."""
    def __init__(self, im, target, depth, rel):
        self.im = im
        ok, err, R = noise_of(im)
        inside = im.aperture & im.ok
        home = im.star*im.point(im.x, im.y)
        self.loses = depth*home[inside].sum()    # e/s that the aperture has to lose
        model = im.misfit*depth*np.nanmax(home)*np.ones(ok.sum())    # the image of the star is not known better than this
        C = R*err*err[:, None]+np.diag(model**2)
        self.W, self.ok, self.inside = np.linalg.inv(C), ok, inside
        self.d = im.lost.ravel()[ok]
        self.dWd, self.s2 = float(self.d@self.W@self.d), rel**2+WINGS**2
        half = STEP*math.ceil((max(im.flux.shape)/2+2)/min(np.hypot(*im.per_arcsec))/STEP)
        self.axis = np.arange(-half, half+STEP/2, STEP)
        if getattr(me, "_K", None) is not None:
            H, W_sz = im.flux.shape
            axis_c = np.ascontiguousarray(self.axis, np.float64)
            seen_c = np.ascontiguousarray(im.seen, np.float64)
            rest_c = np.ascontiguousarray(im.rest, np.float64)
            in_u8 = np.ascontiguousarray(self.inside, np.uint8)
            ok_u8 = np.ascontiguousarray(self.ok, np.uint8)
            W_c = np.ascontiguousarray(self.W, np.float64)
            Wd_c = np.ascontiguousarray(self.W@self.d, np.float64)
            pa = np.asarray(im.per_arcsec, np.float64)
            grid = np.empty((len(axis_c), len(axis_c)), np.float64)
            me._K.where_grid_c(H, W_sz, len(axis_c), axis_c.ctypes,
                               float(im.x), float(im.y), float(pa[0, 0]), float(pa[0, 1]), float(pa[1, 0]), float(pa[1, 1]),
                               *(float(v) for v in im.p), seen_c.ctypes, rest_c.ctypes, float(im.wing),
                               in_u8.ctypes, ok_u8.ctypes, int(self.ok.sum()), W_c.ctypes, Wd_c.ctypes,
                               float(self.dWd), float(self.loses), float(self.s2), float(LEAST), grid.ctypes)
            self.grid = grid
            if me.SPOT_CHECK > 0 and len(self.axis):
                idx = np.linspace(0, len(self.axis) - 1, min(len(self.axis), 4), dtype=int)
                fa = np.asarray(self.grid[np.ix_(idx, idx)], np.float64)
                saved = me._K
                try:
                    me._K = None
                    pa_g = np.array([[self.at(self.axis[i], self.axis[j]) for i in idx] for j in idx], np.float64)
                finally:
                    me._K = saved
                ok, fin_same, max_abs, max_rel = me._check_close(fa, pa_g, me.SPOT_FLOOR, require_finite=True)
                if not ok:
                    raise me._FastFallback(
                        f"fast measuring differed from plain NumPy on where_grid_c ({fa.size} points) at where "
                        f"(finite_match={fin_same}, max_abs={max_abs:.3e}, max_rel={max_rel:.3e}, limit {me.SPOT_TOL:.0e})"
                    )
        else:
            self.grid = np.array([[self.at(r, d) for r in self.axis] for d in self.axis])
        self.spline = RectBivariateSpline(self.axis, self.axis, self.grid, kx=3, ky=3)
        self.bad = float(np.logaddexp.reduce(self.grid.ravel())-math.log(self.grid.size))    # a sector that points anywhere
        self.zero = -.5*self.dWd    # ln likelihood of no signal at all (m = 0 or infinite noise)

    def share(self, ra, dec):
        """What part of the light of a star at this place falls into the aperture."""
        im = self.im
        return float(im.point(*np.add((im.x, im.y), im.per_arcsec@(ra, dec)))[self.inside].sum())

    def at(self, ra, dec):
        im = self.im
        p = im.point(*np.add((im.x, im.y), im.per_arcsec@(ra, dec)))
        a = max(p[self.inside].sum(), LEAST)    # a star of which the aperture gets nothing would have to lose without end. So it does not become likelier again out there
        m = (self.loses/a*p).ravel()[self.ok]
        mW = m@self.W
        dm, mm = mW@self.d, mW@m
        return float(-.5*(self.dWd+1/self.s2-(dm+1/self.s2)**2/(mm+1/self.s2))-.5*math.log1p(self.s2*mm))

    def near(self, ra, dec, offsets):
        """ln likelihood around a place: rows and columns are offsets in declination and right ascension. Beyond the grid, which ends two pixels outside of the image, it is taken as at the edge."""
        end = self.axis[-1]
        if max(abs(ra), abs(dec)) > end:
            return np.full((len(offsets), len(offsets)), self.at(ra, dec))
        return self.spline(np.clip(dec+offsets, -end, end), np.clip(ra+offsets, -end, end))


def blurred(L, sigma):
    """ln of the mean of exp(L) over a normal error of the place."""
    top = L.max()
    return np.log(np.maximum(gaussian_filter(np.exp(L-top), sigma/FINE, mode="nearest", truncate=5), 1e-300))+top


def around():
    """The offsets over which the error of a place is integrated, the place itself in the middle."""
    n = math.ceil(REACH/FINE)
    return FINE*np.arange(-n, n+1)


@functools.lru_cache(8)
def common(width, tail):
    """ln of the share of the law of the common error in each cell: Student's law in two dimensions, which is far wider than a normal one at its feet. Summed over 5 x 5 points of a cell, for it is narrower than one."""
    u = around()
    x = (u[:, None]+(np.arange(5)-2)/5*FINE).ravel()
    p = ((1+(x[:, None]**2+x**2)/width**2/tail)**(-(tail+2)/2)).reshape(len(u), 5, len(u), 5).sum((1, 3))
    return np.log(p/p.sum())


def ln_place(views, ra, dec, law):
    """ln likelihood of all sectors for a source at this place, integrated over the errors of the place."""
    u = around()
    L = np.zeros((len(u), len(u)))
    for v in views:
        L += np.logaddexp(math.log1p(-law["tail"])+blurred(v.near(ra, dec, u), law["each"]), math.log(law["tail"])+v.bad)
    return float(np.logaddexp.reduce((L+common(law["common"], law["feet"])).ravel()))


# ---------------------------------------------------------------- all stars

def source(images, stars, target, depth, depth_err, period, radius=1., density=1.41, law=LAW, views=None):
    """The answer for one signal. images: as measure.settled() leaves them, all sectors together."""
    views = list(views) if views is not None else [Place(im, target, depth, depth_err/depth) for im in images if im.ok.any() and (im.aperture & im.ok).any()]
    src_images = list(images) if images else [v.im for v in views]
    full = any(float(np.nanmax(im.flux)) > me.FULL[im.sec.telescope] for im in src_images) if src_images else False
    if not views:
        return dict(full=bool(full), sectors=0, word="NOT DECIDED", others=0., target=0., stars=[], best_place=None, no_star_there=False)
    year, rows = src_images[0].year, []
    for s in stars:
        off = me.apart(me.moved(target, year), me.moved(s, year)) if s is not target else (0., 0.)
        needs = []
        for v in views:
            f = 1. if s is target else v.im.light(s, target)
            a = v.share(*off)
            needs.append(v.loses/(v.im.star*f*a) if f and a > 0 else math.inf)
        shines = float(np.mean([1/x for x in needs]))    # its mean share of the apertures
        need_ = depth if s is target else 1/shines if shines > 0 else math.inf
        if s is not target and not need_ < 1.3:
            continue    # it does not have the light. A quarter of a magnitude is left for the catalogue
        prior = beforehand(period, need_, s is target, radius if s is target else 1., density if s is target else 1.41)
        rows.append(dict(who=s["who"], target=s is target, arcsec=float(np.hypot(*off)), ra=off[0], dec=off[1], needs=need_, prior=prior, ln_like=ln_place(views, *off, law)))
    axis = min((v.axis for v in views), key=len)    # the pixel files of different sectors can have different sizes
    total = sum(v.spline(axis, axis) for v in views)
    i, j = np.unravel_index(total.argmax(), total.shape)
    best = dict(ra=float(axis[j]), dec=float(axis[i]))
    best["ln_like"] = ln_place(views, best["ra"], best["dec"], law)
    zero_ln = sum(v.zero for v in views) if all(hasattr(v, "zero") for v in views) else None
    return answer(rows, best, dict(full=bool(full), sectors=len(views)), zero_ln=zero_ln)


def answer(rows, best, more, null_ln=None, min_gain=None, zero_ln=None):
    """Chances out of odds and likelihoods, and the word."""
    if not rows or not any(r.get("target") for r in rows):
        return dict(more, word="NOT DECIDED", others=0., target=0., stars=[], best_place=best, no_star_there=False)
    w = np.array([math.log(max(r["prior"], 1e-300))+r["ln_like"] for r in rows])
    p = np.exp(w-np.logaddexp.reduce(w))
    for r, x in zip(rows, p):
        r["chance"] = float(x)
    others = float(sum(r["chance"] for r in rows if not r["target"]))
    mine = float(next(r["chance"] for r in rows if r["target"]))
    limit = 1/(1+math.exp(SURE/2))
    lns = [r["ln_like"] for r in rows]
    empty = best is not None and math.isfinite(best["ln_like"]) and all(math.isfinite(x) for x in lns) and 2*(best["ln_like"]-max(lns)) > SURE
    ev = verdict.pixel_evidence(sources=rows, best=best, need_best=True, full=bool(more.get("full")), sectors=more.get("sectors"), null_ln=null_ln, min_gain=min_gain, zero_ln=zero_ln)
    word = "NOT DECIDED" if not ev["usable"] else "OTHER STAR" if mine < limit else "ON TARGET" if others < limit and not empty else "NOT DECIDED"
    return dict(more, word=word, others=others, target=mine, stars=sorted(rows, key=lambda r: -r["chance"]), best_place=best, no_star_there=bool(empty))


# ---------------------------------------------------------------- Kepler: the place that the project measured itself

KEPLER = json.loads((HERE/"where_kepler.json").read_text()) if (HERE/"where_kepler.json").is_file() else None
FULL_KEPLER = 11.5    # brighter stars fill their pixels, and no place of the lost light can be read from them (Bryson et al. 2013, section 5)
AROUND_KEPLER = 70.    # arcsec: so far stars are asked. The share of light was measured up to 60
FAR_KEPLER = 60.    # arcsec: as far as the parents of false KOIs were looked for here. A place that is wrong altogether can be anywhere within


def ln_offset(measured, err, place, law, star=None):
    """ln likelihood of the measured place (arcsec east and north of the catalogue place) if the light is lost at `place`: a normal law with the errors of the table, a systematic error on top, and a tail for a place that is wrong altogether.
    star: how far it stands from the target, (east, north). Kepler kept few pixels around each target, and of a star farther than about 10 arcsec only the wings fell on them. The fit of a single star then puts the lost light somewhere on the way to it: the farther
    the star, the nearer to the target. How often the place is that of the star itself, and where it lies otherwise, was measured on false alarms whose source is known by its period."""
    v = np.asarray(err, float)**2+law["common"]**2
    d = np.asarray(measured, float)-np.asarray(place, float)
    ln = -.5*(d*d/v).sum()-.5*np.log(v).sum()-math.log(2*math.pi)
    away = math.hypot(*star) if star is not None else 0.
    if away > 0:
        exact, part, along, beside = (np.interp(math.log(away), law["way"]["ln_arcsec"], law["way"][k]) for k in ("exact", "part", "along", "beside"))
        nearer = min(away/math.exp(law["way"]["ln_arcsec"][0]), 1.)    # nearer than the nearest parent that is known the widths shrink with the distance, as a place between two stars does. For a star on the target itself the law is that of the target
        along, beside = along*nearer, beside*nearer
        u = np.asarray(star, float)/away
        x = np.asarray(measured, float)-(np.asarray(place, float)-np.asarray(star, float))    # from the target itself
        sums = float(np.mean(v))
        a, b = (x@u-part*away)**2/(along**2+sums), (x[0]*u[1]-x[1]*u[0])**2/(beside**2+sums)
        ln = np.logaddexp(math.log(max(exact, 1e-9))+ln, math.log(max(1-exact, 1e-9))-.5*(a+b)-.5*math.log((along**2+sums)*(beside**2+sums))-math.log(2*math.pi))
    return float(np.logaddexp(math.log1p(-law["tail"])+ln, math.log(law["tail"]/(math.pi*FAR_KEPLER**2))))


def shares(arcsec, law):
    """How much of the light of a star at this distance falls into the aperture of the target, against the share of the target's own light: some values of equal weight. Measured on false alarms whose source is known by its period (Coughlin et al. 2014)."""
    middle, wide = (np.interp(math.log(max(arcsec, 1e-3)), law["ln_arcsec"][1:], law[k][1:]) for k in ("log_share", "scatter"))
    nearer = min(arcsec/math.exp(law["ln_arcsec"][1]), 1.)**2    # nearer than any known parent: from there to the target itself as the middle of an image falls off, with the square of the distance
    middle, wide = middle*nearer, wide*nearer
    return np.minimum(10**(middle+wide*norm.ppf((np.arange(15)+.5)/15)), 1.)


def by_kepler(row, stars, target, home, radius=1., density=1.41, law=None):
    """The same answer from the table of the Kepler project (DR25), without a pixel. row: off and err (arcsec, east and north, from the place in the Kepler Input Catalog), depth, period, magnitude. home: that place in degrees."""
    law, year = law or KEPLER, 2011.4
    seen = (row["magnitude"] >= FULL_KEPLER and all(math.isfinite(float(x)) for x in (*row["off"], *row["err"])) and min(row["err"]) > 0)
    rows = []
    for s in stars:
        off = me.apart(home, me.moved(s, year))
        away = float(np.hypot(*me.apart(me.moved(target, year), me.moved(s, year)))) if s is not target else 0.
        if s is target:
            needs, prior = row["depth"], beforehand(row["period"], row["depth"], True, radius, density)
        elif s["g"] is None or target["g"] is None or away > AROUND_KEPLER:
            continue
        else:
            some = row["depth"]/10**(-.4*(s["g"]-target["g"]))/shares(away, law)
            if some.min() >= 1.3:
                continue
            needs, prior = float(np.median(some)), float(np.mean([beforehand(row["period"], x) if x < 1.3 else 0. for x in some]))
        rows.append(dict(who=s["who"], target=s is target, arcsec=away, ra=off[0], dec=off[1], needs=needs, prior=prior, ln_like=ln_offset(row["off"], row["err"], off, law, None if s is target else me.apart(me.moved(target, year), me.moved(s, year))) if seen else 0.))
    best = dict(ra=row["off"][0], dec=row["off"][1], ln_like=ln_offset(row["off"], row["err"], row["off"], law)) if seen else None
    # Kass & Raftery (1995, JASA 90, 773, section 3.2 p. 777 & section 4.1.3 Eq. 9): fixed Gaia star H1 (d1=0) vs uniform disk H0 (d0=0) gives exact 2 ln B10 = 2*(max ln - null_ln) >= 2.0 (verdict.KEPLER_MIN_GAIN).
    null_ln = -math.log(math.pi*FAR_KEPLER**2) if seen else None
    return answer(rows, best, dict(full=not seen, sectors=0, by="the place that the Kepler project measured (DR25)"), null_ln=null_ln, min_gain=verdict.KEPLER_MIN_GAIN if seen else None)
