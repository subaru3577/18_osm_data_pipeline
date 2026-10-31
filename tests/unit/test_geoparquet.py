"""Unit tests for osm_data_pipeline.transform.geoparquet."""

import json
from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
from geopandas.testing import assert_geodataframe_equal
from shapely.geometry import Point

from osm_data_pipeline.transform.geoparquet import write_geoparquet


@pytest.fixture
def layer_df() -> gpd.GeoDataFrame:
    """Return layer df for tests."""
    return gpd.GeoDataFrame(
        {
            "tags": [{"building": "yes"}, {"building": "house", "name": "東京タワー"}, {}],
            "geometry_type": ["point", "point", "point"],
        },
        geometry=[Point(0, 0), Point(1, 1), Point(2, 2)],
        index=pd.Index([1, 2, 3], name="feature_id"),
        crs="EPSG:4326",
    )


def test_write_geoparquet(layer_df: gpd.GeoDataFrame, tmp_path: Path) -> None:
    """Test write out geoparquet."""
    export_path = write_geoparquet(
        layer_df, out_dir=tmp_path, area_name="test_area", layer_name="test_layer"
    )
    exported = gpd.read_parquet(export_path)
    layer_df_tags = layer_df["tags"].to_dict()
    exported_tags = exported["tags"].apply(json.loads).to_dict()

    expected_path = tmp_path / "test_area" / "test_layer.parquet"
    # Input must not be modified.
    assert layer_df["tags"].apply(lambda x: isinstance(x, dict)).all()
    assert export_path == expected_path
    assert_geodataframe_equal(layer_df.drop(columns=["tags"]), exported.drop(columns=["tags"]))
    assert layer_df_tags == exported_tags


def test_write_empty_geoparquet(
    layer_df: gpd.GeoDataFrame,
    tmp_path: Path,
) -> None:
    """Test write out empty geoparquet."""
    layer_df = layer_df.iloc[0:0]
    export_path = write_geoparquet(
        layer_df, out_dir=tmp_path, area_name="test_area", layer_name="test_layer"
    )
    exported = gpd.read_parquet(export_path)
    assert_geodataframe_equal(layer_df, exported)
