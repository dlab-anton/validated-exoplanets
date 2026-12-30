"""How far may a settled period of tools/explain be trusted? The last step after decide.py, for its equation knows only the explanations that it weighs.

A stated period is right only if it is the right one among the explanations that were weighed, chance p, and if nothing happened that nobody weighed, chance 1-h. So the corrected chance is p (1-h): h can only take away, and the order of the periods stays that of the equation.
  h/(1-h) = [exp(a + b ln S) + c K] x F
S: the strength of the signal without its strongest dip, of dips that belong to no deeper signal, measured anew in the light with the scatter that such dips have in this star. A period that lives from one dip has none.
K: how many times likelier the signal is a false reading of the dips of a sibling than a neighbour of its own (sibling()).
F: whether a second program (second.py), blind on the same light, settles the same period too, by Bayes: P(it does | wrong)/P(it does | right), or the same for "it does not". So its silence counts against the period.
The numbers were learned from planets that were planted into real light. They stand in period_law.json with their source and are read from there; no line here knows them. h is averaged over what they may be. How they are learned: .local/experiments/honest (fit with
the prior of Jeffreys, as Kosmidis and Firth, arXiv:1812.01938, give it). They were learned from settled answers, and every
stated period is corrected with them, an open one too: what nobody weighed can have happened there just as well, and TOI-7801 c was more sure at .991, open, than many a settled one."""
import json
import math
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
LAW = HERE/"period_law.json"    # learned from planted planets, and replaced as a whole when there are more
PAIRS = json.loads((HERE/"pairs_kepler.json").read_text())    # how far the periods of two planets of one star are apart
SHAPE = .0054    # by which part the dips of one planet differ in depth, as in decide.c
FAR = 60.    # beyond this an exponential is 0 or endless for our purpose
AT, WEIGHT = np.polynomial.hermite_e.hermegauss(60)    # the mean over a normal law
NOT_THERE = "not seen", "not asked", "same as", "a wave"    # what is told of a name in a list, or of the star, and is no dip in the explanation


def law():
    x = json.loads(LAW.read_text())
    return dict(x, numbers=np.array(x["numbers"]), covariance=np.array(x["covariance"]))


def seen(P, t0, hours, light):
    """The middles of its transits during which there is light, and in which light curve: [(day, place)]."""
    out = {}
    for c, (t, _, _) in enumerate(light):
        if len(t):
            n = np.arange(math.ceil((t[0]-t0)/P-.5), math.floor((t[-1]-t0)/P+.5)+1)
            m = t0+n*P
            k = np.searchsorted(t, m+hours/48)-np.searchsorted(t, m-hours/48)
            for a, q in zip(n[k > 0], m[k > 0]):
                out.setdefault(int(a), (float(q), c))
    return [out[a] for a in sorted(out)]


def under(day, hours, x):
    """Does a dip of the signal x lie on this day?"""
    d = day-x["epoch"] if x["end"] == "one dip" else (day-x["epoch"]+x["period"]/2) % x["period"]-x["period"]/2
    return np.abs(d) < (hours+x["hours"])/48


class Depths:
    """The depth of a box of one length anywhere in one light curve, against as much light on both sides, and how far such depths scatter in this star where no signal is."""
    def __init__(self, t, y, cad, hours, told):
        self.t, self.cad, self.w = t, cad, max(hours/48, cad/2*(1+1e-9))
        self.c = np.r_[0, np.cumsum(y-np.median(y))]
        place = np.arange(t[0]+2*self.w, t[-1]-2*self.w, self.w)
        d, ok = self.at(place)
        free = ok & ~np.any([under(place, hours, x) for x in told], 0)
        d = d[free if free.sum() >= 8 else ok]    # in a light full of short signals there is no free place. Then the signals count as scatter
        self.sd = float(np.subtract(*np.quantile(d, [.8413, .1587]))/2) if len(d) >= 8 else math.nan

    def at(self, day):
        i = [np.searchsorted(self.t, day+q*self.w) for q in (-2, -1, 1, 2)]
        n, s = [i[k+1]-i[k] for k in range(3)], [self.c[i[k+1]]-self.c[i[k]] for k in range(3)]
        full = 2*self.w/self.cad
        ok = (n[1] >= max(full/2, 1)) & (n[0]+n[2] >= max(full/2, 1))
        return (s[0]+s[2])/np.maximum(n[0]+n[2], 1)-s[1]/np.maximum(n[1], 1), ok


def without_strongest(x, there, where, light, kept):
    """S: the strength in sigma of all its own dips together but the strongest one. where: seen(). kept: the Depths that were made already."""
    deeper, z, sd, deep = [o for o in there if o is not x and o["depth_ppm"] >= x["depth_ppm"]], [], [], []
    for day, c in where:
        if any(under(day, x["hours"], o) for o in deeper):
            continue
        if (c, x["hours"]) not in kept:
            kept[c, x["hours"]] = Depths(*light[c], x["hours"], there)
        D = kept[c, x["hours"]]
        v, ok = D.at(np.array([day]))
        if ok[0] and D.sd > 0:
            z.append(float(v[0])/D.sd), sd.append(D.sd), deep.append(float(v[0]))
    less = np.ones(len(z), bool)
    if z:
        less[np.argmax(z)] = False
    if not less.any():
        return 0.
    sd, deep = np.array(sd)[less], np.array(deep)[less]
    return float((deep/sd**2).sum()/math.sqrt((1/sd**2).sum()))


def sibling(x, others, span):
    """K: how many times likelier is it that this signal is a false reading of the dips of another one than that it is a neighbour? Two kinds are added.
    Twin: the answer itself says that there are second dips with the same period. If the true period is half as long, they lie half an orbit away and are as deep as the first ones, within the errors; those of a pair of stars may have any share of the depth.
    Ratio: a false reading of a clock of period Q has a period of m/n Q exactly (the two part by less than one length over the light) and shares places with it. A neighbour has any ratio by the law of the Kepler planets, and any place. The weights of the
    ratios are our own: 1/(m n)^2, for of the dips of such a false reading 1/n lie on the other signal and 1/m the other way round; without 1/1 they add up to 3/2. A strong signal is no false reading of a weak one, so each has its share of the strength squared."""
    P, hours, out, tol = x["period"], x["hours"], 0., max(x["hours"]/24/max(span, x["period"]), 1e-9)
    twin = 0.
    for o in others:
        Q, t0, h, D, z = (o[k] for k in ("period", "epoch", "hours", "depth_ppm", "sigma"))
        if o["end"].startswith("second dips of"):
            if D > 0 and abs(math.log(Q/P)) <= .5*hours/24/P and abs((t0-x["epoch"]) % P-P/2) <= (h+hours)/48:
                s = math.sqrt(1/max(z, 1)**2+1/max(x["sigma"], 1)**2+2*SHAPE**2)
                twin += math.exp(-.5*(math.log(D/x["depth_ppm"])/s)**2)/(s*math.sqrt(2*math.pi))
        elif o["end"] in ("settled", "open", "not explained"):
            m = np.arange(1, 1+math.ceil((2*tol)**-.5))    # beyond that a ratio weighs less than 1
            n = np.maximum(np.rint(m*Q/P), 1)
            ok = (np.abs(np.log(P*n/Q/m)) <= tol) & (np.gcd(m, n.astype(int)) == 1) & (m*n > 1)
            i = np.searchsorted(PAIRS["edges"], abs(math.log(P/Q)), "right")-1
            usual = PAIRS["density"][min(i, len(PAIRS["density"])-1)]/2    # ln P/Q can be above or below 0
            for a, b in zip(m[ok], n[ok]):
                g = Q/b    # how far apart the places are that the two may share
                same = abs((x["epoch"]-t0+g/2) % g-g/2) <= (h+hours)/48
                out += 1/(1.5*(a*b)**2)/(2*tol*usual)*same/min(1, (h+hours)/24/g)*z*z/max(z*z+x["sigma"]**2, 1e-9)
    return twin+out


def mean_of(m, J, C):
    """The mean of 1/(1+exp(-m)) over what the numbers may be. J: how m goes with them."""
    s = math.sqrt(max(float(J@C@J), 0.))
    return float((1/(1+np.exp(-(m+s*AT)))@WEIGHT)/WEIGHT.sum())


def unweighed(S, K, second, law):
    """h: the chance that something happened that decide.py does not weigh. second: does second.py settle the same period? None: it was not asked."""
    s, k = .5*math.log1p(max(S, 0.)**2), min(math.log(K) if K > 1e-20 else -FAR, FAR)    # one sigma of noise is always there
    a, b, c = law["numbers"]
    m = np.logaddexp(a+b*s, c+k)
    alone = math.exp(a+b*s-m)
    h = mean_of(m, np.array([alone, alone*s, math.exp(c+k-m) if k > -FAR else 0.]), law["covariance"])
    if second is None or not law["second"]["wrong_stars"]:
        return h
    q, J = law["second"], np.array([1., s])
    right = mean_of(float(J@q["right"]), J, np.array(q["covariance"]))    # how often it settles a period of this strength that is right
    wrong = (q["wrong_named"]+.5)/(q["wrong_stars"]+1)    # and one that is wrong: the mean of what is left after so many of so many stars, with the prior of Jeffreys for a share
    odds = h/(1-h)*(wrong/right if second else (1-wrong)/max(1-right, 1e-12))
    return odds/(1+odds)


def same_period(P, other, hours, span):
    """Do the two clocks part by less than one length over the light?"""
    return abs(math.log(other/P)) <= max(hours/24/max(span, P), 2e-5)


def corrected(answer, sectors, second=None, same_dips=()):
    """answer: {name: dict(end, period, epoch, hours, sigma, depth_ppm, chance, chance_of_error, others, came_once)} as tools/explain writes it. The same, where each period that is settled or open has its corrected chances, and `honest` says why: what the equation itself gave, h and
    what it hangs on. All that the equation weighed loses the same share, so what was likelier stays likelier.
    second: the periods that the second program settles in the same light, or None if it was not asked. same_dips: the names whose dips one of these has too, with the same count of orbits (explain.one_clock). In the light of one telescope,
    from which the law was learned, that says the same as same_period in all but one of 684 periods. Where TESS looks again years after K2 and does not see the dips, two clocks with the same dips of K2 are hours apart, and are one planet all the same."""
    L = law()
    light = [(np.asarray(s.t), np.asarray(s.y)/np.median(s.y), s.cad) for s in sectors]
    there = [x for x in answer.values() if not x["end"].startswith(NOT_THERE)]    # the same planet under a second name would take all its dips away
    out, kept = dict(answer), {}
    for name, x in answer.items():
        where = seen(x["period"], x["epoch"], x["hours"], light) if x["end"] in ("settled", "open") else []
        if not where:
            continue
        span = where[-1][0]-where[0][0]
        S, K = without_strongest(x, there, where, light, kept), sibling(x, [o for o in there if o is not x and o["end"] != "one dip"], span)
        told = None if second is None else name in same_dips or any(same_period(x["period"], P, x["hours"], span) for P in second)
        h = unweighed(S, K, told, L)
        out[name] = dict(x, chance=x["chance"]*(1-h), chance_of_error=x["chance_of_error"]+(1-x["chance_of_error"])*h, others=[dict(o, chance=o["chance"]*(1-h)) for o in x["others"]], came_once=[[day, p*(1-h)] for day, p in x.get("came_once") or ()],
                         honest=dict(by_the_equation=x["chance_of_error"], unweighed=h, strength_without_strongest=S, sibling=K, second_opinion=told, learned={k: L[k] for k in ("source", "signals", "stars", "wrong")}))
    return out
