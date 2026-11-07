"""Configuration and path management for the pipeline."""

from __future__ import annotations

from pathlib import Path
from typing import Annotated, Literal, TypeVar

import yaml
from pydantic import BaseModel, ConfigDict, Field, model_validator
from pydantic_settings import BaseSettings, SettingsConfigDict
from typing_extensions import Self

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ModelT = TypeVar("ModelT", bound=BaseModel)


class Layer(BaseModel):
    """Layer Class to store OSM layers (e.g. buildings layer)."""

    model_config = ConfigDict(
        extra="forbid",
        title="Layer Class to store OSM layers",
    )
    name: str
    geometry_types: Annotated[list[Literal["point", "line", "polygon"]], Field(min_length=1)]
    tags: dict[str, bool | list[str]]


class Area(BaseModel):
    """Area class to store OSM areas."""

    model_config = ConfigDict(
        extra="forbid",
        title="Area Class",
    )
    name: str
    pbf_url: str | None = None
    bbox: tuple[float, float, float, float] | None = None

    @model_validator(mode="after")
    def validate_variable(self) -> Self:
        """Validate variables upon instantiation."""
        if (self.pbf_url is not None) and (self.bbox is not None):
            raise ValueError("Either pbf_url or bbox must be set, not both.")
        if (self.pbf_url is None) and (self.bbox is None):
            raise ValueError("Either pbf_url or bbox must be set.")

        if (self.bbox is not None) and (not self.bbox[0] < self.bbox[2]):
            raise ValueError("min_lon < max_lon must be met.")
        if (self.bbox is not None) and (not self.bbox[1] < self.bbox[3]):
            raise ValueError("min_lat < max_lat must be met.")
        return self


class Settings(BaseSettings):
    """Defines default variables from the environment file."""

    conf_dir: Path = PROJECT_ROOT / "conf"
    data_dir: Path = PROJECT_ROOT / "data"
    duckdb_path: Path = PROJECT_ROOT / "data" / "warehouse" / "osm.duckdb"
    overpass_url: str = "https://overpass-api.de/api/interpreter"

    model_config = SettingsConfigDict(
        env_prefix="OSM_PIPELINE_", env_nested_delimiter="__", env_file=".env"
    )


def load_layers(path: Path) -> dict[str, Layer]:
    """Load layers from YAML file."""
    return _load_section(path, key="layers", model=Layer)


def load_areas(path: Path) -> dict[str, Area]:
    """Load areas from YAML file."""
    return _load_section(path, key="areas", model=Area)


def _load_section(
    path: Path, key: Literal["areas", "layers"], model: type[ModelT]
) -> dict[str, ModelT]:
    raw = yaml.safe_load(path.read_text())
    if raw is None:
        raise ValueError("YAML file is empty.")
    if key not in raw:
        raise ValueError(f"Top level key is not {key}.")
    section = raw[key]
    if not isinstance(section, dict):
        raise ValueError(f"{key} section in {path} is empty or malformed.")

    return {name: model(name=name, **body) for name, body in raw[key].items()}
