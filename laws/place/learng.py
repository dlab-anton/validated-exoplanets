"""PLAN_G.md, 2: the widths anew with the fine sum. argv: processes STEP FINE. The form is that of learn2.py: tail 1/(sectors+2), and the laws with feet 1, 2, 4 and a normal one."""
import sys,json,math,numpy as np; sys.argv_=sys.argv
from grid import *
if __name__=="__main__":
    n,step,fine=int(sys.argv[1]),float(sys.argv[2]),float(sys.argv[3]); F=sorted(glob.glob("learn_img/run/P*.pkl"))
    with Pool(n) as p:
        R=[r for r in p.map(places,[(f,step,fine) for f in F],chunksize=1) if r]; T=1/(sum(map(len,R))+2); print(len(R),"planets",sum(map(len,R)),"sectors",flush=True)
        low=math.log(fine/3)    # below a third of a cell the blur is none
        for nu in (1,2,4,300):
            f=lambda q:-sum(p.map(cost,[(r,math.exp(q[0]),math.exp(q[1]),nu,fine,T) for r in R],chunksize=4)); b=minimize(f,[-1.5,-.6],method="Nelder-Mead",bounds=[(low,3),(low,3)],options=dict(maxiter=60,xatol=.03,fatol=.03)); print(f"nu {nu}: common {math.exp(b.x[0]):.3f}, each {math.exp(b.x[1]):.3f}, cost {b.fun:.2f}, evaluations {b.nfev}",flush=True)
        print("the law in use: cost",round(-sum(p.map(cost,[(r,.15,.56,1,fine,T) for r in R],chunksize=4)),2),flush=True)
