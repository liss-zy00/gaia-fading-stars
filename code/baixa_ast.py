import sys,urllib.request as U,os,time
from concurrent.futures import ThreadPoolExecutor as T
def f(i):
    p=f'ast/{i}.xml'
    if os.path.exists(p) and os.path.getsize(p)>5000: return 1
    for k in range(5):
        try:
            b=U.urlopen(f'https://gea.esac.esa.int/data-server/data?RETRIEVAL_TYPE=EPOCH_ASTROMETRY&ID={i}&RELEASE=Gaia+DR4&FORMAT=votable',timeout=60).read()
            if len(b)>5000 and b'<html' not in b[:300].lower(): open(p,'wb').write(b); return 1
        except Exception as e: pass
        time.sleep(2+k)
    return 0
if __name__=='__main__':
    I=sys.argv[1:]
    with T(6) as x: r=list(x.map(f,I)); print(sum(r),'de',len(I))
