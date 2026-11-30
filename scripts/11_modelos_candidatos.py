#!/usr/bin/env python3
"""Comparación local reproducible, reanudable por fold; no evalúa holdout."""
import argparse, gc, json, platform, sys, time, warnings
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import importlib.metadata as md
from threadpoolctl import threadpool_limits
from src.config import RAIZ, CSVS, OBJETIVO
from src.validacion import cargar_experimento, ANIOS_CV, SEMILLA, CLAVES, PROTOCOLO, sha256
from src.pipeline import crear_pipeline, entradas, FEATURE_SETS
from src.baselines import regla
from src.metricas import evaluar_scores, evaluar_alertas, reduccion_no_alertada, alertas_top_k, PRESUPUESTOS
from src.modelos import crear_modelo, FAMILIAS

OUT = RAIZ/'outputs'/'artifacts'/'candidatos'


def guardar_json(path,obj):
    tmp=path.with_suffix('.tmp'); tmp.write_text(json.dumps(obj,indent=2,default=str)+'\n'); tmp.replace(path)


def resumen():
    registros=[json.loads(p.read_text()) for p in sorted(OUT.glob('*_20*.json'))]
    if not registros: return
    R=pd.DataFrame([r for p in registros for r in p['metricas']]); K=pd.DataFrame([r for p in registros for r in p['topk']])
    R.to_csv(CSVS/'11_candidatos_folds.csv',index=False); K.to_csv(CSVS/'11_candidatos_topk.csv',index=False)
    claves=['modelo','feature_set']; cols=[c for c in R.select_dtypes('number').columns if c not in ['fold','n']]
    vals=R[R.rol=='val'].groupby(claves)[cols].agg(['mean','std']); vals.columns=['_'.join(c) for c in vals.columns]
    tr=R[R.rol=='train'].groupby(claves)[cols].agg(['mean','std']); tr.columns=[f'{c}_train_{a}' for c,a in tr.columns]
    vals=vals.join(tr); vals['n_folds']=R[R.rol=='val'].groupby(claves).fold.nunique(); vals['roc_auc_brecha']=vals.roc_auc_train_mean-vals.roc_auc_mean
    ks=K.groupby(claves+['rol','presupuesto'])[['precision','recall','cobertura_monetaria','perdida_valor_no_alertada_eur','reduccion_no_alertada','tasa_alertas']].agg(['mean','std']); ks.columns=['_'.join(c) for c in ks.columns]; ks.to_csv(CSVS/'11_candidatos_topk_resumen.csv')
    igual=ks.xs(('val','igual_heuristica'),level=['rol','presupuesto']); vals=vals.join(igual[['cobertura_monetaria_mean','reduccion_no_alertada_mean']].add_prefix('igual_heuristica_')); vals=vals.sort_values('roc_auc_mean',ascending=False); vals.to_csv(CSVS/'11_candidatos_resumen.csv')
    dif=[]
    for nombre,g in R[R.rol=='val'].groupby('modelo'):
        p=g.pivot(index='fold',columns='feature_set',values='roc_auc')
        if set(p.columns)==set(FEATURE_SETS) and len(p.dropna())==len(ANIOS_CV):
            delta=p.CORE_G2-p.CORE; dif.append(dict(modelo=nombre,delta_auc_mean=delta.mean(),delta_auc_std=delta.std(),folds_mejora=int((delta>0).sum())))
    pd.DataFrame(dif,columns=['modelo','delta_auc_mean','delta_auc_std','folds_mejora']).to_csv(CSVS/'11_comparacion_g2.csv',index=False)
    print(vals[['n_folds','roc_auc_mean','roc_auc_std','average_precision_mean','igual_heuristica_cobertura_monetaria_mean']].to_string(),flush=True)


def ejecutar(modelos,conjuntos,hilos):
    OUT.mkdir(parents=True,exist_ok=True)
    contrato={'protocolo':json.loads(PROTOCOLO.read_text()),'versiones':{p:md.version(p) for p in ['scikit-learn','xgboost','catboost','numpy','pandas']},'python':platform.python_version(),'hilos':hilos,'semilla':SEMILLA,'codigo':{p:sha256(RAIZ/p) for p in ['src/modelos.py','src/pipeline.py','src/metricas.py','src/seleccion.py','src/validacion.py','src/baselines.py','scripts/11_modelos_candidatos.py']},'tracking':'no_registrado','umbral_diagnostico':0.5}
    cp=OUT/'contrato.json'
    if cp.exists() and json.loads(cp.read_text())!=contrato: raise ValueError('Contrato cambió: archive outputs/artifacts/candidatos antes de reiniciar')
    guardar_json(cp,contrato)
    d,folds=cargar_experimento(); y=d[OBJETIVO].astype(int).to_numpy(); v,f=d.MARKET_VALUE_IN_EUR.to_numpy(),d.FUT_VALOR_EUR.to_numpy(); ref=regla(d); desempate=pd.util.hash_pandas_object(d[CLAVES].assign(semilla=SEMILLA),index=False).to_numpy()
    for nombre in modelos:
        for fs in conjuntos:
            X=entradas(d,fs)
            for anio,(it,iv) in zip(ANIOS_CV,folds):
                ruta=OUT/f'{nombre}_{fs}_{anio}.json'
                if ruta.exists() and ruta.with_suffix('.npz').exists(): continue
                assert d.FECHA_MADUREZ.iloc[it].max()<d.VALUATION_DATE.iloc[iv].min()
                model=crear_modelo(nombre,hilos); m=crear_pipeline(model,fs); base=dict(modelo=nombre,familia=FAMILIAS[nombre],feature_set=fs,fold=anio)
                print('FIT',nombre,fs,anio,flush=True)
                with warnings.catch_warnings(record=True) as ws, threadpool_limits(limits=hilos):
                    warnings.simplefilter('always'); t=time.perf_counter(); m.fit(X.iloc[it],y[it]); fit=time.perf_counter()-t; metricas,topk=[],[]
                    for rol,ix in [('train',it),('val',iv)]:
                        t=time.perf_counter(); s=m.predict_proba(X.iloc[ix])[:,1]; infer=time.perf_counter()-t; a=(s>=0.5).astype(np.int8); b=evaluar_alertas(y[ix],ref[ix],v[ix],f[ix]); e=evaluar_alertas(y[ix],a,v[ix],f[ix])
                        metricas.append(dict(**base,rol=rol,n=len(ix),prevalencia=y[ix].mean(),**evaluar_scores(y[ix],s),**e,reduccion_no_alertada=reduccion_no_alertada(e['perdida_valor_no_alertada_eur'],b['perdida_valor_no_alertada_eur']),fit_s=fit,infer_s=infer,infer_ms_fila=1000*infer/len(ix)))
                        for tag,k in [(f'top_{int(q*100)}',int(np.ceil(q*len(ix)))) for q in PRESUPUESTOS]+[('igual_heuristica',int(ref[ix].sum()))]:
                            aa=alertas_top_k(s,k,desempate[ix]); r=evaluar_alertas(y[ix],aa,v[ix],f[ix]); topk.append(dict(**base,rol=rol,presupuesto=tag,k=k,**r,reduccion_no_alertada=reduccion_no_alertada(r['perdida_valor_no_alertada_eur'],b['perdida_valor_no_alertada_eur']) if tag=='igual_heuristica' else np.nan))
                        if rol=='val': np.savez_compressed(ruta.with_suffix('.npz'),indices=iv,scores=s)
                guardar_json(ruta,dict(metricas=metricas,topk=topk,parametros=model.get_params(),avisos=[str(w.message) for w in ws],n_features=len(m.named_steps['preparacion'].get_feature_names_out()),iteraciones=getattr(m.named_steps['modelo'],'n_iter_',None)))
                print('OK',nombre,fs,anio,'AUC',round(metricas[-1]['roc_auc'],5),'fit',round(fit,2),flush=True); del m,model; gc.collect(); resumen()
    resumen()

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--modelos',nargs='+',choices=list(FAMILIAS),default=['logistica','arbol','hgb','xgboost','catboost','random_forest','mlp']); p.add_argument('--feature-sets',nargs='+',choices=FEATURE_SETS,default=list(FEATURE_SETS)); p.add_argument('--hilos',type=int,default=4); a=p.parse_args(); ejecutar(a.modelos,a.feature_sets,a.hilos)
