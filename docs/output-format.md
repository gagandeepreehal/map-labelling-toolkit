# Output format

Both NDJSON stages write to the directory supplied as `--output-dir`.

## Navigation labels

`osrm_turns_map.html` shows the route, start and end markers, and detected turns and intersections. `processed_data.csv` contains one row per label, with timestamps in seconds relative to the start of the input trace.

```csv
ECAL ID,Timestamp,Label,Direction
session1,3.42,NAV_LEFT,DIR_3WAY
```

The `ECAL ID` heading preserves the previous CSV layout. For a GNSS file the value is its filename stem, or the supplied session identifier.

## Bird’s-eye-view tiles

The `bev` command writes road tiles such as `sd_map/bev_0000.png` and caches road geometry under `osm_cache/` in the same output directory. OSRM supplies the snapped path and Overpass supplies the road geometry. [OpenStreetMap copyright and license](https://www.openstreetmap.org/copyright)

## eCAL trace

The optional `capture` command writes the Pose stream to the NDJSON path supplied by the caller.
