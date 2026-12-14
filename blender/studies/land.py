"""Interpolate the local terrain, coastline, building bases and street elevations."""

import gzip
import json
import sys

from reference import service_road, schedule
from cover import GroundCover
from pathlib import Path

import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree, Delaunay


def prepare(source):
    key = source.parent.name
    data = json.loads(source.read_text())
    extract = Path(__file__).parent / "maps" / (key + ".json.gz")
    extra = None
    if extract.is_file():
        with gzip.open(extract) as f:
            extra = json.load(f)
        data["water"] = extra["waters"] if "waters" in extra else [extra["water"]]
        data["roads"] = extra["roads"]
    line = np.array(data["line"])
    if key == "Lusail":
        from lusail_survey import close_straight

        line = close_straight(line)
    line[:, :2] = gaussian_filter1d(line[:, :2], 2.4, axis=0, mode="wrap")
    line[:, 2] = gaussian_filter1d(line[:, 2], 6, mode="wrap")
    tree = cKDTree(line[:, :2])
    ox, oy, *dem = data["terrain"]

    def elevation(p):
        return map_coordinates(
            np.reshape(dem, (81, 81)).astype(float),
            [(p[:, 1] - oy) / 64, (p[:, 0] - ox) / 64],
            order=1,
            mode="nearest",
        )

    datum = np.median(elevation(line) - line[:, 2])
    # Each new survey keeps its terrain, pit route and local map layers
    # together. All use the same triangulation and station schedule.
    district = None
    if key == "LasVegas":
        from vegas_survey import Strip

        district = Strip(line, data["pit"], extra)
    elif key == "AbuDhabi":
        from abudhabi_survey import YasMarina

        district = YasMarina(line, data["pit"], extra)
    elif key == "Imola":
        from imola_survey import Santerno

        district = Santerno(line, data["pit"], data["terrain"], extra)
    elif key == "Jeddah":
        from jeddah_survey import Corniche, infill

        district = Corniche(line, data["pit"], extra)
        data["water"] = [district.sea, district.lagoon]
        with gzip.open(extract.with_name("Jeddah-footprints.json.gz")) as roofs:
            extra["buildings"].extend(infill(json.load(roofs), extra, district))
    elif key == "Bahrain":
        from bahrain_survey import Sakhir

        district = Sakhir(line, data["pit"], data["terrain"], extra)
    elif key == "Lusail":
        from lusail_survey import Lusail

        district = Lusail(line, data["pit"], data["terrain"], extra)
    elif key == "Interlagos":
        from interlagos_survey import Interlagos

        district = Interlagos(line, data["pit"], data["terrain"], extra)
    elif key == "Mexico":
        from mexico_survey import Mexico

        district = Mexico(line, data["pit"], extra)
    elif key == "Austin":
        from austin_survey import Austin

        district = Austin(line, data["pit"], extra)
    elif key == "Singapore":
        from singapore_survey import Marina

        district = Marina(line, data["pit"], extra)
    elif key == "Sepang":
        from sepang_survey import Sepang

        district = Sepang(line, data["pit"], data["terrain"], extra)
    elif key == "Baku":
        from baku_survey import Baku

        district = Baku(line, data["pit"], data["terrain"], extra)
    elif key == "Madrid":
        from madrid_survey import Madrid

        district = Madrid(line, data["pit"], extra)
    elif key == "Monza":
        from monza_survey import Monza

        district = Monza(line, data["pit"], extra)
    if district:
        service = district.pit
        apron = cKDTree(service[:, :2])
        datum = district.datum
    coast = shp.union_all(
        [
            shp.make_valid(shp.Polygon(np.reshape(p[0], (-1, 2)), [np.reshape(r, (-1, 2)) for r in p[1:]]))
            for p in data["water"]
        ]
    )
    if key == "Shanghai":
        # The pavilion footprints are mapped, but the reflecting water
        # between them is incomplete. Approximate the pool, leaving the
        # team walkway and a few planted islands above the water line.
        def paddock(x, y):
            return (351.67 + 0.9742 * x - 0.2257 * y, -89.64 - 0.2257 * x - 0.9742 * y)

        pool = (
            shp.Polygon(
                [
                    paddock(x, y)
                    for x, y in [
                        (-299, 81),
                        (-22, 78),
                        (34, 89),
                        (31, 146),
                        (12, 203),
                        (-88, 222),
                        (-146, 193),
                        (-205, 170),
                        (-264, 146),
                        (-307, 110),
                    ]
                ]
            )
            .buffer(6)
            .buffer(-6)
        )
        for x, y, r in [(-270, 137, 16), (-170, 175, 9.2), (-47, 143, 8.6), (-11, 196, 13), (-103, 121, 6.7)]:
            pool = pool.difference(shp.Point(paddock(x, y)).buffer(r))
        coast = coast.union(pool)
    shp.prepare(coast)
    ponds = crossing = None
    dunes = None
    if key == "Zandvoort":
        from dutch_coast import Coast

        dunes = Coast(line, data["pit"], extra)
        service = dunes.pit
        apron = cKDTree(service[:, :2])
        datum = 0.0
        from relief import Ponds

        ponds = Ponds(coast, lambda p: dunes.terrain(p, elevation(p)))
    if key == "Imola":
        from imola_survey import River

        ponds = River(coast, district)
    elif district and key not in ("Baku", "Singapore", "AbuDhabi", "Jeddah"):
        from relief import Ponds

        ponds = Ponds(coast, district.elevation)
    valley = district is not None or key in ("Spielberg", "Spa", "Hungaroring", "Zandvoort")
    if key in ("Suzuka", "Barcelona", "Spielberg", "Silverstone", "Spa", "Hungaroring"):
        from relief import Ponds, terraces

        # Keep shorelines below the timing datum on mountain circuits.
        def shore(p):
            h = elevation(p) - datum
            return h if valley else np.maximum(0.1, h)

        ponds = Ponds(coast, shore)
        if key == "Suzuka":
            from relief import Crossing

            crossing = Crossing(line, 2505, 4864, 12.3)

    if key == "Spielberg":
        from margins import pit_descent, spielberg

        service = pit_descent(service_road(data["pit"], line, pin_ends=True))
        apron = cKDTree(service[:, :2])

    if key == "Silverstone":
        from silverstone_survey import airfield, margins, pit_road

        service = pit_road(line, data["pit"])
        apron = cKDTree(service[:, :2])

    if key in ("Spa", "Hungaroring"):
        if key == "Spa":
            import spa_survey as hillside
        else:
            import mogyorod as hillside

        service = hillside.pit_road(line, data["pit"], extra)
        apron = cKDTree(service[:, :2])

    def terrain(points, *, smoothing=True):
        x, y = points.T
        d, i = tree.query(points)
        ref = line[i, 2]
        h = np.maximum(0.1, elevation(points) - datum)
        if key == "Melbourne":
            # Keep the infield at road level. Blend out to the 64 m DEM
            # beyond the buildings and the temporary pit apron.
            h = ref + (np.clip(h, 0, 18) - ref) * np.clip((d - 44) / 120, 0, 1)
        if key == "Shanghai":
            # A low-lying, purpose-built circuit. The coarse DEM also sees
            # rooftops, so blend to it beyond the flat runoffs and the paddock.
            h = ref + (np.clip(h, 0, 7) - ref) * np.clip((d - 37) / 110, 0, 1)
        if key == "Miami":
            # The parking lots share a flat grade around the stadium.
            # The source DEM includes the roof and highway decks.
            h = np.full_like(h, 0.79)
        if key == "Montreal":
            # On the two low-lying islands the 64 m DEM picks up the bridge
            # and canopy. Keep the quay level along the garage frontage.
            plateau = np.where((x > -591) & (x < 400), 1.25, np.clip(h, 1, 26))
            quay = (i > 3900) | (i < 198)
            h = np.where(quay & (d < 45), ref, plateau)
        h = (
            ref
            - 0.26
            + np.clip(
                (h - ref) * np.clip((d - 11) / 100, 0, 1),
                -0.3 * np.maximum(0, d - 11),
                0.32 * np.maximum(0, d - 11),
            )
        )
        if key == "Barcelona":
            # The paddock and gravel traps sit on a cut bench. Blend back
            # to the Vallès topography behind the public spectator slopes.
            weight = np.clip((d - 33) / 94, 0, 1)
            h = ref - 0.43 + (np.maximum(0.1, elevation(points) - datum) - ref) * weight
            h += terraces(
                points,
                line,
                d,
                i,
                [
                    (440, 756, -1, 18, 3.2, 18),
                    (748, 1010, 1, 21, 9.6, 23),
                    (952, 1222, -1, 25, 4.6, 18),
                    (1270, 1581, 1, 15, 6.7, 20),
                    (1590, 1770, -1, 43, 3.1, 16),
                    (1830, 2090, 1, 19, 5.6, 20),
                    (2210, 2370, -1, 12, 3.5, 14),
                    (2460, 2640, -1, 22, 5, 19),
                    (2720, 3000, -1, 29, 5, 18),
                    (3095, 3228, 1, 15, 4.6, 17),
                    (3315, 3420, 1, 14, 5.2, 16),
                    (3650, 3950, -1, 32, 8.1, 24),
                    (4070, 4220, -1, 32, 4.8, 15),
                ],
            )
        if key == "Suzuka":
            # Graduated banks at the Esses, Degner, hairpin and Spoon.
            # The lap controls a flat bench through the near runoffs.
            weight = np.clip((d - 17) / 102, 0, 1)
            h = ref - 0.38 + (np.maximum(0.1, elevation(points) - datum) - ref) * weight
            h += terraces(
                points,
                line,
                d,
                i,
                [
                    (875, 1210, -1, 24, 8.8, 20),
                    (1280, 1725, -1, 21, 11, 22),
                    (1640, 1975, 1, 23, 3.6, 23),
                    (2130, 2360, -1, 42, 5, 24),
                    (2460, 2740, 1, 14, 7.4, 16),
                    (2540, 2730, -1, 15, 6.9, 18),
                    (2770, 3100, 1, 25, 7.2, 24),
                    (3340, 3650, 1, 18, 3.5, 20),
                    (3640, 4005, 1, 42, 9.5, 19),
                    (4080, 4340, -1, 14, 12.6, 16),
                    (4120, 4400, 1, 14, 10.4, 14),
                    (4480, 4790, 1, 14, 2.8, 23),
                    (4935, 5280, -1, 17, 7.5, 16),
                    (5130, 5510, -1, 24, 6.6, 20),
                    (5520, 5690, -1, 21, 4.2, 18),
                ],
            )
            crossing.cutting(points, h)
        if key == "Spielberg":
            # The pit building and the main grandstand share a shelf at
            # the foot of the slope. Preserve the descent into the valley
            # south of the pits instead of clamping it at road level.
            weight = np.clip((d - 22) / 74, 0, 1)
            h = ref - 0.47 + (elevation(points) - datum - ref) * weight
            h += terraces(
                points,
                line,
                d,
                i,
                [
                    (254, 381, -1, 25, 4.1, 19),
                    (481, 896, -1, 21, 4.8, 19),
                    (1309, 1480, -1, 38, 7.4, 20),
                    (1477, 1760, -1, 23, 5.2, 21),
                    (1752, 1959, -1, 20, 3.7, 24),
                    (2200, 2374, 1, 23, 4.1, 21),
                    (3003, 3170, -1, 32, 3.3, 22),
                    (3414, 3666, -1, 16, 6.6, 18),
                    (3814, 3911, -1, 35, 4.6, 27),
                ],
            )
            # Level the small hilltop supporting the sculpture. The
            # adjacent grandstand descends towards the track to its west.
            hill = np.clip((46 - np.hypot(x + 304, y + 359)) / 23, 0, 1)
            h += (24.66 - h) * hill
            distance, station = apron.query(points)
            h = np.minimum(h, service[station, 2] - 0.47 + np.maximum(0.0, distance - 8) * 0.4)
        if key == "Silverstone":
            # A broad, gently rolling airfield. The fast lane stays below
            # the uphill racing surface from the bridge to pit exit.
            h = ref - 0.49 + (h - ref) * np.clip((d - 18) / 102, 0, 1)
            h += terraces(
                points,
                line,
                d,
                i,
                [
                    (325, 593, -1, 32, 3.05, 25),
                    (628, 862, -1, 38, 3.71, 24),
                    (1451, 1593, 1, 26, 4.62, 17),
                    (1440, 1622, -1, 28, 4.7, 19),
                    (2025, 2282, -1, 30, 3.58, 19),
                    (2590, 2925, -1, 39, 4.5, 19),
                    (2988, 3304, -1, 39, 3.81, 19),
                    (3534, 3789, -1, 36, 3.49, 21),
                    (4144, 4375, -1, 31, 2.55, 24),
                    (4350, 4491, -1, 21, 5.33, 14),
                    (4365, 4492, 1, 22, 5.36, 12),
                    (4994, 5206, -1, 36, 4.8, 27),
                    (5401, 5653, -1, 34, 3.74, 21),
                ],
            )
        if key in ("Spa", "Hungaroring"):
            h = hillside.terrain(points, line, d, i, elevation(points) - datum)
        if key in ("Barcelona", "Spielberg", "Silverstone", "Spa", "Hungaroring") and smoothing:
            from relief import blend_benches

            blend_benches(points, d, h, lambda grid: terrain(grid, smoothing=False)[0])
        if key in ("Spa", "Hungaroring"):
            hillside.paddock(points, h, service)
        if dunes:
            h = dunes.terrain(points, h)
        if district:
            h = district.terrain(points, d, i)
            if key == "Sepang" and smoothing:
                from relief import blend_benches

                blend_benches(points, d, h, lambda grid: terrain(grid, smoothing=False)[0])
        if district or key in ("Silverstone", "Spa", "Hungaroring", "Zandvoort"):
            # Cut the lane after bank smoothing so the higher track at
            # Abbey or La Source cannot lift the ground through pit exit.
            distance, station = apron.query(points)
            shelf = service[station, 2] - 0.51
            h = np.minimum(h, shelf + np.maximum(distance - 9, 0) * 0.37)
            h += (shelf - h) * np.clip((13.0 - distance) / 6, 0, 1)
        water = shp.contains_xy(coast, x, y)
        if key in ("Melbourne", "Shanghai", "Miami", "Montreal"):
            water &= d > 9.4
        if ponds:
            ponds.banks(points, h, d)
        else:
            h = np.where(water, -3.5, h)
        return h, d, i

    x, y = line[:, :2].min(0).astype(int)
    X, Y = line[:, :2].max(0).astype(int)

    def grid(pad, step):
        return np.mgrid[x - pad : X + pad : step, y - pad : Y + pad : step].reshape(2, -1).T

    # A triangle across the edge of a wide gravel trap can hide a barrier.
    radius = {"Barcelona": 54, "Spielberg": 127, "Silverstone": 112, "Spa": 97, "Hungaroring": 75}.get(key, 39)
    if district:
        radius = district.radius
    near = grid(max(radius + 1, 55), 4)
    near = near[tree.query(near)[0] < radius]
    edges = [
        np.array(p.exterior.coords) for p in shp.get_parts(shp.segmentize(coast, 4)) if p.geom_type == "Polygon"
    ]
    if extra:
        # Constrain both sides of the bank. A bare terrain grid produces
        # triangular teeth when a long triangle cuts through the lake level.
        cover = GroundCover(extra, line, coast)
        if district:
            district.infield(cover)
        if dunes:
            dunes.infield(cover, line, extra)
        if key == "Silverstone":
            airfield(cover, line, service, extra)
        if key in ("Spa", "Hungaroring"):
            hillside.infield(cover, line, extra, service)
        if key == "Spielberg":
            # Follow the individual course outlines from the Driving Center.
            # Cut its broad skid pad into the same mesh as the practice lanes.
            training = shp.union_all([shp.LineString(p).buffer(3.24) for p in extra["training"]])
            centre = shp.Point(-161, -189)
            pad = centre.buffer(34, quad_segs=26).difference(centre.buffer(19, quad_segs=22))
            practice = training.union(pad).difference(shp.LineString(line[:, :2]).buffer(32))
            cover.add("practice", practice.simplify(0.18), 6)
            cover.add("apron", pad, 5)
            cover.add("paint", practice.boundary.buffer(0.145, quad_segs=2), 7)

        edges = []
        for buffer in (-1.2, 0, 1.6, 4.6):
            outline = shp.segmentize(coast.buffer(buffer, quad_segs=3), 3.2)
            for part in shp.get_parts(outline):
                for ring in (part.exterior, *part.interiors):
                    edges.append(np.array(ring.coords))
    extent = 4200 if extra else 2100
    if dunes:
        # Keep ridges and hollows between the two loops. Give the mapped
        # shoreline further west enough vertices to meet the water cleanly.
        edges.append(np.mgrid[-175:1060:5, -610:609:5].reshape(2, -1).T)
        shoreline = np.arange(-2520, 2620, 12)
        for r in (-16, 0, 8, 33, 77, 126):
            edges.append(np.column_stack([dunes.coast(shoreline) + r, shoreline]))
    if key == "Madrid":
        edges.extend(district.deck_edges())
    samples = np.vstack([near, grid(400, 17), grid(extent, 85), *edges])
    if extra:
        xy, faces = cover.mesh(samples)
    else:
        xy = np.unique(samples.round(3), axis=0)
        faces = Delaunay(xy).simplices
    h, d, i = terrain(xy)
    if key in ("Sepang", "Austin", "Mexico", "Interlagos", "Lusail", "AbuDhabi", "Bahrain", "Jeddah", "Imola"):
        district.cut_terraces(xy, h)
    if extra and not ponds:
        bank = coast.boundary
        if "waters" in extra:
            vicinity = np.zeros(len(xy), dtype=bool)
            near_bank, _ = shp.STRtree(shp.get_parts(bank)).query(
                shp.points(xy), predicate="dwithin", distance=1.6
            )
            vicinity[near_bank] = d[near_bank] > 12
        else:
            vicinity = (xy[:, 0] > -510) & (xy[:, 0] < 880) & (xy[:, 1] > -1270) & (xy[:, 1] < 415)
        gap = shp.distance(shp.points(xy[vicinity]), bank)
        wet = shp.contains_xy(coast, *xy[vicinity].T)
        h[vicinity] = np.where(gap < 1.5, -0.92 + np.where(wet, -1, 1) * gap * 0.66, h[vicinity])
    field = np.where(d < 20, 0, np.where(d < 150, 1, 2))
    if extra:
        field = np.where(d < 35, 0, np.where(d < 400, 1, 2))
    result = dict(
        line=line.round(4).tolist(),
        ground=np.c_[xy, h].round(3).tolist(),
        faces=faces[:, ::-1].tolist(),
        field=field[faces].max(1).tolist(),
    )
    panorama = extract.with_name(key + "-relief.json.gz")
    if panorama.exists():
        with gzip.open(panorama) as stream:
            result["relief"] = json.load(stream)
        result["relief"]["datum"] = round(float(datum), 2)
        result["relief"]["eye"] = round(float(np.median(line[:, 2])), 2)
    if ponds:
        result["ponds"] = ponds.faces
    if extra:
        result["field"] = cover.apply(xy, faces, field[faces].max(1)).tolist()
        result["surfaces"] = list(cover.regions)
    if district:
        district.populate(result, cover, coast)
        if "year" in data:
            result["year"] = data["year"]
    if dunes:
        from dutch_coast import margins

        result["margins"] = margins(line, extra)
        result["banking"] = np.vstack([dunes.bank, dunes.pit_bank]).tolist()
        dunes.surface(result, line, xy, faces)
        result["clumps"] = dunes.plants(np.random.default_rng(26), line, coast)
    if key == "Spielberg":
        result["margins"] = spielberg(line, extra)
        trunks = np.array(cover.woodland(line, seed=19)).reshape(-1, 2)
        result["woodland"] = trunks[~shp.contains_xy(coast, *trunks.T)].tolist()
    if key == "Silverstone":
        result["margins"] = margins(line, extra)
        result["woodland"] = cover.woodland(line, seed=2, reach=700, spacing=9.4)
    if key in ("Spa", "Hungaroring"):
        result["margins"] = hillside.margins(line, extra)
    if key == "Hungaroring":
        trees = np.asarray(cover.woodland(line, seed=4, near=202, reach=892, spacing=8.4)).reshape(-1, 2)
        result["woodland"] = trees[~shp.contains_xy(coast, *trees.T)].tolist()
    if key == "Spa":
        trees = np.asarray(cover.woodland(line, seed=7, near=272, reach=1030, spacing=8.45)).reshape(-1, 2)
        result["woodland"] = trees[~shp.contains_xy(coast, *trees.T)].tolist()
        result["endurance"] = extra["endurance"]
    if "pit" in data:
        lane = data["pit"]
        if key == "Shanghai":
            # The first off-track fix at T16 reverses 8 metres. Join the
            # pavement to the incoming tangent before it diverges. This is
            # geometry only and never changes a driver's recorded positions.
            if len(lane) < 8 or np.linalg.norm(np.array(lane[6][:2]) - [658.1, -155.7]) > 1:
                raise ValueError("Recheck the Shanghai pit-entry survey")
            lane = [line[5034].tolist(), line[5044].tolist(), *lane[6:]]
        if key == "Suzuka":
            # The attachment to the nearest station points backwards for
            # twelve metres. Start the apron upstream of the first pit fix.
            if len(lane) < 9 or np.linalg.norm(np.array(lane[6][:2]) - [-310.62, -291.90]) > 1:
                raise ValueError("Recheck Suzuka pit entry")
            # The exit stops four metres from the racing line. Complete
            # the paved taper at the next point along that line.
            fork = line[5518] + [-0.31, 2.61, 0]
            lane = [line[5509].tolist(), fork.tolist(), *lane[6:], line[512].tolist()]
        if key == "Miami":
            # Follow the entry tangent at T18. The closest-station join
            # initially runs backwards, away from the pit speed line.
            if len(lane) < 8 or np.linalg.norm(np.array(lane[6][:2]) - [-356.92, -90.59]) > 1:
                raise ValueError("Recheck Miami pit entry")
            lane = [line[5035].tolist(), *lane[6:-1], line[464].tolist()]
        if key == "Montreal":
            # At the box the fixes retrace seven metres before continuing
            # along the same concrete. Span that dwell in the road mesh so
            # its tangent cannot reverse under a stopped or passing car.
            if len(lane) < 216 or np.linalg.norm(np.array(lane[209][:2]) - [45.14, 146.22]) > 0.1:
                raise ValueError("Recheck the Montréal service road")
            lane = [line[3808].tolist(), *lane[1:205], *lane[213:-1], line[279].tolist()]
        if key == "Barcelona":
            # The recorded pit spline starts with a backwards hook at New
            # Holland and retraces three metres at the box. Continue the
            # entrance along the turn and bridge the stationary retrace.
            if len(lane) != 417 or np.linalg.norm(np.array(lane[256][:2]) - [-63.88, 76.25]) > 0.1:
                raise ValueError("Recheck the Barcelona service road")
            lane = [line[4241].tolist(), line[4247].tolist(), *lane[7:254], *lane[261:-1], line[504].tolist()]
        if district or key in ("Spielberg", "Silverstone", "Spa", "Hungaroring", "Zandvoort"):
            result["pit"] = service.tolist()
        else:
            result["pit"] = service_road(lane, line, pin_ends=key in ("Suzuka", "Miami", "Montreal", "Barcelona"))
        result["turns"] = schedule(source.parent, line, data)
    if "variant" in data:
        from reference import second_survey

        result["variant"] = second_survey(line, data["variant"], result["turns"])
    center = shp.LineString(line[:, :2])
    houses = []
    shapes = (
        extra["buildings"] if extra else ((idx, height, p) for idx, (height, p) in enumerate(data["buildings"]))
    )
    for idx, height, f in shapes:
        if not extra and key == "Miami" and idx in (0, 1):
            continue
        poly = shp.Polygon(np.reshape(f, (-1, 2))).buffer(0)
        if key in ("Baku", "Singapore", "LasVegas"):
            poly = district.setback(poly)
        if poly.geom_type != "Polygon" or poly.area < 32 or (key not in ("Baku", "Singapore", "LasVegas") and poly.distance(center) < 10):
            continue
        if valley and shp.intersects(coast, poly):
            continue
        poly = shp.orient_polygons(poly, exterior_cw=True)
        pts = np.array(poly.exterior.coords)[:-1]
        h, d, i = terrain(pts)
        houses.append([idx, round(float(np.median(h)), 2), height, round(float(d.min())), pts.tolist()])
    if key == "Interlagos":
        result["crowns"] = district.roofline(houses, result["crowns"])
    if key == "LasVegas":
        district.roofs(houses)
    result["houses"] = houses
    pts = np.reshape(data["trees"], (-1, 2))
    if extra:
        pts = cover.planting(extra, pts)
    h, d, i = terrain(pts)
    dry = ~shp.contains_xy(coast, *pts.T) if valley else h >= 0
    result["trees"] = np.c_[pts, h][(d > 14) & dry].round(2).tolist()
    if extra and "water" in extra:
        result["shores"] = extra["water"]
    if extra and "structures" in extra:
        result["structures"] = extra["structures"]
    if extra and "spans" in extra:
        result["spans"] = extra["spans"]
        result["fields"] = extra["pitches"]

    result["roads"] = []
    for width, f in [] if extra else data["roads"]:
        route = shp.segmentize(shp.LineString(np.reshape(f, (-1, 2))), 7)
        pts = np.array(route.coords)
        h, d, i = terrain(pts)
        result["roads"].append([width, np.c_[pts, h, d].round(2).tolist()])
    (source.parent / "land.json").write_text(json.dumps(result, separators=(",", ":")))
    print(key, len(houses), "buildings,", len(faces), "triangles")


if __name__ == "__main__":
    output = Path(__file__).resolve().parent / "output"
    if len(sys.argv) > 1:
        prepare(output / sys.argv[1] / "survey.json")
    else:
        for src in output.glob("*/survey.json"):
            prepare(src)
