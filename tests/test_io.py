import csv
import json

from map_labelling_toolkit.io import append_processed_row, read_ndjson


def test_append_processed_row_writes_header_once(tmp_path):
    csv_path = tmp_path / "processed_data.csv"

    append_processed_row(csv_path, "session-a", 1.2, "NAV_LEFT", "DIR_3WAY")
    append_processed_row(csv_path, "session-a", 2.4, "NAV_RIGHT", "DIR_4WAY")

    with csv_path.open() as f:
        rows = list(csv.reader(f))

    assert rows == [
        ["ECAL ID", "Timestamp", "Label", "Direction"],
        ["session-a", "1.2", "NAV_LEFT", "DIR_3WAY"],
        ["session-a", "2.4", "NAV_RIGHT", "DIR_4WAY"],
    ]


def test_read_ndjson_skips_blank_lines(tmp_path):
    ndjson_path = tmp_path / "data_log.ndjson"
    ndjson_path.write_text(json.dumps({"timestamp": 1}) + "\n\n")

    assert read_ndjson(ndjson_path) == [{"timestamp": 1}]
