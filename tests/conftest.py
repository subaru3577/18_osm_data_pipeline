"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import Point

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
