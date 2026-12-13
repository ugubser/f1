"""Compact ODbL scene data in local survey coordinates for permanent circuits."""

import argparse
import gzip
import json
from math import cos, radians
from pathlib import Path

import osmium
import shapely as shp
from extract import measurement

# Relative to the first vertex of the matching F1 Circuits outline.
SITES = {
    "Shanghai": ((121.21838, 31.336835), (-3100, -3000, 3800, 2450), (-660, -1300, 1200, 580)),
    "Suzuka": ((136.540283, 34.843344), (-3320, -2320, 2090, 2000), (-1910, -865, 630, 857)),
    "Miami": ((-80.237371, 25.959092), (-2350, -1700, 2400, 1850), (-960, -400, 1070, 650)),
}
WIDTH = {
    "motorway": 11,
    "motorway_link": 6,
    "primary": 10,
    "secondary": 9,
    "tertiary": 7,
    "trunk": 10,
    "residential": 6,
    "unclassified": 5,
    "service": 4.2,
    "pedestrian": 4,
    "footway": 2.2,
    "cycleway": 2.8,
    "path": 2,
    "track": 3,
}

# Preserve connected approach spans on both sides of each bridge.
# Short pieces of a ramp sometimes lack an individual bridge tag.
TURNPIKE = {
    11105586, 39361892, 39361893, 39362012, 619748382,
    1233167504, 619748375, 39361952, 39361954,
    39374256, 39361975, 1309852911,
    39361815, 619748403, 39361816, 1036406104, 519118997,
    39360822, 39361802,
}


def extract(source, origin, bounds, detail):
    lon, lat = origin
    dx = 111320 * cos(radians(lat))
    west, north, east, south = bounds

    def project(p):
        return [round((p.lon - lon) * dx, 2), round((lat - p.lat) * 111320, 2)]

    def inside(p):
        return west < p[0] < east and north < p[1] < south

    features = dict(buildings=[], structures=[], roads=[], waters=[], trees=[], rows=[], pitches=[], land=[])
    for node in osmium.FileProcessor(source, osmium.osm.NODE).with_filter(
        osmium.filter.TagFilter(("natural", "tree"))
    ):
        p = project(node.location)
        if inside(p):
            features["trees"].append(p)
    process = osmium.FileProcessor(source, osmium.osm.NODE | osmium.osm.WAY).with_locations()
    for way in process.with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)):
        if len(way.nodes) < 2 or not way.nodes[0].location.valid():
            continue
        first = project(way.nodes[0])
        if not inside(first):
            continue
        x, y = first
        near = detail[0] < x < detail[2] and detail[1] < y < detail[3]
        t = way.tags
        natural, land = t.get("natural"), t.get("landuse")
        building = t.get("building:part", t.get("building"))
        street = t.get("highway")
        pts = [project(p) for p in way.nodes if p.location.valid()]
        if len(pts) < 2:
            continue
        if way.id in TURNPIKE:
            features.setdefault("spans", []).append([way.id, pts])
        if street in WIDTH and t.get("tunnel") not in ("yes", "building_passage"):
            width = measurement(t.get("width", "")) or WIDTH[street]
            if near or width > 4:
                features["roads"].append([width, list(shp.LineString(pts).simplify(0.33).coords)])
        elif natural == "tree_row":
            features["rows"].append(pts)
        elif len(pts) > 3 and pts[0] == pts[-1]:
            p = shp.Polygon(pts).buffer(0)
            if p.geom_type != "Polygon" or p.area < (10 if near else 100):
                continue
            ring = list(p.simplify(0.17 if near else 0.9).exterior.coords)[:-1]
            if near and t.get("leisure") == "pitch" and t.get("sport") in ("tennis", "american_football"):
                features["pitches"].append([t.get("sport"), ring])
                continue
            if near and t.get("leisure") == "bleachers":
                features["structures"].append([way.id, "grandstand", measurement(t.get("height", "")), 0, ring])
                continue
            if building:
                height = measurement(t.get("height", "")) or measurement(t.get("building:levels", "")) * 3.18
                if near and ("building:part" in t or building in ("garages", "grandstand")):
                    features["structures"].append(
                        [way.id, building, height, measurement(t.get("min_height", "")), ring]
                    )
                elif building != "roof" and "building:part" not in t:
                    h = height or {"house": 6, "industrial": 10.8, "apartments": 19, "hotel": 22}.get(
                        building, 7.2
                    )
                    features["buildings"].append([way.id, round(h, 2), ring])
            elif natural == "water" or t.get("waterway") == "riverbank" or land in ("reservoir", "basin"):
                features["waters"].append([ring])
            elif (
                t.get("amenity") == "parking"
                or land in ("forest", "orchard", "farmland", "industrial", "grass", "meadow")
                or natural == "wood"
            ):
                kind = "carpark" if t.get("amenity") == "parking" else land or "forest"
                features["land"].append([kind, ring])
    return features


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("site", choices=SITES)
    parser.add_argument("source", type=Path)
    args = parser.parse_args()
    data = extract(args.source, *SITES[args.site])
    print(args.site, {k: len(v) for k, v in data.items()})
    output = Path(__file__).with_name(args.site + ".json.gz")
    output.write_bytes(gzip.compress(json.dumps(data, separators=(",", ":")).encode(), mtime=0))
