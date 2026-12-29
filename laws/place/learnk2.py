"""Second attempt, PLAN_K2.md. where_kepler.json: share of light against distance (parents that are not in the test), and the systematic error of the measured place (80 planets with a mass). PLAN_K.md"""
import json,math,sys,csv; sys.path[:0]=["../tree_k/src/astronomy","../tree_k/src/autolab"]
import numpy as np,where,measure as me; from scipy.optimize import minimize; from pathlib import Path
D=json.load(open("drawk2.json")); loses=lambda q:q["parent"]["flag"]=="0"; D["teach"]=[q for q in D["teach"] if loses(q)]; D["N"]=[q for q in D["N"] if loses(q)]; num=lambda x:float(x) if x not in("",None,"null") else None
def field(q):
    S=[dict(who=r["source_id"],ra=float(r["ra"]),dec=float(r["dec"]),pmra=num(r["pmra"]) or 0.,pmdec=num(r["pmdec"]) or 0.,epoch=2016.,g=num(r["phot_g_mean_mag"]),red=num(r["phot_rp_mean_mag"])) for r in csv.DictReader(open(f"gaia/{q['kic']}.csv"))]; home=(q["ra"],q["dec"]); near=[s for s in S if s["g"] and np.hypot(*me.apart(home,me.moved(s,2000.)))<4 and abs(s["g"]-q["kp"])<1.5]; me.need(near,"the target is not in the list of Gaia"); return S,min(near,key=lambda s:np.hypot(*me.apart(home,me.moved(s,2000.)))+2*abs(s["g"]-q["kp"])),home
if __name__=="__main__":
    X=np.array([(math.log(q["parent"]["dist"]),-math.log10(q["parent"]["ratio"])-.4*q["parent"]["dmag"]) for q in D["teach"] if q["parent"]["ratio"] and q["parent"]["dmag"] is not None]); X=X[np.argsort(X[:,0])]; k=24; knots=[]
    for i in range(0,len(X)-k+1,k//2): a=X[i:i+k]; m=np.median(a[:,1]); knots.append((a[:,0].mean(),min(m,0.),1.4826*np.median(abs(a[:,1]-m))))
    knots=np.array(knots); knots[:,1]=np.minimum.accumulate(knots[:,1]); print(len(X),"parents; arcsec, log10 share, scatter:",[(round(math.exp(a),1),round(b,2),round(c,2)) for a,b,c in knots])
    P=[]
    for q in D["learn"]:
        if q["kp"]<where.FULL_KEPLER: continue
        try: S,t,home=field(q)
        except Exception as e: print(q["koi"],repr(e)[:80]); continue
        P.append((q["off"],q["err"],me.apart(home,me.moved(t,2011.4)),q["koi"]))
    T=1/(len(P)+2); f=lambda c:-sum(where.ln_offset(o,e,p,dict(common=c,tail=T)) for o,e,p,_ in P); C=[0.,.02,.05,.1,.15,.2,.3,.5]; cost=[f(c) for c in C]; print(len(P),"planets; cost against the width of a systematic error:",[(c,round(x,1)) for c,x in zip(C,cost)]); c=C[int(np.argmin(cost))]; z=sorted((float(np.hypot(*((np.array(o)-p)/e))),k,np.round(np.array(o)-p,2).tolist()) for o,e,p,k in P)[-5:]; print("farthest, in errors:",z)
    from parents import table
    place={r["KIC"]:(float(r["RAh"]),float(r["DEJ2000"])) for r in table(1) if r["KIC"] and r["RAh"]}; Y=[]
    for q in D["teach"]:
        if q["parent"]["pkic"] not in place or q["kp"]<where.FULL_KEPLER: continue
        v=np.array(me.apart((q["ra"],q["dec"]),place[q["parent"]["pkic"]])); d=float(np.hypot(*v)); o=np.array(q["off"]); Y.append((math.log(d),d,o@v/d,(o[0]*v[1]-o[1]*v[0])/d,np.mean(np.square(q["err"]))+.3**2))    # .3: how well the Kepler Input Catalog places a star, as the pairs of table and offset show below
    Y=np.array(sorted(Y)); way=[]
    for i in range(0,len(Y)-29,15):
        w=Y[i:i+30]; d,par,per,e2=w[:,1],w[:,2],w[:,3],w[:,4]
        def cost(x):
            ex,r,a,b=1/(1+math.exp(-x[0])),x[1],math.exp(x[2]),math.exp(x[3]); A=math.log(ex+1e-12)-.5*((par-d)**2+per**2)/e2-np.log(e2); B=math.log(1-ex+1e-12)-.5*((par-r*d)**2/(a*a+e2)+per**2/(b*b+e2))-.5*np.log((a*a+e2)*(b*b+e2)); return -np.logaddexp(A,B).sum()
        best=min((minimize(cost,[p,r,1.,1.],method="Nelder-Mead",bounds=[(-6,6),(-.2,1.3),(-1.5,3.),(-1.5,3.)],options=dict(maxiter=4000,xatol=1e-3,fatol=1e-3)) for p in(-2.,1.) for r in(.2,.5,.9)),key=lambda b:b.fun); x=best.x; way.append((w[:,0].mean(),1/(1+math.exp(-x[0])),x[1],math.exp(x[2]),math.exp(x[3])))
    print(len(Y),"parents; (arcsec, exact, part of the way, width along, beside):",[(round(math.exp(a),1),*(round(float(q),2) for q in b)) for a,*b in way]); W=np.array(way).T.tolist()
    json.dump(dict(common=c,tail=round(T,4),way=dict(zip(("ln_arcsec","exact","part","along","beside"),W)),ln_arcsec=[math.log(.01)]+knots[:,0].tolist(),log_share=[0.]+knots[:,1].tolist(),scatter=[knots[0,2]]+knots[:,2].tolist(),what=f"arcsec. The systematic error of the place in DR25 from {len(P)} KOIs with a measured mass; the share of a neighbour's light from {len(X)} parents of false KOIs (Coughlin et al. 2014). .local/experiments/where/kepler: PLAN_K2.md, learnk2.py"),open("../tree_k/src/astronomy/where_kepler.json","w"),indent=1)
