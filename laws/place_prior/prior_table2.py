"""where_prior.json from the two catalogues of eclipsing pairs (VizieR J/AJ/151/68 and J/ApJS/258/16, fetched 27 December 2026)"""
import csv,json,numpy as np
def rows(f):
    L=[l.rstrip("\n") for l in open(f) if not l.startswith("#") and l.strip()]; h=[x.strip() for x in L[0].split("\t")]; return [dict(zip(h,[x.strip() for x in l.split("\t")])) for l in L[3:]]
K=rows("kepler_eb.tsv"); K=[float(r["Per"]) for r in {r["KIC"]:r for r in K if r["Per"]}.values()]; edges=np.log(np.array([.1,.2,.3,.4,.6,1,1.7,3,5,8,14,25,50,100,300,1000])); n,_=np.histogram(np.log(K),edges); rate=(n+.5)/206150/np.diff(edges); mid=(edges[1:]+edges[:-1])/2
T=rows("tess_eb.tsv"); D=[]
for r in T:
    if not r["Per"]: continue
    p=float(r["Per"]); a=r["Dp-2g"] or r["Dp-pf"]; b=r["Ds-2g"] or r["Ds-pf"]
    for x in (a,b):    # both eclipses make dips with this period
        if x and 0<float(x)<1.2: D.append((p,min(float(x),1.)))
D=np.array(D); pe=[1.,3.,10.]; grid=np.linspace(np.log(1e-4),0,93); law=[]
for k in range(4):
    lo,hi=([0]+pe)[k],(pe+[1e9])[k]; x=np.log(D[(D[:,0]>=lo)&(D[:,0]<hi),1]); w=.3; q=np.exp(-.5*((grid[:,None]-x)/w)**2)+np.exp(-.5*((grid[:,None]+x)/w)**2); q=q.sum(1); q/=np.trapezoid(q,grid); both=len(x)/max(sum(1 for r in T if r["Per"] and lo<=float(r["Per"])<hi),1); law.append((q*both).tolist()); print(lo,hi,len(x),"dips a pair",round(both,2),"depth 5,50,95 %",np.exp(np.percentile(x,[5,50,95])).round(4))
json.dump(dict(what="Eclipsing pairs: for each star and unit of ln period (Kirk et al. 2016, Kepler, 206,150 stars of DR25: Thompson et al. 2018), and the law of ln depth of their dips for periods below 1, 3, 10 days and above (Prsa et al. 2022, TESS; both eclipses). Made by .local/experiments/where/prior_table.py",ln_period=mid.tolist(),pairs_per_star=rate.tolist(),period_edges=pe,ln_depth=grid.tolist(),depth_law=law),open("tree_k/src/astronomy/where_prior.json","w")); print(len(K),"pairs of Kepler, share",round(len(K)/206150,4))
