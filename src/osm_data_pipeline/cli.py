"""Command-line interface for the OSM data pipeline."""

from __future__ import annotations

import typer

app = typer.Typer(help="OSM -> GeoParquet -> DuckDB pipeline.")


@app.command()
def extract() -> None:
    """Download / read OSM data (.osm.pbf)."""
    raise NotImplementedError


@app.command()
def transform() -> None:
    """Convert OSM data to GeoParquet."""
    raise NotImplementedError


@app.command()
def load() -> None:
    """Load GeoParquet into DuckDB."""
    raise NotImplementedError


@app.command()
def run() -> None:
    """Run the full pipeline: extract -> transform -> load."""
    raise NotImplementedError


if __name__ == "__main__":
    app()
