# Etapa 13 — Ajuste de hiperparámetros

## Decisión aprobada

Random search reproducible (semilla 42, desplazamiento por algoritmo), 30 configuraciones distintas CORE para HGB, CatBoost y Random Forest; repetir las 5 mejores por AUC medio de cada modelo con CORE_G2, sin cambiar sus hiperparámetros. Total: 105 configuraciones y 420 ajustes. No se incluye la configuración default dentro de las 30; se reutiliza la evidencia de etapa 11. `ParameterSampler` permite controlar explícitamente los folds, guardar OOF y registrar cada ensayo, a diferencia de una búsqueda que solo devuelve el score principal. Grid se reserva para una campaña posterior si procede; no forma parte de esta ejecución.

Se conservan `src/pipeline.py`, `src/modelos.py`, las particiones y selección de features aprobadas. No hay ponderación de clases ni early stopping aleatorio. No se consulta el holdout. HGB: learning_rate loguniforme [0.01,0.2], max_iter {100,200,300,500}, max_leaf_nodes {7,15,31,63}, min_samples_leaf {20,40,80,160}, L2 mezcla 20% cero y 80% loguniforme [0.01,20]. CatBoost: iterations {300,500,750,1000}, depth {4,5,6,7,8}, learning_rate loguniforme [0.01,0.15], l2_leaf_reg loguniforme [0.1,30], random_strength loguniforme [0.1,5]. RF: n_estimators {100,200,300}, max_depth {8,12,16,24,32,None}, min_samples_split {2,5,10,20}, min_samples_leaf {1,2,5,10,20,50}, max_features {sqrt,0.1,0.2,0.4,0.6}. La escala logarítmica permite explorar magnitudes multiplicativas. La profundidad, tamaño de hoja y L2 limitan la complejidad; el número de árboles/iteraciones y la tasa de aprendizaje controlan la capacidad del ensemble.

Se maximiza la media de ROC-AUC sobre los cuatro folds originales (2018–2021, ventana expansiva, purga de etiquetas). Se informan métricas de entrenamiento y validación, desviación muestral, brecha, métricas económicas y tiempos. El umbral 0.5 sigue siendo diagnóstico. La regla de la asignación se aplica comparando delta AUC con la desviación estándar del default de la misma configuración de features y con el mejor default de cada algoritmo; no equivale a significancia estadística. Los resultados de tuning se consideran selección interna, no evaluación independiente.

## Desempate y negocio

Se normaliza la fecha a microsegundos enteros antes del hash de identidad y semilla, conservando la convención reproducida en etapa 12. La función nueva vive en `src/metricas_tuning.py` para no invalidar los hashes de código de las etapas 10–12. Se recalculan referencias económicas OOF bajo esa convención y se registran diferencias en `13_auditoria_desempate.csv`. No se sobrescriben CSV históricos. Se evalúa por separado el ranking por p y por p*valor actual a idéntico K, incluyendo defaults de los tres modelos. La segunda puntuación es exposición ponderada, no probabilidad ni pérdida esperada; no se usa para AUC/Brier. No se cambia el objetivo de búsqueda. La política definitiva se elegirá en etapa 14 con datos de validación; no es una afirmación de ahorro real.

## MLflow

Se reutiliza `docker-compose.yml` y `Dockerfile` de etapa 10 con SQLite y artifact store persistentes. `src/tracking_tuning.py` usa API real. `13_registrar_anteriores.py` registra las dos baselines (pipelines existentes de train completo), 14 candidatos (métricas OOF históricas, reajuste del fold 2021 con comparación explícita contra scores históricos), y LLM externo (artefactos de prompt/respuesta; no hay pipeline sklearn entrenado). Si el reajuste de candidato no reproduce exactamente, se guarda la diferencia, los scores históricos y nuevos, y se etiqueta la discrepancia; no se presenta como el artefacto original. Para los ensayos de tuning se registra el pipeline exacto del fold 2021, con firma de predict_proba, ejemplo de entrada y código; no se reentrena todo train para cada ensayo. Los finalistas se ajustarán sobre train completo en etapa 15. Las métricas CV y los scores OOF pertenecen a los cuatro modelos por fold, no al único pipeline serializado.

Cada algoritmo tiene padre y 35 hijas; se registra la configuración, semilla, hashes, tabla origen, corte, fase/familia/feature_set, commit Git disponible, resultados por fold, medias, desviaciones, tiempos, OOF y artefacto. Se utiliza identidad experimental y reanudación por run ID real; si falla una corrida se conserva checkpoint, y se retoma sin repetir folds válidos. No ejecutar dos procesos simultáneos sobre el mismo directorio de tuning. El contrato congela versiones, código, datos, hilos y plan. Si cambia, archivar `outputs/artifacts/tuning` antes de iniciar una campaña distinta; no editar el contrato para saltar la comprobación. `docs/corridas.csv` se exporta desde el servidor. El registro final champion/challenger se hará en la etapa correspondiente.

## Ejecución

Extraer el ZIP encima de la raíz existente, conservando data, outputs y etapas anteriores. Usar el entorno de etapa 11 (incluido mismo número de hilos); comprobar espacio libre porque los pipelines de RF pueden ocupar varios GB. No usar `docker compose down -v`: borra tracking y artefactos.

```bash
pip install -r requirements.txt
docker compose up -d --build mlflow
export MLFLOW_TRACKING_URI=http://localhost:5000
python scripts/13_preflight.py
python scripts/13_registrar_anteriores.py --hilos 4
python scripts/13_tuning.py --hilos 4
python scripts/13_informe.py
python scripts/13_verificar_resultados.py
```

Si se prefiere probar HGB primero: `python scripts/13_tuning.py --modelos hgb --hilos 4`; luego el comando completo reanuda. `--sin-mlflow` permite ejecutar offline, pero no cumple tracking hasta volver a ejecutar sin esa bandera contra el servidor; los folds guardados se reutilizan. `13_informe.py --parcial` permite inspeccionar resultados intermedios (sin modificar selección). El verificador completo exige 105 configuraciones, 420 folds, selección G2 según AUC, índices y métricas OOF correctos, 105 hijas únicas y tres padres FINISHED con URI del modelo. `--sin-mlflow` en verificador omite únicamente las comprobaciones de servidor. El preflight exige las 56 corridas de la etapa 11, por lo que el ZIP no incluye ni reemplaza checkpoints históricos.

## Entrega y límites de prueba

Conservar `outputs/artifacts/tuning/`, no solo CSVs, para registro y reproducibilidad. Enviar `outputs/csvs/13_*.csv`, `docs/corridas.csv` y, si hay fallos, el traceback. Se comprobó localmente una configuración real HGB (21, CORE, cuatro folds), reconciliación de scores, recuperación de checkpoint y serialización del fold 2021; pruebas unitarias de los espacios y desempate. No se ejecutó la campaña completa ni se probó el servidor MLflow aquí (Docker y MLflow ausentes). La prueba local de HGB no se incorpora a la campaña oficial. No se ha cambiado el holdout ni escrito resultados ficticios.

## Cierre de etapa y estado definitivo

La ejecución oficial concluyó con 105 hijas, tres padres y 420 folds auditados. Un OOM durante la serialización de RF #14 se recuperó mediante checkpoints, sin cambiar el contrato. HGB CORE #5 0,772349; CatBoost G2 #1 0,771779; RF G2 #30 0,771869. Solo RF supera la SD del mejor default. Se añadió 13B (15 configuraciones, 60 ajustes), alcanzando 120/480. No se hizo Grid Search. Véanse [13_cierre_balanceo.md](13_cierre_balanceo.md) y [17_resultados_finales.md](17_resultados_finales.md).
