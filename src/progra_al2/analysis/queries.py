import pandas as pd

from progra_al2.db.mydb import myquery, run_queries

_CTE_APARICIONES_REGRESO = """
    apariciones AS (
        SELECT
            cancion,
            artista,
            anio,
            LAG(anio) OVER (PARTITION BY cancion, artista ORDER BY anio) AS anio_anterior
        FROM model.billboard_cancion_anio
    )
"""


def estadisticas_artistas(
    min_canciones: int = 30,
    top_n: int = 10,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Obtiene en un solo barrido el Top N de artistas y todos los que tienen >= min_canciones."""
    df_art = myquery(
        """
        SELECT
            artista,
            COUNT(DISTINCT cancion) AS total_canciones,
            SUM(semanas_en_anio) AS total_apariciones,
            SUM(semanas_en_anio) * 1.0 / COUNT(DISTINCT cancion) AS semanas_prom_por_cancion
        FROM model.billboard_cancion_anio
        GROUP BY artista
        HAVING COUNT(DISTINCT cancion) >= ?;
        """,
        [min_canciones],
    )
    df_top = (
        df_art.sort_values(
            ["total_canciones", "total_apariciones"],
            ascending=[False, False],
        )
        .head(top_n)
        .reset_index(drop=True)
        .copy()
    )
    df_top["semanas_prom_por_cancion"] = df_top["semanas_prom_por_cancion"].round(1)
    return df_top, df_art


def top_canciones_semanas(top_n: int = 10) -> pd.DataFrame:
    """Devuelve las Top N canciones por semanas acumuladas oficiales en el Hot 100."""
    return myquery(
        """
        SELECT
            cancion,
            artista,
            MAX(max_semanas_en_lista) AS total_semanas,
            SUM(semanas_en_anio) AS semanas_contadas,
            MIN(anio) AS anio_debut,
            MIN(mejor_posicion_anio) AS mejor_posicion
        FROM model.billboard_cancion_anio
        GROUP BY cancion, artista
        ORDER BY total_semanas DESC
        LIMIT ?;
        """,
        [top_n],
    )


def top_artistas_no1(top_n: int = 10) -> pd.DataFrame:
    """Devuelve los Top N artistas con más canciones #1 y su tasa de conversión."""
    return myquery(
        """
        SELECT
            artista,
            COUNT(DISTINCT CASE WHEN mejor_posicion_anio = 1 THEN cancion END) AS canciones_no1,
            COUNT(DISTINCT cancion) AS total_canciones,
            ROUND(
                100.0 * COUNT(DISTINCT CASE WHEN mejor_posicion_anio = 1 THEN cancion END)
                / COUNT(DISTINCT cancion),
                1
            ) AS tasa_no1_pct
        FROM model.billboard_cancion_anio
        GROUP BY artista
        HAVING canciones_no1 > 0
        ORDER BY canciones_no1 DESC, total_canciones DESC
        LIMIT ?;
        """,
        [top_n],
    )


def artistas_recientes_no1(anio_min: int = 2005, min_no1: int = 3) -> pd.DataFrame:
    """Lista artistas cuyo primer #1 ocurrió desde anio_min con al menos min_no1 canciones #1."""
    return myquery(
        """
        SELECT
            artista,
            COUNT(DISTINCT CASE WHEN mejor_posicion_anio = 1 THEN cancion END) AS canciones_no1,
            MIN(anio) FILTER (WHERE mejor_posicion_anio = 1) AS anio_primer_no1
        FROM model.billboard_cancion_anio
        GROUP BY artista
        HAVING canciones_no1 >= ? AND anio_primer_no1 >= ?
        ORDER BY canciones_no1 DESC, anio_primer_no1;
        """,
        [min_no1, anio_min],
    )


def top_canciones_no1(rank_limite: int = 10) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Obtiene en un solo barrido las canciones Top por semanas en #1 (con empates) y todo el universo #1."""
    df_no1 = myquery("""
        SELECT
            cancion,
            artista,
            SUM(semanas_en_no1_anio) AS semanas_no1,
            SUM(semanas_en_anio) AS semanas_totales,
            MIN(anio) FILTER (WHERE semanas_en_no1_anio > 0) AS anio_primer_no1
        FROM model.billboard_cancion_anio
        GROUP BY cancion, artista
        HAVING SUM(semanas_en_no1_anio) > 0;
    """)
    df_top = df_no1.copy()
    df_top["pct_en_no1"] = (100.0 * df_top["semanas_no1"] / df_top["semanas_totales"]).round(1)
    df_top["rank_no1"] = df_top["semanas_no1"].rank(method="min", ascending=False).astype("int64")
    df_top = (
        df_top.loc[df_top["rank_no1"] <= rank_limite, [
            "cancion",
            "artista",
            "semanas_no1",
            "semanas_totales",
            "pct_en_no1",
            "anio_primer_no1",
            "rank_no1",
        ]]
        .sort_values(["semanas_no1", "semanas_totales"], ascending=[False, False])
        .reset_index(drop=True)
    )
    return df_top, df_no1[["cancion", "artista", "semanas_no1", "semanas_totales"]]


def regresos_catalogo(
    anios_ausencia: int = 10,
    top_ejemplos: int = 10,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Resume canciones que regresan tras >= anios_ausencia fuera y sus mejores ejemplos."""
    df_decadas, df_ejemplos = run_queries([
        (
            f"""
            WITH {_CTE_APARICIONES_REGRESO}
            SELECT
                (anio // 10) * 10 AS decada_regreso,
                COUNT(DISTINCT (cancion, artista)) AS canciones_que_regresan
            FROM apariciones
            WHERE anio - anio_anterior >= ?
            GROUP BY decada_regreso
            ORDER BY decada_regreso;
            """,
            [anios_ausencia],
        ),
        (
            f"""
            WITH {_CTE_APARICIONES_REGRESO},
            regresos AS (
                SELECT cancion, artista, MIN(anio_anterior) AS antes, MIN(anio) AS regreso
                FROM apariciones
                WHERE anio - anio_anterior >= ?
                GROUP BY cancion, artista
            )
            SELECT r.cancion, r.artista, r.antes, r.regreso, MIN(m.mejor_posicion_anio) AS mejor_posicion_tras_regreso
            FROM regresos r
            JOIN model.billboard_cancion_anio m USING (cancion, artista)
            WHERE m.anio >= r.regreso
            GROUP BY ALL
            ORDER BY mejor_posicion_tras_regreso
            LIMIT ?;
            """,
            [anios_ausencia, top_ejemplos],
        ),
    ])
    return df_decadas, df_ejemplos


def serie_anual_cancion(cancion: str, artista: str) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Devuelve la serie anual en model y la distribución mensual en clean de una canción."""
    df_anual, df_meses = run_queries([
        (
            """
            SELECT anio, semanas_en_anio, semanas_en_no1_anio, mejor_posicion_anio
            FROM model.billboard_cancion_anio
            WHERE cancion = ?
              AND artista = ?
            ORDER BY anio;
            """,
            [cancion, artista],
        ),
        (
            """
            SELECT MONTHNAME(semana_ranking) AS mes, COUNT(*) AS semanas
            FROM clean.billboard_hot_100
            WHERE cancion = ?
              AND artista = ?
            GROUP BY MONTH(semana_ranking), mes
            ORDER BY MONTH(semana_ranking);
            """,
            [cancion, artista],
        ),
    ])
    return df_anual, df_meses


def canciones_temporada(min_temporadas: int = 5) -> pd.DataFrame:
    """Lista canciones estrictamente estacionales (noviembre–enero) con >= min_temporadas."""
    return myquery(
        """
        WITH resumen AS (
            SELECT
                cancion,
                artista,
                COUNT(*) AS semanas,
                COUNT(*) FILTER (WHERE MONTH(semana_ranking) IN (11, 12, 1)) AS semanas_nov_ene,
                COUNT(DISTINCT YEAR(semana_ranking + INTERVAL 2 MONTH)) AS temporadas,
                MIN(ranking_actual) AS mejor_posicion
            FROM clean.billboard_hot_100
            GROUP BY cancion, artista
        )
        SELECT cancion, artista, temporadas, semanas, mejor_posicion
        FROM resumen
        WHERE semanas = semanas_nov_ene AND temporadas >= ?
        ORDER BY temporadas DESC, mejor_posicion;
        """,
        [min_temporadas],
    )
