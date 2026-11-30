# Registro de decisiones

> Registro cronológico. Las propuestas y pendientes de las etapas tempranas describen su estado en ese momento; las decisiones definitivas del cierre (04–16) prevalecen.

## Aprobadas (etapa 00)

- Arquitectura de 16 etapas acordada; ejecución incremental y revisión conjunta antes de continuar.
- Gold (cuatro dimensiones y cuatro hechos) y ELT del PSet #2 congelados. La OBT de eventos se sustituye por una OBT de modelado construida desde Gold.
- Objetivo de negocio: reducir en un 50 % la proporción de transferencias económicamente desfavorables (ventas por importe inferior o igual al de adquisición) mediante identificación anticipada del riesgo de depreciación e incorporación de esta información en decisiones de plantilla. Meta de impacto real, no resultado demostrado offline.
- Predicción: probabilidad de depreciación del valor de mercado de un jugador de al menos u% a H meses, usando una valoración observada cercana con tolerancia delta.
- Acción: ranking y alertas para priorizar revisión humana de retención, renovación, cesión o venta.
- Mantener la heurística del PSet #1 como baseline de negocio; formalización pendiente.

## Decisiones aprobadas (etapa 01)

- No utilizar `CONTRACT_EXPIRATION_DATE` como feature de la OBT final: no existe historial que garantice su disponibilidad en el instante de predicción.
- Conservar las alturas anómalas en la OBT inicial; tratar los atípicos durante la etapa correspondiente. Queda pendiente decidir si se invalida la celda o se excluye la observación.
- Conservar `FOOT`, `SUB_POSITION`, `IS_STARTER` e `IS_CAPTAIN` inicialmente, incluidos sus nulos; evaluar imputación o exclusión según evidencia e importancia de las variables.
- `TRANSFER_FEE = 0`: interpretar como operación sin costo registrado; `NULL`: importe desconocido. No sustituir nulos por cero.
- Conservar las transferencias; posponer las decisiones sobre su tratamiento temporal.
- Conservar `MINUTE = -1` como estado especial heredado de Silver; posponer su tratamiento analítico.
- Utilizar la valoración actual exacta observada como referencia; definir después su elegibilidad, especialmente el valor cero.
- Documentar la escasa cobertura de determinadas ligas y el tratamiento de sus jugadores como limitación del modelo.
- Mantener Gold inmutable y no realizar cambios adicionales en esta etapa.

### Aclaración de integridad referencial

En `fact_transfer` existen 92.724 destinos sin correspondencia en `dim_club` (52,95 %), con 12.409 identificadores distintos. No hay destinos nulos ni identificadores no positivos. Por tanto, ausencia de correspondencia no equivale a ausencia de club; puede incluir entidades especiales cuya semántica no puede determinarse solo con Gold. Se preservan los identificadores. Los orígenes presentan 109.654 registros sin correspondencia, 16.608 identificadores distintos y tampoco tienen nulos ni identificadores no positivos.

## Decisiones aprobadas (etapa 02)

- Horizonte definitivo: **12 meses calendario**. No se exige continuidad con la formulación del PSet #1.
- Tolerancia: **±90 días**, aproximadamente 25 % del horizonte nominal. La cobertura madura de H12 aumenta de 73,22 % con ±65 días a 81,80 % con ±90 y 85,25 % con ±120; se prefiere el compromiso de ±90 días.
- Justificación de negocio: el horizonte anual se corresponde con un ciclo de temporada deportiva y de planificación económica, ofrece margen de maniobra y comprende el comportamiento diferenciado de ventanas de transferencias alternantes. Las prácticas declaradas por responsables de West Bromwich Albion, Wolverhampton, Brighton y Preston North End ilustran la planificación de varias ventanas; la reacción en la siguiente ventana no es la única prioridad. Existe un antecedente académico que justifica un horizonte anual para predecir la evolución del valor y calidad de jugadores (*Forecasting the Future Development in Quality and Value of Professional Football Players*, 2025, https://www.mdpi.com/2076-3417/15/16/8916).
- Frente a H6, H12 reduce la amplitud relativa de la tolerancia (aprox. 25 % frente a 50 %) y permite mayor anticipación. Frente a H18, reduce el retraso de evaluación y conserva más observaciones etiquetables (482.988 frente a 441.991 con candidata madura en el universo histórico, antes de fijar elegibilidad). La maduración conservadora de H12 es 12 meses + 90 días, frente a 18 meses + 90 días de H18.
- Se acepta el riesgo de que una caída intermedia se revierta antes de la fecha objetivo. H12 permite estudiar cambios de mayor recorrido que H6, pero la definición puntual no detecta necesariamente caídas transitorias en ningún horizonte. No se cambia la definición puntual del objetivo por esta razón.
- H6, H18 y los demás horizontes quedan como antecedentes descriptivos, no candidatos para reabrir la elección del horizonte en etapa 03. El umbral de depreciación sigue pendiente.

## Pendientes históricos de aprobación (etapas 01–02)

- Discutir, después de `02_horizontes_valor.py`, la cobertura temporal conjunta de valoraciones, apariciones, eventos de partido y valoraciones futuras. Estudiar separadamente si las transferencias futuras aportan evidencia y bajo qué definición; no equiparar automáticamente precio de transferencia con valor de mercado.
- Tratamiento temporal de transferencias, elegibilidad de observaciones, tratamiento de atípicos, nulos y estados especiales; decisión de inclusión de features.

- Grano exacto de OBT, umbral, elegibilidad, fecha de inicio, particiones, métricas, variables y modelos.
- Antes de los experimentos supervisados definitivos: determinar y reservar el periodo de evaluación; los experimentos históricos ya consultaron parte de los datos recientes. No presentar ese periodo como completamente inexplorado.

## Etapa 02 — detalles técnicos y pendientes

- Se ejecutó análisis descriptivo de 42 combinaciones, sin fijar H, u ni delta durante su ejecución; H y delta se aprobaron posteriormente. Desempate provisional a favor de fecha anterior; conservar fecha y valor futuro exactos, incluso cero; estado de madurez separado de disponibilidad.
- El corte 2022-06-30 restringe exclusivamente los agregados descriptivos de retornos, no constituye el split aprobado. Cobertura estructural del snapshot completo. No utilizar columnas auxiliares de información futura como X.
- Antes de etapa 03, discusión de cobertura temporal conjunta y posibles valoraciones de transferencias, y reserva de evaluación.

## Etapa 03 — propuesta pendiente de aprobación
- H12 ±90 permanece congelado. Comparación de umbrales 20–60%; U30 candidato propuesto, U40 alternativa, sin fijar todavía el umbral.
- Cobertura: inicio provisional 2014 para experimentos; evaluar población desde 2013/2014, no imponer presencia de todas las fuentes (fuerte sesgo por cobertura de liga). No se congela el inicio ni elegibilidad final.
- Transferencias: 65.820 de 65.822 valores asociados coinciden con última valoración anterior/simultánea; mediana de antigüedad 53 días. Se propone no usar como sustituto de valoración futura. Precio de transferencia tampoco es etiqueta. Mantener transferencias históricas como fuente candidata.
- Corte descriptivo provisional 2023-07-01, madurez completa anterior al corte; no se definen folds ni se entrena en etapa 03. Periodo reciente ya expuesto en versiones anteriores, no test virgen. Fechas finales pendientes.
- Propuesta sin piso de valor distinto de >0 para retorno relativo; no imputar objetivos faltantes. Toda decisión nueva de etapa 03 queda pendiente de revisión.

## Etapa 03 — refactorización aprobada
- Etapa exclusivamente descriptiva y exploratoria, sin entrenamiento ni features provisionales. Los resultados supervisados de la versión anterior se conservan como antecedente externo; la experimentación de modelos corresponde a las etapas posteriores. U30 es candidato de interés, sin aprobación definitiva explícita.

## Cierre de etapa 03 — aprobado
- Umbral definitivo: **30 %** (H12_U30 ±90 días). La justificación descriptiva aprobada se conserva en [03_experimento_objetivo.md](03_experimento_objetivo.md). No se reabre la comparación de umbrales ni se utilizan las métricas predictivas anteriores para justificar la decisión.

## Etapa 04 — materialización y decisiones técnicas para revisión
- Una fila por valoración Gold (`PLAYER_ID`, `VALUATION_DATE`); preservar las 655.695 filas, sin piso monetario, filtro temporal ni filtro deportivo en esta tabla intermedia. No equivale a la población definitiva de modelado.
- Objetivo `TARGET_CAIDA30_12M`: valor inicial positivo, candidata observada de `fact_player_valuation` dentro de ±90 días, ventana madura, comparación inclusiva en euros enteros `100*V_fut <= 70*V_actual`. El valor inicial cero queda sin etiqueta; un futuro cero sí puede ser positivo. Se preservan los estados desconocidos/inmaduros sin imputarlos. Transferencias no sustituyen valoraciones en esta implementación (decisión técnica fundamentada en 03, para revisión).
- Propuesta inicial, sustituida en revisión de etapa 04: el emparejamiento por proximidad y desempate anterior se mantiene exclusivamente para 02–03. No crear `SPLIT`, no seleccionar features, no computar distribución de clase del periodo reservado. Metadatos futuros/estados no entrarán en X. La cohorte 2014–madurez anterior a 2023-07-01 se usa solo para reconciliar 03.
- Pendientes: inicio y elegibilidad de la población definitiva (incluida cobertura), esquema OBT, restricciones históricas de transferencias, validación y holdout, métricas y tratamiento de valores faltantes/atípicos. No presentar el periodo previamente consultado como holdout virgen.

## Cierre de etapa y estado definitivo

- **04 (target definitivo):** H12_U30 ±90 días, última valoración observada de la ventana inclusiva, posterior a t. Valor inicial >0, comparación inclusiva `100*V_fut <= 70*V_actual`, ventana madura; desconocidos/provisionales no son etiquetas definitivas. Sin transferencias como proxy. La revisión conserva 655.694 valoraciones con valor inicial mayor que cero (una valoración inicial cero se excluye).
- **05–06 (OBT y depuración):** grano jugador-fecha; agregaciones retrospectivas, atributos estáticos no historizados excluidos de X por defecto. 135 columnas; exclusión de 89 filas por altura conocida <100 cm o edad fuera de [15,45]. Se conservan colas económicas válidas, nulos y eventos con minuto −1 como estado especial. 655.605 filas y 279.306 etiquetadas de desarrollo tras depuración.
- **07–08 (features):** 108 derivadas, 243 columnas intermedias, 49 predictores CORE + 4 opcionales G2 y 15 auxiliares. Selección por evidencia de asociación/cobertura y redundancia sobre todo desarrollo (posible optimismo en CV); no usar metadatos futuros en X.
- **09 (protocolo):** inicio 2014, corte 2023-07-01, snapshot 2026-06-12; 279.306 train, 63.083 test, 61.021 purga. Ventanas expansivas 2018–2021, maduración estrictamente anterior a inicio de evaluación, semilla 42. Holdout congelado para este protocolo, no históricamente virgen. Imputación, escalado y one-hot aprendidos solo en train de cada fold dentro de Pipeline/ColumnTransformer.
- **10–12:** Dummy prior y regla literal edad >30 o reducción de minutos >1/3 entre ventanas de 180 días (con datos válidos); siete algoritmos y dos sets, 56 ajustes. AUC principal, AP, Brier, recall, precision, F1/F2, cobertura y depreciación no alertada, tiempos. LLM few-shot separado, 30 ejemplos y 10 consultas; no participa en tuning.
- **13:** HGB/CatBoost/RF, 30 ensayos CORE cada uno, cinco G2 y cinco CORE ponderados por algoritmo, 120 configuraciones/480 ajustes. No se añade Grid Search. Se comparan p y p × V a idéntico K; la ponderación no mejora cobertura por exposición frente a sus pares. Tracking real de las etapas anteriores y nuevas corridas; 140 corridas al cierre de 13.
- **14:** admisibilidad por delta AUC ≥ SD del mejor default del algoritmo; banda competitiva de una SD del mejor admisible, ordenar por cobertura p × V a igual K y escoger dos algoritmos distintos. 134 → 34 → 24 → 2. RF CORE #23 y HGB CORE default, sin balanceo, congelados antes de test. Control solo valor para separar el aporte predictivo. Política top-K por p × V con K igual a alertas literales de la regla del lote; desempate por identidad/fecha/semilla. Sin costes unitarios de intervención conocidos.
- **15:** dos fits definitivos sobre desarrollo; holdout evaluado una vez por finalista; sin reoptimizar selección. RF AUC 0,777114 / CM 87,9190 %, HGB AUC 0,775905 / CM 87,9704 %; 13.628 alertas. Reducción de depreciación objetivo no alertada vs regla 78,58 % / 78,68 %, no ahorro efectivo ni KPI transaccional.
- **16:** `transfermarkt-depreciacion-modelo`, versión 1 champion RF y versión 2 challenger HGB. 142 corridas FINISHED. Restauración de snapshot de 1,7 GiB con SHA-256 correcto en volumen Docker independiente (misma máquina); reproducción de ambos alias y versiones sin nuevos fits.
- **Entrega:** documentación y notebooks consolidados sin cambiar datos, contratos, modelos ni código experimental. Resultados centrales en [17_resultados_finales.md](17_resultados_finales.md). Pendiente distribuir los datos/artefactos autorizados y verificar desde un clon limpio externo; no quedan decisiones experimentales abiertas.
