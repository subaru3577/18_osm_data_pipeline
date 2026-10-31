"""Unit tests for osm_data_pipeline.load.duckdb_loader."""

from pathlib import Path

import duckdb
import geopandas as gpd
import pytest

from osm_data_pipeline.load.duckdb_loader import load_geoparquet
from osm_data_pipeline.transform.geoparquet import write_geoparquet

_AREA_NAME = "test_area"
_LAYER_NAME = "test_layer"
_TABLE_NAME = f"{_AREA_NAME}_{_LAYER_NAME}"


@pytest.fixture
def db_path(tmp_path: Path) -> Path:
    return tmp_path / "warehouse" / "test.duckdb"


@pytest.fixture
def parquet_path(layer_df: gpd.GeoDataFrame, tmp_path: Path) -> Path:
    return write_geoparquet(layer_df, tmp_path / "processed", _AREA_NAME, _LAYER_NAME)


def test_load_geoparquet(
    layer_df: gpd.GeoDataFrame,
    db_path: Path,
    parquet_path: Path,
) -> None:
    """Test load_geoparquet."""
    table_name = load_geoparquet(
        parquet_path=parquet_path,
        db_path=db_path,
        area_name=_AREA_NAME,
        layer_name=_LAYER_NAME,
    )
    assert table_name == _TABLE_NAME
    assert db_path.exists()

    with duckdb.connect(str(db_path)) as con:
        df = con.execute(f"""SELECT * FROM {table_name}""").df()
        assert len(df) == len(layer_df)
        row = con.execute(
            """
            SELECT data_type 
            FROM information_schema.columns
            WHERE table_name = ? AND column_name = ?""",
            [table_name, "geometry"],
        ).fetchone()
        assert row == ("GEOMETRY",)


def test_load_geoparquet_twice(
    layer_df: gpd.GeoDataFrame,
    db_path: Path,
    parquet_path: Path,
) -> None:
    """Test load_geoparquet and confirm no duplicate records are created."""
    table_name = load_geoparquet(
        parquet_path=parquet_path,
        db_path=db_path,
        area_name=_AREA_NAME,
        layer_name=_LAYER_NAME,
    )
    table_name = load_geoparquet(
        parquet_path=parquet_path,
        db_path=db_path,
        area_name=_AREA_NAME,
        layer_name=_LAYER_NAME,
    )
    with duckdb.connect(str(db_path)) as con:
        df = con.execute(f"""SELECT * FROM {table_name}""").df()
        assert len(df) == len(layer_df)
