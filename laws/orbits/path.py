"""The path of one star out of EPOCH_ASTROMETRY of Gaia DR4: one place along the scan for each passage."""
import numpy as np,math
def read(path):
    from astropy.io import fits
    with fits.open(path) as h: d=h[1].data; rows=[{k:np.array(r[k]) for k in ("transit_id","obs_time_tcb","scan_pos_angle","parallax_factor_al","centroid_pos_al","centroid_pos_error_al","ipd_error_al","used_by_agis_al","multipeak","blended","g_mag","g_class","agis_source_excess_noise","nu_eff_used_in_astrometry")} for r in d]
    T=[]; lost=dict(unused=0,double=0)
    for r in rows:
        n=min(len(r["obs_time_tcb"]),len(r["centroid_pos_al"]),len(r["used_by_agis_al"]),len(r["scan_pos_angle"]),len(r["centroid_pos_error_al"])); 
        if not n: continue
        x,e,u=r["centroid_pos_al"][:n].astype(float),r["centroid_pos_error_al"][:n].astype(float),r["used_by_agis_al"][:n].astype(int)==84; ok=u&np.isfinite(x)&np.isfinite(e)&(e>0)
        if r["multipeak"] or r["blended"]: lost["double"]+=1; continue
        if ok.sum()<3: lost["unused"]+=1; continue
        a=np.radians(r["scan_pos_angle"][:n][ok].astype(float)); t=r["obs_time_tcb"][:n][ok].astype(float)*1e-9/86400/365.25+2010.; w=1/e[ok]**2; m=(w*x[ok]).sum()/w.sum(); T.append((w@t/w.sum(),math.atan2(w@np.sin(a),w@np.cos(a)),float(r["parallax_factor_al"]),m,w.sum()**-.5,math.sqrt(max(np.mean(((x[ok]-m)/e[ok])**2)*ok.sum()/(ok.sum()-1),0)),ok.sum(),float(r["agis_source_excess_noise"])))
    T=np.array(T,float).reshape(-1,8); return dict(t=T[:,0],psi=T[:,1],f=T[:,2],x=T[:,3],e=T[:,4],inner=T[:,5],n=T[:,6],noise=T[:,7],g=float(np.nanmedian([r["g_mag"] for r in rows])),passages=len(rows),lost=lost)
def design(p,mid=2017.5):
    s,c,t=np.sin(p["psi"]),np.cos(p["psi"]),p["t"]-mid; return np.stack([s,c,t*s,t*c,p["f"]],1),np.stack([t*t*s,t*t*c,t**3*s,t**3*c],1)
def plain(p):
    X,_=design(p); w=1/p["e"]; b=np.linalg.lstsq(X*w[:,None],p["x"]*w,rcond=None)[0]; r=p["x"]-X@b; return b,r
