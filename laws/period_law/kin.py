"""How much likelier is it that this signal is a false reading of the dips of another one than that it is a neighbour? ln(1 + likelihood ratio), two kinds:
twin  - the deciding step itself says that there are second dips with the same period (it cannot know whether the period is half as long, or two stars pass each other). If the true period is P/2 they lie half an orbit away and are as deep as the first ones, within the errors;
        second dips of a pair of stars may have any share of the depth (even from 0 to 1).
ratio - P/Q = m/n. A false reading has the ratio exactly (the clocks part by less than one length over the light) and shares places with the other signal; a real neighbour has any ratio by the measured law (pairs.json, Kepler) and any place.
        The weights of the ratios are our own: 1/(m n)^2, because of the dips of such a false reading 1/n lie on the other signal and 1/m the other way round; they add up to 1 over all coprime m, n (sum = zeta(2)^2/zeta(4) = 5/2, with 1/1 left out 3/2)."""
import json, math, numpy as np; from pathlib import Path
LAW = json.load(open(Path(__file__).with_name("pairs.json")))
def density(x): i = np.searchsorted(LAW["edges"], abs(x), "right")-1; return (LAW["density"][min(i, len(LAW["density"])-1)])/2    # ln P/Q can be above or below 0
def twin(q):
    out = 0.
    for P, t0, h, D, z, end, name in q["others"]:
        if not end.startswith("second dips of") or abs(math.log(P/q["P"])) > .5*q["hours"]/24/q["P"]: continue
        off = abs((t0-q["epoch"]) % q["P"]-q["P"]/2)
        if off > (h+q["hours"])/48 or D <= 0: continue
        s = math.sqrt(1/max(z, 1)**2+1/max(q["sigma"], 1)**2+2*.0054**2); out += math.exp(-.5*(math.log(D/q["depth"])/s)**2)/(s*math.sqrt(2*math.pi))    # .0054: how far dips of one planet differ (decide.c SHAPE)
    return math.log1p(out)
def ratio(q, places=True, share=False):
    out, tol = 0., max(q["hours"]/24/max(q["span"], q["P"]), 1e-9)
    for Q, t0, h, D, z, end, name in q["others"]:
        if end not in ("settled", "open", "not explained"): continue
        m = np.arange(1, 1+math.ceil((2*tol)**-.5)); n = np.maximum(np.rint(m*Q/q["P"]), 1); d = np.log(q["P"]*n/Q/m); ok = (np.abs(d) <= tol) & (np.gcd(m, n.astype(int)) == 1) & (m*n > 1)    # beyond m = (2 tol)^-1/2 a ratio weighs less than 1
        for a, b in zip(m[ok], n[ok]):
            much = 1/(1.5*(a*b)**2)/(2*tol*density(math.log(q["P"]/Q))); g = Q/b
            if places: c = min(1, (h+q["hours"])/24/g); much *= (abs((q["epoch"]-t0+g/2) % g-g/2) <= (h+q["hours"])/48)/c
            if share: much *= z*z/max(z*z+q["sigma"]**2, 1e-9)    # a strong signal is no false reading of a weak one: which of the two is the false one goes by their shares of the strength squared (own choice)
            out += much
    return math.log1p(out)
def kin(q, places=True, share=True): return math.log(math.exp(twin(q))+math.exp(ratio(q, places, share))-1)
