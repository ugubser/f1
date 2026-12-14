"""Project the open Microsoft building layer independently of the street map.

The tile is newline-delimited GeoJSON despite its .csv.gz extension. Only
outlines with useful size and a valid exterior inside the local crop survive.
See maps/README.md for source, snapshot, licence and coordinate frame.
"""

import argparse
import gzip
import json
from math import cos, radians
from pathlib import Path

import shapely as shp


def crop(rows, origin, bounds):
    lon, lat = origin
    dx = 111320 * cos(radians(lat))
    west, north, east, south = bounds

    def point(pair):
        return round((pair[0] - lon) * dx, 1), round((lat - pair[1]) * 111320, 1)

    for i, row in enumerate(rows, 1):
        feature = json.loads(row)
        geometry = feature["geometry"]
        if geometry["type"] != "Polygon":
            continue
        shell = geometry["coordinates"][0]
        x, y = point(shell[0])
        if not west < x < east or not north < y < south:
            continue
        polygon = shp.Polygon([point(p) for p in shell])
        if not polygon.is_valid or polygon.area < 56:
            continue
        # Source records do not have stable way ids. Reserve negatives
        # for one-based source line numbers in this auxiliary layer.
        outline = polygon.simplify(0.65)
        yield [-i, list(outline.exterior.coords)[:-1]]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("tile", type=Path)
    args = cli.parse_args()
    with gzip.open(args.tile) as src:
        records = list(crop(src, (39.105076, 21.631053), (-730, -3560, 2710, 1930)))
    if not records:
        raise ValueError("The selected tile has no buildings near the Corniche")
    out = Path(__file__).with_name("Jeddah-footprints.json.gz")
    out.write_bytes(gzip.compress(json.dumps(records, separators=(",", ":")).encode(), mtime=0))
    print(out.name, len(records), "outlines")


if __name__ == "__main__":
    main()
