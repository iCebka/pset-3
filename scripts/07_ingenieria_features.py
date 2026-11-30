"""Materializa derivadas y evidencia exclusivamente sobre desarrollo maduro."""
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.config import PROCESADOS, CSVS, FIGS, OBJETIVO
from src.ingenieria import KEY, CAT, fuentes, derivar


def evidencia(x,y):
    ok=x.notna(); x=x[ok]; y=y[ok]; n=len(x)
    r=dict(n=n,nulos=len(ok)-n,cobertura_pct=100*n/len(ok),n_distintos=x.nunique(),spearman=np.nan,pearson=np.nan,prevalencia_baja_pct=np.nan,prevalencia_alta_pct=np.nan,n_bajo=0,n_alto=0,limite_bajo=np.nan,limite_alto=np.nan,asimetria=np.nan)
    if n and x.nunique()>1:
        a,b=x.quantile([.25,.75]);
        if x.nunique()==2: a,b=x.min(),x.max()
        r.update(spearman=x.corr(y,method='spearman'),pearson=x.corr(y),asimetria=x.skew(),limite_bajo=a,limite_alto=b)
        if a<b:
            low=x.le(a); high=x.ge(b)
            r.update(n_bajo=int(low.sum()),n_alto=int(high.sum()),prevalencia_baja_pct=100*y[low].mean(),prevalencia_alta_pct=100*y[high].mean())
    return r


def main():
    import matplotlib; matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    src=PROCESADOS/'06_dataset_depurado.csv'; dst=PROCESADOS/'07_dataset_features.csv'; tmp=dst.with_suffix('.tmp')
    key=pd.read_csv(src,usecols=KEY+['CLUB_ID','COMPETITION_ID'],parse_dates=['VALUATION_DATE']); assert not key.duplicated(KEY).any()
    print('Reconstruyendo historia y denominadores retrospectivos',flush=True)
    h=fuentes(key); del key
    print('Fuentes listas',flush=True)
    chunks=[]; n=0; labels=0; coverage=None; dictionary=None; basecols=None; originals=[]
    for d in pd.read_csv(src,chunksize=30000,low_memory=False):
        r,cat=derivar(d,h.iloc[n:n+len(d)].set_axis(d.index)); assert r.index.equals(d.index)
        if dictionary is None: dictionary=cat; basecols=d.columns.tolist()
        assert cat.equals(dictionary)
        dev=d.VALUATION_DATE.ge('2014-01-01')&d.FECHA_MADUREZ.lt('2023-07-01')&d.ESTADO_ETIQUETA.eq('etiquetada')&d[OBJETIVO].notna()
        chunks.append(pd.concat([r.loc[dev],d.loc[dev,[OBJETIVO]]],axis=1))
        originals.append(d.loc[dev,['MARKET_VALUE_IN_EUR']])
        joined=pd.concat([d,r],axis=1); assert joined.columns.is_unique
        joined.to_csv(tmp,index=False,mode='w' if n==0 else 'a',header=n==0,chunksize=5000)
        count=joined.notna().sum(); coverage=count if coverage is None else coverage.add(count)
        n+=len(d); labels+=d[OBJETIVO].notna().sum()
    assert n==len(h); tmp.replace(dst); del h
    print(f'Salida {n} filas, {len(coverage)} columnas, {labels} etiquetas',flush=True)
    dev=pd.concat(chunks,ignore_index=True); del chunks
    orig=pd.concat(originals,ignore_index=True); y=dev.pop(OBJETIVO); assert len(y)>0
    ev=pd.DataFrame([dict(feature=c,**evidencia(dev[c],y)) for c in dev]); ev.to_csv(CSVS/'07_evidencia_features.csv',index=False)
    dictionary=dictionary.merge(ev,on='feature',validate='one_to_one'); dictionary['nulos_pct_total']=dictionary.feature.map(100*(1-coverage/n)); dictionary['rol']='candidata'; dictionary.to_csv(CSVS/'07_diccionario_derivadas.csv',index=False)
    base=pd.read_csv(CSVS/'05_diccionario_columnas.csv'); meta=[]
    for _,row in base.iterrows():
        c=row.columna; rol='candidata'; enc='numérica; imputación/escalado en pipeline según modelo'
        if c==OBJETIVO: rol='target'; enc='binaria 0/1 o NULL'
        elif c in ['PLAYER_ID','VALUATION_DATE','VALUATION_DATE_KEY','CLUB_ID','CLUB_ID_ANTERIOR','ULT_TRANSFER_FROM_CLUB_ID','ULT_TRANSFER_TO_CLUB_ID','ANIO_VALORACION','MES_VALORACION'] or c.startswith(('FECHA_','FUT_','ESTADO_')) or c=='DATE_OF_BIRTH': rol='auxiliar/no predictor'; enc='no codificar como X'
        elif c in CAT: enc='OneHotEncoder(handle_unknown="ignore") + categoría desconocida, fit solo train; cardinalidad a revisar en 08'
        meta.append(dict(feature=c,grupo=row.bloque,formula=row.descripcion,insumos=row.fuente,disponibilidad='No predictor / auditoría' if rol!='candidata' else 'Snapshot no historizado: verificar disponibilidad' if row.bloque in ['A','F.1'] else 'Agregado retrospectivo o valor actual en t, según catálogo 05',codificacion=enc,rol=rol,nulos_pct_total=100*(1-coverage[c]/n)))
    allcols=pd.concat([pd.DataFrame(meta),dictionary],ignore_index=True); allcols.to_csv(CSVS/'07_diccionario_features.csv',index=False)
    bands=[('RET_12M',[-np.inf,-.3,-.1,0,.1,.3,np.inf]),('VAR_MINUTOS_180D',[-np.inf,-1/3,0,1/3,np.inf]),('VALOR_REL_CLUB_MEDIANO',[0,.5,1,2,5,np.inf]),('DRAWDOWN',[0,.1,.3,.5,.75,np.inf]),('EDAD_CUADRADA',[225,441,576,729,900,1089,1296,np.inf]),('TIENE_MINUTOS_365D',[-.5,.5,1.5])]
    result=[]
    for c,bins in bands:
        a=pd.DataFrame({'rango':pd.cut(dev[c],bins,right=False),'y':y}); s=a.groupby('rango',observed=True).y.agg(n='size',positivos='sum',prevalencia='mean').reset_index(); s['feature']=c; s['prevalencia_pct']=100*s.pop('prevalencia'); result.append(s)
    pd.concat(result).to_csv(CSVS/'07_segmentos.csv',index=False)
    pd.DataFrame([dict(filas=n,columnas_base=len(basecols),derivadas=len(dictionary),columnas_total=len(coverage),etiquetas=labels,desarrollo_etiquetado=len(y),positivos=int(y.sum()))]).to_csv(CSVS/'07_resumen.csv',index=False)
    pd.DataFrame([dict(original='MARKET_VALUE_IN_EUR',derivada='LOG_MARKET_VALUE_IN_EUR',asimetria_original=orig.MARKET_VALUE_IN_EUR.skew(),asimetria_log=dev.LOG_MARKET_VALUE_IN_EUR.skew())]).to_csv(CSVS/'07_transformaciones.csv',index=False)
    for a in result:
        c=a.feature.iloc[0]; fig,ax=plt.subplots(figsize=(7,3.8)); ax.bar(a.rango.astype(str),a.prevalencia_pct); ax.set(ylabel='Prevalencia (%)',title=c); ax.tick_params(axis='x',rotation=25); fig.tight_layout(); fig.savefig(FIGS/f'07_{c.lower()}.png',dpi=130); plt.close(fig)
    print(ev.sort_values('spearman',key=abs,ascending=False).head(12).to_string(index=False),flush=True)

if __name__=='__main__':
    main()
    from src.informe_features import main as informe
    informe()
