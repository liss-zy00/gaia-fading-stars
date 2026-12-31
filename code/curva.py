"""Acha o arquivo de curva pelo ID e mostra a curva. Uso: curva.py ID ..."""
import sys,re,numpy as np,pyarrow.compute as pc
from concurrent.futures import ThreadPoolExecutor
from remoto import *
C=['g_obs_time','g_flux','bp_flux','rp_flux','transit_proc_flags','g_n_obs']
L=lista()
def setor(i):
    h=i>>35; b=h>>24; d=''.join(str((h>>(2*k))&3) for k in range(11,-1,-1))
    return format(b,'x')+d
def nome(a): return re.search(r'EpochPhotometry_(.*)\.parquet',a[0])[1]
def ver(i):
    s=setor(i); c=[a for a in L if s.startswith(re.search(r'region=([^/]+)',a[0])[1].lower())]
    for a in c:
        try:
            r,f=abrir(*a); md=f.metadata; j=md.schema.names.index('source_id')
            g=[k for k in range(md.num_row_groups) if md.row_group(k).column(j).statistics is None or md.row_group(k).column(j).statistics.min<=i<=md.row_group(k).column(j).statistics.max]
            if not g: continue
            T=f.read_row_groups(g,columns=['source_id']+C); x=T.filter(pc.equal(T['source_id'],i)).sort_by('g_obs_time')
            if x.num_rows==0: continue
        except Exception as e: return f'ID {i} erro {e!r}'
        d={k:x[k].to_numpy(zero_copy_only=False).astype(float) for k in C}; m={k:np.nanmedian(d[k]) for k in C[1:4]}
        o=[f'\nID {i} arquivo {nome(a)}  {x.num_rows} leituras']
        for k in range(x.num_rows):
            if np.isfinite(d['g_flux'][k]): o.append('%.2f G%.0f BP%.0f RP%.0f p%d n%d'%(d['g_obs_time'][k],*(100*d[q][k]/m[q] for q in C[1:4]),d[C[4]][k],d[C[5]][k]))
        return o[0]+'\n'+' | '.join(o[1:])
    return f'ID {i} não achado; {s}, {len(c)} arquivos'
if __name__=='__main__':
    with ThreadPoolExecutor(5) as p:
        for r in p.map(ver,map(int,sys.argv[1:])): print(r,flush=True)
