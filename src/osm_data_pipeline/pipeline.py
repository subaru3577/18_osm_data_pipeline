"""Orchestration: wire extract -> transform -> load together."""

import logging
from pathlib import Path

from osm_data_pipeline.config import Area, Layer, Settings
from osm_data_pipeline.extract.base import Extractor
from osm_data_pipeline.extract.overpass import OverpassExtractor
from osm_data_pipeline.extract.pbf import PBFExtractor
from osm_data_pipeline.load.duckdb_loader import load_geoparquet
from osm_data_pipeline.transform.clean import clean
from osm_data_pipeline.transform.features import classify
from osm_data_pipeline.transform.geoparquet import write_geoparquet
from osm_data_pipeline.transform.tags import select_layer

logger = logging.getLogger(__name__)


def run(
    area: Area,
    layers: dict[str, Layer],
    extractor: Extractor,
    out_dir: Path,
    db_path: Path,
) -> list[str]:
    """End-to-end pipeline and return list of processed table names.

    End-to-end: OSM -> GeoParquet -> DuckDB

    Arguments:
    ------
    area: Area object. Which area to obtain data (e.g. Monaco).
    layers: Dictionary of Layer object. Which layer to extract (e.g. buildings, highways)
    extractor: OverpassExtractor or PBFExtractor object to extract OSM data.
    out_dir: Geoparquest file export directory.
    db_path: DuckDB directory.

    """
    processed_tables = []
    df = extractor.extract(area).pipe(clean).pipe(classify)
    for layer in layers.values():
        logger.info("Processing %s in %s...", layer.name, area.name)
        parquet_path = df.pipe(select_layer, layer).pipe(
            write_geoparquet, out_dir, area.name, layer.name
        )
        processed_tables.append(load_geoparquet(parquet_path, db_path, area.name, layer.name))
        logger.info("Completed processing for %s in %s...", layer.name, area.name)
    return processed_tables


def get_extractor(area: Area, settings: Settings) -> Extractor:
    """Generate Extractor object using either Area's PBF URL or bbox.

    Arguments:
    ------
    area: Area object to generate Extractor. Checked if area has either PBF URL or BBOX.
    settings: Settings object to define working directory.

    """
    working_dir = settings.data_dir / "raw"
    if area.pbf_url is not None:
        return PBFExtractor(working_dir)
    else:
        return OverpassExtractor(overpass_url=settings.overpass_url, working_dir=working_dir)
