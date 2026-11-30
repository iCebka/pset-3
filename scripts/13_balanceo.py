#!/usr/bin/env python3
"""Balanceo de las cinco mejores configuraciones CORE por familia."""
import argparse, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.balanceo import ejecutar, preparar, MODELOS
from src.tracking_tuning import Tracking
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--hilos',type=int,default=4)
    p.add_argument('--modelos',nargs='+',choices=MODELOS,default=list(MODELOS))
    p.add_argument('--solo-plan',action='store_true',help='Valida contrato y checkpoints y congela el plan sin entrenar')
    a=p.parse_args()
    if a.hilos<1:p.error('hilos debe ser positivo')
    if a.solo_plan:
        _,plan=preparar(a.hilos)
        for x in plan: print(x['modelo'],x['config'],x['auc_origen'],x['parametros'])
        print('15 configuraciones, 60 ajustes planificados; ningún entrenamiento realizado')
    else: ejecutar(Tracking(),a.hilos,a.modelos)
