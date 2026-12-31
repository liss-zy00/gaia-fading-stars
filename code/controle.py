import glob,os,numpy as np
from astro import *
R=np.load('tmp/mm.npy'); F=R.reshape(-1,19); F=F[np.argsort(-F[:,16])]; v=F[0,:5].copy(); v[1]=np.exp(v[1])
def rob(P,v,jit=.06,cut=4):
    k=P[:,10]>.5
    for _ in range(8):
        a,s,r,c=ajusta(P[k],v,jit=jit); m,w,e,th,pf=P[:,:5].T; S,C=np.sin(th),np.cos(th); t=(m-57936.375)/365.25; X=[S,C,pf,t*S,t*C]
        if v is not None: N,E=desvio(m,v); X.append(S*E+C*N)
        k2=(abs(w-np.array(X).T@a)<cut*np.hypot(e,jit))
        if (k2==k).all(): break
        k=k2
    return a,s,c,k
Z=[]
for p in sorted(glob.glob('ast/*.xml')):
    i=int(os.path.basename(p)[:-4])
    if i==2058848102993617920: continue
    try: P=passagens(i)
    except Exception as x: print(i,'ruim',x); continue
    a,s,c,k=rob(P,v); aa,ss,rr,cc=ajusta(P[k],None,jit=.06); z=a[5]/s[5]; print(i,'n',k.sum(),'chi2 sem %.0f com %.0f'%(cc,c),'thE %.2f+-%.2f  z %.1f'%(a[5],s[5],z)); 
    if i!=5347192265877799168: Z.append(z)
print('controle: n',len(Z),'media %.2f desvio %.2f max |z| %.1f'%(np.mean(Z),np.std(Z),np.max(np.abs(Z))))
# forma: o mesmo desenho com t0 e direcao trocados na propria estrela
P=passagens(5347192265877799168); rng=np.random.default_rng(3); a,s,c,k=rob(P,v); Q=P[k]; B=[]
for ang in range(0,360,15):
    q=v.copy(); th=np.radians(ang); pn,pe=v[3:5]; q[3],q[4]=pn*np.cos(th)-pe*np.sin(th),pn*np.sin(th)+pe*np.cos(th); aa=ajusta(Q,q,jit=.06); B.append((ang,round(aa[3],1),round(aa[0][5],2)))
print('direcao girada (graus, chi2, thE):',B)
for sh in(-600,-400,-200,-100,-50,0,50,100,200): q=v.copy(); q[0]+=sh; aa=ajusta(Q,q,jit=.06); print('t0',sh,'chi2 %.1f thE %.2f'%(aa[3],aa[0][5]))
