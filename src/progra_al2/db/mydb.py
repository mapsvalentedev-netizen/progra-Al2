import os
from pathlib import Path

import duckdb
import pandas as pd

_DEFAULT_DB_PATH = Path(__file__).resolve().parents[3] / "data/db/billboard-hot-100.duckdb"


def get_db_path() -> Path:
    """Devuelve la ruta a la base DuckDB usando la variable DB o la ruta local por defecto."""
    env_db = os.environ.get("DB")
    return Path(env_db) if env_db else _DEFAULT_DB_PATH


DB_PATH = get_db_path()


def myquery(sql: str, params: list[object] | tuple[object, ...] | None = None) -> pd.DataFrame:
    """Ejecuta una consulta SQL de solo lectura y devuelve un DataFrame."""
    with duckdb.connect(str(get_db_path()), read_only=True) as con:
        return con.execute(sql, params or []).df()


def run_queries(queries: list[str | tuple[str, list[object] | tuple[object, ...]]]) -> list[pd.DataFrame]:
    """Ejecuta múltiples consultas en una sola conexión DuckDB de solo lectura."""
    with duckdb.connect(str(get_db_path()), read_only=True) as con:
        resultados: list[pd.DataFrame] = []
        for item in queries:
            if isinstance(item, tuple):
                sql, params = item
                resultados.append(con.execute(sql, params).df())
            else:
                resultados.append(con.execute(item).df())
        return resultados
