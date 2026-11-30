#!/usr/bin/env python3
import argparse, sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.seleccion_final import ejecutar
if __name__=='__main__':
    p=argparse.ArgumentParser(description='Selección de finalistas con CV temporal, sin holdout ni nuevos fits')
    p.add_argument('--hilos',type=int,default=4)
    ejecutar(p.parse_args().hilos)
