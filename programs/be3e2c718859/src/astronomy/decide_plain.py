"""Period likelihoods without a compiler. The reference equations and iteration
order are those of decide.c. Work on Sky's NumPy arrays directly so a missing
library never needs a pointer into a table, even for a partially masked sky.
"""
from dataclasses import dataclass
from math import ceil, erfc, exp, log, log1p, pi, sqrt

import numpy as np

GONE = -2.91
WHOLE = log1p(-exp(GONE))
SHAPE = (.002, .005, .016, .05, .016)
PART = (.1, .1, .1, .1, .35)
SHARE = (-1.14, -1.04, -1.36, -2.67, -5)
X, W = np.polynomial.legendre.leggauss(16)
BOTTOM = -1e300


def both(a, b):
    """Sum in log space, with the same shortcut as decide.c."""
    if a <= b:
        a, b = b, a
    return a if a-b > 60 and abs(a) > 1e-9 else a+log1p(exp(b-a))


def shallow(D, b, G):
    """Integral over the share of the depth shown by a light curve."""
    u = D*sqrt(G)
    if not u > .01:
        return .75*D*b
    z = b/sqrt(G)
    top = min(max(z, 0.), u)
    slope = abs(z-top)
    far = sqrt(slope*slope+28)-slope
    lo, hi = max(top-far, 0.), min(top+far, u)
    most = z*top-.5*top*top
    y = .5*(lo+hi)+.5*(hi-lo)*X
    e = 1+(z*y-.5*y*y-most)/4096
    for _ in range(12):
        e *= e
    return most+log(1.5*(hi-lo)*np.sum(W*y*y*e)/(u*u*u))


def between(lnD, z2, first, much):
    x = np.clip((lnD-first)/.25, 0, len(much)-1.001)
    y = np.minimum(np.sqrt(z2)/.1, much.shape[1]-1.001)
    i, k = x.astype(int), y.astype(int)
    x, y = x-i, y-k
    return (1-x)*((1-y)*much[i, k]+y*much[i, k+1])+x*((1-y)*much[i+1, k]+y*much[i+1, k+1])


def touched(sky, clock, mine, j, G):
    for g, step, count, start in zip(sky.start[j], sky.step[j], sky.many[j], sky.at[j]):
        if count:
            sl = slice(start, start+count)
            t = g+step*np.arange(count)
            phase = (t-clock.t0+clock.P/2) % clock.P-clock.P/2
            G[sl][mine[sky.id[sl]] & (abs(phase) < sky.hours[j]/48+clock.hours/48)] = 0


def quiet(sky, j, places):
    """Weight at an empty place, after removing the clock's own contribution."""
    own = m = 0
    for q in places:
        if sky.free[q] < 0:
            b = float(sky.bare[q])
            own += b*b/float(sky.G[q])
            m += 1
    mean, count, scale = sky.still[j]
    n = count-2/3*m
    if n <= 0:
        return exp(-2*scale)
    e = sqrt(.5/n)
    t = (.5*log(max((count*mean-2/3*own)/n, .1))-e*e/scale)/e
    return exp(-2*e*(-1/t if t < -8 else t+exp(-.5*t*t)/(sqrt(.5*pi)*erfc(-t*sqrt(.5)))))


def off(e, less):
    return sqrt(SHAPE[e]*SHAPE[e]+PART[e]*PART[e]*less*less)


def event(b, G, top, D, soft):
    loud = 1+soft*D*D*G
    w = G/loud
    if b <= 0:
        return min(D*b-.5*D*D*G, 0.), w
    d = b/G
    z = b*d
    top = max(top, z)
    return .5*top-.5*(top-z)/loud-.5*(d-D)*(d-D)*w-.5*log(loud), w


def either(q, lone):
    if q >= lone+30:
        return lone+30
    return lone if q <= lone-30 else both(q, lone)


def grid(sky, j):
    for i, m in enumerate(sky.many[j].tolist()):
        if m:
            yield i, float(sky.start[j, i]), float(sky.step[j, i]), m, int(sky.at[j, i])


class Places:
    """One clock. Keep empty sums per curve and each visible event separately."""
    def __init__(self, sky, P, t0, j):
        self.curves, self.events = [], []
        places = []
        B = W = 0.
        for i, g, h, m, start in grid(sky, j):
            if i >= 512:    # CURVES in decide.c
                break
            x = w = 0.
            dips = []
            o = ceil((g-.5*h-t0)/P)
            end = g+(m-.5)*h
            while (t := t0+o*P) <= end:
                o += 1
                q = min(max(int((t-g)/h+.5), 0), m-1)+start
                G = float(sky.G[q])
                if G <= 0:
                    continue
                places.append(q)
                b, v = float(sky.b[q]), sky.id[q]
                if v < 0:
                    B += b
                    W += G
                    x += b
                    w += G
                elif len(self.events) < 6000:    # MOST in decide.c
                    less = max(1-G/float(sky.full[j, i]), 0.)
                    soft = [off(e, less) for e in range(5)]
                    lone = float(sky.lone[v])
                    dip = b, G, float(sky.top[v]), [f*f for f in soft], lone, both(0., lone)
                    dips.append(dip)
                    self.events.append(dip)
            if w or dips:
                self.curves.append((x, w, dips))
        s = quiet(sky, j, places)
        self.curves = [(s*x, s*w, dips) for x, w, dips in self.curves]
        self.seen, self.B, self.W = len(places), s*B, s*W

    def worth(self, D, e):
        """Score, curvature and the two weighted sums for the next depth."""
        score = curve = total = 0.
        pull, weight = self.B, self.W
        for x, w, dips in self.curves:
            value, y = D*x-.5*D*D*w, w
            B, G, none = x, w, 0.
            for b, g, top, soft, lone, nothing in dips:
                q, a = event(b, g, top, D, soft[e])
                value += either(q, lone)-nothing
                B += b
                G += g
                none += nothing
                if q > lone:
                    y += a
                    if b > 0:
                        pull += a*(b/g)
                        weight += a
            total += y
            if D*D*G > .1:
                free = .5*x*x/w if x > 0 else 0.
                all_dips = (.5*B*B/G if B > 0 else 0.)-none if dips else BOTTOM
                if value <= GONE+max(free, all_dips)+6:
                    part = shallow(D, x, w)
                    if dips:
                        part = both(part, shallow(D, B, G)-none)
                    part += GONE
                    value += WHOLE
                    if value > part:
                        curve += y
                    score += both(value, part)
                    continue
                value += WHOLE
            score += value
            curve += y
        return score, curve or total, pull, weight

    def depths(self):
        d = [b/G for b, G, *_ in self.events if b > 0]
        if len(d) > 14:
            d.sort()
            d = [d[int((i+.5)*len(d)/14)] for i in range(14)]
        B, W = self.B, self.W
        if B > 0:
            d.append(B/W)
        x = y = 0.
        for b, g, _ in self.curves:
            if b > 0 and b*b > 4*g:
                x += b
                y += g
        if 0 < y < W:
            d.append(x/y)
        for b, g, *_ in self.events:
            B += b
            W += g
        if B > 0 and self.events:
            d.append(B/W)
        return d

    def best(self, depth=None, error=0):
        """Search all starting depths with the widest shape first, or refine
        a supplied depth separately for each shape, as in best and beside."""
        if depth is None:
            shapes = (3, 0, 1, 2, 4) if self.events else (0,)
            initial, top = self.depths(), 0.
        else:
            shapes = range(5) if self.events else (0,)
            start = depth if self.events else self.B/self.W if self.B > 0 else 0.
            initial, top = [start] if start > 0 else [], BOTTOM
        result = 0., error, self.W
        total, seed = BOTTOM, 0.
        for turn, e in enumerate(shapes):
            mine = BOTTOM
            share = SHARE[e] if self.events else 0.
            for k, D in enumerate([seed] if turn and depth is None else initial):
                score, curve, x, w = self.worth(D, e)
                score += share
                if k and score < top-20:
                    continue
                for _ in range(4):
                    if not self.events or x <= 0 or w <= 0 or abs(x/w-D) < .001*D:
                        break
                    trial = x/w
                    value, c, x, w = self.worth(trial, e)
                    if value+share <= score:
                        break
                    score, curve, D = value+share, c, trial
                if score > mine:
                    mine = score
                    if not turn:
                        seed = D
                if score > top:
                    top, result = score, (D, e, curve)
            total = both(total, mine)
        return (max(total, top) if top > 0 else 0.), *result

    def clock(self, least, depth):
        if least is not None:
            most = 0.
            for b, g, _ in self.curves:
                if b > 0:
                    most += .5*b*b/g
            for b, _, top, _, lone, _ in self.events:
                if b > 0:
                    most += max(.5*top-lone, 0.)+.7
            if depth is not None and most >= least:
                value, most, _, _ = self.worth(depth, 3)
                if value < least-7:
                    most = BOTTOM
            if most < least:
                return -1e9, 0., 0., 1., self.seen, 0
        score, D, e, curve = self.best(depth)
        explained = sum(b > 0 and event(b, g, top, D, soft[e])[0] > lone
                        for b, g, top, soft, lone, _ in self.events)
        return score, D, e, curve, self.seen, explained


def clocks(sky, periods, epochs, lengths, least, depth, out):
    for i, (p, t, j) in enumerate(zip(periods, epochs, lengths)):
        places = Places(sky, float(p), float(t), j)
        out[i] = places.clock(None if least is None else least[i], None if depth is None else float(depth[i]))


def needle(sky, P, t0, j, a, b, length, depth, first, step, half, wide):
    """Refine both endpoint times and the duration. Integrate around the best
    point, repeating the search if the integral finds a better starting point."""
    def ask(x, y, index, D=None, error=0):
        period = P if a == b else (y-x)/(b-a)
        epoch = x if a == b else x-a*(y-x)/(b-a)
        places = Places(sky, period, epoch, index)
        value, d, e, curve = places.best(D if D and D > 0 else None, error)
        prior = -50.
        if d > 0:
            u = min(max((log(d)-first)/step, 0.), len(depth)-1.000001)
            k = int(u)
            u -= k
            prior = depth[k]*(1-u)+depth[k+1]*u
        return value+prior+length[index], d, e, curve, value, places.seen

    ta, tb = t0+a*P, t0+b*P
    for again in range(31):
        top, D, error, *_ = ask(ta, tb, j)
        for h in (.25, .125, .0625, .03125):
            for _ in range(30):
                da = h*sky.days[j]
                move = None
                for p in (-1, 0, 1):
                    for q in (-1, 0, 1):
                        if a == b and p != q:
                            continue
                        for l in (-1, 0, 1):
                            if not (p or q or l) or (l and (p or q) and h < .25) or not 0 <= j+l < len(length):
                                continue
                            trial = ta+p*da, tb+q*da, j+l
                            score = ask(*trial, D, error)[0]
                            if score > top+1e-9:
                                top, move = score, trial
                if move is None:
                    break
                ta, tb, j = move

        h = min(sky.days[j]/wide, 1/36)
        _, D, error, _, value, seen = ask(ta, tb, j)
        period = P if a == b else (tb-ta)/(b-a)
        epoch = ta if a == b else ta-a*period
        total = middle = BOTTOM
        best = top
        for index in range(max(j-4, 0), min(j+5, len(length))):
            if length[index] < -1e200:
                continue
            row = BOTTOM
            for p in range(-half, half+1):
                for q in range(-half, half+1):
                    if a == b and p != q:
                        continue
                    trial = ta+p*h, tb+q*h, index
                    score, d, _, curve, *_ = ask(*trial, D, error)
                    if score > best:
                        best, move = score, trial
                    if d > 0 and curve > 0 and score >= top-14:
                        row = both(row, score+(.5*log(2*pi/curve)-log(d)))
            total = both(total, row)
            if index == j:
                middle = row
        if best > top+.5 and again < 30:
            ta, tb, j = move
            continue
        integral = total+(1 if a == b else 2)*log(h)-(0 if a == b else log(abs(b-a)))
        return np.array([integral, period, epoch, j, D, error, value, middle, seen])


def swing(sky, P, t0, j, spread, D, error, first, late):
    """Integrate each orbit over offsets about its predicted time."""
    total, still, wide = 0., quiet(sky, j, ()), spread*P
    reach = min(4*wide, P/8)
    for i, g, h, m, start in grid(sky, j):
        orbit = ceil((g-reach-t0)/P)
        while (t := t0+orbit*P) <= g+(m-1)*h+reach:
            x = orbit-first
            orbit += 1
            lo, hi = max(0, round((t-reach-g)/h)), min(m-1, round((t+reach-g)/h))
            if lo > hi:
                continue
            seen = score = best = BOTTOM
            for k in range(lo, hi+1):
                q = start+k
                d = g+k*h-t
                law = -.5*d*d/(wide*wide)-log(wide*sqrt(2*pi))+log(h)
                v = sky.id[q]
                s = still if v < 0 else 1.
                b, G = s*float(sky.b[q]), s*float(sky.G[q])
                y = 0.
                if G > 0:
                    y = D*b-.5*D*D*G
                    if v >= 0 and b > 0:
                        lone = sky.lone[v]
                        f = off(error, max(1-G/sky.full[j, i], 0.))
                        y = either(event(b, G, sky.top[v], D, f*f)[0], lone)-both(0., lone)
                seen = both(seen, law)
                score = both(score, law+y)
                if law+y > best:
                    best = law+y
                    if 0 <= x < len(late):
                        late[x] = d if y > 0 else np.nan
            total += both(score, log(max(1-exp(min(seen, 0.)), 1e-300)))
    return total


@dataclass
class Place:
    t: float
    length: float
    b: float
    G: float
    less: float
    part: float
    event: int
    clock: int
    curve: int
    group: int = -1


def passages(sky, clock, k):
    """Places of one clock with timing offsets and a share per curve."""
    out, places = [], []
    j, P, t0 = clock.j, clock.P, clock.t0
    for i, g, h, m, start in grid(sky, j):
        share = clock.part.get(i, 1.)
        if share <= 0:
            continue
        end = g+(m-.5)*h
        orbit = ceil((g-.5*h-t0)/P)-1
        while t0+(orbit-1)*P <= end:
            t = t0+orbit*P+clock.off.get(orbit, 0.)
            orbit += 1
            if not g-.5*h <= t <= end:
                continue
            q = min(max(int((t-g)/h+.5), 0), m-1)+start
            G = float(sky.G[q])
            if G > 0:
                places.append(q)
                out.append(Place(t, sky.days[j], float(sky.b[q]), G, max(1-G/sky.full[j, i], 0.),
                                 share, int(sky.id[q]), k, i))
    s = quiet(sky, j, places)
    for p in out:
        if p.event < 0:
            p.b *= s
            p.G *= s
    return out


def overlap(sky, a, b):
    """Cross term of two boxes, using only exposures in their light curve."""
    if a.curve != b.curve or a.t-b.t >= .5*(a.length+b.length):
        return 0.
    i = a.curve
    t, cad = sky.points[sky.curve[i]:sky.curve[i+1]], sky.exposure[i]
    h1, h2 = .5*(a.length+cad), .5*(b.length+cad)
    t = t[t.searchsorted(min(a.t-h1, b.t-h2)):t.searchsorted(max(a.t+h1, b.t+h2), side="right")]
    x, y = np.clip((h1-abs(t-a.t))/cad, 0, 1), np.clip((h2-abs(t-b.t))/cad, 0, 1)
    xx, yy = x@x, y@y
    return (x@y)/sqrt(xx*yy)*sqrt(a.G*b.G) if xx and yy else 0.


def groups(sky, clocks):
    """A visible event has its own group. An empty place joins the nearest
    overlapping group unless its event was already assigned elsewhere."""
    places = sorted((p for k, c in enumerate(clocks) for p in passages(sky, c, k)), key=lambda p: p.t)
    rows, events = [], []
    for i, p in enumerate(places):
        for l in range(i-1, -1, -1):
            other = places[l]
            if p.t-other.t >= p.length+sky.days[-1]:
                break
            v = events[other.group]
            if p.event >= 0 and v == p.event:
                p.group = other.group
                break
            if p.group < 0 and p.t-other.t < .5*(p.length+other.length) and (p.event < 0 or v < 0):
                p.group = other.group
        if p.group < 0:
            p.group = len(rows)
            rows.append([])
            events.append(-1)
        if p.event >= 0:
            events[p.group] = p.event
        row = rows[p.group]
        pairs = [(other, x) for other, _ in row if (x := overlap(sky, p, other)) > 0]
        row.append((p, pairs))
    return list(zip(events, rows))


def set_of(sky, clocks, depths):
    """Joint fit. Alternate a full score with one coordinate update per clock."""
    D = list(depths) if depths else [c.depth for c in clocks]
    rows = groups(sky, clocks)
    by_clock = [[] for c in clocks]
    for v, row in rows:
        for k in {p.clock for p, _ in row}:
            by_clock[k].append((v, row))
    value = BOTTOM
    for turn in range(12):
        old = value
        for k in range(-1, 0 if depths else len(clocks)):
            score = slope = curve = 0.
            for v, row in rows if k < 0 else by_clock[k]:
                linear = quad = loose = b = G = 0.
                for p, pairs in row:
                    d = D[p.clock]*p.part
                    f = off(clocks[p.clock].error, p.less)*d
                    linear += d*p.b
                    quad += d*d*p.G
                    loose += f*f*p.G
                    if p.clock == k:
                        b += p.part*p.b
                        G += p.part*p.part*p.G
                    for other, x in pairs:
                        a = D[other.clock]*other.part
                        quad += 2*x*d*a
                        loose += 2*x*f*off(clocks[other.clock].error, other.less)*a
                        if p.clock == k:
                            b -= p.part*x*a
                        if other.clock == k:
                            b -= other.part*x*d
                y, share = linear-.5*quad, 1.
                if k >= 0:
                    b -= D[k]*G
                if v >= 0:
                    loud, top, lone = 1+loose, max(sky.top[v], 2*y), sky.lone[v]
                    if linear > 0:
                        y = .5*top-.5*(top-2*y)/loud-.5*log(loud)
                        b /= loud
                        G /= loud
                    else:
                        y = min(y, 0.)
                    share = 1/(1+exp(min(lone-y, 500)))
                    y = both(y, lone)-both(0., lone)
                score += y
                slope += share*b
                curve += share*G
            if k < 0:
                value = score
            elif curve > 0:
                D[k] = max(0., D[k]+slope/curve)
        if turn and abs(value-old) < .001:
            break
    return value
