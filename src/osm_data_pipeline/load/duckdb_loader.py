"""Load GeoParquet into DuckDB."""

from pathlib import Path

import duckdb


def load_geoparquet(
    parquet_path: Path,
    db_path: Path,
    area_name: str,
    layer_name: str,
) -> str:
    """Load geoparquer files and store in DuckDb as a new table."""
    table_name = f"{area_name}_{layer_name}"
    script = f"""
    CREATE OR REPLACE TABLE "{table_name}"
    AS SELECT * FROM read_parquet(?);"""

    db_path.parent.mkdir(parents=True, exist_ok=True)
    with duckdb.connect(str(db_path)) as con:
        con.execute("INSTALL spatial;")
        con.execute("LOAD spatial;")
        con.execute(script, [str(parquet_path)])

    return table_name
