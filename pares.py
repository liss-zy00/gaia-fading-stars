import re,urllib.request,urllib.parse,concurrent.futures as cf
import pyarrow as pa,pyarrow.parquet as pq,pyarrow.compute as pc
from remoto import Remoto
IDS={1023033107938580096:'38%',2259601299659328128:'54%'}
B='https://gaia-dr4.eu-1.cdn77-storage.com/?'
def g(p):
    x=urllib.request.urlopen(B+urllib.parse.urlencode({'prefix':p,'delimiter':'/'}),timeout=25).read().decode()
    return re.findall(r'<CommonPrefixes><Prefix>(.*?)</Prefix>',x)
P=['Gaia/gdr4/Non-single_stars/'+x+'/' for x in ('NssResolvedPair','NssMultiplicity','OpticalPair','NssTwoBodyOrbit','NssAccelerationAstro','NssVimFl')]
def tab(p):
    u='https://cdn.gea.esac.esa.int/'+p; L=[l.split() for l in urllib.request.urlopen(u+'_data_file_sizes.txt',timeout=25).read().decode().splitlines() if 'parquet' in l]
    return p.split('/')[-2],u,L
def arq(a):
    n,u,(c,t)=a; r=Remoto(u+c.lstrip('./'),int(t)); f=pq.ParquetFile(pa.PythonFile(r,'r')); m=f.metadata; N=m.schema.names; out=[]
    ks=[k for k in N if 'source_id' in k]
    for G in range(m.num_row_groups):
        alvo=[]
        for k in ks:
            s=m.row_group(G).column(N.index(k)).statistics
            if s is None or any(s.min<=i<=s.max for i in IDS): alvo.append(k)
        if alvo:
            T=f.read_row_group(G,columns=alvo)
            for k in alvo:
                q=pc.indices_nonzero(pc.is_in(T[k],pa.array(list(IDS))))
                if len(q):
                    for l in f.read_row_group(G).take(q).to_pylist(): out.append((n,l))
    return out,n,N
if __name__=='__main__':
    T=[tab(p) for p in P]
    for n,u,L in T: print(n,len(L),'arquivos',round(sum(int(t) for _,t in L)/1e6),'MB')
    # nomes de arquivo trazem a região: só as que podem conter as três estrelas
    def reg(i,d):
        b,q=divmod(i>>35,4**12); return f'{b:X}'+''.join(str((q>>(2*(11-k)))&3) for k in range(d))
    def serve(c):
        m=re.search(r'region=(\w+)/',c); return m is None or any(reg(i,12).startswith(m[1]) for i in IDS)
    J=[(n,u,l) for n,u,L in T for l in L if serve(l[0]) and int(l[1])<4e8]; print(len(J),'arquivos a olhar',flush=True)
    with cf.ThreadPoolExecutor(6) as e:
        for h in cf.as_completed([e.submit(arq,j) for j in J]):
            try: o,n,N=h.result()
            except Exception as x: print('FALHOU',repr(x)[:120]); continue
            for n,l in o: print('ACHEI',n,{k:v for k,v in l.items() if v is not None and k!='solution_id'},flush=True)
print('FIM')
