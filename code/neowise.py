"""NEOWISE de todas as estrelas que apagam ou brilham (nossas e do catalogo Frostbyrne): o infravermelho muda, e quando?"""
import pandas as pd,numpy as np,urllib.request,urllib.parse,os,time
from concurrent.futures import ThreadPoolExecutor
os.makedirs('neo',exist_ok=True)
a=pd.read_csv('pos.csv')[['source_id','ra','dec']]; b=pd.read_csv('outros/fr_all_candidates.csv'); b=b[b.grade.isin(['A','B'])][['source_id','ra','dec']]; P=pd.concat([a,b]).drop_duplicates('source_id')
def um(r):
    f=f'neo/{r.source_id}.tbl'
    if os.path.exists(f): return
    q=urllib.parse.urlencode(dict(catalog='neowiser_p1bs_psd',spatial='cone',radius=3,radunits='arcsec',outfmt=1,objstr=f'{r.ra} {r.dec}',selcols='ra,dec,mjd,w1mpro,w1sigmpro,w2mpro,w2sigmpro,qual_frame,cc_flags'))
    for k in range(4):
        try:
            t=urllib.request.urlopen('https://irsa.ipac.caltech.edu/cgi-bin/Gator/nph-query?'+q,timeout=90).read().decode()
            if 'RowsRetrieved' in t: open(f,'w').write(t); return
        except Exception: pass
        time.sleep(4)
    print('falhou',r.source_id,flush=True)
with ThreadPoolExecutor(4) as p: list(p.map(um,P.itertuples()))
print('ACABOU',len(P),len(os.listdir('neo')))
