"""Which patches of a K2 pixel file lose the light of a dip? K2's telescope rolled by up to a pixel every six hours, so a difference of images shows the motion and not the dip. where.py asks this file instead.

* The pixels are divided into a core and three rings around the target, each ring in four quarters. So the light says how far away a source is and on which side.
* Light of a patch = slow curve in time + curve of the position along the roll, anew for each eight days + depth x shape of the dip. All are solved in one equation. So no dip is taken off by a correction made before, and the equation itself tells what part of a
  dip the roll could imitate: of the shape s only the part Ms counts that no curve of time and roll can make, and a dip of which less than half is left is not used.
* The position along the roll is the one of the whole telescope (POS_CORR of the mission, or ARCLENGTH of K2SFF: Vanderburg & Johnson 2014). Never the centre of the light itself: an eclipse of a neighbour moves that, and the correction would take the eclipse off.
* The noise is the same measurement at all places without a dip. The patches are so few that their covariance is known whole; for a covariance that is itself measured the likelihood is a t-distribution (Sellentin & Heavens 2016).
* Bad single cadences are left out inside of the dips by the same limits as outside, or the dips look noisier than the places that they are compared with.

Tested by a plan written beforehand (.local/experiments/k2where: PLAN.md, result.txt; at most 2 wrong of 120 were allowed in each set). 120 planets with a measured mass or in multiple systems: 113 right, 1 wrong, 6 undecided. 120 real eclipses of a star beside the
target, seen in real pixels: 78 right, 1 wrong, 41 undecided. K2-78 b, K2-92 b and K2-256 b, validated once and then refuted (Cabrera et al. 2017; Tarrants & Mendes 2023), come out OTHER STAR, on the star that these papers name. K2-82 b gets no answer.
The limits (7 and 5 sigma for single cadences, 6 for single dips), the parts of eight days with twelve bends and the rings are my own; they leave the least noise in the places without a dip."""
import math
import re
import warnings

import numpy as np
from astropy.io import fits
from astropy.wcs import WCS
from scipy.interpolate import BSpline, RectBivariateSpline

import measure as me
import where

CADENCE = .0204336    # days: half an hour
RINGS = (1.5, 3., 5.)    # pixels
KNOTS, PART, BENDS = 1.5, 8., 12    # days between the knots of the slow curve (K2SFF has the same), days of one curve of the roll, and its bends
STEP, FINE, REACH = .5, .125, 12.    # arcsec. Accuracy: half of either moves no ln odds that matter by a tenth
LAW = dict(common=.06, feet=1, each=.16, tail=.0072)    # arcsec: the largest errors of the place that 113 planets in 137 campaigns allow at one sigma (the likeliest are none); tail: 1/(campaigns+2), for none pointed elsewhere
NODES = np.linspace(-6.4, 6.4, 33)    # steps of the sum over the strength of a dip, as sinh of them, in widths of its peak. Accuracy: within .02 of the exact ln likelihood (tests)
SOURCES = dict(
    roll=("Vanderburg2014", "section 3", "the light of a patch corrected by its position along the roll; slow changes by a B-spline with a break every 1.5 days", "both in one equation with the dip, and not one after the other; patches in quarters beside round ones; the position from the mission's POS_CORR"),
    measured_covariance=("Sellentin2016", "equation 12", "the likelihood for a covariance out of N samples: a power -N/2 of 1 + chi2/(N-1)", "the misfit of the image is added to the covariance, and the light that is lost is integrated over what is known of it"),
    refuted=("Cabrera2017", "sections 2.1 to 2.3", "K2-78 b, K2-82 b and K2-92 b are eclipses of stars beside the target, and which", "as a test, not as a limit"),
    refuted_too=("Tarrants2023", "section 3.7", "K2-256 b has the period of a spectroscopic binary 78.51 arcsec away", "as a test, not as a limit"),
    pairs=("Kruse2019", "table 9", "579 eclipsing binaries of K2 with period, time, length and depth", "as sources whose place is known, for the test"))


def read(pixels, k2sff=None):
    with fits.open(pixels, memmap=False) as h, warnings.catch_warnings():
        warnings.simplefilter("ignore")
        d, wcs = h[1].data, WCS(h[2].header)
        quality, t, cube = np.asarray(d["QUALITY"], np.int64), np.asarray(d["TIME"], float)+2454833, np.asarray(d["FLUX"], float)
        number, place = np.asarray(d["CADENCENO"], int), np.c_[np.asarray(d["POS_CORR1"], float), np.asarray(d["POS_CORR2"], float)]
        own = (np.asarray(h[2].data).astype(int) & 2) > 0
    good, arc = np.isfinite(t) & ((quality & ~(2048 | 8192)) == 0) & (np.nansum(cube, (1, 2)) != 0), np.full(len(t), np.nan)    # these two marks are for cosmic rays and jumps of single pixels, and a deep dip gets them too
    if k2sff:
        with fits.open(k2sff, memmap=False) as h:
            b = h["BESTAPER"].data
            at = {int(c): (a, m) for c, a, m in zip(b["CADENCENO"], b["ARCLENGTH"], b["MOVING"])}
        for i, c in enumerate(number):
            if c in at and not at[c][1]:
                arc[i] = at[c][0]
    return dict(t=t, cube=cube, good=good, arc=arc, place=place, wcs=wcs, own=own)


def along_the_roll(R, mission=True):
    p = R["place"]
    g = R["good"] & np.isfinite(p).all(1) & (np.abs(p).max(1) < 5)
    if not mission:
        me.need(np.isfinite(R["arc"]).sum() > 500, "no position along the roll")
        return R["arc"], np.zeros(len(p))
    me.need(g.sum() > 500 and p[g].std() > 0, "the mission gives no position along the roll")
    c = np.where(g[:, None], p-np.median(p[g], 0), 0)
    v = np.linalg.svd(c[g], full_matrices=False)[2]
    along, across = c@v[0], c@v[1]
    step = np.r_[0, np.abs(np.diff(along))]
    return np.where(g & (step < 6*np.median(step[g])), along, np.nan), across    # a cadence in which it jumps was taken while the thrusters fired


def curves(t, arc, across):
    """Columns of the slow curve, and of all curves together."""
    knots = np.arange(t[0]+KNOTS, t[-1]-KNOTS/2, KNOTS)
    knots = [k for k in knots if ((t > k-KNOTS) & (t < k)).sum() > 8 and ((t > k) & (t < k+KNOTS)).sum() > 8]
    a, b = t.min(), t.max()
    slow = BSpline.design_matrix(np.clip(t, a, b), np.r_[[a]*4, knots, [b+1e-9]*4], 3).toarray()
    ends, out = np.linspace(t[0], t[-1]+1e-6, max(1, round((t[-1]-t[0])/PART))+1), []
    few, pieces = 5*BENDS, []
    for a, b in zip(ends, ends[1:]):
        i = (t >= a) & (t < b)
        if pieces and i.any() and min(i.sum(), pieces[-1].sum()) < few:    # too few for a curve of their own, after a gap: they go with the piece beside them
            pieces[-1] = pieces[-1] | i
        elif i.any():
            pieces.append(i)
    for i in pieces:
        if i.sum() < few:
            continue
        q = np.unique(np.quantile(arc[i], np.linspace(0, 1, BENDS+1)))
        B = np.zeros((len(t), len(q)))
        for j in range(len(q)):
            B[i, j] = np.interp(arc[i], q, np.eye(len(q))[j])
        out.append(B[:, 1:])    # one of them is the constant of the slow curve
        if np.ptp(across) > 0:
            out.append(np.where(i, across-across[i].mean(), 0)[:, None])
    return slow, np.hstack([slow]+out)


def form(t, centre, h, flat):
    """A dip of depth 1, h days long, flat for this part of it, as exposures of half an hour see it."""
    u = np.abs(t[:, None]-centre+(np.arange(7)-3)/7*CADENCE)
    return np.clip((h/2-u)/max(h/2*(1-flat), 1e-6), 0, 1).mean(1)


def base(A):
    U, s, _ = np.linalg.svd(A, full_matrices=False)
    return U[:, s > 1e-9*s[0]]


def divided(shape, x, y):
    """The number of the patch of each pixel: 0 for the core, then four quarters for each ring."""
    yy, xx = np.mgrid[:shape[0], :shape[1]]
    ring = np.searchsorted(RINGS, np.hypot(xx-x, yy-y))
    return np.where(ring == 0, 0, 1+4*(ring-1)+np.floor((np.arctan2(yy-y, xx-x)+math.pi/4)/(math.pi/2)).astype(int) % 4)


def spread(x):
    return 1.4826*np.median(np.abs(x-np.median(x, 0)), 0)


class Light:
    """The patches of one campaign, and last the main patch: their light, and what time and roll can do."""
    def __init__(self, R, patch, clocks, main, mission=True):
        arc, across = along_the_roll(R, mission)
        g = R["good"] & np.isfinite(arc)
        t, arc, f = R["t"][g], arc[g], R["cube"][g]
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            self.flux = np.nanmedian(f, 0)
        self.ok = np.isfinite(self.flux) & (np.isfinite(f).mean(0) > .99)
        f = np.where(np.isfinite(f), f, self.flux)
        self.patch, self.main = np.where(self.ok, patch, -1), main & self.ok
        self.ids = [i for i in range(patch.max()+1) if (self.patch == i).any()]
        F = f.reshape(len(f), -1)
        Y = np.c_[np.stack([F[:, (self.patch == i).ravel()].sum(1) for i in self.ids], 1), F[:, self.main.ravel()].sum(1)]
        slow, A = curves(t, arc, across[g])
        dark, keep = np.zeros(len(t), bool), np.ones(len(t), bool)
        for P, T0, h in clocks:
            dark |= np.abs((t-T0+P/2) % P-P/2) < h*.6+CADENCE
        self.level = np.median(Y[:, -1])
        Y = Y/(slow@np.linalg.lstsq(slow[~dark], Y[~dark, -1], rcond=None)[0]/self.level)[:, None]
        for _ in range(4):    # bad single cadences outside of the dips
            i = keep & ~dark
            res = Y-A@np.linalg.lstsq(A[i], Y[i], rcond=None)[0]
            z = np.abs(res)/(1.4826*np.median(np.abs(res[i]), 0))
            new = keep & (dark | (z.max(1) < 7) & (z[:, -1] < 5))
            if new.sum() == keep.sum():
                break
            keep = new
        self.t, self.Y, self.A, self.slow, self.dark, self.f = t[keep], -Y[keep], A[keep], slow[keep], dark[keep], f[keep]    # light that is lost counts as positive
        self.span = self.t[0], self.t[-1]

    def dips(self, centres, h, flat):
        return np.stack([form(self.t, c, h, flat) for c in centres], 1) if len(centres) else np.zeros((len(self.t), 0))

    def times(self, P, T0):
        return T0+np.arange(math.ceil((self.t[0]-T0)/P), math.floor((self.t[-1]-T0)/P)+1)*P

    def neighbours_in_time(self, others):
        """The dips of the other planets of the star: each has a depth of its own."""
        return [self.dips([x for x in self.times(p, t0) if (np.abs(self.t-x) < h/2).any()], h, .6) for p, t0, h in others]

    def scene(self, centres, w, h, flat):
        """The image as it would be without the dips at the moments of the dips, from the same equation, pixel by pixel. A few dips do not see all positions of the roll."""
        S = self.dips(centres, h, flat)@(w/w.sum())
        hide = self.dark | (S > 0)
        for c in centres:
            hide |= np.abs(self.t-c) < h*.6+CADENCE
        X = self.f.reshape(len(self.f), -1)
        g = np.linalg.lstsq(self.A[~hide], X[~hide], rcond=None)[0]
        return (S@(self.A@g)/S.sum()).reshape(self.f.shape[1:])

    def bad_cadences(self, P, T0, h, flat, others):
        """Bad single cadences inside of the dips, by the same limits as outside, against the dip that was fitted. The form of the dip is not known exactly: up to half of it a cadence may miss."""
        for _ in range(3):
            S = self.dips(self.times(P, T0), h, flat)
            S = S[:, S.sum(0) > 0]
            X = np.hstack([self.A, S, *self.neighbours_in_time(others)])
            Q = base(X)
            r, own = self.Y-Q@(Q.T@self.Y), 1-(Q**2).sum(1)
            n = self.A.shape[1]
            size = np.abs(S@np.linalg.lstsq(X, self.Y, rcond=None)[0][n:n+S.shape[1]])
            z = np.maximum(np.abs(r)-.5*size, 0)/np.sqrt(np.maximum(own, .05))[:, None]/(1.4826*np.median(np.abs(r[~self.dark]), 0))
            bad = self.dark & ((z.max(1) > 7) | (z[:, -1] > 5))
            if not bad.any():
                break
            self.t, self.Y, self.A, self.slow, self.dark, self.f = (a[~bad] for a in (self.t, self.Y, self.A, self.slow, self.dark, self.f))

    def measure(self, P, T0, h, flat, others):
        """What every patch loses in all dips together, the same for places without one, each as sure as the dips together, and the number of dips."""
        near, full = lambda x: (np.abs(self.t-x) < h/2+CADENCE/2).sum(), h/CADENCE
        c = np.array([x for x in self.times(P, T0) if near(x) >= max(1, .6*full)])
        S, X, Qs = self.dips(c, h, flat), [self.A, *self.neighbours_in_time(others)], base(self.slow)
        without = lambda V, Q: V-Q@(Q.T@V)
        MS = without(S, base(np.hstack(X)))
        G = S.T@MS
        use = np.diag(G)/np.maximum((S*without(S, Qs)).sum(0), 1e-12) > .5 if len(c) else np.zeros(0, bool)
        S, MS, G, c = S[:, use], MS[:, use], G[np.ix_(use, use)], c[use]
        me.need(len(c), "no transit of which half can be told from the roll")
        V = np.linalg.pinv(G)
        D, w = V@(MS.T@self.Y), 1/np.diag(V)
        Q, away = base(np.hstack(X+[S])), lambda x, clocks: all(abs((x-t0+p/2) % p-p/2) > (h+hh)/2 for p, t0, hh in clocks)
        f = np.array([x for x in np.arange(self.t[0]+h/2, self.t[-1]-h/2, max(h, CADENCE)) if near(x) >= max(1, .6*full) and away(x, [(P, T0, h), *others])])
        me.need(len(f) >= 20, "too few places without a transit")
        S = self.dips(f, h, flat)
        MS = without(S, Q)
        wf = (S*MS).sum(0)
        u = wf/np.maximum((S*without(S, Qs)).sum(0), 1e-12) > .5
        me.need(u.sum() >= max(20, self.Y.shape[1]+1), "too few places without a transit that can be told from the roll")    # and more than patches, or their covariance has no inverse
        Z = (MS[:, u].T@self.Y)/np.sqrt(wf[u])[:, None]    # of the same weight
        if len(c) >= 4:    # a single transit far from the others of the same clock
            m = np.median(D, 0)
            k = (np.maximum(np.abs(D-m)-.2*np.abs(m), 0)*np.sqrt(w)[:, None]/spread(Z))[:, :-1].max(1) < 6
            if k.sum() >= max(3, .5*len(c)):
                c, D, w = c[k], D[k], w[k]
        # The same period at other phases: a clock in step with the roll meets the same positions each time, and their errors do not average out
        late = np.arange(h, P-h/2, h)
        late, T = late if len(late) <= 200 else late[np.linspace(0, len(late)-1, 200).astype(int)], []
        for x in late:
            if abs((x+P/2) % P-P/2) >= h:
                cc = [y for y in c+x if y < self.t[-1]-h/2 and near(y) >= max(1, .6*full) and away(y, others)]
                if len(cc) >= max(1, .5*len(c)):
                    T.append(self.dips(cc, h, flat).sum(1))
        d, m, sc, n, beta = (D*w[:, None]).sum(0)/w.sum(), np.median(Z, 0), spread(Z), Z.shape[1]-1, 1.
        if len(T) >= 2:
            S = np.stack(T, 1)
            MS = without(S, Q)
            own = (S*MS).sum(0)
            MS, own = MS[:, own > 1e-9*own.max()], own[own > 1e-9*own.max()]
            K = (MS.T@self.Y)/np.sqrt(own)[:, None]
            C = np.atleast_2d(np.cov(np.clip((Z-m)/sc, -5, 5)[:, :n].T))
            K = np.clip(((K-m)/sc)[:, :n], -8, 8)
            beta = math.sqrt(max(1., float(np.median(np.einsum("ij,jk,ik->i", K, np.linalg.inv(C), K)))/(n*(1-2/(9*n))**3)))    # against the middle of chi2
        return dict(centres=c, w=w, loss=d, noise=(m+(Z-m)*beta)/math.sqrt(w.sum()), beta=beta)


def settle_clock(lights, P, T0, h, unsure, others):
    """Middle, length and form of the dip in the main patches of all campaigns together. unsure: days."""
    best, span = None, min(max(unsure, h/4), P/4)
    for l in lights:
        Q = base(np.hstack([l.A, *l.neighbours_in_time(others)]))
        y = l.Y[:, -1]-Q@(Q.T@l.Y[:, -1])
        l.plain = Q, y, (1.4826*np.median(np.abs(y[~l.dark])))**2
    steps = [(x, y, z) for x in np.linspace(-span, span, max(9, 2*math.ceil(span/(h/6))+1)) for y in (.5, .65, .8, 1, 1.25, 1.55) for z in (.1, .5, .85)]
    for _ in range(2):
        for late, k, flat in steps:
            top = bottom = 0
            for l in lights:
                Q, y, v = l.plain
                ph = (l.t-T0-late+P/2) % P-P/2
                if not (np.abs(ph) < h*k/2+CADENCE).any():
                    continue
                s = form(ph, 0., h*k, flat)
                ms = s-Q@(Q.T@s)
                top, bottom = top+ms@y/v*l.level, bottom+ms@s/v*l.level**2
            if bottom > 0 and top > 0 and (best is None or top*top/bottom > best[0]):
                best = top*top/bottom, late, k, flat
        me.need(best, "no dip at this clock")
        steps = [(best[1]+a*span/8, best[2]*b, min(.95, max(.05, best[3]+c))) for a in (-1, -.5, 0, .5, 1) for b in (.9, 1, 1.1) for c in (-.2, 0, .2)]
    return T0+best[1], h*best[2], best[3]


class Place:
    """ln likelihood of what the patches of one campaign lose, for a loss at any place on the sky. where.source() asks it as it asks where.Place."""
    def __init__(self, im, light, loss, noise, depth, rel):
        n, self.im = len(light.ids), im
        self.G = np.stack([light.patch == i for i in light.ids]).astype(float)
        X, m = noise[:, :n], np.median(noise[:, :n], 0)
        sc = spread(X)
        X = np.clip((X-m)/sc, -5, 5)*sc
        self.n, self.inside, home = len(X), im.aperture & im.ok, im.star*im.point(im.x, im.y)
        self.loses = depth*home[self.inside].sum()
        wrong = im.misfit*depth*np.nanmax(home)    # the image of a star is not known better than this
        self.W, self.d, self.s2 = np.linalg.inv(X.T@X/(self.n-1)+np.diag((self.G**2).sum((1, 2))*wrong**2)), loss[:n]-m, rel**2+where.WINGS**2
        self.dWd = float(self.d@self.W@self.d)
        half = STEP*math.ceil((max(im.flux.shape)/2+2)/min(np.hypot(*im.per_arcsec))/STEP)
        self.axis = np.arange(-half, half+STEP/2, STEP)
        T = np.array([[self.seen(r, d) for r in self.axis] for d in self.axis])
        self.parts = [RectBivariateSpline(self.axis, self.axis, T[:, :, k]) for k in range(n+1)]    # what a patch gets of a star at a place is smooth over a pixel. The likelihood is not
        self.grid = self.like(T.reshape(-1, n+1)).reshape(T.shape[:2])
        self.spline = RectBivariateSpline(self.axis, self.axis, self.grid)
        self.bad = float(np.logaddexp.reduce(self.grid.ravel())-math.log(self.grid.size))    # a campaign that points anywhere
        self.zero = float(self.like(np.zeros((1, n+1)))[0])    # ln likelihood of no signal at all (m = 0 or infinite noise)

    def seen(self, ra, dec):
        """The share of a star's light at this place that each patch gets, and last the aperture."""
        p = self.im.point(*np.add((self.im.x, self.im.y), self.im.per_arcsec@(ra, dec)))
        return np.r_[np.tensordot(self.G, np.where(self.im.ok, p, 0), 2), p[self.inside].sum()]

    def share(self, ra, dec):
        return float(self.seen(ra, dec)[-1])

    def tail(self, chi2):
        return -.5*self.n*np.log1p(np.maximum(chi2, 0)/(self.n-1))

    def like(self, T):
        """ln of the mean of the law of the misfit over the strength A of the dip, which the light curve and the wings of the image give as 1 with an error. That law has wide feet, so the two can disagree and there can be two peaks. Each is found, and the sum goes around both."""
        m = T[:, :-1]*(self.loses/np.maximum(T[:, -1], where.LEAST))[:, None]
        mW = m@self.W
        dm, mm = mW@self.d, np.maximum((mW*m).sum(1), 1e-30)
        want, rest = dm/mm, np.maximum(self.dWd-dm*dm/mm, 0)    # the strength that the patches want, and the misfit that is left with it
        stiff = lambda A: self.n*mm/(self.n-1+rest+mm*(A-want)**2)
        peaks = []
        for A in (want, np.ones_like(want)):
            for _ in range(60):
                k = stiff(A)
                A = (k*want+1/self.s2)/(k+1/self.s2)
            peaks.append((A, 1/np.sqrt(stiff(A)+1/self.s2)))
        out = -np.inf
        for A, w in peaks:
            x = A[:, None]+w[:, None]*np.sinh(NODES)
            dense = sum(1/(v[:, None]*np.sqrt(1+((x-B[:, None])/v[:, None])**2)) for B, v in peaks)    # how close the steps of both sums lie here
            out = np.logaddexp(out, np.logaddexp.reduce(self.tail(rest[:, None]+mm[:, None]*(x-want[:, None])**2)-.5*(x-1)**2/self.s2-np.log(dense), 1))
        return out+math.log(NODES[1]-NODES[0])-.5*math.log(2*math.pi*self.s2)

    def near(self, ra, dec, offsets):
        n, end = len(offsets), self.axis[-1]
        if max(abs(ra), abs(dec)) > end:
            return np.full((n, n), float(self.like(self.seen(ra, dec)[None])[0]))
        return self.like(np.stack([s(np.clip(dec+offsets, -end, end), np.clip(ra+offsets, -end, end)).ravel() for s in self.parts], 1)).reshape(n, n)


def source(files, stars, target, P, T0, h, others=(), unsure=0., star=(1., 1.41)):
    """The answer of where.source() for a star of K2. files: {campaign: (pixel file, file of K2SFF or None)}; h: days; others: (period, middle, days) of the other planets of the star; star: its radius in suns and density in g/cm3."""
    from types import SimpleNamespace
    lights, why, done = [], [], []
    for name, (pixels, k2sff) in sorted(files.items()):
        try:
            R = read(pixels, k2sff)
            year, shape = 2000+(np.nanmedian(R["t"])-2451545)/365.25, R["cube"].shape[1:]
            x, y = (float(v) for v in R["wcs"].all_world2pix(*me.moved(target, year), 0))
            me.need(-.5 < x < shape[1]-.5 and -.5 < y < shape[0]-.5, "the target is outside of the pixels")
            yy, xx = np.mgrid[:shape[0], :shape[1]]
            r, tries = np.hypot(xx-x, yy-y), []
            for main in (R["own"] if R["own"][round(y), round(x)] else r < 2.5, r < 2.5, r < 3.5, r < 5):    # the main patch: the one with the least noise against its light
                clocks, patch = [(P, T0, h), *others], divided(shape, x, y)
                try:
                    l = Light(R, patch, clocks, main)
                except ValueError:
                    me.need(k2sff, "no position along the roll")
                    l = Light(R, patch, clocks, main, mission=False)
                m = l.measure(P, T0, h, .6, others)
                tries.append((float(spread(m["noise"][:, -1]*math.sqrt(m["w"].sum())))/max(l.flux[l.main].sum(), 1e-9), l))
            l = min(tries, key=lambda q: q[0])[1]
            l.name, l.wcs = name, R["wcs"]
            lights.append(l)
        except (ValueError, OSError, KeyError, IndexError, np.linalg.LinAlgError) as exc:
            why.append(f"campaign {name}: {exc}")
    me.need(lights, "; ".join(why) or "no campaign")
    T0, h, flat = settle_clock(lights, P, T0, h, unsure, others)
    for l in lights:
        try:
            l.bad_cadences(P, T0, h, flat, others)
            m = l.measure(P, T0, h, flat, others)
            scene = l.scene(m["centres"], m["w"], h, flat)
            im = me.Image(SimpleNamespace(telescope="Kepler", no=l.name, name=f"K2 C{l.name}", span=l.span), np.where(l.ok, scene, np.nan), None, l.main, l.wcs, np.zeros(l.flux.shape), np.ones(l.flux.shape), 1.)
            im.known = float(scene[l.main].sum())
            im.settle(stars, target)
            me.need(im.misfit < me.MISFIT, f"the pixels miss the model of the star and its neighbours by {im.misfit:.1f} of the brightest one")
            home = im.star*im.point(im.x, im.y)[l.main & im.ok].sum()
            done.append((im, l, m, m["loss"][-1]/home, float(spread(m["noise"][:, -1]))/home))
        except (ValueError, np.linalg.LinAlgError) as exc:
            why.append(f"campaign {l.name}: {exc}")
    me.need(done, "; ".join(why))
    w = np.array([1/q[4]**2 for q in done])
    depth, err = float((np.array([q[3] for q in done])*w).sum()/w.sum()), float(1/math.sqrt(w.sum()))
    me.need(depth > 4*err, f"the patches do not see the dip: {1e6*depth:.0f} +- {1e6*err:.0f} ppm")
    before = where.FINE, where.REACH
    try:
        where.FINE, where.REACH = FINE, REACH
        where.common.cache_clear()
        got = where.source([q[0] for q in done], stars, target, depth, err, P, *star, law=LAW, views=[Place(im, l, m["loss"], m["noise"], depth, err/depth) for im, l, m, _, _ in done])
    finally:
        where.FINE, where.REACH = before
        where.common.cache_clear()
    return dict(got, by=f"{sum(len(q[2]['centres']) for q in done)} dips in {len(done)} campaigns of K2, in patches of the pixels corrected for the roll"+(f" ({'; '.join(why)})" if why else ""), depth=depth, depth_err=err)
