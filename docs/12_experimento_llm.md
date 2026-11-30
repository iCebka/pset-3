# 12. Experimento LLM mediante prompting

## Objetivo

Evaluar un LLM como clasificador few-shot del evento `TARGET_CAIDA30_12M`, como experimento diagnóstico independiente del ranking de candidatos y del tuning. Se conserva el esquema del laboratorio previo (30 ejemplos históricos etiquetados y 10 consultas), actualizado al objetivo H12 ±90/U30 y al protocolo temporal congelado.

## Diseño

- Fold fijo: 2021, último de la CV aprobada. El conjunto de test no se usa.
- Ejemplos: 15 positivos y 15 negativos, exclusivamente del train purgado del fold, con madurez anterior al inicio de validación.
- Consultas: 5 positivos y 5 negativos de su validación, sin mostrar las etiquetas ni la proporción de clases al LLM. Muestreo estratificado por observación, con restricción de jugadores distintos; no representa la prevalencia real. Semilla 7, orden mezclado, sin selección posterior según resultados.
- No se repiten jugadores dentro de ejemplos o consultas ni entre ambos grupos. El LLM recibe 17 variables legibles procedentes de CORE (valor actual en EUR en lugar de logaritmo; retornos y drawdown en porcentajes). No incluye identificadores reales, fechas, nombres, valores futuros ni target de las consultas. NA representa información desconocida. No se requiere API ni conexión desde Python.
- Comparación: las dos baselines y los siete candidatos en CORE y CORE_G2 sobre exactamente las mismas 10 observaciones, empleando los scores OOF guardados por etapa 11 para 2021, sin volver a entrenar. Dummy usa la prevalencia del train del fold; la heurística conserva su regla y usa sus probabilidades empíricas por grupo aprendidas en train para AUC/AP/Brier, como en etapa 10. Para los demás, umbral diagnóstico 0,5.
- El LLM devuelve probabilidades entre 0 y 1, en el orden C01–C10; son estimaciones declaradas por el modelo, no probabilidades calibradas. Se registran las métricas aprobadas y @10/20/30 % e igual K de la heurística. En muestra de 10 equivalen a 1, 2 y 3 alertas para los presupuestos fijos. Tiempo manual opcional, no comparable a latencia por lotes de la etapa 11. No existe entrenamiento local del LLM.
- La comparación es diagnóstica: distintos conjuntos de entradas, entrenamiento previo del LLM desconocido, muestra pequeña y artificialmente balanceada. AP, Brier, precision y métricas económicas no deben extrapolarse a la población; ningún resultado de esta muestra permite seleccionar un ganador general. El texto instruye no usar fuentes externas; no garantiza ausencia de conocimiento previo del LLM. Mantener una única respuesta original, sin pedir correcciones guiadas por etiquetas.

## Ejecución

Extraer el ZIP sobre la raíz existente del proyecto de etapa 11. No reemplaza los archivos anteriores. Se requiere el dataset 08, manifiestos 09 y todos los checkpoints OOF de etapa 11, en particular los 14 del fold 2021.

```bash
python scripts/12_experimento_llm.py generar
```

Abrir `outputs/artifacts/llm/prompt_llm.txt` y copiar únicamente su contenido a un chat nuevo, sin memoria/historial relevante y sin búsqueda web ni archivos adicionales. Registrar el nombre exacto del modelo usado (y fecha/configuración si se conoce). Guardar su respuesta, exactamente diez números separados por saltos de línea, en `outputs/artifacts/llm/respuestas_llm.txt`. No enviar el contrato ni CSV de auditoría al LLM. No editar el prompt. Si el modelo no cumple el formato, conservar la respuesta original y documentar cualquier repetición.

```bash
python scripts/12_experimento_llm.py evaluar --modelo-llm 'NOMBRE EXACTO DEL MODELO'
# Si se midió tiempo manual de respuesta, añadir --tiempo-s SEGUNDOS
```

El script verifica hashes del dataset/manifiestos, reconstruye la muestra determinista, valida el hash del prompt y reconcilia los scores OOF completos con sus métricas antes de seleccionar las 10 observaciones. Rechaza resultados faltantes, no finitos o desalineados. Si el código/protocolo cambia, archivar la carpeta `outputs/artifacts/llm` antes de generar una nueva ejecución. No cambiar la muestra después de observar los resultados.

## Entregables después de evaluar

- `outputs/csvs/12_llm_metricas.csv`: 17 filas (14 candidatos, 2 baselines, LLM).
- `outputs/csvs/12_llm_topk.csv`: cuatro presupuestos por modelo/configuración.
- `outputs/csvs/12_llm_predicciones.csv`: scores, alertas y etiquetas de los mismos casos para cada modelo.
- `outputs/csvs/12_llm_muestra_auditoria.csv`: claves, etiquetas y valores económicos, solo auditoría posterior.
- `outputs/artifacts/llm/{prompt_llm.txt,respuestas_llm.txt,contrato.json,evaluacion.json}`: trazabilidad de la ejecución. No compartir etiquetas o índices con el LLM que predice.

Se recibieron y evaluaron las respuestas reales de GPT-6.2; el cierre está en [12_cierre_experimento_llm.md](12_cierre_experimento_llm.md). El tracking se completó en etapa 13. No se fabricaron respuestas.

## Verificación de entrega

Se ejecutó la generación sobre el dataset 08 y los manifiestos originales, con comprobación de 30/10 casos, clases balanceadas, separación por jugador y maduración. Tres pruebas unitarias nuevas pasaron. Se probó la ruta de evaluación en un directorio temporal con scores sintéticos y los 12 checkpoints convencionales disponibles localmente; no se conservaron esos resultados. La copia local parcial de etapa 11 carece de los dos checkpoints MLP de 2021, por lo que la comparación completa de 17 configuraciones requiere los archivos de la ejecución del usuario. El evaluador normal exige los 14 checkpoints de candidatos y no los sustituye.

## Cierre de etapa y estado definitivo

Experimento concluido, separado de los candidatos de tuning. GPT-6.2 AUC 0,60, AP 0,5783 sobre diez consultas; registro en MLflow de prompt/respuesta y métricas. Para reproducir el resultado histórico conservar la respuesta archivada, no pedir nuevas respuestas y presentarlas como las originales.
