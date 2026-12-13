"""Sample the distant terrain seen from a circuit. Only the reduced survey ships.

Input is Mapzen Terrarium RGB. Source and attribution in maps/README.md.
Run separately from the Blender bake so rebuilding a study needs no tile server.
"""

import argparse
import gzip
from io import BytesIO
import json
from math import cos, pi, radians
from pathlib import Path
from urllib.request import urlopen

import numpy as np
from PIL import Image
from scipy.ndimage import map_coordinates


def mercator(lon, lat, zoom):
    scale = 256 * 2**zoom
    y = np.arcsinh(np.tan(np.deg2rad(lat)))
    return (0.5 + lon / 360) * scale - 0.5, (1 - y / pi) * scale * 0.5 - 0.5


def terrarium(rgb):
    r, g, b = np.moveaxis(rgb.astype(np.float64), -1, 0)
    return 256 * r + g + b / 256 - 32768


def sample(lon, lat, zoom=10):
    x, y = mercator(lon, lat, zoom)
    low = np.floor([x.min() / 256, y.min() / 256]).astype(int)
    high = np.floor([(x.max() + 1) / 256, (y.max() + 1) / 256]).astype(int)
    elevation = np.empty((high - low + 1)[::-1] * 256)
    for a, b in np.ndindex(*(high - low + 1)):
        col, row = low + [a, b]
        url = f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{zoom}/{col}/{row}.png"
        print(url, flush=True)
        with urlopen(url, timeout=35) as stream:
            tile = np.asarray(Image.open(BytesIO(stream.read())).convert("RGB"))
        elevation[b * 256 : (b + 1) * 256, a * 256 : (a + 1) * 256] = terrarium(tile)
    return map_coordinates(elevation, [y - low[1] * 256, x - low[0] * 256], order=1, mode="nearest")


def survey(origin, center):
    lon, lat = origin
    x, south = center
    # Finer spacing close to the valley. Retain the highest sample within
    # each increasingly broad far band, so narrow ridges stay on the skyline.
    theta = np.arange(1024) * (2 * pi / 1024)
    distances = np.arange(1850, 50100, 100)
    east = x + np.outer(distances, np.cos(theta))
    north = -south + np.outer(distances, np.sin(theta))
    field = sample(lon + east / (111320 * cos(radians(lat))), lat + north / 111320)
    rings = np.unique(np.round(np.geomspace(1, len(distances), 72)).astype(int))
    levels = []
    for a, b in zip([0, *rings[:-1]], rings, strict=True):
        d = round(float(np.mean(distances[a:b])))
        levels.append([d, *np.rint(field[a:b].max(axis=0)).astype(int).tolist()])
    return {"center": center, "rings": levels}


if __name__ == "__main__":
    from region import SITES

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", choices=SITES)
    parser.add_argument("center", nargs=2, type=int, help="east, south of the registration origin in metres")
    args = parser.parse_args()
    data = survey(SITES[args.site][0], args.center)
    output = Path(__file__).with_name(args.site + "-relief.json.gz")
    output.write_bytes(gzip.compress(json.dumps(data, separators=(",", ":")).encode(), mtime=0))
