# 04 — Dataset objetivo (revisión aprobada por el usuario)

## Definición

H12_U30, ±90 días. Para cada valoración positiva en Gold, se selecciona la **última** valoración del mismo jugador dentro de la ventana inclusiva $[t+12m-90d,t+12m+90d]$, estrictamente posterior a $t$. No se usa el valor de transferencia. La comparación exacta es `100*V_fut <= 70*V_actual`. No se redondean importes. La regla anterior de cercanía y desempate por fecha anterior se conserva exclusivamente para reproducir las etapas exploratorias 02–03; no se aplica al target definitivo (la clave jugador-fecha es única).

## Estados

| Estado | Target | Filas |
|---|---|---:|
| etiquetada | 0/1, ventana madura | 482.988 |
| desconocida_hueco | NULL, ventana madura sin candidata pero serie con fechas posteriores | 63.437 |
| desconocida_serie_terminada | NULL, última valoración anterior al inicio de la ventana; no prueba retiro | 43.989 |
| inmadura_con_candidata | 0/1 provisional, ventana aún abierta | 18.510 |
| inmadura_sin_candidata | NULL, ventana aún abierta | 46.770 |
| valor_inicial_no_positivo | excluida de salida, conservada en Gold | 1 |

La madurez es `FECHA_OBJETIVO + 90 días`; el corte de Gold es 2026-06-12. Las 18.510 etiquetas provisionales pueden cambiar con nuevos datos. Incluirlas en el dataset no implica que puedan utilizarse en entrenamiento o evaluación histórica antes de que la información esté disponible. La política de validación se fijó posteriormente en la etapa 09; véase [09_pipeline_validacion.md](09_pipeline_validacion.md). Los estados desconocidos permanecen NULL; no se imputan en esta etapa.

## Esquema y salida

655.694 filas, 41.494 jugadores y 14 columnas: `PLAYER_ID`, `VALUATION_DATE`, `VALUATION_DATE_KEY`, `CLUB_ID`, `COMPETITION_ID`, `MARKET_VALUE_IN_EUR`, `FECHA_OBJETIVO`, `FUT_FECHA`, `FUT_VALOR_EUR`, `FUT_DESV_DIAS`, `FECHA_MADUREZ`, `ESTADO_VENTANA`, `ESTADO_ETIQUETA`, `TARGET_CAIDA30_12M`. Clave jugador-fecha única. 501.498 etiquetas presentes (incluidas provisionales), 154.196 NULL. Se conserva todo el histórico salvo el único valor inicial cero. No se fija piso monetario adicional, cobertura deportiva, particiones, features ni imputaciones. Columnas futuras y estados son metadatos, no predictores.

## Comparación con la evidencia de 03

Se mantienen intactos los scripts y resultados históricos 02–03, que estudiaron la candidata más próxima. La disponibilidad no cambia al elegir la última, pero sí pueden cambiar fecha, valor y etiqueta. `04_comparacion_reglas_desarrollo.csv` recalcula las estadísticas de los cinco umbrales sobre las mismas 279.316 observaciones maduras de desarrollo (desde 2014, madurez anterior a 2023-07-01), sin modelos ni agregados nuevos de clase sobre la reserva.

Para U30, 29.574 fechas cambian y 2.952 etiquetas cambian (2.439 de 0 a 1 y 513 de 1 a 0). Prevalencia: 21,29% → 21,98%; positivos: 59.475 → 61.401; mediana de caída: 350.000 € → 400.000 €; cobertura monetaria: 69,58% → 71,99%; prevalencia anual: 18,86–24,47% → 19,25–26,20%. El umbral sigue congelado en 30%. Los resultados predictivos exploratorios antiguos tampoco corresponden exactamente a esta definición.

## Reproducibilidad

Ejecutar `python scripts/04_dataset_objetivo.py` tras 02 (la salida 02 se usa únicamente para comparar ambas reglas). El target se calcula directamente desde Gold. Diez tests automatizados superados; contraste independiente con `merge_asof` de las 655.694 filas, fechas y valores coincidentes. No se entrenó ningún modelo.



![alt text](image-12.png)

![alt text](image-9.png)

![alt text](image-10.png)

![alt text](image-13.png)

## Cierre de etapa y estado definitivo

Definición utilizada en toda la campaña final. Se excluye valor inicial cero; no se imputan etiquetas desconocidas ni provisionales. El protocolo maduro y las particiones se fijan en 09. La evaluación definitiva se informa en [17_resultados_finales.md](17_resultados_finales.md).
