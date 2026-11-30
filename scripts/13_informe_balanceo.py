#!/usr/bin/env python3
"""Auditoría OOF y MLflow, comparaciones pareadas y consolidación del tuning."""
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.balanceo import informe
from src.tracking_tuning import Tracking
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--hilos',type=int,default=4);a=p.parse_args()
    informe(Tracking(),a.hilos)
