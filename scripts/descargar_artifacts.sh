#!/usr/bin/env bash
set -euo pipefail

ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd)"
REPO='iCebka/pset-3'
TAG='pset3-v1.0.0'

if [[ $# -gt 0 && ( $# -ne 2 || "$1" != '--from-dir' ) ]]; then
    echo "Uso: bash scripts/descargar_artifacts.sh [--from-dir DIRECTORIO]" >&2
    exit 2
fi

# No sustituir resultados de una ejecución existente.
for path in data/processed outputs/artifacts mlflow/snapshot.tar.gz; do
    if [[ -e "$ROOT/$path" || -L "$ROOT/$path" ]]; then
        echo "Ya existe $path. Usa un clon limpio; no se sobrescribirá." >&2
        exit 1
    fi
done

if [[ $# -eq 2 ]]; then
    ASSETS="$(cd -- "$2" && pwd)"
else
    command -v gh >/dev/null || { echo 'Instala GitHub CLI (gh) y ejecuta gh auth login.' >&2; exit 1; }
    gh auth status
    ASSETS="${XDG_CACHE_HOME:-$HOME/.cache}/pset3/$TAG"
    mkdir -p -- "$ASSETS"
    gh release download "$TAG" --repo "$REPO" --dir "$ASSETS" --skip-existing \
        --pattern 'artifacts.tar.gz' --pattern 'processed.tar.gz' --pattern 'snapshot.tar.gz' \
        --pattern 'artifacts.tar.gz.sha256' --pattern 'processed.tar.gz.sha256' \
        --pattern 'snapshot.tar.gz.sha256'
fi

# Comprobar los hashes versionados y los adjuntos de la release.
(
    cd -- "$ASSETS"
    for name in artifacts processed snapshot; do
        if [[ "$name" == snapshot ]]; then
            pinned="$ROOT/mlflow/snapshot.tar.gz.sha256"
        else
            pinned="$ROOT/docs/$name.tar.gz.sha256"
        fi
        cmp -- "$pinned" "$name.tar.gz.sha256"
        sha256sum -c "$pinned"
    done
)

STAGE="$(mktemp -d "$ROOT/.pset3-restore.XXXXXX")"
trap 'rm -rf -- "$STAGE"' EXIT

tar -xzf "$ASSETS/artifacts.tar.gz" -C "$STAGE"
tar -xzf "$ASSETS/processed.tar.gz" -C "$STAGE"
test -f "$STAGE/data/processed/08_dataset_modelo.csv"
test -f "$STAGE/data/processed/09_protocolo.json"
test -d "$STAGE/outputs/artifacts/registro"
mkdir -p "$STAGE/mlflow"
cp -- "$ASSETS/snapshot.tar.gz" "$STAGE/mlflow/"
mkdir -p "$ROOT/data" "$ROOT/outputs" "$ROOT/mlflow"
mv -T -- "$STAGE/data/processed" "$ROOT/data/processed"
mv -T -- "$STAGE/outputs/artifacts" "$ROOT/outputs/artifacts"
mv -T -- "$STAGE/mlflow/snapshot.tar.gz" "$ROOT/mlflow/snapshot.tar.gz"

echo 'Archivos restaurados. Siguiente: bash scripts/import_mlflow.sh'
echo 'Después: docker compose up -d mlflow'
