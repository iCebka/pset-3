#!/usr/bin/env python3
"""Genera el prompt; evalúa una respuesta manual en la misma muestra OOF."""
import argparse
import math
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from src.experimento_llm import cargar, preparar, evaluar, OUT


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('accion', choices=['generar','evaluar'])
    p.add_argument('--modelo-llm', help='Nombre y versión/etiqueta del modelo usado en el chat')
    p.add_argument('--tiempo-s', type=float, help='Tiempo manual de respuesta, opcional')
    a=p.parse_args()
    if a.accion=='evaluar' and not (a.modelo_llm and a.modelo_llm.strip()):
        p.error('evaluar requiere --modelo-llm')
    if a.tiempo_s is not None and (not math.isfinite(a.tiempo_s) or a.tiempo_s<0):
        p.error('--tiempo-s debe ser finito y no negativo')
    d,it,iv=cargar()
    if a.accion=='generar':
        c=preparar(d,it,iv)
        print(f"Fold {c['fold']}: {len(c['ejemplos'])} ejemplos, {len(c['consultas'])} consultas")
        print('Prompt:',OUT/'prompt_llm.txt')
        print('Copia solo ese prompt a un chat nuevo. Guarda su respuesta en:',OUT/'respuestas_llm.txt')
        print('SHA256:',c['sha256_prompt'])
    else:
        evaluar(d,it,iv,a.modelo_llm,a.tiempo_s)
        print('Resultados: outputs/csvs/12_llm_*.csv; metadata: outputs/artifacts/llm/evaluacion.json')

if __name__=='__main__': main()
