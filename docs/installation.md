# Installation

## Python package

Use Python 3.10 or later. Install from a checkout with `python -m pip install .`, or install a built wheel. The `map-labelling-toolkit` executable provides the `label`, `bev` and `capture` commands.

## eCAL playback

To record GNSS from eCAL, install eCAL 5.13 and its Python bindings for your operating system and Python version. Check both interfaces:

```bash
ecal_play --help
python -c 'from ecal.core.subscriber import ProtoSubscriber'
```

The wheel includes the Pose schema. Use `map-labelling-toolkit capture --help` to select its output path and topic. The NDJSON stages run with the wheel's standard dependencies.

To process eCAL recordings from a source checkout, copy `ecal_files.example.txt` to `ecal_files.txt`, list one local recording per line and run:

```bash
python batch_run.py --list ecal_files.txt
```

The batch script starts capture, plays each recording and runs both map stages with output under `outputs/<session>/`. Keep a timestamped copy of any existing trace you want to retain and select a fresh output session for a new recording.

## Routing and road geometry

The default endpoints are `https://router.project-osrm.org` and `https://overpass.private.coffee/api/interpreter`. Use a local or self-hosted service for private traces or sustained throughput.

```bash
export NAVLABEL_OSRM_URL=http://localhost:5000
export NAVLABEL_OVERPASS_URL=http://localhost:12345/api/interpreter
```

The endpoint flags on the CLI override these variables.
