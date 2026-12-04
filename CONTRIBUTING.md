# Contributing

## Development Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -e ".[dev]"
```

Install the optional eCAL runtime for playback and capture tests. The repository includes the schema package.

## Tests

```bash
pytest
```

Keep tests focused on deterministic behavior. Mock OSRM, Overpass, and eCAL in tests rather than calling live services.

## Pull Requests

- Explain the user-facing behavior change.
- Add or update tests for changed logic.
- Update docs when setup, inputs, outputs, or labels change.
- Avoid committing generated files from `outputs/`, `logs/`, or `osm_cache/`.
