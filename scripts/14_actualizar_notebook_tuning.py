#!/usr/bin/env python3
"""Añade celdas de balanceo al notebook 04 existente. Idempotente, no reescribe contenido previo."""
import json
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'notebooks/04_tuning.ipynb'
n=json.loads(p.read_text()); marker='## 13B — Balanceo pareado'
if any(marker in ''.join(c.get('source',[])) for c in n['cells']):
    print('Sección 13B ya incorporada'); raise SystemExit(0)
md=dict(cell_type='markdown',metadata={},source=[marker+'\n','Se mantienen hiperparámetros, folds y CORE; se modifica únicamente la ponderación. Comparar a igual presupuesto, no solo a umbral 0.5.'])
code=dict(cell_type='code',metadata={},execution_count=None,outputs=[],source=["from pathlib import Path\n","import pandas as pd\n","root = Path.cwd() if (Path.cwd()/'outputs').exists() else Path.cwd().parent\n","csvs = root/'outputs/csvs'\n","b = pd.read_csv(csvs/'13_balanceo_comparacion.csv')\n","display(b[['modelo','config','delta_val_roc_auc_mean','delta_val_recall_mean','delta_val_brier_mean']])\n","e = pd.read_csv(csvs/'13_balanceo_comparacion_economica.csv')\n","display(e[e.presupuesto.eq('igual_heuristica')].groupby(['modelo','politica'])['delta_cobertura_monetaria'].mean())\n","display(pd.read_csv(csvs/'13_balanceo_tuning_consolidado.csv')[['modelo','feature_set','config','tratamiento','val_roc_auc_mean']].head(15))"])
if n.get('nbformat_minor',0)>=5: md['id']='balanceo-13b'; code['id']='balanceo-13b-code'
n['cells'] += [md,code]; tmp=p.with_suffix('.tmp'); tmp.write_text(json.dumps(n,indent=1,ensure_ascii=False)+'\n'); tmp.replace(p); print('Sección 13B incorporada')
