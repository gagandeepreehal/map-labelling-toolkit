# Development

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e ".[dev]"
```

## Test

```bash
pytest
```

Tests should avoid live OSRM, Overpass, or eCAL calls. Use fixtures and mocks for network or playback behavior.

## Design Notes

- Python package code lives in `src/map_labelling_toolkit/`.
- Top-level scripts remain for compatibility with existing workflows.
- Generated files belong in `outputs/`, `logs/`, or `osm_cache/`.
- Public examples should use fake paths, not internal recording locations.

## Release Checklist

- README quick start works on a clean clone.
- `pytest` passes.
- The synthetic trace in `examples/` runs from an installed wheel.
- Generated artifacts are ignored by git.
- Version in `pyproject.toml` and `src/map_labelling_toolkit/__init__.py` matches.
- Changelog has a release entry.
