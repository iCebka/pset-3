# 07 — Ingeniería de características

Entrada: `06_dataset_depurado.csv`. Salida: `07_dataset_features.csv`, 655,605 filas, 135 columnas originales y 108 derivadas (243 totales). Se conservan 501,453 etiquetas disponibles, incluidas las provisionales. No se filtran filas ni se asignan splits.

## Método

Se materializan transformaciones deterministas de información histórica. Las asociaciones se calculan únicamente sobre 279,306 filas maduras etiquetadas de desarrollo (desde 2014-01-01, madurez < 2023-07-01), con 61,401 positivos. No se entrena un modelo ni se usa el target de otros periodos para elegir features. Correlaciones Pearson y Spearman por pares válidos; prevalencia en grupos bajo/alto: ≤Q1 y ≥Q3 (binarias: mínimo y máximo); si los cortes coinciden, no se comparan grupos solapados. Se reportan n, cobertura y límites. Asociaciones descriptivas, no mejoras de modelo demostradas.

## Evidencia, interpretación y decisión

| Qué calculamos | Qué obtuvimos | Qué implica | Qué proponemos |
|---|---|---|---|
| Retorno 12M: V/V_prev−1 | [-inf, -0.3): 40.32% (n=42430); [-0.3, -0.1): 32.63% (n=36583); [-0.1, 0.0): 29.03% (n=6153); [0.0, 0.1): 21.78% (n=38714); [0.1, 0.3): 18.98% (n=21228); [0.3, inf): 14.80% (n=74589) | La trayectoria diferencia jugadores con igual valor actual. | Probar retornos 6/12/18M y última valoración; comparar con log-retornos. |
| Variación minutos 180D: M_rec/M_ant−1 | [-inf, -0.333): 35.84% (n=23184); [-0.333, 0.0): 33.21% (n=13338); [0.0, 0.333): 30.72% (n=11016); [0.333, inf): 26.48% (n=35829) | Pérdida de participación observada se asocia con riesgo; cobertura incompleta. | Probar variaciones y diferencias absolutas en 180/365D. |
| Valor / mediana de club | [0.0, 0.5): 14.26% (n=56283); [0.5, 1.0): 19.11% (n=52296); [1.0, 2.0): 21.72% (n=72499); [2.0, 5.0): 28.27% (n=57373); [5.0, inf): 31.90% (n=34217) | El contexto económico modifica el significado de un valor absoluto. | Probar ratios club/liga y comparar con valores absolutos. |
| Drawdown: 1−V/pico | [0.0, 0.1): 11.63% (n=140356); [0.1, 0.3): 24.59% (n=39111); [0.3, 0.5): 29.18% (n=30471); [0.5, 0.75): 34.98% (n=40593); [0.75, inf): 42.97% (n=28775) | Distancia al pico histórico describe situación de carrera. | Evaluar junto con retornos. |
| Disponibilidad de minutos 365D | [-0.5, 0.5): 16.87% (n=157813); [0.5, 1.5): 28.63% (n=121493) | La ausencia de registros se asocia con una población distinta. | Distinguir nulo de cero; evaluar indicadores de cobertura. |
| Edad² | [225.0, 441.0): 8.58% (n=53331); [441.0, 576.0): 14.27% (n=69766); [576.0, 729.0): 18.77% (n=63652); [729.0, 900.0): 27.75% (n=48366); [900.0, 1089.0): 46.37% (n=29815); [1089.0, 1296.0): 55.77% (n=11864); [1296.0, inf): 42.08% (n=2512) | La edad no tiene efecto uniforme. | Evaluar término cuadrático junto a edad, especialmente en modelos lineales; interacciones de posición condicionadas a disponibilidad. |
| log(1+valor) | Asimetría 8.23 → 0.50 | Comprime extremos válidos sin eliminar filas. | Comparar escala original y logarítmica; no duplicar automáticamente en modelo final. |

## Inferencia y codificación

- Las valoraciones retrospectivas y sus fechas proceden de 05; se incluyen los cambios hasta t. Los partidos, eventos y transferencias se restringen a fecha estrictamente anterior a t. El contexto de mercado utiliza una valoración por jugador de hasta 365 días, excluye al jugador evaluado. Asumimos fecha del registro como aproximación de disponibilidad; Gold no contiene fecha de publicación/ingesta histórica.
- Las tasas deportivas utilizan numerador y denominador de los mismos registros válidos. Mínimo de 270 minutos para tasas por 90 (criterio previo, no optimizado). No hay división por cero; denominadores no positivos o datos faltantes producen NULL. No se imputan minutos desconocidos con cero. Cero en conteo indica cero registros observados, no ausencia real. El indicador de coste cero no implica necesariamente agente libre. No recortamos ratios de participación por prórroga o cobertura.
- Aplicados: log1p para montos no negativos, log-retornos para valores positivos, binarias 0/1, codificación cíclica de mes (seno/coseno) e interacciones edad por posición con taxonomía fija. Para las categóricas restantes: OneHotEncoder(handle_unknown="ignore") e imputación de categoría desconocida dentro de Pipeline/ColumnTransformer, ajustados solo en train (etapa 09). No se aprende vocabulario global, media, mediana o escalado en 07. Los originales se conservan para comparar variantes.
- Los campos futuros, fechas auxiliares, target, estados e identificadores de jugador/club no son X. Mes original y año quedan auxiliares por defecto; mes cíclico es candidato. El perfil de snapshot (posición, altura, pie, ciudadanía) y atributos de dimensiones no historizados no certifican disponibilidad en t: se marcan condicionados y se excluyen por defecto en evaluación estricta; solo reevaluar con evidencia histórica. Fecha de nacimiento/país de nacimiento se tratan como atributos estables; edad se calcula en t. Los indicadores de presencia en dimensiones del snapshot son condicionados. La depuración 06 se hizo con atributos snapshot, limitación de la población histórica.
- La tabla 07_diccionario_features.csv cubre todas las columnas, roles y codificaciones; la tabla 07_diccionario_derivadas.csv contiene definición, insumos, disponibilidad, cobertura y evidencia de cada derivada. No se selecciona por correlación marginal. Las transformaciones monótonas (log, log-retorno, edad²) no añaden información en sentido estricto, pueden facilitar ciertas familias de modelos. Su aporte incremental se medirá con la misma CV de entrenamiento.

## Catálogo completo de derivadas

Para cada feature, n es el número de pares válidos con el target en desarrollo; ρ = Spearman; las últimas dos cifras son prevalencia en grupo bajo/alto. Los CSV incluyen Pearson, tamaños y cortes exactos, cobertura y asimetría. Una evidencia débil, constante o nula queda explícita; no se declara utilidad donde no está demostrada.

### Historial (22)

| Feature | Fórmula | Insumos | Disponibilidad | Codificación | n | ρ | Prevalencia baja/alta (%) |
|---|---|---|---|---|---:|---:|---:|
| RET_ULTIMA | V / VALOR_ANTERIOR_EUR - 1 | MARKET_VALUE_IN_EUR; VALOR_ANTERIOR_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 265310 | -0.235 | 37.696 / 11.289 |
| LOG_RET_ULTIMA | ln(V) - ln(VALOR_ANTERIOR_EUR) | MARKET_VALUE_IN_EUR; VALOR_ANTERIOR_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 265310 | -0.235 | 37.476 / 11.289 |
| RET_6M | V / VALOR_PREVIO_6M_EUR - 1 | MARKET_VALUE_IN_EUR; VALOR_PREVIO_6M_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 231035 | -0.238 | 38.686 / 12.393 |
| LOG_RET_6M | ln(V) - ln(VALOR_PREVIO_6M_EUR) | MARKET_VALUE_IN_EUR; VALOR_PREVIO_6M_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 231035 | -0.238 | 38.676 / 12.310 |
| RET_12M | V / VALOR_PREVIO_12M_EUR - 1 | MARKET_VALUE_IN_EUR; VALOR_PREVIO_12M_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 219697 | -0.224 | 39.589 / 14.618 |
| LOG_RET_12M | ln(V) - ln(VALOR_PREVIO_12M_EUR) | MARKET_VALUE_IN_EUR; VALOR_PREVIO_12M_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 219697 | -0.224 | 39.599 / 14.371 |
| RET_18M | V / VALOR_PREVIO_18M_EUR - 1 | MARKET_VALUE_IN_EUR; VALOR_PREVIO_18M_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 199691 | -0.213 | 39.490 / 15.530 |
| LOG_RET_18M | ln(V) - ln(VALOR_PREVIO_18M_EUR) | MARKET_VALUE_IN_EUR; VALOR_PREVIO_18M_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 199691 | -0.213 | 39.438 / 15.531 |
| DRAWDOWN | 1 - V / pico | MARKET_VALUE_IN_EUR; VALOR_PICO_HISTORICO_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 279306 | 0.281 | 11.140 / 38.349 |
| DIAS_DESDE_VALOR_ANTERIOR | (t - FECHA_VALOR_ANTERIOR) / 1 | FECHA_VALOR_ANTERIOR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 265310 | -0.018 | 23.154 / 21.251 |
| MESES_DESDE_PICO | (t - FECHA_PICO_HISTORICO) / 30.4375 | FECHA_PICO_HISTORICO | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 279306 | 0.265 | 11.140 / 36.177 |
| MESES_SIN_CAMBIO | (t - FECHA_ULT_CAMBIO_VALOR) / 30.4375 | FECHA_ULT_CAMBIO_VALOR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 255961 | -0.009 | 23.771 / 22.976 |
| ANIOS_EN_SERIE | (t - FECHA_PRIMERA_VALORACION) / 365.2425 | FECHA_PRIMERA_VALORACION | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 279306 | 0.297 | 8.456 / 41.035 |
| VOLATILIDAD_4_RET | desviación muestral de hasta 4 log-retornos consecutivos, mínimo 2 válidos | fact_player_valuation | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 250048 | -0.085 | 27.745 / 17.871 |
| RACHA_VALOR | número firmado de cambios consecutivos del mismo signo; cero si sin cambio; NULL si retorno desconocido | fact_player_valuation | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 265310 | -0.242 | 36.445 / 12.346 |
| CAMBIO_CLUB | club actual != club anterior | CLUB_ID; CLUB_ID_ANTERIOR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | binaria 0/1; NULL si indeterminada | 265310 | -0.068 | 23.913 / 14.468 |
| LOG_MARKET_VALUE_IN_EUR | ln(1+MARKET_VALUE_IN_EUR) | MARKET_VALUE_IN_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 279306 | 0.167 | 12.372 / 30.299 |
| LOG_VALOR_PICO_HISTORICO_EUR | ln(1+VALOR_PICO_HISTORICO_EUR) | VALOR_PICO_HISTORICO_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 279306 | 0.254 | 9.088 / 35.400 |
| LOG_VALOR_ANTERIOR_EUR | ln(1+VALOR_ANTERIOR_EUR) | VALOR_ANTERIOR_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 265310 | 0.194 | 12.234 / 32.998 |
| LOG_VALOR_PREVIO_6M_EUR | ln(1+VALOR_PREVIO_6M_EUR) | VALOR_PREVIO_6M_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 231035 | 0.191 | 12.992 / 33.216 |
| LOG_VALOR_PREVIO_12M_EUR | ln(1+VALOR_PREVIO_12M_EUR) | VALOR_PREVIO_12M_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 219697 | 0.202 | 13.641 / 35.656 |
| LOG_VALOR_PREVIO_18M_EUR | ln(1+VALOR_PREVIO_18M_EUR) | VALOR_PREVIO_18M_EUR | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | numérica continua | 199691 | 0.208 | 14.019 / 37.333 |

### Perfil (7)

| Feature | Fórmula | Insumos | Disponibilidad | Codificación | n | ρ | Prevalencia baja/alta (%) |
|---|---|---|---|---|---:|---:|---:|
| EDAD_CUADRADA | EDAD² | EDAD | En t: edad calculada en t a partir de fecha de nacimiento | numérica continua | 279306 | 0.295 | 9.468 / 42.372 |
| EDAD_X_GOALKEEPER | EDAD * 1[POSITION=Goalkeeper] | EDAD; POSITION | En t: posición del snapshot (no historizada), edad en t; taxonomía fija; no certificada retrospectivamente | numérica continua | 279025 | -0.004 | — / — |
| EDAD_X_DEFENDER | EDAD * 1[POSITION=Defender] | EDAD; POSITION | En t: posición del snapshot (no historizada), edad en t; taxonomía fija; no certificada retrospectivamente | numérica continua | 279025 | 0.026 | 22.385 / 25.108 |
| EDAD_X_MIDFIELD | EDAD * 1[POSITION=Midfield] | EDAD; POSITION | En t: posición del snapshot (no historizada), edad en t; taxonomía fija; no certificada retrospectivamente | numérica continua | 279025 | 0.031 | 22.004 / 24.344 |
| EDAD_X_ATTACK | EDAD * 1[POSITION=Attack] | EDAD; POSITION | En t: posición del snapshot (no historizada), edad en t; taxonomía fija; no certificada retrospectivamente | numérica continua | 279025 | 0.051 | 21.391 / 24.939 |
| PAIS_NACIMIENTO_DISTINTO | país nacimiento != ciudadanía registrada | COUNTRY_OF_BIRTH; COUNTRY_OF_CITIZENSHIP | En t: atributos del snapshot; ciudadanía no historizada; no certificada retrospectivamente | binaria 0/1; NULL si indeterminada | 271842 | 0.045 | 21.195 / 25.915 |
| CIUDADANIA_DISTINTA_LIGA | ciudadanía registrada != país liga | COUNTRY_OF_CITIZENSHIP; PAIS_COMPETICION | En t: liga de la valoración; ciudadanía del snapshot no historizada; no certificada retrospectivamente | binaria 0/1; NULL si indeterminada | 239050 | 0.080 | 20.718 / 27.591 |

### Contexto (15)

| Feature | Fórmula | Insumos | Disponibilidad | Codificación | n | ρ | Prevalencia baja/alta (%) |
|---|---|---|---|---|---:|---:|---:|
| LOG_CLUB_VALOR_MEDIO_EUR | ln(1+CLUB_VALOR_MEDIO_EUR) | CLUB_VALOR_MEDIO_EUR | En t: contexto de valoraciones hasta t, última por jugador de hasta 365 días, excluye jugador evaluado | numérica continua | 272668 | 0.079 | 16.951 / 25.976 |
| LOG_CLUB_VALOR_MEDIANO_EUR | ln(1+CLUB_VALOR_MEDIANO_EUR) | CLUB_VALOR_MEDIANO_EUR | En t: contexto de valoraciones hasta t, última por jugador de hasta 365 días, excluye jugador evaluado | numérica continua | 272668 | 0.034 | 20.606 / 23.619 |
| LOG_LIGA_VALOR_MEDIO_EUR | ln(1+LIGA_VALOR_MEDIO_EUR) | LIGA_VALOR_MEDIO_EUR | En t: contexto de valoraciones hasta t, última por jugador de hasta 365 días, excluye jugador evaluado | numérica continua | 242811 | 0.039 | 21.817 / 26.624 |
| LOG_LIGA_VALOR_MEDIANO_EUR | ln(1+LIGA_VALOR_MEDIANO_EUR) | LIGA_VALOR_MEDIANO_EUR | En t: contexto de valoraciones hasta t, última por jugador de hasta 365 días, excluye jugador evaluado | numérica continua | 242811 | -0.020 | 25.033 / 23.232 |
| LOG_CLUB_GASTO_CONOCIDO_365D | ln(1+CLUB_GASTO_CONOCIDO_365D) | CLUB_GASTO_CONOCIDO_365D | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 252372 | 0.069 | 19.406 / 26.446 |
| LOG_CLUB_INGRESO_CONOCIDO_365D | ln(1+CLUB_INGRESO_CONOCIDO_365D) | CLUB_INGRESO_CONOCIDO_365D | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 243095 | 0.044 | 21.187 / 25.668 |
| LOG_CLUB_MAX_GASTO_365D | ln(1+CLUB_MAX_GASTO_365D) | CLUB_MAX_GASTO_365D | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 252372 | 0.069 | 19.406 / 25.871 |
| LOG_CLUB_MAX_INGRESO_365D | ln(1+CLUB_MAX_INGRESO_365D) | CLUB_MAX_INGRESO_365D | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 243095 | 0.044 | 21.187 / 25.628 |
| VALOR_REL_CLUB_MEDIO | V / CLUB_VALOR_MEDIO_EUR | MARKET_VALUE_IN_EUR; CLUB_VALOR_MEDIO_EUR | En t: contexto de valoraciones hasta t, última por jugador de hasta 365 días, excluye jugador evaluado | numérica continua | 272668 | 0.097 | 16.887 / 27.659 |
| VALOR_REL_CLUB_MEDIANO | V / CLUB_VALOR_MEDIANO_EUR | MARKET_VALUE_IN_EUR; CLUB_VALOR_MEDIANO_EUR | En t: contexto de valoraciones hasta t, última por jugador de hasta 365 días, excluye jugador evaluado | numérica continua | 272668 | 0.145 | 14.840 / 30.737 |
| VALOR_REL_LIGA_MEDIO | V / LIGA_VALOR_MEDIO_EUR | MARKET_VALUE_IN_EUR; LIGA_VALOR_MEDIO_EUR | En t: contexto de valoraciones hasta t, última por jugador de hasta 365 días, excluye jugador evaluado | numérica continua | 242811 | 0.111 | 16.818 / 29.772 |
| VALOR_REL_LIGA_MEDIANO | V / LIGA_VALOR_MEDIANO_EUR | MARKET_VALUE_IN_EUR; LIGA_VALOR_MEDIANO_EUR | En t: contexto de valoraciones hasta t, última por jugador de hasta 365 días, excluye jugador evaluado | numérica continua | 242811 | 0.147 | 15.251 / 31.330 |
| TASA_VICTORIAS_CLUB_365D | victorias / partidos del club con resultado conocido | CLUB_VICTORIAS_365D; fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 186570 | -0.025 | 26.828 / 23.956 |
| PARTICIPACION_MIN_CLUB_365D | minutos con club / (90 * partidos registrados del club); aproximación, puede superar 1 | MINUTOS_CON_CLUB_ACTUAL_365D; CLUB_PARTIDOS_365D | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 84808 | -0.012 | 26.351 / 25.026 |
| BALANCE_TRANSFER_CLUB_365D | ingreso conocido - gasto conocido; ambos disponibles | CLUB_INGRESO_CONOCIDO_365D; CLUB_GASTO_CONOCIDO_365D | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 231405 | -0.011 | 25.754 / 24.382 |

### Transferencias (9)

| Feature | Fórmula | Insumos | Disponibilidad | Codificación | n | ρ | Prevalencia baja/alta (%) |
|---|---|---|---|---|---:|---:|---:|
| LOG_ULT_TRANSFER_FEE | ln(1+ULT_TRANSFER_FEE) | ULT_TRANSFER_FEE | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 88584 | 0.092 | 14.519 / 22.908 |
| LOG_ULT_TRANSFER_VALOR_EUR | ln(1+ULT_TRANSFER_VALOR_EUR) | ULT_TRANSFER_VALOR_EUR | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 100249 | 0.208 | 8.094 / 27.787 |
| LOG_MAX_TRANSFER_FEE_HIST | ln(1+MAX_TRANSFER_FEE_HIST) | MAX_TRANSFER_FEE_HIST | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 109164 | 0.176 | 10.447 / 25.510 |
| LOG_SUM_TRANSFER_FEE_HIST | ln(1+SUM_TRANSFER_FEE_HIST) | SUM_TRANSFER_FEE_HIST | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 109164 | 0.178 | 10.447 / 25.518 |
| LOG_SUM_TRANSFER_FEE_730D | ln(1+SUM_TRANSFER_FEE_730D) | SUM_TRANSFER_FEE_730D | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 76223 | 0.084 | 13.011 / 20.640 |
| DIAS_DESDE_ULT_TRANSFER | t - FECHA_ULT_TRANSFER | FECHA_ULT_TRANSFER | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 132165 | 0.054 | 13.100 / 17.684 |
| ULT_TRANSFER_SIN_COSTO | 1[fee=0] | ULT_TRANSFER_FEE | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | binaria 0/1; NULL si indeterminada | 88584 | -0.077 | 20.466 / 14.519 |
| ULT_TRANSFER_FEE_SOBRE_VALOR | fee / valor asociado a transferencia | ULT_TRANSFER_FEE; ULT_TRANSFER_VALOR_EUR | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 79096 | 0.047 | 16.134 / 19.644 |
| VALOR_ACTUAL_SOBRE_ULT_FEE | V / fee; solo si destino último = club actual; no garantiza coste de adquisición | MARKET_VALUE_IN_EUR; ULT_TRANSFER_FEE; CLUB_ID; ULT_TRANSFER_TO_CLUB_ID | En t: transferencias con TRANSFER_DATE < t; no se usan como objetivo | numérica continua | 32734 | -0.064 | 24.127 / 17.581 |

### Deporte (28)

| Feature | Fórmula | Insumos | Disponibilidad | Codificación | n | ρ | Prevalencia baja/alta (%) |
|---|---|---|---|---|---:|---:|---:|
| DELTA_MINUTOS_180D | MINUTOS_180D - MINUTOS_180D_ANTERIORES | MINUTOS_180D; MINUTOS_180D_ANTERIORES | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 83367 | -0.097 | 36.195 / 24.281 |
| VAR_MINUTOS_180D | MINUTOS_180D / MINUTOS_180D_ANTERIORES - 1 | MINUTOS_180D; MINUTOS_180D_ANTERIORES | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 83367 | -0.097 | 36.052 / 24.686 |
| DELTA_PARTIDOS_180D | PARTIDOS_JUGADOS_180D - PARTIDOS_180D_ANTERIORES | PARTIDOS_JUGADOS_180D; PARTIDOS_180D_ANTERIORES | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 83367 | -0.083 | 35.190 / 25.603 |
| VAR_PARTIDOS_180D | PARTIDOS_JUGADOS_180D / PARTIDOS_180D_ANTERIORES - 1 | PARTIDOS_JUGADOS_180D; PARTIDOS_180D_ANTERIORES | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 83367 | -0.084 | 35.113 / 25.361 |
| TITULAR_PCT_180D | TITULARIDADES_180D / n IS_STARTER válido | TITULARIDADES_180D; fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 105212 | -0.014 | 28.473 / 27.108 |
| CAPITAN_PCT_180D | CAPITANIAS_180D / n IS_CAPTAIN válido | CAPITANIAS_180D; fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 105212 | 0.085 | — / — |
| MIN_POR_REGISTRO_180D | MINUTOS_180D / n MINUTES_PLAYED válido | MINUTOS_180D; fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 105310 | -0.028 | 29.180 / 25.662 |
| GOLES_POR_90_180D | 90 * suma GOALS / minutos en mismos registros; mínimo 270 minutos | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 81837 | -0.039 | 30.866 / 26.818 |
| ASISTENCIAS_POR_90_180D | 90 * suma ASSISTS / minutos en mismos registros; mínimo 270 minutos | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 81837 | -0.039 | 30.716 / 26.724 |
| GA_POR_90_180D | 90 * suma GA / minutos en mismos registros; mínimo 270 minutos | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 81837 | -0.042 | 31.425 / 26.486 |
| AMARILLAS_POR_90_180D | 90 * suma YELLOW_CARDS / minutos en mismos registros; mínimo 270 minutos | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 81837 | 0.014 | 28.822 / 30.487 |
| ROJAS_POR_90_180D | 90 * suma RED_CARDS / minutos en mismos registros; mínimo 270 minutos | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 81837 | -0.002 | — / — |
| DELTA_MINUTOS_365D | MINUTOS_365D - MINUTOS_365D_ANTERIORES | MINUTOS_365D; MINUTOS_365D_ANTERIORES | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 89610 | -0.129 | 40.408 / 24.546 |
| VAR_MINUTOS_365D | MINUTOS_365D / MINUTOS_365D_ANTERIORES - 1 | MINUTOS_365D; MINUTOS_365D_ANTERIORES | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 89610 | -0.127 | 38.714 / 23.363 |
| DELTA_PARTIDOS_365D | PARTIDOS_JUGADOS_365D - PARTIDOS_365D_ANTERIORES | PARTIDOS_JUGADOS_365D; PARTIDOS_365D_ANTERIORES | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 89610 | -0.116 | 39.601 / 25.491 |
| VAR_PARTIDOS_365D | PARTIDOS_JUGADOS_365D / PARTIDOS_365D_ANTERIORES - 1 | PARTIDOS_JUGADOS_365D; PARTIDOS_365D_ANTERIORES | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 89610 | -0.114 | 38.244 / 24.286 |
| TITULAR_PCT_365D | TITULARIDADES_365D / n IS_STARTER válido | TITULARIDADES_365D; fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 120721 | 0.012 | 26.573 / 27.747 |
| CAPITAN_PCT_365D | CAPITANIAS_365D / n IS_CAPTAIN válido | CAPITANIAS_365D; fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 120721 | 0.097 | — / — |
| MIN_POR_REGISTRO_365D | MINUTOS_365D / n MINUTES_PLAYED válido | MINUTOS_365D; fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 121493 | 0.003 | 27.306 / 27.535 |
| GOLES_POR_90_365D | 90 * suma GOALS / minutos en mismos registros; mínimo 270 minutos | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 99458 | -0.021 | 31.390 / 29.262 |
| ASISTENCIAS_POR_90_365D | 90 * suma ASSISTS / minutos en mismos registros; mínimo 270 minutos | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 99458 | -0.021 | 30.980 / 28.480 |
| GA_POR_90_365D | 90 * suma GA / minutos en mismos registros; mínimo 270 minutos | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 99458 | -0.023 | 31.214 / 29.307 |
| AMARILLAS_POR_90_365D | 90 * suma YELLOW_CARDS / minutos en mismos registros; mínimo 270 minutos | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 99458 | 0.014 | 29.528 / 31.377 |
| ROJAS_POR_90_365D | 90 * suma RED_CARDS / minutos en mismos registros; mínimo 270 minutos | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | numérica continua | 99458 | -0.002 | — / — |
| DIAS_DESDE_ULT_PARTIDO | t - FECHA_ULT_PARTIDO | FECHA_ULT_PARTIDO | En t: eventos o partidos estrictamente anteriores a t | numérica continua | 173925 | 0.030 | 25.618 / 29.225 |
| DIAS_DESDE_PRIMER_PARTIDO | t - FECHA_PRIMER_PARTIDO | FECHA_PRIMER_PARTIDO | En t: eventos o partidos estrictamente anteriores a t | numérica continua | 173925 | 0.182 | 18.840 / 40.730 |
| DIAS_DESDE_ULT_SUST_LESION | t - FECHA_ULT_SUST_LESION | FECHA_ULT_SUST_LESION | En t: eventos o partidos estrictamente anteriores a t | numérica continua | 70400 | 0.056 | 31.291 / 38.723 |
| FRACCION_SUST_LESION_365D | sustituciones por lesión / salidas con motivo conocido | SUST_LESION_365D; N_SUST_MOTIVO_CONOCIDO_365D | En t: eventos de sustitución anteriores a t; no historial médico | numérica continua | 85206 | 0.041 | 28.348 / 32.101 |

### Cobertura (25)

| Feature | Fórmula | Insumos | Disponibilidad | Codificación | n | ρ | Prevalencia baja/alta (%) |
|---|---|---|---|---|---:|---:|---:|
| N_MINUTOS_VALIDOS_180D | conteo MINUTES_PLAYED no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.111 | 18.195 / 28.690 |
| N_GOLES_VALIDOS_180D | conteo GOALS no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.111 | 18.195 / 28.690 |
| N_ASISTENCIAS_VALIDOS_180D | conteo ASSISTS no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.111 | 18.195 / 28.690 |
| N_TITULARIDAD_VALIDOS_180D | conteo IS_STARTER no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.111 | 18.199 / 28.694 |
| N_CAPITANIA_VALIDOS_180D | conteo IS_CAPTAIN no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.111 | 18.199 / 28.694 |
| N_AMARILLAS_VALIDOS_180D | conteo YELLOW_CARDS no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.111 | 18.195 / 28.690 |
| N_ROJAS_VALIDOS_180D | conteo RED_CARDS no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.111 | 18.195 / 28.690 |
| N_MINUTOS_VALIDOS_365D | conteo MINUTES_PLAYED no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.144 | 16.866 / 30.578 |
| N_GOLES_VALIDOS_365D | conteo GOALS no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.144 | 16.866 / 30.578 |
| N_ASISTENCIAS_VALIDOS_365D | conteo ASSISTS no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.144 | 16.866 / 30.578 |
| N_TITULARIDAD_VALIDOS_365D | conteo IS_STARTER no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.143 | 16.925 / 30.488 |
| N_CAPITANIA_VALIDOS_365D | conteo IS_CAPTAIN no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.143 | 16.925 / 30.488 |
| N_AMARILLAS_VALIDOS_365D | conteo YELLOW_CARDS no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.144 | 16.866 / 30.578 |
| N_ROJAS_VALIDOS_365D | conteo RED_CARDS no nulo | fact_player_match | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | conteo numérico | 279306 | 0.144 | 16.866 / 30.578 |
| TIENE_HIST_VALOR_180D | N_VALORACIONES_180D > 0 | N_VALORACIONES_180D | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | binaria 0/1; NULL si indeterminada | 279306 | 0.047 | 19.873 / 23.742 |
| TIENE_PARTIDOS_180D | PARTIDOS_REGISTRADOS_180D > 0 | PARTIDOS_REGISTRADOS_180D | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | binaria 0/1; NULL si indeterminada | 279306 | 0.118 | 18.195 / 28.242 |
| TIENE_MINUTOS_180D | MINUTOS_180D no nulo | MINUTOS_180D | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | binaria 0/1; NULL si indeterminada | 279306 | 0.118 | 18.195 / 28.242 |
| TIENE_HIST_VALOR_365D | N_VALORACIONES_365D > 0 | N_VALORACIONES_365D | En t: valoraciones observadas hasta t; los rezagos son estrictamente anteriores | binaria 0/1; NULL si indeterminada | 279306 | 0.098 | 9.858 / 23.344 |
| TIENE_PARTIDOS_365D | PARTIDOS_REGISTRADOS_365D > 0 | PARTIDOS_REGISTRADOS_365D | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | binaria 0/1; NULL si indeterminada | 279306 | 0.141 | 16.866 / 28.631 |
| TIENE_MINUTOS_365D | MINUTOS_365D no nulo | MINUTOS_365D | En t: apariciones con GAME_DATE < t, dentro de la ventana indicada | binaria 0/1; NULL si indeterminada | 279306 | 0.141 | 16.866 / 28.631 |
| TIENE_EVENTOS_365D | N_EVENTOS_365D > 0 | N_EVENTOS_365D | En t: conteo de registros estrictamente anteriores a t | binaria 0/1; NULL si indeterminada | 279306 | 0.118 | 16.734 / 26.566 |
| TIENE_TRANSFER_HIST | N_TRANSFER_HIST > 0 | N_TRANSFER_HIST | En t: conteo de registros estrictamente anteriores a t | binaria 0/1; NULL si indeterminada | 279306 | -0.180 | 29.055 / 14.110 |
| LIGA_PARTIDOS_REGISTRADOS_365D | conteo de partidos distintos de liga en [t-365,t) | fact_player_match | En t: partidos anteriores a t | conteo numérico | 242811 | 0.080 | 17.285 / 25.953 |
| LIGA_CUBIERTA_DIM | identificador presente en dimensión del snapshot | dim_competition / dim_club | En t: dimensión snapshot; disponibilidad histórica no garantizada; no certificada retrospectivamente | binaria 0/1 | 279306 | 0.132 | 8.240 / 24.150 |
| CLUB_CUBIERTO_DIM | identificador presente en dimensión del snapshot | dim_competition / dim_club | En t: dimensión snapshot; disponibilidad histórica no garantizada; no certificada retrospectivamente | binaria 0/1 | 279306 | 0.130 | 8.070 / 24.075 |

### Calendario (2)

| Feature | Fórmula | Insumos | Disponibilidad | Codificación | n | ρ | Prevalencia baja/alta (%) |
|---|---|---|---|---|---:|---:|---:|
| MES_SEN | SEN(2π(mes−1)/12) | MES_VALORACION | En t: fecha de valoración conocida en t | codificación cíclica determinista | 279306 | 0.019 | 21.372 / 22.857 |
| MES_COS | COS(2π(mes−1)/12) | MES_VALORACION | En t: fecha de valoración conocida en t | codificación cíclica determinista | 279306 | 0.004 | 21.901 / 21.870 |

## Reproducción

`python scripts/07_ingenieria_features.py` (desde la raíz del proyecto). Requiere la salida de 06 y Gold. `notebooks/02_features.ipynb` muestra la evidencia, fórmulas y decisiones. No incluye modelos ni splits.

## Cierre de etapa y estado definitivo

Las derivadas se evaluaron en etapa 08 y se compararon CORE y CORE_G2 en etapas 11 y 13. Los dos finalistas usan CORE. El notebook 02 presenta las transformaciones, selección y preparación definitiva.
