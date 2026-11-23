# Billboard Hot 100: exploración y análisis (1958–2026)

**Equipo:** Al²
**Integrantes:** Alfonso Gómez Urquiza García · Aldo Jesús Hernández Gutiérrez

Análisis exploratorio del ranking semanal Billboard Hot 100 con DuckDB, SQL por capas (`raw` → `clean` → `model`), notebooks de Python y un reporte en Quarto dirigido a agencias de músicos y casas productoras.

---

## Contenido

- [Base de datos](#base-de-datos)
- [Pregunta central y objetivo](#pregunta-central-y-objetivo)
- [Estructura del repositorio](#estructura-del-repositorio)
- [Cómo reproducirlo](#cómo-reproducirlo)
- [Capas de datos](#capas-de-datos)
- [Notebooks](#notebooks)
- [Reporte final](#reporte-final)
- [Hallazgos principales](#hallazgos-principales)
- [Decisiones de calidad de datos](#decisiones-de-calidad-de-datos)
- [Limitaciones](#limitaciones)
- [Reflexión del equipo](#reflexión-del-equipo)

---

## Base de datos

| | |
|---|---|
| **Fenómeno** | Las 100 canciones más populares de cada semana en Estados Unidos (ventas, radio y, recientemente, streaming) |
| **Productor original** | Revista Billboard |
| **Compilador abierto** | Repositorio [`utdata/rwd-billboard-data`](https://github.com/utdata/rwd-billboard-data) (*Reporting With Data*, Universidad de Texas) |
| **Archivo** | `data-out/hot-100-current.csv` |
| **Condiciones de uso** | Compilación pública de rankings históricos de Billboard, disponible en GitHub para fines educativos y de análisis descriptivo |
| **Cobertura temporal** | `1958-08-04` a `2026-11-21` (3,564 ediciones semanales) |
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

Se responde con cinco preguntas:

1. ¿Qué **artistas** tienen más canciones distintas y cómo se compara su volumen con sus semanas por canción?
2. ¿Qué **canciones** han permanecido más semanas, en qué año debutaron y qué posición máxima alcanzaron?
3. ¿Qué artistas tienen más canciones **#1** y qué proporción de su catálogo llegó a la cima?
4. ¿Qué canciones acumulan más **semanas en el #1** y qué proporción de su permanencia pasaron ahí?
5. ¿Con qué regularidad aparece "**All I Want For Christmas Is You**" (Mariah Carey) y cómo evolucionó su mejor posición anual?

**Audiencia del reporte:** agencias de músicos y casas productoras que buscan decidir qué lanzar, cómo promoverlo y en qué derechos invertir.

---

## Estructura del repositorio

```text
progra-Al2/
├── data/                      # No versionado (.gitignore)
│   ├── raw/billboard-hot-100-current.csv
│   └── db/billboard-hot-100.duckdb
├── sql/
│   ├── 01_raw.sql             # Carga el CSV como texto
│   ├── 02_clean.sql           # Tipos, nulos y row_id
│   └── 03_model.sql           # Agregación anual por canción
├── src/progra_al2/
│   ├── __init__.py
│   └── db/
│       ├── __init__.py
│       └── mydb.py            # myquery(): consulta SQL → DataFrame
├── notebooks/
│   ├── nb01_estructura_perfilado.ipynb
│   └── nb02_preguntas_visualizaciones.ipynb
├── docs/
│   ├── imgs/                  # Figuras 01–05 exportadas por nb02
│   └── reporte.qmd            # Reporte final (Quarto → HTML)
├── .gitignore                 # Excluye data/, *.csv, *.duckdb, docs/*.html, .venv/, etc.
├── pyproject.toml
├── uv.lock
└── README.md
```

---

## Cómo reproducirlo

Requisitos: [uv](https://docs.astral.sh/uv/), Python ≥ 3.12, el [CLI de DuckDB](https://duckdb.org/docs/installation/) y [Quarto](https://quarto.org/docs/get-started/). Todos los comandos se ejecutan desde la raíz del repositorio.

**1. Instalar dependencias**

```bash
uv sync
```

**2. Descargar los datos** (no están versionados)

```bash
mkdir -p data/raw data/db
```

```bash
curl -L "https://raw.githubusercontent.com/utdata/rwd-billboard-data/main/data-out/hot-100-current.csv" -o data/raw/billboard-hot-100-current.csv
```

**3. Construir la base** (las tres capas se crean en orden, desde cero)

```bash
duckdb data/db/billboard-hot-100.duckdb -c ".read sql/01_raw.sql" -c ".read sql/02_clean.sql" -c ".read sql/03_model.sql"
```

Verificación rápida de las tablas:

```bash
duckdb data/db/billboard-hot-100.duckdb -c "SHOW ALL TABLES;"
```

**4. Ejecutar los notebooks en orden** (regeneran las figuras de `docs/imgs/`)

1. `nb01_estructura_perfilado.ipynb`: perfilado, calidad de datos y decisiones de limpieza.
2. `nb02_preguntas_visualizaciones.ipynb`: las cinco preguntas, sus figuras y la evidencia adicional.

Se pueden abrir en Jupyter (*Restart & Run All*):

```bash
uv run jupyter lab notebooks/
```

O ejecutar sin abrirlos:

```bash
cd notebooks && uv run jupyter nbconvert --to notebook --execute --inplace nb01_estructura_perfilado.ipynb nb02_preguntas_visualizaciones.ipynb && cd ..
```

**5. Renderizar el reporte**

```bash
quarto render docs/reporte.qmd
```

El HTML queda en `docs/` con las imágenes incrustadas y no se versionan (`docs/*.html` está en `.gitignore`).

En los notebooks las consultas se hacen con `myquery`, que abre la base en modo solo lectura:

```python
from progra_al2.db.mydb import myquery

myquery("SELECT COUNT(*) FROM clean.billboard_hot_100")
```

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

## Notebooks

### [`nb01_estructura_perfilado.ipynb`](notebooks/nb01_estructura_perfilado.ipynb)

Perfilado de la base en 15 preguntas (Q1–Q15): contexto y estructura, calidad y limpieza, perfilado por tipo de variable e implicaciones para el análisis. Cada respuesta va acompañada de la consulta que la verifica. Termina con las decisiones que se aplican en `nb02`.

### [`nb02_preguntas_visualizaciones.ipynb`](notebooks/nb02_preguntas_visualizaciones.ipynb)

Responde las cinco preguntas sobre `model` con una figura en seaborn, una interpretación y sus limitaciones. Incluye además la evidencia que respalda el reporte: artistas recientes con varios #1, canciones de catálogo que regresan a la lista y otras canciones de temporada.

| # | Pregunta | Gráfica | Figura |
|---|---|---|---|
| 1 | Volumen de canciones frente a semanas por canción | Dispersión de artistas con 30+ canciones (Top 10 por volumen destacado) | [`figura_01`](docs/imgs/figura_01_artistas_volumen_permanencia.png) |
| 2 | Canciones con más semanas en la lista | Barras horizontales (color = llegó o no al #1) | [`figura_02`](docs/imgs/figura_02_top10_canciones_semanas.png) |
| 3 | Artistas con más canciones #1 | Barras horizontales | [`figura_03`](docs/imgs/figura_03_top10_artistas_no1.png) |
| 4 | Canciones con más semanas en el #1 | Dispersión: semanas en el #1 frente a semanas totales (color = década del primer #1) | [`figura_04`](docs/imgs/figura_04_top10_canciones_no1.png) |
| 5 | Presencia anual de "All I Want For Christmas Is You" | Barras por año (color = alcanzó #1) | [`figura_05`](docs/imgs/figura_05_aiwfc_presencia_anual.png) |

---

## Reporte final

El reporte está en [`docs/reporte.qmd`](docs/reporte.qmd).

| Sección | Qué incluye |
|---|---|
| **Pregunta central** | Pregunta, fuente, cobertura (1958–2026) y audiencia |
| **Resumen ejecutivo** | Tres hallazgos clave para agencias y productoras |
| **Resultados** | Las cinco figuras de `docs/imgs/`, cada una con su interpretación |
| **Conclusiones** | Recomendaciones que se desprenden de los hallazgos |
| **Limitaciones** | Qué no permiten afirmar los datos |

---

## Hallazgos principales

**P1: lanzar más canciones no se traduce en más semanas por canción.** Entre los 111 artistas con 30 o más canciones, los de mayor volumen promedian pocas semanas (Glee Cast, 1; Future y Rod Wave, 3). Los promedios más altos son de catálogos medianos: Mariah Carey (20), Luke Combs (19) y Keith Urban (18).

![Volumen de canciones frente a semanas por canción](docs/imgs/figura_01_artistas_volumen_permanencia.png)

**P2: una canción puede durar años sin llegar al #1.** Las 10 canciones con más semanas debutaron desde 2000, y 6 de ellas desde 2019. Lidera "Lose Control" de Teddy Swims (112 semanas). La mitad del Top 10 nunca llegó al #1.

![Top 10 canciones con más semanas](docs/imgs/figura_02_top10_canciones_semanas.png)

**P3: Taylor Swift es la única artista reciente con una cifra de #1 comparable a los clásicos.** Tiene 14 canciones #1, detrás de The Beatles (19) y Mariah Carey (16). Entre los artistas cuyo primer #1 llegó desde 2005, los siguientes suman 6.

![Top 10 artistas con más canciones #1](docs/imgs/figura_03_top10_artistas_no1.png)

**P4: el catálogo sigue ganando semanas en el #1.** "All I Want For Christmas Is You" es la segunda canción con más semanas en el #1 (22), todas ganadas desde 2019. En los 2010 y 2020 regresaron a la lista 74 canciones después de 10 años o más fuera, frente a 16 en todas las décadas anteriores.

![Semanas en el #1 frente a semanas totales](docs/imgs/figura_04_top10_canciones_no1.png)

**P5: una canción de temporada exitosa regresa cada año.** "All I Want For Christmas Is You" llega al #1 cada temporada desde 2019, y 33 canciones navideñas han vuelto a la lista en cinco o más temporadas.

![Presencia anual de All I Want For Christmas Is You](docs/imgs/figura_05_aiwfc_presencia_anual.png)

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
- **Dos formas de medir permanencia:** P2 usa el contador oficial (`MAX(max_semanas_en_lista)`) y P4 cuenta filas (`SUM(semanas_en_anio)`). Casi siempre coinciden, pero no siempre ("All I Want For Christmas Is You": 79 frente a 80).
- **No hay datos de ingresos:** el Hot 100 es un ranking de popularidad; las recomendaciones de inversión deben validarse con datos de ventas o regalías.
- **Datos al corte de `2026-11-21`:** 2026 está incompleto. "Choosin' Texas" sigue en el #1 y a "All I Want For Christmas Is You" le falta diciembre.
- **Año calendario:** parte en dos las temporadas que cruzan diciembre y enero.
- **Cambios de metodología:** Billboard pasó de ventas físicas y radio a descargas y streaming, y cambió sus reglas para canciones recurrentes. Los resultados son descriptivos, no causales.
- **Sesgo de mercado:** refleja solo el consumo en Estados Unidos.

---

## Reflexión del equipo

**¿Qué aprendimos?**
Los archivos SQL y los módulos de Python fueron muy útiles para trabajar con la base de datos. Nos permitieron reconstruir y versionar las tres capas, `raw`, `clean` y `model`, cada una con su propósito. Al principio no nos quedaba claro qué le tocaba a cada capa. `model` contiene los cálculos para el análisis, pero el trabajo de darle sentido a la base se hace principalmente en `clean`. Ahí revisamos que los registros sean coherentes, si hay duplicados y cómo tratar los valores faltantes.

**¿Qué fue lo más difícil?**
Coordinar el trabajo en los notebooks con Git. Editamos los notebooks tanto en la interfaz de Visual Studio Code como en el editor de texto, y eso nos permitió dividirnos por secciones. Sin embargo, aunque cada quien trabajaba en celdas distintas, tuvimos un conflicto de Git. Habíamos creado las celdas de markdown de cada pregunta, pero no las celdas de código. Al agregar celdas nuevas, chocamos. Debimos crear desde el inicio todas las celdas, de markdown y de código, antes de repartirnos el archivo.

**¿Qué hallazgo es más sólido y cuál más frágil?**
Consideramos que el hallazgo más sólido es que "All I Want For Christmas Is You" de Mariah Carey llega al #1 cada año desde 2019, y que todas sus semanas en la lista caen entre noviembre y enero. Lo obtuvimos con un conteo directo que no depende de decisiones de cálculo. Creemos que el más frágil es que lanzar más canciones no se traduce en más semanas por canción. Solo contamos con las canciones de cada artista que llegaron al Hot 100, no con su catálogo completo. Es posible que lanzar más canciones sí aumente las probabilidades de entrar a la lista o de llegar al #1, pero sin el catálogo completo no lo podemos confirmar.

**¿Qué cambiaríamos con más tiempo?**
Enriqueceríamos la base con más información. Una base pública como el Hot 100 sirve para empezar de forma descriptiva y generar interés, pero no alcanza para un reporte más útil para el usuario final. Nos habría ayudado tener estadísticas de Spotify, medidas de musicalidad y ambiente, género y duración de las canciones. Con esa metadata podríamos ir más allá de los gráficos descriptivos e incluso plantear un modelo de machine learning.
