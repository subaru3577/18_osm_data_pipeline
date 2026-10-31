"""Write GeoParquet output."""

import json
import logging
from pathlib import Path

import geopandas as gpd

logger = logging.getLogger(__name__)


def write_geoparquet(
    df: gpd.GeoDataFrame,
    out_dir: Path,
    area_name: str,
    layer_name: str,
) -> Path:
    """Write out GeoDataframe as a Geoparquet file.

    Arguments:
    -------
    df: GeoDataFrame to write out.
    out_dir: Export directory as a Path object. If not exist, create the directory.
    area_name: Area name to add to export path. Used as a sub folder name.
    layer_name: Layer name used as a file name.

    """
    df = df.copy()
    df["tags"] = df["tags"].apply(json.dumps, ensure_ascii=False)
    export_path = out_dir / area_name / f"{layer_name}.parquet"
    export_path.parent.mkdir(parents=True, exist_ok=True)

    df.to_parquet(export_path)
    logger.info(f"Geoparquet was successfully exported to {export_path}.")
    return export_path
