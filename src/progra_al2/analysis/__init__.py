"""Funciones de perfilado y consultas analíticas sobre DuckDB."""

from progra_al2.analysis.profiling import (
    ejemplos_colisiones,
    evidencia_clean,
    resumen_categoricas,
    resumen_cobertura,
    resumen_duplicados,
    resumen_entidades,
    resumen_granularidad,
    resumen_nulos,
    resumen_numerico,
    resumen_temporal,
    validar_calidad_clean,
)
from progra_al2.analysis.queries import (
    artistas_recientes_no1,
    canciones_temporada,
    estadisticas_artistas,
    regresos_catalogo,
    serie_anual_cancion,
    top_artistas_no1,
    top_canciones_no1,
    top_canciones_semanas,
)

__all__ = [
    "artistas_recientes_no1",
    "canciones_temporada",
    "ejemplos_colisiones",
    "estadisticas_artistas",
    "evidencia_clean",
    "regresos_catalogo",
    "resumen_categoricas",
    "resumen_cobertura",
    "resumen_duplicados",
    "resumen_entidades",
    "resumen_granularidad",
    "resumen_nulos",
    "resumen_numerico",
    "resumen_temporal",
    "serie_anual_cancion",
    "top_artistas_no1",
    "top_canciones_no1",
    "top_canciones_semanas",
    "validar_calidad_clean",
]
