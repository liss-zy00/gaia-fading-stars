import urllib.request,re
import pyarrow as pa,pyarrow.parquet as pq,pyarrow.compute as pc
from remoto import Remoto
U='https://cdn.gea.esac.esa.int/Gaia/gdr4/Variability/VariSummary/'
L=[l.split() for l in urllib.request.urlopen(U+'_data_file_sizes.txt',timeout=30).read().decode().splitlines() if 'parquet' in l]
print(len(L),'arquivos',sum(int(t) for _,t in L)/1e9,'GB'); A=[l for l in L if 'region=02322/' in l[0]]; print(A)
ID=420785642573832576
for c,t in A:
    r=Remoto(U+c.lstrip('./'),int(t)); f=pq.ParquetFile(pa.PythonFile(r,'r')); m=f.metadata; g=m.row_group(0)
    z={g.column(i).path_in_schema:sum(m.row_group(k).column(i).total_compressed_size for k in range(m.num_row_groups)) for i in range(m.num_columns)}
    print(m.num_rows,'linhas',m.num_row_groups,'grupos'); print(' '.join(f'{k}:{v/1e6:.1f}' for k,v in z.items()))
    s=[k for k in z if 'g_fov' in k or k=='source_id'][:60]
    T=f.read(['source_id']); q=pc.indices_nonzero(pc.equal(T['source_id'],ID)); print('estrela publicada no resumo:',len(q))
    if len(q):
        x=f.read(s).take(q).to_pylist()[0]; print(x); break
