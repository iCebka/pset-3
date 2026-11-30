# Transfermarkt — Predicción del riesgo de depreciación

**USFQ · Ciencia de Datos · PSet 3**

Pipeline reproducible de clasificación binaria para apoyar la revisión de jugadores con riesgo de depreciación de su valor de mercado. El proyecto parte de la capa Gold construida en el PSet 2; la experimentación utiliza datos retrospectivos y validación temporal. El modelo no predice el precio efectivo de una transferencia ni recomienda automáticamente vender un jugador.

**Reporte**: docs/PSet3_memo_silva_santellan_almeida_torres.pdf

**CSV Corridas**: docs/corridas.csv

## Resultados principales

| Métrica en holdout | Champion: Random Forest CORE #23 | Challenger: HGB CORE default |
|---|---:|---:|
| ROC-AUC | 0,777114 | 0,775905 |
| Average Precision | 0,520457 | 0,514925 |
| Brier | 0,138012 | 0,137884 |
| Cobertura monetaria a igual presupuesto | 87,9190 % | 87,9704 % |
| Reducción de depreciación objetivo no alertada vs heurística | 78,58 % | 78,68 % |
| Tiempo de entrenamiento (s) | 30,26 | 15,19 |

Desarrollo: 279.306 observaciones; holdout: 63.083 observaciones, 13.463 positivas. La heurística original genera 13.628 alertas y cubre 43,5890 % de la depreciación objetivo; ordenar solo por valor cubre 84,9320 %. Los modelos añaden aproximadamente tres puntos porcentuales de cobertura sobre esta última referencia. El orden de preferencia se congeló en CV antes del holdout. Los importes son agregados de valoraciones históricas, no ahorro realizado ni evidencia directa del KPI original de reducir en 50 % las transferencias desfavorables.

**Resultados detallados:** [docs/17_resultados_finales.md](docs/17_resultados_finales.md). **Decisiones:** [docs/00_decisiones.md](docs/00_decisiones.md).

## Objetivo y protocolo

Cada fila representa una valoración de un jugador en una fecha t. Se etiqueta Y=1 si la última valoración observada dentro de la ventana inclusiva del aniversario de 12 meses ±90 días disminuye al menos 30 % respecto al valor actual (positivo); Y=0 en caso contrario cuando existe etiqueta definitiva. No se imputa Y. Solo se usan características retrospectivas disponibles en la fecha base. La etiqueta se considera madura cuando termina la ventana completa.

Se reservó el corte 2023-07-01, con datos de desarrollo desde 2014 y snapshot de valoraciones 2026-06-12. Las etiquetas de entrenamiento deben madurar antes del inicio de la evaluación. Se emplearon cuatro folds temporales expansivos (2018–2021), purga temporal, semilla 42 y preprocesamiento ajustado dentro de Pipeline/ColumnTransformer. CORE utiliza 49 predictores y CORE_G2 añade cuatro opcionales. La selección supervisada de características se hizo sobre todo desarrollo; esto puede introducir optimismo en CV. El periodo reciente se exploró en versiones anteriores, por lo que el holdout está congelado para el protocolo actual, no es históricamente virgen.

Se compararon dos baselines, siete algoritmos con dos sets (14 configuraciones), un experimento LLM separado y 120 configuraciones de tuning/balanceo (480 ajustes). Se auditaron 134 candidatos supervisados y 536 folds OOF antes de seleccionar los dos finalistas. El servidor MLflow contiene 142 corridas FINISHED, incluidas tres corridas padre. Los modelos definitivos están registrados con alias `champion` y `challenger`.

## Estructura

```text
data/gold/          CSV originales de Gold (inmutables)
data/processed/     datasets intermedios y manifiestos temporales
scripts/            etapas numeradas 01–16 y utilidades de MLflow
src/                implementación reutilizable
notebooks/          seis notebooks narrativos
outputs/csvs/       métricas y tablas de evidencia
outputs/figs/       figuras de resultados
outputs/artifacts/  contratos, checkpoints, modelos y predicciones
mlflow/             snapshot y checksum para restaurar tracking
docs/               decisiones, informes de etapas y corridas.csv
Dockerfile          imagen del servidor MLflow
docker-compose.yml  servicio MLflow persistente
requirements.txt    dependencias
```

Los archivos pesados pueden distribuirse aparte. No se requiere reentrenar para inspeccionar los resultados o recuperar los modelos. Los scripts de actualización incremental de notebooks (14/15) son utilidades históricas: no ejecutarlos sobre las versiones consolidadas de los notebooks.

## Datos y requisitos

Gold proviene del ELT Kestra/dbt/Snowflake del PSet 2. Exportar los ocho objetos Gold existentes como CSV (con cabecera, delimitador coma, sin columna de índice adicional), conservando tipos, claves, valores y fechas del snapshot original. Usar la conexión y rol autorizados de Snowflake definidos por el equipo; no incluir contraseñas, tokens ni secretos en el repositorio. El database/schema exacto de la cuenta no se acredita en este paquete documental; consultar la configuración del PSet 2. No reemplazar el snapshot original por una extracción actual si se pretende reproducir las métricas congeladas.

Archivos requeridos en `data/gold/`:

- `dim_club.csv`, `dim_competition.csv`, `dim_date.csv`, `dim_player.csv`.
- `fact_match_event.csv`, `fact_player_match.csv`, `fact_player_valuation.csv`, `fact_transfer.csv`.

El snapshot original suma 4.063.119 filas; 655.695 son valoraciones. La OBT depurada contiene 655.605 filas. Los manifiestos de etapa 09 verifican SHA-256 del dataset y las particiones. Si el hash difiere, no editar el contrato para saltar la validación.

Entorno de entrenamiento/reproducción histórica: Python 3.14.10, scikit-learn 1.9.1, CatBoost 1.2.10, XGBoost 3.4.1, numpy 2.5.3, pandas 3.0.5, scipy 1.18.1, MLflow 3.18.0, semilla 42, cuatro hilos. El servidor Docker restaurado usa Python 3.13-slim; no es el entorno que ejecuta los entrenamientos. Se requiere Docker Compose v2 y suficiente RAM/espacio de disco; en tuning RF se observó un OOM recuperado desde checkpoints. No cambiar versiones/hilos en la campaña histórica.

```bash
# Desde deliver/ y con Python 3.14.10 disponible
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
# Herramientas de visualización (si no están instaladas en la venv)
python -m pip install jupyterlab nbclient ipykernel
```

La disponibilidad de las versiones exactas debe verificarse al preparar el entorno de destino. Mantener `requirements.txt` definitivo y, si está disponible, el freeze original; no cambiar el código cubierto por hashes para hacer pasar la reproducción.

## Restauración de los resultados experimentales

Los datasets procesados, modelos entrenados, checkpoints y el snapshot de MLflow se distribuyen mediante la [Release pset3-v1.0.0](https://github.com/iCebka/pset-3/releases/tag/pset3-v1.0.0).

Con Git LFS y GitHub CLI instalados:

```bash
git clone https://github.com/iCebka/pset-3.git
cd pset-3
git lfs pull
gh auth login
```

Descargar, verificar y extraer los artefactos:

```bash
bash scripts/descargar_artifacts.sh
```

Restaurar y levantar MLflow:

```bash
bash scripts/import_mlflow.sh
docker compose up -d mlflow
```

La interfaz de MLflow estará disponible en http://localhost:5000, con las 142 corridas experimentales y los modelos registrados bajo los alias `champion` y `challenger`.

Con el entorno Python configurado según las dependencias del proyecto, verificar la reproducción:

```bash
python scripts/16_model_registry.py --hilos 4 --solo-verificar
```

Este procedimiento no requiere reentrenar modelos ni regenerar datasets. La descarga completa ocupa aproximadamente 3,56 GiB, sin contar los datos Gold.

## Ruta A — Inspeccionar resultados sin entrenar

Los notebooks 01–05 consumen CSV, figuras y, en 05, `outputs/artifacts/seleccion/finalistas.json` y `outputs/artifacts/final/resultado.json`. No ejecutan fits ni regeneran datasets. Se pueden abrir directamente en Jupyter; las salidas guardadas corresponden a los archivos archivados de la campaña.

| Notebook | Contenido |
|---|---|
| [01_eda](notebooks/01_eda.ipynb) | Objetivo, EDA, nulos, atípicos, correlaciones, hallazgos |
| [02_features](notebooks/02_features.ipynb) | Ingeniería, selección y Pipeline/ColumnTransformer, CV |
| [03_baseline_candidatos](notebooks/03_baseline_candidatos.ipynb) | Baselines, siete algoritmos, LLM |
| [04_tuning](notebooks/04_tuning.ipynb) | 30 ensayos por algoritmo, G2, ponderación y negocio |
| [05_seleccion](notebooks/05_seleccion.ipynb) | Finalistas, explicabilidad, holdout, política económica |
| [06_reproducibilidad](notebooks/06_reproducibilidad.ipynb) | Registry y verificación de métricas |

```bash
python -m jupyter lab
```

El notebook 06 verifica MLflow en vivo por defecto. Para consultar exclusivamente los CSV históricos sin servidor ni datos pesados, iniciar Jupyter con `PSET3_VERIFICAR_MLFLOW=0 python -m jupyter lab`. Este modo no demuestra una nueva reproducción.

## Ruta B — Restaurar MLflow y reproducir métricas sin entrenamiento

Obtener el snapshot de la campaña original (`mlflow/snapshot.tar.gz`, aproximadamente 1,7 GiB) y su archivo `snapshot.tar.gz.sha256` por el canal de distribución autorizado del equipo. No se ha fijado aún un URL público. No subir el snapshot a Git convencional; distribuirlo separado con checksum y revisar permisos de los artefactos. El snapshot contiene SQLite, modelos, scores y artefactos de MLflow, no los datos Gold/processed completos ni todos los contratos locales.

Con el puerto 5000 libre y un volumen Docker vacío (no destruir el original):

```bash
(cd mlflow && sha256sum -c snapshot.tar.gz.sha256)
bash scripts/import_mlflow.sh
docker compose up -d mlflow
curl --fail http://localhost:5000/health
export MLFLOW_TRACKING_URI=http://localhost:5000
```

Abrir <http://localhost:5000>. Se esperan 142 corridas FINISHED y dos versiones bajo `transfermarkt-depreciacion-modelo`. Para recuperar los modelos en Python:

```python
import mlflow
import mlflow.sklearn

mlflow.set_tracking_uri('http://localhost:5000')
mlflow.set_registry_uri('http://localhost:5000')
champion = mlflow.sklearn.load_model('models:/transfermarkt-depreciacion-modelo@champion')
challenger = mlflow.sklearn.load_model('models:/transfermarkt-depreciacion-modelo@challenger')
```

Para reproducir las métricas, además del snapshot y entorno exacto, se necesitan el dataset `08_dataset_modelo.csv`, `09_protocolo.json`, `09_split_manifest.csv`, `09_cv_manifest.csv`, todos en `data/processed/`; los contratos históricos de 14/15 (`outputs/artifacts/seleccion/finalistas.json`, `outputs/artifacts/final/contrato.json`, `resultado.json`, ambos `*.fit.json` y `*.predict.json`), los CSV finales y el código original. Los NPZ originales se recuperan de MLflow. Conservar los hashes; no regenerar contratos con resultados distintos.

```bash
python scripts/16_model_registry.py --hilos 4 --solo-verificar
```

Resultado esperado: cuatro filas OK, dos alias, 142 corridas, cero fits nuevos. AUC 0,777114/0,775905 y cobertura 0,879190/0,879704. Después ejecutar y guardar notebook 06 en modo en vivo.

La restauración ya se verificó en `pset3-restore-check_mlflow_data` en la máquina original, con checksum correcto y resultados idénticos. Una prueba integral en otro equipo con un clon limpio permanece pendiente. No ejecutar `docker compose down -v` sobre el volumen original. Para exportar una nueva copia consistente cuando no haya escrituras: `bash scripts/export_mlflow.sh` (no sobrescribe el snapshot existente).

## Ruta C — Regeneración experimental completa desde Gold

Usar una copia de trabajo y un experimento/volumen limpio, no la campaña archivada. Conservar el código y entorno congelados. Estos pasos son costosos: generan datasets, fits y artefactos; no se necesitan para leer la entrega. Los scripts validan contratos y reanudan donde corresponda. En un nuevo entorno pueden variar tiempos y últimos dígitos; no reemplazar la evidencia histórica.

```bash
python scripts/01_auditoria_gold.py
python scripts/02_horizontes_valor.py
python scripts/03_experimento_objetivo.py
python scripts/04_dataset_objetivo.py
python scripts/05_dataset_base.py
python scripts/06_eda.py
python scripts/07_ingenieria_features.py
python scripts/08_seleccion_features.py
python scripts/09_pipeline_validacion.py
```

Las etapas 01–03 conservan la exploración histórica; sus CSV agregados no están todos en el paquete documental, pero pueden regenerarse. 04 usa la regla final de última observación. Para reproducir el flujo de registro histórico (baseline y candidatos se ejecutaron primero offline):

```bash
python scripts/10_baselines.py --sin-mlflow
python scripts/11_modelos_candidatos.py --hilos 4
python scripts/11_informe.py
python scripts/11_verificar_resultados.py
python scripts/12_experimento_llm.py generar
# Conservar la respuesta original y el nombre del modelo para reproducir etapa 12.
# No sustituir las 10 probabilidades históricas por otra respuesta de un LLM.
python scripts/12_experimento_llm.py evaluar --modelo-llm GPT-6.2 --tiempo-s 40

docker compose up -d --build mlflow
export MLFLOW_TRACKING_URI=http://localhost:5000
python scripts/13_preflight.py
python scripts/13_registrar_anteriores.py --hilos 4
python scripts/13_tuning.py --hilos 4
python scripts/13_informe.py
python scripts/13_verificar_resultados.py
python scripts/13_balanceo.py --hilos 4 --solo-plan
python scripts/13_balanceo.py --hilos 4
python scripts/13_informe_balanceo.py --hilos 4
python scripts/14_seleccion_modelo.py --hilos 4
python scripts/15_evaluacion_final.py --hilos 4 --solo-plan
python scripts/15_evaluacion_final.py --hilos 4
python scripts/16_model_registry.py --hilos 4
```

El paso 12 requiere restaurar `outputs/artifacts/llm/respuestas_llm.txt` con las diez respuestas originales antes de evaluar (el prompt se genera de forma determinista); para una ejecución genuinamente nueva se debe documentar la nueva respuesta y no afirmar identidad histórica. Etapa 14 congela los finalistas antes de etapa 15. Etapa 16 no entrena. Consultar documentación por etapa para requisitos detallados. No ejecutar dos campañas concurrentes sobre los mismos checkpoints.

## Política operativa

El pipeline devuelve p, score de riesgo de depreciación. La política ordena por `p * MARKET_VALUE_IN_EUR` y toma exactamente K casos, donde K es el número de alertas literales de la heurística en el lote (edad >30 o caída de minutos >1/3 respecto a la ventana previa de 180 días, con datos válidos). El desempate usa identidad, fecha y semilla; el umbral es dinámico y depende del lote. El producto no es una probabilidad ni una estimación exacta de pérdida esperada. No se conocen costes reales unitarios de FP/FN, por lo que se controla la carga de revisión mediante K.

```python
from src.registro_final import seleccionar_lote
# lote: DataFrame con features CORE y auxiliares contemporáneos
# PLAYER_ID, VALUATION_DATE, MARKET_VALUE_IN_EUR,
# EDAD, MINUTOS_180D, MINUTOS_180D_ANTERIORES.
# No requiere FUT_VALOR_EUR ni TARGET_CAIDA30_12M.
alertas = seleccionar_lote(champion, lote)
```

Requiere claves únicas y las mismas transformaciones retrospectivas que en 05–08. La evaluación histórica no simula una cartera de transferencias ni una intervención causal. La cobertura de fuentes deportivas es desigual; la disponibilidad de algunos datos se aproxima mediante fechas de eventos. La implementación apoya revisión humana, no decisiones automáticas de compra/venta.

## Evidencia y documentación

- [Registro de decisiones](docs/00_decisiones.md), [protocolo](docs/09_pipeline_validacion.md), [resultados finales](docs/17_resultados_finales.md).
- [Tuning](docs/13_tuning.md), [balanceo](docs/13_cierre_balanceo.md), [selección](docs/14_seleccion_modelo.md), [evaluación final](docs/15_evaluacion_final.md), [Registry](docs/16_model_registry.md).
- `docs/corridas.csv`: exportación de `mlflow.search_runs`, 142 corridas; no reemplaza los artefactos del servidor.
- `outputs/csvs/10_tracking.json`: estado histórico de etapa 10, anterior al registro de las baselines en etapa 13.
- `outputs/csvs/`, `outputs/figs/`, `outputs/artifacts/`: evidencia y trazabilidad de cada etapa. No editar ni redondear los archivos originales, especialmente los sujetos a hashes.

Cargar únicamente snapshots y modelos serializados de procedencia confiable. No distribuir credenciales ni artefactos que contengan datos sujetos a restricciones. El enlace de distribución de los archivos pesados y la prueba integral externa deben completarse antes de publicar la entrega.


