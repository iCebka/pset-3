# Etapa 05 — OBT base: diseño aprobado e implementación

## Alcance y contrato

Una fila por `(PLAYER_ID, VALUATION_DATE)` del dataset 04 revisado. Se preservan sus 14 campos, todas las observaciones, las etiquetas nulas y las provisionales. H12_U30 ±90: última valoración futura en ventana; no cambia el objetivo. No se filtra por año, valor monetario, cobertura de liga o disponibilidad deportiva. Gold no se modifica. No hay particiones, selección, imputación, eliminación de atípicos, encoding ni entrenamiento.

Entrada: `data/processed/04_dataset_objetivo.csv` y seis tablas Gold (`dim_player`, `dim_competition`, `fact_player_valuation`, `fact_player_match`, `fact_match_event`, `fact_transfer`). `dim_club` no se necesita para enriquecer por identificador; `dim_date` es redundante para extraer mes/año. Salida: `data/processed/05_dataset_base.csv`. Las columnas futuras, estados y madurez se preservan **solo para auditoría; nunca X**.

### Convenciones y decisiones de implementación

- Partidos, eventos y transferencias: fecha estrictamente anterior a t. Ventana W días `[t−W,t)`. Ventanas anteriores `[t−2W,t−W)`. Agregados históricos hasta t excluyen t salvo valoración y contexto económico explícitamente inclusivos.
- B.1 usa 6, 12 y **18** meses calendario y ±90 días, desempate anterior por proximidad (independiente de la selección de última valoración futura de 04). B.2 añade `N_VALORACIONES_180D` como conteo de seis meses aproximados en días; mantiene 365 y 730.
- C.1 conserva ventanas 180/365. Para interpretar la adición de partidos y minutos en 365 de C.2 se incluyen ambas ventanas anteriores de igual longitud (180 y 365), y partidos/minutos por los cuatro tipos de competición en 180/365. Es una interpretación explícita de la petición; no se añade una tercera ventana de actividad.
- Sumas de medidas conocidas: NULL si no hay registros con valor conocido; cero si hay datos conocidos que suman cero. Conteos de registros (valoraciones, apariciones, eventos, transferencias) pueden valer cero; cero no implica ausencia real de actividad. Los partidos jugados se definen por minutos positivos. Titularidad/capitanía NULL no se convierten en falsas; sumas parciales omiten NULL. C.3 de conteos válidos se aplaza; se calculan internamente para preservar la semántica sin publicarlos. En etapa 07 habrá que consultar Gold para denominadores válidos de tasas. Conteos de fee/motivo explícitamente aprobados en D/E/F sí se publican.
- Clasificación deportiva: `TYPE=domestic_league`, `domestic_cup` o `SUB_TYPE=domestic_super_cup`, `international_cup` o subtipos UEFA (excluyendo selecciones), `national_team_competition`. Cuatro competiciones de apariciones sin dimensión (`CGB`, `KLUB`, `POCP`, `UKRS`) permanecen sin clasificar y los play-offs no se asignan a una de las cuatro categorías. Sus registros siguen incluidos en totales generales. Minutos de categoría NULL sin registros de esa categoría; partidos por categoría cuentan positivos observados entre registros con tipo conocido (pueden ser 0); no prueban inactividad.
- Eventos: `PLAYER_ID` es el jugador saliente en sustituciones y `PLAYER_IN_ID` el entrante. Contraste en muestra de 5.000 sustituciones: 3.380 salientes titulares frente a 17 no titulares con dato de titularidad; 3.358 entrantes no titulares frente a 1 titular. Los eventos se cuentan una vez por evento-jugador, considerando actor, entrante y asistente; lesión cuenta solo salidas Injury. No se toca MINUTE=-1; no se derivan minutos ni diagnósticos médicos.
- Transferencias: 236 filas Gold comparten jugador-fecha con otra operación. Si la última fecha tiene varias operaciones, conservar fecha y dejar los cuatro atributos de esa operación NULL (no ordenar arbitrariamente). Los agregados sí cuentan cada registro. Fee=0 es importe sin coste registrado, NULL desconocido. No se infiere agente libre, cesión ni ausencia de club por identificador. Importes históricos no son balances financieros reales. Fechas estrictamente anteriores; ausencia de fecha de publicación histórica limita verificación de disponibilidad.
- F.2: últimas valoraciones de cada jugador hasta t, incluidas las del mismo día, máximo 365 días de antigüedad; excluir al jugador evaluado, actualizar pertenencia al club/competición con su última valoración global, excluir claves desconocidas. Media/mediana de valores observados (incluido cero si aparece en Gold); si no hay otros jugadores, conteo 0 y media/mediana NULL. Es aproximación económica de plantilla/competición, no plantilla contractual ni medida de calidad deportiva. Supone disponibilidad al cierre de la fecha de valoración; no existe orden intradiario. Club y competición proceden de la valoración, no se sustituyen por dimensión actual. Atributos de dimensión son snapshot, no historia verificable.
- F.3: deduplicar partidos por GAME_ID/CLUB_ID, comprobando consistencia de fecha y resultado. F.4/F.5: ocho agregados de mercado del club en 365 días; se difiere balance derivado y ampliación a tres años.
- H: indicadores de cobertura/encoding aplazados a etapa 07; también H07 (partidos de liga registrados), que requiere consultar Gold. B.3 y E.4 derivados aprobados para después; no se crean ahora. C.3 válido/imputación se revisará después. Alturas originales y nulos conservados. No contrato, no identificador 515 interpretado como sin club.

## Diccionario completo de columnas

La tabla incluye todas las columnas de 04 y cada enriquecimiento de 05 por separado. `05_diccionario_columnas.csv` añade tipo y cobertura observada por columna. La cobertura se describe sobre todo el histórico sin usar distribución de clase reservada.

### 04 — 14 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `PLAYER_ID` | `04_dataset_objetivo.csv` | Identificador del jugador (clave; no predictor por defecto). | 0.00 |
| `VALUATION_DATE` | `04_dataset_objetivo.csv` | Fecha base (clave; no predictor directo). | 0.00 |
| `VALUATION_DATE_KEY` | `04_dataset_objetivo.csv` | Clave de calendario; auxiliar. | 0.00 |
| `CLUB_ID` | `04_dataset_objetivo.csv` | Club asociado a valoración Gold; no implica plantilla contractual verificada. | 0.00 |
| `COMPETITION_ID` | `04_dataset_objetivo.csv` | Competición asociada en Gold. | 14.18 |
| `MARKET_VALUE_IN_EUR` | `04_dataset_objetivo.csv` | Valor actual exacto positivo. | 0.00 |
| `FECHA_OBJETIVO` | `04_dataset_objetivo.csv` | Fecha nominal a 12 meses; auditoría. | 0.00 |
| `FUT_FECHA` | `04_dataset_objetivo.csv` | Última valoración futura dentro de ±90 días; solo auditoría. | 23.52 |
| `FUT_VALOR_EUR` | `04_dataset_objetivo.csv` | Valor futuro elegido; solo auditoría. | 23.52 |
| `ESTADO_VENTANA` | `04_dataset_objetivo.csv` | Estado de observabilidad; solo auditoría. | 0.00 |
| `ESTADO_ETIQUETA` | `04_dataset_objetivo.csv` | Estado de etiqueta; solo auditoría. | 0.00 |
| `TARGET_CAIDA30_12M` | `04_dataset_objetivo.csv` | Etiqueta 0/1/NULL; las inmaduras con candidata son provisionales. | 23.52 |
| `FECHA_MADUREZ` | `04_dataset_objetivo.csv` | Cierre de ventana futura; solo auditoría. | 0.00 |
| `FUT_DESV_DIAS` | `04_dataset_objetivo.csv` | Desviación de fecha futura respecto al horizonte; solo auditoría. | 23.52 |

### A — 8 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `DATE_OF_BIRTH` | `dim_player` | Fecha de nacimiento; auxiliar. | 0.00 |
| `EDAD` | `dim_player` | (t − nacimiento) / 365,2425 días, sin filtrar edades. | 0.00 |
| `HEIGHT_IN_CM` | `dim_player` | Altura original, incluidos atípicos. | 2.13 |
| `FOOT` | `dim_player` | Pie dominante original. | 3.67 |
| `POSITION` | `dim_player` | Posición general original. | 0.00 |
| `SUB_POSITION` | `dim_player` | Subposición original. | 0.13 |
| `COUNTRY_OF_CITIZENSHIP` | `dim_player` | Ciudadanía registrada. | 0.58 |
| `COUNTRY_OF_BIRTH` | `dim_player` | País de nacimiento registrado. | 3.65 |

### B.1 — 8 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `VALOR_ANTERIOR_EUR` | `fact_player_valuation` | Valor de la valoración inmediatamente anterior a t. | 6.33 |
| `FECHA_VALOR_ANTERIOR` | `fact_player_valuation` | Fecha de la valoración inmediatamente anterior. | 6.33 |
| `VALOR_PREVIO_6M_EUR` | `fact_player_valuation` | Valor más cercano a t − 6 meses calendario, ±90 días, estrictamente anterior a t. | 19.07 |
| `FECHA_VALOR_PREVIO_6M` | `fact_player_valuation` | Fecha exacta de esa valoración; empate hacia fecha anterior. | 19.07 |
| `VALOR_PREVIO_12M_EUR` | `fact_player_valuation` | Valor más cercano a t − 12 meses calendario, ±90 días, estrictamente anterior a t. | 23.86 |
| `FECHA_VALOR_PREVIO_12M` | `fact_player_valuation` | Fecha exacta de esa valoración; empate hacia fecha anterior. | 23.86 |
| `VALOR_PREVIO_18M_EUR` | `fact_player_valuation` | Valor más cercano a t − 18 meses calendario, ±90 días, estrictamente anterior a t. | 30.17 |
| `FECHA_VALOR_PREVIO_18M` | `fact_player_valuation` | Fecha exacta de esa valoración; empate hacia fecha anterior. | 30.17 |

### B.2 — 9 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `VALOR_PICO_HISTORICO_EUR` | `fact_player_valuation` | Máximo observado hasta t inclusive. | 0.00 |
| `FECHA_PICO_HISTORICO` | `fact_player_valuation` | Última fecha de alcance del máximo hasta t. | 0.00 |
| `FECHA_PRIMERA_VALORACION` | `fact_player_valuation` | Primera valoración observada hasta t. | 0.00 |
| `N_VALORACIONES_HIST` | `fact_player_valuation` | Conteo histórico hasta t inclusive. | 0.00 |
| `N_VALORACIONES_180D` | `fact_player_valuation` | Conteo de valoraciones estrictamente anteriores en [t−180d,t). | 0.00 |
| `N_VALORACIONES_365D` | `fact_player_valuation` | Conteo de valoraciones estrictamente anteriores en [t−365d,t). | 0.00 |
| `N_VALORACIONES_730D` | `fact_player_valuation` | Conteo de valoraciones estrictamente anteriores en [t−730d,t). | 0.00 |
| `FECHA_ULT_CAMBIO_VALOR` | `fact_player_valuation` | Último cambio respecto a valoración anterior, hasta t inclusive; NULL si nunca se observa cambio. | 9.71 |
| `CLUB_ID_ANTERIOR` | `fact_player_valuation` | Club de la valoración inmediatamente anterior. | 6.33 |

### C.1 — 20 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `PARTIDOS_REGISTRADOS_180D` | `fact_player_match` | Número de apariciones registradas (incluye cero minutos) en [t−180d,t). | 0.00 |
| `PARTIDOS_JUGADOS_180D` | `fact_player_match` | Apariciones con minutos positivos en [t−180d,t). | 69.37 |
| `MINUTOS_180D` | `fact_player_match` | Suma de minutos conocidos en [t−180d,t). | 69.37 |
| `GOLES_180D` | `fact_player_match` | Suma de goles conocidos en [t−180d,t). | 69.37 |
| `ASISTENCIAS_180D` | `fact_player_match` | Suma de asistencias conocidas en [t−180d,t). | 69.37 |
| `TITULARIDADES_180D` | `fact_player_match` | Conteo de titularidades conocidas verdaderas en [t−180d,t). | 71.13 |
| `CAPITANIAS_180D` | `fact_player_match` | Conteo de capitanías conocidas verdaderas en [t−180d,t). | 71.13 |
| `AMARILLAS_180D` | `fact_player_match` | Suma de tarjetas amarillas conocidas en [t−180d,t). | 69.37 |
| `ROJAS_180D` | `fact_player_match` | Suma de tarjetas rojas conocidas en [t−180d,t). | 69.37 |
| `VICTORIAS_180D` | `fact_player_match` | Victorias registradas en partidos con minutos positivos en [t−180d,t). | 69.37 |
| `PARTIDOS_REGISTRADOS_365D` | `fact_player_match` | Número de apariciones registradas (incluye cero minutos) en [t−365d,t). | 0.00 |
| `PARTIDOS_JUGADOS_365D` | `fact_player_match` | Apariciones con minutos positivos en [t−365d,t). | 64.68 |
| `MINUTOS_365D` | `fact_player_match` | Suma de minutos conocidos en [t−365d,t). | 64.68 |
| `GOLES_365D` | `fact_player_match` | Suma de goles conocidos en [t−365d,t). | 64.68 |
| `ASISTENCIAS_365D` | `fact_player_match` | Suma de asistencias conocidas en [t−365d,t). | 64.68 |
| `TITULARIDADES_365D` | `fact_player_match` | Conteo de titularidades conocidas verdaderas en [t−365d,t). | 66.71 |
| `CAPITANIAS_365D` | `fact_player_match` | Conteo de capitanías conocidas verdaderas en [t−365d,t). | 66.71 |
| `AMARILLAS_365D` | `fact_player_match` | Suma de tarjetas amarillas conocidas en [t−365d,t). | 64.68 |
| `ROJAS_365D` | `fact_player_match` | Suma de tarjetas rojas conocidas en [t−365d,t). | 64.68 |
| `VICTORIAS_365D` | `fact_player_match` | Victorias registradas en partidos con minutos positivos en [t−365d,t). | 64.68 |

### C.2 — 24 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `MINUTOS_180D_ANTERIORES` | `fact_player_match` | Suma de minutos conocidos en [t−360d,t−180d). | 72.23 |
| `PARTIDOS_180D_ANTERIORES` | `fact_player_match` | Apariciones con minutos positivos en [t−360d,t−180d). | 72.23 |
| `MINUTOS_LIGA_180D` | `fact_player_match + dim_competition` | Minutos registrados en ligas domésticas, [t−180d,t). | 71.13 |
| `PARTIDOS_LIGA_180D` | `fact_player_match + dim_competition` | Partidos con minutos positivos en ligas domésticas, [t−180d,t); conteo entre registros con competición identificada. | 69.51 |
| `MINUTOS_COPA_DOMESTICA_180D` | `fact_player_match + dim_competition` | Minutos registrados en copas y supercopas domésticas, [t−180d,t). | 88.27 |
| `PARTIDOS_COPA_DOMESTICA_180D` | `fact_player_match + dim_competition` | Partidos con minutos positivos en copas y supercopas domésticas, [t−180d,t); conteo entre registros con competición identificada. | 69.51 |
| `MINUTOS_INTERNACIONAL_180D` | `fact_player_match + dim_competition` | Minutos registrados en competiciones internacionales de clubes identificables, [t−180d,t). | 92.53 |
| `PARTIDOS_INTERNACIONAL_180D` | `fact_player_match + dim_competition` | Partidos con minutos positivos en competiciones internacionales de clubes identificables, [t−180d,t); conteo entre registros con competición identificada. | 69.51 |
| `MINUTOS_SELECCION_180D` | `fact_player_match + dim_competition` | Minutos registrados en competiciones de selecciones identificables, [t−180d,t). | 99.96 |
| `PARTIDOS_SELECCION_180D` | `fact_player_match + dim_competition` | Partidos con minutos positivos en competiciones de selecciones identificables, [t−180d,t); conteo entre registros con competición identificada. | 69.51 |
| `MINUTOS_365D_ANTERIORES` | `fact_player_match` | Suma de minutos conocidos en [t−730d,t−365d). | 70.67 |
| `PARTIDOS_365D_ANTERIORES` | `fact_player_match` | Apariciones con minutos positivos en [t−730d,t−365d). | 70.67 |
| `MINUTOS_LIGA_365D` | `fact_player_match + dim_competition` | Minutos registrados en ligas domésticas, [t−365d,t). | 66.82 |
| `PARTIDOS_LIGA_365D` | `fact_player_match + dim_competition` | Partidos con minutos positivos en ligas domésticas, [t−365d,t); conteo entre registros con competición identificada. | 64.85 |
| `MINUTOS_COPA_DOMESTICA_365D` | `fact_player_match + dim_competition` | Minutos registrados en copas y supercopas domésticas, [t−365d,t). | 82.11 |
| `PARTIDOS_COPA_DOMESTICA_365D` | `fact_player_match + dim_competition` | Partidos con minutos positivos en copas y supercopas domésticas, [t−365d,t); conteo entre registros con competición identificada. | 64.85 |
| `MINUTOS_INTERNACIONAL_365D` | `fact_player_match + dim_competition` | Minutos registrados en competiciones internacionales de clubes identificables, [t−365d,t). | 89.50 |
| `PARTIDOS_INTERNACIONAL_365D` | `fact_player_match + dim_competition` | Partidos con minutos positivos en competiciones internacionales de clubes identificables, [t−365d,t); conteo entre registros con competición identificada. | 64.85 |
| `MINUTOS_SELECCION_365D` | `fact_player_match + dim_competition` | Minutos registrados en competiciones de selecciones identificables, [t−365d,t). | 99.96 |
| `PARTIDOS_SELECCION_365D` | `fact_player_match + dim_competition` | Partidos con minutos positivos en competiciones de selecciones identificables, [t−365d,t); conteo entre registros con competición identificada. | 64.85 |
| `FECHA_ULT_PARTIDO` | `fact_player_match` | Última aparición con minutos positivos, antes de t. | 48.46 |
| `FECHA_PRIMER_PARTIDO` | `fact_player_match` | Primera aparición con minutos positivos, antes de t; NULL si ninguna. | 48.46 |
| `PARTIDOS_JUGADOS_HIST` | `fact_player_match` | Partidos registrados con minutos positivos antes de t. | 48.46 |
| `MINUTOS_HIST` | `fact_player_match` | Minutos registrados antes de t. | 48.46 |

### D — 11 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `N_EVENTOS_365D` | `fact_match_event` | Eventos distintos asociados al jugador (actor, entrante, asistente), últimos 365 días. | 0.00 |
| `SUST_ENTRADA_365D` | `fact_match_event` | Sustituciones donde PLAYER_IN_ID es el jugador, últimos 365 días. | 0.00 |
| `SUST_SALIDA_365D` | `fact_match_event` | Sustituciones donde PLAYER_ID es el jugador, últimos 365 días. | 0.00 |
| `SUST_LESION_180D` | `fact_match_event` | Salidas con motivo Injury, últimos 180 días. | 0.00 |
| `SUST_LESION_365D` | `fact_match_event` | Salidas con motivo Injury, últimos 365 días. | 0.00 |
| `SUST_LESION_730D` | `fact_match_event` | Salidas con motivo Injury, últimos 730 días. | 0.00 |
| `FECHA_ULT_SUST_LESION` | `fact_match_event` | Última salida con motivo Injury antes de t. | 77.00 |
| `SUST_TACTICA_365D` | `fact_match_event` | Salidas con motivo Tactical, últimos 365 días. | 0.00 |
| `SUST_DESCANSO_365D` | `fact_match_event` | Salidas con motivo Resting, últimos 365 días. | 0.00 |
| `N_SUST_MOTIVO_CONOCIDO_365D` | `fact_match_event` | Salidas con motivo explícito distinto de Not reported/NULL, últimos 365 días. | 0.00 |
| `N_PARTIDOS_CON_EVENTOS_365D` | `fact_match_event` | GAME_ID distintos con eventos asociados al jugador, últimos 365 días. | 0.00 |

### E.1 — 8 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `N_TRANSFER_HIST` | `fact_transfer` | Número de movimientos registrados antes de t. | 0.00 |
| `N_TRANSFER_180D` | `fact_transfer` | Movimientos en [t−180d,t). | 0.00 |
| `N_TRANSFER_365D` | `fact_transfer` | Movimientos en [t−365d,t). | 0.00 |
| `N_TRANSFER_730D` | `fact_transfer` | Movimientos en [t−730d,t). | 0.00 |
| `N_TRANSFER_PAGADAS_HIST` | `fact_transfer` | Movimientos históricos con fee > 0. | 0.00 |
| `N_TRANSFER_SIN_COSTO_HIST` | `fact_transfer` | Movimientos históricos con fee = 0. | 0.00 |
| `N_TRANSFER_FEE_CONOCIDO_HIST` | `fact_transfer` | Movimientos históricos con fee no nulo. | 0.00 |
| `N_CLUBES_DESTINO_HIST` | `fact_transfer` | Identificadores distintos de destino en movimientos históricos. | 0.00 |

### E.2 — 5 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `FECHA_ULT_TRANSFER` | `fact_transfer` | Última fecha de transferencia estrictamente anterior a t. | 47.02 |
| `ULT_TRANSFER_FEE` | `fact_transfer` | Importe de la última operación si es inequívoca; conserva cero y NULL. | 64.11 |
| `ULT_TRANSFER_VALOR_EUR` | `fact_transfer` | Valor asociado a la última operación inequívoca; no es nueva valoración independiente. | 58.82 |
| `ULT_TRANSFER_FROM_CLUB_ID` | `fact_transfer` | Origen de la última operación inequívoca. | 47.04 |
| `ULT_TRANSFER_TO_CLUB_ID` | `fact_transfer` | Destino de la última operación inequívoca. | 47.04 |

### E.3 — 4 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `MAX_TRANSFER_FEE_HIST` | `fact_transfer` | Máximo importe conocido anterior a t. | 55.64 |
| `SUM_TRANSFER_FEE_HIST` | `fact_transfer` | Suma de importes conocidos anterior a t. | 55.64 |
| `SUM_TRANSFER_FEE_730D` | `fact_transfer` | Suma de importes conocidos en [t−730d,t). | 68.99 |
| `N_TRANSFER_FEE_CONOCIDO_730D` | `fact_transfer` | Número de movimientos con fee conocido en [t−730d,t). | 0.00 |

### F.1 — 4 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `PAIS_COMPETICION` | `dim_competition` | País asociado a COMPETITION_ID. | 15.09 |
| `TIPO_COMPETICION` | `dim_competition` | TYPE original. | 15.09 |
| `SUBTIPO_COMPETICION` | `dim_competition` | SUB_TYPE original. | 15.09 |
| `CONFEDERACION` | `dim_competition` | Confederación original. | 15.09 |

### F.2 — 6 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `CLUB_VALOR_MEDIO_EUR` | `fact_player_valuation` | Media de una última valoración por otro jugador de la misma club, edad ≤365 días, hasta t. | 2.64 |
| `CLUB_VALOR_MEDIANO_EUR` | `fact_player_valuation` | Mediana de esa población de club. | 2.64 |
| `CLUB_N_JUGADORES_VALORADOS` | `fact_player_valuation` | Número de otros jugadores incluidos en ese contexto de club. | 0.00 |
| `LIGA_VALOR_MEDIO_EUR` | `fact_player_valuation` | Media de una última valoración por otro jugador de la misma competición, edad ≤365 días, hasta t. | 14.19 |
| `LIGA_VALOR_MEDIANO_EUR` | `fact_player_valuation` | Mediana de esa población de competición. | 14.19 |
| `LIGA_N_JUGADORES_VALORADOS` | `fact_player_valuation` | Número de otros jugadores incluidos en ese contexto de competición. | 14.18 |

### F.3 — 4 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `CLUB_PARTIDOS_365D` | `fact_player_match` | Partidos distintos del club asociado, [t−365d,t), deduplicados GAME_ID/CLUB_ID. | 0.00 |
| `CLUB_VICTORIAS_365D` | `fact_player_match` | Victorias del club registrado en esos partidos. | 46.25 |
| `MINUTOS_CON_CLUB_ACTUAL_365D` | `fact_player_match` | Minutos registrados del jugador con CLUB_ID de la valoración, últimos 365 días. | 73.26 |
| `PARTIDOS_CON_CLUB_ACTUAL_365D` | `fact_player_match` | Partidos con minutos positivos del jugador con ese CLUB_ID, últimos 365 días. | 73.26 |

### F.4/F.5 — 8 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `CLUB_N_ENTRADAS_365D` | `fact_transfer` | Movimientos registrados hacia el club en [t−365d,t). | 0.00 |
| `CLUB_N_SALIDAS_365D` | `fact_transfer` | Movimientos registrados desde el club en [t−365d,t). | 0.00 |
| `CLUB_GASTO_CONOCIDO_365D` | `fact_transfer` | Suma de fees de entradas conocidos, últimos 365 días. | 15.70 |
| `CLUB_INGRESO_CONOCIDO_365D` | `fact_transfer` | Suma de fees de salidas conocidos, últimos 365 días. | 19.27 |
| `CLUB_MAX_GASTO_365D` | `fact_transfer` | Máximo fee individual conocido de entrada, últimos 365 días. | 15.70 |
| `CLUB_MAX_INGRESO_365D` | `fact_transfer` | Máximo fee individual conocido de salida, últimos 365 días. | 19.27 |
| `CLUB_N_FEE_ENTRADA_CONOCIDO_365D` | `fact_transfer` | Entradas con fee no nulo, últimos 365 días. | 0.00 |
| `CLUB_N_FEE_SALIDA_CONOCIDO_365D` | `fact_transfer` | Salidas con fee no nulo, últimos 365 días. | 0.00 |

### G — 2 columnas

| Columna | Fuente | Definición | Nulos (%) |
|---|---|---|---:|
| `MES_VALORACION` | `VALUATION_DATE` | Mes calendario de la valoración (1–12). | 0.00 |
| `ANIO_VALORACION` | `VALUATION_DATE` | Año calendario; inicialmente para EDA y auditoría. | 0.00 |

## Etapa posterior (no implementada)

| Bloque | Pendientes aprobados o por revisar |
|---|---|
| B.3 | Retornos previos 6/12/18 meses (adaptados a B.1), retorno último, drawdown, meses desde pico y desde cambio, años en serie, volatilidad, racha, cambio club. |
| C.3 y derivadas deportivas | Conteos válidos y flags de cobertura, tasas por 90 con denominador compatible, porcentajes titularidad/capitanía, minutos por partido, tendencia y caída de participación, recencia y experiencia. |
| E.4 | Días desde última transferencia, log fee, indicador sin costo, ratios fee/valor y valor actual/fee cuando proceda. |
| F/G | Ratios relativos a club/liga, victorias/partidos, balance de importes conocidos, codificación calendario. |
| H | H01–H09: presencia de historia valoraciones 180/365, apariciones 180/365, eventos 365, transferencias históricas, partidos registrados liga 365, correspondencias de dimensiones club/liga. |

Se determinará la población definitiva, tratamiento de nulos, atípicos, relevancia, correlación e importancia después de EDA y con validación temporal apropiada. No se seleccionan predictores en esta etapa.

## Fundamento y reproducibilidad

Se recupera el patrón de sumas y conteos acumulados del laboratorio `generar_dataset_modelo_gold(3).py` y las familias del antiguo `05_ingenieria_features.py`, con búsqueda retrospectiva y contexto de última valoración por jugador. Van Arem, Goes-Smit y Söhl (2025), *Forecasting the Future Development in Quality and Value of Professional Football Players*, pp. 11, 21–22, Figura 11, DOI: 10.3390/app15168916, respalda el interés de trayectoria de valor, edad, calendario y contexto de transferencias. No se replica ETV ni SciSkill; no se transfieren sus importancias como resultados de nuestro dataset.

```bash
python scripts/05_dataset_base.py
python -m unittest discover -s tests -v
```

## Resultados de ejecución y validación

- 655.694 filas, 41.494 jugadores, 135 columnas (14 originales + 121 nuevas). Se conservaron 482.988 etiquetas maduras, 18.510 provisionales y 154.196 NULL sin cambiar la etapa 04.
- Las 14 columnas de entrada se contrastaron exactamente en memoria; clave única, ningún filtro adicional.
- 13 tests unitarios pasaron (incluidos límites de ventanas, nulos, última fecha estricta y contexto económico sin duplicar jugadores). `python tests/verificar_dataset_base.py` contrastó 3.068 cantidades/fechas de 81 filas de la OBT con cálculos directos sobre Gold. No constituye una verificación exhaustiva de todas las columnas.
- Primera ejecución excedió el límite de 4 GiB de memoria al concatenar tablas; se resolvió habilitando copy-on-write, concatenación única y escritura en fragmentos de 10.000 filas. No se modificaron las fórmulas.
- Las coberturas de cada columna se incluyen en las tablas anteriores; destacan los minutos de selección (99,96% NULL), minutos totales en 365 días (64,68% NULL) y la mediana económica del club (2,64% NULL). Se preservan todas, para decidir después.

![alt text](image-14.png)

## Cierre de etapa y estado definitivo

La OBT de etapa 05 es la base histórica previa a depuración. La versión de modelado final se construye en 06–08 sin modificar Gold; véase [08_seleccion_features.md](08_seleccion_features.md).
