"""Unit tests for osm_data_pipeline.transform.tags."""

from __future__ import annotations

from typing import Any

import geopandas as gpd
import pytest
from geopandas.testing import assert_geodataframe_equal
from shapely.geometry import Point

from osm_data_pipeline.config import Layer
from osm_data_pipeline.transform.tags import select_layer


def make_df(rows: dict[str, tuple[dict[str, str], str]]) -> gpd.GeoDataFrame:
    """Build a classified GeoDataFrame from ``{feature_id: (tags, geometry_type)}``.

    ``geometry_type`` is set by hand so these tests don't depend on ``features.classify``;
    the geometry itself is irrelevant to ``select_layer``.
    """
    return gpd.GeoDataFrame(
        {
            "tags": [tags for tags, _ in rows.values()],
            "geometry_type": [geometry_type for _, geometry_type in rows.values()],
        },
        geometry=[Point(0, 0)] * len(rows),
        index=list(rows),
        crs="EPSG:4326",
    )


def make_layer(geometry_types: list[Any], tags: dict[str, Any]) -> Layer:
    return Layer(name="test", geometry_types=geometry_types, tags=tags)


def test_true_condition_keeps_rows_with_the_key() -> None:
    df = make_df(
        {
            "house": ({"building": "house"}, "polygon"),
            "cafe": ({"amenity": "cafe"}, "polygon"),
        }
    )
    selected = select_layer(df, make_layer(["polygon"], {"building": True}))
    assert selected.index.tolist() == ["house"]


def test_list_condition_keeps_rows_with_matching_value() -> None:
    df = make_df(
        {
            "primary": ({"highway": "primary"}, "line"),
            "footway": ({"highway": "footway"}, "line"),
            "no_highway": ({"railway": "rail"}, "line"),
        }
    )
    selected = select_layer(df, make_layer(["line"], {"highway": ["primary", "secondary"]}))
    assert selected.index.tolist() == ["primary"]


def test_drops_rows_with_other_geometry_type() -> None:
    df = make_df(
        {
            "polygon": ({"building": "yes"}, "polygon"),
            "point": ({"building": "yes"}, "point"),
        }
    )
    selected = select_layer(df, make_layer(["polygon"], {"building": True}))
    assert selected.index.tolist() == ["polygon"]


def test_multiple_geometry_types_are_accepted() -> None:
    df = make_df(
        {
            "polygon": ({"amenity": "cafe"}, "polygon"),
            "point": ({"amenity": "cafe"}, "point"),
            "line": ({"amenity": "cafe"}, "line"),
        }
    )
    selected = select_layer(df, make_layer(["point", "polygon"], {"amenity": True}))
    assert selected.index.tolist() == ["polygon", "point"]


def test_multiple_tag_conditions_are_ored() -> None:
    df = make_df(
        {
            "building": ({"building": "yes"}, "polygon"),
            "landuse": ({"landuse": "park"}, "polygon"),
            "neither": ({"amenity": "cafe"}, "polygon"),
        }
    )
    selected = select_layer(df, make_layer(["polygon"], {"building": True, "landuse": True}))
    assert selected.index.tolist() == ["building", "landuse"]


def test_expands_tag_keys_into_columns() -> None:
    df = make_df(
        {
            "with_street": ({"building": "yes", "addr:street": "Rue X"}, "polygon"),
            "without_street": ({"building": "house"}, "polygon"),
        }
    )
    selected = select_layer(df, make_layer(["polygon"], {"building": True, "addr:street": True}))
    assert selected["building"].tolist() == ["yes", "house"]
    # ":" is replaced so the column is easy to query from DuckDB.
    assert "addr_street" in selected.columns
    assert "addr:street" not in selected.columns
    assert selected.loc["with_street", "addr_street"] == "Rue X"
    assert selected.loc["without_street", "addr_street"] is None


def test_returns_empty_when_nothing_matches() -> None:
    df = make_df({"cafe": ({"amenity": "cafe"}, "point")})
    selected = select_layer(df, make_layer(["polygon"], {"building": True}))
    assert isinstance(selected, gpd.GeoDataFrame)
    assert selected.empty
    assert "building" in selected.columns


def test_raises_value_error_for_false_condition() -> None:
    df = make_df({"house": ({"building": "yes"}, "polygon")})
    with pytest.raises(ValueError, match="building"):
        select_layer(df, make_layer(["polygon"], {"building": False}))


def test_does_not_mutate_input() -> None:
    df = make_df({"house": ({"building": "yes"}, "polygon")})
    expected = df.copy()
    select_layer(df, make_layer(["polygon"], {"building": True}))
    assert_geodataframe_equal(df, expected)
