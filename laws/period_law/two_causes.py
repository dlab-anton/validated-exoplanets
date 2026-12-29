"""Two causes of a wrong period that add up, instead of a product: odds = exp(a + b ln S) + c K. K = how many times likelier a false reading of a sibling is than a neighbour (kin.py), so it enters as it is, and c is the share of signals that are such readings, times chance.
A likelihood ratio has the exponent 1; in the logistic law it had been fitted to 2.3, and that overrates chance ratios. Fit and prior as in honest.fit, slopes by differences. argv: rows with made-up light"""
import sys, math, numpy as np; from scipy.optimize import minimize; import kin, honest as H
FAR = 60.
def ln_odds(v, X): return np.logaddexp(v[0]+v[1]*X[:, 1], v[2]+np.minimum(X[:, 2], FAR)) if X.shape[1] > 2 else v[0]+v[1]*X[:, 1]
def slopes(v, X): t = ln_odds(v, X); u = np.exp(v[0]+v[1]*X[:, 1]-t); return np.column_stack([u, u*X[:, 1], np.where(X[:, 2] > -FAR, np.exp(v[2]+np.minimum(X[:, 2], FAR)-t), 0)])
def rows(R): return np.array([[1, H.LAWS["rest"](r["q"]), (lambda k: math.log(math.expm1(k)) if k > 1e-20 else -FAR)(kin.kin(r["q"]))] for r in R])
def fit(X, p, y):
    e = 1-p
    def parts(v): h = 1/(1+np.exp(-ln_odds(v, X))); d = p*h*(1-h); J = slopes(v, X); return h, (J*(d*d/np.maximum(p*(1-h)*(e+p*h), 1e-300))[:, None]).T@J
    def cost(v): h, I = parts(v); s, ld = np.linalg.slogdet(I); return -(np.where(y, np.log(np.maximum(p*(1-h), 1e-300)), np.log(np.maximum(e+p*h, 1e-300))).sum()+.5*ld) if s > 0 else 1e10
    v = min((minimize(cost, v0, method="Nelder-Mead", options=dict(maxiter=3000, xatol=1e-4, fatol=1e-6)) for v0 in ((.5, -1.8, -4.), (0., -1.5, -8.))), key=lambda r: r.fun).x; return v, np.linalg.inv(parts(v)[1])
def share(W, X): v, C = W; m = ln_odds(v, X); J = slopes(v, X); s = np.sqrt(np.maximum((J@C*J).sum(1), 0)); return (1/(1+np.exp(-(m[:, None]+s[:, None]*H.AT)))@H.WEIGHT)/H.WEIGHT.sum()    # averaged over the numbers, as honest.share
if __name__ == "__main__":
    from compare import load, wrong, ranges
    D = {}
    for k in ("real", "made"): R, p, y, lead, star, _ = load(sys.argv[1], k, "settled"); D[k] = R, p, y, lead[:, 1] > 0, star, np.array([math.exp(r["q"]["lnerr"]) for r in R]), rows(R)
    R, p, y, L, star, e0, X = D["real"]; W = fit(X, p, y); print("numbers a, b, ln c", W[0].round(2), "+-", np.sqrt(np.diag(W[1])).round(2)); h = np.zeros(len(R))
    bad = {s for s in star[~L]}    # leaving out a star without a wrong claim changes the law little: ten such stars at a time
    good = [s for s in np.unique(star) if s not in bad]; groups = [[s] for s in bad]+[good[i:i+10] for i in range(0, len(good), 10)]
    for g in groups: m = np.isin(star, g); h[m] = share(fit(X[~m], p[~m], y[~m]), X[m])
    def say(t, e, L, star, was=None): l = wrong(e, L); u = e < .01; print(f"{t}: log score {l.sum():.1f}, stated {e.sum():.1f}, wrong {(~L).sum()}; below .01 right {(u&L).sum()} wrong {(u&~L).sum()} stated {e[u].sum():.2f}"); return l
    say("real, left out by star", e0+(1-e0)*h, L, star); R2, p2, y2, L2, s2, e2, X2 = D["made"]; say("law of real light on made-up", e2+(1-e2)*share(W, X2), L2, s2); V = fit(X2, p2, y2); print("numbers of made-up light", V[0].round(2)); say("law of made-up light on real", e0+(1-e0)*share(V, X), L, star)
    a = {}; [a.setdefault((r["star"], round(math.log(r["q"]["P"]), 2)), r) for r in __import__("json").load(open(sys.argv[1])) if r["periods"][0].get("listed") and r["q"]["end"] == "settled"]; G = list(a.values()); XG = rows(G); hg = share(W, XG); sg = np.array([r["star"] for r in G]); hg0 = share(W, np.column_stack([XG[:, :2], np.full(len(G), -FAR)]))
    print("listed planets below .01:", (hg < .01).sum(), "of", len(G), "; without the second cause", (hg0 < .01).sum())
