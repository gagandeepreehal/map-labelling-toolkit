import requests


DEFAULT_OSRM_BASE_URL = "https://router.project-osrm.org"


def match_trace(chunk, osrm_base_url=DEFAULT_OSRM_BASE_URL, timeout=30):
    coords = ";".join(f"{p['longitude']},{p['latitude']}" for p in chunk)
    url = f"{osrm_base_url.rstrip('/')}/match/v1/driving/{coords}"
    params = {"steps": "true", "geometries": "geojson", "overview": "full"}
    response = requests.get(url, params=params, timeout=timeout)
    return response.json() if response.ok else None


def route_between(start, end, osrm_base_url=DEFAULT_OSRM_BASE_URL, timeout=30):
    url = (
        f"{osrm_base_url.rstrip('/')}/route/v1/driving/"
        f"{start['longitude']},{start['latitude']};{end['longitude']},{end['latitude']}"
    )
    params = {"steps": "true", "geometries": "geojson", "overview": "full"}
    response = requests.get(url, params=params, timeout=timeout)
    return response.json() if response.ok else None
