"""
Busca às cegas de apagões únicos no Gaia DR4. Uso: cacar.py <texto no nome do arquivo | passo:N (um a cada N)> [threads]
Critério: G<18,5; 20+ medidas; 3+ medidas abaixo de 60 % da mediana, em visitas separadas por mais de 1 dia,
seguidas (nenhuma medida normal no meio); fora do episódio, dispersão robusta < 5 % e no máximo 2 % de outros valores baixos.
Grava candidatas.csv e feitos.txt; se parar, continua de onde estava.
"""
import sys,time,csv,os,threading,numpy as np,concurrent.futures as cf
from remoto import *
COL=['source_id','g_obs_time','g_flux','g_mag']; trava=threading.Lock()
def analisar(d):
    ok=np.isfinite(d['g_flux'])&np.isfinite(d['g_obs_time']); d={k:v[ok] for k,v in d.items()}
    o=np.lexsort((d['g_obs_time'],d['source_id'])); d={k:v[o] for k,v in d.items()}
    u,s=np.unique(d['source_id'],return_index=True); e=np.r_[s[1:],len(o)]; out=[]; olhadas=0
    for i in np.flatnonzero(e-s>=20):
        a,z=s[i],e[i]; mag=np.median(d['g_mag'][a:z])
        if not mag<18.5: continue
        olhadas+=1; x=d['g_flux'][a:z]; med=np.median(x)
        if med<=0: continue
        y=x/med; j=np.flatnonzero(y<.6)
        if len(j)<3: continue
        t=d['g_obs_time'][a:z]; ini,fim=j[0],j[-1]
        if t[fim]-t[ini]<1 or fim-ini+1!=len(j): continue
        fora=np.r_[y[:ini],y[fim+1:]]; disp=1.4826*np.median(np.abs(fora-np.median(fora)))
        # a recuperação pode ficar abaixo do normal por até 200 dias em volta do episódio
        longe=np.r_[y[:ini][t[:ini]<t[ini]-200],y[fim+1:][t[fim+1:]>t[fim]+200]]
        if disp>.05 or len(longe)<10 or np.mean(np.abs(longe-1)>.2)>.02: continue
        out.append([int(u[i]),round(float(mag),2),z-a,len(j),round(float(t[ini]),1),round(float(t[fim]-t[ini]),1),
                    round(100*float(y[j].min()),1),round(100*float(disp),2)])
    return len(u),olhadas,out
def um(a):
    r,f=abrir(*a); T=f.read(COL); d={k:T[k].to_numpy() for k in COL}; n,o,c=analisar(d)
    with trava:
        with open('candidatas.csv','a',newline='') as g: csv.writer(g).writerows([*x,a[0].split('/')[-1]] for x in c)
        with open('feitos.txt','a') as g: g.write(f"{a[0]} {n} {o} {len(c)} {r.baixado}\n")
    return a[0],n,o,c,r.baixado
if __name__=='__main__':
    feitos={l.split()[0] for l in open('feitos.txt')} if os.path.exists('feitos.txt') else set()
    alvo=sys.argv[1]
    todos=lista()[::int(alvo[6:])] if alvo.startswith('passo:') else [a for a in lista() if alvo in a[0]]
    L=[a for a in todos if a[0] not in feitos]; t=time.time(); S=[0]*4
    with cf.ThreadPoolExecutor(int(sys.argv[2]) if len(sys.argv)>2 else 3) as ex:
        for h in cf.as_completed([ex.submit(um,a) for a in L]):
            try: p,n,o,c,b=h.result()
            except Exception as e: print('ERRO',repr(e)[:150],flush=True); continue
            for k,v in enumerate((n,o,len(c),b)): S[k]+=v
            for x in c: print('CANDIDATA',x,flush=True)
    print(f'{len(L)} arquivos; {S[0]} estrelas; {S[1]} analisadas; {S[2]} candidatas; {S[3]/1e6:.0f} MB em {time.time()-t:.0f} s',flush=True)
