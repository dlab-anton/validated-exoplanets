"""The test of PLAN_K2.md. argv: test | learn"""
import json,math,sys,collections,csv; sys.path[:0]=["../tree_k/src/astronomy","../tree_k/src/autolab"]
import numpy as np,where,measure as me; from scipy.stats import beta; from learnk2 import field,D; from parents import table
def cp(k,n): return f"{k} of {n} ({100*k/n:.1f} %, {0 if k==0 else 100*beta.ppf(.025,k,n-k+1):.1f}-{100 if k==n else 100*beta.ppf(.975,k+1,n-k):.1f})"
place={r["KIC"]:(float(r["RAh"]),float(r["DEJ2000"])) for r in table(1) if r["KIC"] and r["RAh"]}
def ask(q):
    S,t,home=field(q); return where.by_kepler(dict(off=q["off"],err=q["err"],depth=q["depth"],period=q["P"],magnitude=q["kp"]),S,t,home),S,t
R={"P":[],"N":[]}; lost=collections.Counter()
for k,L in (("P",D["P"] if sys.argv[1]=="test" else D["learn"]),("N",D["N"][:120] if sys.argv[1]=="test" else D["teach"])):
    for q in L:
        if len(R[k])==120: break
        try: a,S,t=ask(q)
        except Exception as e: lost[k,str(e)[:60]]+=1; continue
        R[k].append((q,a,S,t))
want=dict(P="ON TARGET",N="OTHER STAR"); bad=dict(P="OTHER STAR",N="ON TARGET"); print("left out:",dict(lost)); print("| set | right | wrong | not decided |\n|---|---|---|---|")
for k in "PN": c=collections.Counter(a["word"] for _,a,_,_ in R[k]); n=len(R[k]); print(f"| {k} | {cp(c[want[k]],n)} | {cp(c[bad[k]],n)} | {cp(c['NOT DECIDED'],n)} |")
hit=0; tot=0; miss=[]
for q,a,S,t in R["N"]:
    p=place.get(q["parent"]["pkic"]); b=next((s for s in a["stars"] if not s["target"]),None)
    if not p or not b: continue
    s=next(s for s in S if s["who"]==b["who"]); d=float(np.hypot(*me.apart(p,me.moved(s,2000.)))); tot+=1; hit+=d<1.5
    if d>=1.5: miss.append((q["koi"],a["word"],round(q["parent"]["dist"],1),round(b["arcsec"],1),round(d,1),round(b["chance"],2)))
print("the likeliest other star is the named parent:",cp(hit,tot)); print("  not:",miss[:20])
for k in "PN":
    for q,a,S,t in R[k]:
        if a["word"]!=want[k]: print("  ",k,q["koi"],q.get("name",""),a["word"],f"target {a['target']:.3g}","Kp",q["kp"],"measured",np.round(q["off"],2).tolist(),"+-",np.round(q["err"],2).tolist(),"ppm",round(q["depth"]*1e6),[(s["who"][-5:],round(s["arcsec"],1),"%.2g"%s["chance"],round(s["needs"],3)) for s in a["stars"] if not s["target"]][:2],("parent %.1f\""%q["parent"]["dist"]) if k=="N" else "","no star there" if a["no_star_there"] else "")
print("honest: stated chance of error of the decided ones: P",round(sum(a["others"] for _,a,_,_ in R["P"] if a["word"]=="ON TARGET"),3),"N",round(sum(a["target"] for _,a,_,_ in R["N"] if a["word"]=="OTHER STAR"),3))
