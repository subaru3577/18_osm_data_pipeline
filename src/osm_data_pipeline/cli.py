"""Command-line interface for the OSM data pipeline."""

from typing import Annotated

import typer

from osm_data_pipeline import pipeline
from osm_data_pipeline.config import Settings, load_areas, load_layers
from osm_data_pipeline.logging import set_logger

app = typer.Typer(help="OSM -> GeoParquet -> DuckDB pipeline.")


@app.command()
def run(
    area_name: Annotated[
        str | None,
        typer.Option(
            "--area", help="area name to extract data. If none, all data will be extracted."
        ),
    ] = None,
) -> None:
    """Run the full pipeline: extract -> transform -> load."""
    set_logger()
    settings = Settings()
    areas = load_areas(settings.conf_dir / "areas.yml")
    layers = load_layers(settings.conf_dir / "layers.yml")
    areas_cleaned = {}
    if area_name is not None:
        for name in areas:
            if name == area_name:
                areas_cleaned[name] = areas[name]
        if not areas_cleaned:
            typer.echo(f"{area_name} is not in the data file.")
            raise typer.Exit(code=1)

    else:
        areas_cleaned = areas

    processed_data = []
    for area in areas_cleaned.values():
        extractor = pipeline.get_extractor(area, settings)
        processed_tables = pipeline.run(
            area=area,
            layers=layers,
            extractor=extractor,
            out_dir=settings.data_dir / "processed",
            db_path=settings.duckdb_path,
        )
        processed_data.extend(processed_tables)

    typer.echo(f"Data processed: {processed_data}")


if __name__ == "__main__":
    app()
