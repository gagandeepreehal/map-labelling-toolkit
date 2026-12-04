from .geo import haversine_km


def chunk_gps_data(data, chunk_size=100, overlap=5):
    if chunk_size < 2:
        raise ValueError("chunk_size must be at least 2")
    if overlap < 0 or overlap >= chunk_size:
        raise ValueError("overlap must be non-negative and smaller than chunk_size")

    step = chunk_size - overlap
    return [data[i : i + chunk_size] for i in range(0, len(data), step) if len(data[i : i + chunk_size]) >= 2]


def downsample_coords(coords, num_points=2):
    if num_points < 2:
        raise ValueError("num_points must be at least 2")
    if len(coords) <= num_points:
        return coords

    step = max(1, len(coords) // (num_points - 1))
    result = [coords[i] for i in range(0, len(coords), step)]
    if coords[-1] not in result:
        result.append(coords[-1])
    return result


def estimate_timestamp(location, gps_data):
    lat, lon = location
    closest = min(gps_data, key=lambda pt: haversine_km(lat, lon, pt["latitude"], pt["longitude"]))
    return closest["timestamp"]
