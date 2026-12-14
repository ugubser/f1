"""Yas Island in local metres. Positive Y points south, positive offsets to the right."""

import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

if __package__:
    from .abudhabi_island import canopy, hill_mark, rides
    from .margins import cross_sections, fairing, follow_wall, normals
    from .reference import match_merges, service_road
    from .relief import cut_terraces
else:
    from abudhabi_island import canopy, hill_mark, rides
    from margins import cross_sections, fairing, follow_wall, normals
    from reference import match_merges, service_road
    from relief import cut_terraces


def ease(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def pit_road(line, samples, data):
    """Separate the lower deck from the racing surface at the T1 crossover."""
    entry, tunnel, exit_lane = (np.array(data["service"][str(i)]) for i in (176695254, 176695255, 176695253))
    fixes = np.asarray(samples)[:, :2]
    if (
        len(line) != 5233
        or fixes.shape != (310, 2)
        or len(entry) != 20
        or len(exit_lane) != 26
        or np.linalg.norm(tunnel[-1] - [252.73, -72.08]) > 0.5
        or np.linalg.norm(fixes[-1] - [265.86, -62.56]) > 0.5
    ):
        raise ValueError("Recheck Yas Marina pit attachments")
    # The source lane starts on the far side of the last corner and runs
    # backwards for 13 m. Use the GP branch up to the first useful sample.
    k = np.arange(4884, 4931, 4)
    fork = line[k, :2] + (7.45 * ease((k - k[0]) / 54))[:, None] * normals(line)[k]
    # It then stops *under* T1. Re-register the mapped return at fixes
    # from car 1 at 44:50, to follow the inside of T2 up to the T3 merge.
    return_leg = exit_lane.copy()
    north = -exit_lane[:, 1]
    return_leg[:, 0] += np.interp(north, [72, 167, 230, 274, 339, 368], [3.5, 4.5, 2.3, 2.7, 3.4, 5.9])
    return_leg[:, 1] -= np.interp(north, [72, 84, 225, 258, 277, 335, 368], [1.8, 1.0, 0.85, 2.6, 4.4, 5, 4])
    plan = np.vstack([fork, entry[1:13], fixes[12:], return_leg[:23], line[803:822:4, :2]])
    lane = np.asarray(service_road(plan, line, pin_ends=True))
    j = np.arange(len(lane))
    weight = ease(np.minimum(j, j[-1] - j) / 20)[:, None]
    lane[:, :2] += weight * (gaussian_filter1d(lane[:, :2], 3.25, axis=0) - lane[:, :2])
    cross = np.linalg.norm(lane[:, :2] - line[384, :2], axis=1).argmin()
    # The racing feed has no usable tunnel Z. Estimate a lowered deck,
    # easing down before the left, and back uphill after the portal.
    x = j - cross
    lane[:, 2] = gaussian_filter1d(lane[:, 2], 9, mode="nearest")
    lower = ease((x + 174) / 80) * ease((157 - x) / 118)
    lane[:, 2] += (-4.76 - lane[:, 2]) * lower
    lane = match_merges(line, lane, (x < -174) | (x > 249), inner=10.8, outer=15)
    return lane.round(4)


def margins(line, data):
    """First wall on each side, with separate returns around the club circuits."""
    profiles = cross_sections(line, {"barriers": data["barriers"], "traps": []})
    # Fill the open gates and staff lanes. In the north the karting and
    # drag strip fences are further from the track than the race wall.
    guides = {
        -1: [
            [
                (291, 14),
                (351, 10.8),
                (367, 9.5),
                (380, 9.1),
                (403, 9.4),
                (500, 10.35),
                (572, 10),
                (616, 9.6),
                (637, 9.9),
                (673, 10.2),
                (690, 11.2),
                (703, 12.5),
                (720, 17),
                (762, 19.1),
            ],
            [
                (829, 32),
                (915, 40),
                (955, 38),
                (1017, 27),
                (1050, 24),
                (1141, 14),
                (1283, 10.3),
                (1340, 11.5),
                (1380, 13),
                (1405, 13),
                (1430, 13),
                (1473, 12),
            ],
            [
                (1590, 10),
                (1620, 11),
                (1670, 13),
                (1750, 14),
                (1844, 13),
                (1894, 11),
                (1954, 12),
                (2009, 13),
                (2070, 9.75),
                (2175, 9.55),
                (2220, 9.6),
                (2258, 15.5),
            ],
            [(2683, 19), (2730, 18), (2777, 19), (2820, 14)],
            [(4800, 17.6), (4836, 33), (4862, 35.3), (4880, 34), (4920, 28), (4956, 31)],
        ],
        1: [
            [
                (0, 9.23),
                (193, 8.55),
                (313, 8.31),
                (322, 8.45),
                (340, 14.5),
                (368, 39.2),
                (394, 35),
                (410, 29),
                (443, 23),
            ],
            [
                (868, 11.3),
                (914, 10.6),
                (968, 13.8),
                (1017, 18.4),
                (1060, 15.4),
                (1160, 11.8),
                (1225, 11.4),
                (1290, 9.6),
                (1327, 9.9),
                (1356, 13.21),
                (1368, 18.5),
                (1380, 23.4),
                (1393, 33.5),
                (1406, 65.8),
                (1415, 57),
                (1427, 29.7),
                (1440, 20.8),
                (1467, 13.6),
                (1498, 14.8),
            ],
            [
                (2275, 10),
                (2380, 9.7),
                (2520, 9.9),
                (2575, 14),
                (2595, 19),
                (2615, 31.7),
                (2638, 42),
                (2658, 41),
                (2690, 38),
                (2720, 29),
                (2746, 18.6),
                (2773, 13),
            ],
            [(2876, 29), (2914, 27), (2975, 23), (3110, 21.9), (3195, 23), (3238, 20)],
            [
                (4200, 11.6),
                (4296, 10),
                (4320, 11.8),
                (4375, 10.2),
                (4402, 10.4),
                (4423, 12.5),
                (4455, 10.24),
                (4490, 9.3),
                (4510, 10.8),
                (4536, 17),
                (4570, 11.4),
            ],
            [(4880, 12.4), (4920, 17), (4950, 17.5), (5008, 14.5), (5048, 26), (5090, 28.4), (5130, 27.3)],
            [(5131, 9.6), (5232, 9.23)],
        ],
    }
    for side, profile in profiles.items():
        offsets = np.array(profile["wall"])
        for anchors in guides[side]:
            k, v = np.array(anchors).T
            j = np.arange(int(k[0]), int(k[-1]) + 1)
            offsets[j] = np.interp(j, k, v)
        wall = fairing(offsets, 21, minimum=8.95, sigma=4.25)
        if side == 1:
            wall[:321] = offsets[:321]
            wall[5110:] = offsets[5110:]
        profile["wall"] = wall.round(2).tolist()
    # Follow the outside of the north bowl, the west stand return and
    # inner wall of the bank after the long straight independently of
    # the racing line where consecutive normals double back on themselves.
    for side, spans in {
        -1: [(1383, 1429, []), (2658, 2704, []), (4397, 4453, [])],
        1: [
            (598, 667, [(221, -334), (198, -349)]),
            (
                1354,
                1456,
                [(41, -968), (31, -1008), (21, -1021), (4, -1029), (-14, -1025), (-26, -1012), (-43, -968)],
            ),
            (2628, 2714, [(-368, 217), (-344, 230)]),
        ],
    }.items():
        profile = profiles[side]
        edge = line[:, :2] + side * np.array(profile["wall"])[:, None] * normals(line)
        course = {}
        for start, stop, anchors in spans:
            course.update(follow_wall(edge, start, stop, anchors))
        profile["course"] = course
    return profiles


class YasMarina:
    datum = 4
    radius = 108

    def __init__(self, line, samples, data):
        self.line, self.data = line, data
        self.crest = cKDTree(line[630:1021, :2])
        self.pit = pit_road(line, samples, data)
        self.margins = margins(line, data)

    def terrain(self, xy, d, i):
        x, y = xy.T
        # Low reclaimed quays, two graded rises at the north end and
        # spectator embankments along the two straights.
        grade = self.line[i, 2] - 0.49
        hill = 5.6 * np.exp(-(((x - 96) / 195) ** 2) - ((y + 489) / 242) ** 2)
        north = 3.3 * ease((-y - 509) / 287) * ease((460 - abs(x)) / 186)
        shore = 0.62 + hill + north
        h = grade + (shore - grade) * ease((d - 35) / 98)
        h += 3.6 * np.exp(-(((x + 175) / 44) ** 2) - ((y + 606) / 121) ** 2) * ease((d - 18) / 23)
        # Level the two long foundations flanking the start/finish straight.
        across = 0.138 * x + 0.99 * y
        terrace = ease((262 - abs(x - 23)) / 59) * ease((160 - abs(across)) / 62)
        h += (0.0 - h) * terrace * ease((d - 12) / 9)
        # Spectators above the western edge of T3. Keep the climb
        # outside the paved shoulders and away from the pit return.
        rise = ease((x + 166) / 83) * ease((y + 542) / 53) * ease((-y - 258) / 57) * ease((134 - x) / 66)
        lawn = rise > 0
        dist, at = self.crest.query(xy[lawn])
        bank = self.line[at + 630, :2]
        left = (bank[:, 0] - x[lawn]) + (y[lawn] - bank[:, 1])
        rise[lawn] *= ease((dist - 38) / 32) * ease(left / 26)
        return h + (15.9 - h) * rise

    def cut_terraces(self, xy, h):
        cut_terraces(self.line, self.margins, np.zeros((len(self.line), 2)), xy, h)

    def infield(self, cover):
        axis = shp.LineString(self.line[:, :2])
        hill = shp.Polygon(
            [
                (-157, -379),
                (-150, -446),
                (-123, -517),
                (-56, -500),
                (-23, -490),
                (49, -347),
                (122, -296),
                (104, -269),
                (16, -249),
                (-79, -292),
            ]
        )
        cover.add("lawn", hill.difference(axis.buffer(24)), 4)
        cover.add("paint", hill_mark(), 1.38)
        lanes = [shp.LineString(p).buffer(5.25) for _, p in self.data["short"]]
        cover.add("practice", shp.union_all(lanes).difference(axis.buffer(9)), 4)
        kart = [shp.LineString(p).buffer(3.8) for p in self.data["karting"]]
        cover.add("kart", shp.union_all(kart), 5)
        apron = shp.Polygon([(-223, 0), (227, -45), (266, 148), (-206, 211)])
        plaza = shp.Polygon([(-225, 2), (-200, -100), (267, -195), (261, -48)])
        cover.add("apron", apron.difference(axis.buffer(11)), 6)
        cover.add("concrete", plaza.difference(axis.buffer(14)), 6)
        traps = shp.union_all([shp.Polygon(c).buffer(0) for c in self.data["traps"]])
        cover.add("sand", traps, 6)

    def populate(self, result, cover, coast):
        result["canopy"] = canopy(self.data)
        result["rides"] = rides(self.data)
        result["margins"] = self.margins
        result["moorings"] = moorings(self.data, coast)
        result["pier_decks"] = [
            shp.get_coordinates(triangle)[:3].round(3).tolist()
            for dock in self.data["piers"]
            for triangle in shp.get_parts(shp.constrained_delaunay_triangles(shp.Polygon(dock)))
        ]
        waterfront = shp.intersection(coast.boundary, shp.box(-80, 45, 446, 581))
        result["quays"] = [shp.get_coordinates(r).tolist() for r in shp.get_parts(waterfront)]
        for key in ("karting", "landmarks", "piers"):
            result[key] = self.data[key]
        result["boulevards"] = [row for row in self.data["roads"] if row[0] >= 6.7]
        # A full-width ocean plane would cut directly through the tunnel.
        # Triangulate the actual water, preserving both island rings.
        result["ponds"] = [
            [-0.92, shp.get_coordinates(triangle)[:3].round(3).tolist()]
            for triangle in shp.get_parts(shp.constrained_delaunay_triangles(coast))
        ]


def berth_outline(stern, direction, length):
    """Conservative rectangular clearance for the flybridge, rails and mooring gear."""
    u = np.asarray(direction)
    w = np.array([-u[1], u[0]]) * (0.122 * length + 0.36)
    p = np.asarray(stern) - 0.029 * length * u
    q = np.asarray(stern) + (length + 0.59) * u
    return shp.Polygon([p - w, p + w, q + w, q - w])


def moorings(data, coast):
    """Lay out individual boats against the pier edges where the entire hull will fit."""
    docks = [shp.Polygon(c) for c in data["piers"]]
    wing = shp.Polygon(data["landmarks"]["520940413"]).buffer(8)
    allowed = coast.difference(shp.union_all([*docks, wing]))
    shp.prepare(allowed)
    candidates = []
    for p in docks:
        edge = np.array(p.simplify(0.35).exterior.coords)
        for a, b in zip(edge, edge[1:]):
            span = np.linalg.norm(b - a)
            if span < 11:
                continue
            u = (b - a) / span
            for sign in (-1, 1):
                v = sign * np.array([-u[1], u[0]])
                # The finger piers are much closer together than the
                # long outer breakwater. Try both side-on and stern-in.
                for d in np.arange(3.5, span - 1.5, 4.6):
                    for length in (49, 42, 35, 29, 23, 17):
                        for angle in (0, 1, -1):
                            axis = angle * u if angle else v
                            origin = a + u * d + v * (2.17 if not angle else 0.122 * length + 1.12)
                            hull = berth_outline(origin, axis, length)
                            if shp.contains(allowed, hull):
                                candidates.append((length, origin, axis, hull))
    rng = np.random.default_rng(37)
    scores = [length**0.19 * rng.uniform(0.1, 1.24) for length, *_ in candidates]
    fleet, occupied = [], []
    for k in np.argsort(scores)[::-1]:
        length, p, u, hull = candidates[k]
        if len(fleet) >= 102:
            break
        if any(q.intersects(hull) for q in occupied):
            continue
        occupied.append(hull)
        fleet.append([*p.round(3), *u.round(6), length])
    return fleet
