"""thetaE pela astrometria com a forma dada pela luz (dois sinais de u0)."""
import sys,numpy as np,pandas as pd,warnings; warnings.filterwarnings('ignore')
from ajlente import *; import astro
def teta(i,ra,dec,v,T0,jit=.06):
    P=astro.passagens(i); m,w,e,th,pf=P[:,:5].T; S,C=np.sin(th),np.cos(th); t=(m-57936.375)/365.25; d=Ceu(ra,dec,T0).des(m); ta,b=u(m,v,d); p=np.hypot(v[3],v[4]); n,ee=v[3]/p,v[4]/p; q=ta**2+b**2+2; N=-(ta*n-b*ee)/q; E=-(ta*ee+b*n)/q
    X=np.array([S,C,pf,t*S,t*C,S*E+C*N]).T; k=P[:,10]>.5; W=1/np.hypot(e,jit)
    for _ in range(10):
        Y=X[k]*W[k,None]; K=np.linalg.inv(Y.T@Y); a=K@(Y.T@(w*W)[k]); k2=abs(w-X@a)*W<4
        if (k2==k).all(): break
        k=k2
    Y=X[k,:5]*W[k,None]; a0=np.linalg.lstsq(Y,(w*W)[k],rcond=None)[0]; c0=((Y@a0-(w*W)[k])**2).sum(); c1=(((X[k]@a-w[k])*W[k])**2).sum()
    return dict(nA=k.sum(),cortados=len(k)-k.sum(),chi0=c0,chi1=c1,thE=a[5],eth=np.sqrt(K[5,5]),plxS=a[2],massa=a[5]/8.144/p,pirel=a[5]*p,eM=np.sqrt(K[5,5])/8.144/p)
if __name__=='__main__':
    L=pd.read_csv(sys.argv[1]).set_index('id'); T=pd.read_csv(sys.argv[2]).set_index('source_id'); o=[]
    for i in map(int,sys.argv[3:]):
        l=L.loc[i]
        try: o.append(dict(id=i,G=T.phot_g_mean_mag[i],tE=l.tE,u0=l.u0,piE=l.piE,fs=l.fs,cp=l.c_par,**teta(i,T.ra[i],T.dec[i],[l.t0,l.tE,l.u0,l.pn,l.pe,l.fs],l['T0'])))
        except Exception as x: print(i,repr(x)[:80])
    pd.set_option('display.width',220); pd.set_option('display.max_columns',30); print(pd.DataFrame(o).round(2).to_string())
