# 14 — Selección de finalistas (desarrollo)

## Objetivo y entradas

Comparar los 14 defaults, 105 configuraciones de tuning sin ponderación y 15 balanceadas. Los dos baselines y el LLM se conservan como referencias; no son candidatos a finalistas supervisados. Se consultan las corridas reales de MLflow y se exige que estén completas, con un modelo registrado del fold 2021, y sin evaluación de holdout. Se usan los checkpoints OOF y los manifiestos temporales congelados. No se vuelve a entrenar ningún estimador ni se solicita el conjunto de prueba (`cargar_experimento()` sin `incluir_test`). La lectura común del dataset verifica los hashes del archivo y manifiestos antes de devolver exclusivamente desarrollo.

## Regla de selección v1

1. Para cada algoritmo, referencia = default (CORE o CORE_G2) con mayor ROC-AUC medio. Un ajuste, incluido balanceo, es admisible si su mejora sobre esa referencia es >= la SD muestral de la referencia. Todos los defaults son admisibles. La SD es una regla práctica exigida por el PSet, no un intervalo de confianza ni prueba de significación.
2. Entre admisibles, encontrar el máximo ROC-AUC medio (desempates: menor SD, ID). Conservar los admisibles con AUC >= máximo menos su SD. La banda no constituye una prueba formal de no inferioridad.
3. Ordenar los competitivos por cobertura monetaria media con ranking p*V e igual K que la regla. Desempates: AUC mayor, Brier menor, SD de AUC menor, tiempo de inferencia menor, tiempo de ajuste menor, ID ascendente. Reportar también brecha train-val, AP, recall, precisión, estabilidad y costo. No definir un agregado ponderado arbitrario.
4. Primer finalista = primero de esa lista; segundo = primero de un algoritmo distinto. Esta restricción busca comparar alternativas arquitectónicas y se declara explícitamente. No es necesariamente la segunda configuración de la clasificación global. Los dos roles son preferido CV y alternativa CV, no alias definitivos del Registry.

Vista preliminar reproducida con CSV del usuario: 134 candidatos; 34 admisibles, 24 competitivos. Mejor AUC admisible: random_forest CORE_G2 #30 (0.771869, SD 0.006951), piso 0.7649175. Preferido RF CORE #23 sin balanceo (AUC 0.771129; CM 0.896454); alternativa HGB CORE default (AUC 0.770348; CM 0.894669). HGB tuned no supera la variabilidad de su mejor default. La selección se vuelve a comprobar con los 536 OOF originales antes de congelarla.

## Política operativa y costo

Para cada lote de evaluación, calcular K como el número de alertas de la regla existente (edad >30 o caída de minutos superior a un tercio); esta regla emplea únicamente información disponible en la fecha base. Ordenar por p*V actual y alertar exactamente K, con hash canónico de ID y fecha y desempate posicional. El umbral económico dinámico es el K-ésimo score descendente, no una probabilidad fija de 0.5; si hay empates en el umbral se aplica el orden determinista. K=0 no alerta. La política requiere el valor actual y las columnas originales de la heurística además del pipeline de probabilidad. El costo de revisión se representa mediante la restricción de capacidad, y el costo del falso negativo mediante depreciación monetaria objetivo no alertada. No hay costos unitarios FP/FN en euros observados ni se inventan. No se afirma que p*V sea pérdida esperada exacta. En holdout se aplicará la misma regla sin ajustar umbral ni presupuesto a sus etiquetas. El tamaño y periodicidad de lotes productivos quedan fuera de alcance; la evaluación usa un lote por fold temporal y luego un lote holdout. 

Comparar p y p*V en top 10/20/30% e igual K. Añadir control solo V (sin modelo), dummy prior y regla literal. El control solo V obtenido en desarrollo tiene CM media 87.1411%; por tanto RF y HGB añaden ~2.50 y ~2.33 pp frente a ese control. La mejora frente a la regla no equivale a ahorro realizado, ni a un KPI de transferencias reales. Registrar recall, precisión, pérdida omitida, reducción relativa frente a la regla y umbral para cada política/presupuesto. Los scores de los balanceados no se recalibran ni se presentan como probabilidades calibradas.

## Explicabilidad

Cargar el modelo histórico MLflow de 2021 de cada finalista (no el modelo definitivo). Reproducir los scores OOF de una muestra uniforme de hasta 4,000 observaciones del fold 2021, semilla 42. Calcular importancia por permutación de las columnas de entrada originales (3 repeticiones, AUC). Sin nuevos fits. No confundir asociación predictiva con causalidad. Features correlacionadas pueden repartirse importancia. También se exportan bins de calibración por fold y comparación pareada de AUC. El análisis final sobre holdout seguirá pendiente para etapa 15.

## Ejecución

Desde deliver, entorno original y MLflow activo:

```bash
python scripts/14_seleccion_modelo.py --hilos 4
```

No requiere cambiar dependencias. No modifica las etapas 10–13 ni sus corridas. Verifica contratos y hashes, recupera métricas del servidor, reconstruye métricas OOF (536 folds), audita consistencia económica con etapa 13, recupera los dos modelos para importancia y genera los CSV/figuras. No congela los finalistas hasta que la reproducción termine. Si un archivo congelado existente difiere, rechaza reemplazarlo. No usar la etapa 14 para cambiar selección después de evaluar holdout.

Opcional: `python scripts/14_actualizar_notebook_tuning.py` agrega las celdas de balanceo al notebook existente 04 (sin alterar celdas anteriores). Ejecutar notebooks localmente; `05_seleccion.ipynb` consume resultados de etapa 14, no entrena.

## Salidas

- `outputs/csvs/14_ranking.csv`, `14_folds.csv`, `14_politicas.csv`, `14_auditoria_oof.csv`, `14_referencias.csv`, `14_calibracion.csv`, `14_finalistas_cv.csv`, `14_importancia.csv`, `14_reproduccion_modelos.csv`.
- `outputs/figs/14_ranking.png`, `14_finalistas_cv.png`, `14_politicas.png`, `14_importancia_1.png`, `14_importancia_2.png`.
- `outputs/artifacts/seleccion/finalistas.json`: IDs originales, hiperparámetros explícitos, contrato temporal, hashes, regla de umbral y roles CV. Defaults llevan `parametros={}` para reconstruir con `crear_modelo`, no una copia de un fit previo.
- `docs/corridas.csv` actualizado vía `mlflow.search_runs`.

## Límites de validación previa a entrega

Se verificó selección real sobre CSV exportados, control solo V con datos/manifiestos de desarrollo y pruebas unitarias sintéticas. Los NPZ OOF originales y el servidor MLflow del usuario no están disponibles en el entorno de generación; la auditoría completa y carga de modelos serán realizadas en la ejecución local. El notebook no se ejecuta aquí porque depende de las salidas locales. No se entrenó ni evaluó ningún modelo sobre el holdout.

## Cierre de etapa y estado definitivo

Ejecución local validada: 134 candidatos, 536 folds OOF OK, 34 admisibles, 24 competitivos. Piso AUC 0,764918. Se congelaron RF CORE #23 (AUC 0,771129; CM 89,6454 %) y HGB CORE default (0,770348; 89,4669 %). El control solo valor logró 87,1411 % frente a 46,7022 % de la regla. Recuperación de modelos históricos sobre 4.000 observaciones de 2021: diferencia máxima de score 3,33e-16 y 0. La importancia por permutación destacó edad y trayectoria de valor. No se accedió al holdout en 14; el resultado de 15 no cambia la selección. `finalistas.json` permanece intacto.
