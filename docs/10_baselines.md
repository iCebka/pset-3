# 10 — Líneas base

## Qué calculamos

Usamos el mismo target H12_U30, los cuatro folds anuales 2018–2021 y sus manifiestos congelados. No se evalúa test. La línea ingenua es `DummyClassifier(strategy="prior")`, semilla 42, con el pipeline CORE común; su puntuación constante es la prevalencia del entrenamiento y su decisión es la clase mayoritaria. G2 no puede cambiar una predicción que ignora X; repetir Dummy con G2 no aporta evidencia predictiva.

La regla del memo PSet 1 (sección 3.1) dice «marcar a todo jugador mayor de 30 años o con caída de participación superior a un tercio». Operacionalizamos la participación comparando `MINUTOS_180D` con `MINUTOS_180D_ANTERIORES` (ventanas consecutivas anteriores a t). Alerta si EDAD > 30 o 3*minutos_recientes < 2*minutos_anteriores, siempre que ambas cantidades sean conocidas y la anterior >0. Si no se cumple esta disponibilidad, solo actúa la edad. No se imputa participación. La regla usa exclusivamente tres campos históricos; no se introduce en X de candidatos ni se modifica para optimizarla. Para Brier y ranking aprende la frecuencia positiva de cada grupo de alerta/no alerta únicamente del train del fold. No se cambia la decisión binaria original aunque la probabilidad estimada sea inferior a 0,5. Dummy utiliza la decisión mayoritaria. Los candidatos tendrán umbral elegido posteriormente sin consultar test; para comparación técnica usamos ROC-AUC, y para comparación económica a igual carga usamos top-K.

Para cada fold medimos ROC-AUC, AP, recall, precision, F1, F2, Brier, cobertura monetaria, depreciación significativa no alertada, reducción respecto a la regla, tasa y número de alertas; tiempo fit (incluye preparación cuando procede) y tiempo predict_proba por lote (incluye preparación cuando procede), y ms medios/fila. Top-K del 10/20/30% (redondeo hacia arriba), y K igual al número de alertas de la regla dentro de la misma población. Se ordena por score descendente; empate por hash determinista de PLAYER_ID, VALUATION_DATE y semilla 42, independiente de y y de V. Para la regla en presupuesto propio se preservan sus alertas literales. No se usan valores futuros para decidir alertas; sí para evaluar. Reducción a igual presupuesto usa como referencia la pérdida no alertada de la regla; para top-10/20/30 se reporta CM, recall y precision, sin reducción contra una carga distinta. Si el denominador económico es cero la métrica es indefinida (NaN); precision sin alertas se reporta 0 por convención. Los tiempos son diagnósticos del entorno actual, no benchmark de producción; no incluyen I/O ni evaluación de métricas.

## Qué obtuvimos

| Métrica (media CV) | Dummy | Heurística |
|---|---:|---:|
| ROC-AUC | 0,5000 | 0,6360 |
| SD ROC-AUC (muestral, 4 folds) | 0,0000 | 0,0089 |
| AP | 0,2281 | 0,3197 |
| Recall | 0,0000 | 0,4377 |
| Precision | 0,0000 | 0,4377 |
| F1 | 0,0000 | 0,4363 |
| F2 | 0,0000 | 0,4368 |
| Brier | 0,1767 | 0,1636 |
| CM literal | 0,00% | 46,70% |
| Tasa de alertas | 0,00% | 22,77% |
| CM a igual K que regla | 22,25% | 46,70% |

La regla genera 7626, 8373, 10737 y 11602 alertas respectivamente. Solo 11579, 9889, 11866 y 12560 filas permiten evaluar el descenso de participación. La regla supera al Dummy; la media de ROC-AUC de train es 0,6330, la de validación 0,6360. El valor de AP del Dummy refleja la prevalencia media de los folds. En igualdad de carga, la regla identifica aproximadamente el doble de depreciación monetaria que el Dummy, aunque sus empates no distinguen riesgo dentro de cada grupo.

| Presupuesto | Dummy: CM | Regla: CM | Dummy: recall | Regla: recall |
|---|---:|---:|---:|---:|
| 10% | 10,01% | 20,48% | 10,17% | 19,14% |
| 20% | 19,41% | 40,81% | 20,07% | 38,25% |
| 30% | 29,91% | 51,84% | 30,08% | 49,17% |

Los CSV contienen todos los resultados por fold y rol, media y SD, más resultados del fit completo (solo entrenamiento). La depreciación monetaria agregada se mide sobre observaciones repetidas, no dinero que un club efectivamente pierde o ahorra. No es el KPI real PSet 1 de reducción de transacciones desfavorables.

## Qué implica y qué proponemos

Los candidatos deben superar ambas líneas base (criterio técnico principal ROC-AUC; criterio económico cobertura a igual número de alertas). Mantendremos la regla sin cambios y las mismas particiones. CORE y CORE_G2 se compararán en candidatos, no en Dummy. No se fija todavía el umbral de probabilidad final: se elegirá en desarrollo, no en holdout. Las tasas top-K son presupuestos hipotéticos sobre observaciones de cada fold, no capacidad real de una plantilla. Comparación con presupuesto de la regla controla carga pero no costo efectivo de intervención.

## Reproducción y tracking

El script `scripts/10_baselines.py` por defecto exige MLflow y registra dos runs reales en el experimento `transfermarkt-depreciacion`, con parámetros, semilla, origen, hashes del protocolo, fase, familia, feature_set, Git commit si existe, métricas, CSV y modelo con firma y ejemplo. Se exporta `docs/corridas.csv` desde `mlflow.search_runs`. El entorno de generación inicial no disponía de Docker ni MLflow; la instalación no pudo obtener paquetes. Por ello ejecutamos explícitamente `--sin-mlflow`: las métricas, artefactos joblib y notebook sí son reales, pero no hay run_id, servidor comprobado ni exportación real de MLflow. No se fabrican registros. En la máquina local se registraron posteriormente ambos baselines mediante `scripts/13_registrar_anteriores.py`. `outputs/csvs/10_tracking.json` documenta este estado. En esta etapa histórica no se evaluaron candidatos ni test. El notebook 03 consolidado incluye también las etapas 11–12.

## Cierre de etapa y estado definitivo

El estado actual está en `docs/corridas.csv`: dos baselines registrados, dentro de 142 corridas FINISHED. `10_tracking.json` se conserva como evidencia histórica sin reescribirlo. El presupuesto de la regla se adoptó en etapa 14 y se aplicó al holdout en 15.
