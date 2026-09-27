"""Geometry cleaning and CRS handling.

TODO: validate/fix geometries and ensure a single CRS (EPSG:4326).
"""

from __future__ import annotations

import logging

import geopandas as gpd

logger = logging.getLogger(__name__)


def clean(df: gpd.GeoDataFrame, crs: str = "EPSG:4326") -> gpd.GeoDataFrame:
    if not isinstance(df, gpd.GeoDataFrame):
        raise TypeError(f"df is not GeoDataFrame but {type(df)}.")
    original_records = len(df)
    df = df[df["geometry"].notna()]
    records_removed = original_records - len(df)
    logger.info(
        f"Geometry missing {records_removed} records were removed from {original_records} records."
    )
    if df.crs != crs:
        df = df.to_crs(crs=crs)

    if not df["geometry"].is_valid.all():
        invalid_records = len(df.loc[~df["geometry"].is_valid])
        df["geometry"] = df["geometry"].make_valid()
        logger.info(f"{invalid_records} records with invalid geometries were fixed.")
    return df
