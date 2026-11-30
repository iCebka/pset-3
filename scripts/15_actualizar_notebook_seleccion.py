#!/usr/bin/env python3
"""Añade resultados ya calculados; jamás ajusta ni predice sobre holdout."""
import json
from pathlib import Path
p=Path(__file__).resolve().parents[1]/'notebooks/05_seleccion.ipynb'
n=json.loads(p.read_text()); marker='## 6. Evaluación final — holdout'
if any(marker in ''.join(c.get('source',[])) for c in n['cells']):
    print('Sección 15 ya incorporada'); raise SystemExit(0)
md=dict(cell_type='markdown',metadata={},source=[marker+'\n','Los dos finalistas se ajustaron sobre todo desarrollo con la configuración congelada. Los resultados de prueba no modifican la selección ni el umbral. K se obtiene de la regla de negocio en el lote; score p×V. La evaluación es confirmatoria.'])
code=dict(cell_type='code',metadata={},execution_count=None,outputs=[],source=["R = pd.read_csv(csvs/'15_resumen.csv')\n","Q = pd.read_csv(csvs/'15_politicas.csv')\n","display(R[['id','auc_cv','auc_sd_cv','roc_auc','average_precision','brier','train_roc_auc','brecha_train_test','fit_s','infer_ms_fila']])\n","display(Q[Q.presupuesto.eq('igual_heuristica')][['id','politica','k','umbral','recall','precision','f2','cobertura_monetaria','perdida_valor_no_alertada_eur','reduccion_no_alertada_vs_heuristica','tn','fp','fn','tp']])\n","display(pd.read_csv(csvs/'15_referencias.csv'))\n","for name in ['roc','pr','calibracion','cobertura','tiempo']:\n","    display(Image(filename=str(figs/f'15_{name}.png')))\n","display(pd.read_csv(csvs/'15_corridas.csv'))\n","resultado=json.loads((root/'outputs/artifacts/final/resultado.json').read_text())\n","assert resultado['holdout_evaluado'] and len(R)==2\n","print('Evaluación final registrada; selección CV conservada.')"])
if n.get('nbformat_minor',0)>=5: md['id']='final-15'; code['id']='final-15-code'
n['cells'] += [md,code]; tmp=p.with_suffix('.tmp'); tmp.write_text(json.dumps(n,indent=1,ensure_ascii=False)+'\n'); tmp.replace(p); print('Sección 15 incorporada')
