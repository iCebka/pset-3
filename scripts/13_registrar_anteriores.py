#!/usr/bin/env python3
"""Backfill real de 10–12: métricas históricas y artefactos reproducidos; sin holdout."""
import sys,json,time,argparse
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import numpy as np
import pandas as pd
import joblib
from sklearn.dummy import DummyClassifier
from threadpoolctl import threadpool_limits
from src.config import RAIZ,CSVS,OBJETIVO
from src.validacion import cargar_experimento,ANIOS_CV,SEMILLA,PROTOCOLO,sha256
from src.pipeline import entradas,crear_pipeline,FEATURE_SETS
from src.modelos import crear_modelo,FAMILIAS
from src.baselines import HeuristicaNegocio,COLUMNAS_REGLA,regla
from src.tracking_tuning import Tracking,agregados
from src.metricas import evaluar_scores
from src.tuning import digest

A=RAIZ/'outputs/artifacts'; P=json.loads(PROTOCOLO.read_text()); PREFIX=digest(P)[:16]

def registrar(t,hilos):
    d,folds=cargar_experimento(); y=d[OBJETIVO].astype(int).to_numpy(); it,iv=folds[-1]
    # Baselines: conservar resultados del usuario, recuperar los pipelines completos ya serializados.
    R=pd.read_csv(CSVS/'10_baselines_folds.csv'); K=pd.read_csv(CSVS/'10_baselines_topk.csv')
    for n in ['dummy','heuristica']:
        key=f'10-{PREFIX}-{n}'
        if t.completa(key): continue
        with t.corrida(key,n,dict(fase='baseline',familia=n,modelo=n,feature_set='CORE' if n=='dummy' else 'REGLA_PSET1',artifact_fold='full_train',origen_metricas='etapa10_historica')):
            X=entradas(d,'CORE') if n=='dummy' else d[COLUMNAS_REGLA]; path=A/'baselines'/f'{n}.joblib'; m=joblib.load(path)
            r=R[(R.modelo==n)&(R.fold.astype(str)!='completo')]; k=K[(K.modelo==n)&(K.fold.astype(str)!='completo')]; assert len(r)==8 and len(k)==32
            t.parametros(dict(semilla=SEMILLA,estrategia='prior' if n=='dummy' else 'edad>30 OR caida_minutos>1/3',sha256_modelo=sha256(path)))
            t.metricas(agregados(r,k)); t.tabla(r,'folds.csv'); t.tabla(k,'topk.csv'); t.modelo(m,X); t.fin()
    # Candidatos: los checkpoints guardaron scores OOF, no pipelines. Reconstruir solo fold 2021.
    c=json.loads((A/'candidatos/contrato.json').read_text()); assert c['protocolo']==P
    import importlib.metadata as md
    for pkg,ver in c['versiones'].items():
        if md.version(pkg)!=ver: raise ValueError(f'Entorno de etapa 11 distinto: {pkg} {md.version(pkg)} != {ver}')
    for path,h in c['codigo'].items():
        if sha256(RAIZ/path)!=h: raise ValueError(f'Código de etapa 11 cambió: {path}')
    if hilos!=c['hilos']: raise ValueError(f'Usa --hilos {c["hilos"]} para reproducir etapa 11')
    for n in FAMILIAS:
        for fs in FEATURE_SETS:
            key=f'11-{PREFIX}-{digest(c)[:12]}-{n}-{fs}'
            if t.completa(key): continue
            paths=[A/'candidatos'/f'{n}_{fs}_{a}.json' for a in ANIOS_CV]; rr=[json.loads(p.read_text()) for p in paths]
            r=pd.DataFrame([x for z in rr for x in z['metricas']]); k=pd.DataFrame([x for z in rr for x in z['topk']]); X=entradas(d,fs)
            with t.corrida(key,f'{n}_{fs}',dict(fase='candidato',familia=FAMILIAS[n],modelo=n,feature_set=fs,artifact_fold='2021',origen_metricas='etapa11_historica',origen_modelo='reajuste_fold_2021')):
                m=crear_pipeline(crear_modelo(n,hilos),fs)
                with threadpool_limits(limits=hilos):
                    start=time.perf_counter(); m.fit(X.iloc[it],y[it]); dur=time.perf_counter()-start; s=m.predict_proba(X.iloc[iv])[:,1]
                with np.load(paths[-1].with_suffix('.npz')) as z: assert np.array_equal(z['indices'],iv); old=z['scores']
                delta=float(np.max(np.abs(s-old))); exact=bool(np.array_equal(s,old)); close=bool(np.allclose(s,old,rtol=1e-6,atol=1e-7)); t.m.set_tags({'reproduccion_exacta':str(exact).lower(),'reproduccion_tolerancia':str(close).lower()})
                t.parametros(dict(**rr[-1]['parametros'],semilla=SEMILLA,feature_set=fs,hilos=hilos)); t.metricas({**agregados(r,k),'refit_fit_s':dur,'refit_max_score_delta':delta,**{f'refit_{a}':b for a,b in evaluar_scores(y[iv],s).items()}})
                t.tabla(r,'folds_historicos.csv'); t.tabla(k,'topk_historicos.csv'); t.artefactos(paths+[p.with_suffix('.npz') for p in paths]+[A/'candidatos/contrato.json']); t.tabla(pd.DataFrame({'indice':iv,'score_reajuste':s,'score_historico':old}),'reproduccion_2021.csv'); t.modelo(m,X.iloc[it]); t.fin()
                print(n,fs,'reajuste exacto',exact,'delta',delta,flush=True)
        t.exportar()
    # LLM: llamada externa manual, no existe pipeline sklearn entrenado.
    meta=json.loads((A/'llm/evaluacion.json').read_text()); key=f'12-{meta["sha256_prompt"][:20]}-{meta["sha256_respuestas"][:20]}'
    if not t.completa(key):
        with t.corrida(key,meta['modelo_llm'],dict(fase='candidato',subfase='llm_diagnostico',familia='fundacional',modelo=meta['modelo_llm'],feature_set='PROMPT_17',artifact_fold='2021',pipeline_sklearn='no_aplica_llm_externo')):
            for filename,keyhash in [('prompt_llm.txt','sha256_prompt'),('respuestas_llm.txt','sha256_respuestas')]: assert sha256(A/'llm'/filename)==meta[keyhash]
            t.parametros(meta); r=pd.read_csv(CSVS/'12_llm_metricas.csv'); print(r.columns.tolist()); llm=r[r['modelo'].astype(str).str.lower().eq('llm') | r['modelo'].astype(str).str.lower().eq(meta['modelo_llm'].lower())]; assert len(llm)==1, 'No se identifica fila LLM'; t.metricas(llm.iloc[0].to_dict()); t.artefactos(list((A/'llm').glob('*'))+[p for p in CSVS.glob('12_llm_*.csv')]); t.fin()
    t.exportar()

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--hilos',type=int,default=4); a=p.parse_args(); registrar(Tracking(),a.hilos)
