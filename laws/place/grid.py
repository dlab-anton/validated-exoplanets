"""PLAN_G.md, 1 and 2. argv: processes. Images of the 59 planets that taught the method."""
import sys,glob,pickle,json,math; sys.path[:0]=["tree_k/src/astronomy","tree_k/src/autolab"]
import numpy as np,where; from multiprocessing import Pool; from scipy.optimize import minimize
load=lambda f:pickle.load(open(f,"rb"))
def odds(a):
    f,step,fines,law=a; im,stars,i,d,e,o,_=load(f); where.STEP=step
    try: V=[where.Place(x,stars[i],d,e/d) for x in im]
    except Exception as x: return None
    out=[]
    for q in fines:
        where.FINE=q; where.common.cache_clear(); r=where.source(im,stars,stars[i],d,e,o["period"],law=law,views=V); t=next(s for s in r["stars"] if s["target"]); w=lambda s:math.log(max(s["prior"],1e-300))+s["ln_like"]; near=[w(s)-w(t) for s in r["stars"] if not s["target"]]; out.append((r["word"],max(near) if near else -999))
    return f,out
def places(a):
    f,step,fine=a; im,stars,i,d,e,o,_=load(f); where.STEP,where.FINE=step,fine; u=where.around()
    try: return [((lambda v:(v.near(0,0,u),v.bad))(where.Place(x,stars[i],d,e/d))) for x in im]
    except Exception: return None
def cost(a):
    S,c,e,nu,fine,T=a; where.FINE=fine; L=sum(np.logaddexp(math.log1p(-T)+where.blurred(g,e),math.log(T)+b) for g,b in S)
    if nu<200: p=where.common(c,nu)
    else:
        n=len(L); u=where.around(); x=(u[:,None]+(np.arange(5)-2)/5*fine).ravel(); q=np.exp(-.5*x*x/c**2).reshape(n,5).sum(1); p=np.log(np.maximum(q[:,None]*q,1e-300)); p-=np.logaddexp.reduce(p.ravel())
    return float(np.logaddexp.reduce((L+p).ravel()))
if __name__=="__main__":
    F=sorted(glob.glob("learn_img/run/P*.pkl")); fines=[1.3125/2**k for k in range(4)]
    with Pool(int(sys.argv[1])) as p:
        keep={}
        for step in (2.625,):
            R=[r for r in p.map(odds,[(f,step,fines,where.LAW) for f in F]) if r]; keep[step]=R; A=np.array([[x[1] for x in r[1]] for r in R]); live=np.abs(A[:,-1])<15
            print("STEP",step,len(R),"planets; largest change of ln odds at the next halving of FINE",[(round(fines[k],3),round(float(np.abs(A[live,k]-A[live,k+1]).max()),3)) for k in range(3)],"words",[[r[1][k][0] for r in R].count("ON TARGET") for k in range(4)],[[r[1][k][0] for r in R].count("OTHER STAR") for k in range(4)],flush=True)
            if step!=5.25: B=np.array([[x[1] for x in r[1]] for r in last]); print("   against the STEP before, at the finest FINE: largest change",round(float(np.abs(A[live,-1]-B[live,-1]).max()),3),"words that differ",sum(a[1][-1][0]!=b[1][-1][0] for a,b in zip(R,last)),flush=True)
            last=R
        pickle.dump(keep,open("grid_c.pkl","wb"))
