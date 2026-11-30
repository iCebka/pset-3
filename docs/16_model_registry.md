# 16 — Model Registry y portabilidad

## Decisión definitiva

Random Forest CORE #23 sin balanceo = champion; HGB CORE default = challenger. Se conserva el orden de CV congelado. En holdout (63083 filas, 13463 positivas) ROC-AUC 0.777114 y 0.775905; cobertura monetaria 87.9190% y 87.9704% con 13628 alertas. Heurística 43.5890%; solo valor 84.9320%. La reducción de depreciación objetivo no alertada vs heurística es 78.5840% y 78.6751%. No representa pérdidas transaccionales ni ahorros realizados; las observaciones pueden repetir jugadores.

## Registro y reproducción

Desde `deliver/`, misma venv y MLflow activo:

```bash
python scripts/16_model_registry.py --hilos 4
```

Valida hashes de etapas 14–15, código y protocolo, 142 corridas, exactamente dos finales, origen de logged models y métricas. Registra versiones del modelo `transfermarkt-depreciacion-modelo` desde las URI `models:/m-...` ya existentes, no ajusta ni crea corridas nuevas. No supone números de versión. Reutiliza versiones por tag de corrida final, comprueba origen y no sobrescribe alias incompatibles. Comprueba probabilidades contra NPZ original descargado de la corrida (hash y claves), métricas y política; publica alias champion/challenger y vuelve a verificar desde ambos alias. No cambia el criterio según holdout. El notebook `06_reproducibilidad.ipynb` ejecuta el modo de verificación (no registra nuevas versiones, no cambia alias ni entrena). Genera `16_registry.csv`, `16_reproduccion.csv`, `outputs/artifacts/registro/registry.json` y refresca `docs/corridas.csv` desde search_runs.

Uso (el modelo devuelve probabilidades, no alertas):

```python
import mlflow
import mlflow.sklearn
from src.registro_final import seleccionar_lote
mlflow.set_tracking_uri('http://localhost:5000')
mlflow.set_registry_uri('http://localhost:5000')
m = mlflow.sklearn.load_model('models:/transfermarkt-depreciacion-modelo@champion')
# lote: DataFrame con features CORE, PLAYER_ID, VALUATION_DATE,
# MARKET_VALUE_IN_EUR, EDAD, MINUTOS_180D y MINUTOS_180D_ANTERIORES.
# No necesita FUT_VALOR_EUR ni TARGET_CAIDA30_12M.
alertas = seleccionar_lote(m, lote)
```

El lote debe contener claves únicas y features construidas como en etapas 05–08. El umbral depende del lote, no es 0.5 ni un umbral monetario fijo. El contrato de la política está también en los artefactos de la corrida final y en los tags de versiones. Usar solo modelos/archivos de confianza (cloudpickle).

## Exportación consistente

No ejecutar durante entrenamientos ni escrituras. La configuración existente usa volumen Docker en `/mlflow`, `tracking.db` y `artifacts/`. El script detiene solo MLflow, copia el volumen, verifica integridad SQLite, reinicia el servicio y comprime la copia. Conserva WAL/SHM si existen. Necesita espacio temporal para copia y comprimido. No elimina el volumen. No modifica compose.

```bash
bash scripts/export_mlflow.sh
```

Genera `mlflow/snapshot.tar.gz` y `mlflow/snapshot.tar.gz.sha256`. Si ya existen, se niega a sobrescribir; usar otro nombre explícito. No agregar a Git normal sin comprobar tamaño y límites; distribuir por Git LFS si hay cuota o mediante un artefacto externo con checksum. El snapshot incluye historial, datos y modelos serializados de MLflow; compartir solo con destinatarios autorizados. No incluye el dataset completo Gold ni los CSV procesados del repositorio.

## Restauración en clon limpio

Con mismo Dockerfile, compose y dependencias. Descargar snapshot y checksum a `mlflow/` (o pasar ruta explícita a import). No iniciar servidor antes de restaurar; el script crea contenedor si falta y exige un volumen completamente vacío. No elimina ni sobrescribe estado existente. Usar otra identidad de proyecto Compose si se prueba en la misma máquina (p. ej. `export COMPOSE_PROJECT_NAME=deliver_restore`); puerto 5000 debe estar libre y los volúmenes no deben tener nombre global fijo en Compose. Si falla una restauración parcial, usar otro volumen nuevo y conservar el original.

```bash
# en el clon, con el servidor original detenido si se comparte puerto
bash scripts/import_mlflow.sh
docker compose up -d mlflow
curl --fail http://localhost:5000/health
python scripts/16_model_registry.py --hilos 4 --solo-verificar
```

Los modelos y la interfaz funcionan sin el dataset completo; la verificación de métricas necesita además los datos originales, `08_dataset_modelo.csv`, los manifiestos/contratos 09/14/15, los JSON de metadatos fit/predict y CSV finales, código exacto y entorno Python. No necesita los joblib ni NPZ locales: NPZ originales se recuperan de MLflow. El notebook 06 debe ejecutarse y guardarse con resultados en el entorno final. El snapshot y los datos se distribuyen separadamente si superan límites de Git. La descarga efectiva de artefactos, los alias y la restauración en una segunda máquina deben validarse localmente; no se ha accedido al Docker/MLflow real desde el entorno de generación.

## Cierre de etapa y estado definitivo

El 29-11-2026 se verificaron versiones 1/2 y alias champion/challenger: AUC 0,777114/0,775905; CM 0,879190/0,879704; diferencias máximas 3,33e-16/0. Se exportó `snapshot.tar.gz` (1,7 GiB según ls -lh) y el checksum fue OK. Se creó `pset3-restore-check_mlflow_data` como volumen separado, se restauró el snapshot y se verificaron las 142 corridas y los dos alias con `--solo-verificar`. Luego se reactivó el servidor original y se repitió la comprobación. No hubo entrenamientos nuevos. El servidor Docker observado usa Python 3.13; el cliente de entrenamiento y reproducción, Python 3.14.10. Falta validar la entrega completa en un clon externo con los datos/contratos distribuidos. El notebook 06 consolidado tiene modo en vivo por defecto y modo offline explícito para consultar los CSV históricos.
