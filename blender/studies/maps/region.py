"""Compact ODbL scene data in local survey coordinates for circuits and their surroundings."""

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
    "Imola": ((11.716701, 44.344056), (-3350, -2730, 3120, 3190), (-2240, -1370, 2090, 2250)),
    "Jeddah": ((39.105076, 21.631053), (-3700, -5250, 3750, 3630), (-1700, -3650, 1810, 1970)),
    "Bahrain": ((50.510539, 26.031766), (-4000, -4000, 4280, 3580), (-1580, -1540, 1850, 1600)),
    "AbuDhabi": ((54.605463, 24.46997), (-3360, -3960, 3160, 2850), (-1780, -2450, 1850, 1910)),
    "Lusail": ((51.449681, 25.489077), (-2520, -3490, 3950, 3180), (-1570, -1770, 2070, 1220)),
    "LasVegas": ((-115.161202, 36.109904), (-3535, -4084, 2370, 2150), (-1810, -2500, 940, 960)),
    "Interlagos": ((-46.699905, -23.703744), (-2080, -2390, 2360, 1980), (-1100, -1420, 1530, 1050)),
    "Mexico": ((-99.094338, 19.406226), (-2140, -1620, 2780, 2220), (-962, -617, 1620, 1500)),
    "Austin": ((-97.639651, 30.13176), (-1940, -2320, 3310, 1810), (-620, -1110, 1720, 550)),
    "Singapore": ((103.864144, 1.291728), (-3240, -2080, 2200, 2390), (-1850, -665, 325, 1230)),
    "Sepang": ((101.735641, 2.760529), (-2360, -2180, 2600, 2060), (-1120, -1000, 1280, 1010)),
    "Baku": ((49.853247, 40.372688), (-3350, -1800, 2450, 2480), (-2240, -640, 590, 1380)),
    "Madrid": ((-3.616887, 40.465178), (-2850, -3490, 2460, 1840), (-1200, -2230, 864, 418)),
    "Monza": ((9.281223, 45.618975), (-1650, -2540, 2640, 2350), (-452, -1700, 1680, 1340)),
    "Zandvoort": ((4.540491, 52.388408), (-2050, -2060, 2310, 2425), (-735, -761, 1101, 792)),
    "Hungaroring": ((19.245888, 47.58026), (-3022, -2996, 3438, 2417), (-549, -1215, 1090, 602)),
    "Spa": ((5.96502, 50.444251), (-3140, -2240, 3530, 4060), (-681, -481, 1188, 2186)),
    "Silverstone": ((-1.015349, 52.07879), (-3370, -2190, 3240, 3860), (-873, -337, 919, 1970)),
    "Spielberg": ((14.765119, 47.220023), (-3340, -3080, 3010, 2390), (-1096, -942, 681, 533)),
    "Barcelona": ((2.261221, 41.570034), (-2870, -2620, 2510, 2600), (-1030, -805, 525, 920)),
    "Monaco": ((7.427191, 43.739404), (-2050, -1670, 1360, 1320), (-780, -450, 450, 1120)),
    "Shanghai": ((121.21838, 31.336835), (-3100, -3000, 3800, 2450), (-660, -1300, 1200, 580)),
    "Suzuka": ((136.540283, 34.843344), (-3320, -2320, 2090, 2000), (-1910, -865, 630, 857)),
    "Montreal": ((-73.523246, 45.501816), (-3850, -3070, 1920, 1850), (-1260, -1720, 320, 665)),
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


def waterways(source, project, bounds):
    """Reassemble the islands and the holes in Montréal's lagoons.

    Several river relations extend past the ends of the Canadian extract.
    Use the mapped islands and the Seaway bank as the river's edges.
    """
    clip = shp.box(*bounds)
    islands, lakes = {}, []
    areas = osmium.FileProcessor(source).with_locations().with_areas()
    for area in areas.with_filter(osmium.filter.EntityFilter(osmium.osm.AREA)):
        t = area.tags
        island = t.get("place") in ("island", "islet")
        if not (island or t.get("natural") == "water" or t.get("waterway") == "riverbank"):
            continue
        for outer in area.outer_rings():
            shell = [project(p) for p in outer]
            holes = [[project(p) for p in inner] for inner in area.inner_rings(outer)]
            p = shp.Polygon(shell, holes).buffer(0).intersection(clip)
            if p.area < 160:
                continue
            if island:
                islands.setdefault(area.orig_id(), []).append(p)
            else:
                lakes.append(p)
    # The three large islands must be present. Do not silently flatten a
    # clipped relation and turn the circuit itself into a body of water.
    if not {3430571, 15956767, 156840794}.issubset(islands):
        raise ValueError("Missing Montréal, Notre-Dame or Sainte-Hélène shoreline")
    land = shp.union_all([p for group in islands.values() for p in group])
    # Outside the Seaway, close the river beyond either end of Notre-Dame.
    # The east edge stays inside the separately surveyed water channel.
    river = shp.Polygon(
        [
            (-3840, -3060),
            (-325, -3060),
            (-343, -2649),
            (-172, -1810),
            (309, 342),
            (494, 764),
            (912, 1840),
            (-3840, 1840),
        ]
    ).difference(land)
    water = shp.union_all([river, *lakes]).simplify(0.34)
    return [
        [list(r.coords)[:-1] for r in (p.exterior, *p.interiors)]
        for p in shp.get_parts(water)
        if p.geom_type == "Polygon" and p.area > 100
    ]


def woodland(source, project, bounds):
    """Preserve holes such as fairways and clearings inside a forest relation."""
    window = shp.box(*bounds)
    canopy = []
    process = osmium.FileProcessor(source).with_areas(
        osmium.filter.TagFilter(("landuse", "forest"), ("natural", "wood"))
    )
    for area in process.with_filter(osmium.filter.EntityFilter(osmium.osm.AREA)):
        if area.tags.get("landuse") != "forest" and area.tags.get("natural") != "wood":
            continue
        for outer in area.outer_rings():
            edge = [project(p) for p in outer]
            if not window.intersects(shp.Polygon(edge)):
                continue
            islands = [[project(p) for p in ring] for ring in area.inner_rings(outer)]
            shape = shp.Polygon(edge, islands).buffer(0).intersection(window)
            canopy.append(shape)
    return [
        [list(r.coords)[:-1] for r in (p.exterior, *p.interiors)]
        for p in shp.get_parts(shp.union_all(canopy).simplify(0.48))
        if p.geom_type == "Polygon" and p.area > 45
    ]


def caspian(parts):
    """The signed Caspian shoreline runs from the port past the old town to the east."""
    # Close well beyond the camera district, then trim off the open sea.
    edge = []
    for key in (1528395467, 1528410534, 287035247):
        way = parts[key]
        if edge and edge[-1] != way[0]:
            raise ValueError("Check the Baku waterfront joins")
        edge.extend(way[1:] if edge else way)
    area = shp.Polygon([*edge, (11000, 6500), (-1800, 6500)])
    water = area.intersection(shp.box(-5200, -1800, 4600, 4300))
    return [list(r.coords)[:-1] for r in (water.exterior, *water.interiors)]


def marina(source, project, bounds):
    """Dissolve the adjoining river and reservoir and keep the Kallang reach."""
    bank = {}
    window = shp.box(*bounds)
    areas = osmium.FileProcessor(source).with_locations().with_areas(
        osmium.filter.TagFilter(("natural", "water"))
    )
    for area in areas.with_filter(osmium.filter.EntityFilter(osmium.osm.AREA)):
        if area.orig_id() not in (9542146, 9569901, 46342764):
            continue
        for outer in area.outer_rings():
            shell = [project(p) for p in outer]
            holes = [[project(p) for p in inner] for inner in area.inner_rings(outer)]
            bank.setdefault(area.orig_id(), []).append(shp.Polygon(shell, holes).buffer(0))
    if not {9542146, 9569901}.issubset(bank):
        raise ValueError("Missing Marina Reservoir or the Singapore River")
    water = shp.union_all([p for pieces in bank.values() for p in pieces]).intersection(window)
    return [
        [list(r.coords)[:-1] for r in (p.exterior, *p.interiors)]
        for p in shp.get_parts(water.simplify(0.19))
        if p.geom_type == "Polygon" and p.area > 60
    ]


def gulf(parts):
    """Follow both shores of the channels west and south of Yas Island."""
    window = shp.box(-2360, -2780, 2180, 2010)
    edge = [shp.LineString(p) for p in parts]
    joined = shp.union_all([window.boundary, *edge])
    polygons = shp.get_parts(shp.polygonize(shp.get_parts(joined)))
    # The marina, the hotel and the channel to Al Raha share one body of
    # water. Keep the island rings. A missing seam would submerge the GP.
    basin = [p for p in polygons if shp.contains_xy(p, 223, 331)]
    if len(basin) != 1 or not 6.2e6 < basin[0].area < 6.5e6 or shp.contains_xy(basin[0], 0, 0):
        raise ValueError("Check the Yas Island shoreline")
    water = basin[0].simplify(0.13)
    return [list(r.coords)[:-1] for r in (water.exterior, *water.interiors)]


def red_sea(parts):
    """Keep the yacht club, the offshore islet and the narrow strip behind Turn 26 dry."""
    window = shp.box(-3720, -3425, 2075, 1675)
    joined = shp.union_all([window.boundary, *(shp.LineString(p) for p in parts)])
    polygons = shp.get_parts(shp.polygonize(shp.get_parts(joined)))
    basin = [p for p in polygons if shp.contains_xy(p, -2400, -300)]
    if len(basin) != 1 or not 17e6 < basin[0].area < 17.5e6 or shp.contains_xy(basin[0], 0, 0):
        raise ValueError("Recheck the Red Sea shoreline")
    water = basin[0].simplify(0.09)
    return [list(r.coords)[:-1] for r in (water.exterior, *water.interiors)]


def extract(source, origin, bounds, detail):
    lon, lat = origin
    dx = 111320 * cos(radians(lat))
    west, north, east, south = bounds

    def project(p):
        return [round((p.lon - lon) * dx, 2), round((lat - p.lat) * 111320, 2)]

    def inside(p):
        return west < p[0] < east and north < p[1] < south

    features = dict(buildings=[], structures=[], roads=[], waters=[], trees=[], rows=[], pitches=[], land=[])
    shore = {}
    tags = [("natural", "tree")]
    if origin == SITES["Jeddah"][0]:
        tags.append(("amenity", "place_of_worship"))
    if origin == SITES["Imola"][0]:
        tags += [("historic", "memorial"), ("tourism", "artwork"), ("tourism", "attraction")]
    for node in osmium.FileProcessor(source, osmium.osm.NODE).with_filter(osmium.filter.TagFilter(*tags)):
        p = project(node.location)
        if origin == SITES["Jeddah"][0] and node.id in (539501874, 608700976):
            features.setdefault("mosques", {})[str(node.id)] = p
        elif origin == SITES["Imola"][0] and node.id in (2112865605, 5167248082, 11495410131):
            features.setdefault("memorials", {})[str(node.id)] = p
        elif inside(p) and node.tags.get("natural") == "tree":
            features["trees"].append(p)
    process = osmium.FileProcessor(source, osmium.osm.NODE | osmium.osm.WAY).with_locations()
    for way in process.with_filter(osmium.filter.EntityFilter(osmium.osm.WAY)):
        if len(way.nodes) < 2 or not way.nodes[0].location.valid():
            continue
        if origin in (SITES["AbuDhabi"][0], SITES["Jeddah"][0]) and way.tags.get("natural") == "coastline":
            # Some harbour segments begin outside the reduced map.
            run = [project(p) for p in way.nodes if p.location.valid()]
            if len(run) > 1 and shp.LineString(run).intersects(shp.box(*bounds)):
                shore[way.id] = run
            continue
        if origin == SITES["Hungaroring"][0] and way.id == 1115516581:
            # The transmission line along the T12 / T14 ridge starts well
            # outside the local window. Retain only the nearby towers.
            run = [project(p) for p in way.nodes if p.location.valid()]
            features["pylons"] = [[x, y] for x, y in run if -780 < x < 1450]
        if origin == SITES["Baku"][0] and way.id in (1528395467, 1528410534, 287035247):
            shore[way.id] = [project(p) for p in way.nodes if p.location.valid()]
            continue
        first = project(way.nodes[0])
        if origin == SITES["Lusail"][0] and 3700 < first[1] < 20500 and -4500 < first[0] < 15000:
            # Compress only the distant, low-angle silhouettes in Blender.
            # Retain real building positions and measured/tagged heights here.
            if "building" in way.tags:
                height = measurement(way.tags.get("height", "")) or 3.18 * measurement(
                    way.tags.get("building:levels", "")
                )
                if height >= 54:
                    points = [project(p) for p in way.nodes if p.location.valid()]
                    if len(points) >= 4:
                        features.setdefault("skyline", []).append([way.id, round(height, 2), points])
            continue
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
        if origin == SITES["Imola"][0] and -1540 < x < 970 and -540 < y < 1270:
            if t.get("barrier") in ("wall", "fence", "retaining_wall"):
                features.setdefault("barriers", []).append(pts)
            if natural == "sand" and len(pts) > 3:
                features.setdefault("traps", []).append(pts)
            if way.id == 196368195:
                features["pit"] = pts
            if t.get("leisure") == "stadium" or way.id == 201330301:
                features.setdefault("grounds", {})[str(way.id)] = pts
            if t.get("leisure") == "pitch" and t.get("sport") == "soccer":
                features["pitches"].append(["soccer", pts])
            if land in ("orchard", "vineyard"):
                features.setdefault("orchards", []).append(pts)
            if t.get("man_made") == "bridge":
                features.setdefault("bridges", []).append(pts)
        if near and origin == SITES["Interlagos"][0]:
            if t.get("man_made") in ("storage_tank", "water_tower") and 138542322 <= way.id <= 138542327:
                features.setdefault("reservoirs", []).append([way.id, pts[:-1]])
                continue
            if t.get("barrier") in ("wall", "fence") and -185 < x < 670 and -850 < y < 411:
                features.setdefault("barriers", []).append(pts)
                continue
            if street == "raceway":
                if way.id == 33779109:
                    features["pit"] = pts
                elif t.get("sport") == "karting":
                    features.setdefault("karting", []).append(pts)
                elif way.id in (769110801, 189535481, 638329117):
                    features.setdefault("links", []).append(pts)
                continue
        if near and origin == SITES["Mexico"][0]:
            if way.id in (828705077, 1527624820):
                features.setdefault("shells", []).append([way.id, pts[:-1]])
                continue
            if t.get("barrier") in ("guard_rail", "wall", "tyres"):
                features.setdefault("barriers", []).append(pts)
                continue
            if t.get("leisure") == "pitch" and len(pts) > 3 and pts[0] == pts[-1]:
                features["pitches"].append([t.get("sport", "multi"), pts[:-1]])
                continue
            if way.id in (43701369, 1423915379, 1423915382, 656551224, 656551223):
                features.setdefault("metro", []).append([way.id, pts])
                continue
            if street == "raceway":
                if way.id in (638504647, 772763791):
                    features.setdefault("pit", []).extend(pts)
                elif way.id in (
                    605367312, 772754604, 772754606, 772754607, 772754609,
                    772755822, 772763792, 823823138, 823823139, 1128592397,
                ):
                    features.setdefault("links", []).append(pts)
                elif way.id == 999266810:
                    features["karting"] = pts
                continue
        if near and origin == SITES["Austin"][0]:
            if t.get("barrier") in ("guard_rail", "wall"):
                features.setdefault("barriers", []).append(pts)
                continue
            if 460658869 <= way.id <= 460658885:
                # The raceway has 17 mapped gravel aprons. Parking lots
                # and service roads also use surface=gravel.
                features.setdefault("traps", []).append(pts[:-1])
                continue
            if street == "raceway":
                if way.id == 514836373:
                    features["pit"] = pts
                elif way.id == 741114682:
                    features["karting"] = pts
                elif way.id in (514820045, 514845765, 1571489344, 1571489345, 1571489346, 1571489347):
                    features.setdefault("links", []).append(pts)
                elif t.get("name", "").startswith("Turn ") or way.id in (
                    118258939, 118258940, 118258947, 514836011, 1571489343
                ):
                    features.setdefault("circuit", []).append(pts)
                continue
            if way.id in (191582102, 191582144, 1285657865):
                features.setdefault("walkways", []).append([way.id, pts])
                continue
            if t.get("leisure") == "bleachers" and len(pts) >= 4:
                features.setdefault("bleachers", []).append([way.id, pts[:-1]])
                continue
            if t.get("tunnel") == "yes" and street in ("service", "footway"):
                features.setdefault("tunnels", []).append([way.id, pts])
                continue
            if natural == "scrub" and len(pts) >= 4 and pts[0] == pts[-1]:
                features["land"].append(["forest", pts[:-1]])
                continue
        if origin == SITES["Singapore"][0]:
            if t.get("bridge") in ("yes", "viaduct") and street:
                if near or street in ("motorway", "primary", "secondary", "trunk"):
                    features.setdefault("spans", []).append([way.id, pts])
                continue
            if t.get("man_made") == "bridge" or t.get("building") == "construction":
                continue
            if street and (t.get("covered") == "yes" or t.get("indoor") == "yes" or t.get("level")):
                continue
            if t.get("leisure") == "park" and len(pts) > 3 and pts[0] == pts[-1]:
                features["land"].append(["park", pts[:-1]])
        if near and origin == SITES["Jeddah"][0]:
            if way.id == 1485777385:
                features["central_link"] = pts
                continue
            if street == "raceway":
                if way.id in (1121870473, 1257884703, 1257884704):
                    features.setdefault("pit", {})[str(way.id)] = pts
                elif way.id in (1007989410, 1257884699, 1359884756, 1359884757, 1359884758,
                                 1359884759, 1359884760, 1359884761, 1359884762):
                    features.setdefault("circuit", {})[str(way.id)] = pts
                continue
            if t.get("man_made") == "pier" and -710 < x < -170 and y < -1880:
                features.setdefault("piers", []).append(pts)
                continue
            if way.id in (1154622779, 1154622780, 1154622781, 1154622782, 1257884698,
                          1257884705, 1244131504, 1258744123, 1041158265, 1258945369):
                features.setdefault("landmarks", {})[str(way.id)] = pts
                continue
        if near and origin == SITES["Bahrain"][0]:
            if street == "raceway":
                if way.id == 187123422:
                    features["pit"] = pts
                elif "Drag Strip" == t.get("name"):
                    features.setdefault("drag", {})[str(way.id)] = pts
                elif x < -280:
                    features.setdefault("karting", []).append(pts)
                elif t.get("name") != "Grand Prix Circuit":
                    features.setdefault("short", {})[str(way.id)] = pts
                continue
            if t.get("barrier") in ("wall", "guard_rail", "fence") and -140 < x < 946 and -700 < y < 732:
                features.setdefault("barriers", []).append(pts)
                continue
            # The pits, paddock villas, tower, spectator banks and the
            # kart circuit have separate surveyed outlines.
            if (187123411 <= way.id <= 187123419 or way.id in (
                187123421, 187123438, 271535959, 271535961, 271535964, 271535967,
                271535981, 271535984, 415669577, 1176476960,
            )):
                features.setdefault("landmarks", {})[str(way.id)] = pts
                continue
        if near and origin == SITES["AbuDhabi"][0]:
            if way.id == 1368817947:
                features["funnel"] = pts
                continue
            if t.get("roller_coaster") == "track" and t.get("name") in ("Flying Aces", "Formula Rossa"):
                features.setdefault("coasters", {}).setdefault(t["name"], []).append(pts)
                continue
            if way.id in (188214722, 188466584):
                features.setdefault("piers", []).append(pts)
                continue
            if way.id in (176695253, 176695254, 176695255):
                features.setdefault("service", {})[str(way.id)] = pts
                continue
            if t.get("barrier") in ("wall", "fence") and -750 < x < 590 and -1120 < y < 860:
                features.setdefault("barriers", []).append(pts)
                continue
            if street == "raceway":
                if "KartZone" in t.get("name", ""):
                    features.setdefault("karting", []).append(pts)
                elif t.get("name", "").lower() != "yas marina circuit":
                    features.setdefault("short", []).append([way.id, pts])
                continue
            if natural == "sand" and len(pts) > 3 and pts[0] == pts[-1]:
                features.setdefault("traps", []).append(pts)
                continue
            if t.get("bridge") == "yes" and street:
                features.setdefault("spans", []).append([way.id, pts])
                continue
            if way.id in (
                133907079,
                133907081,
                133907082,
                133907352,
                168411369,
                188731381,
                188339057,
                1473728615,
                1473728616,
                520940413,
                1228229328,
                1387292013,
                1387292014,
            ):
                features.setdefault("landmarks", {})[str(way.id)] = pts
                continue
        if near and origin == SITES["Lusail"][0]:
            # Perimeter, infield and the two short return fences. Exclude
            # the outer site fence and the separate karting enclosures.
            if way.id in (152483923, 152484309, 1320495186, 1320495211):
                features.setdefault("barriers", []).append(pts)
            if street == "raceway":
                if way.id == 1037707300:
                    features["entry"] = pts
                elif way.id == 1316259420:
                    features["karting"] = pts
                elif way.id in (1316236347, 1316236348, 1299064755, 1004121313):
                    features.setdefault("links", []).append(pts)
                continue
        if near and origin == SITES["Sepang"][0]:
            if t.get("barrier") in ("wall", "guard_rail"):
                features.setdefault("barriers", []).append(pts)
            if t.get("barrier") == "fence":
                features.setdefault("fences", []).append(pts)
            if natural == "shingle" and len(pts) > 3 and pts[0] == pts[-1]:
                features.setdefault("traps", []).append(pts)
            if street == "raceway":
                if way.id in (23410526, 144359483):
                    features.setdefault("pits", []).append(pts)
                elif way.id in (107364033, 107364093, 144359482):
                    features.setdefault("links", []).append(pts)
                elif way.id in (107364047, 144520888):
                    features.setdefault("karting", []).append(pts)
                elif way.id == 1330126000:
                    features["handling"] = pts
                elif way.id in (23410503, 144359489) or 1561055754 <= way.id <= 1561055771:
                    features.setdefault("circuit", []).append(pts)
                continue
        if origin == SITES["Baku"][0] and way.id in (25359784, 164613152, 186930646, 220425433):
            features.setdefault("piers", []).append([way.id, pts])
            continue
        if origin == SITES["Madrid"][0] and way.id in {
            246354193, 246354190, 131504895, 246354184, 34049837, 1084407615,
            34049818, 87096570, 51166270, 247062537, 247062532, 458703213, 87096575,
        }:
            # Preserve the roads on top of both racing tunnels, including
            # the elevated access loop above the eastern carriageways.
            features.setdefault("motorway", []).append([way.id, pts])
            continue
        if origin == SITES["Monza"][0]:
            # The larger woods contain open golf courses and service paths.
            # Assemble the relation and its inner rings together below.
            if natural == "wood" or land == "forest":
                continue
            golf = t.get("golf")
            if golf in ("green", "bunker", "fairway") and len(pts) > 3 and pts[0] == pts[-1]:
                features["pitches"].append([golf, pts[:-1]])
                continue
            if t.get("waterway") == "river":
                features.setdefault("river", []).append(pts)
                continue
            if near:
                if street == "raceway":
                    if way.id == 38168747:
                        features["pit"] = pts
                    elif way.id in (34404709, 179968267):
                        features.setdefault("links", []).append(pts)
                    elif "sopraelevata" in t.get("name", "").lower() or way.id in (34404729, 231256008):
                        features.setdefault("oval", []).append([way.id, pts])
                    elif way.id in (38168756, 179968242, 179968245, 179968239):
                        features.setdefault("chicanes", []).append([way.id, pts])
                    continue
                if t.get("barrier") in ("wall", "guard_rail"):
                    features.setdefault("barriers", []).append(pts)
                if natural == "sand" and len(pts) > 3:
                    features.setdefault("traps", []).append(pts)
                if t.get("bridge") == "yes" and street == "footway":
                    features.setdefault("walkways", []).append([way.id, pts])
                    continue
                if way.id == 219396377:
                    features["podium"] = pts
                    continue
                if t.get("tunnel") == "yes" and street in ("service", "footway"):
                    features.setdefault("tunnels", []).append(pts)
                if way.id == 231452149:
                    features["helipad"] = pts
                    continue
                if t.get("leisure") == "swimming_pool" and len(pts) > 3:
                    features.setdefault("pools", []).append(pts)
                    continue
        if origin == SITES["Zandvoort"][0]:
            # A dry infiltration basin beside Tarzan is visible under the
            # temporary decks. Only keep year-round ponds in the water layer.
            if land == "basin" and t.get("intermittent") == "yes":
                continue
            if natural == "beach" and way.id == 416324291:
                features["beach"] = pts
            if near:
                if t.get("barrier") in ("wall", "guard_rail", "tyres"):
                    features.setdefault("barriers", []).append(pts)
                if t.get("barrier") == "fence":
                    features.setdefault("fences", []).append(pts)
                if natural == "shingle" and len(pts) > 3 and pts[0] == pts[-1]:
                    features.setdefault("traps", []).append(pts)
                if natural in ("sand", "scrub") and len(pts) > 3 and pts[0] == pts[-1]:
                    features.setdefault(natural, []).append(pts)
                if street == "raceway":
                    if way.id == 38144527:
                        features["pit"] = pts
                    elif way.id in (23285808, 23285868, 24626850):
                        features.setdefault("shortcuts", []).append(pts)
                    continue
                if t.get("leisure") == "pitch" and t.get("sport") == "soccer":
                    features["pitches"].append(["soccer", pts])
                    continue
        if near and origin == SITES["Hungaroring"][0]:
            if t.get("aeroway") == "helipad" and way.id in (230979477, 230979491):
                features.setdefault("helipads", []).append(pts)
            # Low walls are patchy in this extract. Keep the permanent
            # boundary separate from the catch fence and spectator banks.
            if t.get("barrier") in ("wall", "guard_rail"):
                features.setdefault("barriers", []).append(pts)
            if t.get("barrier") == "fence":
                features.setdefault("fences", []).append(pts)
            if natural == "shingle" and len(pts) >= 4 and pts[0] == pts[-1]:
                features.setdefault("traps", []).append(pts)
            if t.get("leisure") == "bleachers":
                features.setdefault("stands", []).append([way.id, pts])
                continue
            if street == "raceway":
                if way.id == 231417580:
                    features["pit"] = pts
                elif way.id in (231420545, 231430227):
                    features.setdefault("karting", []).append(pts)
                elif t.get("name") == "Hungaroring":
                    features.setdefault("circuit", []).append(pts)
                continue
        if near and origin == SITES["Spa"][0]:
            if t.get("barrier") in ("wall", "guard_rail", "tyres"):
                features.setdefault("barriers", []).append(pts)
            if t.get("barrier") == "fence":
                features.setdefault("fences", []).append(pts)
            if natural in ("shingle", "sand") and len(pts) > 3 and pts[0] == pts[-1]:
                features.setdefault("traps", []).append(pts)
            if street == "raceway":
                if t.get("sport") == "karting" or t.get("name") == "Kart":
                    features.setdefault("karting", []).append(pts)
                elif t.get("name") == "Support Pit Lane":
                    features["endurance"] = pts
                elif t.get("name") == "Pit Lane":
                    features["pit"] = pts
                elif t.get("name") == "Moto layout":
                    features["moto"] = pts
                else:
                    features.setdefault("circuit", []).append(pts)
                continue
        if near and origin == SITES["Silverstone"][0]:
            if t.get("barrier") in ("wall", "guard_rail", "tyres"):
                features.setdefault("barriers", []).append(pts)
            if t.get("barrier") == "fence":
                features.setdefault("fences", []).append(pts)
            if natural in ("sand", "shingle") and len(pts) >= 4 and pts[0] == pts[-1]:
                features.setdefault("traps", []).append(pts)
            if t.get("aeroway") == "runway":
                features.setdefault("airfield", []).append([measurement(t.get("width", "")) or 25, pts])
                continue
            # The national pits and the three smaller tracks are still
            # visible on the Grand Prix weekend, as are the club links.
            if street == "raceway":
                name = t.get("name", "")
                if name.lower().startswith("national pit"):
                    features.setdefault("national", []).append(pts)
                elif name.startswith("Stowe Circuit"):
                    features.setdefault("training", []).append([8.7, pts])
                elif all(-375 < u < -69 and 215 < v < 565 for u, v in pts):
                    features.setdefault("training", []).append([6.8, pts])
                elif all(229 < u < 764 and 887 < v < 1521 for u, v in pts):
                    features.setdefault("training", []).append([6.6, pts])
                elif way.id in (
                    227820537,
                    227820536,
                    227820535,
                    227332428,
                    169609611,
                    169733771,
                    3945001,
                    1588401721,
                ):
                    features.setdefault("training", []).append([11.6, pts])
            if t.get("bridge") == "yes" and street in ("service", "footway"):
                features.setdefault("crossings", []).append([way.id, pts])
                continue
        if near and origin == SITES["Spielberg"][0]:
            # Dedicated crash protection and the gravel polygons. Leave
            # fences, footpaths and the public road outside the lap alone.
            if t.get("barrier") in ("wall", "tyres"):
                features.setdefault("barriers", []).append(pts)
            if natural == "shingle" and len(pts) >= 4 and pts[0] == pts[-1]:
                features.setdefault("traps", []).append(pts)
            # Driving Center between Würth and the garages. These separate
            # raceway ways exclude the Grand Prix, club and pit layouts.
            if street == "raceway" and all(-350 < u < -69 and -315 < v < -65 for u, v in pts):
                features.setdefault("training", []).append(pts)
            if street == "service" and t.get("area") == "yes" and len(pts) > 3 and pts[0] == pts[-1]:
                features["land"].append(["carpark", pts[:-1]])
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
    if origin == SITES["LasVegas"][0]:
        # The Strip has thousands of indoor walkways, upper decks and
        # parking aisles. Keep the through streets at ground level. The
        # Hard Rock guitar tower was not part of the 2024 skyline.
        features["roads"] = [
            (width, points) for width, points in features["roads"]
            if width >= 6 or width >= 4 and -1670 < points[0][0] < 510 and -1980 < points[0][1] < 625
        ]
        features["buildings"] = [
            b for b in features["buildings"]
            if b[0] != 1468774558 and (
                b[1] >= 22 or -1930 < b[2][0][0] < 940 and -2310 < b[2][0][1] < 1050
            )
        ]
        features["waters"] = [
            p for p in features["waters"] if -1780 < p[0][0][0] < 766 and -1930 < p[0][0][1] < 670
        ]
    if origin == SITES["Interlagos"][0]:
        # The view across the Reta Oposta reaches into the eastern
        # neighbourhoods. Keep their low roofs behind the kart circuit.
        features["buildings"] = [
            b for b in features["buildings"]
            if b[1] >= 12 or -904 < b[2][0][0] < 2140 and -1400 < b[2][0][1] < 962
        ]
    if origin == SITES["Mexico"][0]:
        # Keep Ciudad Deportiva, its immediate neighbourhood and tall buildings
        # on the skyline. Low houses behind the rail viaduct are occluded.
        features["buildings"] = [
            b for b in features["buildings"]
            if b[1] > 14 or -966 < b[2][0][0] < 1490 and -494 < b[2][0][1] < 1350
        ]
    if origin == SITES["Singapore"][0]:
        features["waters"] = marina(source, project, bounds)
        # The theatre, retail arcade and some civic buildings are relations.
        # Negative keys distinguish each relation from an ordinary way.
        sites = {2298319, 3413910, 3413596, 6730642, 9964358, 6955290, 3899820}
        areas = osmium.FileProcessor(source).with_locations().with_areas(
            osmium.filter.KeyFilter("building", "building:part")
        )
        for area in areas.with_filter(osmium.filter.EntityFilter(osmium.osm.AREA)):
            if area.from_way() or area.orig_id() not in sites:
                continue
            for outer in area.outer_rings():
                shape = shp.Polygon([project(i) for i in outer]).buffer(0)
                if shape.geom_type == "Polygon" and shape.area > 200:
                    outline = list(shape.simplify(0.17).exterior.coords)[:-1]
                    features["buildings"].append([-area.orig_id(), measurement(area.tags["height"]), outline])
        # Do not draw every interior mall walkway or low house behind the CBD.
        features["buildings"] = [
            b for b in features["buildings"] if b[1] >= 43 or -1810 < b[2][0][0] < 393 and -645 < b[2][0][1] < 1180
        ]
        features["roads"] = [
            r for r in features["roads"] if r[0] >= 5 or -1570 < r[1][0][0] < 213 and -450 < r[1][0][1] < 740
        ]
    if origin == SITES["Baku"][0]:
        # Fine-grained blocks along the return leg and within the medieval walls.
        # Keep the high skyline to the east and the towers on the western ridge.
        features["waters"].append(caspian(shore))
        features["buildings"] = [
            b for b in features["buildings"]
            if b[1] >= 24 or -2260 < b[2][0][0] < 580 and -610 < b[2][0][1] < 1380
        ]
        features["roads"] = [r for r in features["roads"] if r[0] >= 5 or -2100 < r[1][0][0] < 390 and -540 < r[1][0][1] < 1280]
    if origin == SITES["Madrid"][0]:
        # Keep the convention centre, the residential walls of Valdebebas
        # and the skyline. Low buildings far behind them are not visible.
        features["buildings"] = [
            b for b in features["buildings"] if b[1] > 14 or -1630 < b[2][0][0] < 974 and -2490 < b[2][0][1] < 525
        ]
    if origin == SITES["Monza"][0]:
        features["woods"] = woodland(source, project, bounds)
        # Keep the Villoresi neighbourhoods around the park and the skyline
        # beyond the treetops. Detached houses further out are occluded.
        features["buildings"] = [
            b for b in features["buildings"] if b[1] >= 15 or -525 < b[2][0][0] < 1700 and -1620 < b[2][0][1] < 1360
        ]
    if origin == SITES["Montreal"][0]:
        features["waters"] = waterways(source, project, bounds)
        # Keep the nearby structures and distant skyline. Exclude small
        # detached houses across the river and unrelated residential roads.
        features["trees"] = [
            p for i, p in enumerate(features["trees"]) if i % 15 == 0 or (-1300 < p[0] < 400 and abs(p[1]) < 1820)
        ]
        features["buildings"] = [b for b in features["buildings"] if b[1] >= 17 or -1400 < b[2][0][0] < 390]
        features["roads"] = [r for r in features["roads"] if r[0] > 6 or -1440 < r[1][0][0] < 455]
    if origin == SITES["Zandvoort"][0]:
        # Preserve the seafront high-rises and bungalow park, simplify
        # the town further inland down to its visible skyline.
        features["buildings"] = [
            b for b in features["buildings"] if b[1] > 12 or -780 < b[2][0][0] < 1180 and b[2][0][1] < 1110
        ]
    if origin == SITES["Monaco"][0]:
        # The harbour, racing streets, parked craft and first row of façades
        # use the dedicated survey. Keep the mountain backdrop across the border.
        features = {"buildings": features["buildings"],
                    "land": [r for r in features["land"] if r[0] == "forest"]}
    if origin == SITES["Jeddah"][0]:
        features["sea"] = red_sea(shore.values())
    if origin == SITES["AbuDhabi"][0]:
        features["waters"].append(gulf(shore.values()))
        features["buildings"] = [
            b for b in features["buildings"] if b[1] >= 19 or -1240 < b[2][0][0] < 950 and -2240 < b[2][0][1] < 1380
        ]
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
