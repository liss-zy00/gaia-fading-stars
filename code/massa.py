"""Ajuste conjunto (luz + posicao) por MCMC de evolucao diferencial. Uso: massa.py <sinal u0> <passos> <arquivo>"""
import sys,numpy as np; from astro import *; L=L2
I=5347192265877799168; P=passagens(I); P=P[~np.isin(P[:,0].astype(int),[58500,57080])|(P[:,10]>.5)]
v0=np.load('tmp/lente2.npy'); sg=float(sys.argv[1]); N=int(sys.argv[2])
# corta pontos ruins de BP/RP/WISE uma vez, com o melhor ajuste
D=[]
for j,(t,f,s) in enumerate(L.D):
    a=L.A(t,*v0[:5],L.S[j]); g=1+v0[5+j]*(a-1); b=np.median(f/g); r=(f-b*g)/s
    k=abs(r)<(6 if j==0 else 4)*max(1,1.4826*np.median(abs(r))); D.append((t[k],f[k],s[k],L.des(t[k]))); print(j,len(t),k.sum(),flush=True)
m,w,e,th,pf=P[:,:5].T; s,c=np.sin(th),np.cos(th); ta=(m-57936.375)/365.25; X5=np.array([s,c,pf,ta*s,ta*c]); da=L.des(m)
def A(t,d,v):
    t0,tE,u0,pn,pe=[x[:,None] for x in v[:5]]; tau=(t-t0)/tE+pn*d[0]+pe*d[1]; b=u0+pn*d[1]-pe*d[0]; return tau,b
rng=np.random.default_rng(int(abs(sg)*7+(sg>0)+N))
def lp(V):
    v=V.T; t0,ltE,u0,pn,pe=v[:5]; v=v.copy(); v[1]=np.exp(ltE); ok=(v[1]>20)&(v[1]<2000)&(u0*sg>0)&(abs(u0)<1.5)&(np.hypot(pn,pe)<3)&(np.hypot(pn,pe)>1e-4)
    fs=v[5:10]; ls=v[10:15]; lj=v[15]; ok&=((fs>.02)&(fs<1.3)).all(0)&((ls>-3)&(ls<3)).all(0)&(lj>-7)&(lj<1)
    o=np.full(V.shape[0],-np.inf); th_=np.full((V.shape[0],2),np.nan)
    if not ok.any(): return o,th_
    v=v[:,ok]; q=np.zeros(ok.sum())
    for j,(t,f,sj,d) in enumerate(D):
        tau,b=A(t,d,v); u2=tau**2+b**2; g=1+v[5+j][:,None]*((u2+2)/np.sqrt(u2*(u2+4))-1); W=1/sj**2; B=(W*f*g).sum(1)/(W*g*g).sum(1); r=(f-B[:,None]*g)/sj; q-=.5*(r**2).sum(1)*np.exp(-2*v[10+j])+len(t)*v[10+j]
    tau,b=A(m,da,v); u2=tau**2+b**2; p=np.hypot(v[3],v[4]); n=v[3]/p; ee=v[4]/p; uN=tau*n[:,None]-b*ee[:,None]; uE=tau*ee[:,None]+b*n[:,None]; dl=-(s*uE+c*uN)/(u2+2)
    W=1/(e**2+np.exp(2*v[15])[:,None]); K=len(q); X=np.concatenate([np.broadcast_to(X5,(K,)+X5.shape),dl[:,None,:]],1); M=np.einsum('kit,kt,kjt->kij',X,W,X); y=np.einsum('kit,kt,t->ki',X,W,w); C=np.linalg.inv(M); a=np.einsum('kij,kj->ki',C,y)
    q+=-.5*((w**2*W).sum(1)-(a*y).sum(1))+.5*np.log(W).sum(1)+.5*np.linalg.slogdet(C)[1]
    q+=-np.log(v[1])-np.log(p)  # massa: priors largos em log tE, log piE
    th_[ok,0]=a[:,5]+rng.normal(size=K)*np.sqrt(C[:,5,5]); th_[ok,1]=a[:,2]+0*rng.normal(size=K)
    o[ok]=q; return o,th_
K=80; x0=np.concatenate([[v0[0],np.log(v0[1]),sg*abs(v0[2]),v0[3],v0[4]],v0[5:10].clip(.5,1.2),np.zeros(5),[-2.5]])
if sg>0: x0[:5]=[58312.6,np.log(234),.066,.163,-.155]
S0=np.array([.3,.02,.005,.005,.005]+[.02]*5+[.05]*5+[.2]); V=x0+S0*rng.normal(size=(K,16)); lpv,T=lp(V); out=[]
for it in range(N):
    for h in(0,1):
        a=np.arange(h,K,2); o=np.arange(1-h,K,2); i1=rng.choice(o,len(a)); i2=rng.choice(o,len(a)); g=1. if it%10==0 else 2.38/np.sqrt(2*16)*rng.choice([.5,1,1],len(a))[:,None]
        Y=V[a]+g*(V[i1]-V[i2])+S0*1e-3*rng.normal(size=(len(a),16)); l,t=lp(Y); u=np.log(rng.random(len(a)))<l-lpv[a]; V[a[u]]=Y[u]; lpv[a[u]]=l[u]; T[a[u]]=t[u]
    if it>=N//2 and it%5==0: out.append(np.c_[V,lpv,T])
R=np.array(out); np.save(sys.argv[3],R); F=R.reshape(-1,R.shape[2]); h=len(R)//2
print('melhor lp',F[:,16].max(),'deriva',np.round((np.median(R[:h],(0,1))-np.median(R[h:],(0,1)))/F.std(0),2)[:6])
M=F[:,17]/8.144/np.hypot(F[:,3],F[:,4]); pr=F[:,17]*np.hypot(F[:,3],F[:,4])
for n,x in(('t0',F[:,0]),('tE',np.exp(F[:,1])),('u0',F[:,2]),('piE',np.hypot(F[:,3],F[:,4])),('fsG',F[:,5]),('fsBP',F[:,6]),('fsRP',F[:,7]),('fsW1',F[:,8]),('escG',np.exp(F[:,10])),('jitA',np.exp(F[:,15])),('thE',F[:,17]),('plxS',F[:,18]),('pirel',pr),('Massa',M)): print(n,np.round(np.percentile(x,[2.5,16,50,84,97.5]),3))
