#!/usr/bin/env python3
"""Audita OOF y, salvo modo local, los IDs reales, estados y jerarquía MLflow."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import pandas as pd
from src.config import CSVS
from src.informe_tuning import generar
from src.tracking_tuning import Tracking
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--sin-mlflow',action='store_true'); a=p.parse_args(); generar()
    if not a.sin_mlflow:
        t=Tracking(); E=pd.read_csv(CSVS/'13_estado.csv'); assert E.run_id.notna().all() and E.run_id.nunique()==105
        padres={}
        for row in E.itertuples():
            r=t.m.get_run(row.run_id); tags=r.data.tags; assert r.info.status=='FINISHED' and tags['registro_completo']=='true' and tags['modelo']==row.modelo and tags['feature_set']==row.feature_set and tags.get('model_uri')
            parent=tags['mlflow.parentRunId']; assert padres.setdefault(row.modelo,parent)==parent
            p=t.m.get_run(parent); assert p.info.status=='FINISHED' and p.data.tags['registro_completo']=='true'
        assert len(set(padres.values()))==3; t.exportar(); print('105 hijas + 3 padres MLflow verificados')
    else: print('OOF verificado; tracking no verificado')
