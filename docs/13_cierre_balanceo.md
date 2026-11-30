# Etapa 13B — Cierre del experimento de ponderación de clases

## Protocolo y auditoría
Se repitieron las cinco mejores configuraciones CORE por ROC-AUC medio de HGB, CatBoost y Random Forest, con cuatro folds temporales (2018–2021). Se conservaron las configuraciones originales y se modificó exclusivamente la ponderación de clases: `class_weight="balanced"` (HGB/RF) y `auto_class_weights="Balanced"` (CatBoost). Los pesos se calcularon a partir de las clases del entrenamiento de cada fold.

Archivos auditados: `etapa13_balanceo_resultados.tar.gz` y resultados originales de etapa 13. Se verificaron 15 configuraciones balanceadas, 60 registros de auditoría OOF con estado OK, 120 configuraciones consolidadas únicas por run_id, 140 corridas únicas FINISHED en el CSV MLflow, 15 vínculos al padre correspondiente, cinco hashes de CSV de origen, hash de plan CORE y coincidencia del contrato original. Los parámetros del plan coinciden con los del plan CORE más la ponderación y con los strings registrados en MLflow. Las medias ROC-AUC se recalcularon desde los folds y coinciden con los resúmenes. Los presupuestos K de las 480 comparaciones económicas pareadas coinciden. Los pesos tienen razón w1/w0=n0/n1 (HGB/RF normalizan por N/2; CatBoost por la frecuencia mayoritaria).

La auditoría local original informa 60/60 OOF OK; esta revisión no dispone de los NPZ de predicciones ni de acceso al servidor MLflow para repetir esa comprobación independientemente. Todos los tags holdout_evaluado del CSV son False.

## Comparación pareada
Medias de las 15 configuraciones (cada configuración promedia cuatro folds). Clasificación a umbral 0.5, salvo métricas de score y cobertura a igual K.

| Métrica | Original | Balanceado | Delta |
|---|---:|---:|---:|
| ROC-AUC | 0.771487 | 0.770804 | -0.000682 |
| Average Precision | 0.511255 | 0.511327 | +0.000071 |
| Brier | 0.146312 | 0.182287 | +0.035975 |
| Recall | 0.204204 | 0.640329 | +0.436126 |
| Precision | 0.655369 | 0.437206 | -0.218163 |
| F1 | 0.309864 | 0.517697 | +0.207833 |
| F2 | 0.236381 | 0.584183 | +0.347802 |
| Tasa de alertas | 0.070957 | 0.334333 | +0.263376 |
| Cobertura monetaria a igual K (probabilidad) | 0.445954 | 0.435308 | -0.010645 |

ROC-AUC mejora en 1/15 configuraciones (CatBoost 10, +0.000063) y disminuye en 14/15. Average Precision mejora en 7/15; Brier aumenta (empeora) en 15/15. Recall y F2 aumentan en todas, pero la tasa media de alertas pasa de 7.10% a 33.43%. Esto no demuestra mejora a igual presupuesto.

## Política económica
Medias a igual K de la heurística, cinco configuraciones por algoritmo, cuatro folds.
| Modelo | Política | Original | Balanceado | Delta (pp) |
|---|---|---:|---:|---:|
| catboost | exposicion | 89.578% | 89.316% | -0.262 |
| catboost | probabilidad | 44.552% | 43.152% | -1.400 |
| hgb | exposicion | 89.517% | 89.321% | -0.195 |
| hgb | probabilidad | 43.967% | 44.018% | +0.051 |
| random_forest | exposicion | 89.597% | 89.288% | -0.309 |
| random_forest | probabilidad | 45.267% | 43.422% | -1.845 |

La cobertura media a igual K mejora en 3/15 configuraciones por probabilidad y en 0/15 por exposición (score × valor actual). En top 10% la cobertura de exposición aumenta marginalmente en promedio (+0.096 pp); en top 20%, top 30% y a igual K disminuye. La cobertura representa depreciación objetivo histórica capturada, no ahorro realizado.

## Candidatos y decisión propuesta
| Algoritmo | Mejor sin balanceo (AUC) | Mejor balanceado (AUC) |
|---|---:|---:|
| HGB | CORE 5, 0.772349 | CORE 5, 0.771746 |
| CatBoost | CORE_G2 1, 0.771779 | CORE 10, 0.771524 |
| Random Forest | CORE_G2 30, 0.771869 | CORE 30, 0.770891 |

HGB CORE 5 balanceado alcanza la mejor AP de las 120 configuraciones (0.514785), pero con peor Brier y menor cobertura económica a igual K por exposición que su equivalente original. El balanceo es una comparación local de los cinco mejores hiperparámetros por algoritmo, no una optimización conjunta exhaustiva ni una evaluación de sobremuestreo.

Propuesta: cerrar tuning sin más búsquedas, conservar todas las corridas y utilizar los 120 ajustes de configuración, los modelos default y las referencias de negocio en etapa 14. Favorecer modelos no ponderados si los resultados de selección confirman su ventaja económica y de calibración; optimizar el umbral o presupuesto de alertas sobre validación. No fijar finalistas hasta examinar las políticas y criterios de selección. No usar holdout hasta congelar dos finalistas y sus políticas.

## Cierre de etapa y estado definitivo

Se cerró la búsqueda sin Grid Search; las 15 configuraciones balanceadas participaron en la selección conjunta de 14. Ninguna fue finalista. La ponderación no fue adoptada para producción; se utiliza una política de ranking con presupuesto fijo.
