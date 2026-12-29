"""What every program here shares: quiet, B. Learned numbers come from learn_pic.py (law_pic.json)."""
import json,math,numpy as np; from pathlib import Path; from pic import PX,PY; from scipy.stats import t as T
RHO=np.hypot(PX,PY)
def load(out): return {x["star"]:x for x in map(json.loads,open(Path(out)/"out.jsonl"))}
def quiet(x,W): c=str(min(max(x["cls"],0),2)); return not x.get("fault") and x["S"]<=W[c]["S"] and x["chi"]<=W[c]["chi"] and W[c]["narrow"]<=x["width"]<=W[c]["wide"]
def kappa(d,W): return np.interp(d,W["at"],W["kappa"])
def lnB(m,x,d,q,W):
    """ln of how much better (or worse) the pictures fit a companion at the distance d (mas) with the light q (array) than none, averaged over all directions"""
    k=np.abs(RHO-d)<=15; 
    while k.sum()<8: k=np.argsort(np.abs(RHO-d))[:8]; k=np.isin(np.arange(len(RHO)),k)
    e=m["e"][k]*math.sqrt(max(x["chi"],1.))*kappa(RHO[k],W); a=m["q"][k]; q=np.atleast_1d(q)
    l=T.logpdf((q[:,None]-a)/e,W["feet"])-T.logpdf(a/e,W["feet"]); return np.logaddexp.reduce(l,1)-math.log(k.sum())
