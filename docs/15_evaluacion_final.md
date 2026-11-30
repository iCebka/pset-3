# 15 — Evaluación final confirmatoria

## Entrada y decisión congelada

Etapa 14: 134 candidatos, 536 folds auditados OK, 140 corridas FINISHED. Se verificaron hashes del ranking y la auditoría, y los modelos históricos reprodujeron las probabilidades de 4.000 observaciones de 2021 (delta máximo RF 3.33e-16, HGB 0). El preferido de CV es `random_forest_CORE_023_sin_balanceo` (AUC 0.771129, SD 0.007381, CM 0.896454); alternativa `hgb_CORE_default` (AUC 0.770348, SD 0.008824, CM 0.894669). La diferencia de AUC es 0.000781, menor que la variación temporal. Ambos usan CORE sin balanceo. Se conserva el orden CV como decisión previa al holdout; el test es una evaluación confirmatoria y sus resultados se reportan para ambos sin cambiar la selección ni reajustar la política. Si los resultados contradicen las expectativas, documentarlo antes de la entrega, sin repetir selección con el mismo test. El Registry se realiza en etapa 16.

## Ejecución

Desde `deliver/`, con la misma venv, MLflow activo y los archivos previos intactos:

```bash
python scripts/15_evaluacion_final.py --hilos 4 --solo-plan
python scripts/15_evaluacion_final.py --hilos 4
python scripts/15_actualizar_notebook_seleccion.py
```

El primer comando valida el protocolo, versiones, código, hashes, contrato de tuning y corridas origen y congela `outputs/artifacts/final/contrato.json`. No entrena ni evalúa. El segundo ajusta los dos pipelines completos sobre las 279306 filas de desarrollo. Reutiliza los hiperparámetros congelados, semilla 42, cuatro hilos y preparación ajustada exclusivamente al entrenamiento. Solo después de guardar ambos ajustes devuelve el holdout (63083 filas) desde el cargador de etapa 09. Evalúa únicamente esos dos modelos supervisados y los controles fijos (dummy con prior de desarrollo, heurística con probabilidades empíricas de desarrollo y ranking por valor). No cambia parámetros ni features. El tercer comando añade las tablas y figuras ya generadas al notebook 05, sin entrenar ni inferir.

## Métricas y regla operativa

ROC-AUC, AP, Brier, brecha train-test y coste temporal. La alerta operativa se define por score p × valor actual y K igual al número de alertas de la regla original en el lote. K no usa etiquetas ni valores futuros. Se conserva el desempate `id_fecha_us_seed42_v1`. El umbral es el mínimo score seleccionado, y en caso de empate manda el ranking determinista; K=0 implica no alertar. El producto es un score de exposición, no una estimación exacta de pérdida esperada. Se comparan las políticas probabilidad y exposición a K fijo; los presupuestos 10/20/30% y el umbral de probabilidad 0.5 son diagnósticos, no nuevas reglas elegibles. Se reportan matrices de confusión, F1/F2, recall, precision, cobertura y pérdida monetaria no alertada, reducción relativa contra la regla literal a mismo K y diferencia frente al control solo valor. La pérdida monetaria suma depreciaciones objetivo sobre observaciones, no transacciones ni ahorros realizados. No se conocen costes unitarios FP/FN. Se conserva la explicación por permutación de etapa 14 sin usar el holdout para selección de features.

## Persistencia y reanudación

El script guarda un contrato, dos joblib y metadatos `.fit.json`, dos NPZ de scores con claves alineadas y hash de modelo, y metadatos `.predict.json` bajo `outputs/artifacts/final/`. Si se interrumpe, repetir el mismo comando: no vuelve a entrenar ni a inferir cuando hay checkpoints íntegros; recupera o registra corridas por clave experimental. Un fallo antes de guardar un checkpoint puede requerir repetir esa operación; no se permite cambiar parámetros a partir del test. No eliminar el volumen Docker ni los artefactos. El bloqueo `flock` evita dos ejecuciones simultáneas. Se registran dos corridas nuevas `fase=final`, `holdout_evaluado=true`, `artifact_fold=full_train`, con modelo completo, firma, ejemplo, métricas, referencia de run origen, contrato y scores. No se crean aún alias Registry. `docs/corridas.csv` se actualiza desde MLflow.

## Salidas

- `outputs/csvs/15_resumen.csv`: dos finalistas; métricas test, CV, train, tiempo, alertas, umbral y negocio.
- `15_politicas.csv`: comparaciones a igual K y presupuestos diagnósticos.
- `15_calibracion.csv`, `15_referencias.csv`, `15_corridas.csv`.
- `outputs/figs/15_{roc,pr,calibracion,cobertura,tiempo}.png`.
- `outputs/artifacts/final/resultado.json`: IDs de corrida y modelo, hashes, decisión CV y confirmación de evaluación.

Para enviar resultados sin modelos pesados:

```bash
tar -czf etapa15_resultados.tar.gz outputs/csvs/15_*.csv outputs/figs/15_*.png outputs/artifacts/final/contrato.json outputs/artifacts/final/resultado.json outputs/artifacts/final/*.fit.json outputs/artifacts/final/*.predict.json docs/corridas.csv
```

Validación local del paquete: pruebas unitarias sintéticas de presupuesto, empates, K=0, calibración, ajuste de ambos modelos, evaluación y reanudación. No se ejecutó el holdout real ni se probó contra el servidor MLflow del usuario en el entorno de generación. La ejecución definitiva requiere las versiones congeladas y la base local. El tiempo registrado mide el ajuste y predicción por lotes con el preprocesamiento incluido; las condiciones de recursos de la máquina pueden afectar la comparación temporal.

## Cierre de etapa y estado definitivo

Evaluación local concluida sobre 63.083 observaciones (13.463 positivas) tras dos fits sobre 279.306 filas. Las 142 corridas están FINISHED.

| Métrica test | RF #23 | HGB default |
|---|---:|---:|
| ROC-AUC | 0,777114 | 0,775905 |
| AP | 0,520457 | 0,514925 |
| Brier | 0,138012 | 0,137884 |
| Fit (s) | 30,26 | 15,19 |
| Cobertura monetaria | 87,9190 % | 87,9704 % |
| Reducción de depreciación no alertada vs regla | 78,58 % | 78,68 % |

A igual K=13.628, la regla cubre 43,5890 % y solo valor 84,9320 %. Los modelos añaden aproximadamente 3 pp frente a solo valor. Se mantiene el orden CV. El resultado no representa ahorros realizados. Los CSV, figuras y contratos originales son evidencia; no se vuelven a ajustar al ejecutar el notebook 05 consolidado.
