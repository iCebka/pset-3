#!/usr/bin/env python3
"""Comprobación de archivos, versiones y conectividad, sin entrenar ni evaluar test."""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import importlib.metadata as md
from src.config import RAIZ,PROCESADOS
from src.validacion import sha256,PROTOCOLO,ARCHIVO,SPLIT,CV,ANIOS_CV
from src.modelos import FAMILIAS
from src.pipeline import FEATURE_SETS
from src.tracking_tuning import Tracking
from src.espacios_busqueda import MODELOS,configuraciones
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); p.add_argument('--sin-mlflow',action='store_true'); a=p.parse_args()
    c=json.loads(PROTOCOLO.read_text()); A=RAIZ/'outputs/artifacts'; old=json.loads((A/'candidatos/contrato.json').read_text()); assert c==old['protocolo']
    for path,k in [(ARCHIVO,'sha256_dataset'),(SPLIT,'sha256_split'),(CV,'sha256_cv')]: assert sha256(path)==c[k],path
    for pkg,ver in old['versiones'].items(): assert md.version(pkg)==ver,(pkg,md.version(pkg),ver)
    for path,h in old['codigo'].items(): assert sha256(RAIZ/path)==h,path
    for n in FAMILIAS:
        for fs in FEATURE_SETS:
            for year in ANIOS_CV:
                for ext in ['json','npz']: assert (A/'candidatos'/f'{n}_{fs}_{year}.{ext}').is_file(),(n,fs,year,ext)
    for n in ['dummy','heuristica']: assert (A/'baselines'/f'{n}.joblib').is_file(),n
    meta=json.loads((A/'llm/evaluacion.json').read_text())
    for fn,k in [('prompt_llm.txt','sha256_prompt'),('respuestas_llm.txt','sha256_respuestas')]: assert sha256(A/'llm'/fn)==meta[k]
    for n in MODELOS: assert len(configuraciones(n))==30
    print('OK datos, código anterior, versiones, 56 checkpoints, baselines y LLM. Usa hilos=',old['hilos'])
    if not a.sin_mlflow:
        t=Tracking(); print('OK MLflow:',t.m.get_tracking_uri(),'experiment_id:',t.exp)
    else: print('MLflow no comprobado (--sin-mlflow)')
