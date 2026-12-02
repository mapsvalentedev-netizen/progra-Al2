#!/usr/bin/env bash
set -euo pipefail

mkdir -p data/db

# Utilizar la ruta configurada en el ambiente (.envrc en local o docker-compose.yml en Docker)
: "${DB:?La variable DB no está definida. Ejecuta 'direnv allow' o 'source .envrc' primero.}"

duckdb -bail "$DB" -f sql/01_raw.sql
duckdb -bail "$DB" -f sql/02_clean.sql
duckdb -bail "$DB" -f sql/03_model.sql

echo "Base de datos construida correctamente en $DB"
