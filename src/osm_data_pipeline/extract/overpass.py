"""Fetch OSM data from the Overpass API."""

from __future__ import annotations

from pathlib import Path

import geopandas as gpd
import httpx
import pandas as pd
from shapely.geometry import LineString, Point

from osm_data_pipeline.config import Area
from osm_data_pipeline.extract.base import ExtractionError


class OverpassExtractor:
    """Extract OSM data using Overpass URL."""

    def __init__(self, overpass_url: str, cache_dir: Path, working_dir: Path):
        self.overpass_url = overpass_url
        self.cache_dir = cache_dir
        self.working_dir = working_dir

    def extract(self, area: Area) -> gpd.GeoDataFrame:
        """Extract OSM data for the passed Area object and return as gdf."""
        if area.bbox is None:
            raise ExtractionError("bbox is not found.")
        south, west, north, east = area.bbox[1], area.bbox[0], area.bbox[3], area.bbox[2]

        query = f"""
        [out:json];
        (
        node({south},{west},{north},{east});
        way({south},{west},{north},{east});
        relation({south},{west},{north},{east});
        );
        out geom;
        """
        try:
            response = httpx.post(self.overpass_url, data={"data": query})
            response.raise_for_status()
        except Exception as e:
            raise ExtractionError("Extraction from overpass has failed.") from e
        elements = response.json()["elements"]
        elements = pd.DataFrame(data=elements)
        if elements.empty:
            return gpd.GeoDataFrame(
                columns=["tags", "geometry"], geometry="geometry", crs="EPSG:4326"
            ).rename_axis("feature_id")

        elements["feature_id"] = elements["type"] + "/" + elements["id"].astype(str)
        elements = elements.set_index(keys=["feature_id"])
        elements["tags"] = elements["tags"].apply(lambda t: t if isinstance(t, dict) else {})
        elements["geometry"] = elements.apply(self._to_geometry, axis=1)
        return gpd.GeoDataFrame(elements, geometry="geometry", crs="EPSG:4326")

    def _to_geometry(self, row: pd.Series) -> Point | LineString | None:
        if row["type"] == "node":
            return Point(row["lon"], row["lat"])
        elif row["type"] == "way":
            coords = [(point["lon"], point["lat"]) for point in row["geometry"]]
            return LineString(coords)
        else:
            return None
