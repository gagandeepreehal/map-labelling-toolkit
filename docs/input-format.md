# Input format

## GNSS NDJSON

Provide one JSON object per line. The trace needs at least two points ordered in capture order.

```json
{"timestamp":0,"latitude":52.51703,"longitude":13.38882,"yaw":0.0}
{"timestamp":1000000,"latitude":52.51715,"longitude":13.38880,"yaw":0.0}
```

- `timestamp` is in microseconds.
- `latitude` and `longitude` are in decimal degrees.
- `yaw` is optional and is in radians when present.

Use `--session-name` with the `label` command to set the identifier in the output CSV. The default identifier is the trace filename without its extension.

## eCAL batch input

`python batch_run.py --list <file>` accepts one eCAL recording path per line. Blank lines and lines beginning with `#` are ignored. The script captures the `rec_gnss` topic into `outputs/<session>/data_log.ndjson`.
