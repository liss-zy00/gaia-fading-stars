"""Triagem das curvas: baseline = mediana; evento = leituras seguidas > 0,2 mag fora, com BP e RP juntos; n de visitas (separadas > 1 dia), duração e repetição."""
import pandas as pd,numpy as np,pyarrow.parquet as pq,os
P=pd.read_csv('pos.csv').set_index('source_id'); T=pd.read_parquet('ceu_rot.parquet').drop_duplicates('source_id').set_index('source_id'); V=pd.read_csv('cruza_vsx.csv').fillna('').set_index('source_id')
from astropy.coordinates import SkyCoord
s=pd.read_csv('cruza_simbad.csv'); S=SkyCoord(s.ra.values,s.dec.values,unit='deg'); C=SkyCoord(P.ra.values,P.dec.values,unit='deg'); i,d,_=C.match_to_catalog_sky(S); P['simbad']=np.where(d.arcsec<3,s.otype.values[i],'')
P['b']=C.galactic.b.deg; out=[]
for i in P.index:
    f=f'curvas/{i}.parquet'
    if not os.path.exists(f): continue
    x=pq.ParquetFile(f).read().to_pandas().sort_values('g_obs_time'); g=T.grupo[i]; sg=1 if g=='apagao' else -1
    m={k:-2.5*np.log10((x[k+'_flux']/x[k+'_flux'].median()).clip(lower=1e-3)) for k in('g','bp','rp')}; t=x.g_obs_time.values
    G=(sg*m['g']).values; ok=np.isfinite(G); t,G,B,R=t[ok],G[ok],(sg*m['bp']).values[ok],(sg*m['rp']).values[ok]
    q=G>.2; ev=[];k=0
    while k<len(q):
        if q[k]:
            j=k
            while j+1<len(q) and q[j+1]: j+=1
            ev.append((k,j)); k=j+1
        else: k+=1
    if not ev: out.append(dict(id=i,g=g,ev=0)); continue
    def info(e): k,j=e; z=slice(k,j+1); return len(set(np.round(t[z]))),t[j]-t[k],(t[j+1] if j+1<len(t) else np.inf)-(t[k-1] if k else -np.inf),np.nanmax(G[z]),np.nanmedian(B[z]/G[z]),np.nanmedian(R[z]/G[z]),t[k],k==0,j==len(t)-1
    I=[info(e) for e in ev]; b=max(I,key=lambda z:(z[0],z[3])); quiet=np.nanstd(G[~q])
    out.append(dict(id=i,g=g,G=P.phot_g_mean_mag[i],cor=P.phot_bp_mean_mag[i]-P.phot_rp_mean_mag[i],plx=P.parallax[i]/P.parallax_error[i],b=P.b[i],ruwe=P.ruwe[i],n=len(G),ev=len(ev),vis=b[0],dur=b[1],max=b[2],prof=b[3],bp=b[4],rp=b[5],ini=b[6],borda=b[7]or b[8],calmo=quiet,vsx=V.tipo.get(i,'') or V.vsx.get(i,''),simbad=P.simbad[i]))
O=pd.DataFrame(out); O.to_csv('triagem.csv',index=False); print(len(O),'curvas'); pd.set_option('display.width',250)
c=O[(O.vis>=3)&(O.rp>.3)&(O.bp>.3)&(O.vsx=='')&~O.simbad.isin(['EB*'])&(O.calmo<.08)].sort_values(['g','prof'],ascending=[True,False]).round(2); print(len(c),'boas'); print(c.drop(columns='vsx').to_string())
