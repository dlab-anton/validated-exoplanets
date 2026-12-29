"""One equation (PLAN.md): five free parameters + orbit of the centre of light + noise. B(period, contrast)."""
import json,math,numpy as np; from pathlib import Path; from path import read,design
REL=json.load(open(Path(__file__).with_name("relation.json"))); MASS,MAG=np.array(REL["mass"]),np.array(REL["mag"]); keep=np.r_[True,np.diff(MAG)<0]; MASS,MAG=MASS[keep],MAG[keep]
LAW=json.load(open(Path(__file__).with_name("law.json"))) if Path(__file__).with_name("law.json").exists() else None
mag=lambda m:np.interp(m,MASS,MAG); mass=lambda M:np.interp(-M,-MAG,MASS)
def companion(M1,dm):    # dm in red light -> (mass of the companion, its share of the light in G)
    m2=mass(mag(M1)+dm); return m2,1/(1+10**(.4*(.03+1.04*dm if dm>.3 else dm*1.14)))
def eccentric(P,n,rng):    # Moe & Di Stefano 2017, M1 below 3
    eta=.6-.7/(np.log10(P)-.5); top=1-(P/2.)**(-2/3); return top*rng.random(n)**(1/(1+max(eta,-.9)))
def solve(M,e):
    E=M+e*np.sin(M)
    for _ in range(12): E=E-(E-e*np.sin(E)-M)/(1-e*np.cos(E))
    return E
def orbits(P,n,rng,t,e=None,omega=None,T=None,cosi=None,node=None,mid=2017.5):
    """Relative orbits of size 1: offsets of the companion east and north (n x times), and its distance on the sky at mid mission"""
    e=eccentric(P,n,rng) if e is None else np.broadcast_to(e,n)
    om=rng.uniform(0,2*np.pi,n) if omega is None else np.broadcast_to(omega,n); Om=rng.uniform(0,2*np.pi,n) if node is None else np.broadcast_to(node,n); c=rng.uniform(-1,1,n) if cosi is None else np.broadcast_to(cosi,n)
    y=P/365.25; M0=rng.uniform(0,2*np.pi,n) if T is None else 2*np.pi*(mid-np.broadcast_to(T,n))/y; tt=np.r_[mid,t]-mid; E=solve(np.remainder(M0[:,None]+2*np.pi*tt/y,2*np.pi),e[:,None]*np.ones(len(tt))); X=np.cos(E)-e[:,None]; Y=np.sqrt(1-e[:,None]**2)*np.sin(E)
    co,so,cO,sO=np.cos(om)[:,None],np.sin(om)[:,None],np.cos(Om)[:,None],np.sin(Om)[:,None]; u,v=X*co-Y*so,(X*so+Y*co)*c[:,None]; ra,de=u*sO+v*cO,u*cO-v*sO; return ra[:,1:],de[:,1:],np.hypot(ra[:,0],de[:,0])
class Star:
    """Weights for a grid of scatter s, with everything that is free taken out."""
    def __init__(self,p,law=LAW,s=None):
        self.p=p; X,W=design(p); f=lambda k:np.interp(p["g"],law["g"],law[k]); self.s=np.exp(f("ln_s")+f("wide_s")*np.linspace(-2.5,2.5,11)) if s is None else np.atleast_1d(s); wt=-.5*np.linspace(-2.5,2.5,11)**2 if s is None else np.zeros(len(self.s)); wt=np.logaddexp(wt,math.log(law.get("feet",.05))) if s is None else wt
        self.P=[]; self.ln=[]; w2,w3=f("wander2")**2,f("wander3")**2; V=np.array([w2,w2,w3,w3])
        for s_,l in zip(self.s,wt):
            C=np.diag((law["formal"]*p["e"])**2+s_**2)+(W*V)@W.T; Ci=np.linalg.inv(C); A=X.T@Ci@X; Pm=Ci-Ci@X@np.linalg.solve(A,X.T@Ci); self.P.append(Pm); self.ln.append(l-.5*(p["x"]@Pm@p["x"]+np.linalg.slogdet(C)[1]+np.linalg.slogdet(A)[1]))
        self.ln=np.array(self.ln); self.one=np.logaddexp.reduce(self.ln)
    def gain(self,u,size):
        """ln p(path | orbit)/p(path | none) for every unit orbit u (n x passages, along the scan) and every size (mas of the centre of light): n x sizes"""
        out=None
        for P,l in zip(self.P,self.ln): a,b=u@(P@self.p["x"]),((u@P)*u).sum(1); z=l+np.outer(a,size)-.5*np.outer(b,size**2); out=z if out is None else np.logaddexp(out,z)
        return out-self.one
def along(p,ra,de): return ra*np.sin(p["psi"])+de*np.cos(p["psi"])
DM=np.arange(0,8.01,.5)
def table(p,M1,plx,law=LAW,periods=None,n=600,near=60.,seed=1):
    """For each period and contrast: mean weight of the orbits that stand closer than `near` mas, and their share"""
    S=Star(p,law); rng=np.random.default_rng(seed); periods=10**np.arange(3.0,7.01,.2) if periods is None else periods; B=np.full((len(periods),len(DM)),np.nan); share=np.zeros_like(B); c=[companion(M1,d) for d in DM]
    for i,P in enumerate(periods):
        ra,de,far=orbits(P,n,rng,p["t"]); a=np.array([((M1+m)*(P/365.25)**2)**(1/3)*plx for m,_ in c]); size=np.array([a_*(m/(M1+m)-F) for a_,(m,F) in zip(a,c)]); g=S.gain(along(p,ra,de),size); ok=np.outer(far,a)<near; share[i]=ok.mean(0); k=share[i]>0; B[i,k]=np.exp(np.logaddexp.reduce(np.where(ok,g,-np.inf),0)[k])/ok.sum(0)[k]
    return periods,DM,B,share
