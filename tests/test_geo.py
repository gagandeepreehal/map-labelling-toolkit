import math

from map_labelling_toolkit.geo import (
    angular_distance,
    bounding_box,
    compute_heading_radians,
    count_direction_ways,
    haversine_km,
    haversine_meters,
    latlon_to_pixels,
)


def test_haversine_distance_units():
    km = haversine_km(0, 0, 0, 1)

    assert 111 <= km <= 112
    assert 111_000 <= haversine_meters(0, 0, 0, 1) <= 112_000


def test_angular_distance_wraps_at_360():
    assert angular_distance(350, 10) == 20
    assert angular_distance(90, 270) == 180


def test_count_direction_ways_groups_nearby_bearings():
    assert count_direction_ways([0, 5, 90, 180, 185], angle_threshold=10) == 3
    assert count_direction_ways([]) == 0


def test_compute_heading_radians_for_eastward_motion():
    heading = compute_heading_radians(0, 0, 0, 1)

    assert math.isclose(heading, math.pi / 2, rel_tol=0.01)


def test_bounding_box_contains_center():
    south, west, north, east = bounding_box(12.9716, 77.5946)

    assert south < 12.9716 < north
    assert west < 77.5946 < east


def test_latlon_to_pixels_places_center_in_middle():
    assert latlon_to_pixels(12.9716, 77.5946, 12.9716, 77.5946, size=1200) == (600, 600)
