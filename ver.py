"""Curva completa (G, BP, RP em % da mediana + avisos). Uso: ver.py id:arquivo ..."""
import sys,numpy as np,pyarrow.compute as pc
from remoto import *
C=['g_obs_time','g_flux','bp_flux','rp_flux','transit_acq_flags','transit_proc_flags','g_n_obs']
for s in sys.argv[1:]:
    i,arq=s.split(':'); i=int(i); a=[x for x in lista() if x[0].endswith(f'EpochPhotometry_{arq}.parquet')][0]
    r,f=abrir(*a); T=f.read(['source_id']+C); x=T.filter(pc.equal(T['source_id'],i)).sort_by('g_obs_time')
    d={c:x[c].to_numpy() for c in C}; m={c:np.nanmedian(d[c]) for c in C[1:4]}
    print('ID',i)
    for k in range(x.num_rows):
        if np.isfinite(d['g_flux'][k]): print('%.1f G%.0f BP%.0f RP%.0f acq%d proc%d n%d'%(d['g_obs_time'][k],*(100*d[c][k]/m[c] for c in C[1:4]),*(d[c][k] for c in C[4:])),end=' | ')
    print(flush=True)
