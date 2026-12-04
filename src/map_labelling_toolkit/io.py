import csv
import json
import math
import os


PROCESSED_DATA_HEADER = ["ECAL ID", "Timestamp", "Label", "Direction"]


def read_ndjson(path):
    points = []
    with open(path, encoding="utf-8") as handle:
        for number, line in enumerate(handle, start=1):
            if not line.strip():
                continue
            try:
                points.append(json.loads(line))
            except json.JSONDecodeError as error:
                raise ValueError(f"{path}:{number}: invalid JSON") from error
    return points


def append_processed_row(file_path, session_name, timestamp, label, direction):
    os.makedirs(os.path.dirname(file_path) or ".", exist_ok=True)
    write_header = not os.path.exists(file_path)

    with open(file_path, "a", newline="") as f:
        writer = csv.writer(f)
        if write_header:
            writer.writerow(PROCESSED_DATA_HEADER)
        writer.writerow([session_name, timestamp, label, direction])


def read_gnss_trace(path):
    points = read_ndjson(path)
    if len(points) < 2:
        raise ValueError(f"{path} needs at least two GNSS points")

    for row, point in enumerate(points, start=1):
        if not isinstance(point, dict):
            raise ValueError(f"{path} GNSS point {row} must be a JSON object")
        for field in ("timestamp", "latitude", "longitude"):
            value = point.get(field)
            if not isinstance(value, (int, float)) or isinstance(value, bool) or not math.isfinite(value):
                raise ValueError(f"{path} GNSS point {row} needs a finite numeric {field}")
        if not -90 <= point["latitude"] <= 90 or not -180 <= point["longitude"] <= 180:
            raise ValueError(f"{path} GNSS point {row} is outside latitude/longitude bounds")
    return points
