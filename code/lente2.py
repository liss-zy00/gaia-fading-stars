"""Microlente com paralaxe anual (movimento da Terra). Gaia G + NEOWISE W1/W2."""
import numpy as np,pandas as pd,pyarrow.parquet as pq,sys
from scipy.optimize import least_squares
I=5347192265877799168; ra,de=np.radians([166.58475,-54.73752])
def terra(m):
    n=m-51544.5; g=np.radians(357.528+.9856003*n); L=np.radians(280.46+.9856474*n+1.915*np.sin(g)+.02*np.sin(2*g)); R=1.00014-.01671*np.cos(g)-.00014*np.cos(2*g); e=np.radians(23.439)
    return -np.array([R*np.cos(L),R*np.sin(L)*np.cos(e),R*np.sin(L)*np.sin(e)])
E=np.array([-np.sin(ra),np.cos(ra),0]); N=np.array([-np.sin(de)*np.cos(ra),-np.sin(de)*np.sin(ra),np.cos(de)])
T0=58330.; h=1.; p0=terra(np.array([T0])); v0=(terra(np.array([T0+h]))-terra(np.array([T0-h])))/(2*h)
def des(m): d=-(terra(m)-p0-v0*(m-T0)); return N@d,E@d
def A(m,t0,tE,u0,pn,pe,s):
    dn,de_=s; t=(m-t0)/tE+pn*dn+pe*de_; b=u0+pn*de_-pe*dn; u2=t*t+b*b; return (u2+2)/np.sqrt(u2*(u2+4))
x=pq.ParquetFile(f'curvas/{I}.parquet').read().to_pandas(); m=x.g_obs_time.values+55197; f=x.g_flux.values/x.g_flux.median(); ok=np.isfinite(f); m,f=m[ok],f[ok]
D=[(m,f,np.full(len(m),.006)*np.sqrt(f)*np.sqrt(f)**.0)]
for b in('bp','rp'):
    q=x[b+'_flux'].values/np.nanmedian(x[b+'_flux']); k=np.isfinite(q); D.append((x.g_obs_time.values[k]+55197,q[k],np.full(k.sum(),.03)*np.sqrt(q[k].clip(.3))))
L=[l for l in open(f'neo/{I}.tbl') if l.strip()]; H=[c.strip() for c in next(l for l in L if l[0]=='|').strip().strip('|').split('|')]
W=pd.DataFrame([l.split() for l in L if l[0] not in '\\|'],columns=H).replace('null',np.nan); W=W[(W.cc_flags.str[:2]=='00')&(W.qual_frame!='0')]
for c in('mjd','w1mpro','w2mpro','w1sigmpro','w2sigmpro'): W[c]=W[c].astype(float)
for a,s in(('w1mpro','w1sigmpro'),('w2mpro','w2sigmpro')):
    w=W[W[s]>0]; q=10**(-.4*(w[a]-w[a].median())); D.append((w.mjd.values,q.values,np.hypot(w[s]*.921,.02).values*q.values))
S=[des(d[0]) for d in D]
def modelo(v,j): return A(D[j][0],*v[:5],S[j])
def res(v,par=True,blend=True,det=False):
    v=np.array(v,float); 
    if not par: v[3:5]=0
    r=[];o=[]
    for j,(t,f,s) in enumerate(D):
        a=modelo(v,j); fs=v[5+j] if blend else 1.; w=1/s**2; # base livre linear
        g=1+fs*(a-1); b=(w*f*g).sum()/(w*g*g).sum(); q=(f-b*g)/s; r.append(q); o.append((len(t),(q**2).sum(),b))
    return (np.concatenate(r),o) if det else np.concatenate(r)
def aj(par,blend,loss='soft_l1'):
    B=None; rng=np.random.default_rng(1)
    for u in(.1,.3,.6):
        for tE in(120,200):
            for pn,pe in((0,0),(.2,.1),(-.2,-.1),(.1,-.2)) if par else((0,0),):
                for sg in(1,-1) if par else(1,):
                    r=least_squares(res,[58335,tE,u*sg,pn,pe]+[1]*len(D),bounds=([58200,10,-3,-3,-3]+[.02]*5,[58450,3000,3,3,3]+[1.5]*5),args=(par,blend),loss=loss)
                    if B is None or r.cost<B.cost: B=r
    return B
if __name__=='__main__':
    for par,bl in((0,0),(0,1),(1,0),(1,1)):
        r=aj(par,bl); _,o=res(r.x,par,bl,True); print('par',par,'blend',bl,'custo %.1f'%r.cost,np.round(r.x,3),[f'{n}:{c/n:.2f}' for n,c,b in o])
        if par and bl:
            C=np.linalg.pinv(r.jac.T@r.jac); print('erros',np.round(np.sqrt(np.diag(C)),3)); np.save('tmp/lente2.npy',r.x)
            q=res(r.x,1,1); n=D[0][0].size; print('residuos G', [(int(a),round(b,1)) for a,b in zip(D[0][0],q[:n]) if abs(b)>3])
