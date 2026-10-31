"""Select the records of one layer according to YML file and expand its tags into columns."""

from __future__ import annotations

import logging

import geopandas as gpd
import pandas as pd

from osm_data_pipeline.config import Layer

logger = logging.getLogger(__name__)


def select_layer(df: gpd.GeoDataFrame, layer: Layer) -> gpd.GeoDataFrame:
    """Select the records matching a layer definition.

    A record is kept when its geometry type is one of ``layer.geometry_types``
    AND it matches at least one of ``layer.tags`` (conditions are OR-ed).

    Parameters
    ----------
    df : gpd.GeoDataFrame
        Output of ``features.classify``: needs ``tags`` (dict) and
        ``geometry_type`` columns.
    layer : Layer
        Layer definition to extract data based on YML file.
        A tag condition is either ``True`` (the key exists) or a list of accepted values.

    Returns
    -------
    gpd.GeoDataFrame
        Matching records, with one column per tag key in ``layer.tags``
        (``:`` replaced by ``_``). Empty if nothing matches. The input is
        not modified.

    Raises
    ------
    ValueError
        If a tag condition is ``False``, which has no defined meaning.
    """
    # Start from all-False.
    tag_mask = pd.Series(False, index=df.index)
    for key, condition in layer.tags.items():
        values = df["tags"].str.get(key)
        if isinstance(condition, list):
            tag_mask |= values.isin(condition)
        elif condition is True:
            tag_mask |= values.notna()
        else:
            raise ValueError(
                f"Tag condition for {key!r} in layer {layer.name!r} must be True or a list."
            )

    geometry_mask = df["geometry_type"].isin(layer.geometry_types)
    selected = df[geometry_mask & tag_mask].copy()

    for key in layer.tags:
        selected[key.replace(":", "_")] = selected["tags"].str.get(key)

    logger.info(f"Layer {layer.name!r}: selected {len(selected)} of {len(df)} records.")
    return selected
