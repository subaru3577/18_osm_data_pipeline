"""Read OSM data from .osm.pbf files via quackosm."""

from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import quackosm

from osm_data_pipeline.config import Area
from osm_data_pipeline.extract.base import ExtractionError


class PBFExtractor:
    """Extract OSM data using Protocolbuffer Binary Format (PBF) URL."""

    def __init__(self, cache_dir: Path, working_dir: Path) -> None:
        self.cache_dir = cache_dir
        self.working_dir = working_dir

    def extract(self, area: Area) -> gpd.GeoDataFrame:
        """Extract OSM data from PBF URL and transform to a GeoDataFrame."""
        if area.pbf_url is None:
            raise ExtractionError("pbf_url is not found.")
        try:
            return quackosm.convert_pbf_to_geodataframe(
                pbf_path=area.pbf_url, working_directory=self.working_dir
            )
        except Exception as e:
            raise ExtractionError("pbf conversion has failed.") from e
