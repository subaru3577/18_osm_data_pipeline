"""Test Command-line Interface."""

from pathlib import Path

import pytest
from typer.testing import CliRunner

from osm_data_pipeline import pipeline
from osm_data_pipeline.cli import app
from osm_data_pipeline.config import Area, Settings
from osm_data_pipeline.extract.base import Extractor

pytestmark = pytest.mark.integration


@pytest.mark.parametrize(
    ["command", "expected_exit_code", "expected_outputs"],
    [
        pytest.param([], 0, ["monaco_buildings", "monaco_highways"], id="all_areas"),
        pytest.param(
            ["--area", "monaco"], 0, ["monaco_buildings", "monaco_highways"], id="monaco only"
        ),
        pytest.param(["--area", "tokyo"], 1, ["not in the data file"], id="unavailable area"),
    ],
)
def test_cli(
    monkeypatch: pytest.MonkeyPatch,
    tmp_path: Path,
    mock_extractor: Extractor,
    command: list[str],
    expected_exit_code: int,
    expected_outputs: list[str],
) -> None:
    """Test CLI with different commands."""

    def mockreturn(area: Area, settings: Settings) -> Extractor:
        return mock_extractor

    monkeypatch.setattr(pipeline, "get_extractor", mockreturn)
    monkeypatch.setenv("OSM_PIPELINE_DATA_DIR", str(tmp_path / "data"))
    monkeypatch.setenv(
        "OSM_PIPELINE_DUCKDB_PATH", str(tmp_path / "data" / "warehouse" / "osm.duckdb")
    )
    runner = CliRunner()
    result = runner.invoke(app, command)
    assert result.exit_code == expected_exit_code
    for expected in expected_outputs:
        assert expected in result.output
