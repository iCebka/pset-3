# Etapa 03 — Cobertura conjunta y elección del umbral (en revisión)

## Alcance
H12 ±90 aprobado. Esta versión sustituye el script exploratorio anterior por un análisis exclusivamente descriptivo: no entrena modelos, no calcula métricas predictivas, no construye features provisionales ni asigna folds. Se conservan los análisis de cobertura, umbral, bandas, piso, censura, transferencias y camino. Los resultados supervisados anteriores permanecen como antecedente separado en `pset3_etapa03_objetivo.zip`; no forman parte de esta entrega ni de la futura comparación definitiva de modelos.

## Protocolo descriptivo
- Corte provisional: 2023-07-01; los agregados de cambios de valor se limitan a fechas base desde 2014-01-01 y fecha de madurez (`t+12 meses+90 días`) estrictamente anterior al corte. No constituye el split final. Parte de los datos recientes ya fue examinada en versiones anteriores.
- Desarrollo descriptivo: 327.641 filas, 279.316 etiquetables; el inicio provisional permite aproximadamente un año retrospectivo desde el comienzo de apariciones. Se excluye únicamente el valor inicial no positivo del cálculo relativo; un futuro de cero es válido. No se imputan etiquetas.
- Cobertura estructural: snapshot completo, por año, liga y escenarios de inicio. Los agregados de retorno y comparación de transferencias usan el periodo descriptivo anterior al corte. La distinción de hueco y terminación usa la última fecha del snapshot completo, solo descriptivamente.
- Cinco umbrales: 20/30/40/50/60%, misma población. Comparación inclusiva `100*V_fut <= (100-u)*V_actual`. Los indicadores de umbral son máscaras temporales en memoria, no etiquetas persistentes. Los conteos retrospectivos en [t-w,t) miden presencia de registros, no actividad real ni cobertura completa.
- U30 es el candidato de interés; no se congela su elección ni se utiliza la facilidad predictiva como criterio de esta etapa.

## Cobertura conjunta
Desde 2014 hay 403.445 observaciones etiquetables en todo el snapshot; 144.854 (35,90%) con al menos una valoración previa, una aparición y un evento como PLAYER_ID en los 365 días anteriores. Desde 2013: 419.935 y 152.932 (36,42%); desde 2018: 299.254 y 101.678 (33,98%); desde 2022: 131.366 y 42.425 (32,29%). Retrasar el inicio no mejora sistemáticamente la cobertura. En desarrollo, 58.344/104.841/126.227 cumplen las tres fuentes en ventanas de 180/365/730 días. Solo 24.290 cumplen además transferencia previa a 365 días. Presencia no equivale a cobertura completa; exigir eventos excluiría gran parte de la población y sesgaría por liga. Por ejemplo GB1 61,02%, ES1 54,61%, BRA1 7,61%, ARG1 2,25% de cobertura conjunta entre etiquetables desde 2014. Propuesta: no imponer cobertura deportiva o transferencias como filtro general; mantener variantes y evaluar por segmentos más tarde. Inicio y población siguen pendientes.

## Transferencias
123.708 filas anteriores a la reserva, 65.977 con valor registrado. Se agrupan por jugador-fecha (sin fechas conflictivas entre valores conocidos); comparación con última valoración anterior o simultánea: 65.820 de 65.822 pares con antecedente coinciden (99,997%), antigüedad mediana 53 días entre coincidencias; 1.252 pares exactos en fecha y todos iguales. Evidencia de que el campo reproduce valoración previa, no observación independiente fechada en el movimiento. H12 ±90 en desarrollo encuentra 38.164 candidatas de transferencia, 34.089 con ambas fuentes y 4.075 adicionales sin candidata válida de valoraciones. No se propone incluirlas: su fecha puede datar artificialmente una estimación anterior. El precio de transferencia es una magnitud distinta. 40.948/327.641 observaciones de desarrollo tienen siguiente movimiento en 6m; 68.466 en 12m. Conteos por observación, no transferencias únicas ni oportunidades contrafactuales. Por mes, julio 51.091 y enero 24.845 movimientos en el histórico anterior a la reserva; mezcla años, ligas y tipos, sin inferir causalidad.

## Umbrales
| Umbral | Positivos | Jugadores distintos con positivo | Prevalencia | Caída mediana EUR | Fracción de magnitud de caídas observadas |
|---|---:|---:|---:|---:|---:|
|20|87.943|21.032|31,49%|300.000|88,73%|
|30|59.475|17.758|21,29%|350.000|69,58%|
|40|39.315|14.354|14,08%|425.000|51,63%|
|50|26.469|11.378|9,48%|450.000|34,54%|
|60|10.861|6.063|3,89%|600.000|15,56%|

Hay 114.244 observaciones con caída estrictamente positiva de valor (40,90% de las 279.316 etiquetables). La fracción de magnitud observada es la suma de diferencias positivas de valor en las filas que superan el umbral, dividida por la suma de todas las caídas. No mide dinero recuperable, pérdida de una cartera, ni impacto causal; un jugador puede aparecer varias veces con ventanas solapadas. Los conteos de jugadores distintos no son aditivos entre umbrales o tramos.

### Tramos de depreciación mutuamente excluyentes
| Tramo (%) | Observaciones | Caída mediana EUR | Fracción de magnitud de todas las caídas |
|---|---:|---:|---:|
| >0 a <20 |26.301|100.000|11,27%|
|20 a <30|28.468|200.000|19,15%|
|30 a <40|20.160|250.000|17,95%|
|40 a <50|12.846|400.000|17,09%|
|50 a <60|15.608|400.000|18,98%|
|≥60|10.861|600.000|15,56%|

U30 incluye el 52,06% de las observaciones con cualquier caída y el 69,58% de su magnitud acumulada; U40 incluye el 34,41% y el 51,63%. Pasar de U30 a U40 excluye 20.160 observaciones (33,90% de positivos U30), con caída mediana de 250.000 EUR. Pasar de U20 a U30 excluye 28.468 observaciones con mediana de 200.000 EUR. U30 propone un compromiso de severidad y amplitud de evento, no un óptimo financiero demostrado. U20 puede ser útil si el coste de revisión es bajo; U40 enfatiza severidad. No se necesitan modelos para esta comparación.

Pisos: U40 sin piso 279.316 y 39.315 positivos; >100k 243.302 y 36.657; >250k 194.853 y 31.771; >500k 133.032 y 24.503. El grupo <=100k no es el de mayor prevalencia en esta cohorte (U40 7,38%, frente a 21,11% en 1–5M). La mediana de pérdida U40 va de 50k en <=100k a 5M en >5M. Se propone no excluir bajos valores solo por granularidad; conservar segmentación por banda y considerar importancia económica. No se evalúa causalmente ruido ni se reentrena por piso. Sumas de pérdidas en CSV acumulan observaciones repetidas y no representan pérdida de cartera ni dinero ahorrable.

Censura: 279.316 etiquetables (edad mediana 24,74, valor 500k, apariciones previas 43,50%), 33.383 huecos (23,64, 250k, 27,47%), 14.942 series terminadas antes de ventana (30,74, 150k, 27,39%). La categoría serie terminada se refiere al snapshot y no confirma retiro. No imputar objetivos desconocidos como negativos.

Camino: mínimo estrictamente en (t,t+12m], no se incluye automáticamente la candidata posterior. Entre 279.316 filas con valoración puntual, 270.838 tienen al menos una valoración en el camino y 8.478 no. En U30, con ambos observables, 46.051 son positivos en ambos, 4.278 solo por camino, 11.953 solo por punto y 208.556 negativos en ambos; 1.471 de los casos con camino desconocido son positivos por punto. No interpretar toda discordancia como reversión. La definición puntual sigue aprobada.

## Evidencia y reproducción
`python scripts/03_experimento_objetivo.py` después de 02. CSV `03_cobertura_*`, `03_transferencias_*`, `03_umbrales*`, `03_pisos`, `03_censura`, `03_camino_vs_punto`; figuras de cobertura conjunta, prevalencia, tramos y severidad. No crea nuevo dataset persistente, únicamente evidencia agregada. No requiere scikit-learn ni threadpoolctl. Las etapas 01 y 02 se conservan. Las fechas, umbral definitivo y población siguen pendientes de aprobación.

## Decisión: umbral de depreciación

Se resuelve elegir un umbral de depreciación del **30 %**, a partir del análisis descriptivo de las 279.316 observaciones etiquetables del periodo de desarrollo.

Sea $V_{i,t}$ el valor de mercado inicial del jugador $i$ y $V_{i,t^*}$ su valoración futura seleccionada a 12 meses con una tolerancia de ±90 días. La depreciación relativa y monetaria de cada observación se definen como:

$$
d_{i,t}=\frac{V_{i,t}-V_{i,t^*}}{V_{i,t}}, \qquad L_{i,t}=\max(0,V_{i,t}-V_{i,t^*})
$$

La decisión se fundamenta en los siguientes indicadores:

- **Magnitud monetaria.** Se calcula la mediana de $L_{i,t}$ entre las observaciones con $d_{i,t}\geq u$, así como la proporción de la magnitud monetaria acumulada de todas las depreciaciones comprendida por el umbral:

  $$
  C(u)=\frac{\sum_{(i,t):\,d_{i,t}\geq u} L_{i,t}}{\sum_{(i,t):\,d_{i,t}>0} L_{i,t}}\times100
  $$

  El umbral del 30 % presenta una depreciación monetaria mediana de 350.000 € y comprende el 69,58 % de la magnitud acumulada de las depreciaciones observadas. Incrementarlo al 40 % reduciría esta proporción al 51,63 % y excluiría 20.160 observaciones con una depreciación monetaria mediana de 250.000 €. Estas cantidades representan caídas del valor de mercado por observación, no pérdidas financieras realizadas ni ahorros potenciales; un jugador puede contribuir varias veces.

- **Prevalencia.** Para el conjunto $\mathcal D$ de observaciones etiquetables, se define como el porcentaje que satisface la condición de depreciación mínima:

  $$
  P(u)=\frac{\sum_{(i,t)\in\mathcal D}\mathbf{1}(d_{i,t}\geq u)}{|\mathcal D|}\times100
  $$

  Para $u=0.30$, se obtienen 59.475 positivos de 279.316 observaciones, equivalentes al 21,29 %. Esto permite conservar una representación considerable de la clase positiva sin el desbalance más pronunciado de los umbrales superiores.

Es simplemente el porcentaje de observaciones del dataset que presentan el evento que queremos predecir.

- **Prevalencia anual.** Se calcula la misma proporción restringiendo el conjunto a las observaciones cuya fecha inicial pertenece al año $a$, denotadas por $\mathcal D_a$:

  $$
  P_a(u)=\frac{\sum_{(i,t)\in\mathcal D_a}\mathbf{1}(d_{i,t}\geq u)}{|\mathcal D_a|}\times100
  $$

  Para el umbral del 30 %, la prevalencia anual oscila entre el 18,86 % y el 24,47 %, con una desviación estándar de 2,13 puntos porcentuales. La clase positiva mantiene así una presencia considerable a lo largo del periodo examinado.

| Umbral | Positivos | Prevalencia | Depreciación mediana | Cobertura monetaria | Prevalencia anual mín.–máx. |
|---|---:|---:|---:|---:|---:|
| 20 % | 87.943 | 31,49 % | 300.000 € | 88,73 % | 27,75–38,58 % |
| **30 %** | **59.475** | **21,29 %** | **350.000 €** | **69,58 %** | **18,86–24,47 %** |
| 40 % | 39.315 | 14,08 % | 425.000 € | 51,63 % | 12,64–16,64 % |
| 50 % | 26.469 | 9,48 % | 450.000 € | 34,54 % | 8,20–11,68 % |
| 60 % | 10.861 | 3,89 % | 600.000 € | 15,56 % | 2,99–4,86 % |

Se considera que el 30 % representa un balance adecuado entre severidad económica, cobertura de las depreciaciones y disponibilidad de observaciones positivas. Por tanto, se establece como objetivo la depreciación de al menos el 30 % del valor de mercado a 12 meses (±90 días):

$$
Y_{i,t}=\begin{cases}
1 & \text{si } V_{i,t^*}\leq 0.70V_{i,t},\\
0 & \text{si } V_{i,t^*}>0.70V_{i,t},\\
\mathrm{NA} & \text{si el objetivo no es determinable.}
\end{cases}
$$

La decisión se fundamenta en evidencia descriptiva, sin recurrir al rendimiento de modelos predictivos.

## Cierre de etapa y estado definitivo

U30 quedó aprobado. El umbral y horizonte permanecen congelados; 04 sustituyó el emparejamiento por proximidad por última observación dentro de ventana, y 09 fijó la población y particiones definitivas. No se reabre la elección con resultados de test. Los CSV agregados 03 no están en la copia documental auditada; las figuras y este informe preservan la evidencia disponible.
