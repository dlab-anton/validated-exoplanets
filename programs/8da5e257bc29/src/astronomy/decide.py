"""Which signals explain the light of a star? One number for every complete explanation, its probability, and no list of rules.

An explanation is a set of planets and of dips that came once, and the star itself in each light curve. Its weight is

    W = product over the planets of [ integral over day, period, length and depth of (how often there is such a planet) ] x product over the lone dips of [ the same with how often there is such a dip ] x likelihood of the light,

relative to a star without any signal. The likelihood is exact: joint.py solves all dips and the star in one equation. So a deep dip lends nothing to a period that it does not belong to, for coming once would explain it better; an empty place speaks
against a period by as much as a dip there would have been seen; and nobody counts how many periods were tried, for each has its share of the prior. The probability of an explanation is its W over the sum of all W.

What goes in is published or measured: planets by period and radius (Hsu et al. 2019, table 2), the chance and the length of a transit (Winn 2010; eccentricities of Kipping 2013), lone dips and brightenings (counted in our own light), how a star
changes from one light curve to the next (counted in 165 stars)."""
import copy
import ctypes
import functools
import heapq
import itertools
import math
import os
import pickle
from pathlib import Path
import sys
import types

import numpy as np
from scipy.optimize import minimize, minimize_scalar, nnls
from scipy.special import ndtr
from scipy.stats import beta

sys.path[:0] = [str(Path(__file__).resolve().parent), str(Path(__file__).resolve().parent.parent/"autolab")]
import decide_plain
import explain
import fast
import joint
import seek
import waved

HERE = Path(__file__).resolve().parent
TOKENS = itertools.count()
BLOCK = 131072    # independent places or pairs per batch, about 1 MiB per double array
SURE = math.exp(-explain.VERY_STRONG/2)    # 1 in 148: 2 ln B of 10, "very strong" in Kass and Raftery (1995), section 3.2


# The one accuracy of the search. What is left out may hold this share of the whole weight at most, so every cut in ln W is CUT less what the thing can still gain. A hundredth of that gave the same answers, periods within their own error, on the 10 quick ones of 24 stars; the others are not asked yet (.local/experiments/decide_work/same.py)
EPS = float(os.environ.get("DECIDE_EPS", 1e-3))
CUT = math.log(EPS)
OFF = (1-1/8)**-2-1    # a place of the search lies an eighth of the length beside the true one at most, there the overlap is an eighth smaller, and the value by this part


# ---------------------------------------------------------------- C

whole, real, at_ = ctypes.c_int64, ctypes.c_double, ctypes.c_void_p


class Table(ctypes.Structure):
    _fields_ = [("lengths", whole), ("curves", whole), *((k, at_) for k in ("start", "step", "days", "many", "at", "b", "G", "id", "lone", "top", "full", "points", "exposure", "still", "curve", "bare", "free"))]


class PlaceOf(ctypes.Structure):
    _fields_ = [("dips", at_), ("n", whole), *((k, at_) for k in ("t", "band", "tail", "free", "inner", "solved")), *((k, real) for k in ("w", "cad", "day", "hours", "shortest", "longest", "way", "middle", "spread")), ("K", whole), *((k, at_) for k in ("s0", "s1", "s2", "A"))]


def right(lib):
    """Does it calculate? The integral over the share of a depth against the sum over 20,000 shares, once with a dip in the light and once with a brightening, to two places as in tests/test_decide.py."""
    share = (np.arange(20000)+.5)/20000
    for D, b, G in ((1e-3, 3e4, 2e7), (1e-3, -2e4, 1e8)):
        x = share*D*b-.5*(share*D)**2*G
        if not abs(lib.shallow(D, b, G)-x.max()-math.log(np.mean(3*share**2*np.exp(x-x.max())))) < .01:
            return False
    return True


def built():
    """Optional portable C implementation of the likelihoods in decide_plain."""
    calls = dict(clocks=(None, [at_, whole, at_, at_, at_, at_, at_, at_]), shallow=(real, [real, real, real]), needle=(None, [at_, real, real, whole, whole, whole, at_, at_, real, real, whole, whole, real, at_]), quiet_of=(real, [at_, whole, whole, at_]), waves=(None, [whole, at_, whole, at_, at_, at_, at_, whole, at_, real, real, real, at_]), swing=(real, [at_, real, real, whole, real, real, whole, whole, whole, at_]), set_of=(real, [at_, whole, at_, at_, at_, at_, at_, at_, at_, at_, at_, whole, at_]), touched=(None, [at_, real, real, real, at_, whole, whole, real, at_]), sums=(None, [whole, at_, whole, at_, at_, at_, at_]), between=(None, [whole, at_, at_, real, at_, whole, whole, at_]), simplex=(whole, [at_, at_, real, real, whole, at_, at_]), against=(None, [whole, at_, whole, at_, at_, at_, whole, at_, real, real, real, at_]), against_one=(None, [whole, at_, whole, whole, at_, at_, at_, whole, at_, at_, real, real, real, at_]))
    return fast.built(source=HERE/"decide.c", calls=calls, right=right, failure=fast.slow)


C = built()
waved.C = C
GONE = decide_plain.GONE if C is None else real.in_dll(C, "GONE").value    # ln of how often a light curve shows only a share of the depth of a planet
WHOLE = math.log1p(-math.exp(GONE))


SHAPE, PART = np.array(decide_plain.SHAPE), np.array(decide_plain.PART)    # as in decide.c


def shallow(D, b, G):
    return (decide_plain if C is None else C).shallow(D, b, G)


def blur(error, less):
    """By which part the depth of a visible dip may be off. less: the part of its weight that is not in the light."""
    return np.sqrt(SHAPE[error]**2+(PART[error]*np.maximum(less, 0))**2)


# ---------------------------------------------------------------- how often there is what

LOGP = np.linspace(math.log(.3), math.log(40000), 119)
LOGD = np.linspace(math.log(1e-5), math.log(.5), 109)
EARTH_IN_SUN = 6378.137/695700
UPPER = -math.log(1-.8413)    # an upper limit of Hsu et al. is the 84.13th percentile. With their even prior and no planet found the rate falls off like exp(-x), so its mean is the limit/1.84


# Eclipsing pairs of stars, detached and semi-detached, in the list of Kirk et al. (2016): 1,784 of .5 to 1,000 days among 197,096 stars of Kepler. How many pairs a star has for each unit of ln P, the count divided by the chance of an eclipse on a round orbit
# (decide_work/pairs_of_stars.py). From 10 days on that is even, and beyond the list it goes on so
PAIRS = np.log([.71, 1.41, 3.16, 7.07, 14.1, 31.6, 70.7, 141, 316, 707]), [.0049, .0087, .0198, .0308, .0425, .0508, .0485, .0543, .0638, .0587]


@functools.lru_cache(8)
def planets(density):
    """ln of the number of transiting planets per star, per ln period and per ln depth: rows LOGP, columns LOGD. The cells of Hsu et al. (2019), even inside in ln period and ln radius, times the chance of a transit. Beyond 500 days the last cells go
    on with the same rate per ln period; up to ten years Fulton et al. (2021), equation 5, differ from that by less than a factor of 1.5. Deeper than any planet: pairs of stars (PAIRS), taken as
    even in ln depth from .02 to .5, which is our own, for their list has no depths."""
    cells, rng, out = np.loadtxt(HERE/"hsu2019.csv", delimiter=",", skiprows=1), np.random.default_rng(1), np.zeros((len(LOGP), len(LOGD)))
    rate, radius = np.where(cells[:, 5] > 0, cells[:, 4]/UPPER, cells[:, 4]), (density/1.41)**-.5 if density > 1.41 else (density/1.41)**(-1/3)    # of the star, in suns: mass goes with radius on the main sequence, and an old star has kept its mass
    n, step = 4000, LOGD[1]-LOGD[0]
    draw = [rng.beta(*x, n) for x in ECCENTRIC]
    w = rng.uniform(0, 2*math.pi, n)
    for i, lp in enumerate(LOGP):
        P = math.exp(lp)
        far, e = 4.2083*(P**2*density/1.41)**(1/3), draw[P > 382.3]
        chance = float(np.minimum((1+e*np.sin(w))/(1-e*e)*(far*(1-e) > 1)/far, 1).mean())
        here = np.clip(P, .5, 499.9)
        for a, b, low, high, _, _, r in np.column_stack([cells, rate])[(cells[:, 0] <= here) & (here < cells[:, 1])]:
            d = 2*np.log(np.array([low, high])*EARTH_IN_SUN/radius)
            part = np.clip((np.minimum(LOGD+step/2, d[1])-np.maximum(LOGD-step/2, d[0]))/step, 0, 1)
            out[i] += r/math.log(b/a)*chance*part/(d[1]-d[0])
    smooth = np.exp(-.5*(np.arange(-8, 9)*step/.08)**2)    # the radius of a star from its density is off by .04 in the logarithm (198 of our stars, decide_work/radius.py), so a depth by twice that
    out = np.array([np.convolve(row, smooth/smooth.sum(), mode="same") for row in out])
    far = 4.2083*np.exp(2*LOGP/3)*(density/1.41)**(1/3)
    out += (np.interp(LOGP, *PAIRS)*np.minimum(1, 1/far))[:, None]*(LOGD > math.log(.02))/math.log(.5/.02)
    return np.log(np.maximum(out, 1e-12))


def often(density, P):
    """The row of planets() for this period."""
    x = np.clip((math.log(P)-LOGP[0])/(LOGP[1]-LOGP[0]), 0, len(LOGP)-1.001)
    i = int(x)
    return planets(density)[i]*(1-x+i)+planets(density)[i+1]*(x-i)


ECCENTRIC = (.697, 3.27), (1.12, 3.09)    # Beta laws of Kipping (2013), table 2: periods below 382.3 days, and above


@functools.lru_cache(256)
def orbits(slow, most):
    """(speed at the transit against that of a round orbit, one over it, weight by the chance to transit) of orbits drawn evenly from the law of the eccentricities, none of them beyond `most`, and in all directions."""
    law = beta(*ECCENTRIC[bool(slow)])
    e, w = np.meshgrid(law.ppf((np.arange(100)+.5)/100*law.cdf(most)), (np.arange(72)+.5)/72*2*math.pi)
    much = (1+e*np.sin(w))/(1-e*e)
    return (np.sqrt(1-e*e)/(1+e*np.sin(w))).ravel(), (much/much.sum()).ravel()


def lengths_of(density, P, hours):
    """ln of the share of transiting planets of this period whose transit lasts as long as each of these lengths, one bin of the grid each: a central one on a round orbit (seek.length), longer or shorter with the speed at that place of the orbit
    (Winn 2010, equations 14 to 16), shorter beside the middle of the star, for each place there is as likely. An orbit that touches the star does not exist, and no transit lasts longer than half of the orbit."""
    far = max(4.2083*(P**2*density/1.41)**(1/3), 1.0001)
    long, much = orbits(P > 382.3, round(1-1/far, 2))
    long = long*seek.length(P, density)
    share = [float((much*np.sqrt(np.maximum(1-(h/long)**2, 0))).sum()) if h < 12*P else 0. for h in bins(hours)]
    return np.log(np.maximum(-np.diff(share), 1e-300))


# What comes once: 784 dips and 556 brightenings from 300 ppm on in 69,431 days of 197 stars with their planets taken out (tools of 26 December 2026, share/rate2_sum.json). A day and per ln depth r0 (1+(D/D0)^2)^(-q/2), fitted to the counts in five bins
# by their Poisson likelihood; one star with 143 brightenings is left out of the law. Most of the shallow ones are unrest of the star or the telescope, and stars differ much
# The four stars of Kepler are another matter: none of 1,000 ppm in 3,964 days where TESS would have shown 69, and 15 of 300 ppm in 2,412. Their law falls off with the power 2.2, by which 1.7 of 1,000 ppm are to be expected. K2 is like TESS (8 stars)
LONE = {("TESS", 1): (2.130e-2, 8.41e-4, 1.289), ("TESS", -1): (9.26e-3, 1.931e-3, 1.502), ("Kepler", 1): (1.08e-2, 3e-4, 2.2), ("Kepler", -1): (4.2e-3, 3e-4, 2.2)}
LONG = {1: (1.72, 1.00), -1: (1.06, 1.00)}    # ln hours: mean and spread
EACH = {"TESS": (775/64820, 550/64400), "Kepler": (21/4612, 8/4612)}    # dips and brightenings a day, all stars together
# The rate of one star. Dips: mean m = .0093+.9615 (u+.67)/(W+63) for a star with u brightenings in W days, and around it a gamma law with the shape 1.42 (ln L of the 197 counts better by 9.5 than without the brightenings). Brightenings: gamma, shape .67, 63 days
OWN = .0093, .9615, 1.42, .67, 63.


def alone_rate(D, way, tel):
    r, d, q = LONE[tel, way]
    return math.log(r)-.5*q*np.log1p((D/d)**2)


@functools.lru_cache(8)
def over_depths(way, tel):
    """ln of the integral over ln depth of the law times (likelihood ratio-1), for a dip that is z = 0 ... 10 times its error deep, at its best depth D. What is too shallow to be told from nothing counts for nothing."""
    z, D, x = np.arange(0, 10.01, .1), np.arange(math.log(1e-7), 1, .25), np.arange(-8, 3, .02)
    law = np.exp(alone_rate(np.exp(D[:, None]+x), way, tel))*.02
    return z, D, np.log(np.maximum(law@np.expm1(np.minimum(z*z*(np.exp(x)-.5*np.exp(2*x))[:, None], 700)), 1e-30))


def alone_depth(D, z2, way, tel):
    """The same for any depths and strengths. Beyond ten times the error the depth has a normal law, and that is one term."""
    z, lnD, much = over_depths(way, tel)
    D, z2 = np.broadcast_arrays(D, z2)
    out, far = np.empty(D.shape), z2 > z[-1]**2
    out[far] = .5*z2[far]+alone_rate(D[far], way, tel)+.5*np.log(2*math.pi/np.maximum(z2[far], 1))
    D, z2 = D[~far], z2[~far]
    near, lnD_, z2, much = np.empty(len(D)), np.ascontiguousarray(np.log(D), float), np.ascontiguousarray(z2, float), np.ascontiguousarray(much, float)
    if C is None:
        near = decide_plain.between(lnD_, z2, lnD[0], much)
    else:
        C.between(len(D), lnD_.ctypes, z2.ctypes, lnD[0], much.ctypes, len(lnD), len(z), near.ctypes)    # a line between the four points around it
    out[~far] = near
    return out


# They crowd at the ends of the light: how often, a day, against the days to the nearest gap of more than 0.2 days or end (182 stars, share/same_time.json), as a part of the mean. The star's own rate multiplies it, and another cause that can be told from the
# time alone (many stars at once, for one) would be one more factor here
GAPS = np.array([.1, .25, .5, 1, 2, 4])
NEAR = {1: np.log(np.array([.02213, .03427, .02368, .01313, .00784, .00429, .00488])/.01180), -1: np.log(np.array([.04746, .0253, .00892, .00366, .00299, .00174, .00163])/.00709)}


def alone_time(gap, way=1):
    """ln of how many times more often what comes once comes at such a distance (days) from the nearest gap."""
    return NEAR[way][np.searchsorted(GAPS, gap, side="right")]


def bins(hours):
    """Where the bins of the grid of lengths end: half way between two of them."""
    middle = np.sqrt(hours[1:]*hours[:-1])
    return np.r_[hours[0]**2/middle[0], middle, hours[-1]**2/middle[-1]]


def alone_length(hours, way=1):
    """ln share of the lone events with each of these lengths, one bin of the grid each."""
    x = (np.log(hours)-LONG[way][0])/LONG[way][1]
    return -.5*x*x-math.log(LONG[way][1]*math.sqrt(2*math.pi))+np.log(np.diff(np.log(bins(hours))))


def own_rate(dips, ups, days, tel):
    """ln of how many times more often than in the mean of all light dips and brightenings come once in this star, after so many were seen. The one that is asked about does not count for itself. dips None: nobody knows yet which of them come once."""
    m = OWN[0]+OWN[1]*(ups+OWN[3])/(days+OWN[4]) if tel == "TESS" else EACH[tel][0]
    k = EACH[tel][1]*OWN[4]/OWN[3]    # the law of the brightenings with the mean of this telescope
    return {1: math.log(m/EACH[tel][0] if dips is None else (OWN[2]+max(dips-1, 0))/(OWN[2]/m+days)/EACH[tel][0]), -1: math.log((OWN[3]+max(ups-1, 0))/(OWN[4]/k+days)/EACH[tel][1])}


SPREAD = .42, .62    # by how much ln amplitude and ln time scale of one star part from one light curve to the next (165 stars, the error of each taken out)


# ---------------------------------------------------------------- the light

# How restless real light is beside the model of its star (Sky.stillness): the mean of ln k by the length of a dip in hours. 81 real stars without their known candidates (exam_run/flicker_rms.py, decide_work/restless_law.py): no star is quieter than its model
# beyond the error, and an exponential law fits them better at every length than a normal one. In light drawn from the model ln k is 0 to .005
RESTLESS = [1., 1.5, 2.5, 4., 6., 9., 13.], [.040, .047, .057, .045, .035, .027, .025]


class Event:
    """A dip (or a brightening) that can be seen by itself."""
    def __init__(self, curve, day, hours, edge, depth, weight, gain):
        self.curve, self.day, self.hours, self.edge, self.depth, self.weight, self.gain, self.taken = curve, day, hours, edge, depth, weight, gain, False    # gain: ln of how much better it is explained by coming once than by nothing


class Sky:
    """The light of a star with the star itself learned, everything that can be seen by itself known, and the table of what a dip is worth at every place and with every length."""

    def __init__(self, light, say):
        self.light, self.say, self.sectors, self.density = light, say, light.sectors, light.density
        self.y = [1-s.y/np.median(s.y) for s in self.sectors]
        # Lengths 12 per cent or one hour apart, places a sixteenth of the length or 20 minutes apart, each edge 8 per cent of the length or one hour. Beside a star that changes within hours only the edges say that it is a dip. In simulated transits
        # of 3 to 30 hours this keeps 88 to 99 per cent of the strength (median) with stars of 0.2 to 3 days, and with steps in proportion alone 73 to 99
        long = [light.hours[0]]
        while long[-1] < light.hours[-1]*1.12:
            long.append(min(1.12*long[-1], long[-1]+1))
        self.hours = np.array(long)
        self.edges = np.minimum(.08, 1/self.hours)
        self.alone_length, self.rate = {w: alone_length(self.hours, w) for w in (1, -1)}, [{1: 0., -1: 0.} for _ in self.y]
        self.tel = ["Kepler" if s.telescope == "Kepler" else "TESS" for s in self.sectors]
        self.waves, self.stars, self.boost = [], [None]*len(self.y), np.zeros(len(LOGP))
        self.watched = sum(len(s.t)*s.cad for s in self.sectors)
        ends = [np.r_[s.t[0], s.t[np.flatnonzero(np.diff(s.t) > .2)], s.t[np.flatnonzero(np.diff(s.t) > .2)+1], s.t[-1]] for s in self.sectors]
        self.gap = lambda i, t: np.abs(np.asarray(t)[..., None]-ends[i]).min(-1)
        # the factors for the ends of the light, so that they are 1 in the mean over the light of this star: its own rate is counted over all of it
        self.even = {w: math.log(sum(float(np.exp(alone_time(self.gap(i, s.t), w)).sum()) for i, s in enumerate(self.sectors))/sum(len(s.t) for s in self.sectors)) for w in (1, -1)}
        self.begin()

    def begin(self):
        """All that can be seen by itself in the bare light."""
        self.model, self.known, self.sets, self.hills, self.events = [np.zeros(len(y)) for y in self.y], [], {}, [], []
        self.before, self.learnt, self.planets_known, self.rate = {}, {}, False, [{1: 0., -1: 0.} for _ in self.y]
        self.learn(self.y, first=True)
        self.search()

    def with_waves(self, waves, clocks):
        """The same light with these waves in the star, and with these clocks as its known planets."""
        out = copy.copy(self)
        out.waves, out.stars, out.events, out.hills = waves, [waved.star(S.t, S.p, waves) for S in self.stars], copy.deepcopy(self.events), list(self.hills)
        out.before, out.learnt = {}, {}
        out.adopt([copy.copy(c) for c in clocks])
        return out

    def bend(self, p):
        """-2 ln of how likely a star part from its own middle by so much from one light curve to the next."""
        return sum(((p[k]-self.middle[k])/SPREAD[k])**2 for k in (0, 1))

    def system(self, periods):
        """ln of how often these planets come together. The two eclipses of a pair of stars are one."""
        P = []
        for p in sorted(periods):
            if not P or not explain.one_period(P[-1], p):
                P.append(round(float(p), 4))
        return together(self.density, tuple(P))

    def better_waves(self):
        """(waves, clocks): with which waves in the star, and with which of the known planets then, is the weight larger? In closed form, with the light that the best explanation leaves: a wave more, a wave less, and for each the planets that it makes needless.
        A wave is looked for where it is the strongest: in what is left, and in the same with one of the planets put back, for it can hide under a clock."""
        much = max(np.ptp(s.t) for s in self.sectors)
        left, waves, gone = self.rest(), list(self.waves), []
        shed = [[q.light(i) for i in range(len(left))] for q in self.known]
        paid = [q.clock.value-q.clock.lnW for q in self.known]
        def there(gone):
            return [a+sum((shed[k][i] for k in gone), np.zeros(len(a))) for i, a in enumerate(left)]
        trials = waved.Trials(self.stars)
        def weight(waves, gone):
            stars = trials(waves)
            return -.5*sum(S.misfit(y) for S, y in zip(stars, there(gone)))+sum(float(wave_prior(f, much)) for f, _ in waves)+sum(paid[k] for k in gone)+self.system([q.P for k, q in enumerate(self.known) if k not in gone])
        now = weight(waves, gone)
        while True:
            best = now, waves, gone
            for f in waves:    # one less
                less = [x for x in waves if x is not f]
                w = weight(less, gone)
                if w > best[0]:
                    best = w, less, gone
            for _, f, size, first in self.strongest_waves(waves, there(gone), [None if k in gone else x for k, x in enumerate(shed)], much, trials):
                out = gone+[first]*(first is not None)
                f = minimize_scalar(lambda x: -weight(waves+[(x, size)], out), bounds=(f-1/(8*much), f+1/(8*much)), method="bounded", options=dict(xatol=1/(400*much))).x    # to a hundredth of a turn from one end of a light curve to the other
                more = waves+[(float(f), size)]
                w = weight(more, out)
                for k in [k for k in range(len(self.known)) if k not in out]:    # and which others are needless then?
                    v = weight(more, out+[k])
                    if v > w:
                        w, out = v, out+[k]
                if w > best[0]:
                    best = w, more, out
                    break
            if best[0] <= now:
                return waves, [q.clock for k, q in enumerate(self.known) if k not in gone]
            now, waves, gone = best

    def strongest_waves(self, waves, left, shed, much, trials):
        """[(by how much ln W grows, frequency, size, which planet has to go for it or None)]: of what is left, and of the light with each planet put back, the wave that promises most, if it promises anything. On a grid of the frequency, with the spectrum of the star for the noise: cosine and sine are independent then."""
        step = min(1/(4*2/WAVES[0][0]), min(s.cad for s in self.sectors))    # days, fine enough for the fastest wave and its half
        N = int(8*much/step)
        f = np.arange(N//2+1)/(N*step)
        use = np.flatnonzero((f >= 1/WAVES[0][-1]) & (f <= 1/WAVES[0][0]))
        gain = [np.zeros((len(WAVE_SIZES), len(use))) for _ in range(len(shed)+1)]
        lost = np.zeros(len(shed)+1)
        for i, S in enumerate(trials(waves)):
            at = np.rint((S.t-S.t[0])/step).astype(int)
            a, tau, _ = np.exp(S.p)
            each = [S.solve(left[i])]+[S.solve(x[i]) if x is not None and x[i].any() else None for x in shed]
            power = [None if z is None else np.fft.rfft(np.bincount(at, z, N)) for z in each]
            A = []
            for n in (1, 2):
                w = 2*math.pi*n*f[use]
                l = math.sqrt(3)/tau
                A.append(len(S.t)/2/(1/S.w+4*a*a*l**3/(l*l+w*w)**2/self.sectors[i].cad))    # what a cosine weighs beside white noise and the slow changes of the star
            for k in range(len(gain)):
                if k and shed[k-1] is None:
                    continue
                both = power[0] if not k or power[k] is None else power[0]+power[k]
                if k and power[k] is not None:
                    lost[k] += .5*float(shed[k-1][i]@each[k])+float(left[i]@each[k])
                for n in (1, 2):
                    p = np.abs(both[use*n])**2
                    for m, size in enumerate(WAVE_SIZES):
                        x = size**2*A[n-1]
                        gain[k][m] += .5*size**2*p/(1+x)-np.log1p(x)
        out = []
        for k in range(len(gain)):
            if k and shed[k-1] is None:
                continue
            w = gain[k]+wave_prior(f[use], much)-lost[k]+(self.known[k-1].clock.value-self.known[k-1].clock.lnW if k else 0)
            m, q = np.unravel_index(np.argmax(w), w.shape)
            if w[m, q] > 0:
                out.append((float(w[m, q]), float(f[use[q]]), float(WAVE_SIZES[m]), k-1 if k else None))
        return sorted(out, key=lambda x: -x[0])

    def search(self):
        """All events that can be seen, until no more come, and the table."""
        seen = set()
        while self.look():
            self.rates(self.planets_known)
            self.settle()
            now = frozenset((e.curve, round(e.day, 1), e.depth > 0) for e in self.events)
            if now in seen:    # what was found went again
                break
            seen.add(now)
        self.say(f"  {sum(not e.taken for e in self.events)} events come once, {sum(e.taken for e in self.events)} belong to planets")
        self.rates(self.planets_known)
        self.fill()

    def adopt(self, some, search=True):
        """These clocks are planets now: each with its exact times, length and shape, all together in one equation. The star is learned again without them, and what can be seen by itself is looked for in what is left."""
        # Neither refitting nor a change of waves reads the previous grid.
        # Drop the ctypes view together with its arrays before rebuilding.
        self.sets = {}
        if hasattr(self, "T"):
            del self.T, self.b, self.G, self.bare, self.id, self.free, self.more
        self.known = [Planet(self, c) for c in some]
        models = {q: [q.light(i) for i in range(len(self.y))] for q in self.known}
        for turn in range(2 if len(some) > 1 else 1):
            for k in self.known:
                others = [sum((models[q][i] for q in self.known if q is not k), np.zeros(len(y))) for i, y in enumerate(self.y)]
                lone = self.lone_light()
                k.fit([y-a-b for y, a, b in zip(self.y, others, lone)])
                models[k] = [k.light(i) for i in range(len(self.y))]
        self.model = [sum((models[k][i] for k in self.known), np.zeros(len(y))) for i, y in enumerate(self.y)]
        for e in self.events:
            e.taken = any(k.touches(e) for k in self.known)
        self.planets_known = True
        self.learn(self.rest())
        if search:
            self.search()

    def lone_light(self):
        out = [np.zeros(len(y)) for y in self.y]
        for e in self.events:
            if not e.taken and not any(k.clock.at(e) for k in self.known):
                out[e.curve] += e.depth*self.shape(e)
        return out

    def learn(self, left, first=False):
        """The star in each light curve, out of what is left without the events. How a star changes differs little from one of its light curves to the next (SPREAD), and that is a part of its likelihood."""
        got = []
        for s, y in zip(self.sectors, left):
            if self.waves and isinstance(self.stars[len(got)], waved.Waved):    # the three numbers of the star are learned beside its waves
                y = y-self.stars[len(got)].wave(y)
            ok = joint.calm(s.t, y, s.white) if first else np.ones(len(y), bool)
            old = self.learnt.get(len(got))
            if first or not old or s.white**-2*float(((y-old[0])**2).sum()) > .1:
                self.learnt[len(got)] = y, joint.learned(s.t[ok], y[ok], s.white)
            got.append(self.learnt[len(got)][1])
        self.middle = middle = np.median([p[:2] for p in got], 0)
        for i, (s, y, p) in enumerate(zip(self.sectors, left, got)):
            tries = [(p[0]+f*(middle[0]-p[0]), p[1]+f*(middle[1]-p[1]), p[2]) for f in (0, .25, .5, .75, 1)] if len(got) > 2 else [p]
            stars = [waved.star(s.t, q, self.waves) for q in tries]
            cost = [S.misfit(y)+sum(((q[k]-middle[k])/SPREAD[k])**2 for k in (0, 1)) for S, q in zip(stars, tries)]
            old = self.stars[i]
            if old and not first and old.misfit(y)+sum(((old.p[k]-middle[k])/SPREAD[k])**2 for k in (0, 1)) < min(cost)+.1:    # as good, to .05 in ln L: then nothing has to be weighed again in this light curve
                continue
            self.stars[i] = stars[int(np.argmin(cost))]

    def shape(self, e, t=None):
        s = self.sectors[e.curve]
        return joint.trapezoid(s.t-e.day, e.hours/24, e.edge, s.cad)

    def rest(self):
        """The light without the planets that are known, and without all lone events, each with the depth that suits them all together."""
        out = []
        for i, (s, y, S) in enumerate(zip(self.sectors, self.y, self.stars)):
            y = y-self.model[i]
            mine = [e for e in self.events if e.curve == i and not e.taken]
            if mine:
                m = np.stack([self.shape(e) for e in mine], 1)
                z = S.solve(m)
                d = np.linalg.lstsq(m.T@z, z.T@y, rcond=None)[0]
                for e, x in zip(mine, d):
                    e.depth = float(x)
                y = y-m@d
            out.append(y)
        return out

    def rates(self, known=False):
        """How often this star does what comes once, with each telescope. known: the planets are known, so what is left are the lone ones."""
        for tel in set(self.tel):
            mine = [i for i, x in enumerate(self.tel) if x == tel]
            dips, ups = (sum(e.depth*w > 0 and not e.taken for e in self.events if e.curve in mine) for w in (1, -1))
            now = own_rate(dips if known else None, ups, sum(len(self.sectors[i].t)*self.sectors[i].cad for i in mine), tel)
            for i in mine:
                self.rate[i] = now

    def price(self, i, z2, G, hours, way, gap):
        """ln of how much better one dip at this place, of this length, is explained by coming once than by nothing, for one step of the grid in time and in length."""
        D = np.sqrt(z2/G)
        step = max(min(hours/24/16, 1/72), self.sectors[i].cad/2)
        return alone_depth(D, z2, way, self.tel[i])+self.rate[i][way]+alone_time(gap, way)-self.even[way]+math.log(step)

    def grid(self, i, j):
        s, days = self.sectors[i], self.hours[j]/24
        step = max(min(days/16, 1/72), s.cad/2)
        return np.arange(s.t[0]-days/2+step, s.t[-1]+days/2, step), step

    def done(self, what, i, S, y):
        """Has this light curve been asked before with the same star and the same light? The same is what differs by less than .05 in ln L."""
        old = self.before.get((what, i))
        if old and old[0] == S.p and S.w*float(((y-old[1])**2).sum()) < .1:
            return True
        self.before[what, i] = S.p, y
        return False

    def look(self):
        """New events in what is left: every hill of the table whose ln odds are above 0."""
        left, new = self.rest(), []
        for i, (s, S, y) in enumerate(zip(self.sectors, self.stars, left)):
            if self.done("look", i, S, y):
                continue
            solved, rows = S.solve(y), []
            for j, h in enumerate(self.hours):
                t, step = self.grid(i, j)
                if h/24 < 2*s.cad or not len(t):
                    continue
                b, G = waved.dips_of(S, None, t, h, self.edges[j], s.cad, solved=solved)
                z2 = np.where(G > 0, b*b/np.where(G > 0, G, 1), 0.)
                for w in (1, -1):
                    most = math.log(LONE[self.tel[i], w][0]*step*math.sqrt(2*math.pi))+self.rate[i][w]+max(NEAR[w])-self.even[w]+self.alone_length[w][j]    # with z^2/2 no dip gets more
                    ok = np.flatnonzero((G > 0) & (b*w > 0) & (.5*z2+most > CUT))
                    if len(ok):
                        gain = self.price(i, z2[ok], G[ok], h, w, self.gap(i, t[ok]))+self.alone_length[w][j]
                        keep = gain > CUT
                        rows += zip(gain[keep].tolist(), t[ok][keep].tolist(), [float(h)]*int(keep.sum()), (b[ok][keep]/G[ok][keep]).tolist(), G[ok][keep].tolist())
            rows.sort(reverse=True)
            mine = []
            self.hills = [x for x in self.hills if x[0] != i]
            dark = np.array([r for r in rows if r[3] > 0], float).reshape(-1, 5)    # every place where a dip may be, for the pairs in pool()
            while len(dark):
                _, day, h, d, G = dark[0].tolist()
                self.hills.append((i, day, h, d, G))
                dark = dark[np.abs(dark[:, 1]-day) >= (dark[:, 2]+h)/48]
            rows = np.array(rows, float).reshape(-1, 5)
            while len(rows):
                _, day, h, d, G = rows[0].tolist()
                near = np.abs(rows[:, 1]-day) < (rows[:, 2]+h)/48
                gain = float(np.logaddexp.reduce(rows[near & ((rows[:, 3] > 0) == (d > 0)), 0]))
                rows = rows[~near]
                mine.append(Event(i, day, h, min(.08, 1/h), d, G, gain))
            if any(e.gain <= 0 for e in mine):    # a star that was learned with a long dip in it takes the dip for one of its own swings. How well do the dip and a star without it explain this light curve together?
                for e, more in zip(mine, self.anew(i, y, S, mine)):
                    e.gain += more*(e.gain <= 0)
            # the dip of a planet is too shallow somewhere: that speaks against the planet, and nothing became brighter
            mine = [e for e in mine if e.gain > 0 and (e.depth > 0 or not any(abs(x-e.day) < max(e.hours, q.hours)/48 for q in self.known for x, _ in q.dips(i)))]
            old = [e for e in self.events if e.curve == i and not e.taken]    # what is left of a dip that belongs to a planet can be another dip
            new += [e for e in mine if all(abs(e.day-o.day) > .5*max(e.hours, o.hours)/24 for o in old)]
        self.events += new
        return new

    def anew(self, i, y, S, hills):
        """By how much ln L grows for each of these dips if the star is the one that is learned without all of them."""
        s, m = self.sectors[i], np.stack([self.shape(e) for e in hills], 1)
        z = S.solve(m)
        rest = y-m@np.linalg.lstsq(m.T@z, z.T@y, rcond=None)[0]
        T = waved.star(s.t, joint.learned(s.t, rest-(S.wave(rest) if self.waves else 0), s.white), self.waves)
        b, G = m.T@T.solve(y), np.maximum((m*T.solve(m)).sum(0), 1e-300)
        return np.maximum(.5*(S.misfit(y)+self.bend(S.p)-T.misfit(y)-self.bend(T.p)+b*b/G-np.array([e.depth**2*e.weight for e in hills])), 0)

    def settle(self):
        """Each event with its own best place, length and edges beside all others, and the star learned again without them. What is no longer likely then goes."""
        for turn in range(2):
            left = self.rest()
            for i, (s, S) in enumerate(zip(self.sectors, self.stars)):
                mine = [e for e in self.events if e.curve == i and not e.taken]
                if not mine or self.done("settle", i, S, left[i]):
                    continue
                solved, cols = S.solve(left[i]), S.solve(np.stack([self.shape(e) for e in mine], 1))
                for k, e in enumerate(mine):
                    q, way = solved+e.depth*cols[:, k], 1 if e.depth > 0 else -1
                    def cost(x):
                        h = e.hours*math.exp(x[1])
                        if not .02 < x[2] <= .5 or not self.hours[0]*.8 < h < self.hours[-1]*1.2 or abs(x[0]) > .5 or abs(x[1]) > .7:
                            return 0.
                        b, G = waved.dips_of(S, None, [e.day+x[0]*e.hours/24], h, x[2], s.cad, solved=q)
                        return -.5*b[0]**2/G[0]+.5*((math.log(h)-LONG[way][0])/LONG[way][1])**2 if G[0] > 0 and b[0]*way > 0 else 0.
                    first = [0., 0., e.edge]
                    corners = [first, [.08, 0, e.edge], [0, .15, e.edge], [0, 0, min(.45, e.edge+.15)]]
                    got = self.quick(S, s, q, e, way, corners) or minimize(cost, first, method="Nelder-Mead", options=dict(initial_simplex=corners, maxiter=80, xatol=.004, fatol=.05))
                    if got.fun < cost(first):
                        e.day, e.hours, e.edge = e.day+got.x[0]*e.hours/24, e.hours*math.exp(got.x[1]), float(got.x[2])
                    b, G = waved.dips_of(S, None, [e.day], e.hours, e.edge, s.cad, solved=q)
                    e.gain = float(self.odds(S, s, q, e, way))
                    e.depth, e.weight = float(b[0]/G[0]) if G[0] > 0 else 0., float(G[0])
            self.events = [e for e in self.events if e.taken or e.gain > 0 and e.weight > 0]
            self.events.sort(key=lambda e: (-e.taken, -e.gain))
            kept, by_curve = [], [[] for _ in self.sectors]
            for e in self.events:    # two that have moved onto each other are one
                # Only untaken events on this curve can veto it. Keep the
                # original priority order both here and in the final sort.
                if e.taken or all(abs(e.day-o.day) > .5*max(e.hours, o.hours)/24 for o in by_curve[e.curve]):
                    kept.append(e)
                    if not e.taken:
                        by_curve[e.curve].append(e)
            self.events = sorted(kept, key=lambda e: e.day)
            if not turn:
                self.learn(self.rest())

    def quick(self, S, s, solved, e, way, corners):
        """The same search in decide.c, to the last digit, or None if it has to be done here."""
        if C is None or not fast.on:
            return None
        star, wave = (S.star, True) if isinstance(S, waved.Waved) else (S, False)
        x, f, start = np.array(corners, float), np.empty(4), real()
        these = [np.ascontiguousarray(a, float) for a in (star.t, star.band, star.tail, star.solved, star.inner, solved, *(S.sums if wave else ()), *((S.inner,) if wave else ()))]
        way_ = PlaceOf(ctypes.cast(fast.C.dips_of, at_).value, len(star.t), *(a.ctypes.data for a in these[:6]), star.w, s.cad, e.day, e.hours, self.hours[0], self.hours[-1], way, *LONG[way], len(S.inner) if wave else 0, *(a.ctypes.data for a in these[6:]))
        return types.SimpleNamespace(x=x[0], fun=f[0]) if C.simplex(ctypes.byref(way_), x.ctypes, .004, .05, 80, f.ctypes, ctypes.byref(start)) else None

    def odds(self, S, s, solved, e, way):
        """ln of the integral over place, length and depth for an event that came once, against nothing there."""
        out = []
        for j in np.flatnonzero(np.abs(np.log(self.hours/e.hours)) < .5):
            h = self.hours[j]
            step = max(min(h/24/16, 1/72), s.cad/2)
            t = e.day+step*np.arange(-10, 11)
            b, G = waved.dips_of(S, None, t, h, min(max(e.edge, .03), .5), s.cad, solved=solved)
            ok = (G > 0) & (b*way > 0)
            if ok.any():
                D = np.abs(b[ok])/G[ok]
                out.append(np.logaddexp.reduce(alone_depth(D, b[ok]**2/G[ok], way, self.tel[e.curve])+self.rate[e.curve][way]+math.log(step))+self.alone_length[way][j]+float(alone_time(self.gap(e.curve, e.day), way))-self.even[way])
        return np.logaddexp.reduce(out) if out else -math.inf

    def fill(self):
        """The table: b and G of a dip at every place and of every length. The events and the planets are taken out, and put back dip by dip where a place touches them: so nothing of a deep dip is left beside it, and each still counts where it is.
        And the same without the known planets (`bare`), where weaker ones can be seen."""
        left, n = self.rest(), len(self.y)
        self.whose = {}    # which known planets each event belongs to
        many, at, start, step = np.zeros((len(self.hours), n), np.int64), np.zeros((len(self.hours), n), np.int64), *np.zeros((2, len(self.hours), n))
        grids, total = {}, 0
        for j, h in enumerate(self.hours):
            for i, s in enumerate(self.sectors):
                t, d = self.grid(i, j)
                if h/24 >= 2*s.cad and len(t) >= 2:
                    many[j, i], at[j, i], start[j, i], step[j, i] = len(t), total, t[0], d
                    grids[j, i], total = slice(total, total+len(t)), total+len(t)
        # Preserve the existing kernel ABI. Before any planet is known
        # every event is lone, so bare/free are exactly b/id.
        self.b, self.G = np.empty((2, total), np.float32)
        self.id = np.empty(total, np.int32)
        if self.known:
            self.bare, self.free = np.empty_like(self.b), np.empty_like(self.id)
        else:
            self.bare, self.free = self.b, self.id
        self.more = np.empty((len(self.known), total), np.float32)    # what each known planet adds to b
        # The offsets above retain length-major order. Each slice is written
        # once, so the large dip columns need only live for one sector.
        for i, (s, S) in enumerate(zip(self.sectors, self.stars)):
            self.fill_sector(i, s, S, left[i], grids)
        self.many, self.at, self.start, self.step, self.days = many, at, start, step, self.hours/24
        self.come_once()
        self.full = np.array([[np.median(self.G[a:a+m][self.G[a:a+m] > 0]) if m and (self.G[a:a+m] > 0).any() else 1. for a, m in zip(at[j], many[j])] for j in range(len(self.hours))], float)    # the weight of a dip that was seen as a whole
        self.token = next(TOKENS)    # the name of this table: clocks remember in which one they were weighed
        self.points, self.exposure, self.curve = np.concatenate([s.t for s in self.sectors]).astype(float), np.array([s.cad for s in self.sectors], float), np.cumsum([0]+[len(s.t) for s in self.sectors]).astype(np.int64)
        self.still = self.stillness()
        self.T = Table(len(self.hours), n, *(x.ctypes.data for x in (start, step, self.days, many, at, self.b, self.G, self.id, self.lone, self.top, self.full, self.points, self.exposure, self.still, self.curve, self.bare, self.free)))

    def fill_sector(self, i, s, S, left, grids):
        mine = [(k, e.day, e.hours, [(-1, e.depth*self.shape(e))], ()) for k, e in enumerate(self.events) if e.curve == i and not e.taken]
        alone, of, bare = len(mine), {}, []
        for w, q in enumerate(self.known):
            for day, m in q.dips(i):
                near = [k for k, e in enumerate(self.events) if e.curve == i and e.taken and abs(e.day-day) < (e.hours+q.hours)/48]
                if near:
                    of.setdefault(near[0], []).append((w, m, day, q.hours))
                else:
                    bare.append((-1, day, q.hours, [(w, m)], ()))
        self.whose.update((k, {x[0] for x in dips}) for k, dips in of.items())
        for k, dips in of.items():    # Whoever takes a dip gets all light that is missing there: that of each planet, and what they do not explain, which lies there as an event of its own. Or else a wrong planet would confirm itself by its own depth
            e = self.events[k]
            its = [u for u, o in enumerate(self.events) if o.curve == i and not o.taken and any(abs(o.day-day) < max(o.hours, h)/48 for _, _, day, h in dips)]
            parts = [(w, m) for w, m, _, _ in dips]+[(-1, sum(self.events[u].depth*self.shape(self.events[u]) for u in its))]*bool(its)
            long = max(h+48*abs(day-e.day) for day, h in [(day, h) for _, _, day, h in dips]+[(self.events[u].day, self.events[u].hours) for u in its])
            mine.append((k, e.day, long, parts, its))
        mine += bare
        cols = [m for x in mine for _, m in x[3]]
        solved = S.solve(left)
        cols = [np.asfortranarray(x) for x in waved.sums(s.t, S.solve(np.stack(cols, 1)))] if mine else None
        for j, h in enumerate(self.hours):
            if (j, i) not in grids:
                continue
            t, here = self.grid(i, j)[0], grids[j, i]
            b, G = waved.dips_of(S, None, t, h, self.edges[j], s.cad, solved=solved)
            own, big = np.full(len(t), -1, np.int32), np.zeros(len(t))    # a place that touches two events belongs to the one of which it has more, and the other one is taken out: it is explained by itself
            adds = np.zeros((len(self.known), len(t)), np.float32)
            far = np.array([[day-(h+long)/48, day+(h+long)/48] for _, day, long, _, _ in mine]).reshape(-1, 2)    # which places each dip touches: these, give or take the last digit
            near_ = [a+np.flatnonzero(np.abs(t[a:b]-day) < (h+long)/48) for (_, day, long, _, _), a, b in zip(mine, np.maximum(np.searchsorted(t, far[:, 0])-1, 0).tolist(), (np.searchsorted(t, far[:, 1])+1).tolist())]
            many_ = [len(x) for x, m in zip(near_, mine) for _ in m[3]]    # of all dips at once: each part of each dip is a column
            every = np.split(waved.against(s.t, cols, t[np.concatenate([x for x, m in zip(near_, mine) for _ in m[3]])], h/24, self.edges[j], s.cad, np.repeat(np.arange(len(many_)), many_)), np.cumsum(many_)[:-1]) if mine else []
            col = 0
            for c, (k, day, long, parts, its) in enumerate(mine):
                if c == alone:    # so far the lone ones
                    bare, free = b.copy(), own.copy()
                near = near_[c]
                if len(near):
                    each = every[col:col+len(parts)]
                    x = sum(each)
                    first = np.ones(len(near), bool)
                    if k >= 0:
                        first = np.abs(x) > np.abs(big[near])
                        if its:
                            first |= np.isin(own[near], its)
                        at_ = near[first]
                        adds[:, at_[own[at_] >= 0]] = 0
                        b[at_] += x[first]-big[at_]
                        own[at_], big[at_] = k, x[first]
                    else:
                        b[near] += x
                    for (w, _), y in zip(parts, each):
                        if w >= 0:
                            adds[w, near[first]] += y[first]
                col += len(parts)
            if alone == len(mine):
                bare, free = b, own
            self.b[here], self.G[here], self.id[here] = b, np.where(G > 1e-9*S.w, G, 0), own
            if self.known:
                self.bare[here], self.free[here], self.more[:, here] = bare, free, adds

    def stillness(self):
        """How restless the light is beside the model of the star, for quiet() in decide.c. For each length: the mean of z^2 = b^2/G over all places without a visible event, in the light without the known planets, which is 1 if star and noise are as the model has them;
        how many dips fit in there side by side; and the mean of ln k = ln(z^2)/2 of all stars. Small glitches make it more, and where a clock adds up many places their spread adds up too."""
        out = np.zeros((len(self.hours), 3))
        out[:, 2] = np.interp(np.log(self.hours), np.log(RESTLESS[0]), RESTLESS[1])
        for j in range(len(self.hours)):
            total = 0.
            for i, (a, m) in enumerate(zip(self.at[j], self.many[j])):
                p = slice(a, a+m)
                ok = (self.free[p] < 0) & (self.G[p] > .5*self.full[j, i])
                part = self.step[j, i]/self.days[j]
                total, out[j, 1] = total+part*float((self.bare[p][ok].astype(float)**2/self.G[p][ok]).sum()), out[j, 1]+part*ok.sum()
            out[j, 0] = total/out[j, 1] if out[j, 1] > 0 else 1
        return out

    def come_once(self):
        """What each event is worth if it came once, and the most that its light can give (lone, top), from the places of this table that belong to it. So it is always the same light that is weighed, whatever planets were taken out."""
        n = len(self.events)
        self.fits = np.array([e.hours for e in self.events])
        self.where = np.repeat(np.array([e.day for e in self.events])[:, None], len(self.hours), 1).reshape(n, len(self.hours))    # and the place where a dip of each length suits it best
        self.deep, self.heavy = np.array([e.depth for e in self.events]), np.array([max(e.weight, 1e-300) for e in self.events])
        at = np.flatnonzero((self.id >= 0) & (self.G > 0))
        best = np.full(n*len(self.hours), -math.inf)
        def places():
            for start in range(0, len(at), BLOCK):
                q = at[start:start+BLOCK]
                yield q, *self.lies(q), self.id[q], self.b[q].astype(float), self.G[q].astype(float)
        self.lone, self.top = self.alone(places(), best)

    def best_places(self, best, top, at, j, i, v, b, G, z2):
        # Both indexed assignments keep the last tie in grid order.
        ok = np.flatnonzero((b > 0) & (z2 >= top[v]))
        self.fits[v[ok]], self.deep[v[ok]], self.heavy[v[ok]] = self.hours[j[ok]], b[ok]/G[ok], G[ok]
        dark = np.flatnonzero(b > 0)
        keys = v[dark]*len(self.hours)+j[dark]
        np.maximum.at(best, keys, z2[dark])
        dark = dark[z2[dark] == best[keys]]
        self.where[v[dark], j[dark]] = self.start[j[dark], i[dark]]+self.step[j[dark], i[dark]]*(at[dark]-self.at[j[dark], i[dark]])

    def lies(self, at):
        """The length and the light curve to which these places of the table belong."""
        begin = self.at.ravel()
        order = np.argsort(begin+(self.many.ravel() == 0)*(1 << 60), kind="stable")[:(self.many > 0).sum()]
        return np.divmod(order[np.searchsorted(begin[order], at, side="right")-1], len(self.y)) if len(at) else (at, at)

    def alone(self, places, best=None):
        """(lone, top) of every event, from its places in grid order."""
        n = len(self.events)
        all_, top = np.full(n+1, -math.inf), np.zeros(n+1)
        gaps = None
        for at, j, i, v, b, G in places:
            if not len(v):
                continue
            if gaps is None:
                gaps = np.array([float(self.gap(e.curve, e.day)) for e in self.events])
            # Always accumulate in the same order. Combining partial sums
            # would round differently. Later maxima replace earlier ties.
            z2 = self.add_places(all_, top, gaps, j, i, v, b, G)
            if best is not None:
                self.best_places(best, top, at, j, i, v, b, G, z2)
        all_[n] = 0.
        return np.maximum(all_, -30), top

    def add_places(self, all_, top, gaps, j, i, v, b, G):
        z2, price = b*b/G, np.full(len(v), -math.inf)
        gap = gaps[v]
        for w in (1, -1):
            for tel in set(self.tel):
                ok = np.flatnonzero((b*w > 0) & np.array([x == tel for x in self.tel])[i])
                price[ok] = alone_depth(np.abs(b[ok])/G[ok], z2[ok], w, tel)+np.array([r[w] for r in self.rate])[i[ok]]+alone_time(gap[ok], w)-self.even[w]+np.log(self.step[j[ok], i[ok]])+self.alone_length[w][j[ok]]
        np.logaddexp.at(all_, v, price)
        np.maximum.at(top, v[b > 0], z2[b > 0])
        return z2

    def beside_planets(self, these):
        """The table without some of the known planets (places in self.known): they are taken out with the depth that they have. So the cross terms of b and G are exact for whatever is weighed beside them."""
        key = "table", tuple(sorted(these))
        if key not in self.sets:
            out = copy.copy(self)
            if len(these) == len(self.known):
                out.b, out.id = self.bare, self.free
            elif len(these):
                out.b = self.b-self.more[list(these)].sum(0)
                taken = set(these)
                gone = [v for v, whose in self.whose.items() if whose <= taken]
                if gone:
                    mask = np.isin(self.id, gone)
                    out.id = np.where(mask, self.free, self.id)
                    np.copyto(out.b, self.bare, where=mask)
            # With no planets removed, the shallow copy shares b and id.
            out.sets = {}
            out.T = Table(*(getattr(self.T, k) for k, _ in Table._fields_))
            out.come_once()
            out.T.b, out.T.id, out.T.lone, out.T.top = (x.ctypes.data for x in (out.b, out.id, out.lone, out.top))
            out.token = next(TOKENS)
            old = [k for k in self.sets if k[:1] == ("table",)]
            if len(old) > max(1, 2.5e8/(8*len(self.b))):    # a table may have a hundred megabytes, and all together a quarter of a gigabyte
                del self.sets[old[0]]
            self.sets[key] = out
        return self.sets[key]

    # ------------------------------------------------------------ clocks

    def clocks(self, P, t0, j, least=None, depth=None):
        """(value, depth, shape error, curvature, places seen, events explained) of many clocks: ln of how much better the light is explained with them, at their best depth, without any prior. depth: near which one to look, if it is known."""
        P, t0, j, out = np.ascontiguousarray(P, float), np.ascontiguousarray(t0, float), np.ascontiguousarray(j, np.int64), np.empty((len(P), 6))
        if C is None:
            decide_plain.clocks(self, P, t0, j, least, depth, out)
        else:
            C.clocks(ctypes.byref(self.T), len(P), P.ctypes, t0.ctypes, j.ctypes, *(None if x is None else np.ascontiguousarray(x, float).ctypes for x in (least, depth)), out.ctypes)
        return out.T

    def orbits(self, P, t0, j, off={}):
        """[(orbit, light curve, place in the table)] of a clock."""
        out = []
        for i in range(len(self.y)):
            m = self.many[j, i]
            if m:
                g, h = self.start[j, i], self.step[j, i]
                n = np.arange(math.ceil((g-.5*h-t0)/P), math.floor((g+(m-.5)*h-t0)/P)+1)
                t = t0+n*P+(np.array([off.get(int(k), 0.) for k in n]) if off else 0)
                q = np.clip(np.floor((t-g)/h+.5).astype(int), 0, m-1)+self.at[j, i]
                ok = self.G[q] > 0
                out += [(int(a), i, int(b)) for a, b in zip(n[ok], q[ok])]
        return out

    def least(self, P):
        """ln W that a clock of this period needs by itself to be a part of any likely explanation: EPS, less by what the known planets make it more likely."""
        return CUT-np.interp(np.log(P), LOGP, self.boost)

    def rough(self, P, t0, j, depth=None):
        """(ln W without the integral over place and length, which is taken as a quarter of the length each way; value) of many clocks. Only to choose which ones are integrated."""
        P, t0, j = (np.asarray(x) for x in (P, t0, j))
        if len(P) > BLOCK:
            # Every call scores complete clocks. Only retain the two used
            # columns of the six-column C output between batches.
            result = np.empty((2, len(P)))
            for start in range(0, len(P), BLOCK):
                r = slice(start, start+BLOCK)
                result[:, r] = self.rough(P[r], t0[r], j[r], None if depth is None else depth[r])
            return tuple(result)
        cost = self.cost(P, j)
        value, D, _, curve, seen, _ = self.clocks(P, t0, j, (self.least(P)+cost)/(1+OFF), depth)
        ok = (D > 0) & (seen > 1) & (value > 0)
        out = np.full(len(P), -math.inf)
        x = np.clip((np.log(P[ok])-LOGP[0])/(LOGP[1]-LOGP[0]), 0, len(LOGP)-1.001).astype(int)
        y = np.clip((np.log(D[ok])-LOGD[0])/(LOGD[1]-LOGD[0]), 0, len(LOGD)-1.001).astype(int)
        long = self.longest(P[ok], j[ok])
        out[ok] = value[ok]+planets(self.density)[x, y]-np.log(D[ok])+.5*np.log(2*math.pi/np.maximum(curve[ok], 1e-9))+long+2*np.log(self.days[j[ok]]/4)-np.log(np.maximum(self.light.span/P[ok], 1))-2*np.log(P[ok])
        return out, value

    def longest(self, P, j):
        """ln share of planets with this period and a transit as long as hours[j], from a table over ln period."""
        if not hasattr(self, "long_"):
            self.long_ = np.array([lengths_of(self.density, math.exp(p), self.hours) for p in LOGP])
        x = np.clip((np.log(P)-LOGP[0])/(LOGP[1]-LOGP[0]), 0, len(LOGP)-1.001)
        i = x.astype(int)
        return np.logaddexp(np.log(np.maximum(1-x+i, 1e-300))+self.long_[i, j], np.log(np.maximum(x-i, 1e-300))+self.long_[i+1, j])

    def pool(self):
        """Every clock that can be a part of a likely explanation: through two dips and a whole part of the time between them, and by folding all light. Kept is what has ln W above least() alone; a clock adds to other clocks no more than it is worth alone,
        for what the others explain is not there to be explained once more. (The dips add up in b and G, so that holds as long as no two clocks share a place where the depth of the one is too small.)"""
        some, rare = [], CUT-math.log(len(self.hours))    # of all planets, the share that is left out because their transit is too long for their orbit
        low, high = seek.PLAN["periods_days"][0], self.watched/3
        for j in range(0, len(self.hours), 2):    # folding: each visible dip counts for what it costs as a lone one, and not for more
            h, days = self.hours[j], self.days[j]
            step = days/4
            n = int(self.light.span/step)+3
            both = np.zeros(n, np.complex64)
            if not self.many[j].any():
                continue
            pieces = [slice(a, a+m) for a, m in zip(self.at[j], self.many[j]) if m]
            t = np.concatenate([g+d*np.arange(m) for g, d, m in zip(self.start[j], self.step[j], self.many[j]) if m])
            b, G, own = (np.concatenate([x[p] for p in pieces]) for x in (self.b, self.G, self.id))
            z, cost = self.top[own], np.maximum(.5*self.top[own]-self.lone[own], 1)
            part = np.where(own < 0, 1, np.where(b > 0, np.minimum(1, 2*cost/np.maximum(z, 1e-9)), 0))
            k = np.rint((t-self.light.zero)/step).astype(int)
            near = (np.abs(t-self.light.zero-k*step) <= self.step[j].max()*.51) & (k >= 0) & (k < n) & (G > 0)
            k, first = np.unique(k[near], return_index=True)
            b, G = (b*part)[near][first], (G*part)[near][first]
            both[k] = (b+1j*G)/G.max()
            every = np.arange(max(6, int(low/step)), max(7, int(high/step)+1))
            every = every[self.longest(every*step, np.full(len(every), j)) > rare]
            if len(every) and len(k) > 12:
                z = np.arange(1, 1e3, .05)    # how strong a period has to be to be worth anything
                need = dict(zip(every.tolist(), np.interp(self.least(every*step)+self.cost(every*step, np.full(len(every), j)), .5*(1+OFF)*z*z-np.log(z)+.5*math.log(2*math.pi), z)))
                got, _ = fast.folds(both, every, 4, np.array([need[p] for p in every.tolist()])/math.sqrt(G.max()))
                got = np.array([(explain.slips(p, row, many)*step, self.light.zero+at*step, z*math.sqrt(G.max())) for z, p, row, at, many in got if z*math.sqrt(G.max()) > need[p]])
                if not len(got):
                    continue
                some.append(np.column_stack([got[:, :2], np.full(len(got), j)]))
                if len(self.events):    # the steps of the folding are a quarter of a length. For a visible dip that is far beside, so the clock is laid through the places of those that it touches as well
                    near = np.array([k for k, e in enumerate(self.events) if e.depth > 0], int)
                    t = self.where[near, j]
                    # Never split the event axis: each sum still sees the
                    # full row in the same order, including tied periods.
                    rows = max(1, BLOCK//max(1, len(t)))
                    for start in range(0, len(got), rows):
                        trial = got[start:start+rows]
                        n = np.rint((t-trial[:, 1:2])/trial[:, :1])
                        on = np.abs(t-trial[:, 1:2]-n*trial[:, :1]) < days/2
                        m = np.maximum(on.sum(1), 1)
                        a, c = (n*on).sum(1)/m, (t*on).sum(1)/m
                        a, c = a[:, None], c[:, None]
                        wide = ((n-a)**2*on).sum(1)
                        ok = wide > 0
                        P = ((n-a)*(t-c)*on).sum(1)[ok]/wide[ok]
                        some.append(np.column_stack([P, c[ok, 0]-a[ok, 0]*P, np.full(ok.sum(), j)]))
        some += self.pairs(high, rare)
        some = np.concatenate(some) if some else np.zeros((0, 3))
        if not len(some):
            return []
        rough, value = self.rough(some[:, 0], some[:, 1], some[:, 2].astype(int))
        keep = np.flatnonzero(rough+OFF*np.maximum(value, 0) > self.least(some[:, 0]))
        keep = keep[np.argsort(-rough[keep], kind="stable")]
        P, t0, j, rough, out = some[keep, 0], some[keep, 1], some[keep, 2].astype(int), rough[keep], []
        cost = value[keep]-rough
        cost[~np.isfinite(cost)] = 1e3
        while len(P):
            c = None if any(self.same(P[0], t0[0], o) for o in out) else self.needle(P[0], t0[0], int(j[0]))
            P, t0, j, rough, cost = (x[1:] for x in (P, t0, j, rough, cost))
            if c is None or any(self.same(c.P, c.t0, o) for o in out):
                continue
            out.append(c)
            if len(P) and c.lnW > 0:    # What lives only from the dips of this clock and is far less likely is not a part of any likely explanation: beside this clock it explains nothing, and in its place it explains less
                least = self.least(P)
                stay = rough+OFF*np.maximum(rough+cost, 0) > c.lnW+least
                ask = ~stay
                if ask.any():
                    left = self.beside(c, np.unique(j[ask]))
                    beyond = left.clocks(P[ask], t0[ask], j[ask])[0]
                    stay[ask] = beyond*(1+OFF)-cost[ask] > least[ask]
                P, t0, j, rough, cost = (x[stay] for x in (P, t0, j, rough, cost))
        out = self.parts(out)
        return sorted((c for c in out if c.lnW > self.least(c.P)), key=lambda c: -c.lnW)

    def weigh(self, out, P, t0, j, rough, low=-math.inf):
        """Adds to the clocks in `out` those of these that are new, the likeliest first. What is -inf in `rough` is not asked, and what turns out to have less than `low` is left."""
        for k in np.argsort(-rough, kind="stable"):
            if not np.isfinite(rough[k]):
                break
            c = None if any(self.same(P[k], t0[k], o) for o in out) else self.needle(P[k], t0[k], int(j[k]))
            if c and c.lnW > low and not any(self.same(c.P, c.t0, o) for o in out):
                out.append(c)

    def parts(self, out):
        """These clocks and those with a whole part of their periods. The steps of the folding are coarse for dips that are seen one by one, and pairs begin at long periods. But whoever has two of its dips on a clock that was found has a whole part of that period."""
        out, low = list(out), seek.PLAN["periods_days"][0]
        some, asked = [], []
        for c in sorted((c for c in out if len(c.events) > 1), key=lambda c: -c.P):    # the longest first: what is a part of its period already has no parts of its own that are new
            if not any(a.j == c.j and self.same(a.P/max(round(a.P/c.P), 1), a.t0, c) for a in asked):
                asked.append(c)
                m = np.arange(2, max(int(c.P/low), 1)+1)
                some.append(np.stack([c.P/m, np.full(len(m), c.t0), np.full(len(m), c.j), np.full(len(m), c.lnW), np.full(len(m), c.depth)]))
        P, t0, j, whole, depth = np.concatenate(some, 1) if some else np.zeros((5, 0))
        if len(P):
            rough, value = self.rough(P, t0, j.astype(int), depth)    # they have the dips of that clock, so its depth
            rough = np.where(rough+OFF*np.maximum(value, 0) > np.maximum(whole, 0)+self.least(P), rough+OFF*np.maximum(value, 0), -math.inf)    # it explains the same dips and more
            self.weigh(out, P, t0, j, rough)
        return out

    def rivals(self, q):
        """Other clocks for the dips of a known planet, in the light without all the other planets. What is EPS times less likely than the planet is not a part of any likely explanation."""
        out, low = [q.clock], max(q.clock.lnW, 0)+CUT
        some = self.pairs(self.watched/3, CUT-math.log(len(self.hours)), q.clock.events, low)
        some = np.concatenate(some) if some else np.zeros((0, 3))
        if len(some):
            P, t0, j = some[:, 0], some[:, 1], some[:, 2].astype(int)
            rough, value = self.rough(P, t0, j)
            rough = rough+OFF*np.maximum(value, 0)
            rough[rough <= np.maximum(self.least(P), low)] = -math.inf
            self.weigh(out, P, t0, j, rough, low)
        return self.parts(out)

    def cost(self, P, j):
        """What a clock has to pay before its depth is known, at the depth that suits the prior best: its prior and the volume of its two times."""
        x = np.clip((np.log(P)-LOGP[0])/(LOGP[1]-LOGP[0]), 0, len(LOGP)-1.001).astype(int)
        return -(planets(self.density).max(1)[x]+self.longest(P, j)+2*np.log(self.days[j]/4)-np.log(np.maximum(self.light.span/P, 1))-2*np.log(P))

    def pairs(self, low, rare, some=None, least=-math.inf):
        """The clocks through two dips, for periods from `low` on: [(period, day, length)]. Of all dips on a clock the best two have 2/n of the value at least, n the orbits in the span. So two that cannot have that much together, with one depth, propose nothing.
        some: which events, if not all, one of the two has to be. least: ln W that a clock needs besides."""
        seen = [v for v, e in enumerate(self.events) if e.depth > 0]
        hills = [x for x in self.hills if x[3] > 0 and all(e.curve != x[0] or abs(e.day-x[1]) > (x[2]+e.hours)/48 for e in self.events)]
        n = len(seen)+len(hills)
        if n < 2:
            return []
        day = np.concatenate([self.where[seen].reshape(-1, len(self.hours)), np.tile(np.array([x[1] for x in hills], float)[:, None], (1, len(self.hours)))])
        fits = np.array([np.argmin(np.abs(np.log(self.hours/h))) for h in [*self.fits[seen], *(x[2] for x in hills)]])
        deep = np.array([*self.deep[seen], *(x[3] for x in hills)])
        error2 = np.array([*(1/self.heavy[seen]), *(1/x[4] for x in hills)])
        most = np.array([*(np.maximum(.5*self.top[seen]-self.lone[seen], 0)+math.log(2)), *(.5*x[3]**2*x[4] for x in hills)])
        # Each batch contains consecutive rows of the upper triangle.
        # Regroup by length choice and divisor to keep the original stable
        # order even when clocks have identical scores.
        out = {}
        rows = max(1, BLOCK//n)
        wanted = np.isin(np.array(seen+[-1]*len(hills)), list(some)) if some is not None else None
        for first in range(0, n-1, rows):
            last = min(n-1, first+rows)
            a, b = np.triu_indices(last-first, 1+first, n)
            a += first
            if wanted is not None:
                keep = wanted[a] | wanted[b]
                a, b = a[keep], b[keep]
            both = most[a]+most[b]-.5*(deep[a]-deep[b])**2/(error2[a]+error2[b]+2*SHAPE.max()**2*np.maximum(deep[a], deep[b])**2)
            lengths = fits[a], fits[b], (fits[a]+fits[b])//2
            for k, j in enumerate(lengths):
                apart, ok = np.abs(day[a, j]-day[b, j]), np.all([j != x for x in lengths[:k]], 0) if k else np.ones(len(a), bool)
                for m in range(1, int(self.light.span/low)+1):
                    q = np.flatnonzero(ok & (apart >= m*low) & (apart > 0))
                    if not len(q):
                        break
                    P = apart[q]/m
                    q, P = (x[both[q]*(np.floor(self.light.span/P)+1)/2*(1+OFF) > np.maximum(self.least(P), least)+self.cost(P, j[q])] for x in (q, P))
                    q, P = (x[self.longest(P, j[q]) > rare] for x in (q, P))
                    if len(q):
                        out.setdefault((k, m), []).append(np.column_stack([P, day[a[q], j[q]], j[q]]))
        return [part for key in sorted(out) for part in out[key]]

    def beside(self, c, lengths=None):
        """The table without all places that a clock touches."""
        out, mine = copy.copy(self), np.zeros(len(self.events)+1, bool)    # but not an event that it does not explain
        mine[[*c.events, -1]] = True
        # clocks() reads G only in the rows for the requested lengths.
        G = np.empty_like(self.G)
        for j in range(len(self.hours)) if lengths is None else lengths:
            first = self.at[j, self.many[j] > 0]
            if len(first):
                row = slice(first[0], first[0]+self.many[j].sum())
                G[row] = self.G[row]
                if C is None:
                    decide_plain.touched(self, c, mine, j, G)
                else:
                    C.touched(ctypes.byref(self.T), c.P, c.t0, c.hours, mine.ctypes, len(self.events), j, self.hours[j], G.ctypes)
        out.G = G
        out.T = Table(*(getattr(self.T, k) for k, _ in Table._fields_))
        out.T.G = G.ctypes.data
        return out

    def same(self, P, t0, c):
        """The same orbits at the same times, as far as light was seen."""
        if abs(P/c.P-1) > .02:
            return False
        t = c.times()
        n = np.rint((t-t0)/P)
        return np.abs(t-t0-n*P).max() < c.hours/48 and np.ptp(n) == np.ptp(c.n)

    def needle(self, P, t0, j):
        """The clock with its W: the integral over the times of two of its orbits, its length and its depth."""
        D = self.clocks([P], [t0], [j])[1][0]
        seen = self.orbits(P, t0, j)
        if len({n for n, _, _ in seen}) < 2 or D <= 0:
            return None
        heavy = [n for n, _, q in seen if self.id[q] >= 0 or D*D*self.G[q] > 1] or [n for n, _, _ in seen]    # the first and the last orbit that say anything
        a, b = min(heavy), max(heavy)
        if a == b:
            a, b = min(n for n, _, _ in seen), max(n for n, _, _ in seen)
        depth, long, out = np.ascontiguousarray(often(self.density, P)), np.ascontiguousarray(lengths_of(self.density, P, self.hours)), np.empty(9)
        if C is None:
            out = decide_plain.needle(self, P, t0, j, a, b, long, depth, LOGD[0], LOGD[1]-LOGD[0], 4, 8.)
        else:
            C.needle(ctypes.byref(self.T), P, t0, j, a, b, long.ctypes, depth.ctypes, LOGD[0], LOGD[1]-LOGD[0], len(LOGD), 4, 8., out.ctypes)
        if not out[0] > -1e200:
            return None
        c = Clock(self, out, 2*math.log(P))
        c.share = c.value-self.bare_value(c, [c.depth])    # its value is a sum over all shape errors. In a set only the likeliest one is asked, and this is the difference
        return c


    # ------------------------------------------------------------ sets of clocks

    def worth(self, some):
        """ln W of an explanation. All its clocks can be weighed together in the whole light. Or some known planets are weighed there, and the others in the light without them, which is exact where their dips touch. Each way leaves something out and none
        invents anything, so the largest counts: all known planets out, all but one, or none. A set that has other clocks in the place of one planet has the same ways, and so it makes no difference which of the two is known already."""
        members = set(some)
        old = [k for k, q in enumerate(self.known) if q.clock in members]
        name = lambda some: tuple(sorted((c.P, c.t0, c.j, len(c.off)) for c in some))
        def apart(first):
            """These are weighed in the whole light, and the rest without them."""
            chosen = {self.known[k].clock for k in first}
            rest = [c for c in some if c not in chosen]
            key = "apart", tuple(first), name(rest)
            if key not in self.sets:
                there = [self.known[k].clock for k in first]    # with the depth that is taken out of the light for the rest, and no other
                self.sets[key] = self.set_of(there, [self.depth_of(k, c) for k, c in zip(first, there)] if rest else None)+(self.set_beside(first, rest) if first and rest else self.set_of(rest))
            return self.sets[key]
        return max(apart(first) for first in [old, *([k for k in old if k != m] for m in old)])

    def depth_of(self, k, c):
        """The depth that this clock would have if there were nothing but the light of known planet k, found as in decide.c: each dip by its error and that of the shape."""
        key = "depth", k, c.P, c.t0, c.j
        if key not in self.sets:
            q = np.array([q for _, _, q in c.seen], int)
            G = self.G[q].astype(float)
            w = 1/(1/G+(blur(c.error, 1-G/self.full[c.j, self.lies(q)[1]])*c.depth)**2)
            self.sets[key] = float((w*self.more[k, q]/G).sum()/w.sum())
        return self.sets[key]

    def set_beside(self, first, rest):
        """set_of() in the light without these known planets, as in beside_planets(). Only the places of these clocks are made, for a whole table has millions and hundreds of sets are asked."""
        if "owned" not in self.sets:
            at = np.flatnonzero(((self.id >= 0) | (self.free >= 0)) & (self.G > 0))
            self.sets["owned"] = at, *self.lies(at), self.b.copy(), self.id.copy()
        at, j, i, b, id_ = self.sets["owned"]
        def light(q):
            v, x = self.id[q], self.b[q]-self.more[np.ix_(first, q)].sum(0)
            gone = out.removed[v]
            return np.where(gone, self.free[q], v), np.where(gone, self.bare[q], x)
        key = "without", tuple(first)
        if key not in self.sets:
            out = copy.copy(self)
            taken = set(first)
            out.removed = np.zeros(len(self.events)+1, bool)
            out.removed[[k for k, whose in self.whose.items() if whose <= taken]] = True
            # Keep the entire axis-0 planet reduction in light() intact.
            # In particular a one-column tail could select a different sum.
            v, x = light(at)
            def places():
                for start in range(0, len(at), BLOCK):
                    r = slice(start, start+BLOCK)
                    ok = v[r] >= 0
                    q = at[r][ok]
                    yield q, j[r][ok], i[r][ok], v[r][ok], x[r][ok].astype(float), self.G[q].astype(float)
            out.lone, out.top = self.alone(places())
            out.b, out.id, out.sets, out.token = b, id_, {}, next(TOKENS)
            out.T = Table(*(getattr(self.T, k) for k, _ in Table._fields_))
            out.T.b, out.T.id, out.T.lone, out.T.top = (x.ctypes.data for x in (out.b, out.id, out.lone, out.top))
            self.sets[key] = out
        out = self.sets[key]
        for c in rest:
            q = c.places
            id_[q], b[q] = light(q)
        return out.set_of(rest)

    def bare_value(self, c, depths=None):
        """What the places of one clock explain, with the depth that suits them best, or with this one."""
        c = copy.copy(c)
        c.lnW, c.value = 0., 0.
        out = copy.copy(self)
        out.sets = {}
        return out.set_of([c], depths)

    def set_of(self, some, depths=None):
        """ln W of these clocks together, one depth for each: the light that they explain, less what each costs by its prior and its volume. The order has no meaning. depths: these and not the best ones, for each clock."""
        order = sorted(range(len(some)), key=lambda k: (some[k].P, some[k].t0, len(some[k].off)))
        some, depths = [some[k] for k in order], depths and [depths[k] for k in order]
        key = tuple((c.P, c.t0, len(c.off), depths and depths[k]) for k, c in enumerate(some))
        if key not in self.sets:
            if not some:
                self.sets[key] = 0.
            elif len(some) == 1 and not some[0].off and not depths:
                c = some[0]
                self.sets[key] = (max(c.value, 0) if c.of == self.token else self.clocks([c.P], [c.t0], [c.j])[0][0])-(c.value-c.lnW)
            else:
                if C is None:
                    much = decide_plain.set_of(self, some, depths)
                else:
                    P, t0, f, D = (np.array([getattr(c, k) for c in some], float) for k in ("P", "t0", "error", "depth"))
                    D = np.array(depths, float) if depths else D
                    j = np.array([c.j for c in some], np.int64)
                    part = np.ones((len(some), len(self.y)))
                    for a, c in enumerate(some):
                        part[a, list(c.part)] = list(c.part.values())
                    orbits = [sorted(c.off) or [0] for c in some]
                    late = [np.array([c.off.get(n, 0.) for n in range(o[0], o[-1]+1)]) for c, o in zip(some, orbits)]
                    first, many = np.array([o[0] for o in orbits], np.int64), np.array([len(x) for x in late], np.int64)
                    start, late = np.r_[0, np.cumsum(many)[:-1]], np.concatenate(late)
                    much = C.set_of(ctypes.byref(self.T), len(some), P.ctypes, t0.ctypes, j.ctypes, f.ctypes, part.ctypes, late.ctypes, start.ctypes, first.ctypes, many.ctypes, bool(depths), D.ctypes)
                much += sum(c.volume+c.share for c in some)    # the price of the shape error of each, as it is in its value
                self.sets[key] = much-sum(c.value-c.lnW for c in some)
        return self.sets[key]

    def families(self, pool):
        """Clocks that explain the same visible events are one family: other periods for the same dips. Their W are added."""
        out = {}
        for c in pool:
            out.setdefault(frozenset(c.events) if len(c.events) > 1 else (c.P, c.t0), []).append(c)
        return sorted((Family(self, v) for v in out.values()), key=lambda f: -f.lnW)

    def best_sets(self, pool):
        """The most likely sets of clocks: [(ln W, families)], the best first. From nothing, the clock that adds most is added, or one is taken out, or put in the place of another one with the same dips, as long as it gets better. (Branch and bound beside
        this never found a better set, on 30 stars.) Then the sum: to every set that was asked, the likeliest first, clocks are added, until a set has less than EPS of all together. A clock adds to a set no more than it is worth alone and with the best company (least()), so most need not be asked."""
        F = self.families(pool)
        n, P = len(F), np.array([f.best.P for f in F])
        near = np.abs(np.log(P[:, None]/P)) < CLOSE if n else np.zeros((0, 0), bool)
        apart = np.array([[not near[i, k] or i == k or side_by_side(F[i].best, F[k].best) for k in range(n)] for i in range(n)], bool).reshape(n, n)
        def allowed(i, some):
            """May clock i stand beside these? See side_by_side(). And no more than two of one period."""
            return all(apart[i, k] for k in some) and sum(near[i, k] for k in some if k != i) < 2
        done = {}
        def value(some):
            if some not in done:
                done[some] = self.worth([F[i].best for i in some])+sum(F[i].lnW-F[i].best.lnW for i in some)+self.system([F[i].best.P for i in some])
            return done[some]
        some = ()
        while True:
            tries = [tuple(sorted({*some, i})) for i in range(n) if i not in some and allowed(i, some)]+[tuple(x for x in some if x != k) for k in some]
            tries += [tuple(sorted({*(x for x in some if x != k), i})) for k in some for i in range(n) if i not in some and (F[i].best.events & F[k].best.events or near[i, k]) and allowed(i, [x for x in some if x != k])]
            best = max(tries, key=value, default=some)
            if value(best) <= value(some)+1e-9:
                break
            some = best
        alone = np.array([f.lnW-self.least(f.best.P) for f in F])
        rest, total = [(-w, t) for t, w in done.items()], np.logaddexp.reduce(list(done.values()))
        heapq.heapify(rest)
        while rest and -rest[0][0] > total+CUT:
            w, some = heapq.heappop(rest)
            for i in np.flatnonzero(alone-w > total):
                t = tuple(sorted({*some, int(i)}))
                if t not in done and allowed(i, some):
                    heapq.heappush(rest, (-value(t), t))
                    total = np.logaddexp(total, done[t])
        return sorted(((w, tuple(F[i] for i in t)) for t, w in done.items()), key=lambda x: -x[0])


class Planet:
    """A clock with its exact period, day, length and shape: layers of trapezoids, one inside the other, each with a depth above 0, so that it can have any shadow that is symmetric and never brightens. How many layers follows from the light: one more as
    long as it explains more than a free number costs."""
    def __init__(self, sky, clock):
        # A back reference to sky keeps the whole table alive after the
        # last clock, including through the independent second search.
        self.sectors, self.stars = sky.sectors, sky.stars
        self.clock, self.P, self.t0, self.hours, self.weights, self.n = clock, clock.P, clock.t0, clock.hours, np.array([clock.depth]), 1
        self.edge = .1

    def layers(self, i, P, t0, hours, n, edge):
        s = self.sectors[i]
        u = (s.t-t0+P/2) % P-P/2
        if self.clock.off:
            u = u-np.array([self.clock.off.get(int(n), 0.) for n in np.rint((s.t-t0)/P)])
        near = np.abs(u) < hours/48+s.cad
        out = np.zeros((len(s.t), n))
        if near.any() and self.clock.part.get(i, 1) > 0:
            if n == 1:
                out[near, 0] = joint.trapezoid(u[near], hours/24, edge, s.cad)
            else:
                x = .5*np.sin(np.arange(n+1)/n*math.pi/2)
                for m in range(n):
                    out[near, m] = joint.trapezoid(u[near], 2*x[m+1]*hours/24, min(max((x[m+1]-x[m])/(2*x[m+1]), 1e-3), .5), s.cad)
            out *= self.clock.part.get(i, 1)
        return out

    def fit(self, left):
        c = self.clock
        curves = sorted({i for _, i, _ in c.seen})
        ready = [(i, self.stars[i], self.stars[i].solve(left[i]), self.sectors[i].cad) for i in curves]
        a, b = min(c.n), max(c.n)
        def times(x):
            days = self.hours/24
            P = c.P+(x[1]-x[0])*days/max(b-a, 1)
            return P, c.t0+x[0]*days-a*(P-c.P)
        def cost(x):
            if max(abs(x[0]), abs(x[1])) > .75 or abs(x[2]) > .5 or not .02 < x[3] <= .5:
                return 0.
            G = B = 0.
            for i, S, q, cad in ready:
                u, v = waved.comb_of(S, q, *times(x), self.hours*math.exp(x[2]), x[3], cad)
                B, G = B+u, G+v
            return -.5*B*B/G if B > 0 and G > 0 else 0.
        first = [0., 0., 0., self.edge]
        got = minimize(cost, first, method="Nelder-Mead", options=dict(initial_simplex=[first, [.1, 0, 0, .1], [0, .1, 0, .1], [0, 0, .1, .1], [0, 0, .05, .3]], maxiter=200, xatol=.002, fatol=.05))
        if got.fun <= cost(first) and not c.off:
            (self.P, self.t0), self.hours, self.edge = times(got.x), self.hours*math.exp(got.x[2]), float(got.x[3])
        def solved(n, hours):
            G, B = np.zeros((n, n)), np.zeros(n)
            for i, S, q, _ in ready:
                m = self.layers(i, self.P, self.t0, hours, n, self.edge)
                if m.any():
                    B, G = B+m.T@q, G+m.T@S.solve(m)
            v, w = np.linalg.eigh(G)
            ok = v > v.max()*1e-10
            d, _ = nnls(np.sqrt(v[ok])[:, None]*w[:, ok].T, w[:, ok].T@B/np.sqrt(v[ok]))
            return float(B@d-.5*d@G@d), d
        self.n = 1
        self.gain, self.weights = solved(1, self.hours)
        best, long = self.gain, self.hours
        for n in (3, 4, 6, 8, 10) if self.gain > 200 else ():    # 20 sigma: below that no free number of the shape can gain more than the few units that it costs
            tries = [(*solved(n, long*f), long*f) for f in (1., 1.04, 1.08, 1.13, 1.2)]
            much, d, h = max(tries, key=lambda x: x[0])
            if much-best < .5*math.log(2*max(self.gain, 1))*(n-self.n):    # each more costs about half of ln(strength squared), Schwarz (1978)
                break
            best, self.n, self.weights, self.hours = much, n, d, h
        self.gain = best

    def light(self, i):
        return self.layers(i, self.P, self.t0, self.hours, self.n, self.edge)@self.weights

    def dips(self, i):
        """Each dip of this planet in a light curve by itself: (day, light that is missing)."""
        s, m = self.sectors[i], self.light(i)
        if not m.any():
            return []
        n = np.rint((s.t-self.t0)/self.P)
        return [(self.t0+k*self.P+self.clock.off.get(int(k), 0.), np.where(n == k, m, 0)) for k in np.unique(n[m != 0])]

    def touches(self, e):
        return self.clock.at(e) and e.depth > 0


# Planets come in systems. Their orbits lie near one plane, each 1.6 degrees / sqrt(2) beside it (Fabrycky et al. 2014, section 5: 1.0 to 2.2 degrees between two orbits). What is left beyond that was counted among 141,105 dwarfs of the Kepler list, in
# groups of stars that were watched alike (share/own_answers.py): it hangs on how far the periods of two neighbours are apart. With the product over all neighbours three planets come out 2.69 times as often as by chance, counted are 2.58. The product over
# every pair gives 3.61 and is wrong. For four planets this is about 2.4 times too high (share/chain.py). This is the real sky: in that list
# a planet of a dwarf has .74 further listed ones beside it on average. The made-up test skies (duel) put their planets in without any regard to the ones that are there, so an honest prior has to say too much for some false signals beside a known
# planet there. That is no reason to change it
PLANE = math.radians(1.6/math.sqrt(2))
APART = np.array([.2, .4, .7, 1, 1.5, 2, 3]), np.log([.18, 1.39, 2.93, 2.87, 1.91, 1.27, 1.01, .59])


@functools.lru_cache(100000)
def together(density, periods):
    """ln of how many times more often transiting planets with these periods come together than by chance."""
    if len(periods) < 2:
        return 0.
    x = [min(1/(4.2083*(P**2*density/1.41)**(1/3)), 1) for P in periods]
    top = min(1, min(x)+5*PLANE)
    u = (np.arange(400)+.5)/400*top    # cos i of the plane
    much = np.ones(400)
    for q in x:
        much *= ndtr((q-u)/PLANE)-ndtr((-q-u)/PLANE)
    more = APART[1][np.searchsorted(APART[0], np.diff(np.log(np.sort(periods))))].sum()
    return float(math.log(max(much.mean()*top, 1e-300))-sum(math.log(q) for q in x)+more)


# Two planets on round orbits need a distance of 2.4 (m1+m2)^(1/3) of the orbit, masses in suns (Gladman 1993), with a tenth of the Earth each, the lightest that a transit can show. In ln period that is half as much again
CLOSE = 1.5*2.4*(2*.1*3.003e-6)**(1/3)


def side_by_side(c, d):
    """Can two signals belong to one star? Two planets need orbits that are apart (CLOSE). The one exception is one and the same period: the two eclipses of a pair of stars. Those cannot be at the same time, for one star is in front then and the other one half
    an orbit later."""
    if abs(math.log(c.P/d.P)) > CLOSE:
        return True
    if not explain.one_period(c.P, d.P):
        return False
    # The closest time in a sorted row is one of the two neighbours.
    a, b = c.times(), np.sort(d.times())
    j = np.searchsorted(b, a)
    gap = np.minimum(np.abs(a-b[np.maximum(j-1, 0)]), np.abs(a-b[np.minimum(j, len(b)-1)]))
    return gap.min() > (c.hours+d.hours)/48    # at no orbit that was seen: their periods can differ a little, and then they meet later


class Family:
    """The clocks that explain the same dips."""
    def __init__(self, sky, clocks):
        self.clocks = sorted(clocks, key=lambda c: -c.lnW)
        self.best = self.clocks[0]
        a = np.array([c.lnW for c in self.clocks])
        self.lnW = float(np.logaddexp.reduce(a))
        self.share = np.exp(a-self.lnW)

    def __repr__(self):
        return f"[{self.best!r}{f', {self.share[0]:.2f} of {len(self.clocks)} periods' if len(self.clocks) > 1 else ''}]"


class Clock:
    def __init__(self, sky, out, less):
        self.lnW, self.P, self.t0, self.j, self.depth, self.error, self.value = float(out[0]-less), float(out[1]), float(out[2]), int(out[3]), float(out[4]), int(out[5]), float(out[6])
        self.of = sky.token
        self.hours, self.off = float(sky.hours[self.j]), {}    # off: by how much each dip comes late, swinging()
        self.place(sky)

    def place(self, sky):
        """Its places in the table, and which events it explains."""
        self.seen = sky.orbits(self.P, self.t0, self.j, self.off)
        self.n = np.array([n for n, _, _ in self.seen])
        self.share = 0.
        q = np.array([q for _, _, q in self.seen], int)
        self.places = np.unique(np.clip(np.concatenate([q-1, q, q+1]), 0, len(sky.b)-1))    # with their neighbours, for the last digit of the day can round either way
        quiet = decide_plain.quiet(sky, self.j, q) if C is None else C.quiet_of(ctypes.byref(sky.T), self.j, len(q), np.ascontiguousarray(q, np.int64).ctypes)
        still = np.where(sky.id[q] < 0, quiet, 1)
        self.b, self.G = (x[q].astype(float)*still for x in (sky.b, sky.G))
        curve, mine = {}, []    # for each light curve: what the clock explains, b and G of what no visible event has, of all, and what the events cost as nothing
        for (_, i, q), b, G in zip(self.seen, self.b, self.G):
            v, x, own = sky.id[q], self.depth, curve.setdefault(i, np.zeros(6))
            much, none = x*b-.5*x*x*G, 0.    # as in decide.c
            if v >= 0:
                if b > 0:
                    loud, z = 1+(blur(self.error, 1-G/sky.full[self.j, i])*x)**2*G, max(sky.top[v], b*b/G)
                    much = .5*z-.5*(z-b*b/G+(b/G-x)**2*G)/loud-.5*math.log(loud)
                    if much > sky.lone[v]:
                        mine.append((int(v), i))
                else:
                    much = min(0, much)
                none = np.logaddexp(0, sky.lone[v])
                much = np.logaddexp(min(much, sky.lone[v]+30), sky.lone[v])-none
            own += much, b*(v < 0), G*(v < 0), b, G, none
        self.gone, self.part, self.volume = {}, {}, 0.    # light curves that show only a share of the depth: ln of what that is worth, and the share
        for i, (much, b, G, all_b, all_G, none) in curve.items():
            free, whole = shallow(self.depth, b, G), shallow(self.depth, all_b, all_G)-none if none else -math.inf    # the visible dips came once, or they are shallow too
            if GONE+np.logaddexp(free, whole) > much+WHOLE:
                if whole > free:
                    b, G = all_b, all_G
                self.gone[i], self.part[i] = float(GONE+np.logaddexp(free, whole)), min(max(b/G/self.depth, 0.), 1.) if G > 0 else 0.
                self.volume += self.gone[i]-self.part[i]*self.depth*b+.5*(self.part[i]*self.depth)**2*G+none*(whole > free)    # what is left without the light that this share explains: in a set another clock can have that
        self.events = {v for v, i in mine if i not in self.gone}
        self.days = [sky.events[v].day for v in self.events]

    def times(self):
        return self.t0+self.n*self.P+np.array([self.off.get(int(n), 0.) for n in self.n])

    def at(self, e):
        """Does this event lie at a time of the clock, and is it explained by it?"""
        n = round((e.day-self.t0)/self.P)
        x = e.day-self.t0-n*self.P-self.off.get(n, 0.)
        return abs(x) < max(self.hours, e.hours)/48 and any(abs(e.day-d) < max(self.hours, e.hours)/48 for d in self.days)

    def __repr__(self):
        return f"{self.P:.5f} d, {self.hours:.1f} h, {1e6*self.depth:.0f} ppm, {len(self.seen)} places, {len(self.events)} events, ln W {self.lnW:.1f} (value {self.value:.1f})"


def next_round(sky, stars, pool, now):
    """Exact inputs of adopt, better_waves, search and further for this star.
    A clock with individual timing offsets can fail same() against its own
    linear ephemeris forever. Detect a cycle only if the entire next
    calculation would repeat, including learned noise and cached residuals.
    The grid is rebuilt, and token numbers only distinguish old from new.
    Serialize in memory for a byte comparison, never load a pickle."""
    def clock(c):
        return {k: v for k, v in vars(c).items() if k != "of"}
    # Preserve identity between the selected clocks and the candidate pool.
    clocks = {id(c): clock(c) for c in [*pool, *now]}
    return pickle.dumps((stars, sky.waves, [s.p for s in sky.stars], sky.learnt,
                         sky.before, sky.hills, sky.events, sky.rate,
                         [clocks[id(c)] for c in pool], [clocks[id(c)] for c in now]),
                        protocol=5)


def explanations(light, say=lambda text: None):
    """The likely explanations of the light: (sky, [(ln W, families)]). The best set of clocks is taken out of the light with its true shapes, the star gets the waves with which the whole weight is largest, what was hidden is looked for, and all is
    weighed again. This ends when the best set is one that was out of the light before, with the same waves: the last one as a rule, or an earlier one if a signal that is as likely as not comes and goes."""
    sky = Sky(light, say)
    dips = lambda c: sorted(round(x, 1) for x in c.days)
    alike = lambda c, d: sky.same(c.P, c.t0, d) or bool(c.days) and dips(c) == dips(d)    # other periods for the same dips are one family, and to go from one to the other is no other explanation
    pool, sets, stars, tried = sky.pool(), [(0., ())], [[]], []
    history, states = set(), {}
    while True:
        old = [q.clock for q in sky.known]
        # A new comparison target could still end the next trip around a
        # cycle. Forget all saved states whenever the set of inputs to
        # alike() grows. Duplicate targets cannot affect its existential test.
        target = pickle.dumps((len(stars), [(c.P, c.t0, c.hours, c.n, c.off, c.days) for c in old]), protocol=5)
        if target not in history:
            tried.append((len(stars), old))
            history.add(target)
            states.clear()
        if pool:
            sets = sky.best_sets(pool)
            late = [x for x in (swinging(sky, f.best) for f in sets[0][1] if not f.best.off) if x]
            if late:
                pool += late
                sets = sky.best_sets(pool)
        now = [f.best for f in sets[0][1]]
        say(f"  {len(pool)} clocks, best: {sets[0][0]:.1f} {' + '.join(map(repr, sets[0][1]))}")
        if any(n == len(stars) and len(old) == len(now) and all(any(alike(c, d) for d in old) for c in now) for n, old in tried):
            return sky, sets
        state = next_round(sky, stars, pool, now)
        if state in states:
            say(f"  identical search state after {len(states)-states[state]} round(s)")
            return sky, sets
        states[state] = len(states)
        sky.adopt(now, search=False)
        waves, kept = sky.better_waves()
        if waves in stars:
            sky.search()
        else:    # another star: all is done again with it
            say(f"  waves of {[round(1/f, 4) for f, _ in waves]} d beside {len(kept)} planets")
            stars.append(waves)
            sky = sky.with_waves(waves, kept)
        pool = further(sky, pool)


def further(sky, pool):
    """The clocks to be asked beside the known planets: new ones in the light without all of these, and for the dips of each planet those that could have its place, in the light without the others. So each is weighed as it would stand in the explanation."""
    known = sorted({round(float(q.P), 4) for q in sky.known})    # beside known planets a further one is more likely than alone
    more = np.array([max([together(sky.density, tuple(sorted((*k, float(p)))))-together(sky.density, tuple(k)) for k in [known, *([x] for x in known)]]+[0.]) if known else 0. for p in np.exp(LOGP)])
    sky.boost = np.max([more, np.r_[more[1:], 0], np.r_[0, more[:-1]]], 0)
    touch = lambda c, q: any(abs(a-b) < max(c.hours, q.hours)/48 for a in c.days for b in q.clock.days)
    new, left = [], [c for c in pool if not c.off and not any(c is q.clock for q in sky.known)]
    for k, q in enumerate(sky.known):
        light = sky.beside_planets([i for i in range(len(sky.known)) if i != k])
        if q.clock.off:
            cost, q.clock = q.clock.value-q.clock.lnW, copy.copy(q.clock)
            q.clock.of = light.token
            q.clock.place(light)
            q.clock.value = light.bare_value(q.clock)
            q.clock.lnW = q.clock.value-cost
        else:    # its exact times, and the clock that it had: a clock is found from more than one side, and the best place counts
            some = [light.needle(q.P, q.t0, int(np.argmin(np.abs(np.log(light.hours/q.hours))))), light.needle(q.clock.P, q.clock.t0, q.clock.j)]
            q.clock = max((c for c in some if c), key=lambda c: c.lnW, default=q.clock)
        new += light.rivals(q)[1:]+[light.needle(c.P, c.t0, c.j) for c in left if touch(c, q)]
    light = sky.beside_planets(range(len(sky.known)))
    new += light.pool()+[light.needle(c.P, c.t0, c.j) for c in left if not any(touch(c, q) for q in sky.known)]
    out = [q.clock for q in sky.known]
    for c in sorted((c for c in new if c and c.lnW > sky.least(c.P)), key=lambda c: -c.lnW):
        if not any(sky.same(c.P, c.t0, o) for o in out):
            out.append(c)
    return sorted(out, key=lambda c: -c.lnW)


# ---------------------------------------------------------------- dips that come early and late

# Holczer et al. (2016), 2,271 candidates with eight clean times and more (share/own_ttv.py): 46 per cent have a spread beyond the errors. Among those the spread is .00026, .00086, .0026, .0049 and .013 of the period at 16, 50, 84, 95 and 99 per cent, and .029 at most
SWING = np.array([.0003, .0009, .0026, .0065, .013, .028]), .46*np.array([.25, .35, .28, .08, .03, .01])


def swinging(sky, c):
    """The same planet with dips that come early and late, as another one pulls on it, if that is likelier than a strict clock: each dip has its own place, drawn from a normal law around the clock, and is integrated over it, and so is the width of the law."""
    if len(c.seen) < 4:
        return None
    beside = [i for i, q in enumerate(sky.known) if not explain.one_period(q.P, c.P)]
    s = sky.beside_planets(beside) if beside else sky    # the dips of other planets would pull these to their side
    def look(P, t0, spread):
        first, many = math.floor((s.start[s.many > 0].min()-t0)/P)-1, math.ceil(sky.light.span/P)+4
        late = np.full(many, math.nan)
        if C is None:
            score = decide_plain.swing(s, P, t0, c.j, spread, c.depth, c.error, first, late)
        else:
            score = C.swing(ctypes.byref(s.T), P, t0, c.j, spread, c.depth, c.error, first, many, late.ctypes)
        return score, {first+k: float(late[k]) for k in np.flatnonzero(np.isfinite(late))}
    strict = max(s.clocks([c.P], [c.t0], [c.j])[0][0], look(c.P, c.t0, float(s.step[c.j].max())/2/c.P)[0])    # weighed in the same way with half a step of the table: a strict clock whose dips fall between two places is not one that swings
    alike = np.array([e.day for e in sky.events if e.weight > 0 and (e.depth-c.depth)**2/(1/e.weight+2*SHAPE.max()**2*c.depth**2) < -2*CUT and .5 < e.hours/c.hours < 2])    # of the same depth, as far as can be told
    found = []
    for spread, share in zip(*SWING):
        if spread*c.P < c.hours/24/16:    # less than a step of the table
            continue
        tries, mine = [(c.P, c.t0)], []
        if len(alike) > len(c.events)+1 and spread*c.P > c.hours/48:    # the dips can fall beside a strict clock, and there are more like these than it takes: at which period do most of them lie within the spread?
            P = np.arange(.98*c.P, 1.02*c.P, spread*c.P**2/np.ptp(alike)/2)
            n = math.ceil(2/spread)    # how many dips lie in each half a spread of the phase, and from there how well all fit a clock through the middle of it. What lies four spreads away counts nothing
            many = np.bincount((np.arange(len(P))[:, None]*n+((alike/P[:, None]) % 1*n).astype(int) % n).ravel(), minlength=len(P)*n).reshape(len(P), n)
            score = sum(np.roll(many, k, 1)*(np.logaddexp(-.5*(k/2)**2, -8)+8) for k in range(-min(8, (n-1)//2), min(8, (n-1)//2)+1))
            a, k = np.unravel_index(np.argmax(score), score.shape)
            day = (k+.5)/n*P[a]
            tries.append((float(P[a]), float(day-round((day-c.t0)/P[a])*P[a])))
        for P, t0 in tries:
            much, late = look(P, t0, spread)
            before = -math.inf
            while much > before:    # the clock is laid through the places of its dips, as long as that explains more
                before = much
                mine.append((much+math.log(share), P, t0, late))
                if len(late) > 2:
                    n = np.array(sorted(late))
                    slope, level = np.polyfit(n, [late[k] for k in n], 1)
                    P, t0 = P+float(slope), t0+float(level)
                    much, late = look(P, t0, spread)
        found.append(max(mine, key=lambda x: x[0]))
    much = np.logaddexp.reduce([x[0] for x in found]) if found else -math.inf
    if much <= strict+math.log(1-sum(SWING[1])):
        return None
    out = copy.copy(c)
    (_, out.P, out.t0, out.off), out.lnW = max(found, key=lambda x: x[0]), much-math.log(1-sum(SWING[1]))-(c.value-c.lnW)
    out.place(s)
    out.value = s.bare_value(out)
    return out


# ---------------------------------------------------------------- waves

# 56 of 198 real stars have a wave with a period beside their other changes (share/waves.jsonl): how many between these periods (days), and amplitudes from 14.5 to 14,000 ppm, taken as even in the logarithm (three times as many steps change nothing, tried on 3 stars). Below 0.2 days nobody counted: taken as often there,
# for the same step in the logarithm, as from 0.2 to 0.5. A wave so fast is worth hundreds in ln W or it is no danger, so nothing hangs on this one
WAVES = np.array([.05, .2, .5, 1, 3, 7, 14]), np.array([12*math.log(4)/math.log(2.5), 12, 8, 9, 8, 19])/198
WAVE_SIZES = np.geomspace(1.5e-5, 1.4e-2, 16)


def wave_prior(f, much):
    """ln of how likely a star has a wave in one step 1/(8 much) of the frequency and in one step of WAVE_SIZES. much: the longest light curve, in days."""
    k = np.clip(np.searchsorted(WAVES[0], 1/f)-1, 0, len(WAVES[1])-1)
    return np.log(WAVES[1][k]/np.log(WAVES[0][k+1]/WAVES[0][k])/(8*much*f)/(len(WAVE_SIZES)-1))


# ---------------------------------------------------------------- the answer

def missing(sky, c):
    """(the light curves that do not show the dips of this clock, or far shallower than the others: [(light curve, depth, error)]; how likely it is a planet for all that). A light curve can show less of a real planet (GONE). Beside that stands
    something that is in no list, 1 in 148, that comes and goes and nobody knows how often: every share is as likely, and the integral over it is k! (n-k)!/(n+1)! for k of n light curves."""
    if not c.gone:    # then such a thing is as rare for this signal as for any other, and that is what "settled" leaves open
        return [], 1.
    sums = {i: tuple(float(sum(x for (_, k, _), x in zip(c.seen, y) if k == i)) for y in (c.b, c.G)) for i in {i for _, i, _ in c.seen}}
    k, n = len(c.gone), sum(i in c.gone or .5*c.depth**2*G > -GONE-shallow(c.depth, 0., G) for i, (_, G) in sums.items())    # those that could tell
    other = math.log(SURE)+math.lgamma(k+1)+math.lgamma(n-k+1)-math.lgamma(n+2)
    return [(sky.sectors[i].name, sums[i][0]/sums[i][1], sums[i][1]**-.5) for i in sorted(c.gone)], 1/(1+math.exp(min(other-sum(c.gone.values())-(n-k)*WHOLE, 700)))


def other_maker(light, sky, P, t0, hours, depth):
    """Where two makers corrected the same pixels each in its own way (K2SFF beside EVEREST), a dip that only one of them has was made by the correction: [(light curve, depth, error)]."""
    other, out = light.beside(), []
    for s in other.sectors if other else ():
        mine = next((i for i, x in enumerate(sky.sectors) if x.name == s.name), None)
        if mine is None:
            continue
        m = joint.trapezoid((s.t-t0+P/2) % P-P/2, hours/24, min(.08, 1/hours), s.cad)
        if not m.any():
            continue
        y = 1-s.y/np.median(s.y)
        S = joint.Star(s.t, joint.learned(s.t, y-sky.model[mine]-sum((e.depth*sky.shape(e) for e in sky.events if e.curve == mine and not e.taken), np.zeros(len(y))) if len(y) == len(sky.y[mine]) else y, s.white))
        G = float(m@S.solve(m))
        d = float(m@S.solve(y))/G
        if G*((d-depth)**2-d*d) > explain.VERY_STRONG:
            out.append((f"{s.name} as K2SFF has it", d, G**-.5))
    return out


def one_answer(sky, c, d):
    """Two clocks whose dips the light cannot tell apart: the same orbits at the same times, wherever a dip of theirs would have been seen."""
    say = [n for (n, i, q), G in zip(c.seen, c.G) if c.depth**2*G > 1 and i not in c.gone]
    if not say:
        return False
    t = c.t0+np.array([min(say), max(say)])*c.P
    n = np.rint((t-d.t0)/d.P)
    return n[1]-n[0] == max(say)-min(say) and np.abs(t-d.t0-n*d.P).max() < max(c.hours, d.hours)/48


def star(light, listed, say=lambda text: None):
    """The explanation of the whole star, as explain.star gives it. `listed`: {name: [(period, epoch, hours), ...]}. {name: result}, with new1, new2 ... for what no list has. The lists only give names: the light is searched without them."""
    sky, sets = explanations(light, say)
    sky.sets.clear()
    w = np.array([x[0] for x in sets])
    p = np.exp(w-np.logaddexp.reduce(w))
    clocks, inside = {}, []    # every clock that is in any likely explanation: [clock, probability that it is there]
    for (_, some), much in zip(sets, p):
        inside.append({id(c): float(share) for f in some for c, share in zip(f.clocks, f.share)})
        for f in some:
            for c, share in zip(f.clocks, f.share):
                clocks.setdefault(id(c), [c, 0.])[1] += much*share
    def without(some):
        """How likely none of these is there, as a sum of small numbers: 1 less a probability near 1 would be rounded."""
        ids = {id(c) for c in some}
        return float(sum(much*(sum(v for k, v in own.items() if k in kin and k not in ids) if (kin := {id(c) for f in some_ for c in f.clocks if any(id(d) in ids for d in f.clocks)}) else 1.) for (_, some_), much, own in zip(sets, p, inside)))
    def once(day, hours):
        """How likely the dip of this day came once: the share of all explanations in which no clock has it."""
        out = 0.
        for (_, some), much in zip(sets, p):
            for f in some:
                much *= 1-min(sum(share for c, share in zip(f.clocks, f.share) if any(abs(d-day) < hours/48 for d in c.days)), 1.)
            out += float(much)
        return out
    def replaces(d, c):
        """Is d there instead of c? Two periods of one family are never there together, two signals of their own as often as chance has it."""
        there = lambda c: sum(much*own.get(id(c), 0) for much, own in zip(p, inside))
        both = sum(much*own.get(id(c), 0)*own.get(id(d), 0) for much, own, (_, some) in zip(p, inside, sets) if not any(any(x is c for x in f.clocks) and any(x is d for x in f.clocks) for f in some))
        return both < .5*there(c)*there(d)
    likely = [x for x in clocks.values() if x[1] > EPS]
    near = light.near
    known, light.known = light.known, ()
    def old(P, t0, hours, off={}):
        return explain.Clock(light, P, t0, near(hours), (), tuple(sorted(off.items())))
    got = []
    def days(c):
        return np.array(sorted(c.times()))
    def meet(c, d):
        """Do they claim the same dips?"""
        if c.days and d.days:
            return bool((np.abs(np.subtract.outer(c.days, d.days)) < max(c.hours, d.hours)/48).any())
        t = days(c)
        x = np.abs((t-d.t0+d.P/2) % d.P-d.P/2) < max(c.hours, d.hours)/48
        return bool(x.sum() > .5*len(t))
    for f in sorted(sets[0][1], key=lambda f: -f.lnW):
        c = f.best
        twins = [x for x in likely if x[0] is not c and one_answer(sky, c, x[0]) and not any(x[0] is g.best for g in sets[0][1])]    # one period with its error
        there = min(clocks[id(c)][1]+sum(x[1] for x in twins), 1.)
        others = sorted((x for x in likely if x[0] is not c and not any(x is y for y in twins) and x[1] > EPS*there and meet(x[0], c) and replaces(x[0], c) and not any(x[0] is g.best for g in sets[0][1])), key=lambda x: -x[1])
        exact = next((q for q in sky.known if q.clock is c), None)
        crowd = sum(explain.one_period(c.P, g.best.P) for g in sets[0][1]) > 2    # two planets do not share an orbit, and a pair of stars has two eclipses. Three signals and more with one period are the star itself, or something that is not in the list
        gone, planet = missing(sky, c)
        against = other_maker(light, sky, c.P, c.t0, exact.hours if exact else c.hours, float(exact.weights.sum()) if exact else c.depth)+gone*(planet < .5)
        end = "not explained" if against or crowd else "settled" if there*planet > 1-SURE else "open"
        got.append(dict(clock=c, end=end, others=[x[0] for x in others], against=against, sure=there*planet, error=without([c]+[x[0] for x in twins])+there*(1-planet), chances=[x[1]*planet for x in others]))
    for e in sorted(sky.events, key=lambda e: -e.gain):    # what came once in the best explanation. In other likely ones it may belong to a planet
        if e.taken or e.depth < 0 or min(e.gain, .5*e.depth**2*e.weight) < explain.VERY_STRONG/2 or any(e in x.get("dips", ()) for x in got):
            continue
        its = sorted((x for x in likely if x[1] > EPS and any(abs(day-e.day) < max(x[0].hours, e.hours)/48 for day in x[0].days) and not any(x[0] is g["clock"] for g in got)), key=lambda x: -x[1])
        if its and any(its[0][0] is o for x in got for o in x["others"]):    # another dip of a signal that is told already
            continue
        if sum(x[1] for x in its) > SURE:
            c = its[0][0]
            got.append(dict(clock=c, end="open", others=[x[0] for x in its[1:]], against=[], sure=its[0][1], error=1-its[0][1], chances=[x[1] for x in its[1:]], dips=[o for o in sky.events if np.abs(c.times()-o.day).min() < max(c.hours, o.hours)/48]))
        else:
            against = other_maker(light, sky, 2*light.span+1, e.day, e.hours, e.depth)
            got.append(dict(clock=None, event=e, end="not explained" if against else "one dip", others=[], against=against, sure=1/(1+math.exp(-min(e.gain, 700))), error=1/(1+math.exp(min(e.gain, 700))), chances=[]))
    for x in got:    # Two dips leave every whole part of the time between them. In pool() are only those that can matter for the best explanation, here all that are not 148 times less likely than the one that is named
        c = x["clock"]
        if x["end"] != "open" or c is None or c.off:
            continue
        its = sorted(sky.where[v, c.j] for v in c.events if sky.events[v].depth > 0)
        if not 1 < len(its) < 4:
            continue
        P = (its[1]-its[0])/np.arange(1, int((its[1]-its[0])/seek.PLAN["periods_days"][0])+1)
        j = np.full(len(P), c.j)
        for k in np.flatnonzero(sum(sky.rough(P, np.full(len(P), its[0]), j)*np.array([[1], [OFF]])) > c.lnW+CUT):
            d = sky.needle(P[k], its[0], c.j)
            if d and c.lnW+CUT < d.lnW <= c.lnW and all(abs(d.P/o.P-1) > .01 for o in [c, *x["others"]]):
                x["others"].append(d)
                x["chances"].append(x["sure"]*math.exp(d.lnW-c.lnW))
    for x in got:    # and what is told as open says of each of its dips how likely it came once
        x["once"] = [(day, once(day, x["clock"].hours)) for day in x["clock"].days] if x["end"] == "open" else []
    for f, size in sky.waves:
        got.append(dict(clock=types.SimpleNamespace(P=1/f, t0=light.zero, hours=12/f, value=0., depth=size, off={}), end="a wave", others=[], against=[], sure=1., error=0., chances=[]))
    return told(light, sky, got, listed, old, likely)


def told(light, sky, got, listed, old, likely):
    """Names: which signal does each entry of a list mean (explain.names)."""
    out = []
    for x in got:
        if x["clock"] is not None:
            c = x["clock"]
            exact = next((q for q in sky.known if q.clock is c), None)
            P, t0, hours, value, depth = (exact.P, exact.t0, exact.hours, max(c.value, exact.gain), float(exact.weights.sum())) if exact else (c.P, c.t0, c.hours, c.value, c.depth)
        else:
            e = x["event"]
            P, t0, hours, value, depth = 2*light.span+1, e.day, e.hours, .5*e.depth**2*e.weight, e.depth
        k = old(P, t0, hours, x["clock"].off if x["clock"] is not None else {})
        k.fine, k.long, k.much = (P, t0), hours, 2*value
        out.append(dict(clock=k, period=P, epoch=t0, hours=k.hours, sigma=math.sqrt(max(2*value, 0)), depth_ppm=1e6*depth, dips=len(k.n), path=[], against=x["against"], others=[old(o.P, o.t0, o.hours) for o in x["others"]], end=x["end"], sure=x["sure"], error=x["error"], chances=x["chances"], once=x.get("once", [])))
    listed = {n: [(p, t, light.near(h)) for p, t, h in rows] for n, rows in listed.items()}
    some = [i for i, x in enumerate(out) if x["end"] != "a wave"]    # an entry of a list means a planet or a dip, never a wave of the star
    mine, said = explain.names(light, [out[i] for i in some], listed)
    mine = {n: some[i] for n, i in mine.items()}
    answer, given = {}, {}
    empty = lambda n: max((explain.Clock(light, *row).fitted() for row in listed[n]), key=lambda c: c.much)
    def nothing(n):
        """Not in the best explanation. In other likely ones it may be, and its chance is told (TOI-6284.04: .07)."""
        c = empty(n)
        there = min(sum(much for d, much in likely if c.like(old(d.P, d.t0, d.hours, d.off))), 1.)
        return dict(clock=c, period=c.period, epoch=c.epoch, hours=c.hours, sigma=c.much**.5, depth_ppm=1e6*c.depth, dips=len(c.n), path=[], against=[], others=[], end="not seen", sure=there, error=1-there, chances=[])
    for n in sorted(listed, key=lambda n: (-said.get(n, 0), n)):
        if n not in mine or mine[n] in given and said[n] < 3:
            answer[n] = nothing(n)
        elif mine[n] in given:
            answer[n] = dict(out[mine[n]], end=f"same as {given[mine[n]]}")
        else:
            given[mine[n]] = n
            answer[n] = out[mine[n]]
    for k, i in enumerate((i for i in range(len(out)) if i not in given), 1):
        x = out[i]
        first = next((given.get(j, "another new one") for j, y in enumerate(out) if j != i and y["sigma"] > x["sigma"] and x["dips"] > 1 and y["dips"] > 1 and explain.one_period(x["period"], y["period"])), None)
        answer[f"new{k}"] = dict(x, end=f"second dips of {first}") if first else x
    return answer
