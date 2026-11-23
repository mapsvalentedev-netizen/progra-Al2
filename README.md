# Análisis histórico del Billboard Hot 100 (1958–2026)

**Equipo:** Al^2  
**Integrantes:**
- Aldo Jesús Hernández Gutiérrez
- Alfonso Gómez Urquiza García

---

## 1. Fuente de datos y alcance

- **Base de datos:** Billboard Hot 100 (`hot-100-current.csv`)
- **Productor original:** Revista *Billboard* (ranking semanal de popularidad musical en Estados Unidos).
- **Compilador abierto:** Repositorio [`utdata/rwd-billboard-data`](https://github.com/utdata/rwd-billboard-data) (*Reporting With Data*, Universidad de Texas).
- **Enlace directo de descarga:** `https://raw.githubusercontent.com/utdata/rwd-billboard-data/main/data-out/hot-100-current.csv`
- **Condiciones de uso:** Compilación pública de charts históricos de Billboard disponible en GitHub para fines educativos y de análisis descriptivo.
- **Cobertura:** Estados Unidos, del `1958-08-04` al `2026-11-21` (`3,564` ediciones semanales, `356,400` registros y `32,828` pares únicos `cancion`–`artista`).
- **Pregunta central:** ¿Cómo han evolucionado el volumen de catálogo, la permanencia histórica, el dominio en el puesto #1 y la recurrencia estacional de artistas y canciones en el *Billboard Hot 100* entre 1958 y 2026?

### Principales columnas en `clean.billboard_hot_100`

| Columna | Tipo | Descripción |
|---|---|---|
| `row_id` | `BIGINT` | Identificador único sintético por fila |
| `semana_ranking` | `DATE` | Fecha oficial de la edición semanal del ranking |
| `ranking_actual` | `INTEGER` | Posición en el Hot 100 esa semana (`1` a `100`) |
| `cancion` | `VARCHAR` | Título de la canción |
| `artista` | `VARCHAR` | Artista o crédito exacto (incluye colaboraciones como texto compuesto) |
| `ranking_semanapasada` | `INTEGER` | Posición de la semana previa (`NULL` o `0` en debuts/reingresos) |
| `mejor_posicion` | `INTEGER` | Mejor posición histórica alcanzada hasta esa fecha (`1` a `100`) |
| `semanas_en_lista` | `INTEGER` | Contador acumulado de semanas en el Hot 100 hasta esa fecha |
| `semanas_en_no1` | `INTEGER` | Semanas acumuladas en #1 (`99.997%` nulos en la fuente) |

---

## 2. Unidad de observación, capas en DuckDB y decisiones de limpieza

| Capa / Tabla | Unidad de observación | Filas | Propósito |
|---|---|---:|---|
| `raw.billboard_hot_100_current` | Un registro semanal del Hot 100 | 356,400 | Carga directa del CSV con `all_varchar = true`, sin alterar valores |
| `clean.billboard_hot_100` | Un registro semanal del Hot 100 (`row_id` único) | 356,400 | Estandarización de nombres, conversión a `DATE`/`INTEGER` y `NULLIF(..., 'NA')` |
| `model.billboard_cancion_anio` | Una terna única `(anio, cancion, artista)` | 40,006 | Agregación anual con `semanas_en_anio`, `semanas_en_no1_anio`, `mejor_posicion_anio` y `max_semanas_en_lista` |

### Decisiones de limpieza y advertencias de calidad
- **Tipificación segura (`sql/02_clean.sql`):** `chart_week` se convierte a `DATE`; los valores `'NA'` de `last_week` y `wks_at_no1` se convierten en `NULL` con `NULLIF` y las métricas enteras usan `TRY_CAST`.
- **`semanas_en_no1` no se utiliza para análisis:** presenta `356,391` nulos (`99.997%`). Las semanas en el puesto #1 se calculan siempre a partir de `ranking_actual = 1` (`semanas_en_no1_anio` en `model`).
- **Valores `0` en `ranking_semanapasada`:** existen `32,460` nulos (`9.11%`) más `4,010` registros con valor `0` (código centinela de debut/reingreso).
- **Sin deduplicación artificial:** hay `0` filas 100% idénticas; las `29` repeticiones de `(semana_ranking, ranking_actual)` son empates históricos reales de 1958 y las `13` repeticiones de `(semana_ranking, cancion, artista)` corresponden a versiones distintas coexistiendo la misma semana (ej. *Unchained Melody* en 1990). Se conservan los `356,400` registros con `row_id` como llave primaria.
- **Precauciones analíticas:** agrupar canciones siempre por `(cancion, artista)` (`27,148` títulos vs. `32,828` pares), no sumar la columna acumulada `semanas_en_lista`, considerar colaboraciones como créditos exactos en `artista` y recordar que hubo `178` ediciones en lunes y `1` en domingo en los primeros años.

---

## 3. Cómo reproducir el proyecto desde cero

> Los archivos de datos (`data/raw/*.csv`) y la base (`data/db/*.duckdb`) no están versionados en Git. Sigue estos pasos desde la raíz del repositorio:

### 3.1 Crear carpetas y descargar el CSV original vía CLI
```bash
mkdir -p data/raw data/db
curl -L "https://raw.githubusercontent.com/utdata/rwd-billboard-data/main/data-out/hot-100-current.csv" -o data/raw/billboard-hot-100-current.csv
```

### 3.2 Instalar dependencias e inicializar el entorno con `uv`
```bash
uv sync
```

### 3.3 Construir la base DuckDB en sus 3 capas (desde una base vacía)
```bash
duckdb data/db/billboard-hot-100.duckdb -f sql/01_raw.sql
duckdb data/db/billboard-hot-100.duckdb -f sql/02_clean.sql
duckdb data/db/billboard-hot-100.duckdb -f sql/03_model.sql
```
Verificación rápida de tablas:
```bash
duckdb data/db/billboard-hot-100.duckdb -c "SHOW ALL TABLES;"
```

### 3.4 Ejecutar los notebooks y regenerar figuras (en orden)
Ejecuta ambos notebooks usando el entorno `.venv` del proyecto (*Restart & Run All*):
1. `notebooks/nb01_estructura_perfilado.ipynb` — perfilado, verificación de calidad y decisiones de `sql/02_clean.sql`.
2. `notebooks/nb02_preguntas_visualizaciones.ipynb` — respuestas a las 5 preguntas y generación automática de las imágenes en `docs/imgs/`.

### 3.5 Renderizar el reporte en Quarto
```bash
pendiente de integrar
```
*(O `quarto render docs/reporte.qmd` para generar el HTML estático).*

---

## 4. Audiencia, hallazgos principales y figuras publicadas

- **Audiencia prevista:** lectores interesados en análisis de datos culturales e industria musical (público no técnico que busca entender cómo cambió el éxito comercial en EE. UU. desde 1958).
- **Preguntas e interpretaciones principales:**
  1. **Volumen de catálogo vs. permanencia (P1):** Taylor Swift (`251` canciones, `1,800` apariciones) y Drake (`186`, `1,168`) lideran en volumen, pero *Glee Cast* (`183` canciones, `1.2` sem/canción) contrasta con Morgan Wallen (`88` canciones, `12.6` sem/canción).
  2. **Permanencia récord en el Hot 100 (P2):** el Top 10 completo debutó desde el año `2000` (6 de 10 desde `2019`), encabezado por *Lose Control* (`112` semanas), y la mitad nunca alcanzó el `#1`.
  3. **Canciones `#1` y tasa de conversión (P3):** The Beatles (`19` #1, `28.8%`) y Mariah Carey (`16` #1, `48.5%`) muestran alta selectividad en décadas clásicas, frente a Taylor Swift (`14` #1 de `251` temas, `5.6%`) en la era del *streaming*.
  4. **Canciones con más semanas en `#1` (P4):** *[Pendiente de completar al integrar P4 en `nb02`]*.
  5. **Recurrencia anual de *"All I Want For Christmas Is You"* (P5):** *[Pendiente de completar al integrar P5 en `nb02`]*.

### Figuras publicadas en `docs/imgs/`
- `docs/imgs/figura_01_top10_artistas_canciones.png`
- `docs/imgs/figura_02_top10_canciones_semanas.png`
- `docs/imgs/figura_03_top10_artistas_no1.png`
- *(Agregar `figura_04` / `figura_05` al integrar P4 y P5).*

---

## 5. Reflexión del equipo

- **¿Qué fue lo más difícil?**
- **¿Qué hallazgo es más sólido y cuál más frágil?** 
- **¿Qué cambiarían con más tiempo?**