"""
Céu inteiro pelo resumo de variabilidade (VariSummary). Lê só as colunas úteis e guarda quatro grupos, G mediana < 19:
 apagao : cai >= 0,55 mag em G e >= 0,3 em RP, estável no resto, queda sustentada (Abbe baixo), G e RP caem juntos
 dupla  : G cai >= 0,3 mag várias vezes, mas BP e RP quase não mudam (par de estrelas separado só em alguns ângulos)
 quasar : listado como AGN, com variação enorme (>= 1,5 mag) e lenta
 clarao : sobe >= 1 mag em G e RP, estável no resto, subida sustentada
Retoma por ceu_feitos.txt. Uso: ceu.py [threads] [regiao]
"""
import sys,os,time,threading,urllib.request,concurrent.futures as cf,numpy as np
import pyarrow as pa,pyarrow.parquet as pq
from remoto import Remoto
U='https://cdn.gea.esac.esa.int/Gaia/gdr4/Variability/VariSummary/'
N=['num_selected_g_fov','min_mag_g_fov','max_mag_g_fov','median_mag_g_fov','mad_mag_g_fov','skewness_mag_g_fov','abbe_mag_g_fov',
   'min_mag_rp','max_mag_rp','median_mag_rp','mad_mag_rp','mad_mag_bp','median_mag_bp','pearson_mag_g_rp','std_dev_mag_g_fov','std_dev_mag_rp']
F=['in_vari_agn','in_vari_eclipsing_binary','in_vari_long_period_variable','in_vari_yso','in_vari_microlensing','in_vari_compact_companion','in_vari_rrlyrae','in_vari_cepheid']
trava=threading.Lock()
def lista():
    if not os.path.exists('ceu_lista.txt'): open('ceu_lista.txt','wb').write(urllib.request.urlopen(U+'_data_file_sizes.txt',timeout=30).read())
    return [l.split() for l in open('ceu_lista.txt') if 'parquet' in l]
def um(a):
    c,t=a; r=Remoto(U+c.lstrip('./'),int(t)); f=pq.ParquetFile(pa.PythonFile(r,'r'),pre_buffer=True); T=f.read(['source_id']+N+F)
    d={k:np.asarray(T[k].to_numpy(),dtype=float) for k in N}; agn=np.asarray(T['in_vari_agn'].fill_null(False).to_numpy(zero_copy_only=False),bool)
    with np.errstate(invalid='ignore'):
        g=d['median_mag_g_fov']; ok=(g<19)&(d['num_selected_g_fov']>=15)
        qg=d['max_mag_g_fov']-g; qr=d['max_mag_rp']-d['median_mag_rp']; sg=g-d['min_mag_g_fov']; sr=d['median_mag_rp']-d['min_mag_rp']
        m,ab,sk=d['mad_mag_g_fov'],d['abbe_mag_g_fov'],d['skewness_mag_g_fov']
        G={'apagao':ok&(qg>=.55)&(qr>=.3)&(m<.05)&(ab<.4)&(sk>1.5)&(d['pearson_mag_g_rp']>.7),
           'dupla':ok&(g<17)&(qg>=.3)&(d['std_dev_mag_g_fov']>.08)&(d['std_dev_mag_rp']<.02)&(d['mad_mag_rp']<.01)&(d['mad_mag_bp']<.01),
           'quasar':ok&agn&(d['max_mag_g_fov']-d['min_mag_g_fov']>=1.5)&(ab<.1),
           'clarao':ok&(sg>=1)&(sr>=.5)&(m<.05)&(ab<.4)&(sk<-1.5)&(d['pearson_mag_g_rp']>.7)}
    nome=c.split('/')[-1][:-8]; out=[]
    for k,q in G.items():
        i=np.flatnonzero(q)
        if len(i): out.append(T.take(i).append_column('grupo',pa.array([k]*len(i))))
    if out: pq.write_table(pa.concat_tables(out),f'ceu/{nome}.parquet')
    with trava: open('ceu_feitos.txt','a').write(f"{c} {len(T)} {int(ok.sum())} {' '.join(str(int(q.sum())) for q in G.values())} {r.baixado}\n")
    return len(T),r.baixado
if __name__=='__main__':
    os.makedirs('ceu',exist_ok=True)
    fez={l.split()[0] for l in open('ceu_feitos.txt')} if os.path.exists('ceu_feitos.txt') else set()
    L=[a for a in lista() if a[0] not in fez and (len(sys.argv)<3 or f'region={sys.argv[2]}/' in a[0])]; t=time.time(); n=b=e=0
    with cf.ThreadPoolExecutor(int(sys.argv[1])) as ex:
        for h in cf.as_completed([ex.submit(um,a) for a in L]):
            try: x,y=h.result(); n+=x; b+=y
            except Exception as z: e+=1; print('ERRO',repr(z)[:150],flush=True)
    print(f'CEU ACABOU {len(L)} arquivos {n} fontes {b/1e6:.0f} MB {e} erros {time.time()-t:.0f}s',flush=True)
