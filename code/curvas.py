"""Baixa a curva completa (G, BP, RP) das candidatas da varredura. Retoma. Uso: curvas.py <threads>"""
import sys,os,re,pandas as pd,pyarrow.compute as pc,pyarrow.parquet as pq
from concurrent.futures import ThreadPoolExecutor,as_completed
from curva import setor,L,C
from remoto import abrir
T=pd.read_parquet('ceu_rot.parquet'); q=T[T.grupo.isin(['apagao','clarao'])&T.lim&(T.alerta=='')&~T.dele]; ids=[int(i) for i in q.source_id if not os.path.exists(f'curvas/{i}.parquet')]; print(len(q),'alvo, faltam',len(ids),flush=True)
def um(i):
    s=setor(i); c=[a for a in L if s.startswith(re.search(r'region=([^/]+)',a[0])[1].lower())]; lo,hi=0,len(c)-1
    while lo<=hi:
        k=(lo+hi)//2; r,f=abrir(*c[k]); m=f.metadata; j=m.schema.names.index('source_id'); S=[m.row_group(z).column(j).statistics for z in range(m.num_row_groups)]
        if i<min(x.min for x in S): hi=k-1; continue
        if i>max(x.max for x in S): lo=k+1; continue
        x=f.read_row_groups([z for z,y in enumerate(S) if y.min<=i<=y.max],columns=['source_id']+C); x=x.filter(pc.equal(x['source_id'],i)).sort_by('g_obs_time')
        if x.num_rows: pq.write_table(x,f'curvas/{i}.parquet')
        return x.num_rows
    return 0
n=0
with ThreadPoolExecutor(int(sys.argv[1])) as p:
    F={p.submit(um,i):i for i in ids}
    for h in as_completed(F):
        n+=1
        try: z=h.result()
        except Exception as e: z=repr(e)[:80]
        if n%20==0 or not isinstance(z,int) or z==0: print(n,F[h],z,flush=True)
print('ACABOU',flush=True)
