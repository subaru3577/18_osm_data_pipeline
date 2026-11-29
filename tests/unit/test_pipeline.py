from pathlib import Path

import pytest

from osm_data_pipeline.config import Area, Settings
from osm_data_pipeline.extract.overpass import OverpassExtractor
from osm_data_pipeline.extract.pbf import PBFExtractor
from osm_data_pipeline.pipeline import get_extractor

AREA_PBF = Area(name="test", pbf_url="http://...")
AREA_BBOX = Area(name="test", bbox=(0, 0, 1, 1))


@pytest.mark.parametrize(
    ["area", "expected"],
    [
        pytest.param(AREA_PBF, PBFExtractor, id="pbf"),
        pytest.param(AREA_BBOX, OverpassExtractor, id="bbox"),
    ],
)
def test_get_extractor(
    tmp_path: Path, area: Area, expected: type[PBFExtractor | OverpassExtractor]
) -> None:
    """Test generating extractor object."""
    settings = Settings(data_dir=tmp_path)
    extractor = get_extractor(area, settings)
    assert isinstance(extractor, expected)
    assert extractor.working_dir == settings.data_dir / "raw"
