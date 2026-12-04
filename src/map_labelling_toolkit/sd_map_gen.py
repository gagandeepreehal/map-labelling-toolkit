import requests
import numpy as np
import json
import math
import os
from pathlib import Path
import time
from PIL import Image, ImageDraw
import cv2
from scipy.signal import savgol_filter, butter, filtfilt
from tqdm import tqdm
from map_labelling_toolkit.geo import bounding_box, compute_heading_radians, latlon_to_pixels
from map_labelling_toolkit.io import read_gnss_trace


DEFAULT_OVERPASS_URL = "https://overpass.private.coffee/api/interpreter"

class OSRMNav:
    def __init__(self, osrm_server_url, data_path, out_path, overpass_url=DEFAULT_OVERPASS_URL):
        self.osrm_url = osrm_server_url.rstrip('/')
        self.gps_data = read_gnss_trace(data_path)
        self.overpass_url = overpass_url
        self.out_path = out_path
        os.makedirs(self.out_path, exist_ok=True)
        self.osm_cache_path = Path(out_path).parent / "osm_cache"
        os.makedirs(self.osm_cache_path, exist_ok=True)

    def compute_heading(self, lat1, lon1, lat2, lon2):
        return compute_heading_radians(lat1, lon1, lat2, lon2)

    def get_bounding_box(self, lat, lon, zoom=20, size_px=1200):
        return bounding_box(lat, lon, zoom, size_px)

    def smooth_yaw(self, yaw_array, window_length=21, polyorder=2):
        unwrapped = np.unwrap(yaw_array)

        if len(unwrapped) <= 9:
            return unwrapped

        if window_length >= len(unwrapped):
            window_length = len(unwrapped) - (1 - len(unwrapped) % 2)
        if window_length < polyorder + 2:
            window_length = polyorder + 2
        smoothed = savgol_filter(unwrapped, window_length, polyorder, mode='interp')
        b, a = butter(N=2, Wn=0.05)
        smoothed = filtfilt(b, a, smoothed)

        return smoothed

    def get_osm_roads(self, bbox, tile_key):
        cache_file = os.path.join(self.osm_cache_path, f"{tile_key[0]}_{tile_key[1]}.json")
        if os.path.exists(cache_file):
            with open(cache_file, 'r') as f:
                return json.load(f)

        south, west, north, east = bbox
        query = f"""
        [out:json][timeout:25];
        (
          way["highway"]({south},{west},{north},{east});
        );
        out geom;
        """
        print(f"Querying Overpass API for bbox: {bbox}")
        response = requests.post(self.overpass_url, data={'data': query}, timeout=30)
        if response.status_code == 429:
            raise RuntimeError("Too many requests to Overpass API (HTTP 429)")
        response.raise_for_status()
        try:
            data = response.json()
        except ValueError as error:
            raise RuntimeError("Overpass returned a response that was not JSON") from error
        with open(cache_file, 'w') as f:
            json.dump(data, f)
        return data

    def latlon_to_pixels(self, lat, lon, center_lat, center_lon, zoom=20, size=1200):
        return latlon_to_pixels(lat, lon, center_lat, center_lon, zoom, size)

    def draw_osm_roads(self, roads_json, center_lat, center_lon, zoom=20, size=1200):
        img = Image.new('L', (size, size), 0)
        draw = ImageDraw.Draw(img)
        road_width = 20
        for element in roads_json.get('elements', []):
            if element['type'] == 'way' and 'geometry' in element:
                points = [
                    self.latlon_to_pixels(pt['lat'], pt['lon'], center_lat, center_lon, zoom, size)
                    for pt in element['geometry']
                ]
                if len(points) >= 2:
                    draw.line(points, fill=255, width=road_width)
        img_np = np.array(img)
        kernel = np.ones((7, 7), np.uint8)
        img_dilated = cv2.dilate(img_np, kernel, iterations=1)
        return Image.fromarray(img_dilated)

    def snap_to_road(self, coordinates):
        coord_str = ';'.join(f"{lon},{lat}" for lat, lon in coordinates)
        url = f"{self.osrm_url}/match/v1/driving/{coord_str}"
        params = {
            'geometries': 'geojson',
            'overview': 'full',
            'steps': 'false'
        }
        resp = requests.get(url, params=params, timeout=30)
        resp.raise_for_status()
        data = resp.json()
        if data.get('code') != 'Ok':
            raise RuntimeError(f"OSRM match error: {data}")
        return [
            (lat, lon)
            for matching in data.get("matchings", [])
            for lon, lat in matching["geometry"]["coordinates"]
        ]

    def _post_process(self, img, rot, output_path, new_size=(500, 500), zoom_crop=1.0, upscale_factor=1.0):
        if isinstance(img, np.ndarray):
            img = Image.fromarray(img)
        img = img.convert('L')
        w, h = img.size
        upscale_size = (int(w * upscale_factor), int(h * upscale_factor))
        img = img.resize(upscale_size, resample=Image.BICUBIC)
        img = img.convert('RGBA')
        cx, cy = img.size[0] // 2, img.size[1] // 2
        bg = Image.new('RGBA', img.size, (0, 0, 0, 255))
        bg.paste(img, (0, 0), img)
        rotated = bg.convert('RGB').rotate(math.degrees(rot), expand=True)
        cx, cy = rotated.size[0] // 2, rotated.size[1] // 2
        crop_w = int(new_size[0] * zoom_crop)
        crop_h = int(new_size[1] * zoom_crop)
        left = cx - crop_w // 2
        top = cy - crop_h
        right = cx + crop_w // 2
        bottom = cy
        cropped = rotated.crop((left, top, right, bottom)).resize(new_size, resample=Image.LANCZOS)
        cropped.save(output_path)

    def interpolate(self, a_lat, a_lon, b_lat, b_lon, num_points=10):
        latitudes = np.linspace(a_lat, b_lat, num_points)
        longitudes = np.linspace(a_lon, b_lon, num_points)
        return list(zip(latitudes, longitudes))

    def generate_nav(self):
        coords = [(point["latitude"], point["longitude"]) for point in self.gps_data]
        sampled = coords[1::20]
        if len(sampled) < 2:
            sampled = coords

        interpolated = sampled if len(coords) < 22 else [
            point
            for start, end in zip(sampled, sampled[1:])
            for point in self.interpolate(*start, *end)
        ]

        snapped = []
        for offset in range(0, len(interpolated) - 1, 99):
            chunk = self.snap_to_road(interpolated[offset:offset + 100])
            if snapped and chunk and snapped[-1] == chunk[0]:
                chunk = chunk[1:]
            snapped.extend(chunk)
        if len(snapped) < 2:
            raise RuntimeError("OSRM did not return a snapped route with at least two points.")

        smoothed_rots = []
        for i in range(len(snapped) - 1):
            lat1, lon1 = snapped[i]
            lat2, lon2 = snapped[i + 1]
            heading = self.compute_heading(lat1, lon1, lat2, lon2)
            smoothed_rots.append(heading)

        smoothed_rots.append(smoothed_rots[-1])
        smoothed_rots = self.smooth_yaw(smoothed_rots)

        tile_cache = {}
        failed_tiles = set()
        written = 0
        for i, ((lat, lon), rot) in tqdm(enumerate(zip(snapped, smoothed_rots)), total=len(snapped), desc="Generating BEV"):
            tile_key = (round(lat, 3), round(lon, 3))
            if tile_key in failed_tiles:
                continue
            if tile_key not in tile_cache:
                try:
                    bbox = self.get_bounding_box(lat, lon)
                    osm_data = self.get_osm_roads(bbox, tile_key)
                    tile_cache[tile_key] = osm_data
                    time.sleep(1.0)
                except (OSError, RuntimeError, ValueError, requests.RequestException) as e:
                    failed_tiles.add(tile_key)
                    print(f"Skipping tile {tile_key}: {e}")
                    continue
            else:
                osm_data = tile_cache[tile_key]

            road_img = self.draw_osm_roads(osm_data, lat, lon)
            draw = ImageDraw.Draw(road_img)
            path_px = [
                self.latlon_to_pixels(pt_lat, pt_lon, lat, lon)
                for pt_lat, pt_lon in snapped
            ]
            if len(path_px) >= 2:
                draw.line(path_px, fill=128, width=8)

            out_file = os.path.join(self.out_path, f"bev_{i:04d}.png")
            self._post_process(road_img, rot, out_file)
            written += 1

        if not written:
            raise RuntimeError("No BEV tiles were generated. Check the Overpass endpoint and response.")
        print(f"Saved {written} BEV tiles to {self.out_path}")
