"""What can be read off an answer of the deciding step and the light it was given: the quantities that may foretell a wrong period. No truth is used here, so the same function serves a new star.
light = [(times, brightness, cadence in days)] for each light curve, times in the clock of the answer. answer = the "got" of decide_work/run.py"""
import math
import numpy as np

def seen(P, t0, hours, light, part=0.):
    """Middles of the transits of which more than this part was watched, and in which light curve"""
    out = {}
    for c, (t, _, cad) in enumerate(light):
        if not len(t): continue
        n = np.arange(math.ceil((t[0]-t0)/P-.5), math.floor((t[-1]-t0)/P+.5)+1); m = t0+n*P
        k = np.searchsorted(t, m+hours/48)-np.searchsorted(t, m-hours/48)
        for a, q in zip(n[(k > 0) & (k*cad >= part*hours/24*(1-1e-9)-cad/2)], m[(k > 0) & (k*cad >= part*hours/24*(1-1e-9)-cad/2)]): out.setdefault(int(a), (float(q), c))
    return [out[a] for a in sorted(out)]

def under(day, hours, x):
    """Does a dip of the signal x lie on this day (the two lengths touch)?"""
    d = day-x["epoch"] if x["end"] == "one dip" else (day-x["epoch"]+x["period"]/2) % x["period"]-x["period"]/2
    return np.abs(d) < (hours+x["hours"])/48

class Depths:
    """Depth of a box of one length anywhere in one light curve, against as much light on both sides, and how far such depths scatter in this star where no signal is told"""
    def __init__(self, t, y, cad, hours, told):
        self.t, self.cad, self.w = t, cad, max(hours/48, cad/2*(1+1e-9)); self.c = np.r_[0, np.cumsum(y-np.median(y))]
        place = np.arange(t[0]+2*self.w, t[-1]-2*self.w, self.w); d, ok = self.at(place)
        free = ok & ~np.any([under(place, hours, x) for x in told], 0) if told else ok
        d = d[free if free.sum() >= 8 else ok]    # in a light full of short signals there is no free place: then the signals count as scatter
        self.sd = float(np.subtract(*np.quantile(d, [.8413, .1587]))/2) if len(d) >= 8 else math.nan
        self.white = float(np.median(np.abs(np.diff(y)))/.6745/2**.5)*math.sqrt(2*cad/(2*self.w))    # what the point to point scatter alone would give
    def at(self, day):
        i = [np.searchsorted(self.t, day+q*self.w) for q in (-2, -1, 1, 2)]; n = [i[1]-i[0], i[2]-i[1], i[3]-i[2]]; s = [self.c[i[k+1]]-self.c[i[k]] for k in range(3)]
        full = 2*self.w/self.cad; ok = (n[1] >= max(full/2, 1)) & (n[0]+n[2] >= max(full/2, 1))
        return (s[0]+s[2])/np.maximum(n[0]+n[2], 1)-s[1]/np.maximum(n[1], 1), ok

def locked(P, tol, others):
    """How surprising is it that this period is so near to a simple ratio m/n of another one? -ln of the chance that a period drawn at random (even in ln P) lies as near to a ratio as simple as that one: 2 x times the number of ratios of coprime m, n with m+n up to that size (3/pi^2 (m+n)^2). Never nearer than the light can tell (tol). With k others the chance is k times as large.
    Every ratio is asked for that could still surprise: beyond m+n = pi/sqrt(6 tol) the chance is 1."""
    m, best = np.arange(1, math.ceil(math.pi/math.sqrt(6*tol))+1.), 0.
    for Q in others:
        n = np.maximum(np.rint(m*Q/P), 1); x = np.maximum(np.abs(np.log(P*n/Q/m)), tol); best = max(best, -math.log(min(1, (6/math.pi**2*x*(m+n)**2).min())))
    return max(best-math.log(max(len(others), 1)), 0.)

def quantities(answer, light):
    """{name: dict of quantities} for each signal with a period. Listed periods of the star are not asked for: a listed planet would lie at 1:1 with itself"""
    out, table = {}, {}
    told = [x for x in answer.values() if x["end"] != "a wave"]
    for name, x in answer.items():
        if x["end"] not in ("settled", "open"): continue
        P, t0, h = x["period"], x["epoch"], x["hours"]; w = seen(P, t0, h, light)
        if not w: continue
        deeper = [o for o in told if o is not x and o["depth_ppm"] >= x["depth_ppm"]]
        own = [(d, c) for d, c in w if not any(under(d, h, o) for o in deeper)]
        z, sd, wh, dep = [], [], [], []
        A = []    # every dip, also those under deeper ones: only to see what 'of its own' adds
        for d, c in w:
            if (c, h) not in table: table[c, h] = Depths(*light[c], h, told)
            D = table[c, h]; v, ok = D.at(np.array([d]))
            if ok[0] and D.sd > 0: A.append((float(v[0]), D.sd))
            if ok[0] and D.sd > 0 and (d, c) in own: z.append(float(v[0])/D.sd); sd.append(D.sd); wh.append(D.white); dep.append(float(v[0]))
        z, sd, dep = np.array(z), np.array(sd), np.array(dep); span = w[-1][0]-w[0][0]; days = np.array([d for d, _ in own])
        S = lambda k: float((dep[k]/sd[k]**2).sum()/math.sqrt((1/sd[k]**2).sum())) if k.any() else 0.    # strength of the mean depth
        tol = max(h/24/max(span, P), 1e-9)
        every = np.ones(len(z), bool); less = every.copy()
        if len(z): less[np.argmax(z)] = False
        a = np.array(A).reshape(-1, 2); a = np.delete(a, np.argmax(a[:, 0]/a[:, 1]), 0) if len(a) else a
        mean = float((dep/sd**2).sum()/(1/sd**2).sum()) if len(z) else 0.
        q = [1-x["error"] if x["end"] == "settled" else x["sure"], *x["chances"]]
        out[name] = dict(end=x["end"], n=len(w), own=len(own), measured=len(z), lnerr=math.log(max(x["error"], 1e-300)) if x["end"] == "settled" else math.log(max(1-x["sure"], 1e-300)), sigma=x["sigma"], depth=x["depth_ppm"],
            strength=S(every), rest=S(less), rest_all=float((a[:, 0]/a[:, 1]**2).sum()/math.sqrt((1/a[:, 1]**2).sum())) if len(a) else 0., uneven=float((((dep-mean)/np.hypot(sd, .0054*mean))**2).sum()/(len(z)-1)) if len(z) > 1 else math.nan,
            rival=max(x["chances"], default=0.), rivals=len(x["chances"]), once=max([p for _, p in x.get("once", ())], default=0.),
            gap=float(np.diff(days).max()/P) if len(days) > 1 else 0., turns=span/P, span=span, locked=locked(P, tol, [o["period"] for o in told if o is not x and o["end"] != "one dip"]),
            epoch=t0, others=[[o["period"], o["epoch"], o["hours"], o["depth_ppm"], o["sigma"], o["end"], n] for n, o in answer.items() if o is not x and o["end"] != "one dip"], name=name, restless=float(np.median(sd/np.array(wh))) if len(z) else math.nan, hours=h, P=P, signals=len(told), deepest=max([o["depth_ppm"] for o in told if o is not x], default=0.))
    return out
