# 12. Cierre del experimento LLM mediante prompting

## 1. Objetivo y diseño

El experimento evalúa GPT-6.2 como clasificador few-shot del evento `TARGET_CAIDA30_12M`: caída de al menos el 30% respecto al valor actual, utilizando la última valoración observada en la ventana de ±90 días alrededor del aniversario de 12 meses. Se mantiene separado de la comparación principal y del tuning. El holdout no interviene en la evaluación.

Se seleccionaron 30 ejemplos etiquetados (15 por clase) del entrenamiento purgado del fold 2021 y diez consultas (cinco por clase) de su validación. El fold completo contiene 164.697 observaciones de entrenamiento (prevalencia 20,6470%) y 51.395 de validación (23,33495%). La muestra diagnóstica tiene prevalencia artificial del 50%. La semilla de muestreo es 7; los 40 casos corresponden a jugadores distintos. La última fecha de maduración de los ejemplos seleccionados es 2020-04-04, anterior al inicio de validación (2021-01-01).

El prompt presenta 17 características legibles de CORE, con retornos y drawdown en porcentajes y valor en euros. Informa la prevalencia real del entrenamiento y el balance deliberado de los ejemplos; no revela las etiquetas, los valores futuros ni la proporción de clases de las consultas. Solicita diez probabilidades y prohíbe usar fuentes externas o identificar jugadores. Las 10 respuestas numéricas recibidas son válidas y se conservan sin cambios. El modelo y el tiempo manual registrado (40 s) proceden de `evaluacion.json`; no constituyen una verificación independiente del proveedor o de sus condiciones de ejecución.

La comparación utiliza los scores exportados para las mismas observaciones de las 14 configuraciones convencionales (siete algoritmos × CORE/CORE_G2), además del Dummy y la heurística. La regla de negocio mantiene sus alertas originales; sus scores para AUC, AP y Brier son probabilidades empíricas por grupo aprendidas en el entrenamiento. El resto usa el umbral diagnóstico 0,5, sin optimizarlo sobre la muestra.

## 2. Auditoría de reproducibilidad

Se verificaron los SHA-256 del dataset, manifiestos, código, prompt y respuesta mediante el contrato original y los archivos locales. Se regeneró la selección determinista y el prompt byte por byte. Se comprobó la pertenencia de los índices al fold, el balance de clases, la maduración de etiquetas, la separación por jugador y la correspondencia exacta de claves, etiquetas y valores con el dataset.

- `12_llm_metricas.csv`: 17 filas reconciliadas con los scores y alertas; diferencia absoluta máxima en Brier de 3,415e-8, compatible con la precisión de los scores de origen y la conversión de tipos numéricos.
- `12_llm_topk.csv`: 68 filas reconciliadas usando fechas con resolución de microsegundos para el hash de desempate.
- `12_llm_predicciones.csv`: 170 filas reconciliadas, incluidas las 10 respuestas del LLM.
- El prompt y las respuestas coinciden con los SHA-256 registrados. Los checkpoints OOF completos de la ejecución definitiva del usuario no se adjuntaron; se verifican los scores exportados, no se afirma haber reconstruido independientemente cada modelo o cada vector OOF completo.

**Hallazgo de auditoría:** `hash_pandas_object` sobre una columna datetime depende de su resolución interna. El entorno local (pandas 2.2.3, nanosegundos por defecto) produce un orden de desempate distinto del que reproduce los CSV entregados. Al normalizar a microsegundos se reproducen todas las métricas @K (la resolución en segundos también coincide en esta muestra, por lo que no se infiere la resolución exacta del entorno del usuario). La discrepancia original aparece en algunos presupuestos del Dummy, los árboles individuales y la heurística; no cambia las predicciones del LLM ni la comparación a igual K de los candidatos principales. Para futuras corridas se recomienda fijar explícitamente una representación canónica de la fecha o un hash estable de una clave serializada, registrar el algoritmo y revisar la comparabilidad de los @K de las etapas 10 y 11 antes del tuning. No se han modificado los scripts ni los CSV originales.

## 3. Resultados técnicos

Todos los valores corresponden exclusivamente a las diez consultas de 2021, no a promedios de CV ni al holdout. Resultados reportados en `12_llm_metricas.csv`, ordenados por ROC-AUC.

| Modelo | Features | ROC-AUC | AP | Recall | Precision | F1 | F2 | Brier | Alertas |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HGB | CORE | 0.8400 | 0.8529 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.2691 | 0 |
| HGB | CORE_G2 | 0.8400 | 0.8529 | 0.2000 | 1.0000 | 0.3333 | 0.2381 | 0.2659 | 1 |
| CatBoost | CORE | 0.8400 | 0.8529 | 0.2000 | 1.0000 | 0.3333 | 0.2381 | 0.2579 | 1 |
| Logística | CORE | 0.8000 | 0.7100 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.2737 | 0 |
| Logística | CORE_G2 | 0.8000 | 0.7100 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.2760 | 0 |
| XGBoost | CORE_G2 | 0.8000 | 0.7862 | 0.2000 | 1.0000 | 0.3333 | 0.2381 | 0.2592 | 1 |
| CatBoost | CORE_G2 | 0.8000 | 0.7862 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.2767 | 0 |
| XGBoost | CORE | 0.7600 | 0.7595 | 0.2000 | 1.0000 | 0.3333 | 0.2381 | 0.2764 | 1 |
| MLP | CORE | 0.7600 | 0.8444 | 0.2000 | 1.0000 | 0.3333 | 0.2381 | 0.2997 | 1 |
| MLP | CORE_G2 | 0.7600 | 0.7595 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.2681 | 0 |
| Árbol | CORE | 0.7000 | 0.6333 | 0.8000 | 0.6667 | 0.7273 | 0.7692 | 0.3000 | 6 |
| Heurística | regla | 0.7000 | 0.7000 | 0.4000 | 1.0000 | 0.5714 | 0.4545 | 0.2978 | 2 |
| Random Forest | CORE_G2 | 0.6800 | 0.7593 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.2838 | 0 |
| Random Forest | CORE | 0.6400 | 0.6926 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.2994 | 0 |
| GPT-6.2 | LEGIBLES | 0.6000 | 0.5783 | 0.2000 | 0.3333 | 0.2500 | 0.2174 | 0.3318 | 3 |
| Dummy | CORE | 0.5000 | 0.5000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.3362 | 0 |
| Árbol | CORE_G2 | 0.4000 | 0.4667 | 0.2000 | 0.3333 | 0.2500 | 0.2174 | 0.6000 | 3 |

El LLM obtiene AUC 0,60 (15 de 25 pares positivo-negativo ordenados correctamente), AP 0,5783 y Brier 0,3318. Supera al Dummy en AUC y AP, pero no a la heurística (AUC 0,70) ni a la mejor configuración de los siete algoritmos. HGB en ambas variantes y CatBoost CORE alcanzan AUC 0,84 y AP 0,8529. El LLM tiene 1 VP, 2 FP, 4 FN y 3 VN con umbral 0,5. Su probabilidad media es 0,3208; el Brier sobre una muestra artificialmente balanceada no permite concluir que esté calibrado o descalibrado para la población real.

## 4. Predicciones individuales

| Caso | Valor actual (€) | Valor futuro (€) | Variación | Target | Score | Alerta | Resultado |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C01 | 500,000 | 750,000 | 50.00% | 0 | 0.095 | 0 | VN |
| C02 | 400,000 | 200,000 | -50.00% | 1 | 0.435 | 0 | FN |
| C03 | 1,500,000 | 2,000,000 | 33.33% | 0 | 0.092 | 0 | VN |
| C04 | 5,000,000 | 3,000,000 | -40.00% | 1 | 0.223 | 0 | FN |
| C05 | 4,000,000 | 2,500,000 | -37.50% | 1 | 0.605 | 1 | VP |
| C06 | 25,000,000 | 18,000,000 | -28.00% | 0 | 0.705 | 1 | FP |
| C07 | 600,000 | 350,000 | -41.67% | 1 | 0.184 | 0 | FN |
| C08 | 50,000 | 75,000 | 50.00% | 0 | 0.163 | 0 | VN |
| C09 | 2,000,000 | 2,000,000 | 0.00% | 0 | 0.556 | 1 | FP |
| C10 | 450,000 | 250,000 | -44.44% | 1 | 0.150 | 0 | FN |

C05 es el único positivo alertado. Se omiten C02, C04, C07 y C10. C06 obtiene el mayor score (0,705), pero su caída del 28% queda fuera de la clase positiva aunque el importe de la caída sea 7 M€. C09 recibe 0,556 pese a mantener el valor. El experimento permite identificar esos errores, pero no atribuir causalmente el comportamiento a características específicas, pues la respuesta solicitada no contiene explicaciones.

## 5. Métricas económicas

El denominador económico suma solo las depreciaciones del evento positivo: 4.150.000 €. Los importes no corresponden a pérdidas realizadas en operaciones. Se distinguen los resultados al umbral diagnóstico de los resultados a igual presupuesto que la heurística (dos alertas).

| Modelo | Features | CM umbral/regla | No alertada (€) | Reducción vs regla | CM igual K | No alertada igual K (€) | Reducción igual K |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Dummy | CORE | 0.00% | 4,150,000 | -112.82% | 53.01% | 1,950,000 | 0.00% |
| Heurística | regla | 53.01% | 1,950,000 | 0.00% | 53.01% | 1,950,000 | 0.00% |
| Logística | CORE | 0.00% | 4,150,000 | -112.82% | 48.19% | 2,150,000 | -10.26% |
| Logística | CORE_G2 | 0.00% | 4,150,000 | -112.82% | 48.19% | 2,150,000 | -10.26% |
| Árbol | CORE | 95.18% | 200,000 | 89.74% | 53.01% | 1,950,000 | 0.00% |
| Árbol | CORE_G2 | 48.19% | 2,150,000 | -10.26% | 48.19% | 2,150,000 | -10.26% |
| Random Forest | CORE | 0.00% | 4,150,000 | -112.82% | 48.19% | 2,150,000 | -10.26% |
| Random Forest | CORE_G2 | 0.00% | 4,150,000 | -112.82% | 84.34% | 650,000 | 66.67% |
| HGB | CORE | 0.00% | 4,150,000 | -112.82% | 84.34% | 650,000 | 66.67% |
| HGB | CORE_G2 | 36.14% | 2,650,000 | -35.90% | 84.34% | 650,000 | 66.67% |
| XGBoost | CORE | 48.19% | 2,150,000 | -10.26% | 48.19% | 2,150,000 | -10.26% |
| XGBoost | CORE_G2 | 36.14% | 2,650,000 | -35.90% | 36.14% | 2,650,000 | -35.90% |
| CatBoost | CORE | 48.19% | 2,150,000 | -10.26% | 84.34% | 650,000 | 66.67% |
| CatBoost | CORE_G2 | 0.00% | 4,150,000 | -112.82% | 36.14% | 2,650,000 | -35.90% |
| MLP | CORE | 48.19% | 2,150,000 | -10.26% | 54.22% | 1,900,000 | 2.56% |
| MLP | CORE_G2 | 0.00% | 4,150,000 | -112.82% | 48.19% | 2,150,000 | -10.26% |
| GPT-6.2 | LEGIBLES | 36.14% | 2,650,000 | -35.90% | 36.14% | 2,650,000 | -35.90% |

A igualdad de dos alertas, el LLM identifica 1.500.000 € (36,14%) de depreciación positiva y omite 2.650.000 €, frente a 2.200.000 € cubiertos (53,01%) y 1.950.000 € omitidos por la heurística. La reducción relativa es -35,90%: el LLM deja sin alertar 700.000 € adicionales. HGB CORE, HGB CORE_G2, CatBoost CORE y Random Forest CORE_G2 alcanzan 84,34% de cobertura y omiten 650.000 € (reducción del 66,67%), al seleccionar C04 y C05. Esta mejora es específica de la submuestra y no acredita el desempeño poblacional ni el KPI original de transferencias.

## 6. Priorización @K

Cada celda de la tabla presenta Precision / Recall / Cobertura monetaria. Los presupuestos 10%, 20% y 30% equivalen a 1, 2 y 3 observaciones. La heurística natural emite dos alertas; para los presupuestos fijos se usa el ranking de scores y el desempate fijado en la corrida.

| Modelo | Features | @10% | @20% | @30% | Igual heurística |
| --- | --- | --- | --- | --- | --- |
| Dummy | CORE | 100.00% / 20.00% / 48.19% | 100.00% / 40.00% / 53.01% | 66.67% / 40.00% / 53.01% | 100.00% / 40.00% / 53.01% |
| Heurística | regla | 100.00% / 20.00% / 48.19% | 100.00% / 40.00% / 53.01% | 66.67% / 40.00% / 53.01% | 100.00% / 40.00% / 53.01% |
| Logística | CORE | 0.00% / 0.00% / 0.00% | 50.00% / 20.00% / 48.19% | 66.67% / 40.00% / 84.34% | 50.00% / 20.00% / 48.19% |
| Logística | CORE_G2 | 0.00% / 0.00% / 0.00% | 50.00% / 20.00% / 48.19% | 66.67% / 40.00% / 84.34% | 50.00% / 20.00% / 48.19% |
| Árbol | CORE | 100.00% / 20.00% / 48.19% | 100.00% / 40.00% / 53.01% | 66.67% / 40.00% / 53.01% | 100.00% / 40.00% / 53.01% |
| Árbol | CORE_G2 | 100.00% / 20.00% / 48.19% | 50.00% / 20.00% / 48.19% | 33.33% / 20.00% / 48.19% | 50.00% / 20.00% / 48.19% |
| Random Forest | CORE | 100.00% / 20.00% / 48.19% | 50.00% / 20.00% / 48.19% | 66.67% / 40.00% / 84.34% | 50.00% / 20.00% / 48.19% |
| Random Forest | CORE_G2 | 100.00% / 20.00% / 36.14% | 100.00% / 40.00% / 84.34% | 66.67% / 40.00% / 84.34% | 100.00% / 40.00% / 84.34% |
| HGB | CORE | 100.00% / 20.00% / 36.14% | 100.00% / 40.00% / 84.34% | 66.67% / 40.00% / 84.34% | 100.00% / 40.00% / 84.34% |
| HGB | CORE_G2 | 100.00% / 20.00% / 36.14% | 100.00% / 40.00% / 84.34% | 66.67% / 40.00% / 84.34% | 100.00% / 40.00% / 84.34% |
| XGBoost | CORE | 100.00% / 20.00% / 48.19% | 50.00% / 20.00% / 48.19% | 66.67% / 40.00% / 84.34% | 50.00% / 20.00% / 48.19% |
| XGBoost | CORE_G2 | 100.00% / 20.00% / 36.14% | 50.00% / 20.00% / 36.14% | 66.67% / 40.00% / 40.96% | 50.00% / 20.00% / 36.14% |
| CatBoost | CORE | 100.00% / 20.00% / 48.19% | 100.00% / 40.00% / 84.34% | 66.67% / 40.00% / 84.34% | 100.00% / 40.00% / 84.34% |
| CatBoost | CORE_G2 | 100.00% / 20.00% / 36.14% | 50.00% / 20.00% / 36.14% | 66.67% / 40.00% / 84.34% | 50.00% / 20.00% / 36.14% |
| MLP | CORE | 100.00% / 20.00% / 48.19% | 100.00% / 40.00% / 54.22% | 100.00% / 60.00% / 59.04% | 100.00% / 40.00% / 54.22% |
| MLP | CORE_G2 | 100.00% / 20.00% / 48.19% | 50.00% / 20.00% / 48.19% | 66.67% / 40.00% / 53.01% | 50.00% / 20.00% / 48.19% |
| GPT-6.2 | LEGIBLES | 0.00% / 0.00% / 0.00% | 50.00% / 20.00% / 36.14% | 33.33% / 20.00% / 36.14% | 50.00% / 20.00% / 36.14% |

El LLM selecciona C06, C05 y C09 en orden decreciente. No detecta ningún positivo con una alerta. Con dos alertas logra precision 50%, recall 20% y cobertura 36,14%. La tercera alerta no añade ningún positivo ni importe de depreciación significativa. El Dummy empata con la regla a igual K en esta muestra por el desempate de scores constantes; esto no implica una capacidad predictiva superior (AUC 0,5).

## 7. Coste y alcance

El tiempo manual de respuesta del LLM es 40 s para el prompt completo de diez consultas con los ejemplos incluidos. No hay entrenamiento local del LLM ni mediciones comparables de latencia de los demás modelos en esta ejecución. No se compara directamente ese tiempo con los tiempos de inferencia por lotes de etapa 11. No se registraron costes de tokens ni hardware.

Las limitaciones son el tamaño de la muestra (cada positivo equivale a 20 puntos porcentuales de recall), su balance artificial, la evaluación de un solo fold y una sola respuesta, la diferencia en el conjunto de features y el entrenamiento previo desconocido del LLM. El prompt restringe explícitamente las fuentes externas, pero no permite comprobar la ausencia de conocimiento previo ni el cumplimiento del aislamiento de la sesión. No se ha evaluado un modelo fundacional tabular específico. Los resultados no autorizan generalizar a todos los LLM ni afirmar superioridad estadística de los modelos convencionales sobre la población.

## 8. Conclusión y decisión

El few-shot prompting se ejecutó como experimento separado. GPT-6.2 no supera la heurística ni a los candidatos principales en discriminación o en cobertura monetaria a igual presupuesto en los diez casos. Los resultados justifican conservar la estrategia supervisada tabular como eje del proyecto y no incorporar esta variante del LLM al tuning. Se mantiene la selección de HGB, CatBoost y Random Forest basada en la CV completa de etapa 11, no en esta submuestra. El holdout continúa reservado. El tracking se completó en etapa 13 mediante registro de los artefactos y métricas de esta ejecución externa.

## 9. Evidencia y archivos

- `outputs/artifacts/llm/prompt_llm.txt`, `respuestas_llm.txt`, `contrato.json`, `evaluacion.json`.
- `outputs/csvs/12_llm_metricas.csv`, `12_llm_topk.csv`, `12_llm_predicciones.csv`, `12_llm_muestra_auditoria.csv`.
- `src/experimento_llm.py`, `src/metricas.py`, manifiestos de etapa 09.

No se requiere repetir el prompting para cerrar este resultado diagnóstico. No se alteraron las respuestas, los modelos, las métricas, las particiones ni los CSV recibidos.

## Cierre de etapa y estado definitivo

No se incorporó el LLM al tuning ni a la selección de finalistas. Se conserva su corrida en `docs/corridas.csv`.
