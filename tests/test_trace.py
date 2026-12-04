import pytest

from map_labelling_toolkit.trace import chunk_gps_data, downsample_coords, estimate_timestamp


def test_chunk_gps_data_uses_overlap():
    data = [{"idx": idx} for idx in range(10)]

    chunks = chunk_gps_data(data, chunk_size=4, overlap=1)

    assert [[item["idx"] for item in chunk] for chunk in chunks] == [
        [0, 1, 2, 3],
        [3, 4, 5, 6],
        [6, 7, 8, 9],
    ]


def test_chunk_gps_data_rejects_invalid_overlap():
    with pytest.raises(ValueError):
        chunk_gps_data([1, 2, 3], chunk_size=3, overlap=3)


def test_downsample_coords_keeps_last_coordinate():
    coords = [(idx, idx) for idx in range(5)]

    assert downsample_coords(coords, num_points=2) == [(0, 0), (4, 4)]


def test_estimate_timestamp_returns_nearest_point():
    gps_data = [
        {"timestamp": 100, "latitude": 0.0, "longitude": 0.0},
        {"timestamp": 200, "latitude": 0.0, "longitude": 0.01},
    ]

    assert estimate_timestamp((0.0, 0.009), gps_data) == 200
