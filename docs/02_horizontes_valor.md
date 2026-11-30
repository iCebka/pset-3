# Etapa 02 — Horizontes de valoración (en revisión)

## Propósito y alcance

Describir la disponibilidad de valoraciones futuras observadas para 6 horizontes (3, 6, 9, 12, 18, 24 meses) y 7 tolerancias (15, 30, 45, 60, 65, 90, 120 días). No selecciona objetivo, población, fecha de inicio, métricas o modelos. Gold intacto. Sin transferencias ni filtros deportivos en esta etapa.

## Implementación

Se conserva la búsqueda por jugador con `np.searchsorted` de los laboratorios y `comun.py` de ambas versiones anteriores, cuyos scripts 02 son idénticos. Se conserva la fecha exacta de la candidata y su desviación firmada (fecha candidata menos fecha objetivo). Se usa mes calendario con `DateOffset`; solo fechas posteriores a la base; límites inclusivos; empate a favor de la anterior, provisional (el laboratorio favorecía la posterior). Se busca una vez por horizonte hasta 120 días, y se aplican las tolerancias menores como máscaras. El mínimo de camino corresponde estrictamente a (t,t+H], no se extiende a la candidata posterior al horizonte. Se mantienen los 655.695 registros, incluido el valor base cero, que no admite retorno relativo. Un valor futuro cero sí es válido.

Para cada combinación, ventana madura si t+H+delta <= 2026-06-12 (último registro de valoraciones, proxy de corte observable). Entre maduras: con candidata, serie terminada antes del límite inferior, hueco en caso contrario. Entre inmaduras: con candidata provisional o sin candidata. Estos son estados de observación en el snapshot, no estados de retiro ni etiquetas de clase. La cobertura se calcula como maduras con candidata / maduras. Utilizables = maduras con candidata y valor inicial positivo; no implica elegibilidad definitiva. Se comparan también sobre las mismas 544.932 fechas base cuya ventana H24 ±120 está madura (no usar como corte de modelado). La población emparejada puede variar incluso dentro de esta cohorte.

Para evitar inspeccionar retornos recientes antes de definir la evaluación, los retornos descriptivos agregados usan solo la cohorte común que madura hasta 2022-06-30 (325.558 observaciones de valor positivo). Es un corte conservador exploratorio, no un split final aprobado. Los resultados estructurales de cobertura sí usan el snapshot completo. El CSV intermedio contiene información futura de todas las filas, por lo que no se usa directamente como X y debe restringirse antes de cualquier análisis supervisado. No se afirma que el test histórico sea inexplorado.

## Resultados

Cobertura de ventanas maduras (%):

| H (meses) | ±15 | ±30 | ±45 | ±60 | ±65 | ±90 | ±120 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 3 | 12,07 | 21,57 | 28,45 | 36,25 | 39,55 | 58,45 | 77,42 |
| 6 | 30,71 | 51,28 | 65,43 | 73,75 | 75,99 | 84,10 | 87,62 |
| 9 | 12,57 | 23,13 | 33,74 | 44,55 | 48,41 | 75,48 | 87,93 |
| 12 | 36,19 | 52,01 | 61,79 | 70,55 | 73,22 | 81,80 | 85,25 |
| 18 | 25,95 | 44,86 | 57,15 | 65,58 | 68,15 | 77,69 | 81,57 |
| 24 | 29,25 | 45,91 | 55,29 | 63,86 | 66,30 | 74,90 | 79,06 |

A ±90, 6 y 12 meses ofrecen mejor cobertura y desviaciones absolutas medianas de 23 y 19 días. H3 tiene desviación mediana firmada +44 días, por lo que el horizonte efectivo suele ser más largo. H9 presenta desviación absoluta mediana de 51 días. H18 y H24 aumentan la frecuencia de terminación de series y reducen las fechas maduras. H12 pasa de 73,22% (65 días) a 81,80% (90) y 85,25% (120). Una tolerancia mayor permite observar más casos, a costa de aceptar más dispersión temporal. No basta para seleccionar objetivo.

En ±90 días, la cobertura H18 cae de 86,1% en 2021 a 69,6% en 2022 y 64,0% en 2023; H12 pasa de 88,0% a 83,0% y 68,5%. En 2024 mejora (84,2% y 91,5%). Los años finales solo representan las filas con ventana madura, no todo el año. No se ha identificado la causa de las caídas.

En la cohorte histórica común, los retornos emparejados H12 y H18 tienen mediana cero; los percentiles 10 son -42,86% y -50%. Las poblaciones emparejadas difieren; no es una comparación causal ni de capacidad predictiva.

## Archivos

- `data/processed/02_valuaciones_horizontes.csv`: 655.695 filas, 43 columnas. Se mantienen seis columnas Gold, `ULTIMA_VALORACION` y seis columnas por horizonte (`FECHA_OBJETIVO`, `FUT_FECHA`, `FUT_VALOR_EUR`, `DESV_DIAS`, `N_VALORACIONES`, `MIN_VALOR_CAMINO_EUR`, sufijo `_H{meses}`). Las candidatas corresponden a ±120, deben enmascararse según tolerancia y madurez. Todas las columnas añadidas son auxiliares retrospectivas, no features.
- `outputs/csvs/02_cobertura.csv`: 42 combinaciones, estados, cobertura y cohorte común.
- `02_cobertura_anual.csv`: desagregación por año base; `02_desviaciones.csv`: distribución de desviaciones de maduras con candidata; `02_cambios_historicos.csv`: distribución de retornos en cohorte histórica.
- Tres figuras de cobertura en `outputs/figs/`.
- `tests/test_objetivo.py`: empate, cero, límites, estados y comparación exhaustiva (400 filas sintéticas × 6 horizontes).

## Siguiente discusión (pendiente)

Cruzar disponibilidad prospectiva con ventanas retrospectivas de valoraciones, apariciones, eventos y transferencias; comparar periodos, ligas y jugadores; examinar fecha/procedencia del valor de mercado registrado en transferencias como posible complemento, sin confundirlo con el importe de transferencia. Reservar evaluación antes de los experimentos de objetivo. Todas las elecciones científicas siguen pendientes de aprobación.

![alt text](image-5.png)
![alt text](image-4.png)

![alt text](image-3.png)
![alt text](image-2.png)

Con estos resultados lo que pensamos es que pareciera que 6 meses es la mejor ventana y que luego le sigue 12 meses, al menos en coberturas de datos. También pareciera que 90 días es una ventana cuyo beneficio es notable y que incrementar a 120 no aporta tanto como pasar de 65 a 90, considerando que 120 es demasiado de tolerancia.

La duda ahora es si 6 meses se acepta como horizonte, pensando en acciones mas inmediatas y cercana a las ventanas de pases, o 12 como periodos de planificación anual más generales.


Información sobre el comportamiento económico alrededor de estas ventanas de compra se ha encontrado que:

![alt text](image-6.png)


También la literatura provee un dato interesante 

|Club y responsable|	Estrategia declarada|
|--|--|
|West Bromwich Albion — Andrew Nestor, 2025	|Planificación deportiva y financiera con una, dos o tres ventanas de anticipación.|
|Wolverhampton — Matt Hobbs, 2023	|Planificación de dos o tres ventanas y seguimiento de jugadores durante 18 meses o más.|
|Brighton — Sam Jewell, 2023	|Planificación de incorporaciones con dos o tres ventanas de anticipación.|
|Preston North End, 2022	|Presupuesto establecido antes del inicio de temporada y transformación de la plantilla durante varias ventanas.|

Es decir, la reacción inmediata en próxima ventana no es una completa prioridad o práctica común dentro de este negocio.


Se resuelve elegir 12 meses como horizonte por las principales siguientes razones:
- Mayor correspondencia con el ciclo de temporadas deportivas (8-10 meses), por lo que encaja con planeamiento anual económico de las insituciones deportivas y provee un mayor margen de maniobra.
- Comprende el comportamiento distinto entre ventanas alternantes.
- Existen trabajos en literatura que justifican también el uso de 12 meses.
- Los dias de tolerancia representan un 25% del total del horizonte de tiempo, en 6 meses representan un 50%, lo que no se encuentra ideal.

Se asume el riesgo de que un jugador puede perder valor durante los primeros meses y recuperarlo antes del final del horizonte, se considera que este comportamiento no es facil de capturar con 6 meses, pero que sí con 12 y 18, se termina eligiendo 12 por el balance que representa frente a 18 que son un año y medio antes de tener la primera posibilidad de evaluar la predicción.

![alt text](image-7.png)

## Cierre de etapa y estado definitivo

La elección H12 ±90 días se mantiene. La regla exploratoria por proximidad y desempate anterior no es la regla definitiva del target: 04 selecciona la última valoración observada en la ventana. Véase [04_dataset_objetivo.md](04_dataset_objetivo.md). Los CSV exploratorios 02 no están en la copia documental auditada; pueden regenerarse con el script 02 sobre Gold, en una copia separada para preservar la campaña.
