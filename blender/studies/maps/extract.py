"""Trim a BBBike city PBF to local architecture, roads and the event's principal lake.

Only needed to update the distributed ODbL extract. Survey space is east and
south in metres, relative to the first vertex in the F1 Circuits outline.
"""

from collections import defaultdict
from math import cos, radians
from pathlib import Path
import gzip
import json
import re
import sys

import osmium
import shapely as shp


def measurement(text):
    match = re.match(r"^([0-9.]+)\s*(?:m|metres)?$", text.split(";")[0])
    return float(match.group(1)) if match else 0


def extract(source, origin, bounds, lake):
    longitude, latitude = origin
    west, north, east, south = bounds

    def location(n):
        return round((n.lon - longitude) * 111320 * cos(radians(latitude)), 1), round(
            (latitude - n.lat) * 111320, 1
        )

    rings = {}
    for relation in osmium.FileProcessor(source, osmium.osm.RELATION):
        if relation.id == lake:
            rings = {part.ref: part.role for part in relation.members}
            break
    if not rings:
        raise ValueError("Missing lake relation")
    trees = []
    for node in osmium.FileProcessor(source, osmium.osm.NODE).with_filter(
        osmium.filter.TagFilter(("natural", "tree"))
    ):
        x, y = location(node.location)
        if -1700 < x < 2180 and -2390 < y < 1260:
            trees.append([x, y])
    shore = defaultdict(list)
    buildings = []
    roads = []
    rows = []
    pitches = []
    widths = {
        "motorway": 9,
        "primary": 9,
        "secondary": 8,
        "tertiary": 7,
        "trunk": 9,
        "residential": 6,
        "unclassified": 5,
        "footway": 2.2,
        "cycleway": 2.8,
        "path": 2.2,
        "service": 4,
    }
    process = osmium.FileProcessor(source, osmium.osm.NODE | osmium.osm.WAY).with_locations()
    ways = process.with_filter(osmium.filter.EntityFilter(osmium.osm.WAY))
    for way in ways:
        if len(way.nodes) < 2 or not way.nodes[0].location.valid():
            continue
        x, y = location(way.nodes[0])
        if not (west < x < east and north < y < south):
            continue
        tags = way.tags
        kind = tags.get("building:part", tags.get("building", ""))
        road = tags.get("highway", "")
        pitch = tags.get("leisure", "") in ("pitch", "track") or tags.get("golf", "") in (
            "bunker",
            "green",
            "fairway",
        )
        planting = tags.get("natural", "") == "tree_row"
        if not (way.id in rings or kind or road in widths or pitch or planting):
            continue
        points = [location(n) for n in way.nodes if n.location.valid()]
        if len(points) < 2:
            continue
        if way.id in rings:
            shore[rings[way.id]].append(shp.LineString(points))
        close = -1700 < x < 2180 and -2390 < y < 1260
        district = -1990 < x < 2350 and -3450 < y < 1520
        if kind and points[0] == points[-1] and len(points) > 3:
            height = measurement(tags.get("height", "")) or 3.16 * measurement(tags.get("building:levels", ""))
            if not height:
                height = {"house": 5.4, "garage": 3, "apartments": 13, "commercial": 10.8}.get(kind, 6.2)
            if height < 27 and not district:
                continue
            if "building:part" in tags and height < 27:
                continue
            poly = shp.Polygon(points).buffer(0)
            if poly.geom_type != "Polygon" or poly.area < (42 if close else 137):
                continue
            footprint = poly.simplify(0.68 if close else 1.65)
            buildings.append([way.id, round(height, 1), list(footprint.exterior.coords)[:-1]])
        elif road in widths and tags.get("tunnel") != "yes":
            if not district and widths[road] < 7:
                continue
            if road in ("service", "path", "cycleway", "footway") and not (-725 < x < 995 and -1440 < y < 565):
                continue
            line = shp.LineString(points).simplify(0.82)
            roads.append([widths[road], list(line.coords)])
        elif planting and close:
            rows.append(points)
        elif pitch and close and len(points) > 3 and points[0] == points[-1]:
            pitches.append([tags.get("golf", tags.get("sport", "field")), points[:-1]])
    water = []
    for role in ["outer", "inner"]:
        for ring in shp.get_parts(shp.line_merge(shp.MultiLineString(shore[role]))):
            if not ring.is_ring:
                raise ValueError("Incomplete shore")
            water.append(list(ring.coords)[:-1])
    return dict(buildings=buildings, roads=roads, water=water, trees=trees, rows=rows, pitches=pitches)


if __name__ == "__main__":
    data = extract(sys.argv[1], (144.968644, -37.849757), (-3140, -4900, 3350, 2240), 346429)
    print({k: len(v) for k, v in data.items()})
    path = Path(__file__).parent / "Melbourne.json.gz"
    path.write_bytes(gzip.compress(json.dumps(data, separators=(",", ":")).encode(), mtime=0))
