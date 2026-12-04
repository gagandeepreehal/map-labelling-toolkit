import csv
import json

from map_labelling_toolkit import cli


class Response:
    status_code = 200
    ok = True

    def __init__(self, data):
        self.data = data

    def json(self):
        return self.data

    def raise_for_status(self):
        pass


def test_short_trace_produces_navigation_and_tiles(tmp_path, monkeypatch):
    coordinates = [[-73.9867, 40.7551], [-73.9866, 40.7552], [-73.9865, 40.7553]]
    geometry = {"coordinates": coordinates}
    step = {
        "maneuver": {"type": "turn", "modifier": "left", "location": coordinates[1]},
        "intersections": [{"location": coordinates[1], "bearings": [20, 100, 180], "entry": [True] * 3}],
    }

    def get(url, **kwargs):
        assert url.startswith("http://routing.test/")
        if "/match/" in url:
            return Response({"code": "Ok", "matchings": [{"geometry": geometry}]})
        return Response({"routes": [{"geometry": geometry, "legs": [{"steps": [step]}]}]})

    def post(url, **kwargs):
        assert url == "http://geometry.test/interpreter"
        return Response({"elements": []})

    monkeypatch.setattr("requests.get", get)
    monkeypatch.setattr("requests.post", post)
    trace = tmp_path / "trace.ndjson"
    trace.write_text("\n".join(
        json.dumps({"timestamp": i * 1_000_000, "longitude": lon, "latitude": lat, "yaw": 0})
        for i, (lon, lat) in enumerate(coordinates)
    ))
    output = tmp_path / "results"
    args = [str(trace), "--output-dir", str(output), "--osrm-url", "http://routing.test"]
    cli.main(["label", *args])
    assert (output / "osrm_turns_map.html").is_file()
    with (output / "processed_data.csv").open() as handle:
        assert list(csv.reader(handle)) == [
            ["ECAL ID", "Timestamp", "Label", "Direction"],
            ["trace", "1.0", "NAV_LEFT", "DIR_3WAY"],
        ]
    cli.main(["bev", *args, "--overpass-url", "http://geometry.test/interpreter"])
    assert len(list((output / "sd_map").glob("bev_*.png"))) == 3
