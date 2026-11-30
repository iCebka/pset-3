#!/usr/bin/env python3
"""Reconciliación independiente de predicciones OOF y métricas persistidas."""
import sys,json
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
from src.config import RAIZ, OBJETIVO, CSVS
from src.validacion import leer_datos, leer_manifiestos, indices_cv, ANIOS_CV, CLAVES, SEMILLA
from src.metricas import evaluar_scores, evaluar_alertas, alertas_top_k, reduccion_no_alertada
from src.baselines import regla


def verificar():
    d=leer_datos(usecols=CLAVES+["FECHA_MADUREZ",OBJETIVO,"MARKET_VALUE_IN_EUR","FUT_VALOR_EUR","EDAD","MINUTOS_180D","MINUTOS_180D_ANTERIORES"])
    split,cv=leer_manifiestos(d); folds=indices_cv(cv)
    d=d.loc[split.split.eq("train")].reset_index(drop=True)
    y=d[OBJETIVO].astype(int).to_numpy(); v=d.MARKET_VALUE_IN_EUR.to_numpy(); f=d.FUT_VALOR_EUR.to_numpy(); ref=regla(d)
    desempate=pd.util.hash_pandas_object(d[CLAVES].assign(semilla=SEMILLA),index=False).to_numpy()
    res=[]
    for p in sorted((RAIZ/'outputs/artifacts/candidatos').glob('*_20*.json')):
        r=json.loads(p.read_text()); row=next(x for x in r['metricas'] if x['rol']=='val'); anio=row['fold']; it,iv=folds[ANIOS_CV.index(anio)]
        with np.load(p.with_suffix('.npz')) as archivo:
            s=archivo['scores']; assert np.array_equal(archivo['indices'],iv)
        assert d.FECHA_MADUREZ.iloc[it].max()<d.VALUATION_DATE.iloc[iv].min()
        assert np.isfinite(s).all() and ((0<=s)&(s<=1)).all()
        def eq(m,k):
            for key,val in m.items(): np.testing.assert_allclose(val,k[key],rtol=1e-8,atol=1e-9,equal_nan=True)
        eq(evaluar_scores(y[iv],s),row)
        eq(evaluar_alertas(y[iv],s>=.5,v[iv],f[iv]),row)
        b=evaluar_alertas(y[iv],ref[iv],v[iv],f[iv]);
        for k in r['topk']:
            if k['rol']!='val': continue
            a=alertas_top_k(s,k['k'],desempate[iv]); m=evaluar_alertas(y[iv],a,v[iv],f[iv]); eq(m,k)
            if k['presupuesto']=='igual_heuristica':
                assert k['k']==int(ref[iv].sum()); eq({'reduccion_no_alertada':reduccion_no_alertada(m['perdida_valor_no_alertada_eur'],b['perdida_valor_no_alertada_eur'])},k)
        res.append({'modelo':row['modelo'],'feature_set':row['feature_set'],'fold':anio,'n_val':len(iv),'estado':'OK'})
    pd.DataFrame(res).to_csv(CSVS/'11_verificacion_oof.csv',index=False)
    print(f'{len(res)} folds reconciliados')

if __name__=='__main__': verificar()
