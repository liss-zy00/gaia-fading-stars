"""Lê colunas de um parquet do Gaia DR4 pela internet, só os bytes necessários, sem gravar em disco."""
import io, time, urllib.request
import pyarrow as pa, pyarrow.parquet as pq
BASE='https://cdn.gea.esac.esa.int/Gaia/gdr4/Photometry/EpochPhotometry/'
class Remoto(io.RawIOBase):
    def __init__(s,url,tam): s.url,s.tam,s.pos,s.baixado=url,tam,0,0
    def readable(s): return True
    def seekable(s): return True
    def tell(s): return s.pos
    def seek(s,o,w=0): s.pos=o+(0,s.pos,s.tam)[w]; return s.pos
    def read(s,n=-1):
        if n<0: n=s.tam-s.pos
        n=min(n,s.tam-s.pos)
        if n<=0: return b''
        for k in range(4):
            try:
                q=urllib.request.Request(s.url,headers={'Range':f'bytes={s.pos}-{s.pos+n-1}'})
                with urllib.request.urlopen(q,timeout=60) as r:
                    if r.status!=206: raise IOError(f'status {r.status}')
                    b=r.read()
                if len(b)!=n: raise IOError('pedaço incompleto')
                break
            except Exception:
                if k==3: raise
                time.sleep(2**k)
        s.pos+=n; s.baixado+=n; return b
    def readinto(s,b): d=s.read(len(b)); b[:len(d)]=d; return len(d)
def abrir(cam,tam):
    r=Remoto(BASE+cam.lstrip('./'),int(tam)); return r,pq.ParquetFile(pa.PythonFile(r,'r'),pre_buffer=True)
def lista(regiao=None):
    L=[l.split() for l in open('lista.txt') if 'parquet' in l]
    return [(p,int(t)) for p,t in L if regiao is None or f'region={regiao}/' in p]
