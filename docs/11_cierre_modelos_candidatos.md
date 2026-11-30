# 11 — Cierre de modelos candidatos

## Protocolo y alcance

Se comparan siete algoritmos con CORE y CORE_G2 mediante los cuatro folds temporales expansivos congelados en la etapa 09 (validación en 2018, 2019, 2020 y 2021). El entrenamiento de cada fold exige que la ventana completa de la etiqueta haya madurado antes de la validación. La selección de características se realizó sobre todo el desarrollo, como decisión aceptada; las métricas CV pueden ser optimistas por esa selección. El holdout se reserva para la etapa final de esta implementación. Se mantienen las limitaciones documentadas de exploraciones anteriores. El umbral 0,5 es diagnóstico; no es una política definitiva. No se realiza tuning ni experimento LLM en esta etapa. MLflow se aplazó durante esta etapa; se completó posteriormente en 13.

## Auditoría de resultados

Fuentes: los siete CSV entregados por el equipo tras completar la ejecución local (11_estado, 11_verificacion_oof, 11_candidatos_folds, 11_candidatos_resumen, 11_candidatos_topk, 11_candidatos_topk_resumen y 11_comparacion_g2); referencias de la etapa 10 conservadas en el proyecto. Se verificaron 14 configuraciones completas, 56 ajustes, 112 registros train/val, 448 registros de presupuestos y 56 estados OOF OK. No hay claves duplicadas. Los tamaños de validación coinciden con la auditoría OOF: 35.066, 38.731, 42.688 y 51.395. Se recalcularon las medias y desviaciones muestrales de los resultados y presupuestos y coinciden con los resúmenes. Se comprobaron los K de referencia y las reducciones monetarias por fold contra la heurística. Los scores individuales y logs de la nueva ejecución no fueron adjuntados: los OK se interpretan como resultado del verificador ejecutado por el equipo, no como una nueva verificación directa de predicciones. Hay diferencias menores en algunos resultados y tiempos respecto a la ejecución parcial; se utilizan exclusivamente los nuevos CSV para los candidatos. La causa de esas diferencias no se determinó.

## 1. Rendimiento técnico

| Modelo | Features | AUC media | AUC DE | AP | Brier | AUC train | Brecha |
| --- | --- | --- | --- | --- | --- | --- | --- |
| HGB | CORE | 0.77035 | 0.00882 | 0.51024 | 0.14630 | 0.82788 | 0.05753 |
| HGB | CORE_G2 | 0.76983 | 0.00854 | 0.50904 | 0.14637 | 0.82910 | 0.05927 |
| CatBoost | CORE_G2 | 0.76590 | 0.00757 | 0.50057 | 0.14808 | 0.85878 | 0.09288 |
| CatBoost | CORE | 0.76529 | 0.00958 | 0.49838 | 0.14832 | 0.85782 | 0.09253 |
| Random Forest | CORE | 0.76122 | 0.00844 | 0.49266 | 0.14755 | 1.00000 | 0.23878 |
| Random Forest | CORE_G2 | 0.76009 | 0.00854 | 0.49156 | 0.14777 | 1.00000 | 0.23991 |
| Logística | CORE | 0.75785 | 0.01094 | 0.48750 | 0.14946 | 0.77829 | 0.02044 |
| Logística | CORE_G2 | 0.75769 | 0.01131 | 0.48627 | 0.14957 | 0.77855 | 0.02086 |
| XGBoost | CORE | 0.75689 | 0.00935 | 0.48605 | 0.15071 | 0.87204 | 0.11516 |
| XGBoost | CORE_G2 | 0.75520 | 0.00998 | 0.48332 | 0.15120 | 0.87366 | 0.11846 |
| MLP | CORE_G2 | 0.67891 | 0.01432 | 0.38111 | 0.18918 | 0.91223 | 0.23332 |
| MLP | CORE | 0.67639 | 0.01645 | 0.38027 | 0.18891 | 0.90721 | 0.23082 |
| Árbol | CORE | 0.58084 | 0.00786 | 0.27152 | 0.29841 | 1.00000 | 0.41916 |
| Árbol | CORE_G2 | 0.57777 | 0.00776 | 0.26935 | 0.30022 | 1.00000 | 0.42223 |
| Dummy | — | 0.50000 | 0.00000 | 0.22811 | 0.17671 | 0.50000 | 0.00000 |
| Heurística | — | 0.63598 | 0.00891 | 0.31974 | 0.16362 | 0.63299 | -0.00299 |

Seis algoritmos superan la heurística en ROC-AUC y AP; el árbol individual es la excepción. HGB CORE lidera AUC, AP y Brier entre candidatos. Su AUC supera a CatBoost CORE_G2 en los cuatro folds, con diferencia media 0,00445; frente a Random Forest CORE, la diferencia es 0,00913 y también positiva en todos los folds. Esto establece un orden descriptivo, no una demostración estadística de superioridad. El mejor MLP (CORE_G2) obtiene AUC 0,67891 y una brecha train-val de 0,23332. El árbol y Random Forest alcanzan AUC train de 1,0 (redondeado); el árbol individual generaliza mal. Logística tiene la menor brecha, y merece conservarse como alternativa simple. El resultado del MLP corresponde a la arquitectura inicial y no permite descartar todas las redes neuronales. Los avisos de convergencia observados en la ejecución parcial deben verificarse en los logs definitivos, no adjuntados.

## 2. Métricas a umbral 0,5

| Modelo | Features | Recall | Precision | F1 | F2 | Brier | Alertas | CM | Omitida (10^9 EUR) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| HGB | CORE | 0.23644 | 0.63475 | 0.34363 | 0.27009 | 0.14630 | 8.44% | 21.86% | 11.4592 |
| HGB | CORE_G2 | 0.23731 | 0.63287 | 0.34448 | 0.27100 | 0.14637 | 8.50% | 21.57% | 11.4927 |
| CatBoost | CORE_G2 | 0.22782 | 0.62251 | 0.33288 | 0.26069 | 0.14808 | 8.31% | 21.66% | 11.4820 |
| CatBoost | CORE | 0.23061 | 0.61958 | 0.33565 | 0.26357 | 0.14832 | 8.46% | 21.89% | 11.4595 |
| Random Forest | CORE | 0.21575 | 0.62962 | 0.32084 | 0.24825 | 0.14755 | 7.78% | 19.77% | 11.8011 |
| Random Forest | CORE_G2 | 0.21117 | 0.63155 | 0.31595 | 0.24343 | 0.14777 | 7.59% | 19.30% | 11.8658 |
| Logística | CORE | 0.19192 | 0.63172 | 0.29357 | 0.22273 | 0.14946 | 6.90% | 15.27% | 12.4564 |
| Logística | CORE_G2 | 0.19015 | 0.63241 | 0.29174 | 0.22089 | 0.14957 | 6.82% | 14.86% | 12.5228 |
| XGBoost | CORE | 0.24545 | 0.59658 | 0.34681 | 0.27787 | 0.15071 | 9.33% | 22.87% | 11.3221 |
| XGBoost | CORE_G2 | 0.24495 | 0.59044 | 0.34493 | 0.27698 | 0.15120 | 9.40% | 23.75% | 11.1809 |
| MLP | CORE_G2 | 0.28891 | 0.43693 | 0.34626 | 0.30920 | 0.18918 | 15.01% | 29.15% | 10.4892 |
| MLP | CORE | 0.28934 | 0.43912 | 0.34781 | 0.31005 | 0.18891 | 15.01% | 24.98% | 10.9514 |
| Árbol | CORE | 0.35817 | 0.34931 | 0.35259 | 0.35566 | 0.29841 | 23.31% | 35.08% | 9.5692 |
| Árbol | CORE_G2 | 0.35306 | 0.34482 | 0.34803 | 0.35083 | 0.30022 | 23.27% | 34.14% | 9.7077 |
| Dummy | — | 0.00000 | 0.00000 | 0.00000 | 0.00000 | 0.17671 | 0.00% | 0.00% | 14.7370 |
| Heurística | — | 0.43770 | 0.43766 | 0.43630 | 0.43682 | 0.16362 | 22.77% | 46.70% | 7.9484 |

Los candidatos con mejor AUC generan muchas menos alertas al umbral 0,5 que la heurística. Por ejemplo, HGB CORE alerta el 8,44% frente al 22,77% y tiene recall 23,64% frente al 43,77%. Por ello las comparaciones económicas requieren igual presupuesto. Brier mide el error cuadrático de los scores probabilísticos; la heurística emite scores binarios, no probabilidades calibradas, y su Brier es solamente un error de pronósticos duros.

## 3. Utilidad económica a igual número de alertas

| Modelo | Features | Precision | Recall | CM media | CM DE | Omitida (10^9 EUR) | Reducción media |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Random Forest | CORE_G2 | 49.05% | 49.13% | 46.04% | 7.69% | 7.9154 | -1.89% |
| Random Forest | CORE | 49.10% | 49.19% | 45.67% | 7.25% | 7.9910 | -2.52% |
| HGB | CORE | 50.08% | 50.15% | 44.09% | 7.85% | 8.2038 | -5.63% |
| CatBoost | CORE | 49.58% | 49.67% | 43.65% | 9.01% | 8.2646 | -6.40% |
| CatBoost | CORE_G2 | 49.67% | 49.74% | 43.60% | 8.78% | 8.2373 | -6.67% |
| XGBoost | CORE | 48.53% | 48.59% | 43.27% | 8.31% | 8.2876 | -7.17% |
| XGBoost | CORE_G2 | 48.48% | 48.55% | 42.95% | 8.64% | 8.3048 | -7.98% |
| HGB | CORE_G2 | 49.89% | 49.96% | 42.59% | 7.33% | 8.4011 | -8.54% |
| Logística | CORE | 48.84% | 48.92% | 38.74% | 9.34% | 8.9580 | -15.91% |
| Logística | CORE_G2 | 48.78% | 48.86% | 38.42% | 9.27% | 9.0095 | -16.52% |
| MLP | CORE_G2 | 40.04% | 40.14% | 38.34% | 4.84% | 9.0955 | -16.10% |
| Árbol | CORE | 34.85% | 34.91% | 34.36% | 3.45% | 9.6752 | -23.76% |
| Árbol | CORE_G2 | 34.38% | 34.45% | 33.45% | 3.85% | 9.8192 | -25.53% |
| MLP | CORE | 40.30% | 40.31% | 33.31% | 11.92% | 9.7028 | -26.37% |
| Dummy | — | 22.93% | 22.90% | 22.25% | 1.04% | 11.4595 | -46.79% |
| Heurística | — | 43.77% | 43.77% | 46.70% | 5.07% | 7.9484 | 0.00% |

Random Forest CORE_G2 alcanza la mayor cobertura de los candidatos (46,04%), a 0,66 puntos porcentuales de la heurística (46,70%). Su reducción media por fold es −1,89%: la depreciación omitida aumenta en promedio relativo. Sin embargo, su importe medio omitido (7,915355 × 10^9 EUR) es menor al de la heurística (7,948414 × 10^9 EUR). La reducción de la suma de importes es +0,416% (132.235.000 EUR menos en la suma de cuatro folds). No es una contradicción: la media de ratios pondera años por igual y el ratio de sumas los pondera por la depreciación omitida de referencia. Este último se presenta como diagnóstico adicional, no como sustituto retrospectivo de la métrica aprobada. RF CORE_G2 supera la heurística en 2021 (54,14% frente a 41,58%), pero no en 2018–2020. Los importes son exposiciones acumuladas por observación; pueden contar varias veces al mismo jugador y no equivalen a ahorros realizados o a pérdidas de transferencias.

### Cobertura a presupuestos fijos

| Modelo | Features | @10% | @20% | @30% | Igual K |
| --- | --- | --- | --- | --- | --- |
| Árbol | CORE | 15.39% | 30.24% | 41.00% | 34.36% |
| Árbol | CORE_G2 | 14.94% | 29.78% | 40.40% | 33.45% |
| CatBoost | CORE | 24.68% | 40.10% | 51.59% | 43.65% |
| CatBoost | CORE_G2 | 24.82% | 39.78% | 51.72% | 43.60% |
| HGB | CORE | 24.78% | 40.33% | 52.87% | 44.09% |
| HGB | CORE_G2 | 24.43% | 39.15% | 51.78% | 42.59% |
| Logística | CORE | 20.00% | 34.76% | 48.44% | 38.74% |
| Logística | CORE_G2 | 19.73% | 34.35% | 48.12% | 38.42% |
| MLP | CORE | 19.21% | 30.18% | 39.85% | 33.31% |
| MLP | CORE_G2 | 22.42% | 35.28% | 45.50% | 38.34% |
| Random Forest | CORE | 24.29% | 41.40% | 55.63% | 45.67% |
| Random Forest | CORE_G2 | 23.63% | 42.02% | 56.11% | 46.04% |
| XGBoost | CORE | 24.20% | 39.47% | 51.58% | 43.27% |
| XGBoost | CORE_G2 | 24.76% | 39.39% | 51.29% | 42.95% |
| Dummy | — | 10.01% | 19.41% | 29.91% | 22.25% |
| Heurística | — | 20.48% | 40.81% | 51.84% | 46.70% |

Ambas variantes de Random Forest superan la referencia en @10%, @20% y @30%. HGB CORE obtiene mayor cobertura a @10% (24,79%) que RF, y supera a la heurística a @30%. Los presupuestos se aplican por fold a observaciones, no a jugadores únicos. El ranking de la heurística tiene muchos empates, resueltos por hash fijo; ello debe tenerse presente al comparar @K. Un mejor ranking de probabilidad no maximiza necesariamente el riesgo económico. Como experimento posterior sujeto a aprobación, podría evaluarse el score p × valor actual, sin usar valor futuro y sin tocar test; no se ha implementado.

## 4. Efecto de G2

| Modelo | Delta AUC G2−CORE | DE pareada | Folds mejorados |
| --- | --- | --- | --- |
| Árbol | -0.003066 | 0.003435 | 1/4 |
| CatBoost | +0.000613 | 0.002018 | 2/4 |
| HGB | -0.000514 | 0.000448 | 0/4 |
| Logística | -0.000154 | 0.000383 | 1/4 |
| MLP | +0.002524 | 0.017074 | 3/4 |
| Random Forest | -0.001130 | 0.000757 | 0/4 |
| XGBoost | -0.001685 | 0.001324 | 0/4 |

G2 no aporta una mejora técnica consistente: cinco de siete algoritmos disminuyen su AUC medio. MLP y CatBoost mejoran marginalmente, con diferencias inferiores a la variabilidad pareada. HGB y Random Forest empeoran en los cuatro folds. Propuesta: usar CORE como conjunto común de referencia para tuning, conservando CORE_G2 como alternativa explícita para Random Forest (ventaja económica) y CatBoost (pequeña ventaja técnica), sin afirmar que G2 ha mejorado de manera robusta. Posteriormente se aprobó CORE como referencia y repetir los cinco mejores con CORE_G2 por algoritmo.

## 5. Coste computacional

| Modelo | Features | Fit medio (s) | Inferencia lote (s) | Inferencia (ms/fila) |
| --- | --- | --- | --- | --- |
| HGB | CORE | 6.627 | 0.2403 | 0.005724 |
| HGB | CORE_G2 | 6.630 | 0.2378 | 0.005646 |
| CatBoost | CORE_G2 | 9.068 | 0.0880 | 0.002098 |
| CatBoost | CORE | 8.527 | 0.0829 | 0.001988 |
| Random Forest | CORE | 5.994 | 0.2497 | 0.005949 |
| Random Forest | CORE_G2 | 6.005 | 0.2778 | 0.006439 |
| Logística | CORE | 1.527 | 0.0760 | 0.001798 |
| Logística | CORE_G2 | 1.533 | 0.0724 | 0.001729 |
| XGBoost | CORE | 1.545 | 0.0758 | 0.001817 |
| XGBoost | CORE_G2 | 1.804 | 0.0801 | 0.001917 |
| MLP | CORE_G2 | 51.983 | 0.0991 | 0.002371 |
| MLP | CORE | 51.220 | 0.0784 | 0.001881 |
| Árbol | CORE | 4.719 | 0.0885 | 0.002126 |
| Árbol | CORE_G2 | 5.107 | 0.0910 | 0.002202 |

El MLP tarda aproximadamente 51–52 s por fold, frente a 1,5–9,1 s de los demás algoritmos en la ejecución entregada. Los tiempos son mediciones de la máquina de ejecución y no estimaciones de latencia de servicio. Los tiempos anteriores de las baselines se midieron en otro entorno, por lo que no se usan para una comparación estricta de rendimiento computacional.

## 6. Conclusión y propuesta para tuning

Se proponen HGB, CatBoost y Random Forest por ser los tres algoritmos de mayor ROC-AUC medio, por la evidencia de generalización y por la competitividad económica de Random Forest. HGB y CatBoost son variantes de boosting, no dos familias independientes. HGB es el mejor candidato técnico; CatBoost es el segundo; Random Forest es el mejor candidato económico a igual K. Explorar profundidad/hojas, regularización, tasa de aprendizaje, iteraciones y submuestreo según corresponda. La regresión logística se conserva como referencia supervisada simple. No se declara un ganador final. Las mejoras del tuning deben evaluarse en los mismos folds frente a los resultados iniciales y su variabilidad; ningún hiperparámetro o umbral se seleccionará usando test. Los resultados de la etapa 11 justifican la continuación del proyecto, pero no prueban aún una mejora económica generalizada ni la reducción del 50% de transferencias desfavorables planteada en PSet 1. El LLM se evalúa en la etapa 12, como experimento separado. No se modificó el pipeline, el dataset, las particiones ni los scripts.

## Cierre de etapa y estado definitivo

Se aprobó ajustar HGB, CatBoost y RF; las etapas 13A/13B completaron 120 configuraciones. El registro histórico de los 14 candidatos en MLflow quedó verificado con reajuste exacto del fold 2021. El ranking final se recoge en [17_resultados_finales.md](17_resultados_finales.md).
