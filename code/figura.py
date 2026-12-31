"""Figure: four lens-like brightenings, the weighed lens and the long-period eclipse."""
import numpy as np,pandas as pd,pyarrow.parquet as pq
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
from ajlente import Ceu,A
a=pd.read_csv('lentes61.csv').set_index('id'); p=pd.read_csv('pos.csv').set_index('source_id'); yr=lambda m:2000+(np.asarray(m)-51544.5)/365.25
def mag(i): d=pq.ParquetFile(f'curvas/{i}.parquet').read().to_pandas(); d=d[d.g_flux>0]; return d.g_obs_time.values+55197,-2.5*np.log10(d.g_flux/d.g_flux.median()).values
fig,ax=plt.subplots(2,3,figsize=(13,7),dpi=140)
for x,(i,t) in zip(ax.flat,((4485000361691546880,'Lens-like, 13 times brighter'),(5822053608267884416,'Lens-like'),(6029158060858058240,'Lens-like'),(4097904476963000576,'Lens-like, long'),(5347192265877799168,'Lens of 0.7 solar masses'),(1853788978241961088,'Eclipse of 3.3 days'))):
    m,y=mag(i); x.set_title(f'{t}\n{i}',loc='left',fontsize=9.5)
    if i==1853788978241961088: k=abs(m-57989.6)<4; x.plot(m[k]-57989.6,y[k],'o',ms=5,color='#4a3aa7'); x.set_xlabel('Days from 24 August 2017, 14 h UT')
    else:
        l=a.loc[i]; v=[l.t0,l.tE,l.u0,l.pn,l.pe]; f=l.fs
        if i==5347192265877799168: v=list(np.load('tmp/lente2.npy')[:5]); f=.967; T0=58330.
        else: T0=l['T0']
        C=Ceu(p.ra[i],p.dec[i],T0); t=np.linspace(m.min()-20,m.max()+20,3000); x.plot(yr(t),-2.5*np.log10(1+f*(A(t,v,C.des(t))-1)),'-',lw=1.4,color='#eb6834'); x.plot(yr(m),y,'o',ms=4,color='#4a3aa7'); x.set_xlabel('Year')
    x.invert_yaxis(); x.set_ylabel('Change in G (mag)'); x.grid(alpha=.25,lw=.6); [x.spines[s].set_visible(False) for s in('top','right')]
fig.tight_layout(); fig.savefig('figures/events.png')
