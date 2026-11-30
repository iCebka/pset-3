"""OBT base aprobada. Sin imputación, encoding, selección ni entrenamiento."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.config import PROCESADOS, CSVS, OBJETIVO, RAIZ
from src.datos import leer_gold
from src.features import Ventanas, ultimo, contexto_valoraciones

KEY=['PLAYER_ID','VALUATION_DATE']
W=(180,365)
CAT={'LIGA':'domestic_league','COPA_DOMESTICA':'domestic_cup','INTERNACIONAL':'international_cup','SELECCION':'national_team_competition'}
DATES=['VALUATION_DATE','FECHA_OBJETIVO','FUT_FECHA','FECHA_MADUREZ']


def leer(tabla, fecha=None):
    x=leer_gold(tabla)
    if fecha: x[fecha]=pd.to_datetime(x[fecha])
    return x


def add(base, data):
    assert len(base)==len(data) and base.index.equals(data.index)
    assert not set(base.columns)&set(data.columns)
    return pd.concat([base,data],axis=1)


def perfil(base):
    j=leer('dim_player','DATE_OF_BIRTH')
    cols=['DATE_OF_BIRTH','HEIGHT_IN_CM','FOOT','POSITION','SUB_POSITION','COUNTRY_OF_CITIZENSHIP','COUNTRY_OF_BIRTH']
    r=base[['PLAYER_ID']].merge(j[['PLAYER_ID']+cols],how='left',validate='many_to_one',on='PLAYER_ID').drop(columns='PLAYER_ID')
    r.insert(1,'EDAD',(base.VALUATION_DATE-r.DATE_OF_BIRTH).dt.days/365.2425)
    return r


def valoraciones(base,v):
    v=v.sort_values(KEY).reset_index(drop=True)
    g=v.groupby('PLAYER_ID',sort=False)
    h=v[KEY].copy()
    h['VALOR_ANTERIOR_EUR']=g.MARKET_VALUE_IN_EUR.shift()
    h['FECHA_VALOR_ANTERIOR']=g.VALUATION_DATE.shift()
    past=v[KEY+['MARKET_VALUE_IN_EUR']].rename(columns={'VALUATION_DATE':'_fecha','MARKET_VALUE_IN_EUR':'_valor'}).sort_values('_fecha')
    for m in (6,12,18):
        q=v[KEY].assign(_i=np.arange(len(v)),_q=v.VALUATION_DATE-pd.DateOffset(months=m))
        r=pd.merge_asof(q.sort_values('_q'),past,by='PLAYER_ID',left_on='_q',right_on='_fecha',direction='nearest',tolerance=pd.Timedelta(days=90)).sort_values('_i').reset_index(drop=True)
        assert (r._fecha.isna()|r._fecha.lt(v.VALUATION_DATE)).all()
        h[f'VALOR_PREVIO_{m}M_EUR']=r._valor; h[f'FECHA_VALOR_PREVIO_{m}M']=r._fecha
    h['VALOR_PICO_HISTORICO_EUR']=g.MARKET_VALUE_IN_EUR.cummax()
    h['FECHA_PICO_HISTORICO']=v.VALUATION_DATE.where(v.MARKET_VALUE_IN_EUR.eq(h.VALOR_PICO_HISTORICO_EUR)).groupby(v.PLAYER_ID).ffill()
    h['FECHA_PRIMERA_VALORACION']=g.VALUATION_DATE.transform('first')
    h['N_VALORACIONES_HIST']=g.cumcount()+1
    z=Ventanas(v.PLAYER_ID,v.VALUATION_DATE,{'n':np.ones(len(v))})
    for w in (180,365,730): h[f'N_VALORACIONES_{w}D']=z.suma(z.limites(v.PLAYER_ID,v.VALUATION_DATE,w),'n',True)
    diff=g.MARKET_VALUE_IN_EUR.diff()
    h['FECHA_ULT_CAMBIO_VALOR']=v.VALUATION_DATE.where(diff.notna()&diff.ne(0)).groupby(v.PLAYER_ID).ffill()
    h['CLUB_ID_ANTERIOR']=g.CLUB_ID.shift()
    ctx=contexto_valoraciones(v)
    return base[KEY].merge(h,on=KEY,how='left',validate='one_to_one').drop(columns=KEY),base[KEY].merge(pd.concat([v[KEY],ctx],axis=1),on=KEY,how='left',validate='one_to_one').drop(columns=KEY)


def partidos(base,p,comp):
    t=base.VALUATION_DATE; k=base.PLAYER_ID
    played=p.MINUTES_PLAYED.gt(0).astype(float).where(p.MINUTES_PLAYED.notna())
    typ=p.COMPETITION_ID.map(comp.set_index('COMPETITION_ID').TYPE)
    sub=p.COMPETITION_ID.map(comp.set_index('COMPETITION_ID').SUB_TYPE)
    typ=typ.mask(sub.eq('domestic_super_cup'),'domestic_cup').mask(sub.str.startswith('uefa_',na=False)&~typ.eq('national_team_competition'),'international_cup')
    win=p.IS_WIN.astype(float).where(p.MINUTES_PLAYED.notna()).where(played.ne(0),0)
    metrics={'PARTIDOS_REGISTRADOS':np.ones(len(p)),'PARTIDOS_JUGADOS':played,'MINUTOS':p.MINUTES_PLAYED,'GOLES':p.GOALS,'ASISTENCIAS':p.ASSISTS,'TITULARIDADES':p.IS_STARTER,'CAPITANIAS':p.IS_CAPTAIN,'AMARILLAS':p.YELLOW_CARDS,'ROJAS':p.RED_CARDS,'VICTORIAS':win}
    for name,category in CAT.items():
        sel=typ.eq(category)
        metrics[f'MINUTOS_{name}']=p.MINUTES_PLAYED.where(sel)
        metrics[f'PARTIDOS_{name}']=played.where(sel,0).where(typ.notna())
    z=Ventanas(p.PLAYER_ID,p.GAME_DATE,metrics); out={}
    for w in W:
        bounds=z.limites(k,t,w)
        for c in metrics: out[f'{c}_{w}D']=z.suma(bounds,c,c=='PARTIDOS_REGISTRADOS')
        prior=z.limites(k,t,w,lag=w)
        out[f'MINUTOS_{w}D_ANTERIORES']=z.suma(prior,'MINUTOS')
        out[f'PARTIDOS_{w}D_ANTERIORES']=z.suma(prior,'PARTIDOS_JUGADOS')
    hist=z.limites(k,t)
    out['PARTIDOS_JUGADOS_HIST']=z.suma(hist,'PARTIDOS_JUGADOS'); out['MINUTOS_HIST']=z.suma(hist,'MINUTOS')
    games=p.loc[played.eq(1),['PLAYER_ID','GAME_DATE']].drop_duplicates()
    last=ultimo(base,games,'PLAYER_ID','GAME_DATE',[]).GAME_DATE
    out['FECHA_ULT_PARTIDO']=last
    out['FECHA_PRIMER_PARTIDO']=k.map(games.groupby('PLAYER_ID').GAME_DATE.min()).where(last.notna())
    return pd.DataFrame(out)


def eventos(base,e):
    k=base.PLAYER_ID; t=base.VALUATION_DATE
    cols=['GAME_EVENT_ID','GAME_ID','EVENT_DATE','PLAYER_ID']
    roles=[e[cols]]
    for c in ('PLAYER_IN_ID','PLAYER_ASSIST_ID'):
        roles.append(e[['GAME_EVENT_ID','GAME_ID','EVENT_DATE',c]].rename(columns={c:'PLAYER_ID'}))
    r=pd.concat(roles,ignore_index=True).dropna(subset=['PLAYER_ID']).drop_duplicates(['GAME_EVENT_ID','PLAYER_ID'])
    r.PLAYER_ID=r.PLAYER_ID.astype('int64')
    z=Ventanas(r.PLAYER_ID,r.EVENT_DATE,{'n':np.ones(len(r))})
    out={'N_EVENTOS_365D':z.suma(z.limites(k,t,365),'n',True)}
    assert not r.groupby(['PLAYER_ID','GAME_ID']).EVENT_DATE.nunique().gt(1).any()
    g=r.drop_duplicates(['PLAYER_ID','GAME_ID']); z=Ventanas(g.PLAYER_ID,g.EVENT_DATE,{'n':np.ones(len(g))})
    out['N_PARTIDOS_CON_EVENTOS_365D']=z.suma(z.limites(k,t,365),'n',True)
    s=e[e.EVENT_TYPE.eq('substitutions')].copy(); motive=s.DESCRIPTION.str.split(',').str[-1].str.strip()
    v={'SUST_SALIDA':np.ones(len(s)),'SUST_LESION':motive.eq('Injury').astype(int),'SUST_TACTICA':motive.eq('Tactical').astype(int),'SUST_DESCANSO':motive.eq('Resting').astype(int),'N_SUST_MOTIVO_CONOCIDO':(motive.notna()&~motive.eq('Not reported')).astype(int)}
    z=Ventanas(s.PLAYER_ID,s.EVENT_DATE,v); b=z.limites(k,t,365)
    for c in v: out[f'{c}_365D']=z.suma(b,c,True)
    for w in (180,730): out[f'SUST_LESION_{w}D']=z.suma(z.limites(k,t,w),'SUST_LESION',True)
    ins=s.dropna(subset=['PLAYER_IN_ID']); z=Ventanas(ins.PLAYER_IN_ID,ins.EVENT_DATE,{'n':np.ones(len(ins))})
    out['SUST_ENTRADA_365D']=z.suma(z.limites(k,t,365),'n',True)
    out['FECHA_ULT_SUST_LESION']=ultimo(base,s.loc[motive.eq('Injury'),['PLAYER_ID','EVENT_DATE']].drop_duplicates(),'PLAYER_ID','EVENT_DATE',[]).EVENT_DATE
    return pd.DataFrame(out)


def transferencias(base,tr):
    k=base.PLAYER_ID; t=base.VALUATION_DATE
    vals={'n':np.ones(len(tr)),'paid':tr.TRANSFER_FEE.gt(0),'free':tr.TRANSFER_FEE.eq(0),'known':tr.TRANSFER_FEE.notna(),'fee':tr.TRANSFER_FEE}
    z=Ventanas(tr.PLAYER_ID,tr.TRANSFER_DATE,vals); b=z.limites(k,t); out={}
    out['N_TRANSFER_HIST']=z.suma(b,'n',True)
    for w in (180,365,730): out[f'N_TRANSFER_{w}D']=z.suma(z.limites(k,t,w),'n',True)
    for name,c in [('PAGADAS','paid'),('SIN_COSTO','free'),('FEE_CONOCIDO','known')]: out[f'N_TRANSFER_{name}_HIST']=z.suma(b,c,True)
    dest=tr.sort_values('TRANSFER_DATE').drop_duplicates(['PLAYER_ID','TO_CLUB_ID']); zz=Ventanas(dest.PLAYER_ID,dest.TRANSFER_DATE,{'n':np.ones(len(dest))})
    out['N_CLUBES_DESTINO_HIST']=zz.suma(zz.limites(k,t),'n',True)
    amb=tr.duplicated(['PLAYER_ID','TRANSFER_DATE'],False)
    lastcols=['TRANSFER_FEE','MARKET_VALUE_IN_EUR','FROM_CLUB_ID','TO_CLUB_ID']
    hist=tr[['PLAYER_ID','TRANSFER_DATE']+lastcols].copy(); hist.loc[amb,lastcols]=np.nan
    last=ultimo(base,hist.drop_duplicates(['PLAYER_ID','TRANSFER_DATE']),'PLAYER_ID','TRANSFER_DATE',lastcols)
    for c,name in zip(last.columns,['FECHA_ULT_TRANSFER','ULT_TRANSFER_FEE','ULT_TRANSFER_VALOR_EUR','ULT_TRANSFER_FROM_CLUB_ID','ULT_TRANSFER_TO_CLUB_ID']): out[name]=last[c]
    h=tr.sort_values('TRANSFER_DATE').copy(); h['max']=h.groupby('PLAYER_ID').TRANSFER_FEE.cummax(); h['max']=h.groupby('PLAYER_ID')['max'].ffill()
    h=h.groupby(['PLAYER_ID','TRANSFER_DATE'],as_index=False)['max'].max()
    out['MAX_TRANSFER_FEE_HIST']=ultimo(base,h,'PLAYER_ID','TRANSFER_DATE',['max'])['max']
    out['SUM_TRANSFER_FEE_HIST']=z.suma(b,'fee')
    b=z.limites(k,t,730); out['SUM_TRANSFER_FEE_730D']=z.suma(b,'fee'); out['N_TRANSFER_FEE_CONOCIDO_730D']=z.suma(b,'known',True)
    return pd.DataFrame(out)


def contexto(base,p,tr,comp,economic):
    t=base.VALUATION_DATE; club=base.CLUB_ID.fillna(-1).astype('int64')
    mapping={'COUNTRY_NAME':'PAIS_COMPETICION','TYPE':'TIPO_COMPETICION','SUB_TYPE':'SUBTIPO_COMPETICION','CONFEDERATION':'CONFEDERACION'}
    c=base[['COMPETITION_ID']].merge(comp[['COMPETITION_ID']+list(mapping)],on='COMPETITION_ID',how='left',validate='many_to_one').drop(columns='COMPETITION_ID').rename(columns=mapping)
    c=add(c,economic); out={}
    assert not p.groupby(['GAME_ID','CLUB_ID'])[['GAME_DATE','IS_WIN']].nunique().gt(1).any().any()
    matches=p.drop_duplicates(['GAME_ID','CLUB_ID']); z=Ventanas(matches.CLUB_ID,matches.GAME_DATE,{'n':np.ones(len(matches)),'win':matches.IS_WIN})
    b=z.limites(club,t,365); out['CLUB_PARTIDOS_365D']=z.suma(b,'n',True); out['CLUB_VICTORIAS_365D']=z.suma(b,'win')
    factor=int(max(p.CLUB_ID.max(),club.max()))+1
    pk=p.PLAYER_ID.to_numpy('int64')*factor+p.CLUB_ID.to_numpy('int64')
    bk=np.where(club.ge(0),base.PLAYER_ID.to_numpy('int64')*factor+club,-1)
    # Factorizar pares juntos antes de codificar fecha, evitando overflow de int64.
    codes=pd.factorize(np.r_[pk,bk])[0]; codes[len(pk):][bk<0]=-1
    z=Ventanas(codes[:len(pk)],p.GAME_DATE,{'min':p.MINUTES_PLAYED,'n':p.MINUTES_PLAYED.gt(0).astype(float).where(p.MINUTES_PLAYED.notna())})
    b=z.limites(codes[len(pk):],t,365); out['MINUTOS_CON_CLUB_ACTUAL_365D']=z.suma(b,'min'); out['PARTIDOS_CON_CLUB_ACTUAL_365D']=z.suma(b,'n')
    for idcol,direction,amount in [('TO_CLUB_ID','ENTRADA','GASTO'),('FROM_CLUB_ID','SALIDA','INGRESO')]:
        z=Ventanas(tr[idcol],tr.TRANSFER_DATE,{'n':np.ones(len(tr)),'fee':tr.TRANSFER_FEE,'known':tr.TRANSFER_FEE.notna()}); b=z.limites(club,t,365)
        out[f'CLUB_N_{direction}S_365D']=z.suma(b,'n',True)
        out[f'CLUB_{amount}_CONOCIDO_365D']=z.suma(b,'fee')
        out[f'CLUB_MAX_{amount}_365D']=z.maximo(b,'fee')
        out[f'CLUB_N_FEE_{direction}_CONOCIDO_365D']=z.suma(b,'known',True)
    return add(c,pd.DataFrame(out))


def main():
    pd.options.mode.copy_on_write = True
    PROCESADOS.mkdir(parents=True,exist_ok=True); CSVS.mkdir(parents=True,exist_ok=True)
    base=pd.read_csv(PROCESADOS/'04_dataset_objetivo.csv',parse_dates=DATES,low_memory=False)
    assert not base.duplicated(KEY).any() and base.MARKET_VALUE_IN_EUR.gt(0).all()
    v=leer('fact_player_valuation','VALUATION_DATE'); comp=leer('dim_competition'); original=base
    b,ctx=valoraciones(base,v); print('B: historial y contexto económico listos',flush=True)
    blocks=[('A',perfil(base)),('B',b)]; del v,b
    p=leer('fact_player_match','GAME_DATE'); blocks.append(('C',partidos(base,p,comp))); print('C: partidos listos',flush=True)
    e=leer('fact_match_event','EVENT_DATE'); blocks.append(('D',eventos(base,e))); del e; print('D: eventos listos',flush=True)
    tr=leer('fact_transfer','TRANSFER_DATE'); blocks.append(('E',transferencias(base,tr))); print('E: transferencias listas',flush=True)
    blocks.append(('F',contexto(base,p,tr,comp,ctx))); del p,tr,ctx; print('F: contexto listo',flush=True)
    blocks.append(('G',pd.DataFrame({'MES_VALORACION':base.VALUATION_DATE.dt.month,'ANIO_VALORACION':base.VALUATION_DATE.dt.year})))
    base=pd.concat([original]+[d for _,d in blocks],axis=1,copy=False)
    assert base.columns.is_unique
    pd.testing.assert_frame_equal(base[original.columns],original)
    assert not base.duplicated(KEY).any() and 'SPLIT' not in base
    summary=[]
    for block,d in [('04',original)]+blocks:
        for col in d:
            summary.append(dict(bloque=block,columna=col,dtype=str(d[col].dtype),n=len(d),nulos=int(d[col].isna().sum()),nulos_pct=100*d[col].isna().mean()))
    schema=pd.DataFrame(summary)
    schema.to_csv(CSVS/'05_esquema_cobertura.csv',index=False)
    catalog=pd.read_csv(RAIZ/'docs'/'05_catalogo_columnas.csv')
    assert set(catalog.columna)==set(schema.columna)
    catalog.merge(schema.drop(columns='bloque'),on='columna',validate='one_to_one').to_csv(CSVS/'05_diccionario_columnas.csv',index=False)
    base.to_csv(PROCESADOS/'05_dataset_base.csv',index=False,chunksize=10000)
    print('OBT:',base.shape,'jugadores:',base.PLAYER_ID.nunique(), 'etiquetas:',base[OBJETIVO].notna().sum(),flush=True)
    print('Columnas por bloque:',[(b,len(d.columns)) for b,d in blocks],flush=True)

if __name__=='__main__': main()
