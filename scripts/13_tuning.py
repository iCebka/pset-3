#!/usr/bin/env python3
"""Tuning real con MLflow por defecto; --sin-mlflow permite ejecución local explícita."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.tuning import ejecutar,MODELOS
from src.tracking_tuning import Tracking
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--modelos',nargs='+',choices=MODELOS,default=list(MODELOS)); p.add_argument('--hilos',type=int,default=4)
    p.add_argument('--sin-mlflow',action='store_true'); a=p.parse_args()
    if a.hilos<1: p.error('hilos debe ser positivo')
    ejecutar(a.modelos,a.hilos,None if a.sin_mlflow else Tracking())
