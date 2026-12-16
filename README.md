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

## Usage

To run the pipeline for all the areas:  
```bash
uv run osm_data_pipeline
```
You may select specific area from the `conf/areas.yml` to run the pipeline:
```bash
uv run osm_data_pipeline --area monaco
```

## Configuration

The pipeline is driven by two YAML files in `conf/`. Both ship with a working
example (Monaco, buildings and highways), so you can run the pipeline as is.
Edit them to add your own areas and layers.

### `conf/areas.yml` — where to get data

Each key under `areas` is an area name. It is the value you pass to `--area`
and the prefix of the output table names.

Each area needs **exactly one** of:

- `pbf_url` — URL of an `.osm.pbf` extract (e.g. from [Geofabrik](https://download.geofabrik.de/)).
  The whole file is downloaded and read with quackosm.
- `bbox` — `[min_lon, min_lat, max_lon, max_lat]` in WGS84 (EPSG:4326).
  Data inside the box is fetched from the Overpass API.

Setting both, or neither, is an error. A `bbox` must also satisfy
`min_lon < max_lon` and `min_lat < max_lat`.

```yaml
areas:
  monaco:
    pbf_url: https://download.geofabrik.de/europe/monaco-latest.osm.pbf
  monaco_center:
    bbox: [7.415, 43.727, 7.435, 43.745]
```

### `conf/layers.yml` — what to extract

Each key under `layers` is a layer name. It becomes the suffix of the output
table names.

- `geometry_types` — one or more of `point`, `line`, `polygon`.
- `tags` — OSM tag conditions. A feature is kept if it matches **any** of them
  (and has one of the geometry types above):
  - `key: true` — the tag key exists, with any value.
  - `key: [value1, value2]` — the tag has one of the listed values.

Each tag key in `tags` also becomes a column in the output (`:` is replaced by `_`).

```yaml
layers:
  buildings:
    geometry_types: [polygon]
    tags:
      building: true
  food:
    geometry_types: [point, polygon]
    tags:
      amenity: [cafe, restaurant]
```

### Outputs

For each area and layer, the pipeline writes:

| Output | Location |
| --- | --- |
| GeoParquet | `data/processed/<area>/<layer>.parquet` |
| DuckDB table | `<area>_<layer>` (e.g. `monaco_buildings`) in `data/warehouse/osm.duckdb` |

Downloaded `.osm.pbf` files and quackosm's intermediate files go to `data/raw/`.
Running the pipeline again replaces existing tables.

### Paths and endpoints

To change the data directory, the DuckDB path or the Overpass endpoint, copy
`.env.example` to `.env` and edit the values. Environment variables with the
same names (`OSM_PIPELINE_DATA_DIR`, `OSM_PIPELINE_DUCKDB_PATH`,
`OSM_PIPELINE_OVERPASS_URL`) work too.

## Notes
This project uses OpenStreetMap data.  
© OpenStreetMap contributors.  
Please respect usage policies:  
- https://www.openstreetmap.org/copyright
  
This project is not affiliated with OpenStreetMap Foundation.  

## License
MIT
