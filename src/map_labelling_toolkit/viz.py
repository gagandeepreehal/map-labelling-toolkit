import csv
import os
from pathlib import Path

import folium
from tqdm import tqdm
from map_labelling_toolkit.geo import count_direction_ways, haversine_km
from map_labelling_toolkit.io import PROCESSED_DATA_HEADER, read_gnss_trace
from map_labelling_toolkit.osrm import match_trace, route_between
from map_labelling_toolkit.trace import chunk_gps_data, downsample_coords, estimate_timestamp

DISTANCE_THRESHOLD_KM = 0.05
SKIP_NEAR_START_END_THRESHOLD_METERS = 5.0
DEBUG = os.environ.get("NAVLABEL_DEBUG", "").lower() in {"1", "true", "yes"}

def debug_print(*args):
    if DEBUG:
        print("[DEBUG]:", *args)

def osrm_route_between(start, end, osrm_url):
    data = route_between(start, end, osrm_url)
    debug_print(f"OSRM route: {start} to {end} - {'ok' if data else 'failed'}")
    return data

def get_logged_label(location, detected_turns, threshold=0.00005):
    lat, lon = location
    for entry in detected_turns:
        if haversine_km(lat, lon, *entry['location']) < threshold:
            return entry['label']
    return None

def detect_missed_turns_segment(gps_segment, mymap, session_name, start_time, rows, detected_turns, osrm_url):
    if len(gps_segment) < 2:
        return

    route_data = osrm_route_between(gps_segment[0], gps_segment[-1], osrm_url)
    if not route_data or not route_data.get("routes"):
        debug_print("No route data found for missed turn segment.")
        return

    for step in route_data["routes"][0]["legs"][0]["steps"]:
        for inter in step.get("intersections", []):
            bearings = inter.get('bearings', [])
            entries = inter.get('entry', [])
            valid_bearings = [b for b, e in zip(bearings, entries) if e]

            if len(bearings) <= 1:
                debug_print("Intersection skipped due to insufficient bearings.")
                continue

            lat, lon = inter['location'][1], inter['location'][0]
            location = (lat, lon)
            debug_print(f"Evaluating missed turn at location {location} with bearings {bearings}")

            if get_logged_label(location, detected_turns):
                debug_print("Already labeled; skipping.")
                continue

            closest_pt, dist = min(
                ((pt, haversine_km(lat, lon, pt['latitude'], pt['longitude'])) for pt in gps_segment),
                key=lambda x: x[1]
            )
            debug_print(f"Closest point distance: {dist} km")

            if dist > DISTANCE_THRESHOLD_KM:
                debug_print(f"Skipped due to distance threshold: {dist} > {DISTANCE_THRESHOLD_KM}")
                continue

            session_start = gps_segment[0]
            session_end = gps_segment[-1]
            dist_to_start = haversine_km(lat, lon, session_start['latitude'], session_start['longitude']) * 1000
            dist_to_end = haversine_km(lat, lon, session_end['latitude'], session_end['longitude']) * 1000

            if dist_to_start < SKIP_NEAR_START_END_THRESHOLD_METERS or dist_to_end < SKIP_NEAR_START_END_THRESHOLD_METERS:
                debug_print(f"Skipped missed turn near start/end: distance to start={dist_to_start:.2f}m, to end={dist_to_end:.2f}m")
                continue

            detected_turns.append({'location': location, 'label': "NAV_STRAIGHT"})
            timestamp = round((closest_pt['timestamp'] - start_time) / 1e+6, 3)
            dir_label = f"DIR_{count_direction_ways(valid_bearings)}WAY"

            debug_print(f"Bearings at missed turn: {bearings}")
            debug_print(f"Entry flags: {entries}")
            debug_print(f"Valid bearings: {valid_bearings}")
            debug_print(f"Distance from GPS point: {dist}")

            debug_print(f"Missed turn logged: NAV_STRAIGHT at {location} with direction {dir_label}")
            rows.append([session_name, timestamp, "NAV_STRAIGHT", dir_label])
            folium.Marker(location, popup=dir_label, icon=folium.Icon(color="orange", icon="star")).add_to(mymap)

def generate_labels(trace_path, output_dir, session_name, osrm_url):
    gps_data = read_gnss_trace(trace_path)
    output_dir = Path(output_dir)
    rows = []

    start, end = gps_data[0], gps_data[-1]
    mymap = folium.Map(location=[start['latitude'], start['longitude']], zoom_start=18)
    folium.Marker([start['latitude'], start['longitude']], popup="Start", icon=folium.Icon(color="green")).add_to(mymap)
    folium.Marker([end['latitude'], end['longitude']], popup="End", icon=folium.Icon(color="red")).add_to(mymap)

    all_coords = []
    chunks = chunk_gps_data(gps_data)

    print("Matching GPS chunks with OSRM...")
    for chunk in tqdm(chunks, desc="OSRM Matching", unit="chunk"):
        match = match_trace(chunk, osrm_url)
        for matching in (match or {}).get('matchings', []):
            all_coords.extend(matching['geometry']['coordinates'])


    if len(all_coords) < 2:
        raise RuntimeError("OSRM did not return a matched trace with at least two points.")

    downsamp = downsample_coords(all_coords)
    detected_turns = []

    for i in range(len(downsamp) - 1):
        lon1, lat1 = downsamp[i]
        lon2, lat2 = downsamp[i + 1]
        start_pt, end_pt = {'latitude': lat1, 'longitude': lon1}, {'latitude': lat2, 'longitude': lon2}

        route = osrm_route_between(start_pt, end_pt, osrm_url)
        if not route or not route.get('routes'):
            continue

        coords = route['routes'][0]['geometry']['coordinates']
        folium.PolyLine([(lat, lon) for lon, lat in coords], color='blue', weight=4).add_to(mymap)

        leg = route['routes'][0]['legs'][0]

        valid_turn_types = ['turn', 'end of road', 'fork']

        for step in leg['steps']:
            maneuver = step['maneuver']
            if DEBUG:
                print(f"[DEBUG]: Step maneuver: {maneuver}")

            if maneuver.get('type') not in valid_turn_types:
                continue

            nav_label = f"NAV_{maneuver.get('modifier', 'UNKNOWN').upper()}"
            latlon = (maneuver['location'][1], maneuver['location'][0])

            if get_logged_label(latlon, detected_turns) == "NAV_STRAIGHT":
                detected_turns[:] = [entry for entry in detected_turns if haversine_km(*entry['location'], *latlon) >= 0.00005]

            if get_logged_label(latlon, detected_turns):
                continue

            detected_turns.append({'location': latlon, 'label': nav_label})
            intersection = (step.get('intersections') or [{}])[0]
            bearings = intersection.get('bearings', [])
            entries = intersection.get('entry', [])
            valid_bearings = [b for b, e in zip(bearings, entries) if e]

            dir_label = f"DIR_{count_direction_ways(valid_bearings)}WAY"
            timestamp = round((estimate_timestamp(latlon, gps_data) - start['timestamp']) / 1e+6, 3)

            debug_print(f"Logging {nav_label} at {latlon} with direction {dir_label}")
            folium.Marker(latlon, popup=nav_label, icon=folium.Icon(color="blue", icon="info-sign")).add_to(mymap)
            rows.append([session_name, timestamp, nav_label, dir_label])

        seg = [pt for pt in gps_data if
            haversine_km(pt['latitude'], pt['longitude'], lat1, lon1) < DISTANCE_THRESHOLD_KM or
            haversine_km(pt['latitude'], pt['longitude'], lat2, lon2) < DISTANCE_THRESHOLD_KM]
        detect_missed_turns_segment(
            seg, mymap, session_name, start['timestamp'], rows, detected_turns, osrm_url
        )

    output_dir.mkdir(parents=True, exist_ok=True)
    csv_path = output_dir / "processed_data.csv"
    with csv_path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow(PROCESSED_DATA_HEADER)
        writer.writerows(rows)

    map_path = output_dir / "osrm_turns_map.html"
    mymap.save(str(map_path))
    print(f"Map saved to {map_path}")
    print(f"Labels saved to {csv_path}")
