# Etapa 13B — Ponderación de clases

## Cierre de tuning (previo a 13B)

El reporte local del 29 de noviembre de 2026 verificó 105 hijas, tres padres y 420 folds. La auditoría de los CSV entregados confirma 105 IDs únicos, 420 filas OOF OK, 30 CORE y 5 CORE_G2 por algoritmo. Los nueve hashes del código entregado coinciden con `contrato.json` y las medias AUC de los CSV de folds y resumen difieren como máximo en 1.12e-16. No se recibió el volumen MLflow ni los OOF originales: la comprobación contra los scores y servidor corresponde al verificador ejecutado localmente.

| Algoritmo | Mejor default | Mejor tuning (FS, config) | AUC tuning | Delta vs. mejor default | Mejora >= std default |
|---|---:|---|---:|---:|---|
| HGB | 0.770348 | CORE, 5 | 0.772349 | 0.002002 | No |
| CatBoost | 0.765899 | CORE_G2, 1 | 0.771779 | 0.005880 | No |
| Random Forest | 0.761218 | CORE_G2, 30 | 0.771869 | 0.010650 | Sí |

15 configuraciones de RF satisfacen el criterio de mejora; ninguna HGB ni CatBoost. El criterio de una desviación estándar es el de la rúbrica, no una prueba de significancia. G2 cambia el AUC medio pareado en +0.000087 (HGB, 4/5 positivas), +0.000011 (CatBoost, 3/5) y +0.000185 (RF, 5/5). El efecto es pequeño.

Con igual cantidad de alertas que la heurística (46.7022% de cobertura monetaria media), el mejor ranking por probabilidad es RF CORE 2 (48.3893%). Con `score * valor_actual`, los mejores son CatBoost CORE 16 (89.6473%), RF CORE 23 (89.6454%) y HGB CORE 21 (89.5900%). La política por exposición aplicada a los defaults ya daba entre 88.79 y 89.47%; el incremento no se puede atribuir solo al tuning. No es ahorro realizado ni prueba del KPI PSet1. El valor actual por sí solo sería un control adicional útil para aislar la contribución predictiva; no se ejecuta en esta extensión.

## Diseño aprobado

Se repiten las mejores cinco configuraciones CORE de cada algoritmo, seleccionadas por AUC medio de validación, desempate por config ascendente. No se hace una nueva búsqueda aleatoria ni se usa CORE_G2 con balanceo. No hay submuestreo, sobremuestreo ni SMOTE. Se modifica únicamente la ponderación nativa de las clases, aplicada dentro del fit de cada fold. Todos los hiperparámetros se recuperan del JSON original, evitando redondeo del CSV.

| Algoritmo | Configuraciones (orden) | Parámetro nuevo |
|---|---|---|
| HGB | 5, 2, 6, 25, 9 | `class_weight="balanced"` |
| CatBoost | 1, 10, 24, 27, 20 | `auto_class_weights="Balanced"` |
| Random Forest | 30, 27, 21, 23, 10 | `class_weight="balanced"` |

Los 15 tratamientos producen 60 ajustes nuevos sobre 2018–2021. Se mantiene el pipeline, las 49 features CORE, semilla 42, cuatro hilos, purga temporal y mismo presupuesto de alertas. `class_weight` usa n/(2*n_c); CatBoost Balanced usa max(n0,n1)/n_c. Ambas fórmulas igualan el peso total por clase, pero las escalas absolutas son distintas. Las salidas ponderadas pueden no representar probabilidades calibradas bajo prevalencia natural. Brier y umbral 0.5 se evalúan en validación sin ponderar; no se interpreta la mejora de recall aislada como éxito. Se comparan las políticas `probabilidad` y `exposicion` usando los mismos presupuestos y desempate canónico.

## Ejecución

Desde la raíz de `deliver/` y el venv original, con MLflow activo:

```bash
python scripts/13_balanceo.py --hilos 4 --solo-plan
python scripts/13_balanceo.py --hilos 4
python scripts/13_informe_balanceo.py --hilos 4
```

El plan verifica el contrato anterior, todos los checkpoints CORE, auditoría OOF, ranking, selección G2 y run IDs. Congela contrato y plan separados. Si una ejecución se interrumpe, repetir el mismo comando; opcionalmente `--modelos random_forest` para una sola familia. No usar en paralelo varios procesos de balanceo. No borrar checkpoints ni cambiar el contrato. Conservar los CSV originales sin regenerarlos con otra versión durante la campaña: sus hashes forman parte del nuevo contrato.

## Persistencia y MLflow

`outputs/artifacts/balanceo/` contiene JSON por fold, scores OOF NPZ, pipeline del último fold, contrato, plan y referencias a corridas. Se reutiliza `src.tuning.fit_fold` sin cambios. Los nuevos run IDs se generan en el mismo experimento. Las hijas se vinculan mediante `mlflow.parentRunId` a los tres padres originales, sin reabrir ni cambiar métricas o parámetros de los padres. Tags: `fase=tuning`, `tratamiento=balanceado`, `feature_set=CORE`, `run_id_origen`. Los nombres son `*_CORE_BALANCED_*`. Cada run tiene el hiperparámetro de pesos, métricas, modelo de 2021, artefactos OOF, políticas y tabla de pesos. Los modelos de 2021 no son modelos definitivos de entrenamiento completo.

El informe audita scores y métricas desde los checkpoints, estado, ID, parent, parámetros y tres métricas de MLflow. Exporta `docs/corridas.csv` real. Genera únicamente CSV nuevos con prefijo `13_balanceo_`: estado, resumen, folds, topk, politica_folds, politica_resumen, verificacion_oof, pesos, comparacion, comparacion_folds, comparacion_economica y tuning_consolidado. El último contiene 120 candidatos de tuning con `tratamiento` y `run_id`; no sustituye los 105 originales. Los defaults siguen siendo opciones para la etapa 14. No se modifica `13_informe.py` ni `13_verificar_resultados.py`: siguen verificando la campaña original. El notebook de tuning consolidado incorpora los CSV reales de ambas campañas.

## Pruebas y limitaciones

Pruebas locales: selección, fórmulas de peso, fit real de los tres estimadores en cuatro folds sintéticos cada uno, recuperación y auditoría OOF. Ejecutadas con sklearn 1.8.0 y CatBoost 1.2.8, no con las versiones de producción 1.9.1/1.2.10. También se probó la consolidación con CSV reales reutilizados como datos de simulación y tracking simulado (no son resultados de balanceo). No se tuvo acceso al MLflow del usuario, a su `requirements.txt` ni a checkpoints reales completos, por lo que el registro y el preflight deben verificarse localmente. No se ejecutó entrenamiento de producción ni se accedió al holdout.

## Cierre de etapa y estado definitivo

Los 15 pares y 60 folds se completaron y se registraron bajo los padres originales. El recall creció a umbral 0,5, pero Brier empeoró y ninguna configuración mejoró cobertura p × V a igual K. Véase [13_cierre_balanceo.md](13_cierre_balanceo.md).
