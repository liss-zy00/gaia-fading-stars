"""
Segunda etapa: para cada candidata, a queda é real ou erro do satélite?
Real = 2+ medidas boas (g_n_obs >= 5) abaixo de 70 % em G, com BP ou RP também abaixo de 80 % nelas.
Grava conferidas.csv; não repete as já conferidas.
"""
import csv,os,numpy as np,pyarrow.compute as pc,concurrent.futures as cf
from remoto import *
C=['g_obs_time','g_flux','bp_flux','rp_flux','g_n_obs']
def um(c):
    i=int(c[0]); a=[x for x in lista() if x[0].endswith('/'+c[-1])][0]
    r,f=abrir(*a); T=f.read(['source_id']+C); x=T.filter(pc.equal(T['source_id'],i))
    d={k:x[k].to_numpy().astype(float) for k in C}
    b=np.isfinite(d['g_flux'])&(d['g_n_obs']>=5); n=int(b.sum())
    if n<10: return [i,c[1],n,0,'','','ERRO: quase so medidas ruins']
    m={k:np.nanmedian(d[k][b]) for k in C[1:4]}; q=b&(d['g_flux']<.7*m['g_flux'])
    cor=np.nanmin(np.vstack([d['bp_flux'][q]/m['bp_flux'],d['rp_flux'][q]/m['rp_flux'],np.full(q.sum(),9.)]),axis=0) if q.any() else np.array([])
    cor=cor[cor<9]; g=100*np.median(d['g_flux'][q])/m['g_flux'] if q.any() else np.nan
    v='REAL' if q.sum()>=2 and len(cor)>=2 and np.median(cor)<.8 else 'ERRO: cores nao caem ou poucas medidas boas'
    return [i,c[1],n,int(q.sum()),round(float(g),1),round(100*float(np.median(cor)),1) if len(cor) else '',v]
if __name__=='__main__':
    fez={l.split(',')[0] for l in open('conferidas.csv')} if os.path.exists('conferidas.csv') else set()
    L=[c for c in csv.reader(open('candidatas.csv')) if c and c[0] not in fez]
    with cf.ThreadPoolExecutor(3) as ex:
        for h in cf.as_completed([ex.submit(um,c) for c in L]):
            try: o=h.result()
            except Exception as e: print('FALHOU',repr(e)[:120],flush=True); continue
            print(o,flush=True); csv.writer(open('conferidas.csv','a',newline='')).writerow(o)
