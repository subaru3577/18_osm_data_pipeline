"""Shared pytest fixtures."""

from __future__ import annotations

from pathlib import Path

import pytest

TEST_DATA_DIR = Path(__file__).parent / "data"


@pytest.fixture
def test_data_dir() -> Path:
    """Directory holding small OSM sample files committed for tests."""
    return TEST_DATA_DIR
