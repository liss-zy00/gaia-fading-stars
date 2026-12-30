"""Teste: estrelas estáveis com um único apagão (>= 50 %) visto em passagens separadas por dias."""
import sys, time, numpy as np, pyarrow.parquet as pq
t0=time.time()
f=pq.ParquetFile(sys.argv[1]); C=['source_id','g_obs_time','g_flux','g_flux_error','bp_flux','rp_flux','g_mag']
md=f.metadata.row_group(0)
use=sum(md.column(i).total_compressed_size for i in range(md.num_columns) if md.column(i).path_in_schema in C[:4])
print(f'colunas essenciais: {use/1e6:.0f} de {md.total_byte_size/1e6:.0f} MB (descomprimido)')
d={k:v.to_numpy(zero_copy_only=False) for k,v in zip(C,f.read(C).columns)}
ok=np.isfinite(d['g_flux'])&np.isfinite(d['g_obs_time'])&(d['g_flux_error']>0); d={k:v[ok] for k,v in d.items()}
o=np.lexsort((d['g_obs_time'],d['source_id'])); d={k:v[o] for k,v in d.items()}
u,s=np.unique(d['source_id'],return_index=True); e=np.r_[s[1:],len(o)]
print(len(u),'estrelas;',len(o),'medidas'); n=b=0; out=[]
for i,(a,z) in enumerate(zip(s,e)):
    if z-a<20: continue
    x,t=d['g_flux'][a:z],d['g_obs_time'][a:z]; med=np.median(x); mag=np.median(d['g_mag'][a:z]); n+=1
    if not mag<18.5: continue
    b+=1; low=x<.5*med
    if low.sum()<2: continue
    j=np.flatnonzero(low); hi=x[~low]
    if np.std(hi)/med>.05 or t[j[-1]]-t[j[0]]<1: continue          # resto estável; mais de um dia
    if (j[-1]-j[0]+1)!=low.sum(): continue                          # um episódio só, seguido
    out.append((u[i],mag,z-a,int(low.sum()),t[j[0]],t[j[-1]]-t[j[0]],x[j].min()/med))
print(n,'com 20+ medidas;',b,'mais brilhantes que 18,5;',len(out),'candidatas')
for c in out[:20]: print('id %d G=%.1f medidas=%d baixas=%d inicio=%.0f dura>=%.1fd minimo=%.0f%%'%(*c[:6],100*c[6]))
print('tempo',round(time.time()-t0,1),'s')
