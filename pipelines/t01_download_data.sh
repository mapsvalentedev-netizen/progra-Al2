#!/usr/bin/env bash
set -euo pipefail

mkdir -p data/raw

curl -fL --retry 3 \
    "https://raw.githubusercontent.com/utdata/rwd-billboard-data/main/data-out/hot-100-current.csv" \
    -o data/raw/billboard-hot-100-current.csv

echo "Datos descargados en data/raw/billboard-hot-100-current.csv"
