import time,numpy as np,concurrent.futures as cf,pyarrow.compute as pc
from remoto import *
ID=420785642573832576
def faixa(a):
    r,f=abrir(*a); m=f.metadata; i=m.schema.names.index('source_id')
    s=[m.row_group(g).column(i).statistics for g in range(m.num_row_groups)]
    return a,min(x.min for x in s),max(x.max for x in s)
t=time.time()
with cf.ThreadPoolExecutor(4) as e: F=list(e.map(faixa,lista('02322')))
A=[a for a,b,c in F if b<=ID<=c]; print('arquivos possiveis',A,round(time.time()-t,1),'s')
for a in A:
    t=time.time(); r,f=abrir(*a)
    T=f.read(['source_id','g_obs_time','g_flux','g_flux_error','g_mag']); print('baixado %.0f de %.0f MB em %.1f s'%(r.baixado/1e6,a[1]/1e6,time.time()-t))
    x=T.filter(pc.equal(T['source_id'],ID)).sort_by('g_obs_time')
    d={k:x[k].to_numpy() for k in x.column_names}; print(x.num_rows,'medidas')
    if x.num_rows:
        med=np.nanmedian(d['g_flux'])
        for q,w in zip(d['g_obs_time'],d['g_flux']): print('%.2f  %5.1f%%'%(q,100*w/med),end=' | ')
