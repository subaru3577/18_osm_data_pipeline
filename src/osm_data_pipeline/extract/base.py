"""Common interface for OSM extractors."""

from __future__ import annotations

from typing import Protocol

import geopandas as gpd

from osm_data_pipeline.config import Area


class ExtractionError(Exception):
    """Exception Error raised when OSM data extraction fails."""


class Extractor(Protocol):
    """Common interface for pbf.py and overpass.py."""

    def extract(self, area: Area) -> gpd.GeoDataFrame:
        """Return raw OSM feature of desginated area as a GeoDataFrame.

        Include a `feature_id`-indexed (format: "<type>/<id>") GeoDataFrame
        with `tags` (dict) and `geometry` columns.

        Raises:
            ExtractionError: When extraction fails.
        """
        ...
