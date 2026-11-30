# 06 — Exploración de la OBT base

H12_U30, tolerancia ±90 días. Se analiza el snapshot de la etapa 05 sin modificarlo. Los hallazgos siguientes corresponden al diagnóstico **anterior a la depuración**; al final se materializa una copia filtrada y se reportan sus conteos y nulos actualizados.

| Población | Filas | Jugadores | Uso |
|---|---:|---:|---|
| OBT completa (135 columnas) | 655.694 | 41.494 | Perfil estructural: tipos, nulos, cardinalidad, claves |
| Desarrollo | 327.641 | 33.327 | Descriptivos, cobertura y atípicos |
| Desarrollo etiquetado | 279.316 | 30.614 | Prevalencia, asociaciones y segmentación |

Desarrollo: fecha base desde 2014-01-01 y madurez estrictamente anterior a 2023-07-01. Última fecha base observada: 2022-04-01; 2022 es parcial. Las 48.325 filas de desarrollo sin etiqueta no entran en análisis con el target. No se incluyen etiquetas provisionales en las asociaciones. No se asigna el split final; parte del periodo reciente fue consultada en experimentos históricos previos.

Los resultados siguientes se refieren a filas jugador-fecha, no a jugadores únicos. Cada hallazgo separa el cálculo, su interpretación y la acción propuesta, con propuestas pendientes de validación predictiva, salvo las exclusiones de dominio aprobadas.

## Métodos y evidencia reproducible

- **Perfil y descriptivos:** dimensiones, tipos, cardinalidad, duplicados, nulos, cuantiles, media, desviación, asimetría, moda y ceros. Nulos por año, liga, posición y clase. Clave jugador-fecha sin nulos ni duplicados.
- **Atípicos:** `IQR = Q3 − Q1`; fuera de `[Q1 − 1,5 IQR, Q3 + 1,5 IQR]`. Z-score `z = (x − μ)/σ`, desviación poblacional, `|z| ≥ 3`. Se identifican columnas constantes, vacías e IQR cero; no se aplican filtros estadísticos automáticos.
- **Asociaciones:** Pearson y Spearman sobre pares completos de 96 variables numéricas admisibles; se guarda el tamaño de cada intersección. Excluimos identificadores como magnitudes, fechas, mes/año, target y metadatos futuros de las matrices entre características. Las correlaciones sin variación son NA. Se calculan asociaciones anuales y concordancia de signos. En categóricas: prevalencia, tamaño, jugadores distintos y V de Cramér descriptiva (no corregida por cardinalidad).
- **Segmentación:** edad, valor, minutos, ligas, posiciones, nacionalidad, mes y combinaciones edad×posición, edad×retorno y liga×año. Los ratios y retornos son exploratorios, no nuevas columnas; sus bandas se fijan antes de consultar el target. Los intervalos exactos y tamaños están en los CSV; las figuras omiten grupos con n<100 solo por legibilidad. No se hacen inferencias iid sobre filas repetidas por jugador.

## Hallazgos y acciones propuestas

### H01 — Desbalance de clases

**Qué calculamos:** 61.401 positivos de 279.316 filas etiquetadas (21,98%); 217.915 negativos (78,02%).

**Qué implica:** predecir siempre 0 daría 78,02% de accuracy, pero detectaría cero depreciaciones. Accuracy por sí sola no mide la utilidad del sistema.

**Qué proponemos:** conservar inicialmente la distribución natural; comparar entrenamiento sin ponderación y con ponderación de clases, usando AP, recall, precision y ROC-AUC. Considerar remuestreo solo si resulta necesario, dentro de los folds de entrenamiento; no alterar la distribución de evaluación.

### H02 — Relación no lineal con la edad

**Qué calculamos:** prevalencia de depreciación por grupo de edad.

| Edad (años) | 18–21 | 24–27 | 27–30 | 30–33 | 33–36 | ≥36 |
|---|---:|---:|---:|---:|---:|---:|
| Prevalencia | 9,08% | 18,77% | 27,75% | 46,37% | 55,77% | 42,08% |

**Qué implica:** el riesgo observado no crece de forma uniforme con la edad y disminuye en el último grupo. No es un error de datos; una regresión logística con edad como único término lineal no puede representar por sí sola ese cambio de dirección. Los árboles pueden capturar relaciones no lineales.

**Qué proponemos:** conservar `EDAD`, probar `EDAD²` junto con la edad original y estudiar interacciones con posición. Validar su aporte; no asumir que la relación observada sea causal.

### H03 — Trayectoria económica

**Qué calculamos:** cambio relativo del valor durante aproximadamente los 12 meses anteriores, `r = (V_actual − V_previo_12m) / V_previo_12m`, con denominador positivo. Prevalencia futura por tramo:

| Cambio histórico | Prevalencia futura |
|---|---:|
| Caída >30% | 40,32% |
| Caída 10–30% | 32,63% |
| Caída 0–10% | 29,03% |
| Entre 0 y +10% | 21,78% |
| Incremento 10–30% | 18,98% |
| Incremento ≥30% | 14,80% |

**Qué implica:** dos jugadores que hoy valen lo mismo pueden presentar riesgos distintos si uno viene perdiendo valor y otro ganándolo. La trayectoria histórica contiene información que el valor actual por sí solo no expresa.

**Qué proponemos:** construir retornos de 6, 12 y 18 meses y drawdown (`1 − V_actual / V_pico_histórico`) en 07, conservando nulos cuando no se puedan calcular.

### H04 — Cobertura deportiva desigual

**Qué calculamos:** proporción de filas con minutos conocidos en los 365 días anteriores, por liga. En desarrollo hay información para 134.755 de 327.641 filas (41,13%). Inglaterra: 61,45%; España: 53,14%; Brasil: 10,35%; MLS: 8,35%; Argentina: 4,63%. Entre las filas etiquetadas, la prevalencia es 28,63% con minutos conocidos (121.493 filas) y 16,86% sin ellos (157.823).

**Qué implica:** Gold no recoge todos los partidos de todas las ligas y jugadores. No tener minutos registrados no demuestra que el jugador no haya jugado. La diferencia de prevalencia puede reflejar también diferencias de liga, edad u otras variables.

**Qué proponemos:** conservar los jugadores, distinguir nulos de ceros, crear indicadores de disponibilidad en 07 y evaluar posteriormente el rendimiento por liga y cobertura.

### H05 — Evolución de la participación

**Qué calculamos:** `r = (minutos_recientes − minutos_anteriores) / minutos_anteriores`, comparando dos ventanas consecutivas de 180 días con información conocida y denominador positivo. La prevalencia es 35,84% para una caída superior a un tercio (23.184 filas) y 26,48% para un aumento de al menos un tercio (35.829 filas).

**Qué implica:** dos jugadores con 2.400 minutos acumulados pueden tener evoluciones opuestas: 1.800→600 y 600→1.800. La suma no distingue la pérdida de participación del aumento. La caída observada se asocia con mayor prevalencia futura, sin demostrar causalidad ni cobertura completa.

**Qué proponemos:** construir variaciones de minutos y partidos entre ventanas iguales de 180 y 365 días; contrastarlas con la heurística de negocio. No dividir por cero ni sustituir ventanas desconocidas por cero.

### H06 — Asimetría económica y anomalías de dominio

**Qué calculamos:** cuartiles, media, mediana, extremos y atípicos por IQR y Z-score. Los porcentajes se refieren a valores conocidos de cada columna.

| Variable | Mediana | IQR: % atípicos | Z-score: % atípicos |
|---|---:|---:|---:|
| Valor de mercado | 450.000 € | 14,31% | 1,78% |
| Edad | 24,77 años | 0,20% | 0,15% |
| Altura | 183 cm | 0,45% | 0,12% |
| Minutos 365D | 1.155 | 0,09% | 0,19% |
| Máximo fee histórico | 0 € | 16,31% | 2,05% |

El valor de mercado tiene media 2,11 M€, máximo 200 M€ y asimetría 8,78. Hay 13 filas de tres jugadores con altura inferior a 100 cm (mínimo 18 cm en desarrollo). Quince variables tienen IQR igual a cero.

**Qué implica:** los valores económicos elevados pueden ser válidos aunque estén lejos de la mayoría. Una altura de 18 cm, en cambio, es una anomalía física. Los métodos estadísticos no distinguen por sí solos ambos casos.

**Decisión y propuesta:** conservar los extremos económicos; evaluar `log(1 + x)` para reducir la asimetría y aplicar las exclusiones de dominio aprobadas que se detallan al final. No eliminar automáticamente las filas marcadas por IQR o Z-score.

### H07 — Valor relativo al club

**Qué calculamos:** `R = V_actual / mediana_valor_compañeros`, excluyendo al propio jugador y usando valoraciones retrospectivas del club. Denominador positivo. Prevalencia por rango:

| R | ≤0,5 | 0,5–1 | 1–2 | 2–5 | >5 |
|---|---:|---:|---:|---:|---:|
| Prevalencia | 14,62% | 19,42% | 22,68% | 29,08% | 32,03% |

**Qué implica:** un jugador de 5 M€ puede ser la estrella económica de un club pequeño o un jugador de valor bajo dentro de un club grande. Su posición económica relativa presenta una asociación con el target; esto no demuestra que ser más valioso cause depreciación.

**Qué proponemos:** crear ratios respecto a la mediana del club y de la liga en 07; evaluar si añaden información al valor absoluto. La evidencia mostrada corresponde al club; el ratio de liga es una hipótesis adicional.

### H08 — Cambios temporales

**Qué calculamos:** prevalencia y disponibilidad de minutos por año de la fecha base. La prevalencia pasa de 19,25% en 2018 a 25,56% en 2019; en 2022 es 26,20% (año parcial). La cobertura de minutos en desarrollo pasa de 55,27% en 2014 a 35,75% en 2021.

**Qué implica:** la población y la información disponible varían entre periodos. Una partición aleatoria puede ocultar el reto de predecir observaciones futuras y permitir que las etiquetas de entrenamiento usen información posterior al inicio de evaluación.

**Qué proponemos:** validación cronológica, con purga por madurez de etiquetas, y evaluación por periodos. Examinar estacionalidad por mes; no asumir que toda variación anual sea un cambio estructural.

### H09 — Asociación individual y redundancia

**Qué calculamos:** correlación de cada variable numérica con el target (marginal: sin considerar las otras variables) y correlación entre pares de características. Spearman es principal por la asimetría y las relaciones monótonas; Pearson describe asociación lineal (punto-biserial con target binario).

| Variable | Pearson | Spearman | Pares válidos |
|---|---:|---:|---:|
| Número histórico de valoraciones | 0,314 | 0,301 | 279.316 |
| Edad | 0,308 | 0,295 | 279.316 |
| Valor pico histórico | 0,111 | 0,254 | 279.316 |
| Valor previo 18M | 0,077 | 0,208 | 199.693 |
| Valor actual | 0,031 | 0,167 | 279.316 |

Entre características: máximo y suma de fees históricos (Spearman 0,999), valor anterior y valor previo 6M (0,990), minutos y titularidades 365D (0,987), partidos registrados y jugados 365D (1,000).

**Qué implica:** edad e historial tienen asociaciones individuales destacadas, pero no demuestran causalidad ni importancia predictiva. El número de valoraciones puede reflejar edad, antigüedad o cobertura. Las correlaciones altas entre variables sugieren información repetida, aunque sus nulos pueden diferir. Una correlación baja no descarta relaciones no monótonas ni interacciones.

**Qué proponemos:** revisar redundancias y aporte conjunto en 08, mediante cobertura, interpretabilidad y validación predictiva dentro de entrenamiento. No descartar por un umbral de correlación marginal.

### H10 — Columnas sin información útil en desarrollo

**Qué calculamos:** nulos y cardinalidad. `MINUTOS_SELECCION_180D` y `MINUTOS_SELECCION_365D` tienen 100% de nulos; los dos conteos de partidos de selección son constantes entre valores conocidos.

**Qué implica:** los minutos de selección no permiten diferenciar observaciones de desarrollo; los conteos no aportan variación entre casos conocidos (la ausencia sí puede ser informativa).

**Qué proponemos:** marcar las dos columnas de minutos totalmente nulas como candidatas a exclusión en 08; para los conteos constantes, examinar si la disponibilidad aporta información. No eliminar columnas todavía.

## Depuración de anomalías de dominio — decisiones aprobadas

**Qué calculamos:** filas que incumplen reglas de dominio en toda la OBT. Se interpreta la aprobación de anomalías de edad como el intervalo operativo inclusivo de 15 a 45 años, utilizado como referencia en la auditoría. Esto excluye también edades plausibles próximas a los límites; es una regla de elegibilidad, no una prueba de error de origen.

| Regla de exclusión por fila | OBT completa |
|---|---:|
| Altura registrada <100 cm | 74 (11 jugadores) |
| Edad <15 o >45 años | 15 (14 jugadores) |
| Ambas reglas | 0 |
| Total de filas excluidas | 89 (25 jugadores) |

**Qué hacemos:** excluir la fila completa cuando se cumple una de las dos reglas, no eliminar al jugador entero por una edad histórica fuera de rango. Los nulos no se consideran anomalías por estas reglas. Se conservan los extremos económicos y deportivos válidos, los fees cero y el resto de columnas. Gold y `05_dataset_base.csv` permanecen intactos; `06_dataset_depurado.csv` conserva las 135 columnas y es la entrada de 07.

| Población | Antes | Excluidas | Después |
|---|---:|---:|---:|
| OBT completa | 655.694 | 89 | 655.605 |
| Desarrollo | 327.641 | 14 | 327.627 |
| Desarrollo etiquetado | 279.316 | 10 | 279.306 |

En desarrollo etiquetado se conservan los 61.401 positivos y quedan 217.905 negativos (prevalencia 21,9834%). No se ha recalculado la matriz completa de correlaciones sobre la copia depurada: el diagnóstico original se conserva como evidencia previa; los conteos y nulos posteriores se publican separadamente. La selección de 08 deberá operar sobre los datos depurados.

### Eventos con `MINUTE = -1`

**Qué calculamos:** frecuencia del estado especial en `fact_match_event` de Gold.

| Tipo de evento | Registros con −1 |
|---|---:|
| Tandas de penaltis | 13.574 |
| Tarjetas | 3.784 |
| Goles | 118 |
| Sustituciones | 99 |
| Total | 17.575 de 1.274.469 (1,38%) |

**Qué implica y decisión:** no es un caso aislado; todas las tandas registradas tienen −1. Se conserva este estado especial, no se interpreta como un minuto cronológico real. `MINUTE` no es una columna de la OBT ni interviene en sus agregaciones actuales.

### Nulos después de la depuración (desarrollo)

| Columna | Nulos | Propuesta para 07–09 |
|---|---:|---|
| Altura | 1,52% | Evaluar mediana aprendida en train; no confundir nulo con altura inválida. |
| Pie dominante | 2,73% | Evaluar categoría desconocida o exclusión. |
| Subposición | 0,14% | Evaluar categoría desconocida. |
| Valor previo 12M | 24,10% | Mantener desconocido; retorno nulo si falta el denominador. |
| Minutos 365D | 58,87% | Mantener ausencia diferenciada de cero; indicador de cobertura. |
| Titularidades / capitanías 365D | 59,16% cada una | Evaluar tasas sobre registros válidos e indicadores. |
| Último precio de transferencia | 70,91% | Mantener desconocido distinto de transferencia sin costo. |
| Minutos de selección 180D/365D | 100% | Candidatas a exclusión en 08, sin imputar una constante. |
| Partidos de selección 180D/365D | 64,91% / 58,95% | Constantes entre conocidos antes de depurar; estudiar indicador de cobertura o exclusión. |

**Qué implica:** no existe una estrategia universal de imputación. Para modelos que admiten nulos, se puede conservar el estado original; para los demás se probará un imputador ajustado exclusivamente en entrenamiento. No se imputarán etiquetas desconocidas como si fueran observadas. No se aplica todavía ninguna imputación, codificación ni eliminación de columnas.

Evidencia: `06_filas_excluidas.csv`, `06_depuracion_resumen.csv`, `06_minute_menos_1.csv` y `06_nulos_depurado.csv`.

## Alcance de las decisiones y reproducción

Los diez hallazgos motivan transformaciones para 07–09; no constituyen pruebas de utilidad predictiva. Las únicas exclusiones aprobadas son las reglas de dominio anteriores. No se entrena, imputa, codifica ni selecciona ninguna columna. La OBT original no se modifica.

Ejecutar `python scripts/06_eda.py` para regenerar los CSV, figuras y `data/processed/06_dataset_depurado.csv`. El notebook consolidado `notebooks/01_eda.ipynb` lee los CSV y figuras archivados sin regeneración automática. El recálculo y verificación de datos corresponden al script 06 y `src/eda.py`. Las cifras narrativas corresponden al snapshot documentado y deberán revisarse si cambian los datos. Evidencia: `outputs/csvs/06_*.csv`, incluidas matrices, segmentos, descriptivos y hallazgos, y `outputs/figs/06_*.png`.

## Cierre de etapa y estado definitivo

Las hipótesis descriptivas motivaron la ingeniería de 07, selección de 08 y preparación de 09. Se conservan los análisis originales y sus poblaciones, sin reinterpretar correlaciones como causalidad. Véase notebook 02.
