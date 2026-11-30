# Resultados finales y evolución de los modelos — Transfermarkt

PSet 3 · Cierre experimental · 29 de noviembre de 2026

## 1. Resumen ejecutivo

- **Champion:** Random Forest CORE #23, ajustado, sin ponderación de clases.
- **Challenger:** HistGradientBoosting (HGB) CORE default, sin ponderación de clases.
- Mayor ROC-AUC de todo el tuning: HGB CORE #5 (0.772349). No es el champion: su mejora no supera la variación de su default.
- Random Forest es el único algoritmo cuyo tuning supera el criterio de mejora definido en el PSet.
- El balanceo mejora recall a umbral 0.5, pero no mejora la cobertura económica con `p × V` a igual número de alertas en ninguna de las 15 comparaciones.
- Holdout: ROC-AUC de 0.777114 y 0.775905; cobertura monetaria de 87.9190 % y 87.9704 %, respectivamente, frente al 43.5890 % de la heurística.
- Model Registry: dos versiones, dos alias, 142 corridas. Snapshot de 1.7 GiB restaurado en un volumen Docker independiente y métricas reproducidas sin reentrenar (prueba local del 29 de noviembre).

## 2. Protocolo y métricas

El objetivo es detectar una disminución de al menos 30 % del valor de mercado a 12 meses, utilizando la última valoración observada en la ventana de ±90 días alrededor del aniversario. Se utilizan cuatro folds temporales (2018–2021), con entrenamiento expansivo y purga para garantizar madurez de las etiquetas. Semilla 42, cuatro hilos. CORE contiene 49 características; CORE_G2 añade cuatro. Desarrollo completo: 279306 observaciones; holdout: 63083 observaciones (13463 positivas). Se seleccionaron los finalistas exclusivamente con desarrollo.

ROC-AUC medio es la métrica primaria del tuning; SD es la desviación estándar muestral entre folds. AP es Average Precision; Brier mide error probabilístico (menor es mejor). La cobertura monetaria (CM) es la fracción de depreciación objetivo observada que corresponde a observaciones alertadas. Se compara a idéntico K, el número de alertas de la heurística de negocio en cada lote. El score `p × V` pondera la probabilidad por valor de mercado actual y no es una estimación exacta de pérdida esperada. Las coberturas CV son medias entre folds; test es un único conjunto.

## 3. Etapa 11 — modelos default

Mejor feature set por algoritmo, ordenado por ROC-AUC medio:

| Algoritmo | Features | ROC-AUC | SD | AP | Brier |
| --- | --- | --- | --- | --- | --- |
| HGB | CORE | 0.770348 | 0.008824 | 0.510237 | 0.146300 |
| CatBoost | CORE_G2 | 0.765899 | 0.007568 | 0.500565 | 0.148081 |
| Random Forest | CORE | 0.761218 | 0.008439 | 0.492659 | 0.147546 |
| Regresión logística | CORE | 0.757848 | 0.010938 | 0.487503 | 0.149459 |
| XGBoost | CORE | 0.756887 | 0.009352 | 0.486052 | 0.150710 |
| MLP | CORE_G2 | 0.678912 | 0.014315 | 0.381108 | 0.189177 |
| Árbol de decisión | CORE | 0.580835 | 0.007856 | 0.271515 | 0.298409 |

HGB, CatBoost y Random Forest avanzaron a tuning. Referencias CV: Dummy ROC-AUC 0.5; heurística 0.635975. El experimento LLM de la etapa 12 (10 observaciones, ROC-AUC 0.60) fue diagnóstico, no comparable directamente con la CV completa ni elegible como finalista.

## 4. Etapa 13A — primeras 30 configuraciones CORE por algoritmo

Se completaron 90 configuraciones CORE (360 ajustes). Los cinco mejores resultados de cada algoritmo, ordenados por ROC-AUC medio, fueron los siguientes. Son también las configuraciones utilizadas para las extensiones G2 y balanceo.

### HGB

| Posición | Config. | ROC-AUC | SD | AP | Brier |
| --- | --- | --- | --- | --- | --- |
| 1 | 5 | 0.772349 | 0.008335 | 0.512735 | 0.145941 |
| 2 | 2 | 0.771961 | 0.008384 | 0.510904 | 0.146236 |
| 3 | 6 | 0.771489 | 0.007971 | 0.510491 | 0.146435 |
| 4 | 25 | 0.771412 | 0.008089 | 0.510269 | 0.146488 |
| 5 | 9 | 0.771407 | 0.008248 | 0.510530 | 0.146189 |

Hiperparámetros ajustados del ganador CORE: `{"l2_regularization": 0.0, "learning_rate": 0.023927528765580644, "max_iter": 300, "max_leaf_nodes": 31, "min_samples_leaf": 40}`.

### CatBoost

| Posición | Config. | ROC-AUC | SD | AP | Brier |
| --- | --- | --- | --- | --- | --- |
| 1 | 1 | 0.771710 | 0.007879 | 0.510743 | 0.146306 |
| 2 | 10 | 0.771461 | 0.009629 | 0.511706 | 0.146195 |
| 3 | 24 | 0.771364 | 0.007787 | 0.510819 | 0.146483 |
| 4 | 27 | 0.771233 | 0.008978 | 0.510764 | 0.146299 |
| 5 | 20 | 0.771191 | 0.009422 | 0.510188 | 0.146334 |

Hiperparámetros ajustados del ganador CORE: `{"depth": 8, "iterations": 300, "l2_leaf_reg": 3.22650000404605, "learning_rate": 0.014350926726769951, "random_strength": 0.25630350641039173}`.

### Random Forest

| Posición | Config. | ROC-AUC | SD | AP | Brier |
| --- | --- | --- | --- | --- | --- |
| 1 | 30 | 0.771709 | 0.007360 | 0.512051 | 0.146480 |
| 2 | 27 | 0.771585 | 0.007398 | 0.511978 | 0.146510 |
| 3 | 21 | 0.771491 | 0.007898 | 0.512637 | 0.146010 |
| 4 | 23 | 0.771129 | 0.007381 | 0.511942 | 0.146350 |
| 5 | 10 | 0.770807 | 0.007530 | 0.511072 | 0.146430 |

Hiperparámetros ajustados del ganador CORE: `{"n_estimators": 300, "min_samples_split": 2, "min_samples_leaf": 20, "max_features": "sqrt", "max_depth": null}`.

## 5. Extensión CORE_G2 — 15 configuraciones

Se repitieron los cinco mejores CORE por algoritmo sin cambiar sus hiperparámetros (60 ajustes adicionales). Mejores resultados G2:

| Algoritmo | Config. | CORE original | CORE_G2 | Delta pareado | SD G2 |
| --- | --- | --- | --- | --- | --- |
| HGB | 5 | 0.772349 | 0.772190 | -0.000159 | 0.008402 |
| CatBoost | 1 | 0.771710 | 0.771779 | +0.000069 | 0.008008 |
| Random Forest | 30 | 0.771709 | 0.771869 | +0.000159 | 0.006951 |

El efecto de G2 fue marginal. HGB CORE #5 siguió siendo el máximo global de ROC-AUC. La campaña original terminó con 105 configuraciones y 420 ajustes verificados.

## 6. Etapa 13B — ponderación de clases

Se reentrenaron las 15 mejores configuraciones CORE (60 ajustes), con `class_weight="balanced"` en HGB y RF y `auto_class_weights="Balanced"` en CatBoost. Los pesos se calcularon a partir del entrenamiento de cada fold; no se aplicó sobremuestreo.

### Ganadores balanceados por ROC-AUC

| Algoritmo | Config. | Sin balanceo | Balanceado | Delta pareado | AP balanceado | Brier balanceado |
| --- | --- | --- | --- | --- | --- | --- |
| HGB | 5 | 0.772349 | 0.771746 | -0.000604 | 0.514785 | 0.183651 |
| CatBoost | 10 | 0.771461 | 0.771524 | +0.000063 | 0.513205 | 0.181531 |
| Random Forest | 30 | 0.771709 | 0.770891 | -0.000818 | 0.510282 | 0.179425 |

### Efecto medio pareado (15 configuraciones)

| Métrica | Original | Balanceado | Delta |
| --- | --- | --- | --- |
| ROC-AUC | 0.771487 | 0.770804 | -0.000682 |
| AP | 0.511255 | 0.511327 | +0.000071 |
| Recall | 0.204204 | 0.640329 | +0.436126 |
| Precision | 0.655369 | 0.437206 | -0.218163 |
| F1 | 0.309864 | 0.517697 | +0.207833 |
| F2 | 0.236381 | 0.584183 | +0.347802 |
| Tasa de alertas | 0.070957 | 0.334333 | +0.263376 |
| Brier | 0.146312 | 0.182287 | +0.035975 |

Recall y F2 aumentaron a umbral 0.5, pero también las alertas (de 7.10 % a 33.43 %). Solo CatBoost #10 mejoró ROC-AUC, marginalmente. HGB #5 balanceado obtuvo la mayor AP del tuning (0.514785). Ninguna configuración balanceada mejoró Brier ni cobertura económica bajo `p × V` con K fijo frente a su original. La campaña completa suma 120 configuraciones y 480 ajustes.

## 7. Ganadores económicos por tratamiento

La tabla muestra los máximos de cobertura monetaria por algoritmo y tratamiento, independientemente del ranking ROC-AUC. Se utiliza el presupuesto `igual_heuristica`.

| Tratamiento | Algoritmo | Mejor config. p | CM p | Mejor config. p × V | CM p × V |
| --- | --- | --- | --- | --- | --- |
| CORE | HGB | #23 | 46.20 % | #21 | 89.59 % |
| CORE | CatBoost | #1 | 45.24 % | #16 | 89.65 % |
| CORE | Random Forest | #2 | 48.39 % | #23 | 89.65 % |
| CORE_G2 | HGB | #25 | 43.99 % | #5 | 89.54 % |
| CORE_G2 | CatBoost | #1 | 45.57 % | #24 | 89.63 % |
| CORE_G2 | Random Forest | #10 | 45.80 % | #23 | 89.57 % |
| Balanceado | HGB | #25 | 44.42 % | #5 | 89.39 % |
| Balanceado | CatBoost | #1 | 44.21 % | #20 | 89.33 % |
| Balanceado | Random Forest | #23 | 43.74 % | #21 | 89.31 % |

El máximo económico bruto de tuning fue CatBoost CORE #16 (89.6473 %), pero no superó el criterio de admisibilidad. Random Forest CORE #23 (89.6454 %) fue el máximo entre los candidatos competitivos. Las referencias de CV fueron heurística 46.7022 % y solo valor 87.1411 %.

## 8. Etapa 14 — selección definitiva antes del holdout

Para cada algoritmo, se tomó el mejor default como referencia. Un ajuste es admisible si su delta ROC-AUC alcanza la SD de esa referencia. Se admiten todos los defaults. Entre los admisibles se conservan los que alcanzan el máximo admisible menos su SD (piso 0.764918). Se ordenan por CM de `p × V` a igual K y se eligen dos algoritmos distintos. Es un criterio práctico, no una prueba estadística de significancia ni no inferioridad.

### Mejor ajuste por ROC-AUC y comparación con default

| Algoritmo | Default | SD default | Mejor ajuste | ROC-AUC | Delta | Supera SD |
| --- | --- | --- | --- | --- | --- | --- |
| HGB | 0.770348 | 0.008824 | CORE #5 | 0.772349 | +0.002002 | No |
| CatBoost | 0.765899 | 0.007568 | CORE_G2 #1 | 0.771779 | +0.005880 | No |
| Random Forest | 0.761218 | 0.008439 | CORE_G2 #30 | 0.771869 | +0.010650 | Sí |

De 134 candidatos supervisados, 34 fueron admisibles y 24 competitivos. El mayor ROC-AUC admisible fue RF CORE_G2 #30 (0.771869). Random Forest cuenta con 15 configuraciones sin balanceo y cinco balanceadas admisibles. Se congelaron los siguientes finalistas:

| ID | ROC-AUC | SD | AP | Brier | CM | Fit s | Infer ms/fila |
| --- | --- | --- | --- | --- | --- | --- | --- |
| random_forest_CORE_023_sin_balanceo | 0.771129 | 0.007381 | 0.511942 | 0.146350 | 89.65 % | 9.75 | 0.005851 |
| hgb_CORE_default | 0.770348 | 0.008824 | 0.510237 | 0.146300 | 89.47 % | 6.63 | 0.005724 |

RF #23: `n_estimators=200`, `min_samples_split=2`, `min_samples_leaf=20`, `max_features=0.1`, `max_depth=12`, `random_state=42`, `n_jobs=4`. HGB: configuración default del proyecto (`random_state=42`, `early_stopping=False`). Ambos CORE y sin balanceo. Se auditaron 536 folds OOF. La importancia por permutación en 2021 situó edad y trayectoria del valor entre las variables relevantes de ambos modelos.

## 9. Etapa 15 — resultados definitivos sobre holdout

Se ajustaron los dos pipelines sobre las 279306 observaciones de desarrollo y se evaluaron en las 63083 de prueba. El orden de preferencia se mantuvo congelado.

### Métricas predictivas y operativas

| Métrica | RF #23 | HGB default |
| --- | --- | --- |
| ROC-AUC CV | 0.771129 | 0.770348 |
| ROC-AUC test | 0.777114 | 0.775905 |
| AP test | 0.520457 | 0.514925 |
| Brier test | 0.138012 | 0.137884 |
| ROC-AUC train | 0.812349 | 0.806397 |
| Brecha train-test | 0.035235 | 0.030491 |
| Entrenamiento (s) | 30.258620 | 15.191827 |
| Inferencia test (s) | 0.363703 | 0.353362 |
| Inferencia (ms/fila) | 0.005765 | 0.005602 |
| Recall con p × V | 0.371760 | 0.377925 |
| Precision con p × V | 0.367259 | 0.373349 |
| F1 con p × V | 0.369495 | 0.375623 |
| F2 con p × V | 0.370851 | 0.377001 |

### Resultado económico a igual presupuesto

K = 13628 alertas (21.6033 %). Depreciación objetivo observada: 24090.8 millones EUR.

| Modelo/referencia | Ranking | CM | No alertada (M EUR) | Reducción vs regla | Recall |
| --- | --- | --- | --- | --- | --- |
| random_forest_CORE_023_sin_balanceo | probabilidad | 64.22 % | 8,620.330 | 36.57 % | 51.98 % |
| random_forest_CORE_023_sin_balanceo | exposicion | 87.92 % | 2,910.405 | 78.58 % | 37.18 % |
| hgb_CORE_default | probabilidad | 66.68 % | 8,027.365 | 40.93 % | 50.97 % |
| hgb_CORE_default | exposicion | 87.97 % | 2,898.030 | 78.68 % | 37.79 % |
| dummy_prior | probabilidad | 21.64 % | 18,876.755 | -38.90 % | 21.73 % |
| heuristica | probabilidad | 43.59 % | 13,589.865 | 0.00 % | 45.87 % |
| solo_valor | solo_valor | 84.93 % | 3,630.005 | 73.29 % | 29.73 % |

La priorización por valor por sí sola cubre 84.9320 %. RF añade 2.9870 pp (719.6 M EUR de depreciación identificada adicional); HGB añade 3.0384 pp (731.975 M EUR). El incremento no puede atribuirse exclusivamente al algoritmo: la política de priorización explica gran parte del resultado. Los importes agregan observaciones históricas, potencialmente repetidas por jugador; no son ahorros realizados ni pérdidas de transacciones. No prueban directamente el KPI original de reducir transferencias desfavorables.

HGB supera marginalmente a RF en cobertura de test, pero RF conserva el rol de champion conforme a la selección previa; no se reoptimiza con el holdout.

## 10. Etapa 16 — Registry y restauración

Modelo registrado: `transfermarkt-depreciacion-modelo`.

| Alias | Versión | ID | Run ID final | Run ID origen |
| --- | --- | --- | --- | --- |
| champion | 1 | random_forest_CORE_023_sin_balanceo | f988a574d9204765bbd1e7432ac5810f | 491cc1550b0c475a8e19cfe4cf60413e |
| challenger | 2 | hgb_CORE_default | 0f21c335969841cf806fe58bd502b658 | e86dad78646043698198f38ea560ae0b |

| URI | ROC-AUC | CM | Delta máximo probabilidades | Estado |
| --- | --- | --- | --- | --- |
| models:/transfermarkt-depreciacion-modelo/1 | 0.777114 | 87.92 % | 3.33067e-16 | OK |
| models:/transfermarkt-depreciacion-modelo/2 | 0.775905 | 87.97 % | 0 | OK |
| models:/transfermarkt-depreciacion-modelo@champion | 0.777114 | 87.92 % | 3.33067e-16 | OK |
| models:/transfermarkt-depreciacion-modelo@challenger | 0.775905 | 87.97 % | 0 | OK |

El snapshot `mlflow/snapshot.tar.gz` (1.7 GiB según `ls -lh`) pasó su verificación SHA-256. Se restauró mediante `scripts/import_mlflow.sh` en `pset3-restore-check_mlflow_data`, separado del volumen original. Las 142 corridas y los dos alias se verificaron con `python scripts/16_model_registry.py --hilos 4 --solo-verificar`, sin nuevos entrenamientos. Después se reactivó el servidor original y se repitió la verificación. La prueba se realizó en la misma máquina con el cliente y datos existentes; falta la validación integral desde un clon limpio.

## 11. Trazabilidad

Los números de este documento se obtienen de los CSV finales exportados, no de las ejecuciones sintéticas de prueba. Archivos de referencia relativos a la raíz de entrega:

- `outputs/csvs/11_candidatos_resumen.csv`.
- `outputs/csvs/13_tuning_resumen.csv`, `13_mejora_vs_default.csv`, `13_comparacion_g2.csv`, `13_politica_economica_resumen.csv`; `outputs/artifacts/tuning/plan_core.json`.
- `outputs/csvs/13_balanceo_resumen.csv`, `13_balanceo_comparacion.csv`, `13_balanceo_politica_resumen.csv`.
- `outputs/csvs/14_ranking.csv`, `14_referencias.csv`, `14_importancia.csv`; `outputs/artifacts/seleccion/finalistas.json`.
- `outputs/csvs/15_resumen.csv`, `15_politicas.csv`, `15_referencias.csv`.
- `outputs/csvs/16_registry.csv`, `16_reproduccion.csv`, `docs/corridas.csv`; registro de terminal de la restauración.

Este documento complementa los Markdown metodológicos y los informes de cierre anteriores; no los sustituye. Los resultados corresponden a las campañas completadas y no requieren nuevos entrenamientos.

## Cierre de etapa y estado definitivo

Este informe es la referencia central de resultados. Los notebooks 01–05 consolidados se ejecutaron sobre la evidencia archivada sin reentrenamiento; 06 se ejecutó en modo offline durante la consolidación documental y mantiene la verificación en vivo por defecto. La restauración real y sus cuatro verificaciones OK corresponden a la ejecución local histórica documentada arriba.
