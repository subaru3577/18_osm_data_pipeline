"""Unit tests for osm_data_pipeline.transform.features."""

from typing import Any

import geopandas as gpd
import pytest
from geopandas.testing import assert_geodataframe_equal
from shapely.geometry import (
    GeometryCollection,
    LineString,
    MultiLineString,
    MultiPoint,
    MultiPolygon,
    Point,
    Polygon,
)

from osm_data_pipeline.transform.features import classify

TEST_POINT = Point([0, 1])
TEST_MULTIPOINT = MultiPoint([(0, 0), (1, 1)])
TEST_LINE = LineString([(0, 0), (1, 1)])
TEST_MULTILINE = MultiLineString([[(0, 0), (1, 1)], [(3, 3), (4, 4)]])
TEST_POLYGON = Polygon([(0, 0), (1, 0), (1, 1), (0, 1)])
TEST_MULTIPOLYGON = MultiPolygon(
    [
        Polygon([(0, 0), (1, 0), (1, 1)]),
        Polygon([(2, 2), (3, 2), (3, 3)]),
    ]
)
TEST_GEOM_COLLECTION = GeometryCollection([Point(0, 0), LineString([(0, 0), (1, 1)])])


@pytest.mark.parametrize(
    ["geometry", "expected"],
    [
        pytest.param(TEST_POINT, "point", id="point"),
        pytest.param(TEST_MULTIPOINT, "point", id="multi point"),
        pytest.param(TEST_LINE, "line", id="line"),
        pytest.param(TEST_MULTILINE, "line", id="multi line"),
        pytest.param(TEST_POLYGON, "polygon", id="polygon"),
        pytest.param(TEST_MULTIPOLYGON, "polygon", id="multi polygon"),
    ],
)
def test_classify(geometry: Any, expected: str) -> None:
    df = gpd.GeoDataFrame(data={"id": [1]}, geometry=[geometry], crs="EPSG:4326")
    classified = classify(df)
    assert "geometry_type" in classified.columns
    assert all(classified["geometry_type"] == expected)


def test_classify_geom_collection() -> None:
    df = gpd.GeoDataFrame(data={"id": [1]}, geometry=[TEST_GEOM_COLLECTION], crs="EPSG:4326")
    classified = classify(df)
    assert "geometry_type" in classified.columns
    assert classified["geometry_type"].isna().all()


def test_does_not_mutate_input() -> None:
    df = gpd.GeoDataFrame(data={"id": [1]}, geometry=[TEST_POINT], crs="EPSG:4326")
    expected = df.copy()
    classify(df)
    assert_geodataframe_equal(df, expected)
