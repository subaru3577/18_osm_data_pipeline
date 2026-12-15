"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import LineString, Point, Polygon

from osm_data_pipeline.config import Area
from osm_data_pipeline.extract.base import Extractor

TEST_DATA_DIR = Path(__file__).parent / "data"


@pytest.fixture
def test_data_dir() -> Path:
    """Directory holding small OSM sample files committed for tests."""
    return TEST_DATA_DIR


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


@pytest.fixture
def mock_extractor() -> Extractor:
    """Return mocker for Extractor."""
    return MockExtractor()


class MockExtractor:
    """Extractor Mocker for testing."""

    def __init__(self) -> None:
        self.count = 0

    def extract(self, area: Area) -> gpd.GeoDataFrame:
        """Return raw OSM feature of desginated area as a GeoDataFrame."""
        df = gpd.GeoDataFrame(
            {
                "tags": [
                    {"building": "yes", "name": "Casino"},
                    {"highway": "primary"},
                    {"amenity": "cafe"},
                    {},
                ],
            },
            geometry=[
                Polygon(((0, 0), (0, 1), (1, 1), (1, 0), (0, 0))),
                LineString([[0, 0], [1, 0], [1, 1]]),
                Point(1, 1),
                None,
            ],
            index=pd.Index(["way/12345", "way/67890", "node/111", "node/4"], name="feature_id"),
            crs="EPSG:4326",
        )
        self.count = self.count + 1
        return df
