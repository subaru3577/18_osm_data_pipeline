"""Unit tests for osm_data_pipeline.config."""

from pathlib import Path
from textwrap import dedent

import pytest
from pydantic import ValidationError

from osm_data_pipeline.config import Area, Layer, load_areas, load_layers


# Test for Layer model
class TestLayerModel:
    """Test Layer Model."""

    @pytest.mark.parametrize(
        ["name", "geometry_types", "tags"],
        [
            pytest.param(
                "test", ["polygon", "line"], {"building": True, "highway": True}, id="basic_model"
            ),
            pytest.param(
                "test",
                ["polygon", "line"],
                {"highway": ["primary", "secondary"]},
                id="list_like_tag",
            ),
        ],
    )
    def test_model_init(
        self,
        name: str,
        geometry_types: list[str],
        tags: dict[str, bool | list[str]],
    ) -> None:
        """Test Layer model instantiation."""
        layer_model = Layer(name=name, geometry_types=geometry_types, tags=tags)
        assert isinstance(layer_model, Layer)
        assert layer_model.name == name
        assert layer_model.geometry_types == geometry_types
        assert layer_model.tags == tags

    @pytest.mark.parametrize(
        ["name", "geometry_types", "tags"],
        [
            pytest.param(
                "test", ["blob"], {"building": True, "highway": True}, id="invalid_geometry_types"
            ),
            pytest.param(
                "test", [], {"highway": ["primary", "secondary"]}, id="empty_geometry_types"
            ),
        ],
    )
    def test_invalid_geometry(
        self,
        name: str,
        geometry_types: list[str],
        tags: dict[str, bool | list[str]],
    ) -> None:
        with pytest.raises(ValidationError):
            Layer(name=name, geometry_types=geometry_types, tags=tags)

    def test_rejects_extra_field(self) -> None:
        with pytest.raises(ValidationError):
            Layer(
                name="test",
                geometry_types=["polygon", "line"],
                tags={"building": True, "highway": True},
                foo=1,
            )


class TestAreaModel:
    """Test Area Model."""

    @pytest.mark.parametrize(
        ["name", "pbf_url", "bbox"],
        [
            pytest.param("test", "http://...", None, id="basic model with pbf_url"),
            pytest.param("test", None, (0, 0, 1, 1), id="basic model with pbf_url"),
        ],
    )
    def test_model_init(
        self,
        name: str,
        pbf_url: str | None,
        bbox: tuple[float, float, float, float] | None,
    ) -> None:
        """Test Area model instantiation."""
        area_model = Area(name=name, pbf_url=pbf_url, bbox=bbox)
        assert isinstance(area_model, Area)
        assert area_model.name == name
        assert area_model.pbf_url == pbf_url
        assert area_model.bbox == bbox

    @pytest.mark.parametrize(
        ["name", "pbf_url", "bbox"],
        [
            pytest.param("test", "http://...", (0, 0, 1, 1), id="both pbf_url and bbox"),
            pytest.param("test", None, None, id="none of pbf_url and bbox"),
            pytest.param("test", None, (1, 0, 0, 1), id="min_lon < max_lon"),
            pytest.param("test", None, (0, 1, 0, 0), id="min_lat < max_lat"),
            pytest.param("test", None, (0, 0, 1), id="item missing"),
        ],
    )
    def test_rejects_invalid_variables(
        self,
        name: str,
        pbf_url: str | None,
        bbox: tuple[float, float, float, float] | None,
    ) -> None:
        with pytest.raises(ValidationError):
            Area(name="test", pbf_url="http://...", bbox=(0, 0, 1, 1))


def test_load_layers(tmp_path: Path) -> None:
    p = tmp_path / "layers.yml"
    p.write_text(
        dedent("""
        layers:
            buildings:
                geometry_types: [polygon]
                tags:
                    building: true
""")
    )
    result = load_layers(p)
    assert isinstance(result["buildings"], Layer)


def test_load_areas(tmp_path: Path) -> None:
    p = tmp_path / "areas.yml"
    p.write_text(
        dedent("""
        areas:
            monaco:
                pbf_url: https://download.geofabrik.de/europe/monaco-latest.osm.pbf
""")
    )
    result = load_areas(p)
    assert isinstance(result["monaco"], Area)
