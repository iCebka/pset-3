# Etapa 09 — Pipeline y protocolo de validación

## 1. Configuraciones comparables

| Grupo | CORE | CORE_G2 | Preparación |
|---|---:|---:|---|
| Numéricas completas | 29 | 29 | StandardScaler |
| Mediana | 11 | 15 | SimpleImputer(median) + StandardScaler |
| Cero | 3 | 3 | SimpleImputer(constant=0) + StandardScaler |
| Categóricas | 2 | 2 | DESCONOCIDO + OneHotEncoder(handle_unknown=ignore) |
| Binarias listas | 4 | 4 | Passthrough |
| Total entrada | 49 | 53 | |
| Indicadores adicionales | 11 | 15 | MissingIndicator(features=all), sin escalado |

CORE excluye las cuatro columnas G2 (no excluye filas). CORE_G2 incluye las cuatro y sus indicadores. Ambas imputan las 11 medianas aprobadas de CORE. El indicador se calcula sobre X original, antes de imputar, mediante una rama paralela. Conservamos una columna por variable de mediana para que el esquema sea estable incluso si en un fold no hay nulos; no se hace una nueva selección. Los tres ceros corresponden a RACHA_VALOR y GOLES_180D/365D; los indicadores TIENE_PARTIDOS permiten interpretar goles no observados. Las dos categóricas son COUNTRY_OF_BIRTH y COMPETITION_ID; si una categoría no existe en el fit, su bloque se codifica a cero (también DESCONOCIDO si no se observó durante ese fit).

Las transformaciones deterministas de 07 ya viven en el dataset. En 09 se ajustan las medianas, medias/desviaciones y vocabularios dentro de Pipeline y ColumnTransformer. Usamos matrices densas float32 compatibles con todos los candidatos previstos. No se imputan targets, no se realiza selección aprendida adicional y no se modifica el CSV 08. Los identificadores y metadatos futuros y auxiliares para la heurística no entran a X. No se guarda un preprocesador ajustado globalmente para reutilizarlo en CV.

```python
from src.config import OBJETIVO
from src.pipeline import crear_pipeline, entradas
from src.validacion import cargar_experimento
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import cross_validate

train, folds = cargar_experimento()
for feature_set in ('CORE', 'CORE_G2'):
    X = entradas(train, feature_set)
    p = crear_pipeline(LogisticRegression(random_state=42), feature_set)
    # Ejemplo para etapas 10–11, no ejecutado en 09.
    resultado = cross_validate(p, X, train[OBJETIVO], cv=folds,
                               scoring='roc_auc', return_train_score=True, n_jobs=1)
```

El nombre `feature_set` se registrará en MLflow. Usar iguales folds, semillas, modelo e hiperparámetros para aislar el efecto de G2. No elegir mediante holdout.

## 2. Partición definitiva

**Qué se calculó:** partición cronológica por fecha base y maduración exacta H12 ±90. Una etiqueta está disponible para entrenar solo si `FECHA_MADUREZ < inicio_evaluacion`. El dato base debe estar a partir de 2014-01-01, y su etiqueta debe ser definitiva. Corte único 2023-07-01, snapshot 2026-06-12. Maduración = fecha base + 12 meses calendario + 90 días. No se aproxima por una separación fija de 430 días.

| Partición | Filas | Regla |
|---|---:|---|
| train | 279306 | Desde 2014, madura antes de 2023-07-01 |
| test | 63083 | Desde 2023-07-01 hasta 2025-03-14, etiqueta definitiva |
| purga | 61021 | Base anterior al corte pero etiqueta definitiva madura en o después del corte |
| no_definitiva | 144159 | Desde 2014, sin etiqueta definitiva (incluye provisionales) |
| pre_2014 | 108036 | Base anterior a 2014 (prioridad sobre los demás estados) |
| Total | 655605 | Todas las filas permanecen en 08 |

La fecha máxima de train es 2022-04-01; la última fecha posible de madurez es anterior al corte. Test no se usa en fit ni transform ni se calcula su distribución de clases. Las etiquetas provisionales se conservan para auditoría/inferencia pero no constituyen verdad definitiva para entrenamiento/evaluación. No se imputa el objetivo. El comienzo de 2014 conserva el periodo ya utilizado en EDA/selección. El histórico anterior sigue alimentando las features retrospectivas calculadas en 05–07.

**Interpretación:** si se entrenara con una etiqueta cuyo resultado se conoce después de la fecha de predicción, el modelo utilizaría información futura. La purga evita esto. Los datos de prueba solo se habilitan explícitamente con `cargar_experimento(incluir_test=True)` para los dos finalistas en la etapa 15. El periodo posterior fue explorado en implementaciones antiguas del proyecto: este holdout es congelado para el protocolo actual, no un periodo históricamente virgen.

## 3. Validación cruzada

Ventana expansiva por años 2018–2021, con purga por maduración antes del primer día del año. Se conserva el orden temporal y se evita dividir observaciones de una misma fecha entre train y val. Los mismos jugadores pueden aparecer en años sucesivos: el uso real predice jugadores conocidos en fechas futuras; GroupKFold evaluaría una pregunta distinta. No usamos split aleatorio/estratificado debido a la dependencia temporal. No usamos TimeSeriesSplit por filas porque necesitamos límites calendáricos y maduración variable.

| Año de evaluación | Train | Val | Purga anterior | Última maduración train | Prevalencia val |
|---|---:|---:|---:|---|---:|
| 2018 | 68218 | 35066 | 35972 | 2017-12-30 | 19,25 % |
| 2019 | 97257 | 38731 | 41999 | 2018-12-31 | 25,56 % |
| 2020 | 129156 | 42688 | 48831 | 2019-12-31 | 23,10 % |
| 2021 | 164697 | 51395 | 55978 | 2020-12-31 | 23,33 % |

2022 es parcial dentro del entrenamiento y no se usa como fold anual adicional. Se aprovecha al ajustar el modelo final sobre train completo. Los índices se refieren al train con índice posicional restablecido; compatibles con cross_validate, GridSearchCV y RandomizedSearchCV. `09_split_manifest.csv` fija el rol de cada clave jugador-fecha; `09_cv_manifest.csv` fija los roles de train, val, purga y posterior por fold. `09_protocolo.json` registra fechas, semilla y SHA-256 de datos y manifiestos. No se recalculan particiones por modelo. El script rechaza manifiestos desalineados o hashes distintos.

**Límite metodológico:** la selección supervisada de 08 y decisiones EDA se realizaron sobre el desarrollo completo, incluyendo años de validación. Por ello CV no es una estimación independiente de toda la selección de features y puede resultar optimista. No se afirma que cada fold haya repetido esa selección. La preparación ajustable sí aprende solo del train de cada fold. El holdout actual se reserva para la comparación final; en un estudio con validación anidada se repetiría la selección dentro de cada fold.

## 4. Comprobaciones reales

| Fit de preparación | CORE salida | CORE_G2 salida |
|---|---:|---:|
| 2018 | 266 | 274 |
| 2019 | 270 | 278 |
| 2020 | 271 | 279 |
| 2021 | 275 | 283 |
| Train completo | 284 | 292 |

Cada variante tiene ocho columnas adicionales al activar G2 (4 características + 4 indicadores). El vocabulario OHE varía naturalmente con los años: la dimensionalidad de train y val sí coincide dentro de cada fold. Verificamos cada mediana contra la mediana independiente de su train, medias de escalado y varianzas de los grupos imputados, categorías contra las presentes en train, finitud de todas las filas transformadas de train/val por lotes e igualdad de los indicadores con isna original. También se comprobaron límites estrictos de madurez, disjunción y dos clases en cada train/val. No se entrenó ningún clasificador real.

## 5. Métricas

Se mantiene ROC-AUC como técnica principal (PSet1), Average Precision como complementaria por desbalance, y recall y precision para decisiones de alerta. El KPI de negocio PSet1 es reducir 50% las transacciones desfavorables (venta ≤ adquisición); no se puede demostrar con el target actual sin intervención real del club. Proponemos como proxy offline la pérdida de valor observada no alertada: `sum((V_actual - V_futuro) para Y=1 y alerta=0)`. Su complemento normalizado es cobertura monetaria = `1 - perdida_no_alertada / perdida_total_positivos`. Una falsa negativa sobre un jugador con una gran caída pesa más. Comparar contra heurística a presupuesto/tasa de alertas comparable, no asumir ahorro efectivo. Las observaciones repetidas de un jugador no equivalen a pérdidas financieras independientes. Umbral, presupuesto y costes de falsas alarmas se discutirán antes de comparar resultados de negocio; no se optimizan en test. Funciones comunes en `src/metricas.py`. La métrica de negocio se propone para aprobación, no cambia el KPI original.

## 6. Reproducibilidad

Desde raíz, con `data/processed/08_dataset_modelo.csv` exacto:

```bash
python scripts/09_pipeline_validacion.py
python -m unittest discover -s tests -v
```

El ZIP contiene los manifiestos reales, el protocolo, código y evidencia `outputs/csvs/09_*`. Datos 08/Gold y otras tablas intermedias no incluidos; regenerar o descomprimir 08. Si los datos cambian, no reutilizar silenciosamente el protocolo congelado. En próximos notebooks importar src.pipeline y src.validacion, no copiar su código.


![alt text](image-15.png)

![alt text](image-16.png)

![alt text](image-17.png)

## Cierre de etapa y estado definitivo

Protocolo congelado y respetado durante las etapas 10–15. El holdout se abrió para los dos finalistas de 14 exclusivamente en la etapa 15 del protocolo actual. La verificación posterior desde Registry reproduce esa evaluación histórica sin reentrenar. Véase [17_resultados_finales.md](17_resultados_finales.md).
