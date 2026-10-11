"""Geometry cleaning and CRS handling."""

from __future__ import annotations

import logging

import geopandas as gpd

logger = logging.getLogger(__name__)


def clean(df: gpd.GeoDataFrame, crs: str = "EPSG:4326") -> gpd.GeoDataFrame:
    """Clean GeoDataFrame.

    Apply the following changes to the GeoDataFrame.
    - Remove records with no geometry.
    - Setting the passed CRS.
    - Make geometry valid.

    Arguments:
    ----------
    df: GeoDataFrame to clean. CRS must be set.
    crs: CRS to set to df.
    """
    if not isinstance(df, gpd.GeoDataFrame):
        raise TypeError(f"df is not GeoDataFrame but {type(df)}.")
    if df.crs is None:
        raise ValueError("CRS is not set to df.")
    original_records = len(df)
    df = df[df["geometry"].notna()].copy()
    records_removed = original_records - len(df)
    logger.info(
        f"Geometry missing {records_removed} records were removed from {original_records} records."
    )

    if df.crs != crs:
        df = df.to_crs(crs=crs)
    invalid = ~df["geometry"].is_valid
    if invalid.any():
        invalid_records = invalid.sum()
        df["geometry"] = df["geometry"].make_valid()
        logger.info(f"{invalid_records} records with invalid geometries were fixed.")
    return df
