"""Consulta ao Gaia pela fila longa (async). uso: tap(sql, arquivo)"""
import urllib.request as U,urllib.parse as Q,time,re,sys
B='https://gea.esac.esa.int/tap-server/tap/async'
def tap(sql,out,wait=600):
    d=Q.urlencode(dict(REQUEST='doQuery',LANG='ADQL',FORMAT='csv',PHASE='RUN',QUERY=sql)).encode(); e=None
    for k in range(8):
        try: r=U.urlopen(U.Request(B,d,{'User-Agent':'python'}),timeout=60); u=r.geturl(); break
        except Exception as x: e=x; time.sleep(4+k*2)
    else: raise SystemExit(f'{out}: {e}')
    t=time.time()
    while time.time()-t<wait:
        try: p=U.urlopen(u+'/phase',timeout=30).read().decode().strip()
        except Exception: p='?'
        if p=='COMPLETED': break
        if p in('ERROR','ABORTED'): print(out,p,re.sub('<[^>]+>',' ',U.urlopen(u+'/error').read().decode())[:400]); return None
        time.sleep(2)
    else: print(out,'fila',u); return None
    b=U.urlopen(u+'/results/result',timeout=120).read(); open(out,'wb').write(b); return b.decode()
