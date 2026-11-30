"""Cobertura conjunta y comparación exploratoria de umbrales H12 ±90.
Análisis exclusivamente descriptivo, sin modelos ni etiquetas persistentes.
"""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from src.config import GOLD, PROCESADOS, CSVS, FIGS, HORIZONTE_MESES, TOLERANCIA_DIAS

H,TOL=HORIZONTE_MESES,TOLERANCIA_DIAS
# Protocolo exploratorio, no split definitivo aprobado.
RESERVA=pd.Timestamp('2023-07-01')
INICIO=pd.Timestamp('2014-01-01')
UMBRALES=(20,30,40,50,60)
KEY=['PLAYER_ID','VALUATION_DATE']

def leer(tabla,cols,fecha):
    return pd.read_csv(GOLD/f'{tabla}.csv',usecols=cols,parse_dates=[fecha])

def guardar(filas,nombre):
    pd.DataFrame(filas).to_csv(CSVS/f'03_{nombre}.csv',index=False)

def cargar():
    cols=KEY+['MARKET_VALUE_IN_EUR','COMPETITION_ID','ULTIMA_VALORACION']+[f'{c}_H12' for c in ('FECHA_OBJETIVO','FUT_FECHA','FUT_VALOR_EUR','DESV_DIAS','MIN_VALOR_CAMINO_EUR')]
    d=pd.read_csv(PROCESADOS/'02_valuaciones_horizontes.csv',usecols=cols,parse_dates=['VALUATION_DATE','ULTIMA_VALORACION','FECHA_OBJETIVO_H12','FUT_FECHA_H12']).sort_values(KEY).reset_index(drop=True)
    v=leer('fact_player_valuation',KEY+['MARKET_VALUE_IN_EUR'],'VALUATION_DATE').sort_values(KEY).reset_index(drop=True)
    assert len(d)==len(v) and not d.duplicated(KEY).any()
    assert d[KEY].equals(v[KEY]) and np.array_equal(d.MARKET_VALUE_IN_EUR,v.MARKET_VALUE_IN_EUR)
    d['MADUREZ']=d.FECHA_OBJETIVO_H12+pd.Timedelta(days=TOL)
    d['MADURA']=d.MADUREZ.le(d.VALUATION_DATE.max())
    d['CANDIDATA']=d.DESV_DIAS_H12.abs().le(TOL)
    d['ETIQUETABLE']=d.MADURA&d.CANDIDATA&d.MARKET_VALUE_IN_EUR.gt(0)
    d['DESARROLLO']=d.MADUREZ.lt(RESERVA)&d.VALUATION_DATE.ge(INICIO)
    return d

def ventanas(d,e,fecha,prefijo):
    """Conteos de registros en [t-w,t), no medidas de actividad real."""
    e=e.dropna(subset=['PLAYER_ID',fecha]).sort_values(['PLAYER_ID',fecha])
    grupos=e.groupby('PLAYER_ID',sort=False).indices
    t=d.VALUATION_DATE.to_numpy(dtype='datetime64[D]'); f=e[fecha].to_numpy(dtype='datetime64[D]')
    ws=(180,365,730)
    out={f'{prefijo}_{w}':np.zeros(len(d),dtype=np.int32) for w in ws}
    for p,ix in d.groupby('PLAYER_ID',sort=False).indices.items():
        if p not in grupos: continue
        j=grupos[p]; dates=f[j]; q=t[ix]; r=np.searchsorted(dates,q)
        for w in ws: out[f'{prefijo}_{w}'][ix]=r-np.searchsorted(dates,q-np.timedelta64(w,'D'))
    for c,x in out.items(): d[c]=x

def historial(d):
    ventanas(d,d[KEY],'VALUATION_DATE','VAL')
    m=leer('fact_player_match',['PLAYER_ID','GAME_DATE'],'GAME_DATE'); ventanas(d,m,'GAME_DATE','PART')
    e=leer('fact_match_event',['PLAYER_ID','EVENT_DATE'],'EVENT_DATE'); ventanas(d,e,'EVENT_DATE','EVT')
    tr=leer('fact_transfer',['PLAYER_ID','TRANSFER_DATE','TRANSFER_FEE','MARKET_VALUE_IN_EUR'],'TRANSFER_DATE'); ventanas(d,tr,'TRANSFER_DATE','TRF')
    j=leer('dim_player',['PLAYER_ID','DATE_OF_BIRTH'],'DATE_OF_BIRTH'); j.DATE_OF_BIRTH=pd.to_datetime(j.DATE_OF_BIRTH,errors='coerce')
    d=d.merge(j,on='PLAYER_ID',how='left',validate='many_to_one')
    d['EDAD']=(d.VALUATION_DATE-d.DATE_OF_BIRTH).dt.days/365.2425; d.loc[~d.EDAD.between(14,60),'EDAD']=np.nan
    return d,tr

def cobertura(d):
    def resumen(g):
        l=g.ETIQUETABLE; p=g.PART_365.gt(0); e=g.EVT_365.gt(0); v=g.VAL_365.gt(0)
        return dict(filas=len(g),jugadores=g.PLAYER_ID.nunique(),maduras=int(g.MADURA.sum()),etiquetables=int(l.sum()),historial_val=int(v.sum()),apariciones=int(p.sum()),eventos=int(e.sum()),transferencias=int(g.TRF_365.gt(0).sum()),etiquetables_val=int((l&v).sum()),etiquetables_part=int((l&p).sum()),etiquetables_evt=int((l&e).sum()),etiquetables_part_evt=int((l&p&e).sum()),etiquetables_val_part_evt=int((l&v&p&e).sum()))
    guardar([dict(anio=y,**resumen(g)) for y,g in d.groupby(d.VALUATION_DATE.dt.year)],'cobertura_anual')
    rows=[]
    for y in (2000,2007,2013,2014,2016,2018,2020,2022):
        g=d[d.VALUATION_DATE.ge(f'{y}-01-01')]
        rows.extend([dict(inicio=y,ambito='snapshot',**resumen(g)),dict(inicio=y,ambito='desarrollo',**resumen(g[g.MADUREZ.lt(RESERVA)]))])
    guardar(rows,'cobertura_periodos')
    guardar([dict(competicion=c,**resumen(g)) for c,g in d[d.VALUATION_DATE.ge(INICIO)].groupby(d.COMPETITION_ID.fillna('SIN_COMPETICION'))],'cobertura_ligas')
    rows=[]; g=d[d.DESARROLLO]; l=g.ETIQUETABLE
    for w in (180,365,730):
        v=g[f'VAL_{w}'].gt(0); p=g[f'PART_{w}'].gt(0); e=g[f'EVT_{w}'].gt(0)
        rows.append(dict(dias=w,etiquetables=int(l.sum()),val=int((l&v).sum()),part=int((l&p).sum()),evt=int((l&e).sum()),val_part_evt=int((l&v&p&e).sum()),val_part_evt_trf=int((l&v&p&e&g[f'TRF_{w}'].gt(0)).sum())))
    guardar(rows,'cobertura_ventanas')

def transferencias(d,tr):
    a=d[d.DESARROLLO].copy(); t=tr[tr.TRANSFER_DATE.lt(RESERVA)].copy()
    t.groupby(t.TRANSFER_DATE.dt.month).agg(n=('PLAYER_ID','size'),con_valor=('MARKET_VALUE_IN_EUR','count'),con_fee=('TRANSFER_FEE','count')).to_csv(CSVS/'03_transferencias_mes.csv')
    valid=t.dropna(subset=['MARKET_VALUE_IN_EUR']); day=valid.groupby(['PLAYER_ID','TRANSFER_DATE']).MARKET_VALUE_IN_EUR.agg(['min','max']).reset_index(); conflict=day['min'].ne(day['max'])
    u=day[~conflict].rename(columns={'min':'VAL_TRF'})[['PLAYER_ID','TRANSFER_DATE','VAL_TRF']].sort_values(['TRANSFER_DATE','PLAYER_ID'])
    q=a[KEY+['FECHA_OBJETIVO_H12','ETIQUETABLE','FUT_VALOR_EUR_H12','MARKET_VALUE_IN_EUR']]
    m=pd.merge_asof(q.sort_values(['FECHA_OBJETIVO_H12','PLAYER_ID']),u,left_on='FECHA_OBJETIVO_H12',right_on='TRANSFER_DATE',by='PLAYER_ID',direction='nearest',tolerance=pd.Timedelta(days=TOL))
    both=m.ETIQUETABLE&m.VAL_TRF.notna(); extra=~m.ETIQUETABLE&m.VAL_TRF.notna()&m.MARKET_VALUE_IN_EUR.gt(0)
    v=d[KEY+['MARKET_VALUE_IN_EUR']].sort_values(['VALUATION_DATE','PLAYER_ID'])
    exact=u.merge(v,left_on=['PLAYER_ID','TRANSFER_DATE'],right_on=KEY,how='inner',validate='one_to_one')
    prior=pd.merge_asof(u,v,left_on='TRANSFER_DATE',right_on='VALUATION_DATE',by='PLAYER_ID',direction='backward'); same=prior.MARKET_VALUE_IN_EUR.notna()&prior.VAL_TRF.eq(prior.MARKET_VALUE_IN_EUR)
    nx=pd.merge_asof(q.sort_values(['VALUATION_DATE','PLAYER_ID']),t[['PLAYER_ID','TRANSFER_DATE']].drop_duplicates().sort_values(['TRANSFER_DATE','PLAYER_ID']),left_on='VALUATION_DATE',right_on='TRANSFER_DATE',by='PLAYER_ID',direction='forward',allow_exact_matches=False)
    guardar([dict(n_desarrollo=len(a),transferencias=len(t),transferencias_con_valor=len(valid),dias_jugador_conflictivos=int(conflict.sum()),pares_exactos=len(exact),exactos_iguales=int(exact.VAL_TRF.eq(exact.MARKET_VALUE_IN_EUR).sum()),con_valor_previo=int(prior.MARKET_VALUE_IN_EUR.notna().sum()),iguales_previo=int(same.sum()),mediana_dias_previo_iguales=(prior.TRANSFER_DATE-prior.VALUATION_DATE)[same].dt.days.median(),candidatas_transferencia=int(m.VAL_TRF.notna().sum()),ambas_fuentes=int(both.sum()),ambas_valor_igual=int((both&m.VAL_TRF.eq(m.FUT_VALOR_EUR_H12)).sum()),nuevas_candidatas=int(extra.sum()),siguiente_6m=int((nx.TRANSFER_DATE<=nx.VALUATION_DATE+pd.DateOffset(months=6)).sum()),siguiente_12m=int((nx.TRANSFER_DATE<=nx.VALUATION_DATE+pd.DateOffset(months=12)).sum()))],'transferencias_fuentes')
    rows=[]
    for u in UMBRALES:
        y=100*m.FUT_VALOR_EUR_H12<=(100-u)*m.MARKET_VALUE_IN_EUR; z=100*m.VAL_TRF<=(100-u)*m.MARKET_VALUE_IN_EUR
        rows.append(dict(umbral=u,ambas=int(both.sum()),acuerdo=int((both&y.eq(z)).sum()),nuevas=int(extra.sum()),nuevas_positivas=int((extra&z).sum())))
    guardar(rows,'transferencias_acuerdo')

def explorar(d):
    a=d[d.DESARROLLO].copy(); l=a.ETIQUETABLE; a['BANDA']=pd.cut(a.MARKET_VALUE_IN_EUR,[0,1e5,2.5e5,5e5,1e6,5e6,np.inf]); a['PERDIDA']=a.MARKET_VALUE_IN_EUR-a.FUT_VALOR_EUR_H12
    rows=[]; bands=[]; annual=[]; floors=[]; tramos=[]; caminos=[]
    # Grupos mutuamente excluyentes: evitar contar varias veces la misma fila.
    caida=l&a.PERDIDA.gt(0)
    total_perdida=a.loc[caida,'PERDIDA'].sum()
    def supera(u):
        return l&(100*a.FUT_VALOR_EUR_H12<=(100-u)*a.MARKET_VALUE_IN_EUR)
    for lo,hi in zip((0,20,30,40,50,60),(20,30,40,50,60,None)):
        z=(caida if lo==0 else supera(lo))
        if hi is not None: z=z&~supera(hi)
        g=a[z]; perdida=g.PERDIDA.sum()
        tramos.append(dict(tramo=f'{lo}–<{hi}' if hi is not None else '≥60',n=len(g),jugadores=g.PLAYER_ID.nunique(),proporcion=len(g)/l.sum(),perdida_mediana=g.PERDIDA.median(),perdida_p25=g.PERDIDA.quantile(.25),perdida_p75=g.PERDIDA.quantile(.75),perdida_suma_observaciones=perdida,fraccion_perdida_observada=perdida/total_perdida))
    guardar(tramos,'umbrales_bandas_exclusivas')
    for u in UMBRALES:
        y=l&(100*a.FUT_VALOR_EUR_H12<=(100-u)*a.MARKET_VALUE_IN_EUR); path=l&(100*a.MIN_VALOR_CAMINO_EUR_H12<=(100-u)*a.MARKET_VALUE_IN_EUR)
        rows.append(dict(umbral=u,n=int(l.sum()),positivos=int(y.sum()),prevalencia=y.sum()/l.sum(),perdida_mediana=a.PERDIDA[y].median(),perdida_p25=a.PERDIDA[y].quantile(.25),positivos_camino=int(path.sum()),solo_camino=int((path&~y).sum()),solo_punto=int((y&~path).sum()),camino_observable=int((l&a.MIN_VALOR_CAMINO_EUR_H12.notna()).sum())))
        rows[-1].update(jugadores=a.loc[y,'PLAYER_ID'].nunique(),perdida_p75=a.PERDIDA[y].quantile(.75),perdida_suma_observaciones=a.PERDIDA[y].sum(),fraccion_perdida_observada=a.PERDIDA[y].sum()/total_perdida,fraccion_casos_caida=y.sum()/caida.sum())
        obs=l&a.MIN_VALOR_CAMINO_EUR_H12.notna()
        caminos.append(dict(umbral=u,ambos_observables=int(obs.sum()),ambos_positivos=int((obs&y&path).sum()),solo_camino=int((obs&path&~y).sum()),solo_punto=int((obs&y&~path).sum()),ambos_negativos=int((obs&~y&~path).sum()),camino_desconocido=int((l&~obs).sum()),punto_positivo_camino_desconocido=int((l&~obs&y).sum())))
        for b,g in a[l].groupby('BANDA',observed=True):
            p=y.loc[g.index]; bands.append(dict(umbral=u,banda=str(b),n=len(g),positivos=int(p.sum()),prevalencia=p.mean(),perdida_mediana=g.PERDIDA[p].median()))
        for yr,g in a[l].groupby(a.VALUATION_DATE.dt.year):
            p=y.loc[g.index]; annual.append(dict(umbral=u,anio=yr,n=len(g),prevalencia=p.mean()))
        for f in (0,100000,250000,500000):
            keep=l&a.MARKET_VALUE_IN_EUR.gt(f); floors.append(dict(umbral=u,piso_exclusivo=f,n=int(keep.sum()),positivos=int((keep&y).sum()),prevalencia=y[keep].mean()))
    guardar(rows,'umbrales'); guardar(bands,'umbrales_bandas'); guardar(annual,'umbrales_anual'); guardar(floors,'pisos'); guardar(caminos,'camino_vs_punto')
    a['estado']=np.select([l,a.MARKET_VALUE_IN_EUR.eq(0),a.ULTIMA_VALORACION.lt(a.FECHA_OBJETIVO_H12-pd.Timedelta(days=TOL))],['etiquetable','base_cero','serie_terminada'],default='hueco')
    a.groupby('estado').agg(n=('PLAYER_ID','size'),edad_mediana=('EDAD','median'),valor_mediano=('MARKET_VALUE_IN_EUR','median'),part_365_prop=('PART_365',lambda x:x.gt(0).mean())).to_csv(CSVS/'03_censura.csv')

def figuras():
    u=pd.read_csv(CSVS/'03_umbrales.csv'); a=pd.read_csv(CSVS/'03_cobertura_anual.csv'); a=a[a.anio>=2013]
    fig,ax=plt.subplots(figsize=(9,4)); ax.plot(a.anio,100*a.etiquetables/a.maduras,label='Valor futuro / maduras'); ax.plot(a.anio,100*a.etiquetables_val_part_evt/a.etiquetables,label='Historial valor + aparición + evento / etiquetables'); ax.set(ylabel='Porcentaje',xlabel='Año base'); ax.legend(); fig.tight_layout(); fig.savefig(FIGS/'03_cobertura_conjunta.png',dpi=150); plt.close(fig)
    fig,ax=plt.subplots(figsize=(7,4)); ax.plot(u.umbral,100*u.prevalencia,marker='o'); ax.set(xlabel='Umbral de caída (%)',ylabel='Prevalencia (%)'); fig.tight_layout(); fig.savefig(FIGS/'03_prevalencia.png',dpi=150); plt.close(fig)
    b=pd.read_csv(CSVS/'03_umbrales_bandas_exclusivas.csv')
    fig,ax=plt.subplots(figsize=(8,4)); ax.bar(b.tramo,b.n,color='#668ba9'); ax.set(xlabel='Depreciación observada (%)',ylabel='Observaciones'); ax.tick_params(axis='x',rotation=20); fig.tight_layout(); fig.savefig(FIGS/'03_tramos_depreciacion.png',dpi=150); plt.close(fig)
    fig,ax=plt.subplots(figsize=(8,4)); ax.plot(u.umbral,100*u.fraccion_perdida_observada,marker='o',label='Magnitud acumulada de caídas'); ax.plot(u.umbral,100*u.fraccion_casos_caida,marker='s',label='Observaciones con caída'); ax.set(xlabel='Umbral de caída (%)',ylabel='Porcentaje retenido respecto a todas las caídas',ylim=(0,100)); ax.legend(); fig.tight_layout(); fig.savefig(FIGS/'03_severidad_cobertura.png',dpi=150); plt.close(fig)

def main():
    CSVS.mkdir(parents=True,exist_ok=True); FIGS.mkdir(parents=True,exist_ok=True)
    d=cargar(); d,tr=historial(d); cobertura(d); transferencias(d,tr); explorar(d); figuras()

if __name__=='__main__': main()
