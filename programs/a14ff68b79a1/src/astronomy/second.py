"""A second opinion on the periods of a star: another program, by other rules, asked blind on the same light. tools/explain asks it, and honest.py says what it is worth.

This is explain.py as it was before decide.py decided (commit 8af3eb8, "version A" of the exams), word for word where the two differ, without its way to read lists. One explanation for all signals together, one score for every question, moves that only
propose, and an end when no move is better. The score of an explanation is twice the logarithm of its likelihood ratio against a star without the signal. Another explanation takes its place if the evidence for it is very strong on the scale of Kass and
Raftery (1995, section 3.2): 2 ln B above 10. All the N alternatives of a move had the same chance beforehand, so 2 ln N is taken off. It states no chances. It made other mistakes than decide.py: of the wrong periods that decide.py settled in the exams it
settled none (period_law.json has the count), and that is its use here. So nothing in it may be mended without counting that again."""
import copy
import heapq
import math
from itertools import combinations

import numpy as np
from scipy.optimize import minimize, nnls
from scipy.special import erfcinv

import explain
import fast
import joint
import measure
import seek
from explain import FITS, KIN, RARE, STEPS, VERY_STRONG, beside_dip, comes_again, dip_shape, folds, of_one_kind, one_period, price


class Light(explain.Light):
    def __init__(self, sectors, density, pool):
        super().__init__(sectors, density, pool)
        self.ways, self.places = 1e7, 1e4    # of the clocks that a blind search of this light tries (tried), how many go through a given dip, and at how many places a dip can be. left_over() and single_dips() count them

    def near(self, hours):
        """A clock here has the length that it is given."""
        return hours

    def bare(self, i, p):
        """-2 ln L of light curve i as it came, with nothing but a star like this."""
        if ("bare", i, p) not in self.kept:
            s = self.sectors[i]
            self.kept["bare", i, p] = joint.Star(s.t, p).misfit(1-s.y/np.median(s.y))
        return self.kept["bare", i, p]

    def misfit(self, i, hidden):
        """-2 ln L of light curve i without these signals, with the star as it is known now."""
        now = self.without(hidden)[i]
        return self.star(i).misfit(1-now.y/np.median(self.sectors[i].y))


class Clock(explain.Clock):
    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self.over, self.edge = 0., .15    # how much speaks against a planet's dip being so long: what the light loses with a shorter one, and how rare such orbits are

    def plain(self):
        """The square of the strength of all dips together with one depth."""
        return max(float((self.v*self.w).sum()), 0.)**2/float(self.w.sum()) if len(self.n) else 0.

    def proof(self):
        """What has to pay for the search. From three dips on it is what no glitch explains. One dip, or two that are alike, can always be glitches, so nothing is said but that they are alike: both have to stand by themselves, and what they explain
        together pays."""
        if len(self.n) < 2:
            return self.much
        if len(self.n) == 2:
            return self.much if float((np.maximum(self.v, 0)**2*self.w).min()) > price(self.light.places) else 0.
        return self.score

    def key(self, wide):
        """What Light has to know to take it out."""
        P, t = self.fine
        return (round(P, 7), round(t, 5), wide, *((self.off,) if self.off else ()))


def tuned(c):
    """The same clock with its exact period and day: all dips at once, with the edges that a dip has (a trapezoid, spread over the exposure), beside the star. A box that is shorter than the dip slides about in it and loses nothing, so a period
    that drifts by an hour looks as good as the right one. Taken out with that, TOI-4634 kept the edges of a planet of 1.6085 days, and out of them came three more. Moved are the first dip, the last one, the length and the edges."""
    if not len(c.n):
        return c
    key = "fine", c.period, c.epoch, c.hours, c.off, c.hidden, c.light.known
    if key not in c.light.kept:
        some, now = [], c.light.without(c.hidden)
        for i in np.unique(c.s):
            star, s = c.light.star(i), now[i]
            some.append((star, s.cad, star.solve(1-s.y/np.median(s.y))))
        low, many = float(c.n.min()), max(float(np.ptp(c.n)), 1.)
        places = [beside_dip(star.t, c.period, c.epoch, c.off)[0] for star, _, _ in some] if c.off else ()
        def clock(x):
            days = c.hours/24
            if c.off:
                return c.period, c.epoch
            if len(c.n) == 1:
                return c.period, c.epoch+x[0]*days
            return c.period+(x[1]-x[0])*days/many, c.epoch+x[0]*days-low*(x[1]-x[0])*days/many
        def cost(x):
            if max(abs(x[0]), abs(x[1])) > .75 or abs(x[2]) > .7 or not .02 < x[3] <= .5:
                return 0.
            if c.off:    # each dip has its own place already, swing(). They share their length and edges
                rows = [(joint.trapezoid(days, c.hours/24*math.exp(x[2]), x[3], cad), star, q) for (star, cad, q), days in zip(some, places)]
                b, G = (sum(float(m@z) for m, _, z in rows), sum(float(m@star.solve(m)) for m, star, _ in rows))
            else:
                b, G = map(sum, zip(*(joint.comb_of(star, q, *clock(x), c.hours*math.exp(x[2]), x[3], cad) for star, cad, q in some)))
            return -b*b/G if b > 0 and G > 0 else 0.
        first = [0., 0., .1, .15]
        got = minimize(cost, first, method="Nelder-Mead", options=dict(initial_simplex=[first, [.2, 0, .1, .15], [0, .2, .1, .15], [0, 0, .4, .15], [0, 0, .1, .35]], maxiter=150, xatol=.003, fatol=.1))
        off = c.off
        for _ in range(2 if c.off else 0):    # each of the swinging dips is put to its best place with the shape that all have, and then the shape is asked again
            old, off, step = off, [], c.hours/24/STEPS
            for n, d in old:
                at, best = c.epoch+n*c.period+d, (0., d)
                for star, cad, q in some:
                    if star.t[0]-1 < at < star.t[-1]+1:
                        more = np.linspace(-1, 1, 8*STEPS*4+1)*step
                        b, G = joint.dips_of(star, None, at+more, c.hours*math.exp(got.x[2]), got.x[3], cad, solved=q)
                        z = np.where((G > 0) & (b > 0), b*b/np.where(G > 0, G, 1), 0)
                        i = int(z.argmax())
                        best = max(best, (float(z[i]), d+float(more[i])))
                off.append((n, best[1]))
            off = tuple(off)
            places = [beside_dip(star.t, c.period, c.epoch, off)[0] for star, _, _ in some]
            got = minimize(cost, got.x, method="Nelder-Mead", options=dict(maxiter=80, xatol=.003, fatol=.1))
        long, over, full = c.hours*math.exp(got.x[2]), 0., seek.length(c.period, c.light.density)
        if long > full and len(c.n) > 1 and not c.off:    # long dips are rare, and the length has an error. What do the light and the orbit say together, at the length that suits both best?
            for part in np.linspace(math.log(full/c.hours), got.x[2], 6):
                share = seek.as_long(c.period, c.light.density, c.hours*math.exp(part))
                if share:
                    fit = got if part == got.x[2] else minimize(lambda x: cost([x[0], x[1], part, x[2]]), [got.x[0], got.x[1], got.x[3]], method="Nelder-Mead", options=dict(maxiter=80, xatol=.01, fatol=.2))
                    over = min(over or math.inf, fit.fun-got.fun-2*math.log(share))
            over = over or math.inf
        c.light.kept[key] = (*clock(got.x), long, over, float(got.x[3]), off) if got.fun < cost(first) or c.off else (*c.fine, c.hours, 0., first[3], off)
    c = copy.copy(c)
    *c.fine, c.long, c.over, c.edge, c.off = c.light.kept[key]
    return c


def width(c):
    """How long is the dip altogether, with its edges, in hours? Looked at with the shortest box, from the middle outwards, until the light beside it is no longer darker than chance makes it. What is taken out for another signal has to
    be all of the dip: what stays of a deep one looks like a planet of the same period."""
    box, (period, epoch) = c.light.hours[0], c.fine
    ends = []
    for way in (-1, 1):
        far = c.hours/2
        while far < min(c.period/4, .1*c.light.span)*24 and far < 3*c.light.hours[-1] and Clock(c.light, period, epoch+way*(far+box/4)/24, box, c.hidden, c.off).much > price(STEPS*c.hours/box):
            far += box/4
        ends.append(far)
    return round(2*max(ends)+box/2, 2)


def shift(c):
    """Every period and day near this one. How near: as long as the number of orbits between the first and the last light stays the same, and in any case as long as the dips stay in step inside the longest sector,
    for more than that no sector can say by itself."""
    k, v, w, _ = c.light.table(c.hours, c.hidden)
    if len(k) < 12 or c.light.span < 2*c.period:    # with fewer than two orbits, another period is only another pair of dips, and long_orbits and ratio look at those
        return "shift", [], 0
    even = k % 2 == 0    # in steps of half a length, as the blind search. The fit does the rest
    k, v, w = k[even]//2, v[even], w[even]
    step, orbits = 2*c.hours/24/STEPS, max(c.light.span/c.period, 1.)
    turns = max(float(s.t[-1]-s.t[0]) for s in c.light.sectors)/c.period
    wide = min(max(c.period/2/orbits, c.hours/24/turns if turns >= 1 else 0), c.period/4)
    many = 2*math.ceil(wide*orbits/step)+1
    if orbits > 8:    # many orbits share their sums, few do not
        both = np.zeros(int(k[-1])+1, np.complex64)
        both[k.astype(int)] = (v+1j)*w/w.max()
        some = [p for p in range(int((c.period-wide)/step), math.ceil((c.period+wide)/step)+1) if p > 3]
        rows = [x for part in c.light.pool(folds, [(both, x, 40) for x in np.array_split(some, max(1, len(some)//16))]) for x in part[0] if abs(x[1]*step-c.period) <= wide]
    else:
        periods = c.period+np.linspace(-wide, wide, many)
        vw = v*w
        got = np.concatenate(c.light.pool(fast.peaks if fast.on else seek.fold, [(k, vw, w, x, step) for x in np.array_split(periods, max(1, many//200))]))
        rows = [(float(z), float(p/step), float(at)+.5) for z, p, at in zip(got[:, 0], periods, got[:, 1])]
    if not rows:
        return "shift", [], 0
    out = []
    for z, p, at in sorted(rows, reverse=True):    # the best ones, each only once
        new = c.at(p*step, c.light.zero+at*step)
        if not any(new.like(x) for x in out):
            out.append(new.fitted())
        if len(out) == 6 or z**2 < .5*max(rows)[0]**2:
            break
    return "shift", out, many*c.period/step


def ratio(c):
    """All other clocks for the same dips. Every whole part of the period; every multiple of it, as long as two dips are left; and if a few dips carry most of the strength, every whole part of the time between the first and the last
    of these: 768 days between two dips are 26 orbits of 29.6 days, or 20 of 38.4. No planet goes round so fast that its dip lasts longer than the pi-th part of the orbit, for then it would be inside of its star."""
    # A multi-year period can have tens of thousands of divisors, each
    # with thousands of dips. Evaluate every clock, but keep its arrays
    # only while it could still enter the existing sorted(...)[:40].
    # Earlier clocks win ties, including at the boundary.
    out, looked, fast = [], 0, math.pi*c.hours/24
    def offer(x):
        item = x.score, -looked, x
        if len(out) < 40:
            heapq.heappush(out, item)
        else:
            heapq.heappushpop(out, item)
    for m in range(2, int(c.period/fast)+1):
        looked += 1
        offer(c.at(c.period/m, c.epoch))
    for k in range(2, len(c.n)//2+1):
        phase = c.n % k
        top, low = np.bincount(phase, c.v*c.w, k), np.bincount(phase, c.w, k)
        z = np.where((low > 0) & (np.bincount(phase, minlength=k) > 1), top/np.sqrt(np.where(low > 0, low, 1)), 0)
        looked += k
        j = int(z.argmax())
        if z[j]**2 > .5*c.score:
            offer(c.at(k*c.period, c.epoch+j*c.period))
    order = np.argsort(-(c.w*c.v*np.abs(c.v)))
    enough = 1+int(np.searchsorted(np.cumsum((c.w*c.v*np.abs(c.v))[order]), .5*c.score)) if c.score else 9
    some = np.sort(c.times()[order[:max(enough, 2)]])
    if enough <= 3 and len(some) > 1:
        apart = some[-1]-some[0]
        for m in range(1, int(apart/fast)+1):
            if abs(apart/m/c.period-1) > 1e-6:
                looked += 1
                x = c.at(apart/m, some[0])
                if x.score > .5*c.score:
                    offer(x)
    return "ratio", [x.fitted() for _, _, x in sorted(out, reverse=True)], looked


def length(c):
    """Every length of the search, at the same times."""
    return "length", [c.at(c.period, c.epoch, h).fitted() for h in c.light.hours if abs(math.log(h/c.hours)) > .1], len(c.light.hours)


def swing(c):
    """Dips that come early and late, as another planet pulls on this one. From one orbit to the next a dip may move by up to half its length against the clock, and among all such rows of dips the most likely one is taken: the quasiperiodic
    search of Carter & Agol (2013, sections 2 and 3). Each dip had its choice of places, and each choice is paid for. (the clock with these dips, or None, and the price)"""
    k, v, w, _ = c.light.table(c.hours, c.hidden)
    step = c.hours/24/STEPS
    if c.off or not comes_again(c):
        return None, 0.
    most = int(min(c.period/8, 3*c.hours/24)/step)    # and never farther than three lengths, or it would be another planet's
    x, n = beside_dip(c.light.zero+k*step, c.period, c.epoch)
    j = np.rint(x/step).astype(int)
    near = np.abs(j) <= most
    orbits, row = np.unique(n[near], return_inverse=True)
    if len(orbits) < 3 or most < 1:
        return None, 0.
    vw, ww = np.zeros((2, len(orbits), 2*most+1))
    vw[row, j[near]+most], ww[row, j[near]+most] = (v*w)[near], w[near]
    depth, best = c.depth, None
    apart = np.r_[0, np.diff(orbits)]
    reach = np.minimum(apart*(STEPS//2 or 1), 2*most)
    cost = VERY_STRONG+2*(math.log(2*min(STEPS//2 or 1, most)+1)+sum(math.log(min(2*r+1, 2*most+1)) for r in reach[1:]))
    offsets = np.arange(2*most+1)
    windows = {r: offsets[:, None]+np.arange(2*r+1)-r for r in np.unique(reach[1:])}
    # Extra slot for all forbidden transitions. argmax retains the first tie.
    for r, indices in windows.items():
        indices[(indices < 0) | (indices >= len(offsets))] = len(offsets)
    previous = np.empty(len(offsets)+1)
    previous[-1] = -np.inf
    for _ in range(3):    # the depth and the places depend on each other
        gain, back, sum_ = 2*depth*vw-depth**2*ww, [], None
        for i in range(len(orbits)):
            if sum_ is None:
                sum_ = gain[i].copy()
                continue
            previous[:-1] = sum_
            wide = previous[windows[reach[i]]]
            at = wide.argmax(1)
            back.append(at+offsets-reach[i])
            sum_ = wide[offsets, at]+gain[i]
        path = [int(sum_.argmax())]
        for b in reversed(back):
            path.append(int(b[path[-1]]))
        path = np.array(path[::-1])
        rows = np.arange(len(orbits))
        total = ww[rows, path].sum()
        if not total or (depth := float(vw[rows, path].sum()/total)) <= 0:
            return None, cost
        best = path-most
    return sharper(Clock(c.light, c.period, c.epoch, c.hours, c.hidden, tuple((int(a), float(b*step)) for a, b in zip(orbits, best)))), cost


def line_errors(x, flux, shape, shifts):
    """The degree-one polyfit for each shift has the same scaled design.
    Keep the single-column least-squares calls: a multi-column solve can
    round differently. Sum each row in the original point order."""
    design = np.vander(x+0., 2)
    scale = np.sqrt((design*design).sum(axis=0))
    design /= scale
    rcond = len(x)*np.finfo(x.dtype).eps
    y = flux+np.interp(x-shifts[:, None], *shape, left=0., right=0.)
    slope, level = (np.array([np.linalg.lstsq(design, row+0., rcond)[0] for row in y])/scale).T
    return ((y-(x*slope[:, None]+level[:, None]))**2).sum(axis=1)


def sharper(c):
    """The place of each dip to a tenth of a step, with the shape that all of them have together. That is a fit and no other explanation. Else the edges of a deep planet would stay in the light and look like another one."""
    sectors, step = c.light.without(c.hidden), c.hours/24/STEPS
    for _ in range(2):
        off, shape = dict(c.off), dip_shape(sectors, c.period, c.epoch, 1.5*c.hours, c.off)
        for s in sectors:
            x, n = beside_dip(s.t, c.period, c.epoch, c.off)
            for m in np.unique(n[np.abs(x) < c.hours/48]):
                i = np.flatnonzero((n == m) & (np.abs(x) < 2*c.hours/24))
                if m not in off or len(i) < 6:
                    continue
                shifts = np.linspace(-1, 1, 21)
                left = line_errors(x[i], s.y[i], shape, shifts*step)
                off[m] = off[m]+float(shifts[int(np.argmin(left))])*step
        c = Clock(c.light, c.period, c.epoch, c.hours, c.hidden, tuple(sorted((int(a), float(b)) for a, b in off.items())))
    return c


def single_dips(light, hidden, way=1):
    """The dips that stand out alone, whatever orbit they belong to: [(strength squared, day, hours, depth, weight)], the strongest first, and how many places were looked at. With way=-1 the brightenings. A planet with an orbit of years
    shows one of them, or two."""
    rows, looked = [], 0
    for hours in light.hours:
        k, v, w, _ = light.table(hours, hidden)
        looked += len(k)/STEPS
        v = way*v
        z = np.where(v > 0, v*v*w, 0)
        for i in np.argsort(-z)[:200]:
            rows.append((float(z[i]), light.zero+k[i]*hours/24/STEPS, hours, float(v[i]), float(w[i])))
    out = []
    for x in sorted(rows, reverse=True):
        if x[0] > price(looked)/3 and all(abs(x[1]-y[1]) > (x[2]+y[2])/48 for y in out):    # a third: three of them together are then strong enough
            out.append(x)
    light.places = max(looked, 1.)
    if way < 0:    # beside a dip the light swings up, as far as the line reaches that is drawn under it, for the dip pulls that line down. Such a brightening says nothing about noise
        dips = single_dips(light, hidden)[0]
        out = [x for x in out if not any(y[0] > x[0] and abs(x[1]-y[1]) < ((measure.WIDE+.5)*x[2]+y[2]/2)/24 for y in dips)]
    return out[:60], looked


def proven_dips(light, hidden=()):
    """The single dips that need no company to be believed: [(day, hours, depth)], the strongest first. What the star does is learned from the same light, and a star that was learned with a long dip in it takes the dip for one of its own swings:
    18.5 sigma of TOI-1446 were 9 so. So the star is learned again without each dip that may be one, and the dip is believed if star and dip together explain this light curve so much better that the search is paid for. Each one that is
    proven stays out while the next one is looked for, for the light beside a deep dip and the star are both different without it."""
    known, out, vain = light.known, [], []
    fresh = lambda x, some: all(abs(x[1]-y[0]) > (x[2]+y[1])/48 for y in some)
    while len(out) < 60:
        light.known = hidden
        dips, places = single_dips(light, hidden)
        best = None
        for much, day, hours, depth, _ in [x for x in dips if fresh(x, out) and fresh(x, vain)][:4]:
            i = next(i for i, s in enumerate(light.sectors) if s.t[0]-s.cad <= day <= s.t[-1]+s.cad and (np.abs(s.t-day) < hours/48).any())
            light.known = hidden
            before, first = light.misfit(i, hidden), hidden+(alone_key(light, day, hours, hidden),)
            light.known = first
            gain = before-light.misfit(i, first)
            if gain > price(places):
                best = day, hours, depth, first
                break
            vain.append((day, hours))
        if not best:
            break
        out.append(best[:3])
        hidden, vain = best[3], []
    light.known = known
    return out


def clear_dips(light):
    """The proven dips of the light as it came."""
    if "clear" not in light.kept:
        light.kept["clear"] = proven_dips(light)
    return light.kept["clear"]


def alone_key(light, day, hours, hidden):
    """What Light has to know to take out one dip: a period so long that no second one falls into the light."""
    P = 2*light.span+1
    return round(P, 7), round(day, 5), width(Clock(light, P, day, hours, hidden))


def long_orbits(light, hidden):
    """Clocks out of single dips. Two dips that are equally deep and long may belong to one planet, and its period is the time between them or a whole part of that: Clock tells which parts the light allows, and if it allows
    several, they are all named. One dip alone gives no period. It stands there as a planet that passed once. ([(period, epoch, hours, price)], how many were looked at)"""
    def pairs(some):
        for i, a in enumerate(some):
            for b in some[:i]:
                apart = (a[3]-b[3])**2/(1/a[4]+1/b[4]+(a[3]**2+b[3]**2)/(2*STEPS)**2)    # chi-square of one depth for both. The place is known to half a step, so the depth of a deep dip is not known better than that (Light.loose)
                if apart < VERY_STRONG and abs(math.log(a[2]/b[2])) < .5 and abs(a[1]-b[1]) > 1:
                    yield a[0]+b[0], abs(a[1]-b[1]), min(a[1], b[1]), max(a, b)[2]
    (some, looked), (up, _) = (single_dips(light, hidden, way) for way in (1, -1))
    two, most = sorted(pairs(some), reverse=True), max((x[0] for x in pairs(up)), default=0.)
    looked += len(some)**2/2
    one = max(price(looked), up[0][0] if up else 0.)
    alone = [(2*light.span+1, a[1], a[2], one) for a in some if a[0] > one]    # a period so long that no second one can fall into the light
    return alone+[(*x[1:], max(price(looked), most)) for x in two[:24]], looked


def rows_of_dips(light, hidden):
    """Clocks on which at least three of the dips lie that stand out alone: [(period, epoch, hours, price)]. Here a period is every whole part of the time between two dips that are alike, if a third one comes at its times. Of all periods with
    the same dips the longest one has the fewest places where nothing is. First come those that have a dip at most of their places. A quick one passes through many deep dips by chance, and through many more places with none: sorted by what
    they touch, the true 33.15 days of TOI-7103 came after 200 such. Which one is right is then said by the light itself, with all its places (together)."""
    some, _ = single_dips(light, hidden)
    if len(some) < 3:
        return []
    z, t, h, v, _ = (np.array(x) for x in zip(*some))
    looked, best, watched = 0, {}, sum(len(s.t)*s.cad for s in light.sectors)
    for i in range(len(some)):
        like = (.5 < v/v[i]) & (v/v[i] < 2)    # as deep. How long a dip looks hangs on the noise too: 1.6 hours in a restless sector and 4.2 in a quiet one, for the same planet
        for j in np.flatnonzero(like & (t > t[i]+1)):
            wide = max(h[i], h[j])/24
            p = (t[j]-t[i])/np.arange(1, int((t[j]-t[i])/(math.pi*wide))+1)
            looked += len(p)
            off = (t-t[i])[None]/p[:, None]
            there = (np.abs(off-np.rint(off))*p[:, None] < wide/2) & like
            fair = np.flatnonzero((there.sum(1) > 2) & (there.sum(1)*p > .1*watched))
            if len(fair):
                for a in fair[np.unique(there[fair], axis=0, return_index=True)[1]]:
                    key = there[a].tobytes()
                    if key not in best or p[a] > best[key][1]*1.001:
                        best[key] = min(1., there[a].sum()*p[a]/watched)*float(z[there[a]].sum()), float(p[a]), float(t[i]), {float(h[i]), float(h[j])}
    kept = []
    for x in sorted(best.values(), key=lambda x: -x[0]):
        if all(abs(x[1]/y[1]-1) > .0005 for y in kept):
            kept.append(x)
        if len(kept) == 200:
            break
    got = [c for x in kept for long in x[3] if comes_again(c := Clock(light, *x[1:3], long, hidden).fitted()) and not against(c)]
    return [(c.period, c.epoch, c.hours, price(looked)) for c in sorted(got, key=lambda c: -c.score)[:12]]


def shared_out(light, got):
    """Whose is which dip? If all dips of a planet can be seen one by one, and other dips are there too, they may belong together in another way: 33.15 days and 74.54 days came out as 99.46 and 25.41, out of the same six dips. No step
    from the one answer to the other is better than where it starts, for both planets have to change at once. So the dips are pooled, every clock through two of them is listed, and the best set of up to three clocks is chosen as a whole.
    A dip may lie on two clocks, for planets add up, and it may stay alone, for the price of a dip. The pool is what the light has beside the planets of many shallow dips.

    (the signals that stay, [(clocks of a set as (period, day, hours, price), the dips on none of those with three)], the best first)"""
    clear = clear_dips(light)
    def visible(c):
        some = c.times()[c.v > c.depth/2]
        return len(c.n) < 3 or all(any(abs(t-day) < (c.hours+h)/48 for day, h, _ in clear) for t in some)
    stay = [x for x in got if not visible(x["clock"])]
    hidden, known = tuple(x["clock"].key(x["wide"]) for x in stay), light.known
    light.known = hidden
    dips = proven_dips(light, hidden)
    if len(dips) < 4:    # three on one clock and one beside it: with fewer there is nothing to exchange
        light.known = known
        return stay, []
    day, hours, _ = (np.array(x) for x in zip(*dips))
    tables = {}
    for h in set(hours):
        k, v, w, _ = light.table(h, hidden)
        tables[h] = np.zeros((2, int(light.span/(h/24/STEPS))+3))
        tables[h][:, k.astype(int)] = v, w
    light.known = known
    place = lambda t, h: np.rint((t-light.zero)/(h/24/STEPS)).astype(int)
    seen = {}    # what each dip is with each length, at its best place: depth and weight. Two dips are alike or not only if both were measured with one length
    for h, table in tables.items():
        at = np.clip(place(day, h)[:, None]+np.arange(-STEPS//2, STEPS//2+1), 0, table.shape[1]-1)
        some = table[:, at]
        i = (some[0]*np.sqrt(some[1])).argmax(1)
        v, w = some[:, np.arange(len(day)), i]
        seen[h] = v, np.where(w > 0, 1/(1/np.maximum(w, 1e-9)+(v/(2*STEPS))**2), 0.)    # the place is known to half a step, so the depth of a deep dip is not known better than that
    loud = np.max([np.maximum(v, 0)**2*w for v, w in seen.values()], 0)
    def entry(P, start, h):
        """(gain alone, period, day, hours, which dips lie on it, weight and strength of the places on it where no dip is: they speak against it)"""
        x = (day-start)/P
        on = np.abs(x-np.rint(x))*P < np.maximum(h, hours)/48
        times = start+P*np.arange(math.ceil((light.zero-start)/P), math.floor((light.zero+light.span-start)/P)+1)
        at = place(times[np.abs(times[:, None]-day[on]).min(1, initial=math.inf) > h/24], h)
        low, up = tables[h][1, at].sum(), (tables[h][0, at]*tables[h][1, at]).sum()
        v, w = seen[h]
        d = max(((w*v)[on].sum()+up)/max(w[on].sum()+low, 1e-9), 0.)
        return d**2*(w[on].sum()+low), P, float(start), h, on, low, up
    clocks, looked, watched = {}, 0, sum(len(s.t)*s.cad for s in light.sectors)
    for i in range(len(day)):
        for j in np.flatnonzero((day > day[i]+1) & (np.abs(np.log(hours/hours[i])) < 1)):
            h = hours[max(i, j, key=lambda x: loud[x])]
            P = (day[j]-day[i])/np.arange(1, int((day[j]-day[i])/max(seek.PLAN["periods_days"][0], math.pi*h/24))+1)
            looked += len(P)
            x = (day-day[i])/P[:, None]
            on = np.abs(x-np.rint(x))*P[:, None] < np.maximum(h, hours)/48
            fair = np.flatnonzero(on.sum(1)*P > .1*watched)    # with dips at fewer than a tenth of its places no clock comes through the next question
            first = fair[np.unique(on[fair], axis=0, return_index=True)[1]] if len(fair) else []    # of all periods with the same dips the longest one: it has the fewest places without a dip
            for m in first:
                c = entry(P[m], day[i], h)
                if c[0] > .25*loud[c[4]].sum():
                    clocks.setdefault(c[4].tobytes(), []).append(c)
    one, each = price(light.places), price(looked)+2*math.log(FITS)
    def gain(some):
        """2 ln L that these clocks and lone dips explain, with one depth for each clock, less what each of them costs."""
        on, low, up = np.stack([c[4] for c in some], 1).astype(float), np.array([c[5] for c in some]), np.array([c[6] for c in some])
        first = max(range(len(some)), key=lambda i: some[i][0])
        whose = np.where(on[:, first] > 0, first, on.argmax(1))    # with whose length a dip is measured: that of its clock, and of the stronger one if it lies on two
        v, w = (np.array([seen[some[i][3]][q][j] for j, i in enumerate(whose)]) for q in (0, 1))
        inside, soft, alone = on.any(1), np.sqrt(low+1e-9*max(w.max(), 1)), np.maximum(loud-one, 0)
        for _ in range(4):
            q = np.sqrt(w*inside)
            d, _ = nnls(np.vstack([q[:, None]*on, np.diag(soft)]), np.concatenate([q*v, up/soft]))
            much = w*(2*v*(on@d)-(on@d)**2)
            now = on.any(1) & (much > alone)
            if (now == inside).all():
                break
            inside = now
        return float(much[inside].sum()+2*(d*up).sum()-(low*d*d).sum()+alone[~inside].sum()-each*len(some)), tuple((on[:, i].astype(bool) & inside).tobytes() for i in range(len(some))), inside
    best = [max(x, key=lambda c: c[0]) for x in clocks.values()]    # one clock for each group of dips: rest() asks for the other periods of the same dips
    best = sorted(best, key=lambda c: -c[0])[:60]
    def kin(c, d):
        """One period, or a simple part or multiple of it, as well as their dips can tell: that is one planet told in two ways, or a pair of stars, and no exchange of dips between two planets."""
        blur = max(max(x[3]/24/np.ptp(day[x[4]]) for x in (c, d)), 1/2150)
        return any(abs(c[1]*b/(d[1]*a)-1) < blur for a, b in KIN)
    pairs = [(c, d) for c, d in combinations(best, 2) if not kin(c, d)]
    own = lambda some: all((c[4] & ~np.any([d[4] for d in some if d is not c], 0)).sum() > 1 for c in some)    # two dips at least that no other clock of the set has, or it only mends the depths of another one
    sets = [(*gain(some), some) for some in [*((c,) for c in best), *filter(own, pairs)]]
    sets += [(*gain((*some, c)), (*some, c)) for *_, some in sorted(sets, key=lambda x: -x[0])[:10] if len(some) == 2 for c in best if all(c is not x and not kin(c, x) for x in some) and own((*some, c))]
    now = [entry(c.period, c.epoch, min(set(hours), key=lambda h: abs(math.log(h/c.hours)))) for c in (x["clock"] for x in got if visible(x["clock"])) if len(c.n) > 1]
    now = [c for c in now if c[4].any()]
    now, whose, _ = gain(now) if now else (-math.inf, (), None)    # what the answer that is there explains of these dips
    many = lambda whose: frozenset(on for on in whose if np.frombuffer(on, bool).sum() > 2)
    out, tried = [], {many(whose)}
    for much, whose, inside, some in sorted(sets, key=lambda x: -x[0]):
        if much < now-VERY_STRONG:
            break
        lie = [np.frombuffer(on, bool) for on in whose]
        if any((on & ~np.any([x for x in lie if x is not on], 0)).sum() < 2 for on in lie if len(lie) > 1):    # the same, of the dips that it explains and not only passes
            continue
        often = [c for c, on in zip(some, whose) if np.frombuffer(on, bool).sum() > 2]    # what came once or twice gets its turn at the end, as always
        group = many(whose)
        if often and group not in tried:
            tried.add(group)
            on = np.any([c[4] for c in often], 0)
            out.append(([(*c[1:4], each) for c in often], [x for x, there in zip(dips, on) if not there]))
        if len(out) == 3:
            break
    return stay, out


def left_over(light, hidden, aside=()):
    """The blind search in the light without all signals that are known by now: every period, every day, every length that suits the star, in steps of half a length. ([(period, epoch, hours, price)], how many were tried).
    The other moves go one step from where they stand, and a list that is wrong in two ways lies behind a place that is worse. Folding goes up to the period of which three dips are to be expected in this light. Slower
    planets show themselves by their single dips (long_orbits). `aside`: single dips that are left out here, for any period through a deep one looks well.

    The price of a find is that of everything that was tried, as if the noise were well behaved, or, if that is more, what the same search finds in the same light upside down. No planet makes a star brighter, so that is what the
    noise of this star can do (Thompson et al. 2018, section 2.3.2). A single flash that stands out alone is an event of its own, as a single dip is. It is left out here, for it says nothing about what noise can do again and
    again: one of 13 sigma hid 15 dips of TOI-173, with 7.8 sigma together."""
    watched = sum(len(s.t)*s.cad for s in light.sectors)
    flashes, places = single_dips(light, hidden, -1)
    dips = [(day, hours) for much, day, hours, _, _ in single_dips(light, hidden)[0] if much > price(places)]    # a dip that can be seen alone proposes its clocks by itself, with the others of its kind (rows_of_dips, long_orbits)
    flashes = [(day, hours) for much, day, hours, _, _ in flashes if much > price(places)]+dips+[x[:2] for x in aside]
    low, high, found, tried, ways, up = seek.PLAN["periods_days"][0], watched/3, [], 0, 0, 0.
    for hours in light.hours:
        k, v, w, _ = light.table(hours, hidden)
        even, step = k % 2 == 0, hours/24/2
        k, v, w = k[even].astype(int)//2, v[even], w[even]
        some = np.arange(max(6, int(low/step)), max(7, int(high/step)+1))
        short, long = seek.usual_lengths(some*step, light.density, RARE)
        some = some[(hours >= short) & (hours <= long)]
        if len(k) < 12 or not len(some):
            continue
        both = np.zeros(k[-1]+1, np.complex64)
        both[k] = (v+1j)*w/w.max()    # small numbers, for they have seven digits
        for day, long in flashes:
            a, b = ((day+way*(long+hours)/48-light.zero)/step for way in (-1, 1))
            both[max(0, math.floor(a)):max(0, math.ceil(b)+1)] = 0
        tried += float(len(both)*len(some))
        ways += float((len(both)/some).sum())
        parts, kept = light.pool(folds, [(both, x, 3) for x in np.array_split(some, min(len(some), 32))]), []
        rows, up = sorted((x for part, _ in parts for x in part), reverse=True), max(up, *(float(u*math.sqrt(w.max())) for _, u in parts))
        for z, p, at in rows:
            if all(abs(p*step/q-1) > .002 for _, q, _, _ in kept):
                kept.append((z, p*step, light.zero+at*step, hours))
            if len(kept) == 6:
                break
        found += kept
    light.tried, light.ways = max(tried, 1.), max(ways, 1.)
    return [(*x[1:], max(price(tried), up**2)) for x in sorted(found, reverse=True)], tried


MOVES = shift, ratio, length


def two_kinds(slow, fast):
    """The faster clock sees more dips. Are they of one depth? If the dips between those of the slower one are clearly of another depth, they are something else: the second eclipse of a pair of stars, not the planet
    again. The two depths are one more explanation of the same light."""
    ratio_ = round(slow.period/fast.period)
    if ratio_ < 2:
        return False
    on = np.abs((fast.times()-slow.epoch+slow.period/2) % slow.period-slow.period/2) < fast.hours/48
    if on.all() or not on.any():
        return False
    (a, one), (b, two) = (((fast.v[x]*fast.w[x]).sum()/fast.w[x].sum(), fast.w[x].sum()) for x in (on, ~on))
    blur = fast.depth/(2*STEPS)    # a dip lies up to half a step beside the box, and the box loses that part of it. Without this, the two halves of a planet with 150 sigma were two kinds
    return (a-b)**2/(1/one+1/two+blur**2) > price(ratio_)


def rest(c, hints=(), dear=1, say=lambda text: None, only=lambda x: True):
    """Moves until none is better. `hints`: clocks that the blind search has, and `dear`, how many it looked at. `only`: which clocks may be proposed. (clock, the moves that were made, the other clocks that explain the light as well)"""
    path, seen, paid = [], [], 1    # paid: among how many the clock was chosen where we stand. The list chose one
    while True:
        best, rivals = None, []
        for move in (*MOVES, lambda c: ("anywhere", [x for h in hints if len((x := c.at(*h[:3]).fitted()).n) > 0], dear)):
            what, some, looked = move(c)
            for x in filter(only, some):
                if x.score > 0 and x.like(c) and what != "length":
                    if x.plain() > c.plain() and x.score > c.score-VERY_STRONG:    # the same dips, a better fit. Among the same dips it is asked what fits the light, and not what is no glitch: that has an upper end for each dip, and deep ones reach it with any length
                        c = x
                    continue
                gain = (x.plain()-c.plain() if x.score > c.score-VERY_STRONG else 0.) if what == "length" else x.score-c.score    # and it stays a planet: a long box catches the dips of others, and explains much with them
                if what == "ratio" and x.period < c.period and two_kinds(c, x):
                    continue
                if not of_one_kind(c, x):    # other dips. They are a signal of their own, and take nothing from this one
                    continue
                if gain > price(looked) and (best is None or gain-price(looked) > best[0]):
                    best = gain-price(looked), what, x, looked
                elif what != "length" and not any(x.like(y) for y, _ in rivals):    # another word about the same dips
                    rivals.append((x, math.exp(min(gain, 100)/2)*(1 if what == "ratio" else paid/max(looked, 1))))    # other periods for the same dips had the same chance as this one: a list has it from the same dips
        if best is None or any(best[2].like(x) and best[2].hours == x.hours for x in seen):
            rivals = [(x, much) for x, much in rivals if not x.like(c)]
            free, cost = swing(c)
            cost += c.score/(2*STEPS)**2    # a dip that stands half a step beside its true place has lost this share, and that is no swing
            if free and free.score-c.score > cost:
                say(f"swing: {c.period:.6f} d ({c.score:.0f}), its dips early and late ({free.score:.0f})")
                path.append(dict(move="swing", from_period=c.period, to_period=c.period, from_hours=c.hours, to_hours=c.hours, gain=free.score-c.score, looked=math.exp(min((cost-VERY_STRONG)/2, 300))))
                rivals = [(x, much*math.exp(max((c.score-free.score+cost)/2, -300))) for x, much in rivals]    # they have only dips that come on time
                c = free
            open_ = sum(much for _, much in rivals) > math.exp(-VERY_STRONG/2)    # all of them together: a hundred periods that fit as well leave the first one little, though none of them is likely by itself
            return c, path, [x for x, much in sorted(rivals, key=lambda y: -y[1]) if much > math.exp(-VERY_STRONG/2)/len(rivals)] if open_ else []
        seen.append(c)
        say(f"{best[1]}: {c.period:.6f} d ({c.score:.0f}) to {best[2].period:.6f} d ({best[2].score:.0f})")
        path.append(dict(move=best[1], from_period=c.period, to_period=best[2].period, from_hours=c.hours, to_hours=best[2].hours, gain=best[2].score-c.score, looked=best[3]))
        c, paid = best[2], paid*max(best[3], 1)


def against(c):
    """The sectors that say, by very strong evidence, that no dip is there where the answer has one, and the second maker of a light curve, if it has no such dip: [(sector, depth, error)]."""
    out, all_ = [], np.unique(c.s)
    for s in all_:
        v, w = c.v[c.s == s], c.w[c.s == s]
        low = w.sum()
        d = (v*w).sum()/low
        if low*((d-c.depth)**2-d**2) > price(len(all_)):
            out.append((c.light.sectors[s].name, float(d), float(low**-.5)))
    other = c.light.beside()
    if other:    # what the star does is in the light of both makers. In one hour of campaign 18, EVEREST has K2-181 fall by 11 per cent and K2SFF has it steady
        it = Clock(other, c.period, c.epoch, c.hours, c.hidden, c.off)
        for s in np.unique(it.s):
            name = other.sectors[s].name
            i, j = np.array([c.light.sectors[x].name == name for x in c.s], bool), it.s == s
            if not i.any():
                continue
            here, low = (c.v[i]*c.w[i]).sum()/c.w[i].sum(), it.w[j].sum()
            d = (it.v[j]*it.w[j]).sum()/low
            if here > 0 and low*((d-here)**2-d**2) > price(len(all_)):
                out.append((f"{name} as K2SFF has it", float(d), float(low**-.5)))
    return out


def beside(c, d):
    """By how many hours the dips of c come beside those of d, which has the same period."""
    return 24*float(np.min(np.abs((c.times()-d.epoch+d.period/2) % d.period-d.period/2))) if len(c.n) else math.inf


def rest_of(c, got):
    """Is it the edge of a signal that is known already? The same period or a simple ratio of it, and less than 2.5 lengths away (Thompson et al. 2018, appendix A.3.6; their periods match within one in
    2,150, and two planets near such a ratio do not keep it so well with their dips together). Two planets do not share an orbit. And of what came once
    or twice, each dip stands alone: beside another such dip it is one dip with it."""
    def edge(d, wide):
        near = 2.5*max(c.hours, d.hours, wide)    # wide: the length with the edges, as it was measured
        if len(c.n) < 3 and len(d.n) < 3:
            return bool((24*np.abs(c.times()[:, None]-d.times()) < near).any())
        return len(c.n) > 1 and len(d.n) > 1 and any(one_period(c.period*b, d.period*a) for a, b in seek.KIN) and beside(c, d) < near
    return any(edge(x["clock"], x["wide"]) for x in got)


def wave(c):
    """Does the light go up as much as it goes down? MS3 of Thompson et al. (2018), equations A5 and A8: above 1 it is no transit. The strongest brightening at the same period against the dip. The light beside the dip does not
    count, as far as the line reaches that is drawn under it (or a quarter of the orbit): it swings up there because the dip pulls the line down."""
    if len(c.n) < 3:
        return 0.
    k, v, w, _ = c.light.table(c.hours, c.hidden)
    step = c.hours/24/STEPS
    at = (c.light.zero+k*step-c.epoch) % c.period
    far = np.minimum(at, c.period-at) > min((measure.WIDE+.5)*c.hours/24, c.period/4)
    bins = (at[far]/step).astype(int)
    top, low = np.bincount(bins, v[far]*w[far]), np.bincount(bins, w[far])
    up = float((-top/np.sqrt(np.where(low > 0, low, np.inf))).max()) if len(bins) else 0.
    return math.sqrt(2)*float(erfcinv(min(1., c.hours/24/c.period)))-(float((c.v*c.w).sum()/c.w.sum()**.5)-max(up, 0.))    # the plain sum, as for the brightening


def one_dip(x):
    """Is it one dip and some noise? Clock.score weighs a planet against glitches, so a period that lives from one dip has little."""
    c = x["clock"]
    return len(c.n) < 2 or c.proof() <= x["paid"]


def equation(light, clocks):
    """All dips of these clocks in one equation, beside the star as it is known now: (G, b, much), each clock with its own shape and as one column of the length 1. much: how much better this star explains the light by itself than the star that is
    learned with no signal does. One that swings fast takes a long dip for its own, and the same dip was worth 74 beside it and 303 beside a slow one. So the star is a part of the explanation, and is weighed with it.

    One after the other the clocks were weighed wrongly: a deep planet pulls the level of the star down, and when half of its dips are taken out the other half looks deeper. So two planets of 10.78 days were worth 1,200 more than the one of
    5.39 days that was there. Here the order has no meaning."""
    G, b, much, known = np.zeros((len(clocks), len(clocks))), np.zeros(len(clocks)), 0., light.known
    for i, s in enumerate(light.sectors):
        now = light.star(i).p
        light.known = ()
        first = light.star(i).p
        light.known = known
        if now != first:
            much += light.bare(i, first)-light.bare(i, now)
        if not clocks:
            continue
        m = np.stack([joint.trapezoid(beside_dip(s.t, *c.fine, c.off)[0], c.long/24, c.edge, s.cad) for c in clocks], 1)
        there = np.flatnonzero(m.any(0))
        if len(there):
            star, m = light.star(i), m[:, there]
            z = star.solve(m)
            b[there] += z.T@(1-s.y/np.median(s.y))
            G[np.ix_(there, there)] += m.T@z
    size = np.sqrt(np.maximum(np.diag(G), 0))
    size[size == 0] = 1
    return G/np.outer(size, size), b/size, much


def explained(G, b, some):
    """2 ln L that these clocks of the equation explain together, one depth for each, and none of them negative."""
    some = [i for i in some if G[i, i] > 0]
    if not some:
        return 0.
    G, b = G[np.ix_(some, some)], b[some]
    v, w = np.linalg.eigh(G)    # two clocks with the same dips are one: a depth that nothing can tell from another one gains nothing
    root = np.sqrt(np.maximum(v, 0))
    keep = root > 1e-6
    d, _ = nnls(root[keep, None]*w[:, keep].T, w[:, keep].T@b/root[keep])
    return float(2*b@d-d@G@d)


def worth(light, got):
    """How much of the light these signals explain together, with the star that belongs to them, less what each of them costs."""
    G, b, much = equation(light, [x["clock"] for x in got])
    return explained(G, b, range(len(got)))+much-sum(x["paid"] for x in got)


def unlike(light, got, only=False):
    """The proven dips on the clocks of those signals that contradict themselves: [(day, hours, depth)]. A signal that comes again does so if a sector speaks against it, if it finds no rest, or if one of its dips is clearly deeper or
    shallower than all signals together say. `only`: just the dips that are."""
    again = [x for x in got if len(x["clock"].n) > 2]
    hidden = tuple(x["clock"].key(x["wide"]) for x in got)
    on = lambda c, day, hours: np.abs(c.times()-day).min() < (c.hours+hours)/48
    dips, odd = clear_dips(light) if again else [], [x["clock"] for x in again if x.get("restless") or against(x["clock"])]
    light.known, bad = hidden, []
    for day, hours, depth in dips:
        k, v, w, _ = light.table(hours, hidden)
        i = np.flatnonzero(np.abs(light.zero+k*hours/24/STEPS-day) < hours/96)
        if len(i) and float((v[i]**2*w[i]).min()) > price(len(dips)):
            bad.append((day, hours, depth))
            odd += [x["clock"] for x in again if on(x["clock"], day, hours)]
    if only:
        return bad
    return [x for x in dips if any(on(c, *x[:2]) for c in odd)]


def build(light, clocks, say=lambda text: None):
    """The signals of the star. One way through the light decides early, and what it took first shapes all the rest. So there are several complete explanations, and the one that is worth more is the answer, in the noise of the one and in
    that of the other: with those dips set aside first that contradict their signal, for the dips of slow planets can make a quick one that has no depth right; and without each signal whose dips can all be seen one by one, for such dips
    can be shared out in more than one way. If two are worth the same, the signals that only one of them has are open."""
    key = lambda some: tuple(x["clock"].key(x["wide"]) for x in some)
    def gain(other, got):
        """By how much the other explanation is worth more, each with the star that belongs to it."""
        out = []
        for some in (got, other):
            light.known = key(some)
            out.append(worth(light, some))
        return out[1]-out[0]
    got, aside = attempt(light, clocks, say), []
    for _ in range(3):
        new = [x for x in unlike(light, got) if all(abs(x[0]-y[0]) > (x[1]+y[1])/48 for y in aside)]
        if not new:
            break
        aside += new
        say(f"{len(new)} dips are not as deep as their signals say. Once more with {len(aside)} dips set aside")
        other = attempt(light, clocks, say, aside)
        better = gain(other, got) > VERY_STRONG
        say("  that is worth more" if better else "  that is worth no more")
        got = other if better else got
    stay, sets = shared_out(light, got)
    for some, others in sets:
        light.known = key(stay)
        begin = [dict(clock=Clock(light, *c[:3], key(stay)).fitted(), path=[], others=[], paid=c[3], wide=0, blind=True) for c in some]
        if all(any(x["clock"].like(y["clock"]) for y in got) for x in begin):    # that is the answer already
            continue
        say(f"The dips shared out in another way: {' and '.join(told(x['clock']) for x in begin)}")
        other = attempt(light, clocks, say, aside+others, [dict(x) for x in stay]+begin)
        more = gain(other, got)
        say(f"  that is worth {more:.0f} more")
        if more > VERY_STRONG:
            got = other
        elif more > -VERY_STRONG:
            for y in got:
                if not any(y["clock"].like(z["clock"]) for z in other):
                    y["others"] = y["others"]+[z["clock"] for z in other if not any(z["clock"].like(w["clock"]) for w in got)]
    light.known = key(got)
    light.known = key(got)
    return got


def attempt(light, clocks, say=lambda text: None, start=(), begin=()):
    """The signals of the star: [dict(clock, path, others, paid, wide)]. `start`: dips that are set aside from the beginning, (day, hours, depth) each. `begin`: signals that
    are taken all at once before anything is searched.

    First what comes again, the strongest first. In the light that is left, the lists and the blind search both propose. What explains most of it, after its price, is taken, and then all signals so far are asked again, each in the
    light without the others. So no signal keeps a dip that belongs to a stronger one, and it does not matter who named it. Then what came once or twice, out of what is left. That can be a planet with a long orbit, or the star, or
    the telescope, and nothing in the light says which. So it never takes light from a signal that comes again, and it does not make the noise smaller: in a restless stretch each glitch that is taken out would make the next one
    stand out, without end."""
    got, asked, hints, dear, vain, aside, alone_, single = [], None, [], 1, [], [], [], {}    # vain: what was taken once, and the whole was no better for it
    light.known = ()
    def hide(but=None):
        return tuple(x["clock"].key(x["wide"]) for x in got if x is not but)
    def allowed(c):
        return comes_again(c)
    # A rejected proposal can move to a different period before it is
    # rejected. The next attempt may then ask the identical questions.
    # Replay only the pure search on a freshly fitted clock. Keep the
    # rejection, likelihood comparisons and diagnostics of every attempt.
    searches = {}
    def search(c):
        key = (c.period, c.epoch, c.hours, c.hidden, light.known, tuple(hints), dear)
        if key not in searches:
            messages = []
            searches[key] = rest(c, hints, dear, messages.append, allowed), messages
        result, messages = searches[key]
        for message in messages:
            say(message)
        return result
    def set_aside(day, hours, depth):
        if all(abs(day-k[1]) > (hours+k[2])/48 for k in alone_):
            beside_ = lone()+hide()
            k = alone_key(light, day, hours, beside_)
            alone_.append(k)
            single[k] = tuned(Clock(light, k[0], day, hours, beside_))    # its exact place, length and edges, for total()
    def lone(c=None, some=None):
        """The dips that can be seen alone, except those that come at the times of this clock. They are taken out while it is asked what comes again: a deep one lends its strength to every period that passes through it, and two that TOI-4634
        does not have, of 0.27 and 0.25 days, lived from a dip of 10 hours. A dip at the time of a clock may be its own or not, and that is weighed in together()."""
        mine = [o for o in (c, *(x["clock"] for x in (got if some is None else some))) if o is not None]    # what lies on the clock of a signal is explained by it. Taken out as a lone dip too, nothing of it was left to measure the signal's own shape with
        rows = [(o.times(), o.hours) for o in mine]
        return tuple(k for k in alone_ if all(np.abs(times-k[1]).min(initial=math.inf) > (hours+k[2])/48 for times, hours in rows))
    def seen(p, t, h):
        """The clock in the light without all other known signals and without the lone dips of others."""
        c = Clock(light, p, t, h, hide()).fitted()
        return Clock(light, c.period, c.epoch, c.hours, lone(c)+hide()).fitted()
    def taken(c, path, others):
        """What it costs to come here: every move on the way, for each had its many alternatives. But never more than the blind search asks, which could have come here too."""
        way = price(FITS)+2*sum(math.log(max(p["looked"], 1)) for p in path)
        return dict(clock=c, path=path, others=others, paid=min(way, max((x[3] for x in hints), default=math.inf)+2*math.log(FITS)), wide=width(c))
    def total(some):
        """What this explanation is worth: how much of the light its signals and the lone dips beside them explain together, less what each of them costs. A lone dip is beside them if it explains more than it costs. So one that a planet explains is
        saved, and one that only happens to come at the time of a planet and is much deeper stays."""
        known, light.known = light.known, lone(some=some)+tuple(x["clock"].key(x["wide"]) for x in some)
        G, b, much = equation(light, [x["clock"] for x in some]+[single[k] for k in alone_])
        light.known = known
        cost, n = price(light.places), len(some)
        there = list(range(n))+[n+alone_.index(k) for k in lone(some=some)]
        best = explained(G, b, there)
        for i in range(n, n+len(alone_)):    # those at the time of a signal
            if i not in there and (more := explained(G, b, there+[i])) > best+cost:
                best, there = more, there+[i]
        for i in [i for i in there if i >= n]:
            if (less := explained(G, b, [j for j in there if j != i])) >= best-cost:
                best, there = less, [j for j in there if j != i]
        return best+much-sum(x["paid"] for x in some)-(len(there)-n)*cost
    def alike(some, others):
        return all(any(x["clock"].hours == y["clock"].hours and x["clock"].like(y["clock"]) for y in others) for x in some)
    def best_of(some):
        some = [x for x in some if x["clock"].proof() > x["paid"] and not rest_of(x["clock"], got) and not any(x["clock"].like(y) for y in vain)]
        return max(some, key=lambda x: x["clock"].proof()-x["paid"], default=None)
    found = lambda some: [dict(clock=seen(p, t, h), path=[], others=[], paid=much+2*math.log(FITS), wide=0, blind=True) for p, t, h, much in some]    # it is fitted, and what is found upside down is not
    for x in [*clear_dips(light), *start]:
        set_aside(*x)
    while len(got) < 20 and len(vain) < 20:    # nobody knows a star with more than eight. It is there so that a broken light curve comes to an end
        hidden, before = lone()+hide(), list(map(dict, got))
        fresh, begin = begin, ()
        if not fresh:
            if asked is None:
                asked, (hints, dear) = hidden, left_over(light, hidden, aside)
                hints = hints+rows_of_dips(light, hide())
            some = []
            for p, t, h in clocks:
                c, path, others = rest(seen(p, t, h), only=allowed)
                some.append(taken(c, path, others))
            best = best_of([x for x in some+found(hints) if allowed(x["clock"]) and not one_dip(x) and not ((x["path"] or x.get("blind")) and against(x["clock"]))])    # nobody has listed it, and a sector says that it is not there
            if not best:
                if asked == hidden:    # nothing comes again in what is left. Perhaps a deep single dip is in the way
                    more = [x for x in proven_dips(light, hidden) if not any(abs(x[0]-a) < (x[1]+b)/48 for a, b, _ in aside)]
                    if not more:
                        # Everything that comes again is known by now, so nothing else is in the light when each one is asked whether it is a wave. A wave is no planet, unless a list says so, and it gives back the dips that it took
                        waves = [x for x in got if wave(x["clock"]) > 1 and (x["path"] or x.get("blind"))]
                        if not waves:
                            break
                        worst = min(waves, key=lambda x: x["clock"].much)
                        say(f"  {told(worst['clock'])} is a wave")
                        vain.append(worst["clock"])
                        got.remove(worst)
                        light.known = lone()+hide()
                    aside += more
                    for x in more:
                        set_aside(*x)
                asked = None    # what the search has proposed is used up, so it looks again at what is left by now
                continue
            fresh = [best]
        for x in fresh:
            x["clock"] = tuned(x["clock"])
            say(f"{told(x['clock'])}")
            x["wide"] = width(x["clock"])
        got += fresh
        light.known = lone()+hide()
        then, been = total(before), []
        for x in got:
            x.pop("restless", None)    # with one more signal known, it may find its rest
        while True:    # sweep over sweep, as long as the whole explains clearly more. So it comes to an end, whatever the light is like
            last, light.known = list(map(dict, got)), hide()
            much = total(last)
            for x in sorted(got, key=lambda x: -x["clock"].much):
                o = x["clock"]
                c, path, others = search(Clock(light, o.period, o.epoch, o.hours, lone(o)+hide(x)).fitted())
                c = tuned(c)
                x.update({**taken(c, x["path"]+path, others), **({} if x["path"]+path else dict(paid=x["paid"]))})
            for x in sorted(got, key=lambda x: x["clock"].much):    # by its moves a signal may have come to the orbit of a stronger one
                if rest_of(x["clock"], [y for y in got if y["clock"].much > x["clock"].much]):
                    say(f"  {told(x['clock'])} is the edge of a stronger one")
                    got.remove(x)
            for x in [x for x in got if x["clock"].proof() <= x["paid"] or not allowed(x["clock"]) or one_dip(x)]:    # its dips were those of another one
                say(f"  {told(x['clock'])} goes")
                got.remove(x)
            now = total(got)
            if now <= much+VERY_STRONG:
                got = got if now >= much else last
                break
            if any(alike(got, x) for x in been[:-1]) and not alike(got, last):    # it was here before and has left. Each of these answers makes the noise in which another one is better. There is no rest, and that is said
                circle = been[max(i for i, x in enumerate(been[:-1]) if alike(got, x)):]+[got]
                near = lambda c, d: c.like(d) and max(c.depth/d.depth, d.depth/c.depth) <= max(c.hours/d.hours, d.hours/c.hours)*(1+1/(2*STEPS))    # a box that is too long dilutes the dip by its length and by no more
                moved = [x for x in got if not all(any(near(x["clock"], y["clock"]) for y in some) for some in circle)]
                if not moved and all(len(some) == len(got) for some in circle):    # they are one answer, and only the length of the box goes to and fro
                    got = max(circle, key=total)
                    break
                say(f"  no rest: {', '.join(told(x['clock']) for x in moved)}")
                for x in moved or got:
                    x["restless"] = True
                break
            been.append(list(map(dict, got)))
        if total(got) <= then:    # the explanation as a whole may only get better
            say("  and the whole explains no more than before, so it is not taken")
            vain += [fresh[0]["clock"]] if len(fresh) == 1 else []
            got = before
        light.known = lone()+hide()
    loose = min((x["clock"].much for x in got if x.get("restless")), default=0.)
    if loose:    # what is weaker than a signal without rest may be what a wrong answer left over
        return [x for x in got if x["clock"].much >= loose]
    while len(got) < 20:    # what came once or twice, by the lists or by itself
        hidden, some = hide(), []
        for p, t, h in clocks:
            c = max((Clock(light, p, t, x, hidden).fitted() for x in {h, *light.hours}), key=lambda c: c.much)    # as the list has it, with any length. With other moves it would find a glitch near any wrong list
            some.append(taken(c, [dict(move="length", looked=len(light.hours))], []))
        best = best_of(some+[dict(clock=Clock(light, p, t, h, hidden).fitted(), path=[], others=[], paid=much+2*math.log(FITS), wide=0, blind=True) for p, t, h, much in long_orbits(light, hidden)[0]])
        if not best:
            break
        # Different assignments of the repeated dips can leave exactly
        # the same light for the single dips. The unrestricted search has
        # no hints or dependence on the assignment that brought us here.
        start_clock = best["clock"]
        key = "long search", start_clock.period, start_clock.epoch, start_clock.hours, start_clock.hidden, light.known
        if key not in light.kept:
            light.kept[key] = rest(start_clock)
        c, path, others = light.kept[key]
        if rest_of(c, got):    # it has moved to the edge of a known one. A dip that lies beside a gap cannot be taken out, and it was found eighteen times
            c, path, others = best["clock"], [], []
        say(f"{told(c)}, once or twice")
        x = dict(best, clock=c, path=best["path"]+path, others=others)
        if len(c.n) > 1 and one_dip(x):    # then it is that dip, and the places that are nothing stay free for others
            day = c.times()[np.argmax(c.w*c.v*np.abs(c.v))]
            x.update(clock=max((Clock(light, 2*light.span+1, day, h, hidden).fitted() for h in light.hours), key=lambda c: c.much), others=[])
        x["clock"] = tuned(x["clock"])
        got.append(dict(x, wide=width(x["clock"])))
    while True:    # what came once is known now, and each signal is asked again without it. The strongest is asked last
        light.known = hide()
        x = next((x for x in sorted(got, key=lambda x: x["clock"].much) if len(x["clock"].n) > 2 and Clock(light, x["clock"].period, x["clock"].epoch, x["clock"].hours, hide(x), x["clock"].off).fitted().proof() <= x["paid"]), None)
        if not x:
            return got
        say(f"  {told(x['clock'])} goes: without what came once it is too weak")
        got.remove(x)


def told(c):
    return f"{c.fine[0]:.6f} d, {len(c.n)} dips, {c.much**.5:.1f} sigma" if len(c.n) > 1 else f"a single dip, {c.much**.5:.1f} sigma"


def star(light):
    """What explains this light, for one who was never told of any signal: [(ending, period, clock)]."""
    out, got = [], build(light, [])
    def ending(x):
        c = x["clock"]
        return "not explained" if against(c) or x.get("restless") else "one dip" if one_dip(x) else "open" if x["others"] else "settled"
    for i, x in enumerate(got):    # what no list has must also be no wave, and no second eclipse of another signal
        c = x["clock"]
        second = any(j != i and y["clock"].much > c.much and len(c.n) > 1 and len(y["clock"].n) > 1 and one_period(c.period, y["clock"].period) for j, y in enumerate(got))
        out.append(("a wave" if wave(c) > 1 or c.over > VERY_STRONG else "second dips of another" if second else ending(x), c.fine[0], c))
    return out


def settled(sectors, density, pool):
    """What it settles in these light curves: [dict(period, epoch, hours)]."""
    return [dict(period=float(P), epoch=float(c.fine[1]), hours=float(c.hours)) for end, P, c in star(Light(sectors, density, pool)) if end == "settled"]
