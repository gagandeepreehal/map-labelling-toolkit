# Map Labelling Toolkit

Generate navigation labels and bird’s-eye-view road tiles from timestamped GNSS points. The toolkit uses OSRM to match the trace to roads and Overpass to retrieve OpenStreetMap road geometry.

## Install

Requires Python 3.10 or later. From a checkout,

```bash
python -m venv .venv
source .venv/bin/activate
python -m pip install .
```

You can also install a built wheel with `python -m pip install /path/to/wheel.whl`.

## Label a trace and render road tiles

```bash
map-labelling-toolkit label examples/synthetic.ndjson -o outputs/synthetic
map-labelling-toolkit bev examples/synthetic.ndjson -o outputs/synthetic
```

The example timestamps are synthetic and the points follow a short OpenStreetMap road segment © OpenStreetMap contributors. Replace the input with your own [GNSS NDJSON trace](docs/input-format.md). You may run the commands from any working directory by passing the path to your input file.

- `label` produces `processed_data.csv` and `osrm_turns_map.html`. Example labels include `NAV_LEFT` and `DIR_3WAY`. A segment without turns can produce a CSV with only its header.
- `bev` produces `sd_map/bev_*.png` and uses an `osm_cache/` folder under the output directory to reuse road geometry.

The default endpoints receive coordinates from your trace. For sensitive traces or recurring batch processing, use endpoints you control via `--osrm-url` and `--overpass-url`, or set `NAVLABEL_OSRM_URL` and `NAVLABEL_OVERPASS_URL`. OpenStreetMap data attribution applies when sharing map outputs. [OpenStreetMap copyright and license](https://www.openstreetmap.org/copyright)

## Optional eCAL capture

Install the eCAL 5 runtime and matching Python bindings for your platform, then capture an eCAL Pose topic.

```bash
map-labelling-toolkit capture outputs/recording/data_log.ndjson --topic rec_gnss
```

Start capture before playback. Press Ctrl+C to stop. The command appends to the specified file, so give each recording its own output path. The capture adapter imports the Pose protobuf binding from the included `schemas/` package. See [installation](docs/installation.md) for the source checkout's batch playback workflow.

## Development and licensing

Install with `python -m pip install -e ".[dev]"` and run `pytest`. Tests use local fixtures and mock routing services.

Toolkit code is covered by the [MIT license](LICENSE). The vendored protobuf files carry their [upstream license](schemas/LICENSE).
