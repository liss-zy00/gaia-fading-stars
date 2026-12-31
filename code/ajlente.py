"""Ajuste de microlente (G) com paralaxe anual para qualquer estrela. funcao luz(id,ra,dec)"""
import numpy as np,pandas as pd,pyarrow.parquet as pq,os,sys
from scipy.optimize import least_squares
def terra(m):
    n=m-51544.5; g=np.radians(357.528+.9856003*n); L=np.radians(280.46+.9856474*n+1.915*np.sin(g)+.02*np.sin(2*g)); R=1.00014-.01671*np.cos(g)-.00014*np.cos(2*g); e=np.radians(23.439)
    return -np.array([R*np.cos(L),R*np.sin(L)*np.cos(e),R*np.sin(L)*np.sin(e)])
class Ceu:
    def __init__(s,ra,de,T0):
        ra,de=np.radians([ra,de]); s.E=np.array([-np.sin(ra),np.cos(ra),0]); s.N=np.array([-np.sin(de)*np.cos(ra),-np.sin(de)*np.sin(ra),np.cos(de)]); s.T0=T0; s.p=terra(np.array([T0])); s.v=(terra(np.array([T0+1]))-terra(np.array([T0-1])))/2
    def des(s,m): d=-(terra(m)-s.p-s.v*(m-s.T0)); return s.N@d,s.E@d
def u(m,v,d): t=(m-v[0])/v[1]+v[3]*d[0]+v[4]*d[1]; b=v[2]+v[3]*d[1]-v[4]*d[0]; return t,b
def A(m,v,d): t,b=u(m,v,d); q=t*t+b*b; return (q+2)/np.sqrt(q*(q+4))
def curva(i):
    x=pq.ParquetFile(f'curvas/{i}.parquet').read().to_pandas(); m=x.g_obs_time.values+55197; f=x.g_flux.values/np.nanmedian(x.g_flux); k=np.isfinite(f)&(f>0); return m[k],f[k]
def luz(i,ra,dec,G=17):
    m,f=curva(i); n=len(m); s0=max(.006,1.4826*np.median(abs(np.diff(f)))/1.414 if n>3 else .01); s=s0*np.sqrt(f)*np.sqrt(f.clip(1)); 
    pk=m[np.argsort(-f)[:3]].mean(); C=Ceu(ra,dec,pk); d=C.des(m); A0=f.max()
    def lin(v):
        g=1+v[5]*(A(m,v,d)-1); W=1/s**2; b=(W*f*g).sum()/(W*g*g).sum(); return (f-b*g)/s
    z=np.zeros(2); R={}
    for nome,ini in(('sem',[(0,0)]),('par',[(.1,.1),(-.1,.1),(.3,-.2),(-.3,-.2)])):
        B=None
        for tE in(40,150,400):
            for u0 in(.1,.5):
                for sg in((1,) if nome=='sem' else (1,-1)):
                    for pn,pe in ini:
                        F=(lambda v:lin([v[0],v[1],v[2],0,0,v[3]])) if nome=='sem' else lin
                        x=[pk,tE,u0*sg,.9] if nome=='sem' else [pk,tE,u0*sg,pn,pe,.9]
                        lo=[pk-300,5,-2,.05] if nome=='sem' else [pk-300,5,-2,-3,-3,.05]; hi=[pk+300,2000,2,1.2] if nome=='sem' else [pk+300,2000,2,3,3,1.2]
                        try: r=least_squares(F,x,bounds=(lo,hi),loss='soft_l1',max_nfev=60,x_scale=[10,50,.1,.1] if nome=='sem' else [10,50,.1,.1,.1,.1])
                        except Exception: continue
                        if B is None or r.cost<B.cost: B=r
        R[nome]=(B.x,B.cost*2/n,1.4826*np.median(abs(B.fun)))
    ev=(f>1+max(.03,4*s0)).sum(); vis=len(np.unique((m[f>1+max(.03,4*s0)]/20).astype(int)))
    v=R['par'][0]; sub=(m<v[0]).sum(); return dict(id=i,n=n,s0=s0,ampl=f.max(),nev=ev,vis=vis,c_sem=R['sem'][1],c_par=R['par'][1],rob=R['par'][2],t0=v[0],tE=v[1],u0=v[2],pn=v[3],pe=v[4],piE=np.hypot(v[3],v[4]),fs=v[5],T0=pk)
def um(a):
    try: return luz(*a)
    except Exception as e: return dict(id=a[0],erro=repr(e)[:60])
if __name__=='__main__':
    from multiprocessing import Pool
    T=pd.read_csv(sys.argv[1]); T=T[[os.path.exists(f'curvas/{i}.parquet') for i in T.source_id]]
    with Pool(8) as p: r=pd.DataFrame(p.map(um,list(zip(T.source_id,T.ra,T.dec)),chunksize=2))
    r=r.merge(T[['source_id','phot_g_mean_mag']],left_on='id',right_on='source_id').drop(columns='source_id').sort_values('c_par'); r.to_csv(sys.argv[2],index=False)
    pd.set_option('display.width',230); pd.set_option('display.max_columns',30); print(r.round(3).head(45).to_string())
