"""Unit tests for transformation/clean.py"""

from __future__ import annotations

import geopandas as gpd
import pytest
from geopandas.testing import assert_geodataframe_equal
from shapely.geometry import Point, Polygon

from osm_data_pipeline.transform.clean import clean

BOWTIE = Polygon([(0, 0), (1, 1), (1, 0), (0, 1)])
TEST_GEOM = Point([0, 1])


def test_raises_type_error_for_non_geodataframe() -> None:
    with pytest.raises(TypeError):
        clean(df="aaaa")  # type: ignore[arg-type]


def test_raises_value_error_when_crs_missing() -> None:
    df = gpd.GeoDataFrame(data={"id": [1]}, geometry=[TEST_GEOM])
    with pytest.raises(ValueError):
        clean(df)


def test_drops_rows_without_geometry() -> None:
    df = gpd.GeoDataFrame(data={"id": [1, 2]}, geometry=[None, TEST_GEOM], crs="EPSG:4326")
    assert len(clean(df)) == 1


def test_empty_result_is_reprojected() -> None:
    df = gpd.GeoDataFrame(data={"id": [1]}, geometry=[None], crs="EPSG:27700")
    cleaned = clean(df)
    assert cleaned.crs == 4326
    assert len(cleaned) == 0


def test_fixes_invalid_geometry() -> None:
    df = gpd.GeoDataFrame(data={"id": [1]}, geometry=[BOWTIE], crs="EPSG:4326")
    assert clean(df)["geometry"].is_valid.all()


def test_does_not_mutate_input() -> None:
    df = gpd.GeoDataFrame(data={"id": [1]}, geometry=[BOWTIE], crs="EPSG:4326")
    expected = df.copy()
    clean(df)
    assert_geodataframe_equal(df, expected)
