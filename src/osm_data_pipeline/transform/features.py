"""Classify records with their geometry types."""

import logging

import geopandas as gpd

logger = logging.getLogger(__name__)

GEOM_TYPE = {
    "Point": "point",
    "MultiPoint": "point",
    "LineString": "line",
    "MultiLineString": "line",
    "Polygon": "polygon",
    "MultiPolygon": "polygon",
}


def classify(df: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Add geometry_type column based on geometry types.

    Arguments:
    --------
    df: GeoDataFrame to add geometry_type.
    """
    df = df.copy()
    df["geometry_type"] = df["geometry"].geom_type.map(GEOM_TYPE)
    non_classified = df["geometry_type"].isna().sum()
    if non_classified > 0:
        logger.warning(f"{non_classified} records' geometeries cannot be classified.")
    return df
