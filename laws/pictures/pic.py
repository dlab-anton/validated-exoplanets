"""The pictures of one star (EPOCH_IMAGE) -> for every place around it the light q of a companion there (share of the star's light) and its error. PLAN.md. Grown out of bulk/pictures/look.py.
pic.py LIST.json(name->number) RAW OUT PROCESSES"""
import sys,json,math,os; from pathlib import Path; import numpy as np
KNOT,EDGE,STEP,REACH=25.,540.,25.,1000.
ax=np.arange(-REACH-100,REACH+100+1,STEP); gx,gy=np.meshgrid(ax,ax); rr=np.hypot(gx,gy); IN=(rr<=REACH+60)&(rr>=20); PX,PY=gx[IN],gy[IN]; FINE=np.arange(-2400,2401,2.)
def spline(x):
    n=int(2*EDGE/KNOT)+3; u=(x+EDGE)/KNOT; i=np.floor(u).astype(int); t=u-i; B=np.zeros((len(x),n)); w=[(1-t)**3/6,(3*t**3-6*t**2+4)/6,(-3*t**3+3*t**2+3*t+1)/6,t**3/6]; ok=(u>=0)&(i<n-3); k=np.where(ok)[0]
    for a in range(4): B[k,i[k]+a]=w[a][k]
    return B
def read(path):
    from astropy.io import fits
    with fits.open(path) as h: d=h[1].data; rows=[{k:np.array(r[k]) for k in ("transit_id","ccd_row","g_class","gates","af19_samples","background_err","scan_pos_angle","n_samp_al","n_samp_ac","sample_pos_al","sample_size_al","sample_pos_ac","sample_size_ac","ccd_acq_flags")} for r in d]
    out=[]
    for j,r in enumerate(rows):
        s,at=r["af19_samples"].astype(float),0
        if len(r["n_samp_al"])<10: continue
        for a in range(1,10):
            na,nc=int(r["n_samp_al"][a]),int(r["n_samp_ac"][a]); q=s[at:at+na*nc]; at+=na*nc
            if a<2 or na<10 or len(q)<na*nc or not np.isfinite(q).all() or not np.isfinite(r["scan_pos_angle"][a]) or not np.isfinite(r["sample_pos_al"][a]): continue
            y=q.reshape(na,nc).sum(1); x=r["sample_pos_al"][a]+np.arange(na)*r["sample_size_al"][a]; ac=r["sample_pos_ac"][a]+(np.arange(nc)-.5)*r["sample_size_ac"][a]; out.append(dict(j=j,a=a,fov=int(r["transit_id"]>>15&3),t=float(int(r["transit_id"])>>17)*204.8e-6/86400/365.25,gate=int(r["gates"][a]) if len(r["gates"])>a else 0,x=x,y=y,psi=math.radians(float(r["scan_pos_angle"][a])),var=np.maximum(q,0).reshape(na,nc).sum(1)+nc*20.,ac=(float(ac[0]),float(ac[-1]+r["sample_size_ac"][a]))))
    return out,len(rows),int(np.median([r["g_class"] for r in rows])) if rows else -1
def needle(y):
    """A sample that shines alone. The image of a star is about two samples wide"""
    z=y-y.min(); a=np.r_[0,z[:-1]]; b=np.r_[z[1:],0]; k=np.arange(1,len(z)-1); return bool(np.any((z[k]>.05*z.max())&(np.maximum(a,b)[k]<.1*z[k])))
def spoiled(G,L):
    """Leaves out windows that miss star + companion by more than six times the middle of all, at most one in twenty"""
    z=[]
    for g,some in G.items():
        F=spline(FINE)@L[g]
        for p in some: r=(p["clean"]-p["h"]*np.interp(p["x"]-p["s"],FINE,F)-p["b"])/p["h"]; p["miss"]=float(np.sqrt(r@r/len(r))); z.append(p["miss"])
    z=np.sort(z); edge=max(6*np.median(z),z[-1-len(z)//20]); n=0
    for g in list(G): k=[p for p in G[g] if p["miss"]<=edge]; n+=len(G[g])-len(k); G[g]=k
    return n
def templates(G,data):
    L={}
    for g,some in G.items():
        X=np.concatenate([p["x"]-p["s"] for p in some]); Y=np.concatenate([(p[data]-p["b"])/p["h"] for p in some]); W=np.concatenate([p["h"]**2/p["var"] for p in some]); B=spline(X); A=(B*W[:,None]).T@B; L[g]=np.linalg.solve(A+np.eye(len(A))*A.trace()/len(A)*1e-7,(B*W[:,None]).T@Y)
    return L
def fitted(G,L,data,steps=1):
    for g,some in G.items():
        F=spline(FINE)@L[g]; D=np.gradient(F,2.)
        for p in some:
            for _ in range(steps): u=p["x"]-p["s"]; w=np.sqrt(1/p["var"]); m,dm=np.interp(u,FINE,F),np.interp(u,FINE,D); h,ds,b=np.linalg.lstsq(np.stack([m,-dm*p["h"],np.ones(len(u))],1)*w[:,None],p[data]*w,rcond=None)[0]; p["h"],p["b"]=max(h,1.),b; p["s"]+=float(np.clip(ds,-30,30))
def maps(G,L):
    """q and its error for every place, after taking out height, shift and background of each window and a change of the image that all windows share"""
    top=np.zeros(len(PX)); low=np.zeros(len(PX)); left=0.; dof=0
    for g,some in G.items():
        F=spline(FINE)@L[g]; D=np.gradient(F,2.); Rs,Bs,Cs=[],[],[]
        for p in some:
            u=p["x"]-p["s"]; w=np.sqrt(1/p["var"])*(np.abs(u)<EDGE); B=spline(u); m,dm=np.interp(u,FINE,F),np.interp(u,FINE,D); Q,_=np.linalg.qr(np.stack([m,dm,np.ones(len(u))],1)*w[:,None]); off=lambda z:z-Q@(Q.T@z)
            far=PX*math.sin(p["psi"])+PY*math.cos(p["psi"]); C=F[np.clip(np.rint((u[:,None]-far[None]-FINE[0])/2.).astype(int),0,len(FINE)-1)]; Rs.append(off((p["y"]-p["h"]*m-p["b"])*w)); Bs.append(off(B*p["h"]*w[:,None])); Cs.append(off(C*p["h"]*w[:,None])); dof+=(w>0).sum()-3
        r,B,C=np.concatenate(Rs),np.concatenate(Bs),np.concatenate(Cs); U,s,_=np.linalg.svd(B,full_matrices=False); U=U[:,s>1e-6*s[0]]; r=r-U@(U.T@r); C=C-U@(U.T@C); dof-=U.shape[1]; left+=r@r; top+=r@C; low+=(C*C).sum(0)
    chi=left/max(dof,1); return np.where(low>0,top/np.maximum(low,1e-12),0.),1/np.sqrt(np.maximum(low,1e-12)),chi,dof
def scatter(G,L,data):
    """How far samples miss the model beyond the noise of the photons, by their place under the image, as a share of the light"""
    for g,some in G.items():
        F=spline(FINE)@L[g]; at=np.arange(-EDGE,EDGE+1,60.); miss=[[] for _ in at]
        for p in some:
            u=p["x"]-p["s"]; z=(p[data]-p["h"]*np.interp(u,FINE,F)-p["b"])/p["h"]; i=np.clip(np.rint((u+EDGE)/60.).astype(int),0,len(at)-1)
            for a,b,c in zip(i,z,p["var0"]/p["h"]**2): miss[a].append((b*b,c))
        extra=np.array([max(np.median([b for b,_ in m])/.455-np.median([c for _,c in m]),0.) if len(m)>8 else 1. for m in miss])
        for p in some: p["var"]=p["var0"]+p["h"]**2*np.interp(p["x"]-p["s"],at,extra)
def star(path):
    P,passages,cls=read(path); n0=len(P); P=[p for p in P if p["y"].max()>0 and 1<=int(np.argmax(p["y"]))<len(p["y"])-1 and p["gate"]<100 and not needle(p["y"])]
    if len(P)<40: return dict(fault=f"only {len(P)} profiles",passages=passages,cls=cls),None
    for p in P: k=int(np.argmax(p["y"])); a,b,c=np.log(np.maximum(p["y"][k-1:k+2],1.)); p["s"]=p["x"][k]+(p["x"][1]-p["x"][0])*.5*(a-c)/min(a-2*b+c,-1e-6); p["h"]=p["y"].max(); p["b"]=max(np.min(p["y"]),0.); p["var0"]=p["var"]; p["clean"]=p["y"]
    G={}
    for p in P: G.setdefault((p["a"],p["fov"]%2),[]).append(p)
    G={g:s for g,s in G.items() if len(s)>=6}; n=0
    gone=n0-len(P)
    for turn in range(5):
        L=templates(G,"clean"); fitted(G,L,"clean")
        if turn>1: gone+=spoiled(G,L); G={g:s for g,s in G.items() if len(s)>=6}
    found=[]
    for again in range(6):    # a companion that stands out is taken out of what the star's own image is learned from
        scatter(G,L,"clean"); L=templates(G,"clean"); fitted(G,L,"clean"); q,e,chi,dof=maps(G,L); S=np.where(q>0,(q/e)**2/max(chi,1.),0.); k=int(np.argmax(S)); found.append((float(np.hypot(PX[k],PY[k])),float(np.degrees(np.arctan2(PX[k],PY[k]))),float(q[k]),float(S[k])))
        if S[k]<100 or q[k]<=0 or len(found)>1 and abs(found[-1][2]/found[-2][2]-1)<.03 and abs(found[-1][0]-found[-2][0])<30: break
        for g,some in G.items():
            F=spline(FINE)@L[g]
            for p in some: far=PX[k]*math.sin(p["psi"])+PY[k]*math.cos(p["psi"]); p["clean"]=p["y"]-p["h"]*min(q[k],1.5)*np.interp(p["x"]-p["s"]-far,FINE,F)
        for _ in range(2): L=templates(G,"clean"); fitted(G,L,"clean")
        gone+=spoiled(G,L); G={g:s for g,s in G.items() if len(s)>=6}
    fw=float(np.mean([np.ptp(FINE[(F:=spline(FINE)@l)>F.max()/2]) for l in L.values()]))
    return dict(S=found[-1][3],arcsec=found[-1][0]/1000,angle=found[-1][1],q=found[-1][2],found=found,chi=float(chi),spoiled=gone,profiles=sum(map(len,G.values())),passages=passages,cls=cls,width=fw,light=float(np.median([p["h"] for p in P])),years=float(np.ptp([p["t"] for p in P]))),dict(q=q.astype("f4"),e=e.astype("f4"))
def one(a):
    k,i,raw,out=a; p=Path(raw)/f"{i}.bin"
    if not p.exists(): return dict(star=k,id=i,fault="no file")
    f=Path(out)/f"{i}.npz"
    try:
        x,m=star(p)
        if m: np.savez_compressed(f,**m)
        return dict(star=k,id=i,**x)
    except Exception as ex: return dict(star=k,id=i,fault=f"{type(ex).__name__}: {str(ex)[:150]}")
if __name__=="__main__":
    from multiprocessing import Pool
    I=json.load(open("ids.json")); L=json.load(open(sys.argv[1])); raw,out=sys.argv[2:4]; os.makedirs(out,exist_ok=True); O=Path(out)/"out.jsonl"; done={json.loads(l)["star"] for l in open(O)} if O.exists() else set(); todo=[(k,I[k],raw,out) for k in L if k not in done and (Path(raw)/f"{I[k]}.bin").exists()]
    with Pool(int(sys.argv[4])) as pool,open(O,"a") as h:
        for x in pool.imap_unordered(one,todo): h.write(json.dumps(x)+"\n"); h.flush()
