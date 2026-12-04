# Billboard Hot 100: exploración y análisis (1958–2026)

**Equipo:** Al²  
**Integrantes:** Alfonso Gómez Urquiza García · Aldo Jesús Hernández Gutiérrez

Producto de datos reproducible del ranking semanal *Billboard Hot 100* con DuckDB, SQL por capas (`raw` → `clean` → `model`), módulos reutilizables en Python 3.12, notebooks de análisis y un reporte en Quarto dirigido a agencias de músicos y casas productoras.

---

## Contenido

- [Base de datos](#base-de-datos)
- [Pregunta central y objetivo](#pregunta-central-y-objetivo)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Cómo reproducirlo](#cómo-reproducirlo)
- [Capas de datos](#capas-de-datos)
- [Módulos en `src/progra_al2`](#módulos-en-srcprogra_al2)
- [Notebooks](#notebooks)
- [Reporte final](#reporte-final)
- [Decisiones de calidad de datos](#decisiones-de-calidad-de-datos)
- [Limitaciones](#limitaciones)
- [Reflexión del equipo](#reflexión-del-equipo)
- [Uso de inteligencia artificial](#uso-de-inteligencia-artificial)

---

## Base de datos

| | |
|---|---|
| **Fenómeno** | Las 100 canciones más populares de cada semana en Estados Unidos (ventas, radio y, recientemente, *streaming*) |
| **Productor original** | Revista Billboard |
| **Compilador abierto** | Repositorio [`utdata/rwd-billboard-data`](https://github.com/utdata/rwd-billboard-data) (*Reporting With Data*, Universidad de Texas) |
| **Archivo** | `data-out/hot-100-current.csv` |
| **Condiciones de uso** | Compilación pública de rankings históricos de Billboard, disponible en GitHub para fines educativos y de análisis descriptivo |
| **Cobertura temporal** | `1958-08-04` a `2026-11-21` (3,564 ediciones semanales; corte utilizado en el análisis) |
| **Cobertura geográfica** | Estados Unidos (implícita, sin variables geográficas) |
| **Tamaño** | 356,400 filas (100 por semana) · 8 columnas originales |
| **Unidad de observación** | Una canción en una posición de una edición semanal |

**Columnas originales** (todas se cargan como texto en `raw`):

| Original | En `clean` | Tipo | Descripción |
|---|---|---|---|
| `chart_week` | `semana_ranking` | `DATE` | Fecha de la edición |
| `current_week` | `ranking_actual` | `INTEGER` | Posición en la semana (1–100) |
| `title` | `cancion` | `VARCHAR` | Título |
| `performer` | `artista` | `VARCHAR` | Artista o colaboración, tal como la acredita Billboard |
| `last_week` | `ranking_semanapasada` | `INTEGER` | Posición de la semana anterior |
| `peak_pos` | `mejor_posicion` | `INTEGER` | Mejor posición alcanzada hasta esa semana |
| `wks_on_chart` | `semanas_en_lista` | `INTEGER` | Contador acumulado de semanas en la lista |
| `wks_at_no1` | `semanas_en_no1` | `INTEGER` | Semanas en el #1 (casi vacía, ver [decisiones](#decisiones-de-calidad-de-datos)) |
| — | `row_id` | `BIGINT` | Llave sintética, una por registro semanal |

---

## Pregunta central y objetivo

**Pregunta central:** ¿qué patrones de éxito en el Billboard Hot 100 entre 1958 y 2026 pueden orientar las decisiones de agencias de músicos y casas productoras?

El análisis explora cinco dimensiones:

1. ¿Qué **artistas** tienen más canciones distintas y cómo se compara su volumen con sus semanas por canción?
2. ¿Qué **canciones** han permanecido más semanas, en qué año debutaron y qué posición máxima alcanzaron?
3. ¿Qué artistas tienen más canciones **#1** y qué proporción de su catálogo llegó a la cima?
4. ¿Qué canciones acumulan más **semanas en el #1** y qué proporción de su permanencia pasaron ahí?
5. ¿Con qué regularidad aparece **"All I Want For Christmas Is You"** (Mariah Carey) y cómo evolucionó su mejor posición anual?

**Audiencia del reporte:** agencias de músicos y casas productoras que buscan decidir qué lanzar, cómo promoverlo y en qué derechos invertir.

---

## Estructura del repositorio

```text
progra-Al2/
├── .github/
│   └── workflows/
│       └── pages.yml                  # Publicación automática en GitHub Pages
├── data/                              # No versionado (.gitignore)
│   ├── raw/billboard-hot-100-current.csv
│   └── db/billboard-hot-100.duckdb
├── pipelines/
│   ├── t01_download_data.sh           # Descarga el CSV original a data/raw/
│   ├── t02_build_db.sh                # Construye raw → clean → model usando $DB
│   └── reproducir.sh                  # Ejecución completa local en un solo comando
├── sql/
│   ├── 01_raw.sql                     # Carga el CSV como texto
│   ├── 02_clean.sql                   # Tipos, nulos y row_id
│   └── 03_model.sql                   # Agregación anual por canción
├── src/progra_al2/
│   ├── __init__.py
│   ├── db/
│   │   ├── __init__.py
│   │   └── mydb.py                    # get_db_path(), myquery(), run_queries()
│   ├── analysis/
│   │   ├── __init__.py
│   │   ├── profiling.py               # Funciones de perfilado y calidad para nb01
│   │   └── queries.py                 # Consultas analíticas para nb02
│   └── visualization/
│       ├── __init__.py
│       └── viz.py                     # 5 funciones reutilizables de visualización
├── notebooks/
│   ├── nb01_estructura_perfilado.ipynb
│   └── nb02_preguntas_visualizaciones.ipynb
├── docs/
│   ├── imgs/                          # Figuras 01–05 exportadas por nb02 (versionadas)
│   ├── metodologia.qmd                # Nota metodológica (Quarto → HTML)
│   └── reporte.qmd                    # Reporte narrativo final (Quarto → HTML)
├── Dockerfile                         # Imagen Python 3.12 + uv + DuckDB + JupyterLab
├── docker-compose.yml                 # Servicio analysis, puerto 8888, volumen y DB
├── .dockerignore                      # Excluye data/, .venv/, .git/ y cachés de la imagen
├── .envrc                             # Variables de ambiente local (DB y .venv)
├── .gitignore                         # Excluye data/, *.csv, *.duckdb, _site/, .quarto/, .venv/
├── _quarto.yml                        # Configuración del sitio Quarto para GitHub Pages
├── index.qmd                          # Página de inicio del sitio publicado
├── CHANGELOG.md                       # Registro de cambios y retroalimentación
├── pyproject.toml                     # Dependencias y Python fijado a ==3.12.*
├── uv.lock                            # Lockfile reproducible para Python 3.12
└── README.md
```

---

## Cómo reproducirlo

### Requisitos

- **Opción A (local):**
  - **Python:** `3.12` (fijado en `pyproject.toml` como `==3.12.*` y bloqueado en `uv.lock`)
  - [**uv**](https://docs.astral.sh/uv/) (gestor de ambientes y dependencias)
  - [**DuckDB CLI**](https://duckdb.org/docs/installation/)
  - **Bash** y **curl**
  - [**Quarto**](https://quarto.org/docs/get-started/) (para renderizar el sitio y los reportes `.qmd`)
  - [**direnv**](https://direnv.net/) *(opcional, para cargar `.envrc` automáticamente)*
- **Opción B (Docker):**
  - [**Docker**](https://docs.docker.com/get-docker/) con **Docker Compose** (no requiere instalar Python, `uv`, DuckDB ni Jupyter localmente; Quarto se mantiene fuera del contenedor)

Todos los comandos se ejecutan desde la raíz del repositorio.

### Opción A: ejecución local (sin Docker)

#### Reproducción completa en un solo comando

El script [`pipelines/reproducir.sh`](pipelines/reproducir.sh) sincroniza el ambiente de Python 3.12, descarga el CSV, reconstruye las tres capas en DuckDB, ejecuta ambos notebooks en orden (regenerando las figuras de `docs/imgs/`) y renderiza los archivos Quarto:

```bash
bash pipelines/reproducir.sh
```

Si ya cuentas con `data/raw/billboard-hot-100-current.csv` y quieres evitar volver a descargarlo (por ejemplo, para conservar un corte específico), agrega `--skip-download`:

```bash
bash pipelines/reproducir.sh --skip-download
```

#### Ejecución paso a paso

**1. Instalar dependencias y configurar variables de entorno**

```bash
uv sync --locked
```

Carga `.envrc` para definir `DB="$PWD/data/db/billboard-hot-100.duckdb"` y activar `.venv` (con `direnv allow` o `source .envrc`):

```bash
source .envrc
```

**2. Descargar los datos y construir la base DuckDB**

```bash
bash pipelines/t01_download_data.sh
bash pipelines/t02_build_db.sh
```

Verificación rápida de las tablas desde DuckDB CLI (salir con `.quit` antes de abrir los notebooks para evitar bloqueos de archivo):

```bash
duckdb "$DB" -c "SHOW ALL TABLES;"
```

**3. Ejecutar los notebooks en orden**

1. `notebooks/nb01_estructura_perfilado.ipynb`: perfilado, calidad de datos y decisiones de limpieza.
2. `notebooks/nb02_preguntas_visualizaciones.ipynb`: las cinco preguntas, sus figuras y la evidencia adicional.

Para abrirlos de forma interactiva en JupyterLab:

```bash
uv run jupyter lab notebooks/
```

O ejecutarlos de inicio a fin desde terminal:

```bash
cd notebooks && uv run jupyter nbconvert --to notebook --execute --inplace nb01_estructura_perfilado.ipynb nb02_preguntas_visualizaciones.ipynb && cd ..
```

**4. Renderizar y abrir el reporte en Quarto**

```bash
quarto render docs/reporte.qmd
quarto render docs/metodologia.qmd
```

Para abrir el reporte HTML generado desde la terminal en Linux/WSL:

```bash
xdg-open docs/reporte.html
```

Los HTML generados quedan en `docs/` con las imágenes incrustadas y no se versionan (`docs/*.html` está en `.gitignore`).

### Opción B: ejecución con Docker

Esta alternativa solo requiere tener instalado **Docker** con **Docker Compose** (no es necesario instalar Python, `uv`, DuckDB ni Jupyter localmente). La imagen (`python:3.12-slim`) utiliza un ambiente virtual independiente en `/opt/venv`, monta el repositorio en `/app` y define `DB=/app/data/db/billboard-hot-100.duckdb` en `docker-compose.yml`.

**1. Construir la imagen e iniciar el servicio**

```bash
docker compose build
docker compose up -d
```

**2. Descargar los datos y construir la base DuckDB dentro del contenedor**

```bash
docker compose exec analysis bash pipelines/t01_download_data.sh
docker compose exec analysis bash pipelines/t02_build_db.sh
```

Para consultar la base desde la terminal del contenedor (salir con `.quit` antes de abrir los notebooks):

```bash
docker compose exec analysis duckdb /app/data/db/billboard-hot-100.duckdb -c "SHOW ALL TABLES;"
```

**3. Ejecutar los notebooks en JupyterLab y regenerar las figuras**

Obtén la URL con el token de acceso desde los logs del servicio:

```bash
docker compose logs analysis
```

Abre `http://127.0.0.1:8888/lab?token=...` en tu navegador y ejecuta en orden `notebooks/nb01_estructura_perfilado.ipynb` y `notebooks/nb02_preguntas_visualizaciones.ipynb` (*Kernel → Restart Kernel and Run All Cells*). Gracias al volumen `.:/app`, las cinco figuras generadas quedan disponibles automáticamente en `docs/imgs/` en tu computadora local.

**4. Detener el servicio al terminar**

```bash
docker compose down
```

### Verificación de equivalencia entre ambientes

Se probaron ambas modalidades desde un clon limpio del repositorio (sin datos ni bases previas), ejecutando los mismos scripts de `pipelines/`, los mismos SQL de `sql/` y los mismos notebooks sobre la descarga del `2026-12-03`:

| Capa | Tabla | Opción A (local) | Opción B (Docker) |
|---|---|---:|---:|
| `raw` | `raw.billboard_hot_100_current` | 356,600 | 356,600 |
| `clean` | `clean.billboard_hot_100` | 356,600 | 356,600 |
| `model` | `model.billboard_cancion_anio` | 40,015 | 40,015 |

En ambos ambientes se obtuvieron exactamente los mismos conteos por capa, los mismos resultados analíticos y las 5 figuras (`figura_01`–`figura_05`) regeneradas en `docs/imgs/`.

> **Nota sobre la actualización semanal de la fuente:** el reporte narrativo (`docs/reporte.qmd`) y el perfilado inicial se documentaron con el corte al `2026-11-21` (356,400 filas en `raw`/`clean` y 40,006 en `model`). Como `utdata/rwd-billboard-data` es una fuente viva que publica 100 registros nuevos cada semana, la verificación realizada el `2026-12-03` incluye dos semanas adicionales (+200 filas). Si se vuelve a descargar en una fecha posterior, es esperado observar ligeras variaciones en los totales y en las métricas de artistas o canciones activas en las semanas más recientes, sin que ello altere las conclusiones estructurales del análisis realizado en este corte.

### Publicación automática (GitHub Pages)

El reporte está publicado en GitHub Pages:

- **Sitio publicado:** https://mapsvalentedev-netizen.github.io/progra-Al2/

La configuración del sitio vive en `_quarto.yml` e `index.qmd` (`execute: enabled: false`, renderizando `index.qmd` y `docs/reporte.qmd` con las figuras previamente versionadas en `docs/imgs/`). Para previsualizar o renderizar el sitio localmente:

```bash
quarto render .
```

El workflow `.github/workflows/pages.yml` renderiza y publica automáticamente `_site/` en GitHub Pages cada vez que se integran cambios a `main` (o manualmente mediante `workflow_dispatch`), sin descargar datos, reconstruir DuckDB ni ejecutar notebooks.

---

## Capas de datos

| Capa | Tabla | Filas | Granularidad | Qué hace |
|---|---|---:|---|---|
| `raw` | `raw.billboard_hot_100_current` | 356,400 | Canción × semana | Copia fiel del CSV, todo como `VARCHAR` |
| `clean` | `clean.billboard_hot_100` | 356,400 | Canción × semana | Renombra a español, `CAST` de fechas, `TRY_CAST` de enteros, `'NA'` → `NULL`, agrega `row_id` |
| `model` | `model.billboard_cancion_anio` | 40,006 | Año × canción × artista | Agrega por año calendario |

**Métricas de `model.billboard_cancion_anio`:**

| Columna | Cálculo | Significado |
|---|---|---|
| `semanas_en_anio` | `COUNT(*)` | Semanas que la canción apareció en la lista ese año |
| `semanas_en_no1_anio` | `SUM(ranking_actual = 1)` | Semanas en el #1 ese año |
| `mejor_posicion_anio` | `MIN(ranking_actual)` | Mejor posición del año |
| `max_semanas_en_lista` | `MAX(semanas_en_lista)` | Contador oficial de Billboard al cierre del año |

---

## Módulos en `src/progra_al2`

El código reutilizable vive en `src/progra_al2/` para mantener los notebooks centrados en las preguntas y su interpretación:

- [`db/mydb.py`](src/progra_al2/db/mydb.py): `get_db_path()` (lee la variable de entorno `DB` con respaldo en `data/db/billboard-hot-100.duckdb`), `myquery()` y `run_queries()` para consultas en modo solo lectura.
- [`analysis/profiling.py`](src/progra_al2/analysis/profiling.py): funciones de perfilado, conteo dinámico de nulos, detección de colisiones y estadísticas descriptivas calculadas directamente en DuckDB (`resumen_numerico`) para `nb01`.
- [`analysis/queries.py`](src/progra_al2/analysis/queries.py): consultas analíticas de `nb02` sobre `model` y `clean`, evitando barridos duplicados de tablas.
- [`visualization/viz.py`](src/progra_al2/visualization/viz.py): cinco funciones genéricas y estilizadas con `seaborn`, `matplotlib` y `adjustText` que exportan las figuras a `docs/imgs/`.

---

## Notebooks

### [`nb01_estructura_perfilado.ipynb`](notebooks/nb01_estructura_perfilado.ipynb)

Perfilado de la base en flujo pregunta–código–respuesta (`Q1–Q15`): contexto y estructura, calidad y limpieza, perfilado por tipo de variable e implicaciones para el análisis. Termina con las decisiones aplicadas en `nb02`.

### [`nb02_preguntas_visualizaciones.ipynb`](notebooks/nb02_preguntas_visualizaciones.ipynb)

Responde las cinco preguntas sobre `model` usando los módulos de `analysis` y `visualization`, acompañadas de interpretación, limitaciones y evidencia adicional (artistas recientes con varios #1, regresos de catálogo y canciones de temporada).

| # | Pregunta | Gráfica | Figura exportada |
|---|---|---|---|
| 1 | Volumen de canciones frente a semanas por canción | Dispersión de artistas con 30+ canciones (Top 10 por volumen destacado) | `docs/imgs/figura_01_artistas_volumen_permanencia.png` |
| 2 | Canciones con más semanas en la lista | Barras horizontales (color = llegó o no al #1) | `docs/imgs/figura_02_top10_canciones_semanas.png` |
| 3 | Artistas con más canciones #1 | Barras horizontales con conteo y tasa de conversión | `docs/imgs/figura_03_top10_artistas_no1.png` |
| 4 | Canciones con más semanas en el #1 | Dispersión: semanas en el #1 frente a semanas totales (color = década del primer #1) | `docs/imgs/figura_04_top10_canciones_no1.png` |
| 5 | Presencia anual de "All I Want For Christmas Is You" | Barras por año (color = alcanzó #1) | `docs/imgs/figura_05_aiwfc_presencia_anual.png` |

---

## Reporte final

Los resultados e interpretaciones completas dirigidas a la audiencia final viven exclusivamente en los documentos de Quarto (sin duplicarse en este `README.md`):

- [`docs/reporte.qmd`](docs/reporte.qmd): pregunta central, resumen ejecutivo, las cinco figuras con su interpretación, conclusiones y limitaciones.
- [`docs/metodologia.qmd`](docs/metodologia.qmd): descripción del proceso de datos por capas, decisiones de calidad y limitaciones técnicas.

---

## Decisiones de calidad de datos

Aprendizajes de `nb01` que se aplican en todo el análisis:

| Tema | Hallazgo | Decisión |
|---|---|---|
| **Identidad de una canción** | Hay 27,148 títulos, pero 32,828 pares `(cancion, artista)` | Agrupar siempre por `(cancion, artista)` |
| **Semanas en el #1** | `semanas_en_no1` tiene 99.997 % de nulos (solo 9 de 3,564 semanas en #1 tienen valor) | Calcularlas desde `ranking_actual = 1` |
| **Semanas en lista** | `semanas_en_lista` es un contador acumulado | Nunca sumarla; usar `MAX(semanas_en_lista)` o contar filas |
| **Duplicados** | 0 filas idénticas en `raw` | No se elimina ningún registro |
| **Empates de posición** | 29 colisiones en `(semana_ranking, ranking_actual)`, entre 1958 y 1989 | Son empates publicados por Billboard; se conservan |
| **Versiones simultáneas** | 13 semanas de 1990 con dos versiones de "Unchained Melody" | Se conservan; en `model` cuentan como una sola canción |
| **Debuts en `ranking_semanapasada`** | Vienen como `NULL` hasta 2021 y como `0` desde 2022 (36,470 en total, 10.23 %) | Tratar `0` como faltante al usar la columna |
| **Día de publicación** | 3,385 ediciones en sábado, 178 en lunes y 1 en domingo (primeros años) | Se conservan; no afecta la agregación anual |
| **Llave única** | Ninguna combinación natural es única | Usar `row_id` |

---

## Limitaciones

- **Colaboraciones:** `artista` guarda créditos compuestos (`"Artista A Featuring Artista B"`), por lo que los conteos por artista no suman sus colaboraciones.
- **Dos formas de medir permanencia:** P2 usa el contador oficial (`MAX(max_semanas_en_lista)`) y P4 cuenta filas (`SUM(semanas_en_anio)`). Casi siempre coinciden, pero no siempre ("All I Want For Christmas Is You": 79 frente a 80; "Levitating": 77 frente a 37 por cambio de crédito con DaBaby).
- **No hay datos de ingresos:** el Hot 100 es un ranking de popularidad; las recomendaciones de inversión deben validarse con datos de ventas o regalías.
- **Datos al corte de `2026-11-21`:** 2026 está incompleto. "Choosin' Texas" sigue en el #1 y a "All I Want For Christmas Is You" le falta diciembre.
- **Año calendario:** parte en dos las temporadas que cruzan diciembre y enero.
- **Cambios de metodología:** Billboard pasó de ventas físicas y radio a descargas y *streaming*, y cambió sus reglas para canciones recurrentes. Los resultados son descriptivos, no causales.
- **Sesgo de mercado:** refleja solo el consumo en Estados Unidos.

---

## Reflexión del equipo

**¿Qué aprendimos?**  
Los archivos SQL y los módulos de Python fueron muy útiles para trabajar con la base de datos. Nos permitieron reconstruir y versionar las tres capas, `raw`, `clean` y `model`, cada una con su propósito. Al principio no nos quedaba claro qué le tocaba a cada capa: `model` contiene los cálculos para el análisis, pero el trabajo de darle sentido a la base se hace principalmente en `clean`, donde revisamos coherencia de registros, duplicados y valores faltantes.

**¿Qué fue lo más difícil?**  
Coordinar el trabajo en los notebooks con Git. Editamos los notebooks tanto en Visual Studio Code como en editor de texto, lo que nos permitió dividirnos por secciones; sin embargo, al agregar celdas nuevas en paralelo tuvimos conflictos de Git. Aprendimos a definir primero la estructura de celdas y a extraer la lógica pesada hacia módulos en `src/` para reducir conflictos.

**¿Qué hallazgo es más sólido y cuál más frágil?**  
El hallazgo más sólido es que "All I Want For Christmas Is You" de Mariah Carey llega al #1 cada año desde 2019 y que todas sus semanas en la lista caen entre noviembre y enero, obtenido con un conteo directo que no depende de decisiones de cálculo. El más frágil es que lanzar más canciones no se traduce en más semanas por canción, ya que solo observamos las canciones que entraron al Hot 100 y no el catálogo completo de cada artista.

**¿Qué cambiaríamos con más tiempo?**  
Enriqueceríamos la base con más información: estadísticas de *streaming* (como Spotify), medidas de musicalidad, género y duración de las canciones. Con esa metadata podríamos ir más allá de los gráficos descriptivos e incluso plantear modelos predictivos.

---

## Uso de inteligencia artificial

Durante el proyecto utilizamos herramientas de IA (Gemini 3.8 Flash y Gemini 4 Hydrogen) como apoyo para consultas de sintaxis en SQL/DuckDB, `seaborn`, `matplotlib` y `adjustText`, aclaración de mensajes de error, y sugerencias de refactorización para modularizar en `src/progra_al2/`. Todo el código, las consultas, los notebooks y las interpretaciones fueron revisados, ejecutados y validados por el equipo.
