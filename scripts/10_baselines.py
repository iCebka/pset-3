#!/usr/bin/env python3
"""Dos baselines, mismos folds, holdout no evaluado."""
import argparse
import sys
import json
import time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import joblib
from sklearn.dummy import DummyClassifier
from src.config import RAIZ, CSVS, OBJETIVO
from src.validacion import cargar_experimento, ANIOS_CV, SEMILLA, CLAVES
from src.pipeline import entradas, crear_pipeline
from src.baselines import HeuristicaNegocio, COLUMNAS_REGLA, regla, caida_participacion
from src.metricas import evaluar_scores, evaluar_alertas, reduccion_no_alertada, alertas_top_k, PRESUPUESTOS


def ejecutar(sin_mlflow=False):
    if not sin_mlflow:
        import mlflow  # falla explícitamente si no está instalado
    d, folds = cargar_experimento()
    out = RAIZ/'outputs'/'artifacts'/'baselines'; out.mkdir(parents=True, exist_ok=True)
    resultados, rankings, diagn = [], [], []
    nombres = ['dummy', 'heuristica']
    modelos = {'dummy': lambda: crear_pipeline(DummyClassifier(strategy='prior', random_state=SEMILLA), 'CORE'), 'heuristica': HeuristicaNegocio}
    Xs = {'dummy': entradas(d, 'CORE'), 'heuristica':d[COLUMNAS_REGLA]}
    y = d[OBJETIVO].astype(int).to_numpy()
    v, f = d.MARKET_VALUE_IN_EUR.to_numpy(), d.FUT_VALOR_EUR.to_numpy()
    # Identidad y semilla fijadas; desempate independiente del target y del valor.
    desempate = pd.util.hash_pandas_object(d[CLAVES].assign(semilla=SEMILLA), index=False).to_numpy()
    ref = regla(Xs['heuristica'])
    for nombre in nombres:
        for anio, (it, iv) in list(zip(ANIOS_CV, folds)) + [('completo', (np.arange(len(d)), None))]:
            m, X = modelos[nombre](), Xs[nombre]
            t = time.perf_counter(); m.fit(X.iloc[it], y[it]); fit = time.perf_counter()-t
            if nombre == 'heuristica':
                diagn.append({'fold':anio, 'p_no_alerta_train':m.probabilidades_[0], 'p_alerta_train':m.probabilidades_[1]})
            for rol, ix in [('train',it), ('val',iv)]:
                if ix is None: continue
                x = X.iloc[ix]
                t = time.perf_counter(); s = m.predict_proba(x)[:,1]; infer = time.perf_counter()-t
                a = m.predict(x)
                e = evaluar_alertas(y[ix],a,v[ix],f[ix]); b = evaluar_alertas(y[ix],ref[ix],v[ix],f[ix])
                resultados.append({'modelo':nombre,'fold':anio,'rol':rol,'n':len(ix),'prevalencia':y[ix].mean(),**evaluar_scores(y[ix],s),**e,'reduccion_no_alertada':reduccion_no_alertada(e['perdida_valor_no_alertada_eur'],b['perdida_valor_no_alertada_eur']),'fit_s':fit,'infer_s':infer,'infer_ms_fila':1000*infer/len(ix)})
                if nombre == 'heuristica':
                    caida, conocida = caida_participacion(x)
                    diagn.append({'fold':anio,'rol':rol,'n':len(ix),'n_caida_evaluable':int(conocida.sum()),'n_caida':int(caida.sum()),'n_edad':int((x.EDAD>30).sum()),'n_alertas':int(a.sum())})
                for etiqueta,k in [(f'top_{int(q*100)}',int(np.ceil(q*len(ix)))) for q in PRESUPUESTOS]+[('igual_heuristica',int(ref[ix].sum()))]:
                    # La regla conserva sus alertas literales al comparar con su propio presupuesto.
                    aa = ref[ix] if nombre=='heuristica' and etiqueta=='igual_heuristica' else alertas_top_k(s,k,desempate[ix])
                    r = evaluar_alertas(y[ix],aa,v[ix],f[ix])
                    rankings.append({'modelo':nombre,'fold':anio,'rol':rol,'presupuesto':etiqueta,'k':k,**r,'reduccion_no_alertada':reduccion_no_alertada(r['perdida_valor_no_alertada_eur'],b['perdida_valor_no_alertada_eur']) if etiqueta=='igual_heuristica' else np.nan})
            if anio=='completo': joblib.dump(m,out/f'{nombre}.joblib')
    R=pd.DataFrame(resultados); K=pd.DataFrame(rankings)
    R.to_csv(CSVS/'10_baselines_folds.csv', index=False); K.to_csv(CSVS/'10_baselines_topk.csv', index=False)
    pd.DataFrame(diagn).to_csv(CSVS/'10_heuristica_diagnostico.csv', index=False)
    val=R[R.rol.eq('val')]; cols=[c for c in R.select_dtypes('number').columns if c not in ['n']]
    resumen=val.groupby('modelo')[cols].agg(['mean','std']); resumen.columns=['_'.join(c) for c in resumen.columns]
    tr=R[(R.rol=='train') & (R.fold!='completo')].groupby('modelo')[cols].agg(['mean','std']); tr.columns=[f'{c}_train_{a}' for c,a in tr.columns]
    resumen=resumen.join(tr); resumen['roc_auc_brecha']=resumen.roc_auc_train_mean-resumen.roc_auc_mean
    resumen.to_csv(CSVS/'10_baselines_resumen.csv')
    ks=K[K.rol.eq('val')].groupby(['modelo','presupuesto'])[['precision','recall','cobertura_monetaria','perdida_valor_no_alertada_eur','reduccion_no_alertada','tasa_alertas']].agg(['mean','std']); ks.columns=['_'.join(c) for c in ks.columns]; ks.to_csv(CSVS/'10_baselines_topk_resumen.csv')
    kt=K[(K.rol=='train') & (K.fold!='completo')].groupby(['modelo','presupuesto'])[['precision','recall','cobertura_monetaria','perdida_valor_no_alertada_eur','reduccion_no_alertada','tasa_alertas']].agg(['mean','std']); kt.columns=['_'.join(c) for c in kt.columns]; kt.to_csv(CSVS/'10_baselines_topk_train_resumen.csv')
    from src.informe_baselines import figuras
    figuras(R,K)
    estado={'tracking':'no_registrado' if sin_mlflow else 'pendiente', 'run_ids':{}}
    if not sin_mlflow:
        from src.tracking import registrar_baseline
        for nombre in nombres:
            m=joblib.load(out/f'{nombre}.joblib'); metrics=resumen.loc[nombre].to_dict()
            for p,row in ks.loc[nombre].iterrows(): metrics.update({f'{p}_{k}':v for k,v in row.items()})
            for p,row in kt.loc[nombre].iterrows(): metrics.update({f'{p}_train_{k}':v for k,v in row.items()})
            for k,vv in R[(R.modelo==nombre)&(R.fold=='completo')].iloc[0].items():
                if isinstance(vv,(int,float,np.number)): metrics[f'full_train_{k}']=vv
            estado['run_ids'][nombre]=registrar_baseline(nombre,m,Xs[nombre],metrics,{'semilla':SEMILLA,'feature_set':'CORE' if nombre=='dummy' else 'REGLA_PSET1','strategy':'prior' if nombre=='dummy' else 'edad>30 OR caida_minutos>1/3','score':'prior' if nombre=='dummy' else 'frecuencia_train_por_grupo'},[CSVS/f for f in ['10_baselines_folds.csv','10_baselines_topk.csv','10_baselines_resumen.csv','10_baselines_topk_resumen.csv','10_heuristica_diagnostico.csv','10_baselines_topk_train_resumen.csv']])
        estado['tracking']='registrado'
    (CSVS/'10_tracking.json').write_text(json.dumps(estado,indent=2)+'\n')
    print(resumen[['roc_auc_mean','roc_auc_std','average_precision_mean','recall_mean','precision_mean','cobertura_monetaria_mean','brier_mean']].to_string())
    print(ks[['precision_mean','recall_mean','cobertura_monetaria_mean','reduccion_no_alertada_mean']].to_string())

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--sin-mlflow', action='store_true',help='Diagnóstico local explícito; no crea corridas MLflow'); ejecutar(p.parse_args().sin_mlflow)
