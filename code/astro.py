"""Astrometria por passagem do Gaia DR4 + desvio de microlente. uso: import"""
import numpy as np,warnings,os,sys; warnings.filterwarnings('ignore')
from astropy.io.votable import parse_single_table
import lente2 as L2
def passagens(i,verb=False):
    T=parse_single_table(f'ast/{i}.xml').array; o=[]
    for r in T:
        w=np.array(np.ma.filled(r['centroid_pos_al'],np.nan),float); e=np.array(np.ma.filled(r['centroid_pos_error_al'],np.nan),float); fl=np.array(r['ccd_proc_flags']); use=np.array(np.ma.filled(r['used_by_agis_al'],False),bool)
        th=np.array(r['scan_pos_angle'],float); t=np.array(r['obs_time_tcb'],float)
        k=np.isfinite(w)&np.isfinite(e)&(e>0)
        if k.sum()<3: continue
        m=np.median(w[k]); s=1.4826*np.median(abs(w[k]-m))+1e-3; k&=abs(w-m)<4*max(s,np.median(e[k]))
        if k.sum()<3: continue
        p=1/e[k]**2; a=(w[k]*p).sum()/p.sum(); ef=np.sqrt(1/p.sum()); es=w[k].std(ddof=1)/np.sqrt(k.sum())
        o.append((55197+t[k].mean()/1e9/86400+ (float(r['obs_time_bary_corr']) if np.isfinite(r['obs_time_bary_corr']) else 0)/1e9/86400,a,max(ef,es),np.radians(th[k].mean()),float(r['parallax_factor_al']),int(r['transit_proc_flags']),k.sum(),float(r['g_mag']),bool(r['multipeak']),bool(r['blended']),use.mean()))
    return np.array(o,float)
def desvio(m,v,fs=1.):
    """desvio do centro de luz (N,E) em unidades de thetaE; v=t0,tE,u0,piN,piE"""
    t0,tE,u0,pn,pe=v; dn,de=L2.des(m); tau=(m-t0)/tE+pn*dn+pe*de; b=u0+pn*de-pe*dn; p=np.hypot(pn,pe); e1=np.array([pn,pe])/p; e2=np.array([-pe,pn])/p
    u=tau*e1[:,None]+b*e2[:,None]; u2=(u**2).sum(0); return -u/(u2+2)
def ajusta(P,v=None,tref=57936.375,jit=0,extra=None):
    m,w,e,th,pf=P[:,:5].T; s,c=np.sin(th),np.cos(th); t=(m-tref)/365.25; X=[s,c,pf,t*s,t*c]
    if v is not None: n,E=desvio(m,v); X.append(s*E+c*n)
    if extra is not None: X+=extra
    X=np.array(X).T; q=1/np.sqrt(e**2+jit**2); C=np.linalg.inv((X*q[:,None]).T@(X*q[:,None])); a=C@((X*q[:,None]).T@(w*q)); r=w-X@a; return a,np.sqrt(np.diag(C)),r,((r*q)**2).sum()
