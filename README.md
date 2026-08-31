# osm_data_pipeline

OpenStreetMap data pipeline.

Target architecture:

    OSM -> Python -> GeoParquet -> DuckDB -> dbt -> Airflow

**Phase 1 (current):** `OSM -> GeoParquet -> DuckDB`

## Layout

- `src/osm_data_pipeline/extract/` — OSM -> Python (`.osm.pbf` via quackosm, Overpass API)
- `src/osm_data_pipeline/transform/` — Python -> GeoParquet
- `src/osm_data_pipeline/load/` — GeoParquet -> DuckDB
- `conf/` — declarative area / layer definitions
- `data/` — working data (git-ignored)
- `tests/` — pytest suite

## Development

```bash
uv sync
uv run pytest
uv run ruff check .
uv run mypy
```
