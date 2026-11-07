"""End-to-end: OSM -> GeoParquet -> DuckDB."""

from pathlib import Path

import duckdb
import geopandas as gpd
import pandas as pd
import pytest
from shapely.geometry import LineString, Point, Polygon

from osm_data_pipeline.config import Area, Layer
from osm_data_pipeline.pipeline import run

pytestmark = pytest.mark.integration


class MockExtractor:
    """Extractor Mocker for testing."""

    def __init__(self):
        self.count = 0

    def extract(self, area: Area) -> gpd.GeoDataFrame:
        df = gpd.GeoDataFrame(
            {
                "tags": [
                    {"building": "yes", "name": "Casino"},
                    {"highway": "primary"},
                    {"amenity": "cafe"},
                    {},
                ],
            },
            geometry=[
                Polygon(((0, 0), (0, 1), (1, 1), (1, 0), (0, 0))),
                LineString([[0, 0], [1, 0], [1, 1]]),
                Point(1, 1),
                None,
            ],
            index=pd.Index(["way/12345", "way/67890", "node/111", "node/4"], name="feature_id"),
            crs="EPSG:4326",
        )
        self.count = self.count + 1
        return df


def test_pipeline_end_to_end(tmp_path: Path) -> None:
    """Test the pipeline to return expected output."""
    moc_extractor = MockExtractor()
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
        extractor=moc_extractor,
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

    assert moc_extractor.count == 1
