"""The third quantity: does the other program (version A, blind on the same light) settle the same period? It enters as a chance, by Bayes: the odds of wrong are multiplied by
  named:      P(A names it | wrong) / P(A names it | right)          not named:  P(not | wrong) / P(not | right)
P(named | right) = logistic law of ln S (weak planets are missed more often), learned from right claims. P(named | wrong) = (k + 1/2)/(n + 1), the mean of its posterior after k of n with Jeffreys' prior for a share; one star counts as one case, for its wrong claims go together. So 0 of n never gives certainty,
and the factor grows only as more wrong claims are seen that A does not name. Where A has no answer the odds stay as they are. Assumed, and not tested so far: how often A names a wrong one does not hang on S or K."""
import json, math, sys, numpy as np, honest as H, two_causes as T
from pathlib import Path
E_ = Path(__file__).resolve().parents[1]; PLACES = dict(exam="exam_run/exam_k2/A/hard", rehearsal="exam_run/rehearsal/A/hard", seed11="duel/seed11_A", made1="hardest/a_out", made2="hardest/a_out", p1="honest/plant/answers/A/p1", p2="honest/plant/answers/A/p2", p3="honest/plant/answers/A/p3")
def says(answer, q):
    """1 if a settled period of the other answer is this one: the clocks part by less than one length over the light"""
    tol = max(q["hours"]/24/max(q["span"], q["P"]), 2e-5); return float(any(x["end"] == "settled" and abs(math.log(x["period"]/q["P"])) <= tol for x in answer.values()))
def named(r):
    """1, 0, or nan without an answer of A"""
    if r["set"] not in PLACES: return math.nan
    try: a = json.load(open(E_/PLACES[r["set"]]/f"{r['run']}.json"))["got"]
    except (OSError, ValueError, KeyError): return math.nan
    return says(a, r["q"])
def learn(X, N, right, star):
    """(law of P(named|right) in ln S, k, n) from the claims with an answer of A"""
    ok = np.isfinite(N); R = ok & right; W = ok & ~right; s = np.unique(star[W]); k = sum(N[W & (star == x)].max() for x in s); return H.fit(X[R][:, :2], np.ones(R.sum()), N[R] < .5), float(k), len(s)    # fit gives the chance of the opposite of its y: h = P(named)
def factor(law, X, N):
    """what the odds of wrong are multiplied with"""
    V, k, n = law; a = H.share(V, X[:, :2]); b = (k+.5)/(n+1); return np.where(np.isnan(N), 1., np.where(N > .5, b/a, (1-b)/np.maximum(1-a, 1e-12)))
def combine(h, f): o = h/(1-h)*f; return o/(1+o)
