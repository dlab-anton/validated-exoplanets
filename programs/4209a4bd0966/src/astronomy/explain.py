"""The light of a star, clocks in it, and the record: what decide.py stands on, and what tools/explain starts. It says which signals explain the light, whatever the lists say (DESIGN_CORE.md).

A clock is a period, a day and a length, with the dips that the light has at its times. Whether one is there decide.py says, with one probability for each complete explanation of the star. What a list says only gives a name to an answer.

An answer ends in one of these ways: "settled", if all other explanations that were weighed have together less than 1 chance in 148 (2 ln B above 10, "very strong" in Kass and Raftery 1995, section 3.2). What nobody weighed can go wrong too, so honest.py corrects its chances; "open", with the chance of each period and how likely the dips
came once; "one dip", a planet that passed once, whose period nobody can know from this light; "not explained", when a light curve does not have the dip or more than two signals share a period; "a wave" of the star itself."""
import argparse
import copy
import json
import math
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import sys

import numpy as np
from scipy.special import erfcinv

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent/"autolab")]
from core import need
import fast
import joint
import measure
import seek
import verdict

VERY_STRONG = 10.    # 2 ln B, Kass and Raftery (1995), the table of section 3.2
STEPS = seek.PLAN["steps_per_length"]


# How often does a dip come that comes once, a day, and how deep? Measured on 26 December 2026 in the light of 197 stars with their known planets taken out, 69,000 days: about 300 ppm (Kepler, 3 dips in 2,942 days), 1,000, 3,000, 10,000 and
# 30,000 ppm (TESS: 19, 39, 12 and 6 dips in 21,000 to 58,000 days in which such a dip would have been seen). Real planets that passed once are among them, so it is rather too often than too seldom. (tools/rate counts it again)
SIZES, LONE = np.array([3e-4, 1e-3, 3e-3, 1e-2, 3e-2]), np.array([.00102, .00091, .00073, .00021, .00010])
SHARES = np.log(LONE/LONE.sum())
RARE = math.exp(-VERY_STRONG/2)    # the same scale as a share: 1 in 148. What is rarer than that among all planets is not searched for


def price(looked):
    """What a gain has to be to count, after so many alternatives were looked at."""
    return VERY_STRONG+2*math.log(max(looked, 1))


# ---------------------------------------------------------------- the light

class Light:
    """The light curves of a star, seen with some of its signals taken out. What was worked out once is kept."""
    def __init__(self, sectors, density, pool):
        self.pool, self.density, self.sectors = pool, density, seek.ready(sectors, pool, density)
        self.tried = 1e9    # how many clocks a blind search tries. made_up.py asks with it whether a planet could be found
        self.zero, self.kept, self.known = float(min(s.t[0] for s in self.sectors)), {}, ()    # known: the signals that are found by now
        self.span = float(max(s.t[-1] for s in self.sectors))-self.zero
        # The lengths of a dip: those of the search, and longer ones in the same steps, up to the longest that a planet can have of which one dip falls into this light. Seven years of light and a star like the sun: 30 hours
        self.hours = list(seek.PLAN["hours"])
        most = float(seek.usual_lengths(2*self.span, density, RARE)[1][0])
        while self.hours[-1] < most and self.hours[-1]/24 < min(max(s.t[-1]-s.t[0] for s in self.sectors)/5, 3):
            self.hours.append(round(1.6*self.hours[-1], 1))

    def beside(self):
        """The same light as the second maker has it, where two makers corrected the same pixels each in its own way: for K2, K2SFF beside EVEREST. None if no sector has one."""
        if "beside" not in self.kept:
            two = [copy.copy(s) for s in self.sectors if getattr(s, "pair", None) == ("K2SFF", "EVEREST") and np.isfinite(s.sap).all()]
            for s in two:
                s.y = s.sap
            other = copy.copy(self) if two else None
            if two:
                other.sectors, other.kept, other.known = two, {}, ()
            self.kept["beside"] = other
        return self.kept["beside"]

    def without(self, hidden):
        """The light curves without these signals, (period, day, width in hours) each. Planets add up, so the shape of each dip is subtracted, and nothing is cut out: where two pass at once, the other one is still there."""
        if not hidden:
            return self.sectors
        key = "without", hidden
        if key not in self.kept:
            shape = dip_shape(self.without(hidden[:-1]), *hidden[-1])
            self.kept[key] = [peeled(s, hidden[-1], shape) for s in self.without(hidden[:-1])]
            self.kept["shape", hidden] = shape
        return self.kept[key]

    def star(self, i):
        """The star in light curve i, learned from the light in which everything known is taken out. The numbers are rounded to what can be told apart, so that a period that changes in its sixth digit does not ask for a new one."""
        s, rough = self.sectors[i], tuple(sorted((round(math.log(x[0]), 2), round(math.log(x[2]), 0), round(x[1], 1) if x[0] > 2*self.span else 0) for x in self.touch(i, self.known)))
        if ("learned", i, rough) not in self.kept:
            now = self.without(self.known)[i]
            first = self.kept.get(("learned", i, ()))
            if now is s and first:
                got = first
            else:
                y = 1-now.y/np.median(now.y)
                ok = joint.calm(s.t, y, s.white)
                got = joint.learned(s.t[ok], y[ok], s.white)
            got = tuple(round(round(x/d)*d, 6) for x, d in zip(got, (.2, .2, .02)))
            y = 1-now.y/np.median(s.y)
            ever = self.kept.setdefault(("ever", i), {})    # the likelihood can have two tops, a star that swings fast and one that swings slowly. The search for the best one ends on either of them, so what was found with other signals is tried too
            ever[got] = None
            self.kept["learned", i, rough] = min(ever, key=lambda p: joint.Star(s.t, p).misfit(y)) if len(ever) > 1 else got
        p = self.kept["learned", i, rough]
        if ("star", i, p) not in self.kept:
            self.kept["star", i, p] = joint.Star(s.t, p)
        return self.kept["star", i, p]

    def touch(self, i, hidden):
        """Those of these signals that have a dip in light curve i."""
        key = "touch", i, hidden
        if key not in self.kept:
            t, out = self.sectors[i].t, []
            for one in hidden:
                x, _ = beside_dip(t, one[0], one[1], *one[3:])
                if (np.abs(x) < .75*one[2]/24).any():
                    out.append(one)
            self.kept[key] = tuple(out)
        return self.kept[key]

    def loose(self, i, hidden):
        """What is not known of the signals that are taken out, in light curve i. The place and the length are known to half a step of the search, so each piece of a dip of that size may be off by one part in 2*STEPS of the depth. One column
        for each piece: together they are a dip that is deeper, earlier, longer or of another shape."""
        if fast.on and self.kept.get(("loose", i), (None,))[0] == hidden:    # it is asked for one length after the other, and does not hang on the length
            return self.kept["loose", i][1]
        out, s = fast.Pieces(len(self.sectors[i].t)) if fast.on else [], self.sectors[i]
        for j, one in enumerate(hidden):
            self.without(hidden[:j+1])
            at, off = self.kept["shape", hidden[:j+1]]
            if off.max()/(2*STEPS)*math.sqrt(max(one[2]/24/s.cad, 1)) < .3*s.white:    # less than the noise by far
                continue
            piece, much = one[2]/24/(2*STEPS), off.max()/(2*STEPS)
            if fast.on:
                out.add(s.t, *one[:2], one[3] if len(one) > 3 else (), one[2]/24, piece, much, STEPS)
                continue
            x, n = beside_dip(s.t, *one[:2], *one[3:])
            for m in np.unique(n[np.abs(x) < .5*one[2]/24]):
                for q in range(2*STEPS+1):
                    w = np.where(n == m, much*np.clip(1-np.abs(x/piece-q+STEPS), 0, 1), 0.)
                    if w.any():
                        out.append(w)
        if fast.on:
            self.kept["loose", i] = hidden, out.small()
            return out
        return np.stack(out, 1) if out else np.zeros((len(s.t), 0))

    def near(self, hours):
        """The box of the search that is closest to this length."""
        return min(self.hours, key=lambda h: abs(math.log(h/hours)))

    def table(self, hours, hidden=()):
        """(step, depth, weight, sector) of a dip of this length at every step, each beside the star and all signals that are taken out (joint.py). The noise is what the light has where it gets brighter, if that is more than the
        star and the white noise explain."""
        key = hours, hidden, self.known
        if key not in self.kept:
            got = []
            for i, s in enumerate(self.sectors):
                star = self.star(i)
                base = "boxes", i, star.p
                if base not in self.kept:    # all lengths at once, for the tables that they come from are large and are not kept
                    weights = joint.Weights(star)
                    self.kept[base] = {h: joint.Boxes(weights, s.cad, h, self.zero, STEPS) for h in self.hours}
                boxes = self.kept[base][hours]
                if len(boxes.k) < 12:
                    continue
                def dips(some):
                    now = self.without(some)[i]
                    one = "dips", i, hours, star.p, self.touch(i, some), hash(now.y.tobytes())
                    if one not in self.kept:
                        y, loose = 1-now.y/np.median(now.y), self.loose(i, some)
                        if fast.on and loose.many:
                            # Publish each length only on demand, in the original cache order.
                            # The other answers belong to this exact subtraction and star.
                            key = "batch", i
                            group = star.p, some
                            if self.kept.get(key, (None,))[0] != group:
                                usable = {h: b for h, b in self.kept[base].items() if len(b.k) >= 12}
                                results = fast.all_dips(list(usable.values()), star, y, loose)
                                self.kept[key] = group, dict(zip(usable, results, strict=True))
                            self.kept[one] = self.kept[key][1][hours]
                        else:
                            self.kept[one] = boxes.dips(star, y, loose)
                    return self.kept[one]
                v, w = dips(hidden)
                got.append((boxes.k, v, w, i))
            # Positions depend only on times, cadence and duration. Retain the
            # per-sector results, not another full copy of every subtraction.
            if ("grid", hours) not in self.kept:
                self.kept["grid", hours] = (np.concatenate([x[0] for x in got]),
                                            np.concatenate([np.full(len(k), i) for k, _, _, i in got])) if got else (np.zeros(0), np.zeros(0))
            self.kept[key] = [(v, w) for _, v, w, _ in got]
        parts = self.kept[key]
        if self.kept.get(("joined", hours), (None,))[0] is not parts:
            k, sectors = self.kept["grid", hours]
            v, w = map(np.concatenate, zip(*parts)) if parts else (np.zeros(0), np.zeros(0))
            self.kept["joined", hours] = parts, (k, v, w, sectors)
        return self.kept["joined", hours][1]


def beside_dip(t, period, epoch, off=()):
    """(days from the middle of the nearest dip, number of its orbit). `off`: ((orbit, days), ...) for dips that come early or late. Between two of these the days are drawn as a line."""
    n = np.rint((t-epoch)/period)
    x = t-epoch-n*period
    return (x-np.interp(n, *zip(*off)) if off else x), n.astype(int)


def dip_shape(sectors, period, epoch, width, late=()):
    """What the dips of a signal look like: all of them laid on top of each other, each above its own straight line. (days from the middle, share of the light that is missing). No model of a planet: what is taken out is what is there.
    But a planet only takes light away, so to take it out can only make the star brighter. Where noise would have it the other way, nothing is done. Else dips would come into being that another signal claims, and so on
    without end."""
    days, at, off, sure = width/24, [], [], []
    for s in sectors:
        x, n = beside_dip(s.t, period, epoch, late)
        for m in np.unique(n[np.abs(x) < days/2]):
            i = np.flatnonzero((n == m) & (np.abs(x) < 1.5*days))
            beside = np.abs(x[i]) > days/2
            if min((beside & (x[i] < 0)).sum(), (beside & (x[i] > 0)).sum()) < 3:
                continue
            line = np.polyval(np.polyfit(x[i][beside], s.y[i][beside], 1), x[i])
            at.append(x[i][~beside]), off.append((1-s.y[i]/line)[~beside]), sure.append(np.full((~beside).sum(), s.white**-2.))
    if not at:
        return np.zeros(1), np.zeros(1)
    at, off, sure = map(np.concatenate, (at, off, sure))
    many = max(16, math.ceil(2*width))    # half an hour at most, for the edges are steep
    bins, middle = np.clip(((at/days+.5)*many).astype(int), 0, many-1), []
    for b in np.unique(bins):
        some = np.flatnonzero(bins == b)
        some = some[np.argsort(off[some])]
        half = np.cumsum(sure[some])    # the median, and each value counts by how sure it is
        middle.append((np.average(at[some], weights=sure[some]), max(0., float(np.interp(.5*half[-1], half-.5*sure[some], off[some])))))
    return np.array([-days/2, *(a for a, _ in middle), days/2]), np.array([0., *(b for _, b in middle), 0.])


def peeled(s, signal, shape):
    x, _ = beside_dip(s.t, *signal[:2], *signal[3:])
    more = np.interp(x, *shape, left=0., right=0.)
    if not more.any():
        return s
    out = copy.copy(s)
    out.y = s.y+np.median(s.y)*more
    return out


def together(v, w, hours):
    """How much better do dips of one depth explain these places than glitches do, that come once and have any depth? (2 ln L at the best depth against glitches, the same against nothing at all, that depth). Each place may have a glitch, with the planet and without it, and both ways are
    added up for each place: ln of (1-e) L(dip) + e L(dip and glitch), against (1-e) L(nothing) + e L(glitch). For places that do not hang together that is the exact sum over all ways to say which of them have one. So a deep dip that comes
    once lends nothing to a period, a transit that a flare has spoiled does not speak against its planet, and nobody has to say which dip is which. Without strong dips it is the square of the strength, as always.
    The place of a box is known to half a step, so the depth of one dip is off by a part in 2*STEPS."""
    often = float(LONE.sum())*hours/24    # that one lies on a given dip, which is so long
    if fast.on:
        return fast.together(v, w, SIZES, SHARES, often, 2*STEPS)
    b = v*w
    each = lambda r, s: .5*r*r*s*s/(1+w*s*s)-.5*np.log1p(w*s*s)
    glitch = lambda r: np.logaddexp.reduce([p+each(r, s) for p, s in zip(SHARES, SIZES)], axis=0)+math.log(often)
    clean = math.log1p(-often)
    none = np.logaddexp(clean, glitch(b))
    def score(d):
        d = np.asarray(d)[:, None]
        r = b-d*w
        return 2*(d*b-.5*d*d*w+np.logaddexp(clean+each(r, d/(2*STEPS)), glitch(r))-none).sum(1)
    mean, order = float(b.sum()/w.sum()), np.argsort(v)
    part = np.cumsum(w[order])/w.sum()
    some = np.unique(np.concatenate([[mean], v[order][np.minimum(np.searchsorted(part, (.1, .25, .4, .5, .6, .75, .9)), len(v)-1)], v[np.argsort(-w*v*np.abs(v))[:3]]]))
    some = some[some > 0]
    if not len(some):
        return 0., 0., mean
    for _ in range(3):
        z = score(some)
        i = int(z.argmax())
        d, much = float(some[i]), float(z[i])
        wide = max(w.sum()**-.5, d/50) if _ == 0 else wide/4
        some = np.maximum(d+wide*np.linspace(-2, 2, 9), 1e-9)
    return max(much, 0.), max(much+2*float((none-clean).sum()), 0.), d


class Clock:
    """A period, a day, a length, and the dips that the light has at its times."""
    def __init__(self, light, period, epoch, hours, hidden=(), off=()):
        hours = light.near(hours)
        self.light, self.period, self.epoch, self.hours, self.hidden, self.off = light, float(period), float(epoch), float(hours), hidden, off    # off: which dips come early or late
        self.long = self.hours
        self.fine = self.period, self.epoch    # and the exact ones. The steps of the table are coarser
        k, v, w, s = light.table(hours, hidden)
        step = hours/24/STEPS
        if fast.on and not off:
            self.n, near = fast.hits(k, light.zero, step, self.period, self.epoch)
            first = slice(None)
        else:
            x, n = beside_dip(light.zero+k*step, self.period, self.epoch, off)
            near = np.abs(x) <= step/2
            self.n, first = np.unique(n[near].astype(int), return_index=True)
        self.v, self.w, self.s = v[near][first], w[near][first], s[near][first].astype(int)
        self.weigh()

    def weigh(self):
        total = self.w.sum()
        self.depth = float((self.v*self.w).sum()/total) if total else 0.
        self.score = max(self.depth, 0.)**2*total    # 2 ln L against no dip at all. A brightening explains nothing
        self.much = self.score    # how much of the light the clock explains, with the glitches at its times; and score, how much of that no glitch explains. The first says which explanation is worth more, the second whether it comes again
        if len(self.n) and float((self.v*self.v*self.w).max()) > 12:    # with weaker ones the glitches change nothing
            self.score, self.much, self.depth = together(self.v, self.w, self.hours)

    def times(self):
        return self.epoch+self.n*self.period+(np.interp(self.n, *zip(*self.off)) if self.off else 0.)

    def like(self, other):
        """Are the two one answer? They are if the light cannot tell them apart and they count the same orbits. The dips that only one of them has may together be worth no more than what counts as very strong evidence:
        two clocks that part years later, in light where this dip would not show, are one period with its error. And between the first and the last dip that they share, the number of orbits has to be the same:
        40 days and 20 have the same dips if nobody looked in between, and are two answers."""
        def shared(a, b):
            if a.off or b.off:    # dips that come early and late are at their own times and not at those of the clock
                return np.abs(a.times()[:, None]-b.times()).min(1, initial=math.inf) < max(a.hours, b.hours)/48
            return np.abs((a.times()-b.epoch+b.period/2) % b.period-b.period/2) < max(a.hours, b.hours)/48
        def apart(a, some):
            return a.depth**2*a.w[~some].sum()
        mine, its = shared(self, other), shared(other, self)
        if not mine.any() or not its.any() or max(apart(self, mine), apart(other, its)) > VERY_STRONG:
            return False
        first, last = self.times()[mine][[0, -1]]
        return abs(round((last-first)/other.period)-round((last-first)/self.period)) == 0

    def at(self, period, epoch, hours=None):
        return type(self)(self.light, period, epoch, hours or self.hours, self.hidden)

    def fitted(self):
        """The same dips with the best period and day: the first and the last one are moved by up to half a length. That is a fit and no other explanation."""
        if self.off:
            return self
        k, v, w, _ = self.light.table(self.hours, self.hidden)
        step, days = self.hours/24/STEPS, self.hours/24
        if fast.on:
            got = fast.fitted(k, v, w, self.light.zero, step, self.period, self.epoch, days, 2*STEPS+1, len(self.n) < 2)
            if got is None or got[0] <= self.score+1e-9:
                return self
            _, a, b, low, wide = got
            new = self.at(self.period+(b-a)/wide, self.epoch+a-low*(b-a)/wide)
            return new if new.score > self.score else self
        t = self.light.zero+k*step
        n = np.rint((t-self.epoch)/self.period)
        off = t-self.epoch-n*self.period
        near = np.abs(off) <= .5*days+step/2    # no other step can come into it
        if not near.any():
            return self
        n, off, v, w = n[near], off[near], v[near], w[near]
        low, wide = n.min(), max(np.ptp(n), 1)
        part, some = (n-low)/wide, np.linspace(-.5, .5, 2*STEPS+1)*days
        a, b = (x.ravel() for x in np.meshgrid(some, some)) if len(self.n) > 1 else (some, some)
        hit = (np.abs(off-a[:, None]-(b-a)[:, None]*part) <= step/2).astype(float)
        total = hit@w
        score = np.where(total > 0, np.maximum(hit@(v*w), 0)**2/np.where(total > 0, total, 1), 0)
        i = int(score.argmax())
        if score[i] <= self.score+1e-9:
            return self
        a, b = float(a[i]), float(b[i])
        new = self.at(self.period+(b-a)/wide, self.epoch+a-low*(b-a)/wide)
        return new if new.score > self.score else self


# ---------------------------------------------------------------- fast folding


def slips(p, row, rows):
    """The period of a row of folded(). A line that slips by d steps in each stretch of p steps comes back after p*p/(p-d) steps, and not after p+d: it needs a little more than one stretch to come round."""
    d = row/max(rows-1, 1)
    return p*p/(p-d)


def folded(x, p):
    """The light laid on top of itself for every period from p steps to about p+1, as many as the first and last orbit can tell apart: rows of periods (slips), columns of phases. The fast folding algorithm of Staelin (1969): sums of two
    orbits are made once and used for every period that needs them, then sums of four, and so on. N light times log N instead of N times N."""
    many = 1 << max(0, math.ceil(math.log2(math.ceil(len(x)/p))))
    a = np.zeros(many*p, x.dtype)
    a[:len(x)] = x
    a, size = a.reshape(many, 1, p), 1
    while size < many:
        top, late = a[0::2], a[1::2]
        out = np.empty((len(top), 2*size, p), x.dtype)
        if size <= 16:    # many short sums, each moved as a whole
            for d in range(2*size):
                j, m = d//2, ((d+1)//2) % p
                out[:, d, :p-m] = top[:, j, :p-m]+late[:, j, m:]
                if m:
                    out[:, d, p-m:] = top[:, j, p-m:]+late[:, j, :m]
        else:    # few long ones, all moves at once
            d = np.arange(2*size)
            where = ((d//2)*2*p+((d+1)//2) % p)[:, None]+np.arange(p)
            twice = np.concatenate([late, late], 2)
            for i in range(len(top)):
                out[i] = twice[i].ravel()[where]
            out += top[:, d//2]
        a, size = out, 2*size
    return a[0]


def folds(task):
    """The strongest dip for every period between these: [(sigma, period in steps, phase in steps)], the `most` best ones of each whole number of steps; and the strongest brightening, which no planet makes."""
    both, every, most = task    # strength and weight as one complex number: they go through the same sums
    rows, up = fast.folds(both, every, most)
    return [(z, slips(p, row, many), at) for z, p, row, at, many in rows], up


FITS = (2*STEPS+1)**2    # the places that Clock.fitted tries


def of_one_kind(c, x):
    """Is x another word about the dips of c, or about other dips? By where the strength of c comes from: more than half of it has to lie at times of x too. If c has nothing to show yet, x may be anything."""
    if c.much <= price(FITS):
        return True
    both = np.abs((c.times()-x.epoch+x.period/2) % x.period-x.period/2) < max(c.hours, x.hours)/48
    gain = c.w*(2*c.v*c.depth-c.depth**2)    # what each dip adds to the score
    return bool(gain[both].sum() > .5*gain.sum())


# ---------------------------------------------------------------- names


def one_period(p, q):
    """Are two periods the same? Equations A1 to A3 of Thompson et al. (2018), with their limit of 3.5 sigma: they are if they part by less than one in 2,150."""
    return math.sqrt(2)*float(erfcinv(min(1., abs(p-q)/min(p, q)))) > 3.5


def comes_again(c):
    """At least three dips. A place counts if the light there is better explained with a dip than without: if it is at least half as deep as the others."""
    return bool((c.v > c.depth/2).sum() > 2)


KIN = sorted(((a, b) for a in range(1, 6) for b in range(1, 6) if math.gcd(a, b) == 1), key=lambda x: x[0]*x[1])


def denied(c, y):
    """Does the light say that at the other times of c no dip like those of y is there? A list that means a planet of half a day does not mean the one deep dip that happens to fall on its times."""
    far = np.array([len(y.n) == 0 or np.abs(y.times()-t).min() > max(c.hours, y.hours)/48 for t in c.times()], bool)
    return float((c.w[far]*((c.v[far]-y.depth)**2-c.v[far]**2)).sum()) > VERY_STRONG


def beside(c, y):
    """Has a list (clock c) only every second, third, 29th dip of the signal y? It has if y passes through every dip that the light has at the listed times, two at least, and if the light at the other times of y speaks for a dip there. Any whole ratio will do, for the light decides and not how simple a number is.
    TOI-6559.01: a list has 733.38 days, 29 orbits of 25.289 days; it is the longest period that three dips leave. What is there, for the record, or None"""
    m, half, dips = round(c.period/y.period), max(c.hours, y.hours)/48, c.times()[c.v > c.depth/2]
    if m < 2 or y.off or len(dips) < 2 or np.abs((dips-y.epoch+y.period/2) % y.period-y.period/2).max() > half:
        return None
    new = np.abs((y.times()-c.epoch+c.period/2) % c.period-c.period/2) > half
    v, w = y.v[new], y.w[new]
    if float((w*(2*v*y.depth-y.depth**2)).sum()) <= VERY_STRONG:    # 2 ln L of a whole dip there against none
        return None
    mean = lambda v, w: dict(places=len(v), depth_ppm=round(1e6*float((v*w).sum()/w.sum()), 1), err_ppm=round(1e6/math.sqrt(w.sum()), 1))
    return dict(orbits=m, new=mean(v, w), at_the_listed_times=mean(y.v[~new], y.w[~new]))


def instead(c, y, hidden=()):
    """Does the light of the settled signal y exclude the period of the list (clock c) for the same dips? Its period is a simple part or multiple of that of y, both clocks from the same dip on. Two things have to be there, and what nobody watched says nothing:
    where only the list wants a dip, the light denies one as deep as the others, and what is left there is below 3 sigma, the limit of Thompson et al. (2018), appendix A.4.1.4, for a difference between dips. Where only y has dips, the light speaks for them.
    TIC 77476699.01: a third of the period, and in between 103 +- 154 parts per million where 1,052 +- 151 should be. TIC 147852475.01 (half of it) has 287 +- 48 there beside 952 +- 50: no planet with a wrong period, but two unlike eclipses. What is there, for the record, or None"""
    ratio = next(((a, b) for a, b in KIN if (a, b) != (1, 1) and abs(c.period*b/(y.period*a)-1) < min(.02/(a*b), max(.001, .5*c.period/c.light.span))), None)    # as in names()
    if not ratio or y.off:
        return None
    hide = hidden or y.hidden
    y_ = Clock(c.light, y.period, y.epoch, y.hours, hidden=hide) if hide and hide != y.hidden else y
    k = Clock(c.light, y.period*ratio[0]/ratio[1], y.epoch, y.hours, hidden=hide)
    away, far = (c.epoch-k.epoch+y.period/2) % y.period-y.period/2, abs(c.epoch-y.epoch)
    if abs(away) > (c.hours+y.hours)/48+y.hours/24*max(far/max(c.light.span, y.period)-1, 0):    # the day of the list lies on no passage: another planet in a simple ratio, and not this one with a wrong period (as settle.on_the_day)
        return None
    on = lambda a, b: np.abs((a.times()-b.epoch+b.period/2) % b.period-b.period/2) < y_.hours/48
    mine, its = on(y_, k), on(k, y_)
    mean = lambda v, w: dict(places=len(v), depth_ppm=round(1e6*float((v*w).sum()/w.sum()), 1), err_ppm=round(1e6/math.sqrt(w.sum()), 1)) if len(v) else dict(places=0, depth_ppm=None, err_ppm=None)
    speaks = lambda v, w: float((w*(2*v*y_.depth-y_.depth**2)).sum())    # 2 ln L of a whole dip there against none
    empty, new = mean(k.v[~its], k.w[~its]), mean(y_.v[~mine], y_.w[~mine])
    if ratio[1] > 1 and not (empty["places"] and speaks(k.v[~its], k.w[~its]) < -VERY_STRONG and abs(empty["depth_ppm"]) < 3*empty["err_ppm"]) or ratio[0] > 1 and not (new["places"] and speaks(y_.v[~mine], y_.w[~mine]) > VERY_STRONG):
        return None
    return dict(orbits=ratio[0] if ratio[1] == 1 else round(ratio[0]/ratio[1], 4), ratio=f"{ratio[0]}/{ratio[1]}", new=new, at_the_listed_times=mean(y_.v[mine], y_.w[mine]), empty=empty)


def names(light, got, listed):
    """Which signal does each entry of a list mean? ({name: place in got}, {name: how sure}). The one with the dips at its times, or one with its period or a simple part or multiple of it. It is a question of names alone, and changes no signal."""
    out, sure = {}, {}
    for n, rows in listed.items():
        best = None
        for p, t, h in rows:
            c = Clock(light, p, t, h).fitted()
            for i, x in enumerate(got):
                y = x["clock"]
                kin = next((a*b for a, b in KIN if abs(y.period*b/(p*a)-1) < min(.02/(a*b), max(.001, .5*p/light.span))), None) if len(y.n) > 1 else None    # as far as the period could drift by half an orbit, and less for ratios that are less simple, for there are many of them
                kin = kin or (beside(c, y) or {}).get("orbits")
                few = len(y.n) < 3 and denied(c, y)
                same = c.much > price(FITS) and of_one_kind(c, y) and (kin or len(y.n) < 3) and not few
                often = comes_again(y)    # what comes again is meant before what came once
                meant = any(o.like(c) for o in x["others"])    # one of the periods that are open
                worth = (4 if y.like(c) and often else 3 if (same or kin == 1 or meant) and often else 2 if y.like(c) and not few or same or meant else 1 if kin and often else 0, y.score)
                if worth[0] and (best is None or worth > best[0]):
                    best = worth, i
        if best:
            out[n], sure[n] = best[1], best[0][0]
    return out, sure


# ---------------------------------------------------------------- a record

def one_clock(a, b):
    """Are they one period within its error, for one who asks which planet it is? They are if most of the strength of each comes from dips that both have, and if both count the same orbits from the first of these to the last. EPIC 249236972.01: 17.8187 and 17.8165 days
    have the same five dips of K2, and part by 8 hours until TESS looks again years later. What is said then is the period with an error that reaches both. 40 days and 20 have the same two dips, and are two answers: they count other orbits."""
    def shared(a, b):
        near = np.abs(a.times()[:, None]-b.times()).min(1, initial=math.inf) < max(a.hours, b.hours)/48
        gain = a.w*(2*a.v*a.depth-a.depth**2)    # what each dip adds to the score
        return near, bool(near.sum() > 1 and gain[near].sum() > .5*gain.sum() > 0)
    (mine, most), (_, too) = shared(a, b), shared(b, a)
    if not (most and too):
        return False
    first, last = a.times()[mine][[0, -1]]
    return round((last-first)/a.period) == round((last-first)/b.period)


def passages(sectors, period, epoch, hours, off=()):
    """The times of a clock at which at least half of a dip was watched (measure.watched), in any light curve. The table of the clocks has holes where single points are missing: of the three dips of K2-350 at 42.4 days in K2 it knew one."""
    out = {}
    for s in sectors:
        n = np.arange(math.ceil((s.t[0]-epoch)/period-.5), math.floor((s.t[-1]-epoch)/period+.5)+1)
        for k, t in zip(n, epoch+n*period+(np.interp(n, *zip(*off)) if off else 0.)):
            if measure.watched(s, t, hours/24):
                out[int(k)] = float(t)
    return np.array([out[k] for k in sorted(out)])


def joined(x):
    """The same answer, where the periods that are one within its error count together. What it then says is `period` with the reach of all of them."""
    same = [i for i, o in enumerate(x["others"]) if one_clock(x["clock"], o)] if x["end"] in ("settled", "open") else []
    if not same:
        return x
    much = sum(x["chances"][i] for i in same)
    rest = lambda row: [q for i, q in enumerate(row) if i not in same]
    sure, error = min(x["sure"]+much, 1.), max(x["error"]-much, 0.)
    return dict(x, sure=sure, error=error, end="settled" if error < RARE else x["end"], others=rest(x["others"]), chances=rest(x["chances"]), same=[(x["others"][i], x["chances"][i]) for i in same])


def of_record(folder, pool, say=print, alone=False):
    """explanation.json of a record, from the light of the telescope that sees most: each listed signal with its ending, how likely that is, its clock, the other clocks and their chances, and what speaks against it; and the dips that no list has. decide.py decides, second.py is asked blind whether it settles
    the same periods, unless alone, and honest.py corrects the chances."""
    import decide    # here and not above, for they are made of the parts of this file
    import honest
    import second
    lights, _, _ = measure.survey(folder/"data")
    need(lights, "no light curve of a known kind in data/. tools/fetch brings them")
    density = verdict.number(verdict.read(folder/"star.json"), "star_density")
    guess, density = not density, density or 1.41    # without it that of the sun: it only says which lengths of a dip suit which period
    listed = {}
    for s in (verdict.read(folder/"signals.json") or {}).get("signals", []):
        mended = s.get("from_the_light") or {}    # a period that this program itself has corrected is no word of a list: where the list has a part or a multiple of it, that one is asked again, so that the record goes on saying what speaks against it
        if mended.get("orbits") and mended["was"]["period"] and mended["was"]["epoch"]:
            s = dict(s, **mended["was"], **({"duration_hours": None} if "duration_hours" in (mended.get("what") or ()) and "duration_hours" not in mended["was"] else {}))
        if s.get("period") and s.get("epoch"):
            h = s.get("duration_hours") or seek.length(s["period"], density)
            rows = [(s["period"], s["epoch"], h)]
            for x in s.get("listings") or []:
                p, t, d = ((x.get(k) or {}).get("value") for k in ("period", "epoch", "duration"))
                if p and t:
                    rows.append((p, t, d or h))
            listed[str(s["number"]).zfill(2)] = [x for i, x in enumerate(rows) if x not in rows[:i] and x[2]/24 < .3*x[0]]
    listed = {n: x for n, x in listed.items() if x}
    sectors = measure.curves(lights, lambda text: None)
    measure.unflattened(sectors, max((h for rows in listed.values() for _, _, h in rows), default=0.))    # the maker of some light curves has smoothed them, and long dips with them
    # One telescope, the one that sees most: with such light decide.py passed its exam, and from it honest.py learned. TESS looks at a star of K2 years later and mostly does not see its planets. EPIC 220616148.01: its noise pulled the clock aside, and one planet became two signals.
    # EPIC 211432922: its light there is near zero, and a dip was 2,000,000 ppm deep. tools/measure asks the other telescopes afterwards, with the planet known
    every, (sectors, telescope) = sectors, seek.sees_most(sectors)
    need(sectors, "no light curve with more than 200 points")
    light = Light(sectors, density, pool)
    # decide.py searches from half a day on. TOI-1082.02 (.478 d) came back as a settled planet of twice that, TOI-2519.02 (.229 d) as a wave of the star: nobody had asked for the period of the list. So nothing is said about such a signal, and
    # tools/measure takes it as the list has it, as before there was an explanation
    low = seek.PLAN["periods_days"][0]
    fast_ones = {n: rows for n, rows in listed.items() if min(p for p, _, _ in rows) < low}
    clocks = {}
    out = {n: dict(end="not asked", why=f"its period of {rows[0][0]:.4g} days is shorter than the {low:g} days with which the search begins", chance=None, chance_of_error=None, period=rows[0][0], epoch=rows[0][1], hours=rows[0][2], sigma=None, depth_ppm=None,
                   dips=None, first=None, last=None, listed=[list(y) for y in rows], path=[], swing_hours=[], others=[], came_once=[], against=[]) for n, rows in fast_ones.items()}
    for n, x in decide.star(light, {n: x for n, x in listed.items() if n not in fast_ones}, say).items():
        x = joined(x)
        c = clocks[n] = x["clock"]
        seen = passages(sectors, x["period"], x["epoch"], x["hours"], c.off) if x["period"] < 2*light.span else np.array([x["epoch"]])    # a dip that came once has a number longer than that for its period
        out[n] = dict(end=x["end"], chance=float(x["sure"]), chance_of_error=float(x["error"]), period=x["period"], epoch=x["epoch"], hours=x["hours"], sigma=float(x["sigma"]), depth_ppm=float(x["depth_ppm"]), dips=len(seen), first=float(seen[0]) if len(seen) else None, last=float(seen[-1]) if len(seen) else None,
                      listed=[list(y) for y in listed.get(n, [])], path=x["path"], swing_hours=[[int(k), round(24*float(d), 2)] for k, d in c.off], others=[dict(period=o.period, epoch=o.epoch, chance=float(p)) for o, p in zip(x["others"], x["chances"], strict=True)], same_clock=[dict(period=o.period, epoch=o.epoch, chance=float(p)) for o, p in x.get("same", ())], came_once=[[day, float(p)] for day, p in x.get("once", ())],
                      against=[dict(sector=a, depth_ppm=round(1e6*d, 1), err_ppm=round(1e6*e, 1)) for a, d, e in x["against"]])
    for n in [n for n, x in out.items() if x["end"] == "settled" and n in listed]:
        if any(o["end"] == f"second dips of {n}" for o in out.values()):
            continue
        c = clocks[n]
        siblings = tuple((o["period"], o["epoch"], 1.5*o["hours"], *((clocks[m].off,) if clocks[m].off else ())) for m, o in out.items() if m != n and o["end"] == "settled")
        if more := beside(Clock(light, *listed[n][0]).fitted(), c) or instead(Clock(light, *listed[n][0]), c, siblings):
            out[n]["beside_the_list"] = dict(listed_period=listed[n][0][0], listed_epoch=listed[n][0][1], **more)
    stated = any(x["end"] in ("settled", "open") for x in out.values())    # nobody else is corrected, so nobody else needs a second opinion
    # The blind search has its own Light. Keep the first program's learned
    # parameters and dip results for matching its clocks afterwards, but
    # release the reproducible covariance, boxes and concatenated tables.
    if stated and not alone:
        for key in list(light.kept):
            if key[0] in ("star", "boxes", "joined", "batch", "loose"):
                del light.kept[key]
    other = second.settled(sectors, density, pool) if stated and not alone else None
    its = [Clock(light, x["period"], x["epoch"], x["hours"]) for x in other or ()]
    out = honest.corrected(out, sectors, None if other is None else [x["period"] for x in other], {n for n, c in clocks.items() if out[n]["end"] in ("settled", "open") and any(one_clock(c, d) for d in its)})
    share = lambda p: float(f"{p:.3g}")    # three digits, also of a chance of 1e-12
    for x in out.values():
        if x["sigma"] is not None:
            x.update(sigma=round(x["sigma"], 2), depth_ppm=round(x["depth_ppm"], 1))
        for row in [x, x.get("honest") or {}, *x["others"], *x.get("same_clock", ())]:
            row.update({k: share(row[k]) for k in ("chance", "chance_of_error", "by_the_equation", "unweighed", "strength_without_strongest", "sibling") if row.get(k) is not None})
        x["came_once"] = [[day, share(p)] for day, p in x["came_once"]]
    return dict(what_this_is="Which signals explain the light of the star (DESIGN_CORE.md), and how likely. settled: of all explanations that were weighed, those with another period have together less than 1 chance in 148. chance_of_error has the chance beside it that something else happened, learned from planted planets (honest); for an open period too. same_clock: periods that are the same within the error, and count together with this one. open: it is less sure than that; others has the other periods for the same dips with their chances, came_once how likely each dip came only once. one dip: it passed once. not explained: a sector speaks against it, or more than two signals have one period. a wave: the star itself. not asked: the search does not reach that period.",
                source="Kass & Raftery (1995), section 3.2: evidence above 10 in 2 ln B is very strong, and that is 148 to 1", star_density_guessed=guess, lengths_hours=light.hours, span_days=light.span,
                light_curves=[dict(name=s.name, cadence_s=round(s.cad*86400), days=round(float(s.t[-1]-s.t[0]), 2)) for s in sectors], telescope=telescope, not_asked=[s.name for s in every if s.telescope != telescope], second_program=other, signals=out)


def parallel(crew, f, tasks):
    """Map in input order. Fold and peak kernels release the GIL and use
    private scratch, so threads can share their read-only input buffers."""
    if f is seek.noise_of:
        # Noise writes attributes. Give each task its own sector header.
        tasks = [(copy.copy(s), o) for s, o in tasks]
    elif f is folds and fast.on and tasks and all(t[0] is tasks[0][0] for t in tasks):
        both = fast.FoldInput(tasks[0][0])
        tasks = [(both, periods, most) for _, periods, most in tasks]
    elif f is fast.peaks and tasks and all(t[0] is tasks[0][0] for t in tasks):
        k = fast.numbers(tasks[0][0])
        tasks = [(k, vw, w, periods, step) for _, vw, w, periods, step in tasks]
    return list(crew.map(f, tasks))


def main():
    ap = argparse.ArgumentParser(prog="tools/explain", description=__doc__.split("\n\n")[0])
    ap.add_argument("record", nargs="?", type=Path)
    ap.add_argument("--check-fast", action="store_true", help="check both period libraries and exit without reading a record")
    ap.add_argument("--alone", action="store_true", help="do not ask the second program. That saves about half of the time, and the periods stay less sure")
    ap.add_argument("--workers", type=int, default=None, help="worker threads (or AUTOLAB_WORKERS)")
    a = ap.parse_args()
    if a.check_fast:
        import decide
        return 0 if fast.on and decide.C is not None else 2
    if a.record is None:
        ap.error("a record is required")
    try:
        import own
        with ThreadPoolExecutor(own.workers(measure.PROCESSES, a.workers)) as crew:
            got = of_record(a.record, lambda f, tasks: parallel(crew, f, tasks), alone=a.alone)
    except ValueError as exc:
        print("HOLD", exc)
        return 2
    (a.record/"explanation.json").write_text(json.dumps(got, indent=1)+"\n")
    for n, x in got["signals"].items():
        print(f"{n}: not asked, {x['why']}" if x["end"] == "not asked" else f"{n}: {x['end']}, {f"{x['period']:.6f} d, {x['dips']} dips" if x['end'] != 'one dip' else 'period not known'}, {x['sigma']:.1f} sigma, chance {x['chance']:.3g}"+(f" (wrong {x['chance_of_error']:.2g}, by the equation alone {h['by_the_equation']:.2g}{'' if h['second_opinion'] is None else ', a second program agrees' if h['second_opinion'] else ', a second program does not agree'})" if (h := x.get("honest")) else "")+(f"; or {', '.join(f"{o['period']:.4f} d ({o['chance']:.2g})" for o in x['others'][:6])}" if x["others"] else ""))
    return 0


if __name__ == "__main__":
    import explain    # this file by its own name, for decide.py builds on it, and two copies would have two kinds of clocks
    raise SystemExit(explain.main())
