# 11 — Comparación de modelos candidatos

## Qué calculamos

Objetivo H12_U30 ±90, misma OBT 08, split y cuatro folds congelados (2018–2021); purga por maduración estricta. Dos conjuntos CORE (49) y CORE_G2 (53). Preprocesamiento íntegro dentro de Pipeline, ajustado de nuevo en cada fold. La selección supervisada previa usó todo el desarrollo, limitación aceptada y documentada: CV potencialmente optimista. No se evalúa holdout. Sin ponderación, resampling ni tuning. Umbral diagnóstico >=0,5; ranking por probabilidad y hash fijo. Métricas completas de etapa 10, reducción monetaria contra la regla a igual presupuesto, medias no ponderadas y SD muestral por fold. Los tiempos incluyen preprocesamiento y predict_proba por lote, no lectura ni cálculo de métricas. La cobertura no equivale a ahorro realizado; hay observaciones repetidas por jugador.

## Por qué estos modelos

| Algoritmo | Hipótesis | Configuración inicial |
|---|---|---|
| Logística | Relaciones aditivas en log-odds y referencia simple | L2, C=1, max_iter=100 |
| Árbol | Reglas no lineales; riesgo de varianza | Sin poda ni límite de profundidad |
| Random Forest | Bagging para reducir varianza | 100 árboles |
| HGB | Boosting eficiente por histogramas | 100 iteraciones, early_stopping=False |
| XGBoost | Boosting regularizado | Defaults, tree_method=hist |
| CatBoost | Competidor boosting | Defaults CPU, categorías one-hot comunes; no variante nativa |
| MLP | Interacciones continuas y alternativa neuronal | 100 neuronas ReLU, Adam, max_iter=200, early_stopping=False |

La evidencia de van Arem, Goes-Smit y Söhl (2025), *Forecasting the Future Development in Quality and Value of Professional Football Players*, https://doi.org/10.3390/app15168916, pp. 18–21, figuras 8 y 10, favorece Random Forest en regresión ETV y también XGBoost. No es evidencia directa de nuestro target binario. Grinsztajn et al. (2022), *Why do tree-based models still outperform deep learning on typical tabular data?*, y McElfresh et al. (2023), *When Do Neural Nets Outperform Boosted Trees on Tabular Data?*, justifican comparar árboles y redes en datos tabulares. Huyen (2022), *Designing Machine Learning Systems*, cap. 5, apoya comenzar con modelos sencillos y contrastar coste y calidad. El reporte del compañero (https://github.com/sebsilvag02-consultant/PSET3datascience/blob/main/reportes/reporte_preparacion_validacion.md) es un antecedente de CatBoost, no una comparación directa: target, features, métrica de selección y folds son diferentes. Los scripts antiguos también usan otro target y seleccionan por test; no se reutiliza esa lógica.

## Qué obtuvimos

**56/56 ajustes completos.** Solo las configuraciones con cuatro folds aparecen en el ranking siguiente. Los CSV mantienen el detalle de los folds parciales; no se selecciona un ganador con evidencia incompleta. 16 ajustes registran avisos de entrenamiento; ver JSON individuales.

| modelo | feature_set | roc_auc_mean | roc_auc_std | average_precision_mean | roc_auc_brecha | igual_heuristica_cobertura_monetaria_mean | fit_s_mean | infer_s_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hgb | CORE | 0.77035 | 0.00882 | 0.51024 | 0.05753 | 0.44086 | 6.62739 | 0.24026 |
| hgb | CORE_G2 | 0.76983 | 0.00854 | 0.50904 | 0.05927 | 0.42586 | 6.62958 | 0.23782 |
| catboost | CORE_G2 | 0.7659 | 0.00757 | 0.50057 | 0.09288 | 0.43602 | 9.06765 | 0.08804 |
| catboost | CORE | 0.76529 | 0.00958 | 0.49838 | 0.09253 | 0.43646 | 8.52693 | 0.08292 |
| random_forest | CORE | 0.76122 | 0.00844 | 0.49266 | 0.23878 | 0.4567 | 5.99434 | 0.24974 |
| random_forest | CORE_G2 | 0.76009 | 0.00854 | 0.49156 | 0.23991 | 0.46044 | 6.00516 | 0.27783 |
| logistica | CORE | 0.75785 | 0.01094 | 0.4875 | 0.02044 | 0.38742 | 1.52665 | 0.07603 |
| logistica | CORE_G2 | 0.75769 | 0.01131 | 0.48627 | 0.02086 | 0.38422 | 1.53254 | 0.07244 |
| xgboost | CORE | 0.75689 | 0.00935 | 0.48605 | 0.11516 | 0.43271 | 1.54451 | 0.07575 |
| xgboost | CORE_G2 | 0.7552 | 0.00998 | 0.48332 | 0.11846 | 0.42947 | 1.80353 | 0.08014 |
| mlp | CORE_G2 | 0.67891 | 0.01432 | 0.38111 | 0.23332 | 0.38343 | 51.98258 | 0.09905 |
| mlp | CORE | 0.67639 | 0.01645 | 0.38027 | 0.23082 | 0.3331 | 51.21963 | 0.07842 |
| arbol | CORE | 0.58084 | 0.00786 | 0.27152 | 0.41916 | 0.3436 | 4.71862 | 0.08846 |
| arbol | CORE_G2 | 0.57777 | 0.00776 | 0.26935 | 0.42223 | 0.33454 | 5.10668 | 0.09103 |

Referencia: Dummy ROC-AUC 0,5000; heurística ROC-AUC 0,6360, AP 0,3197 y CM a igual K 46,70%.

### Métricas a umbral diagnóstico de 0,5

| modelo | feature_set | recall_mean | precision_mean | f1_mean | f2_mean | brier_mean | tasa_alertas_mean | cobertura_monetaria_mean | perdida_valor_no_alertada_eur_mean |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| hgb | CORE | 0.2364 | 0.6347 | 0.3436 | 0.2701 | 0.1463 | 0.0844 | 0.2186 | 11459231250.0 |
| hgb | CORE_G2 | 0.2373 | 0.6329 | 0.3445 | 0.271 | 0.1464 | 0.085 | 0.2157 | 11492667500.0 |
| catboost | CORE_G2 | 0.2278 | 0.6225 | 0.3329 | 0.2607 | 0.1481 | 0.0831 | 0.2166 | 11481996250.0 |
| catboost | CORE | 0.2306 | 0.6196 | 0.3357 | 0.2636 | 0.1483 | 0.0846 | 0.2189 | 11459463750.0 |
| random_forest | CORE | 0.2157 | 0.6296 | 0.3208 | 0.2482 | 0.1475 | 0.0778 | 0.1977 | 11801121250.0 |
| random_forest | CORE_G2 | 0.2112 | 0.6316 | 0.3159 | 0.2434 | 0.1478 | 0.0759 | 0.193 | 11865793750.0 |
| logistica | CORE | 0.1919 | 0.6317 | 0.2936 | 0.2227 | 0.1495 | 0.069 | 0.1527 | 12456383750.0 |
| logistica | CORE_G2 | 0.1901 | 0.6324 | 0.2917 | 0.2209 | 0.1496 | 0.0682 | 0.1486 | 12522847500.0 |
| xgboost | CORE | 0.2454 | 0.5966 | 0.3468 | 0.2779 | 0.1507 | 0.0933 | 0.2287 | 11322122500.0 |
| xgboost | CORE_G2 | 0.245 | 0.5904 | 0.3449 | 0.277 | 0.1512 | 0.094 | 0.2375 | 11180906250.0 |
| mlp | CORE_G2 | 0.2889 | 0.4369 | 0.3463 | 0.3092 | 0.1892 | 0.1501 | 0.2915 | 10489238750.0 |
| mlp | CORE | 0.2893 | 0.4391 | 0.3478 | 0.3101 | 0.1889 | 0.1501 | 0.2498 | 10951357500.0 |
| arbol | CORE | 0.3582 | 0.3493 | 0.3526 | 0.3557 | 0.2984 | 0.2331 | 0.3508 | 9569225000.0 |
| arbol | CORE_G2 | 0.3531 | 0.3448 | 0.348 | 0.3508 | 0.3002 | 0.2327 | 0.3414 | 9707658750.0 |

### Comparación a igual presupuesto

| modelo | feature_set | igual_heuristica_cobertura_monetaria_mean | igual_heuristica_reduccion_no_alertada_mean |
| --- | --- | --- | --- |
| hgb | CORE | 0.44086 | -0.05625 |
| hgb | CORE_G2 | 0.42586 | -0.08541 |
| catboost | CORE_G2 | 0.43602 | -0.06673 |
| catboost | CORE | 0.43646 | -0.064 |
| random_forest | CORE | 0.4567 | -0.02521 |
| random_forest | CORE_G2 | 0.46044 | -0.0189 |
| logistica | CORE | 0.38742 | -0.15909 |
| logistica | CORE_G2 | 0.38422 | -0.16515 |
| xgboost | CORE | 0.43271 | -0.07171 |
| xgboost | CORE_G2 | 0.42947 | -0.07984 |
| mlp | CORE_G2 | 0.38343 | -0.16098 |
| mlp | CORE | 0.3331 | -0.26367 |
| arbol | CORE | 0.3436 | -0.23761 |
| arbol | CORE_G2 | 0.33454 | -0.2553 |

### Efecto G2

| modelo | delta_auc_mean | delta_auc_std | folds_mejora |
| --- | --- | --- | --- |
| arbol | -0.003066 | 0.003435 | 1 |
| catboost | 0.000613 | 0.002018 | 2 |
| hgb | -0.000514 | 0.000448 | 0 |
| logistica | -0.000154 | 0.000383 | 1 |
| mlp | 0.002524 | 0.017074 | 3 |
| random_forest | -0.00113 | 0.000757 | 0 |
| xgboost | -0.001685 | 0.001324 | 0 |

La diferencia pareada se calcula sobre los mismos cuatro años. Una diferencia menor que la variabilidad entre folds no demuestra una mejora robusta. No se decide G2 únicamente por una diferencia marginal.

## Qué implica y qué proponemos

Entre las configuraciones completas, hgb/CORE obtiene el mayor ROC-AUC (0.7703); random_forest/CORE_G2 obtiene la mayor cobertura monetaria a igual K (46.04%). Estos resultados son de CV, no de test.

No se inicia tuning ni se fija el umbral final hasta contar con todas las configuraciones completas. El tracking se pospuso durante la campaña original; el registro efectivo se completó en etapa 13. LLM permanece separado en 12. Durante las pruebas iniciales se añadió un adaptador de compatibilidad de CatBoost en `src/modelos.py`; la ejecución definitiva usó CatBoost 1.2.10 y scikit-learn 1.9.1, Python 3.14.10, NumPy 2.5.3, pandas 3.0.5, XGBoost 3.4.1, semilla 42 y cuatro hilos. El registro de la migración de contrato se conserva en `outputs/artifacts/candidatos/compatibilidad_catboost.json`. No se serializan los 56 modelos intermedios; los checkpoints conservan parámetros, avisos, métricas y scores OOF para auditoría.

## Reproducción

`python scripts/11_modelos_candidatos.py` reanuda las configuraciones faltantes con el contrato exacto. `python scripts/11_informe.py` regenera las figuras y este informe desde la evidencia.

## Cierre de etapa y estado definitivo

Los 56 ajustes quedaron verificados. HGB, CatBoost y Random Forest pasaron a tuning, con CORE como referencia y extensión G2 pareada. El registro posterior de los 14 candidatos reajustó el fold 2021 y reprodujo los scores originales. Véase [11_cierre_modelos_candidatos.md](11_cierre_modelos_candidatos.md) y [17_resultados_finales.md](17_resultados_finales.md).
