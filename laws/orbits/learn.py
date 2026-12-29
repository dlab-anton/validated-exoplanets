"""The noise from quiet stars: scatter s of the passages by brightness and the slow wander. learn.py names.json RAW -> law.json, quiet.json"""
import sys; from orbit import *; from path import plain; from scipy.optimize import minimize_scalar,minimize
I=json.load(open(sys.argv[1])); R=[]
for k,i in I.items():
    f=Path(sys.argv[2])/f"{i}.bin"
    if not f.exists(): continue
    try: p=read(f)
    except Exception as e: continue
    if len(p["t"])<20: continue
    X,W=design(p); A=np.c_[X,W]
    def cost(l):    # with the wander free, so that a slow path does not count as scatter
        v=p["e"]**2+math.exp(2*l); D=A/np.sqrt(v)[:,None]; y=p["x"]/np.sqrt(v); b=np.linalg.lstsq(D,y,rcond=None)[0]; return .5*((y-D@b)**2).sum()+.5*np.log(v).sum()+.5*np.linalg.slogdet(D.T@D)[1]
    o=minimize_scalar(cost,bounds=(math.log(1e-3),math.log(50)),method="bounded"); s=math.exp(o.x); v=p["e"]**2+s*s; D=A/np.sqrt(v)[:,None]; C=np.linalg.inv(D.T@D); b=C@(D.T@(p["x"]/np.sqrt(v))); R.append(dict(star=k,g=p["g"],s=s,formal=float(np.median(p["e"])),inner=float(np.median(p["inner"])),wander=b[5:].tolist(),err=np.sqrt(np.diag(C))[5:].tolist(),n=len(p["t"]),plx=float(b[4])))
json.dump(R,open("quiet.json","w")); print(len(R),"stars"); g=np.array([r["g"] for r in R]); s=np.array([r["s"] for r in R]); at=[]; 
for lo,hi in ((5,9),(9,10.5),(10.5,12),(12,13),(13,14),(14,15),(15,16.5)):
    k=(g>=lo)&(g<hi); 
    if k.sum()<10: continue
    l=np.log(s[k]); m=np.median(l); w=1.4826*np.median(np.abs(l-m)); core=np.abs(l-m)<5*max(w,.15); z2=np.array([r["wander"][:2] for r,q in zip(R,k) if q])[core]; e2=np.array([r["err"][:2] for r,q in zip(R,k) if q])[core]; z3=np.array([r["wander"][2:] for r,q in zip(R,k) if q])[core]; e3=np.array([r["err"][2:] for r,q in zip(R,k) if q])[core]
    def var(z,e):    # robust: Student feet, 3
        from scipy.stats import t as T
        q=minimize_scalar(lambda v:-T.logpdf(z.ravel()/np.sqrt(e.ravel()**2+math.exp(2*v)),3).sum()+.5*np.log(e.ravel()**2+math.exp(2*v)).sum(),bounds=(-9,1),method="bounded"); return math.exp(q.x)
    at.append((float(np.median(g[k])),float(np.median(l[core])),float(max(w,.1)),var(z2,e2),var(z3,e3))); print(f"G {lo}-{hi}: {k.sum()} stars, scatter middle {math.exp(m):.4f} mas (x/ {math.exp(w):.2f}), formal {np.median([r['formal'] for r,q in zip(R,k) if q]):.4f}, inside a passage {np.median([r['inner'] for r,q in zip(R,k) if q]):.2f}, outside of the core {(~core).sum()}; wander t^2 {at[-1][3]:.4f} (error {np.median(e2):.4f}), t^3 {at[-1][4]:.4f} (error {np.median(e3):.4f}) mas/yr^n")
a=np.array(at).T; json.dump(dict(g=a[0].tolist(),ln_s=a[1].tolist(),wide_s=a[2].tolist(),wander2=a[3].tolist(),wander3=a[4].tolist(),formal=1.,feet=.05),open("law.json","w"),indent=1)
