"""Periodos possiveis da estrela 1853788978241961088: dois eclipses (Gaia 2017, ZTF 2022); testa P = dt/n contra todas as noites sem queda."""
import pandas as pd,numpy as np,pyarrow.parquet as pq
i=1853788978241961088
x=pq.ParquetFile(f'curvas/{i}.parquet').read().to_pandas().sort_values('g_obs_time'); tg=x.g_obs_time.values+55197; mg=-2.5*np.log10(x.g_flux/x.g_flux.median()).values
d=pd.read_csv('ztf_d.csv'); d=d[d.catflags==0]; d['dm']=d.mag-d.groupby('oid').mag.transform('median'); n=d.groupby('oid').size(); d=d[d.oid.map(n)>5]
for a,b in((59835,59870),):
    k=d[(d.mjd>a)&(d.mjd<b)]; print(' '.join(f'{r.mjd:.2f}{r.filtercode[1]}{r.dm:+.2f}' for r in k.itertuples()))
print('gaia',' '.join(f'{t:.2f}:{m:+.2f}' for t,m in zip(tg,mg) if 57980<t<58000))
T=np.r_[tg,d.mjd.values]; M=np.r_[mg,d.dm.values]; E=np.r_[np.full(len(tg),.02),d.magerr.values]; ok=np.isfinite(M); T,M,E=T[ok],M[ok],E[ok]
# meio do eclipse: ajuste de forma simples do Gaia (trapezio) repetida no ZTF
from scipy.optimize import least_squares
def trap(t,t0,w,q,p): a=abs(t-t0); return p*np.clip((w-a)/np.maximum(w-q,1e-3),0,1)
z=(tg>57980)&(tg<58000)&np.isfinite(mg); best=None
for t0 in np.arange(57988,57991.6,.2):
    for w in(1.5,2.5,3.5):
        r=least_squares(lambda p:trap(tg[z],p[0],abs(p[1]),abs(p[2])*abs(p[1]),p[3])-mg[z],[t0,w,.2,.57],loss='soft_l1',f_scale=.02)
        if best is None or r.cost<best.cost: best=r
t0,w,q,p=best.x; w,q=abs(w),abs(q); print(f'meio {t0:.3f} meia-duracao {w:.2f} d fundo {q*w:.2f} prof {p:.2f} custo {best.cost:.4f}')
J=(T>59840)&(T<59865); C=[]
for t1 in np.arange(59847,59856,.05): C.append((np.sum(np.clip(((M[J]-trap(T[J],t1,w,q*w,p))/np.hypot(E[J],.02))**2,0,25)),t1))
c,t1=min(C); print('segundo meio',round(t1,2),'chi2',round(c,1),'n',J.sum(),'intervalo aceito',[round(min(t for c_,t in C if c_<c+9),2),round(max(t for c_,t in C if c_<c+9),2)])
dt=t1-t0; print('dt',round(dt,2)); ok=[]
for n_ in range(1,400):
    P=dt/n_; f=(T-t0+P/2)%P-P/2; dentro=abs(f)<w*.6; ruim=dentro&(M<.12)&(E<.05); bom=dentro&(M>.2); 
    if ruim.sum()<=2 and P>8: ok.append((n_,round(P,2),int(dentro.sum()),int(ruim.sum())))
print('periodos que sobram',ok)
for n_,P,_,_ in ok[:12]:
    k=np.ceil((61404-t0)/(dt/n_)); print(P,'proximo meio MJD',round(t0+k*dt/n_,1))
