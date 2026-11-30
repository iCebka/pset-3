#!/usr/bin/env python3
import argparse,sys,fcntl
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.registro_final import registrar, OUT
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--hilos',type=int,default=4); p.add_argument('--solo-verificar',action='store_true'); a=p.parse_args()
    OUT.mkdir(parents=True,exist_ok=True)
    with (OUT/'ejecucion.lock').open('a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        registrar(a.hilos,a.solo_verificar)
