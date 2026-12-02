#!/usr/bin/env bash
set -euo pipefail

# Permite correr desde cualquier ubicación ubicándose en la raíz del repo
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

export DB="${DB:-$ROOT_DIR/data/db/billboard-hot-100.duckdb}"

SKIP_DOWNLOAD=false
for arg in "$@"; do
    case "$arg" in
        --skip-download)
            SKIP_DOWNLOAD=true
            ;;
        *)
            echo "Uso: bash pipelines/reproducir.sh [--skip-download]" >&2
            exit 1
            ;;
    esac
done

echo "==> 1/5 Instalando dependencias (Python 3.12)..."
uv sync --locked

if [ "$SKIP_DOWNLOAD" = false ]; then
    echo "==> 2/5 Descargando datos..."
    bash pipelines/t01_download_data.sh
else
    echo "==> 2/5 Omitiendo descarga (--skip-download); usando data/raw/billboard-hot-100-current.csv"
    if [ ! -f "data/raw/billboard-hot-100-current.csv" ]; then
        echo "Error: no existe data/raw/billboard-hot-100-current.csv" >&2
        exit 1
    fi
fi

echo "==> 3/5 Construyendo base de datos DuckDB en $DB..."
bash pipelines/t02_build_db.sh

echo "==> 4/5 Ejecutando notebooks y regenerando figuras..."
(
    cd notebooks
    uv run jupyter nbconvert --to notebook --execute --inplace \
        nb01_estructura_perfilado.ipynb \
        nb02_preguntas_visualizaciones.ipynb
)

if command -v quarto >/dev/null 2>&1; then
    echo "==> 5/5 Renderizando reporte Quarto..."
    quarto render docs/reporte.qmd
    if [ -f "docs/metodologia.qmd" ]; then
        quarto render docs/metodologia.qmd
    fi
else
    echo "==> 5/5 Quarto no está instalado en el PATH; omitiendo renderizado HTML."
    echo "    Instala Quarto y ejecuta: quarto render docs/reporte.qmd"
fi

echo "Pipeline completo finalizado."
