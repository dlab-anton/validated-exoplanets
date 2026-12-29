"""Borders of quiet stars and the systematic error, from the single stars of the teaching half. learn_pic.py OUT -> law_pic.json"""
import sys; from law import *; from scipy.optimize import minimize
S=json.load(open("split.json")); O=load(sys.argv[1]); X=[x for k,x in O.items() if k.startswith("single") and S[k]=="teach" and not x.get("fault")]; W={}
for c in (0,1,2):
    s=[x for x in X if min(max(x["cls"],0),2)==c]; s=s if len(s)>=20 else X; hi=lambda v:float(np.quantile(v,.99,method="higher")); 
    # single stars of SOAR hold some real pairs too: one of 100 is asked of the stars after those are cut that lie outside of 5 robust widths in ln
    def cut(v,q=.99): l=np.log(np.asarray(v)+1); m=np.median(l); w=1.4826*np.median(np.abs(l-m)); return float(np.quantile(np.asarray(v)[np.abs(l-m)<5*w],q,method="higher" if q>.5 else "lower")),int((np.abs(l-m)>=5*w).sum())
    W[str(c)]=dict(S=cut([x["S"] for x in s])[0],chi=cut([x["chi"] for x in s])[0],wide=cut([x["width"] for x in s])[0],narrow=cut([x["width"] for x in s],.01)[0],stars=len(s),cut=[cut([x[k] for x in s])[1] for k in ("S","chi","width")])
Q=[x for x in X if quiet(x,W)]; M=[(x,np.load(Path(sys.argv[1])/f"{x['id']}.npz")) for x in Q]; at=np.array([50,80,120,170,240,340,480,680,1000.]); Z=[]
for x,m in M: z=(m["q"].astype(float)/m["e"]/math.sqrt(max(x["chi"],1.))); Z.append([z[(RHO>=a*.85)&(RHO<a*1.18)] for a in at])
n=len(at)
def cost(v): nu=math.exp(v[-1])+1; return sum(-T.logpdf(z/math.exp(v[i]),nu).mean()+v[i] for s in Z for i,z in enumerate(s))
best=None
from scipy.optimize import minimize_scalar
for nu in (1.5,2,2.5,3,4,6,10,30):    # each distance has its own width; the feet are common
    k=[minimize_scalar(lambda v:sum(-T.logpdf(s[i]/math.exp(v),nu).mean()+v for s in Z),bounds=(-2,3),method="bounded") for i in range(n)]; c=sum(q.fun for q in k); print("feet",nu,"cost",round(c,2),"kappa",np.exp([q.x for q in k]).round(2)); best=(c,nu,[q.x for q in k]) if best is None or c<best[0] else best
W.update(at=at.tolist(),kappa=np.exp(best[2]).tolist(),feet=float(best[1]),quiet=len(Q),of=len(X)); json.dump(W,open("law_pic.json","w"),indent=1); print(json.dumps(W))
