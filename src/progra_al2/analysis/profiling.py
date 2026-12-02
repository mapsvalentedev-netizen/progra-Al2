import re

import duckdb
import pandas as pd

from progra_al2.db.mydb import get_db_path, myquery, run_queries

_IDENT_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*(\.[A-Za-z_][A-Za-z0-9_]*)?$")
_COL_RE = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")


def _validar_identificador(nombre: str, pattern: re.Pattern[str] = _IDENT_RE) -> str:
    if not pattern.match(nombre):
        raise ValueError(f"Identificador SQL inválido: {nombre!r}")
    return nombre


def resumen_cobertura() -> tuple[int, pd.DataFrame]:
    """Devuelve el número de columnas y el resumen de filas, semanas y cobertura temporal de clean."""
    df_schema, df_validacion = run_queries([
        "DESCRIBE clean.billboard_hot_100;",
        """
        SELECT
            COUNT(*) AS total_filas,
            COUNT(DISTINCT semana_ranking) AS semanas_unicas,
            COUNT(DISTINCT semana_ranking) * 100 AS filas_esperadas,
            COUNT(*) - (COUNT(DISTINCT semana_ranking) * 100) AS diferencia,
            MIN(semana_ranking) AS fecha_inicio,
            MAX(semana_ranking) AS fecha_fin
        FROM clean.billboard_hot_100;
        """,
    ])
    return len(df_schema), df_validacion


def resumen_granularidad() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Verifica unidad de observación y conteos en clean y model en una sola conexión."""
    df_llaves, df_semanal, df_model = run_queries([
        """
        SELECT
            COUNT(*) AS total_filas,
            COUNT(DISTINCT (semana_ranking, ranking_actual)) AS pares_semana_ranking,
            COUNT(DISTINCT (semana_ranking, cancion, artista)) AS ternas_semana_cancion_artista
        FROM clean.billboard_hot_100;
        """,
        """
        SELECT MIN(n) AS min_por_semana, MAX(n) AS max_por_semana, COUNT(*) AS total_semanas
        FROM (
            SELECT semana_ranking, COUNT(*) AS n
            FROM clean.billboard_hot_100
            GROUP BY semana_ranking
        );
        """,
        """
        SELECT
            COUNT(*) AS total_filas_model,
            COUNT(DISTINCT (anio, cancion, artista)) AS ternas_unicas_model,
            SUM(semanas_en_anio) AS suma_semanas_en_anio
        FROM model.billboard_cancion_anio;
        """,
    ])
    return df_llaves, df_semanal, df_model


def resumen_entidades() -> pd.DataFrame:
    """Resume artistas, canciones únicas, fonogramas simultáneos y llaves únicas en clean."""
    return myquery("""
        WITH eventos_semana AS (
            SELECT
                semana_ranking,
                cancion,
                artista,
                COUNT(*) AS num_fonogramas
            FROM clean.billboard_hot_100
            GROUP BY semana_ranking, cancion, artista
        )
        SELECT
            (SELECT COUNT(DISTINCT artista) FROM clean.billboard_hot_100) AS total_artistas,
            (SELECT COUNT(*) FROM (
                SELECT DISTINCT cancion, artista FROM clean.billboard_hot_100
            )) AS total_canciones,
            SUM(CASE WHEN num_fonogramas = 1 THEN num_fonogramas ELSE 0 END)::INTEGER AS registros_un_fonograma,
            SUM(CASE WHEN num_fonogramas > 1 THEN num_fonogramas ELSE 0 END)::INTEGER AS registros_multiples_fonogramas,
            SUM(num_fonogramas)::INTEGER AS total_registros,
            (SELECT COUNT(DISTINCT row_id) FROM clean.billboard_hot_100) AS registros_unicos_id
        FROM eventos_semana;
    """)


def resumen_nulos(tabla: str = "clean.billboard_hot_100") -> pd.DataFrame:
    """Cuenta valores nulos y porcentaje de faltantes por cada columna de la tabla indicada."""
    tabla_segura = _validar_identificador(tabla)
    with duckdb.connect(str(get_db_path()), read_only=True) as con:
        columnas = con.execute(f"DESCRIBE {tabla_segura};").df()["column_name"].tolist()
        partes = [
            f"SELECT '{col}' AS columna, "
            f"COUNT(*) FILTER (WHERE \"{col}\" IS NULL) AS nulos, "
            f"ROUND(100.0 * COUNT(*) FILTER (WHERE \"{col}\" IS NULL) / COUNT(*), 3) AS pct_nulos "
            f"FROM {tabla_segura}"
            for col in columnas
        ]
        return con.execute(" UNION ALL ".join(partes)).df()


def validar_calidad_clean() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Devuelve tipos raw vs clean, conteo de nulos, rangos inválidos y valores fuera de rango."""
    df_tipos_raw, df_tipos_clean, df_invalidos, df_fuera_rango = run_queries([
        "DESCRIBE raw.billboard_hot_100_current;",
        "DESCRIBE clean.billboard_hot_100;",
        """
        SELECT
            SUM(CASE WHEN ranking_actual NOT BETWEEN 1 AND 100 THEN 1 ELSE 0 END) AS ranking_fuera_rango,
            SUM(CASE WHEN ranking_semanapasada IS NOT NULL AND ranking_semanapasada NOT BETWEEN 1 AND 100 THEN 1 ELSE 0 END) AS sempasada_fuera_rango,
            SUM(CASE WHEN mejor_posicion NOT BETWEEN 1 AND 100 THEN 1 ELSE 0 END) AS mejor_pos_fuera_rango,
            SUM(CASE WHEN mejor_posicion > ranking_actual THEN 1 ELSE 0 END) AS mejor_pos_peor_que_actual,
            SUM(CASE WHEN semanas_en_lista <= 0 THEN 1 ELSE 0 END) AS semanas_lista_no_pos,
            SUM(CASE WHEN semanas_en_no1 IS NOT NULL AND (semanas_en_no1 <= 0 OR semanas_en_no1 > semanas_en_lista) THEN 1 ELSE 0 END) AS semanas_no1_inconsistente
        FROM clean.billboard_hot_100;
        """,
        """
        SELECT ranking_semanapasada, COUNT(*) AS n
        FROM clean.billboard_hot_100
        WHERE ranking_semanapasada NOT BETWEEN 1 AND 100
        GROUP BY 1
        ORDER BY n DESC
        LIMIT 10;
        """,
    ])
    df_nulos = resumen_nulos("clean.billboard_hot_100")
    return (
        df_tipos_raw[["column_name", "column_type"]],
        df_tipos_clean[["column_name", "column_type"]],
        df_nulos,
        df_invalidos,
        df_fuera_rango,
    )


def ejemplos_colisiones(
    tabla: str,
    columnas_llave: list[str],
    limite: int = 12,
    ordenar_por: list[str] | None = None,
) -> pd.DataFrame:
    """Devuelve ejemplos de filas con llaves repetidas según las columnas indicadas."""
    tabla_segura = _validar_identificador(tabla)
    llaves = [_validar_identificador(c, _COL_RE) for c in columnas_llave]
    cols_str = ", ".join(llaves)
    order_cols = [_validar_identificador(c, _COL_RE) for c in (ordenar_por or llaves)]
    order_str = ", ".join(f"c.{c}" for c in order_cols)
    return myquery(
        f"""
        SELECT c.*
        FROM {tabla_segura} c
        JOIN (
            SELECT {cols_str}
            FROM {tabla_segura}
            GROUP BY {cols_str}
            HAVING COUNT(*) > 1
        ) d USING ({cols_str})
        ORDER BY {order_str}
        LIMIT ?;
        """,
        [limite],
    )


def resumen_duplicados() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Verifica filas idénticas en raw y colisiones por posición o por canción-semana en clean."""
    df_identicas = myquery("""
        SELECT COUNT(*) - COUNT(DISTINCT (
            chart_week, current_week, title, performer,
            last_week, peak_pos, wks_on_chart, wks_at_no1
        )) AS filas_identicas
        FROM raw.billboard_hot_100_current;
    """)
    df_colisiones_pos = ejemplos_colisiones(
        "clean.billboard_hot_100",
        ["semana_ranking", "ranking_actual"],
    )
    df_colisiones_cancion = ejemplos_colisiones(
        "clean.billboard_hot_100",
        ["semana_ranking", "cancion", "artista"],
        ordenar_por=["semana_ranking", "cancion"],
    )
    return df_identicas, df_colisiones_pos, df_colisiones_cancion


def evidencia_clean() -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Valida consistencia entre raw y clean, tipos aplicados e integridad de row_id."""
    df_raw_vs_clean, df_tipos, df_integridad = run_queries([
        """
        SELECT
            'raw' AS capa,
            COUNT(*) AS total_filas,
            COUNT(*) FILTER (WHERE last_week = 'NA' OR last_week IS NULL) AS faltantes_semana_pasada,
            COUNT(*) FILTER (WHERE wks_at_no1 = 'NA' OR wks_at_no1 IS NULL) AS faltantes_semanas_no1
        FROM raw.billboard_hot_100_current
        UNION ALL
        SELECT
            'clean' AS capa,
            COUNT(*) AS total_filas,
            COUNT(*) FILTER (WHERE ranking_semanapasada IS NULL) AS faltantes_semana_pasada,
            COUNT(*) FILTER (WHERE semanas_en_no1 IS NULL) AS faltantes_semanas_no1
        FROM clean.billboard_hot_100;
        """,
        "DESCRIBE clean.billboard_hot_100;",
        """
        SELECT
            COUNT(*) AS total_filas,
            COUNT(DISTINCT row_id) AS row_id_unicos,
            MIN(row_id) AS row_id_min,
            MAX(row_id) AS row_id_max
        FROM clean.billboard_hot_100;
        """,
    ])
    return df_raw_vs_clean, df_tipos, df_integridad


def resumen_categoricas(top_n: int = 10) -> tuple[pd.DataFrame, pd.DataFrame, pd.DataFrame]:
    """Calcula cardinalidad de títulos/artistas y Top N de artistas y canciones en clean."""
    df_card, df_top_artistas, df_top_canciones = run_queries([
        """
        SELECT
            COUNT(DISTINCT cancion) AS canciones_unicas,
            COUNT(DISTINCT artista) AS artistas_unicos,
            COUNT(DISTINCT (cancion, artista)) AS pares_cancion_artista,
            SUM(CASE WHEN cancion IS NULL OR TRIM(cancion) = '' THEN 1 ELSE 0 END) AS canciones_vacias,
            SUM(CASE WHEN artista IS NULL OR TRIM(artista) = '' THEN 1 ELSE 0 END) AS artistas_vacios
        FROM clean.billboard_hot_100;
        """,
        (
            """
            SELECT artista, COUNT(*) AS apariciones, COUNT(DISTINCT cancion) AS canciones_distintas
            FROM clean.billboard_hot_100
            GROUP BY artista
            ORDER BY apariciones DESC
            LIMIT ?;
            """,
            [top_n],
        ),
        (
            """
            SELECT cancion, artista, MAX(semanas_en_lista) AS semanas_en_chart, MIN(ranking_actual) AS mejor_pos
            FROM clean.billboard_hot_100
            GROUP BY cancion, artista
            ORDER BY semanas_en_chart DESC
            LIMIT ?;
            """,
            [top_n],
        ),
    ])
    return df_card, df_top_artistas, df_top_canciones


def resumen_numerico(
    tabla: str = "clean.billboard_hot_100",
    columnas: list[str] | None = None,
    percentiles: tuple[float, ...] = (0.25, 0.5, 0.75, 0.99),
) -> pd.DataFrame:
    """Calcula estadísticas descriptivas en DuckDB equivalentes a pandas.DataFrame.describe."""
    tabla_segura = _validar_identificador(tabla)
    cols = columnas or [
        "semanas_en_lista",
        "semanas_en_no1",
        "ranking_actual",
        "ranking_semanapasada",
        "mejor_posicion",
    ]
    cols_seguras = [_validar_identificador(c, _COL_RE) for c in cols]
    etiquetas_pct = [f"{int(round(p * 100))}%" for p in percentiles]
    indice = ["count", "mean", "std", "min", *etiquetas_pct, "max"]

    subconsultas = []
    for col in cols_seguras:
        pct_sql = ", ".join(
            f"QUANTILE_CONT({col}, {p})::DOUBLE AS \"{lbl}\""
            for p, lbl in zip(percentiles, etiquetas_pct, strict=True)
        )
        subconsultas.append(
            f"""
            SELECT
                '{col}' AS columna,
                COUNT({col})::DOUBLE AS count,
                AVG({col})::DOUBLE AS mean,
                STDDEV_SAMP({col})::DOUBLE AS std,
                MIN({col})::DOUBLE AS min,
                {pct_sql},
                MAX({col})::DOUBLE AS max
            FROM {tabla_segura}
            """
        )

    df_stats = myquery(" UNION ALL ".join(subconsultas))
    df_res = df_stats.set_index("columna").T
    df_res = df_res.loc[indice, cols_seguras].round(2)
    df_res.index.name = None
    df_res.columns.name = None
    return df_res


def resumen_temporal() -> tuple[pd.DataFrame, pd.DataFrame]:
    """Verifica cobertura temporal, saltos entre ediciones y distribución por día de la semana."""
    df_rango, df_dias = run_queries([
        """
        WITH semanas AS (
            SELECT DISTINCT semana_ranking
            FROM clean.billboard_hot_100
        ),
        dif AS (
            SELECT
                semana_ranking,
                DATEDIFF('day', LAG(semana_ranking) OVER (ORDER BY semana_ranking), semana_ranking) AS dias_entre_ediciones
            FROM semanas
        )
        SELECT
            MIN(semana_ranking) AS fecha_min,
            MAX(semana_ranking) AS fecha_max,
            COUNT(*) AS total_semanas,
            MIN(dias_entre_ediciones) AS min_dias_entre_semanas,
            MAX(dias_entre_ediciones) AS max_dias_entre_semanas,
            SUM(CASE WHEN dias_entre_ediciones IS NOT NULL AND dias_entre_ediciones <> 7 THEN 1 ELSE 0 END) AS saltos_distintos_de_7_dias
        FROM dif;
        """,
        """
        SELECT DAYNAME(semana_ranking) AS dia_semana, COUNT(DISTINCT semana_ranking) AS semanas
        FROM clean.billboard_hot_100
        GROUP BY 1
        ORDER BY 2 DESC;
        """,
    ])
    return df_rango, df_dias
