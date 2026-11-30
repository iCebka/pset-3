# 08 — Selección de características

Entrada: `07_dataset_features.csv`. Salida: `08_dataset_modelo.csv` (655,605 filas × 68 columnas): 49 predictores principales, 4 opcionales y 15 campos auxiliares. Se conservan las 501,453 etiquetas disponibles, incluidas provisionales, y las filas sin etiqueta. No se asignan particiones ni se eliminan filas. Gold y 07 permanecen intactos.

## Cálculo, evidencia, interpretación y decisión

Pearson y Spearman por pares válidos; V de Cramér corregido por sesgo para nominales; cobertura, cardinalidad, jugadores representados, ceros, cobertura anual y prevalencia con/sin dato. Cohorte: 279,306 observaciones maduras etiquetadas desde 2014-01-01 con `FECHA_MADUREZ < 2023-07-01` (61,401 positivas, 30,611 jugadores). No se usa el target del periodo reservado para elegir features. Cobertura del histórico completo de salida: solo estructural.

| Qué calculamos | Qué obtuvimos | Qué implica | Decisión aprobada |
|---|---|---|---|
| Asociación ≥0,10 y cobertura ≥80% | G1: 65 | Señal marginal y datos disponibles | Conservar salvo redundancias aprobadas; país de nacimiento y competición incluidos. |
| Asociación ≥0,10 y cobertura <80% | G2: 22 | Señal con información incompleta | abs(Spearman)>0,20 y cobertura ≥70%; tras redundancias quedan 4 opcionales. |
| Asociación débil/indeterminada y cobertura <80% | G3: 73 | Menor evidencia marginal | Excluir salvo goles 180/365D por explicabilidad; imputar 0. |
| Asociación débil/indeterminada y cobertura ≥80% | G4: 37 | Disponibilidad pero señal débil | Seis excepciones aprobadas: contexto de club/liga y sustituciones por lesión. |
| Disponibilidad histórica no certificada | 17 condicionadas | Riesgo de usar snapshot futuro | Excluir. País de nacimiento se admite como atributo estable; competición es la registrada en la valoración. |
| Valor original vs log1p | Asimetría 8.23 → 0.50 | Preserva el orden, comprime extremos válidos | Conservar log1p de valores y log-retornos; no duplicarlos. Edad y edad² se mantienen para modelos lineales. |
| Redundancias | 28 retiradas de X | Coincidencias exactas en desarrollo o asociaciones altas | Eliminar según acuerdos, no automáticamente por correlación. |

La asociación marginal no demuestra utilidad incremental. Los umbrales son criterios de cribado, no significancia estadística. El manifiesto congelado prevalece sobre una eventual reclasificación en otro snapshot.

## Lista completa de predictores

Cobertura y asociación antes de imputar. V = V de Cramér. Se mantienen los NULL en la salida de 08; los tratamientos se aplicarán en 09.

### G1 (41)

| Feature | Asociación | Cobertura | Grupo pipeline | Tratamiento | Tag |
|---|---:|---:|---|---|---|
| `N_VALORACIONES_HIST` | +0.3013 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `ANIOS_EN_SERIE` | +0.2973 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `EDAD` | +0.2954 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `EDAD_CUADRADA` | +0.2954 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `DRAWDOWN` | +0.2808 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `MESES_DESDE_PICO` | +0.2649 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `LOG_VALOR_PICO_HISTORICO_EUR` | +0.2541 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `RACHA_VALOR` | -0.2417 | 94.99% | numericas_cero | constante_0 | CORE |
| `LOG_RET_6M` | -0.2377 | 82.72% | numericas_mediana | mediana_train + indicador_ausencia_previo | CORE |
| `LOG_RET_ULTIMA` | -0.2354 | 94.99% | numericas_mediana | mediana_train + indicador_ausencia_previo | CORE |
| `LOG_VALOR_ANTERIOR_EUR` | +0.1936 | 94.99% | numericas_mediana | mediana_train + indicador_ausencia_previo | CORE |
| `LOG_VALOR_PREVIO_6M_EUR` | +0.1908 | 82.72% | numericas_mediana | mediana_train + indicador_ausencia_previo | CORE |
| `TIENE_TRANSFER_HIST` | -0.1802 | 100.00% | ya_listas | passthrough | CORE |
| `LOG_MARKET_VALUE_IN_EUR` | +0.1672 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `N_TRANSFER_730D` | -0.1609 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `N_VALORACIONES_730D` | +0.1595 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `COUNTRY_OF_BIRTH` | 0.1515 (V) | 97.33% | categoricas | constante_DESCONOCIDO + one_hot_train | CORE |
| `CLUB_N_JUGADORES_VALORADOS` | +0.1512 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `VALOR_REL_LIGA_MEDIANO` | +0.1470 | 86.93% | numericas_mediana | mediana_train + indicador_ausencia_previo | CORE |
| `COMPETITION_ID` | 0.1452 (V) | 86.93% | categoricas | constante_DESCONOCIDO + one_hot_train | CORE |
| `VALOR_REL_CLUB_MEDIANO` | +0.1451 | 97.62% | numericas_mediana | mediana_train + indicador_ausencia_previo | CORE |
| `PARTIDOS_REGISTRADOS_365D` | +0.1442 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `N_CLUBES_DESTINO_HIST` | -0.1423 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `N_TRANSFER_HIST` | -0.1413 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `TIENE_PARTIDOS_365D` | +0.1408 | 100.00% | ya_listas | passthrough | CORE |
| `N_PARTIDOS_CON_EVENTOS_365D` | +0.1384 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `SUST_SALIDA_365D` | +0.1350 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `N_SUST_MOTIVO_CONOCIDO_365D` | +0.1326 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `SUST_LESION_730D` | +0.1303 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `CLUB_PARTIDOS_365D` | +0.1279 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `N_TRANSFER_365D` | -0.1258 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `LIGA_N_JUGADORES_VALORADOS` | +0.1229 | 86.93% | numericas_mediana | mediana_train + indicador_ausencia_previo | CORE |
| `SUST_TACTICA_365D` | +0.1208 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `TIENE_EVENTOS_365D` | +0.1184 | 100.00% | ya_listas | passthrough | CORE |
| `TIENE_PARTIDOS_180D` | +0.1176 | 100.00% | ya_listas | passthrough | CORE |
| `SUST_ENTRADA_365D` | +0.1144 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `PARTIDOS_REGISTRADOS_180D` | +0.1115 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `N_TRANSFER_SIN_COSTO_HIST` | -0.1059 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `N_TRANSFER_FEE_CONOCIDO_730D` | -0.1036 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `N_TRANSFER_FEE_CONOCIDO_HIST` | -0.1027 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `N_VALORACIONES_365D` | +0.1007 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |

### G2 (4)

| Feature | Asociación | Cobertura | Grupo pipeline | Tratamiento | Tag |
|---|---:|---:|---|---|---|
| `LOG_RET_12M` | -0.2245 | 78.66% | numericas_mediana | mediana_train + indicador_ausencia_previo | G2_OPCIONAL |
| `LOG_RET_18M` | -0.2126 | 71.50% | numericas_mediana | mediana_train + indicador_ausencia_previo | G2_OPCIONAL |
| `LOG_VALOR_PREVIO_18M_EUR` | +0.2084 | 71.50% | numericas_mediana | mediana_train + indicador_ausencia_previo | G2_OPCIONAL |
| `LOG_VALOR_PREVIO_12M_EUR` | +0.2016 | 78.66% | numericas_mediana | mediana_train + indicador_ausencia_previo | G2_OPCIONAL |

### G3 (2)

| Feature | Asociación | Cobertura | Grupo pipeline | Tratamiento | Tag |
|---|---:|---:|---|---|---|
| `GOLES_180D` | -0.0331 | 37.70% | numericas_cero | constante_0 | CORE |
| `GOLES_365D` | +0.0047 | 43.50% | numericas_cero | constante_0 | CORE |

### G4 (6)

| Feature | Asociación | Cobertura | Grupo pipeline | Tratamiento | Tag |
|---|---:|---:|---|---|---|
| `VALOR_REL_CLUB_MEDIO` | +0.0966 | 97.62% | numericas_mediana | mediana_train + indicador_ausencia_previo | CORE |
| `SUST_LESION_365D` | +0.0929 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `CLUB_VALOR_MEDIO_EUR` | +0.0789 | 97.62% | numericas_mediana | mediana_train + indicador_ausencia_previo | CORE |
| `SUST_LESION_180D` | +0.0616 | 100.00% | numericas_completas | sin_imputacion; escalado_train_segun_modelo | CORE |
| `CLUB_VALOR_MEDIANO_EUR` | +0.0339 | 97.62% | numericas_mediana | mediana_train + indicador_ausencia_previo | CORE |
| `LIGA_VALOR_MEDIANO_EUR` | -0.0202 | 86.93% | numericas_mediana | mediana_train + indicador_ausencia_previo | CORE |

## Redundancias aprobadas

| Retirada de X | Referencia | Spearman | Igualdad desarrollo | Igualdad histórico | Motivo |
|---|---|---:|---:|---:|---|
| `MARKET_VALUE_IN_EUR` | `LOG_MARKET_VALUE_IN_EUR` | 1.000000 | 0.00% | 0.00% | representacion_logaritmica |
| `VALOR_ANTERIOR_EUR` | `LOG_VALOR_ANTERIOR_EUR` | 1.000000 | 5.01% | 6.33% | representacion_logaritmica |
| `VALOR_PREVIO_6M_EUR` | `LOG_VALOR_PREVIO_6M_EUR` | 1.000000 | 17.28% | 19.07% | representacion_logaritmica |
| `VALOR_PREVIO_12M_EUR` | `LOG_VALOR_PREVIO_12M_EUR` | 1.000000 | 21.34% | 23.86% | representacion_logaritmica |
| `VALOR_PREVIO_18M_EUR` | `LOG_VALOR_PREVIO_18M_EUR` | 1.000000 | 28.50% | 30.17% | representacion_logaritmica |
| `VALOR_PICO_HISTORICO_EUR` | `LOG_VALOR_PICO_HISTORICO_EUR` | 1.000000 | 0.00% | 0.00% | representacion_logaritmica |
| `N_EVENTOS_365D` | `N_PARTIDOS_CON_EVENTOS_365D` | 0.998248 | 65.73% | 69.50% | alta_correlacion_aprobada |
| `RET_ULTIMA` | `LOG_RET_ULTIMA` | 0.999885 | 36.40% | 35.43% | representacion_logaritmica |
| `RET_6M` | `LOG_RET_6M` | 0.999894 | 42.31% | 41.94% | representacion_logaritmica |
| `RET_12M` | `LOG_RET_12M` | 0.999912 | 34.11% | 35.69% | representacion_logaritmica |
| `RET_18M` | `LOG_RET_18M` | 0.999933 | 36.32% | 37.55% | representacion_logaritmica |
| `VALOR_REL_LIGA_MEDIO` | `VALOR_REL_LIGA_MEDIANO` | 0.937820 | 13.07% | 14.20% | alta_correlacion_aprobada |
| `N_MINUTOS_VALIDOS_180D` | `PARTIDOS_REGISTRADOS_180D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `N_GOLES_VALIDOS_180D` | `PARTIDOS_REGISTRADOS_180D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `N_ASISTENCIAS_VALIDOS_180D` | `PARTIDOS_REGISTRADOS_180D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `N_TITULARIDAD_VALIDOS_180D` | `PARTIDOS_REGISTRADOS_180D` | 0.999488 | 99.21% | 97.66% | alta_correlacion_aprobada |
| `N_CAPITANIA_VALIDOS_180D` | `N_TITULARIDAD_VALIDOS_180D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `N_AMARILLAS_VALIDOS_180D` | `PARTIDOS_REGISTRADOS_180D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `N_ROJAS_VALIDOS_180D` | `PARTIDOS_REGISTRADOS_180D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `N_MINUTOS_VALIDOS_365D` | `PARTIDOS_REGISTRADOS_365D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `N_GOLES_VALIDOS_365D` | `PARTIDOS_REGISTRADOS_365D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `N_ASISTENCIAS_VALIDOS_365D` | `PARTIDOS_REGISTRADOS_365D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `N_TITULARIDAD_VALIDOS_365D` | `PARTIDOS_REGISTRADOS_365D` | 0.996161 | 97.22% | 96.44% | alta_correlacion_aprobada |
| `N_CAPITANIA_VALIDOS_365D` | `N_TITULARIDAD_VALIDOS_365D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `N_AMARILLAS_VALIDOS_365D` | `PARTIDOS_REGISTRADOS_365D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `N_ROJAS_VALIDOS_365D` | `PARTIDOS_REGISTRADOS_365D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `TIENE_MINUTOS_180D` | `TIENE_PARTIDOS_180D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |
| `TIENE_MINUTOS_365D` | `TIENE_PARTIDOS_365D` | 1.000000 | 100.00% | 100.00% | duplicidad_exacta_desarrollo |

Las 14 duplicidades exactas de desarrollo mantienen igualdad del 100% en este histórico completo. La igualdad incluye NULL/NULL; Spearman usa pares conocidos. No implica equivalencia semántica en snapshots futuros. `MARKET_VALUE_IN_EUR` se retira de X pero se conserva para métricas económicas. Los conteos de capitanía apuntan a titularidad válida, que también se retira. Los horizontes históricos, clubes de destino y transferencias, drawdown y meses desde pico se mantienen cuando fueron aprobados: describen fenómenos distintos.

## Contrato para etapa 09 (sin fit en 08)

| Grupo | CORE | CORE + G2 | Tratamiento en 09 |
|---|---:|---:|---|
| `numericas_completas` | 29 | 29 | Sin nulos en el snapshot; escalar según familia, fit solo train; revisar nulos inesperados. |
| `numericas_mediana` | 11 | 15 | Mediana train + indicador isna antes de imputar; escalado según familia. |
| `numericas_cero` | 3 | 3 | SimpleImputer(strategy="constant", fill_value=0); escalado según familia. |
| `categoricas` | 2 | 2 | SimpleImputer(strategy="constant", fill_value="DESCONOCIDO") + OneHotEncoder(handle_unknown="ignore"), fit solo train. |
| `ya_listas` | 4 | 4 | Binarias, passthrough. |

Activar G2 **antes** de construir el ColumnTransformer. Las cuatro columnas conservan sus nulos y el tag `G2_OPCIONAL`; desactivar el grupo excluye también sus indicadores de ausencia. Comparar CORE y CORE+G2 con las mismas filas, CV temporal, modelo e hiperparámetros. Registrar `feature_set=CORE` o `CORE_G2` en MLflow. No usar test para elegir.

Obtener indicadores antes de imputar (por ejemplo `MissingIndicator(features="all")` para estabilidad por fold). Son 11 en CORE y 15 con G2 antes de una posible reducción de máscaras redundantes. Medianas por feature pueden crear combinaciones de retornos y valores no coherentes; son sustitutos estadísticos, no valoraciones observadas. No imputar objetivo. Goles: 0 imputado significa cero goles registrados, no necesariamente reales; preservar TIENE_PARTIDOS_180D/365D. Racha: 0 indica ausencia de racha observable cuando falta el dato. País/competición: desconocido, no moda. No se aprende ninguna mediana, escalado ni vocabulario en 08.

### Simulación de constantes (no modifica la salida)

| Feature | Cobertura original | Spearman original | Spearman con cero | Cobertura simulada |
|---|---:|---:|---:|---:|
| `RACHA_VALOR` | 94.99% | -0.2417 | -0.2377 | 100% |
| `GOLES_180D` | 37.70% | -0.0331 | +0.0502 | 100% |
| `GOLES_365D` | 43.50% | +0.0047 | +0.0886 | 100% |

## Reproducción

```python
from src.seleccion import columnas_X, columnas_pipeline, indicadores_ausencia
INCLUIR_G2 = False
X = datos[columnas_X(INCLUIR_G2)]
grupos = columnas_pipeline(INCLUIR_G2)
# ajustar el pipeline exclusivamente en train en etapa 09
```

- `docs/08_decisiones_columnas.csv`: manifiesto congelado de las 243 columnas, roles, tags, tratamientos y motivos.
- `outputs/csvs/08_diccionario_seleccion.csv`: manifiesto con evidencia recalculada; `08_features_seleccionadas.csv`: 53 candidatas; `08_clasificacion_recalculada.csv`: 214 evaluadas; `08_redundancias_aprobadas.csv`: 28 pares. Los CSV de propuesta conservan las revisiones históricas.
- `src/seleccion.py`: listas explícitas y funciones. `METADATOS` y `SOLO_BASELINE` nunca entran a X. Los dos campos MINUTOS_180D y MINUTOS_180D_ANTERIORES se retienen exclusivamente para la heurística de negocio; fechas, madurez, estados, target y valor futuro solo para auditoría/validación.
- `python scripts/08_seleccion_features.py` desde la raíz después de 07. El dataset conserva los nulos, incluso los de imputación constante, para aplicar idéntica preparación en entrenamiento e inferencia en 09. No hay modelos, particiones ni imputación efectiva todavía.

## Cierre de etapa y estado definitivo

CORE y CORE_G2 se evaluaron con idénticas filas y folds. El efecto de G2 fue marginal en tuning; los dos finalistas seleccionados usan CORE. La selección sobre todo desarrollo puede introducir optimismo en la CV. Véanse etapas 09, 13 y 14.
