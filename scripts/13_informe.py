#!/usr/bin/env python3
import argparse,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.informe_tuning import generar
if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--parcial',action='store_true'); a=p.parse_args(); generar(exigir_completo=not a.parcial)
