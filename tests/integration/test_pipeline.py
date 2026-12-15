"""End-to-end: OSM -> GeoParquet -> DuckDB."""

from pathlib import Path

import duckdb
import pytest

from osm_data_pipeline.config import Area, Layer
from osm_data_pipeline.extract.base import Extractor
from osm_data_pipeline.pipeline import run

pytestmark = pytest.mark.integration


def test_pipeline_end_to_end(tmp_path: Path, mock_extractor: Extractor) -> None:
    """Test the pipeline to return expected output."""
    area_name = "test_area"
    area = Area(name=area_name, pbf_url="test.....")
    layers = {
        "buildings": Layer(name="buildings", geometry_types=["polygon"], tags={"building": True}),
        "highways": Layer(name="highways", geometry_types=["line"], tags={"highway": True}),
    }
    out_dir = tmp_path / "processed"
    db_path = tmp_path / "warehouse" / "test.duckdb"

    processed_tables = run(
        area=area,
        layers=layers,
        extractor=mock_extractor,
        out_dir=out_dir,
        db_path=db_path,
    )

    with duckdb.connect(str(db_path)) as con:
        expected_data = {"buildings": ["way/12345"], "highways": ["way/67890"]}
        for layer_name, expected in expected_data.items():
            table_name = f"{area_name}_{layer_name}"
            assert table_name in processed_tables
            table = con.execute(f"""
                    SELECT feature_id 
                    FROM {table_name}
                    ORDER BY feature_id
                """).df()
            assert table["feature_id"].tolist() == expected

    assert mock_extractor.count == 1
