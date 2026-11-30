# 01 — Auditoría de Gold

Estado: ejecutada sobre los ocho CSV de `gold-no-ob.zip`; revisada y aprobada como base de las etapas posteriores. No se construye target, no se entrena ni se escribe en Gold. No se genera dataset en `processed/`. La fecha de extracción del snapshot no está acreditada por los CSV: las fechas de eventos y los hashes identifican el contenido, no la fecha de ingesta.

## 1. Inventario y contratos

| Tabla | Filas | Columnas | Rango de fechas de eventos/calendario |
|---|---:|---:|---|
| dim_player | 50.099 | 14 | no aplica |
| dim_club | 796 | 7 | no aplica |
| dim_competition | 65 | 10 | no aplica |
| dim_date | 13.514 | 10 | 1993-07-01 a 2030-06-30 |
| fact_player_valuation | 655.695 | 6 | 2000-01-20 a 2026-06-12 |
| fact_player_match | 1.893.351 | 17 | 2012-07-03 a 2026-06-28 |
| fact_match_event | 1.274.469 | 12 | 2006-06-09 a 2026-07-06 |
| fact_transfer | 175.130 | 8 | 1993-07-01 a 2030-06-30 |

Total: 4.063.119 filas, 84 columnas sumadas. No hay claves naturales nulas, claves duplicadas ni filas completamente duplicadas. Las claves de calendario de las cuatro facts tienen correspondencia y coinciden con las fechas de sus eventos. La fecha máxima de una tabla no implica que todas sus observaciones sean históricas ni que todos los días estén cubiertos.

Las relaciones jugador de valoraciones, apariciones y transferencias tienen cobertura completa. Las relaciones opcionales no: 92.963 valoraciones sin correspondencia de club, 92.963 sin competición y otras 6.009 con competición no catalogada (COL1); 109.654 transferencias sin correspondencia de club origen y 92.724 de destino. En eventos 128.793 PLAYER_ID no están en dim_player. No son motivo para corregir Gold: preservar hechos, usar LEFT JOIN y validar cardinalidad. La auditoría también mide relaciones opcionales de asistentes y sustitutos.

## 2. Cadencia de valoraciones

655.695 valoraciones, 41.494 jugadores, 614.201 intervalos consecutivos. Mediana 168 días; P10 81, Q1 119, Q3 199, P90 268 y P99 797. Junio y diciembre concentran 41,91 % de valoraciones. No hay una frecuencia uniforme. Existe un valor cero, ningún negativo y la mediana del valor es EUR 500.000. Las valoraciones <=100k representan 14,46 %. De 614.200 pares con denominador positivo, 31,07 % no cambia de valor. No interpolar ni definir todavía el horizonte/tolerancia: etapa 02.

## 3. Cambio de valor y fin de series

Se agrupa cada cambio consecutivo por el valor **anterior** (el denominador), no por el valor resultante. En <=100k, la mediana de la magnitud de los cambios no nulos es 100 % y el 9,74 % de los cambios no nulos son caídas >=40 % (5,60 % de todos los pares en la banda). En >5M estas cifras son 18,75 %, 1,92 % y 1,42 %. El 40 % se mantiene aquí solo como referencia descriptiva del PSet #1, no como target aprobado. La sensibilidad de los valores bajos no demuestra ruido de etiqueta ni justifica un piso automáticamente.

22.118 de 41.494 jugadores tienen su última valoración más de 12 meses antes del máximo de valoraciones. Edad mediana en su última valoración: 28,64 años frente a 25,97; valor mediano EUR 175.000 frente a 550.000. Se incluyen cortes de 6/12/18/24 meses para describir interrupciones, sin inferir retiro, ausencia de club ni etiquetas negativas. Analizar censura del target en etapas 02/03.

## 4. Cobertura deportiva

La primera aparición se registra el 2012-07-03. De 31 competiciones clasificadas como domestic_league, 14 tienen apariciones: BE1, DK1, ES1, FR1, GB1, GR1, IT1, L1, NL1, PO1, RU1, SC1, TR1, UKR1. Hay también copas y otras competiciones. La cobertura de eventos de partido es distinta de la de apariciones.

La auditoría busca para cada valoración la última aparición del mismo jugador estrictamente anterior y a <=365 días. Entre 2014 y 2026 (años completos de inicio de ventana, salvo el último año parcial), 217.858/547.647 valoraciones tienen al menos una aparición registrada (39,78 %). En 2022 es 30,72 %, en 2023 33,33 % y en 2025 45,11 %. Esto no equivale a cobertura completa ni a disponibilidad real del jugador. Una liga sin apariciones directas puede contener jugadores con historial en otras ligas. La ventana de 365 días es descriptiva y no congela la ingeniería ni la fecha de inicio. Si se exigiera una ventana de 365 días posterior al primer registro global, el primer corte posible sería 2013-07-03, sin garantizar cobertura individual.

## 5. Admisibilidad temporal y dominios

| Evidencia | Consecuencia propuesta |
|---|---|
| Contratos: 18.530 nulos (36,99 %), vencimientos 2023-01-01 a 2035-06-30 | No usar como historial contractual: snapshot sin versionado histórico. |
| Altura: 8,69 % nulo, mínimo 17 cm, 13 valores <100 cm | Estudiar validez en OBT; no imputar ni alterar Gold ahora. |
| Pie y subposición: 11,73 % y 1,16 % nulos | Considerar ausencias y naturaleza de snapshot. |
| Titularidad y capitanía: 137.013 nulos cada una (7,24 %) | No convertir automáticamente a falso. |
| Transfer fee: 35,13 % nulo, 96.063 ceros | Distinguir importe desconocido de cero. |
| Transferencias: 3.327 fechas posteriores a última valoración y 3.322 posteriores a última aparición; máximo 2030-06-30 | Filtrar históricamente por fecha de evento; fecha de publicación no disponible. No asumir que todas son errores o anuncios. |
| Destino 515: 3.784 movimientos sin catálogo de club | Preservar el código; significado no verificado por los CSV. |
| MINUTE=-1 en 17.575 eventos | Conservar estado especial de Silver; no tratar como minuto ordinario. |
| Valor actual cero en una valoración | No calcular cambios relativos con denominador cero; documentar elegibilidad en etapa 04. |

Fecha de nacimiento se puede usar para calcular edad en el corte; posición, nacionalidad, altura y pie son atributos de snapshot, no se garantiza que reflejen todas las fechas históricas. La auditoría no demuestra ausencia total de leakage: falta definir cada feature, su fuente y disponibilidad histórica. No existe timestamp de publicación para verificar revisiones retrospectivas.

## 6. Relación con scripts anteriores

Los `01_auditoria_gold.py` de H12_U40 y H18_U30 son idénticos byte a byte. Se conserva su flujo de inventario, cadencia, cambios, última valoración, cobertura y riesgos. Se añade perfil por columna, huellas SHA-256, claves, cardinalidades y cobertura anual. Se corrige el agrupamiento por valor resultante, denominador del cambio nulo y medición de cobertura usando cualquier aparición en todo el snapshot. Los scripts de laboratorio `generar_dataset_modelo_gold.py` y `explorar_final.py` motivan separar ausencia de registros de cero real. Las búsquedas de valor futuro de `analizar_valuaciones_horizonte.py` y las etiquetas de `create_targets.py` corresponden a etapas posteriores. Los scripts de features/modelos/LLM no se reutilizan en una auditoría descriptiva.

## 7. Reproducción y salidas

`python scripts/01_auditoria_gold.py` desde la raíz. Ver README. `01_resumen_tablas.csv` incluye SHA-256 de los ocho archivos; `01_columnas.csv`, `01_relaciones.csv`, `01_dominios.csv`, `01_categorias.csv` y `01_cobertura_anual.csv` contienen el perfil; las siete tablas restantes y las dos figuras documentan valoraciones, cobertura y riesgos. Tipos de columnas son tipos inferidos por pandas en CSV, no tipos SQL. Nulos siguen la interpretación por defecto de pandas.

El perfil utiliza el snapshot completo de manera descriptiva, sin etiquetas supervisadas ni entrenamiento. No decide todavía el corte de test ni la población final. La fase 06 realizará el EDA formal (IQR, Z-score y relaciones con target) sobre datos de desarrollo.


Se necesitará revisar qué datos finalmente usar para que podamos aprovechara al máximo los datos que sí hay:

![alt text](image.png)

También se deja para luego el tratamiento que se le dará a los nulos porque muchas columnas no son tan cruciales como otras como para elegir descarte o imputación:

![alt text](image-1.png)


Estos valores serán considerados como atípicos más tarde 
| Columna	| Evidencia|
|--|--|
|HEIGHT_IN_CM | Mínimo de 17 cm; 13 jugadores tienen alturas inferiores a 100 cm.|
|MINUTES_PLAYED	| Rango de 0 a 148 minutos.|
|MARKET_VALUE_IN_EUR | Una valoración de cero euros.|
|TRANSFER_FEE |	96.063 valores cero, además de un 35,13 % de nulos.|
|MINUTE	| 17.575 eventos con valor −1.|
|IS_STARTER	| 137.013 valores nulos.|
|IS_CAPTAIN	| 137.013 valores nulos.|

## Cierre de etapa y estado definitivo

Gold permanece intacto. Las anomalías y nulos se trataron en 06–09; véanse [06_eda.md](06_eda.md), [08_seleccion_features.md](08_seleccion_features.md) y [09_pipeline_validacion.md](09_pipeline_validacion.md).
