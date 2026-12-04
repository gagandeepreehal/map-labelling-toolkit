import math


EARTH_RADIUS_KM = 6371.0


def haversine_km(lat1, lon1, lat2, lon2):
    """Return great-circle distance between two lat/lon points in kilometers."""
    phi1, phi2 = math.radians(lat1), math.radians(lat2)
    dphi = math.radians(lat2 - lat1)
    dlambda = math.radians(lon2 - lon1)
    a = math.sin(dphi / 2) ** 2 + math.cos(phi1) * math.cos(phi2) * math.sin(dlambda / 2) ** 2
    c = 2 * math.atan2(math.sqrt(a), math.sqrt(1 - a))
    return EARTH_RADIUS_KM * c


def haversine_meters(lat1, lon1, lat2, lon2):
    """Return great-circle distance between two lat/lon points in meters."""
    return haversine_km(lat1, lon1, lat2, lon2) * 1000.0


def angular_distance(a1, a2):
    diff = abs(a1 - a2) % 360
    return min(diff, 360 - diff)


def count_direction_ways(bearings, angle_threshold=40):
    if not bearings:
        return 0

    groups = []
    for bearing in sorted(set(bearings)):
        placed = False
        for group in groups:
            if any(angular_distance(bearing, other) <= angle_threshold for other in group):
                group.append(bearing)
                placed = True
                break
        if not placed:
            groups.append([bearing])

    return len(groups)


def compute_heading_radians(lat1, lon1, lat2, lon2):
    d_lon = math.radians(lon2 - lon1)
    y = math.sin(d_lon) * math.cos(math.radians(lat2))
    x = (
        math.cos(math.radians(lat1)) * math.sin(math.radians(lat2))
        - math.sin(math.radians(lat1)) * math.cos(math.radians(lat2)) * math.cos(d_lon)
    )
    return math.atan2(y, x)


def bounding_box(lat, lon, zoom=20, size_px=1200):
    lat_rad = math.radians(lat)
    meters_per_pixel = 156543.03392 * math.cos(lat_rad) / (2 ** zoom)
    meters = meters_per_pixel * size_px / 2
    delta_lat = meters / 111320
    delta_lon = meters / (40075000 * math.cos(lat_rad) / 360)
    return lat - delta_lat, lon - delta_lon, lat + delta_lat, lon + delta_lon


def latlon_to_pixels(lat, lon, center_lat, center_lon, zoom=20, size=1200):
    def latlon_to_world(world_lat, world_lon):
        siny = math.sin(math.radians(world_lat))
        siny = min(max(siny, -0.9999), 0.9999)
        x = 256 * (0.5 + world_lon / 360)
        y = 256 * (0.5 - math.log((1 + siny) / (1 - siny)) / (4 * math.pi))
        return x, y

    center_x, center_y = latlon_to_world(center_lat, center_lon)
    px, py = latlon_to_world(lat, lon)
    scale = 2 ** zoom
    dx = (px - center_x) * scale + size // 2
    dy = (py - center_y) * scale + size // 2
    return int(dx), int(dy)
