"""Contrast in Gaia's G against the contrast of the surveys, from pairs that DR4 lists apart (no picture used)."""
import json,csv,numpy as np; from scipy.optimize import minimize; from scipy.stats import t as T
ids=json.load(open("ids.json")); st=json.load(open("stars.json")); C=json.load(open("confirmed.json")); R=[]
for r in csv.DictReader(open("pairs.csv")):
    k=r["star"]
    if k not in ids: continue
    s=st[k]; a=next(x for x in s if x["id"]==ids[k]); 
    import math
    for b in s:
        if b is a: continue
        sep=float(r["sep"]); 
        # the place of both in the list counts from the survey's place, so the distance is only bounded; take the one whose bounds hold it
        if abs(a["arcsec"]-b["arcsec"])-.1<=sep<=a["arcsec"]+b["arcsec"]+.15 and sep<2.6 and b["arcsec"]<sep+.6: R.append((k,sep,float(r["dm"]),b["g"]-a["g"],r["src"],C.get(f"{k}|{r['sep']}",{}).get("state","ALONE")))
from collections import Counter
n=Counter(r[0] for r in R); R=[r for r in R if n[r[0]]==1]; dm=np.array([r[2] for r in R]); dg=np.array([r[3] for r in R]); print(len(R),"pairs listed apart in DR4")
f=lambda v,ok:-T.logpdf(dg[ok]-v[0]-v[1]*dm[ok],2.5,scale=math.exp(v[2])).sum()
for name,ok in (("all",dm<9),("Robo",np.array([r[4]=="Robo-AO" for r in R])),("SOAR",np.array([r[4]!="Robo-AO" for r in R])),("closer 1",np.array([r[1]<1 for r in R])),("confirmed",np.array([r[5]=="CONFIRMED" for r in R]))):
    if ok.sum()>8: v=minimize(f,[0,1,-1],args=(ok,),method="Nelder-Mead").x; print(name,ok.sum(),f"dG = {v[0]:.2f} + {v[1]:.2f} dm, scatter {math.exp(v[2]):.2f} (Student, 2.5)",np.quantile(dg[ok]-v[0]-v[1]*dm[ok],[.025,.16,.5,.84,.975]).round(2))
json.dump(dict(R=R),open("band.json","w"))
