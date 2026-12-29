"""The last step: the answer of the deciding step in, the same answer with corrected chances out.
A stated period is right only if (1) the equation is right among the explanations it has weighed: its own chance p, and (2) nothing happened that it cannot weigh: chance 1-h. So corrected = p (1-h). The equation stays in charge: the order of the periods and their shares are its own, and h can only take away.
h/(1-h) = exp(a + b ln S) + c K: two causes that add up. S = strength without the strongest dip, dips of its own only, measured anew in the light (quantities.py). K = how many times likelier it is that the signal is a false reading of the dips of a sibling than that it is a neighbour (kin.py). a, b, c are learned from planets planted into real light.
Fit with Jeffreys' prior on the numbers: likelihood + 1/2 ln det of the information. For a logistic law this is the penalty of Firth (1993), as given in Kosmidis and Firth, arXiv:1812.01938v3, read in the original (Firth 1993 itself was not read): equation (3); Corollary 1 there: all numbers stay finite if the columns are independent, also where a
class has no wrong or only wrong answers. No strength of a penalty has to be chosen. That proof is for one logistic cause; for the sum of two we use the same prior by its definition. h is averaged over what the numbers may be (inverse of the information).
Third quantity: whether a second program settles the same period in the same light, blind. It multiplies the odds (named.py).
The other laws here (LAWS) are only for comparison (compare.py).
From the shell: honest.py LAW.json ANSWER.json LIGHT.pkl [ANSWER_OF_A.json] -> corrected answer on stdout"""
import math, json, sys
import numpy as np
from scipy.optimize import minimize
from scipy.special import expit
import quantities as Q
import kin

LAWS = {    # name of a quantity: how it enters. Each is an ln, so that a law of powers is a straight line and no unit matters
    "1": lambda q: 1.,
    "own": lambda q: math.log(q["own"]+.5),                         # dips of its own; the half keeps none finite
    "hidden": lambda q: math.log((q["own"]+.5)/(q["n"]+.5)),        # what share of its dips is its own
    "n": lambda q: math.log(q["n"]+.5),
    "lnerr": lambda q: -math.log1p(-max(q["lnerr"], -690.)),        # ln of the evidence against all rivals together, in units of ln W
    "sigma": lambda q: math.log(max(q["sigma"], 1.)),
    "rest": lambda q: .5*math.log1p(max(q["rest"], 0.)**2),         # strength without its strongest dip, dips of its own only; one sigma of noise is always there
    "rest_all": lambda q: .5*math.log1p(max(q["rest_all"], 0.)**2),         # the same with the dips under deeper ones too: only for comparison
    "strength": lambda q: .5*math.log1p(max(q["strength"], 0.)**2),
    "uneven": lambda q: math.log(q["uneven"]+.5) if q["uneven"] == q["uneven"] else 0.,
    "gap": lambda q: math.log(max(q["gap"], 1.)),                   # turns over the longest gap between two of its own dips
    "turns": lambda q: math.log(q["turns"]+1.),
    "locked": lambda q: q["locked"],                                # -ln chance that it lies as near to a simple ratio with another signal
    "kin": lambda q: kin.kin(q),                                    # ln(1 + how much likelier a false reading of the dips of another signal is than a neighbour): exact ratio and shared places, or equal second dips (kin.py)
    "restless": lambda q: math.log(q["restless"]) if q["restless"] == q["restless"] else 0.,
    "deepest": lambda q: math.log1p(q["deepest"]/max(q["depth"], 1e-9)),    # by how much another signal of the star is deeper
    "P": lambda q: math.log(q["P"]), "hours": lambda q: math.log(q["hours"]), "signals": lambda q: math.log(q["signals"])}
def row(q, names): return [LAWS[n](q) for n in names]

def fit(X, p, y, w=None):
    """Numbers v of ln h/(1-h) = X.v at the peak of likelihood x Jeffreys' prior, and how far they may be off (covariance, inverse of the Fisher information). p: chance that the equation states, y: was it right"""
    X, p, y = np.asarray(X, float), np.asarray(p, float), np.asarray(y, bool); w = np.ones(len(y)) if w is None else w
    m = X.mean(0); s = X.std(0); m[s < 1e-12] = 0; s[s < 1e-12] = 1; m[0], s[0] = 0, 1; Z = (X-m)/s; e = 1-p    # to units of its own spread; the first column is 1
    def info(v): h = expit(Z@v); d = p*h*(1-h); return (Z*(w*d*d/np.maximum(p*(1-h)*(e+p*h), 1e-300))[:, None]).T@Z
    def cost(v):
        h = expit(Z@v); bad = e+p*h; good = p*(1-h)    # chances of wrong and right
        L = (w*np.where(y, np.log(np.maximum(good, 1e-300)), np.log(np.maximum(bad, 1e-300)))).sum()
        sign, ld = np.linalg.slogdet(info(v))
        return -(L+.5*ld) if sign > 0 else 1e10
    v0 = np.zeros(Z.shape[1]); v0[0] = math.log(((~y).sum()+.5)/(y.sum()+.5))
    v = min((minimize(cost, v0, method=k, options=o) for k, o in (("BFGS", {}), ("Nelder-Mead", dict(maxiter=4000, xatol=1e-4, fatol=1e-5)))), key=lambda r: r.fun).x if Z.shape[1] < 3 else minimize(cost, v0, method="BFGS").x
    A = np.diag(1/s); A[0, 1:] = -m[1:]/s[1:]; return A@v, A@np.linalg.pinv(info(v))@A.T    # back to the units of X
AT, WEIGHT = np.polynomial.hermite_e.hermegauss(60)
def share(law, X, sure=False):
    """h of each row, averaged over what the numbers may be: a law learned from few wrong answers must not state a tiny chance as if its numbers were known. sure: with the numbers at their peak"""
    v, C = law; X = np.atleast_2d(np.asarray(X, float)); m = X@v
    return expit(m) if sure else (expit(m[:, None]+np.sqrt(np.maximum((X@C*X).sum(1), 0))[:, None]*AT)@WEIGHT)/WEIGHT.sum()

def tools(law):
    """(rows of X, fit, share) of a law by its name: "two" = two causes that add up (two_causes.py, the one in use), else names of LAWS joined by + for the logistic form; "=" before it: numbers taken as known"""
    if law == "two": import two_causes as T; return T.rows, T.fit, T.share
    n = law.lstrip("=").split("+"); return (lambda R: np.array([row(r["q"], n) for r in R], float)), fit, (lambda W, X: share(W, X, law[0] == "="))

def learn(R):
    """The law from rows of collect.py: settled answers only. In an open answer the equation has already said that it doubts, and there its chances are found honest"""
    R = [r for r in R if r["q"]["end"] == "settled" and not r["periods"][0]["known"]]; rows, fit_, _ = tools("two")
    v, C = fit_(rows(R), np.array([min(sum(x["p"] for x in r["periods"] if not x["known"]), 1.) for r in R]), np.array([any(x["planet"] is not None for x in r["periods"]) for r in R]))
    import named as M; N = np.array([M.named(r) for r in R]); right = np.array([r["periods"][0]["planet"] is not None for r in R]); V, k, n = M.learn(rows(R), N, right, np.array([r["star"] for r in R])) if np.isfinite(N).any() else ((np.zeros(2), np.zeros((2, 2))), 0., 0)
    return dict(other=dict(right=[float(x) for x in V[0]], covariance=[[float(x) for x in c] for c in V[1]], wrong_named=k, wrong_stars=n), law="two", numbers=[float(x) for x in v], covariance=[[float(x) for x in c] for c in C], signals=len(R), stars=len({r["star"] for r in R}), wrong=sum(r["periods"][0]["planet"] is None for r in R))

def corrected(answer, light, law, other=None):
    """answer (the "got" of decide_work/run.py) -> the same with corrected chances. Each settled answer gets sure and chances times 1-h; what was taken away is the chance that none of its periods is right, and it goes into error. honest = dict(h, quantities) says why. Open answers, single dips and waves stay as they are.
    light: [(times, brightness, cadence in days)] for each light curve; law: what refit.py wrote; other: the answer of the second program (version A) to the same light, blind; without it the third quantity is left out (named.py)"""
    out, q = {}, Q.quantities(answer, light); rows, _, share_ = tools(law["law"])
    for name, x in answer.items():
        if x["end"] != "settled" or name not in q: out[name] = x; continue
        h = float(share_((np.array(law["numbers"]), np.array(law["covariance"])), rows([dict(q=q[name])]))[0]); named = None
        if other is not None and law.get("other", {}).get("wrong_stars"): import named as M; o = law["other"]; named = M.says(other, q[name]); h = float(M.combine(h, M.factor(((np.array(o["right"]), np.array(o["covariance"])), o["wrong_named"], o["wrong_stars"]), rows([dict(q=q[name])]), np.array([named]))[0]))
        out[name] = dict(x, sure=x["sure"]*(1-h), error=x["error"]+(1-x["error"])*h, chances=[c*(1-h) for c in x["chances"]], honest=dict(h=h, named_by_other=named, strength_without_strongest=q[name]["rest"], sibling=kin.kin(q[name])))
    return out
if __name__ == "__main__":
    import pickle; law, a, d = json.load(open(sys.argv[1])), json.load(open(sys.argv[2])), pickle.load(open(sys.argv[3], "rb"))
    json.dump(dict(a, got=corrected(a["got"], [(x["t"], x["y"]/np.median(x["y"]), x["cad"]) for x in d["sectors"]], law, json.load(open(sys.argv[4]))["got"] if len(sys.argv) > 4 else None)), sys.stdout)
