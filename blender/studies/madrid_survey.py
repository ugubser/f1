"""IFEMA Madrid and Valdebebas. Local coordinates in metres east and south."""

from pathlib import Path
import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree
from scipy.interpolate import PchipInterpolator

if __package__:
    from .margins import normals
    from .reference import match_merges, service_road
else:
    from margins import normals
    from reference import match_merges, service_road


def ease(t):
    x = np.clip(t, 0, 1)
    return x * x * (3 - 2 * x)


def banking(n):
    """The high side of the right-handed bowl is on the driver's left."""
    if n != 5342:
        raise ValueError("Recheck Madrid lap registration")
    k = np.arange(n)
    # The venue quotes a 550 m curve and a 24% maximum slope. Ease the
    # entries across the photos' transitions from Qatar to MSC and Santander.
    grade = -0.24 * ease((k - 2372) / 116) * ease((2922 - k) / 122)
    return np.column_stack([grade, np.zeros(n)]).round(6)


def pit_road(line, samples):
    """Tsunoda's race stop. Pit out passes north of both opening bends."""
    fixes = np.array(samples)[:, :2]
    if (
        len(line) != 5342
        or fixes.shape != (474, 2)
        or np.linalg.norm(fixes[97] - [237.95, -50.62]) > 0.25
        or np.linalg.norm(fixes[102] - fixes[97]) < 8
    ):
        raise ValueError("Recheck Madrid service road and box")
    # Bridge a nine-metre retrace in the stationary fixes. Only the
    # pavement uses this path. Recorded stops retain all their samples.
    join = np.vstack([line[5107, :2], fixes[1:94], fixes[112:-1], line[762, :2]])
    lane = np.asarray(service_road(join, line, pin_ends=True))
    j = np.arange(len(lane))
    xy = gaussian_filter1d(lane[:, :2], 2.55, axis=0, mode="nearest")
    lane[:, :2] += ease(np.minimum(j, j[-1] - j) / 10)[:, None] * (xy - lane[:, :2])
    # A nearest-station lookup alone drops the fast lane to T2's lower
    # elevation where the two routes are separated by a plaza.
    h = np.interp(
        j,
        [0, 50, 603, 731, 787, 825, 881, j[-1]],
        [line[5107, 2], 1.485, 1.49, 1.44, 1.45, 1.86, 2.73, line[762, 2]],
    )
    lane[:, 2] = gaussian_filter1d(h, 6.3, mode="nearest")
    return match_merges(line, lane, (j < 558) | (j > 757), inner=9.4, outer=11.8).round(4)


def walls(line, pit):
    # The edge of the circuit is mostly a close concrete wall. On the
    # outside of several turns the barrier continues down an escape road.
    # fmt: off
    spans = {
        -1: [
            (0,8.26),(160,8.3),(260,9.22),(361,11.76),(381,9.34),
            (407,8.46),(434,12.56),(455,18.04),(475,15.17),(525,10.2),(593,8.25),
            (698,7.69),(1100,7.56),(1300,8.29),(1430,7.1),(1488,7.42),(1512,9.14),
            (1557,7.34),(1612,7.26),(1730,7.9),(1814,7.82),(1854,8.75),(1915,7.7),
            (2060,7.29),(2164,9.11),(2192,9.56),(2260,7.7),(2330,7.38),
            (2460,8.9),(2630,9.2),(2790,9.34),(3034,7.46),(3220,7.53),
            (3247,7.95),(3310,9.3),(3382,13.5),(3410,15.5),(3448,17.7),(3540,11.15),
            (3609,7.31),(3687,7.12),(3790,7.62),(3884,8.68),(3917,10.2),
            (3946,12.53),(3993,7.36),(4138,7.12),(4217,9.58),(4310,8.54),
            (4359,9.29),(4407,7.25),(4541,7.2),(4680,7.12),(4694,7.38),
            (4744,7.85),(4806,7.34),(4845,7.28),(4892,7.65),(5021,7.42),
            (5132,7.22),(5152,8.38),(5168,8.61),(5250,7.48),
        ],
        1: [
            (0,8.06),(369,7.4),(394,8.71),(405,10.55),(426,10.1),(454,7.41),
            (496,8.31),(561,8.72),(599,9.68),(620,9.13),(633,8.36),(667,13.32),
            (711,10.94),(762,8.76),(864,7.49),(1300,7.76),(1437,7.22),
            (1485,12.39),(1505,8.1),(1519,7.28),(1583,7.18),(1640,7.52),
            (1760,7.21),(1815,7.1),(1850,7.28),(1914,10.3),(1940,12.4),(2010,7.48),
            (2192,7.76),(2290,9.21),(2332,10.28),(2420,9.19),(2630,9.31),(2822,9.29),
            (2959,8.75),(3144,7.21),(3190,7.54),(3239,13.56),(3265,13.11),(3301,7.82),
            (3392,7.24),(3520,7.47),(3670,8.1),(3780,7.25),(3847,7.2),(3913,7.42),
            (3959,7.7),(4027,7.1),(4120,7.48),(4158,11.03),(4197,10.46),(4263,7.65),
            (4358,7.26),(4522,7.35),(4619,7.94),(4660,8.88),(4695,9.59),
            (4732,7.56),(4845,7.25),(4908,8.12),(4945,7.27),(5023,7.27),
            (5107,8.96),(5131,11.45),(5146,13.96),(5159,10.99),(5178,8.62),
        ],
    }
    # fmt: on
    station = np.arange(len(line))
    result = {}
    for side, knots in spans.items():
        w = np.interp(station, *zip(*knots), period=len(line))
        if side == 1:
            # Pit out remains straight as the main straight moves 4.5 m
            # towards it. Allow for the changing room on both sides.
            ids = np.r_[5178 : len(line), 0:395]
            gap = cKDTree(pit[:, :2]).query(line[ids, :2])[0]
            w[ids] = np.clip(gap - 2.28, 5.49, 8.42)
        result[str(side)] = dict(wall=gaussian_filter1d(w, 3.0, mode="wrap").round(3).tolist())
    return result


def service_arc(roads, flyovers):
    """Only the surviving half of the roundabout can carry access traffic."""
    landing = np.asarray(flyovers[3][1][-1])
    arcs = [
        np.array(p)
        for w, p in roads
        if w == 6 and np.linalg.norm(np.asarray(p) - landing[:2], axis=1).min() < 0.03
    ]
    if len(arcs) != 1 or np.linalg.norm(arcs[0][-1] - [-640.06, -907.35]) > 0.2:
        raise ValueError("Recheck the roundabout at Calle de Francisco Umbral")
    arc = arcs[0]
    dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(arc, axis=0), axis=1))]
    xy = PchipInterpolator(dist, arc)(np.linspace(0, dist[-1], 49))
    return np.c_[xy, np.full(len(xy), landing[2] + 0.018)].round(3).tolist()


def motorway(ways, elevation):
    """Height of the deck is reconstructed. Horizontal curves come from the map."""
    segments = dict(ways)
    curves = [
        (3, [246354193]),
        (3, [131504895, 246354190, 246354184]),
        (2, [34049837, 1084407615, 34049818, 87096570]),
        (2, [247062537, 247062532, 458703213, 87096575]),
        (2, [51166270]),
    ]
    chords = []
    for lanes, route in curves:
        points = []
        for key in route:
            way = segments[key]
            if points and np.linalg.norm(np.subtract(points[-1], way[0])) > 0.4:
                raise ValueError("Recheck the M-11 access ramps")
            points.extend(way[1:] if points else way)
        xyz = np.asarray(points)
        dist = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xyz, axis=0), axis=1))]
        xy = PchipInterpolator(dist, xyz)(np.linspace(0, dist[-1], round(dist[-1] / 3) + 1))
        x, y = xy.T
        profile = np.interp(
            x, [-900, -725, -620, -437, -241, -114, 245], [28, 23.8, 22.4, 17.5, 12.8, 11.4, 8.5]
        )
        if 34049818 in route:
            # The slip road climbs over the carriageways near the tunnel.
            profile += 6.65 * ease((x + 331) / 155) * ease((y + 988) / 115)
        if 51166270 in route:
            profile -= 0.27 * ease((x + 269) / 43)
        # Seat the approach ends in the measured road outside the deck.
        edge = ease((x + 878) / 116) * ease((294 - x) / 254) * ease((y + 1025) / 136)
        if 87096575 in route:
            # The separate Avenida de Alejandro de la Sota link descends
            # to the service roundabout, eight metres below the M-11.
            edge = ease((x + 614) / 215) * ease((237 - x) / 302)
        terrain = elevation(xy)
        z = terrain + 0.08 + (profile - terrain) * edge
        # The ground survey includes drainage cuttings underneath roads.
        # Span them with a grade-limited envelope, preserving soffit clearance.
        distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(xy, axis=0), axis=1))]
        bound = (0.074 if lanes == 3 else 0.095) * distance
        z = gaussian_filter1d(z, 1.6)
        z = np.maximum.accumulate(z + bound) - bound
        z = np.maximum.accumulate((z - bound)[::-1])[::-1] + bound
        path = np.c_[xy, gaussian_filter1d(z, 1.2, mode="nearest")]
        if 87096575 in route:
            # A flat throat avoids crossfall through the two circulating lanes.
            path[-5:, 2] = path[-1, 2]
        chords.append([lanes, path.round(3).tolist()])
    return chords


class Madrid:
    radius = 55
    datum = 671.0

    def __init__(self, line, samples, data):
        self.line = line
        self.right = normals(line)
        self.bank = banking(len(line))
        self.pit = pit_road(line, samples)
        with np.load(Path(__file__).with_name("maps") / "Madrid-height.npz") as grid:
            self.origin = grid["origin"]
            self.step = float(grid["step"])
            self.dem = grid["decimetres"] * 0.1 - self.datum

        self.decks = motorway(data["motorway"], self.elevation)
        self.arc = service_arc(data["roads"], self.decks)
        self.decks_xy = []
        for _, points in self.decks + [(2, self.arc)]:
            section = np.asarray(points)
            self.decks_xy.append((cKDTree(section[:, :2]), section[:, 2]))

    def elevation(self, xy):
        return map_coordinates(self.dem, (xy - self.origin).T[::-1] / self.step, order=1, mode="nearest")

    def terrain(self, xy, d, i):
        x, y = xy.T
        raw = self.elevation(xy)
        # The national grid predates the fairground extension. Seat the
        # paddock on one slab and taper the new earthworks back to the city.
        u = -0.9864 * (x - 211.39) + 0.1644 * (y + 33.86)
        v = -0.1644 * (x - 211.39) - 0.9864 * (y + 33.86)
        pad = ease((428 - abs(u - 187)) / 32) * ease((386 - abs(v - 305)) / 47)
        raw += (1.02 - raw) * pad
        # Two cuts beneath the M-11 and the new climb to the crest.
        radius = np.sum((xy - self.line[i, :2]) * self.right[i], axis=1)
        centre = self.line[i, 2] + self.bank[i, 0] * np.clip(radius, -8.2, 8.2)
        top = centre - 0.52
        steep = ((i > 1510) & (i < 1710)) | ((i > 3944) & (i < 4110))
        transition = np.where(steep, 17, np.where((i > 1750) & (i < 3930), 48, 35))
        h = top + (raw - top) * ease((d - 13) / transition)
        # The airport ramp flies over two lanes at a different level.
        # Clearance must hold for *each* deck even beside another one.
        for surface, height in self.decks_xy:
            away, at = surface.query(xy)
            h = np.minimum(h, height[at] - 0.67 + np.maximum(away - 9.5, 0) * 0.41)
        return h

    def deck_edges(self):
        # The general 17 m terrain grid can cut diagonally through the
        # verge between two levels. Insert both edges of each road.
        for count, path in self.decks + [(2, self.arc)]:
            xy = np.asarray(path)[:, :2]
            normal = np.gradient(xy, axis=0)[:, ::-1] * [1, -1]
            normal /= np.linalg.norm(normal, axis=1)[:, None]
            for offset in (-1, 0, 1):
                yield xy + offset * (1.77 * count + 1.6) * normal

    def infield(self, cover):
        # The two sides of the M-11 have completely different surfaces.
        north = shp.Polygon(
            [
                (-824, -930),
                (-801, -1694),
                (-565, -1933),
                (-292, -1830),
                (-266, -1357),
                (-164, -889),
                (-322, -816),
            ]
        )
        apron = shp.Polygon([(-755, -643), (114, -712), (479, -60), (-312, 179), (-691, -346)])
        decks = shp.union_all(
            [shp.LineString(np.asarray(p)[:, :2]).buffer(9.3, quad_segs=3) for _, p in self.decks]
        )
        cover.add("practice", decks, 6)
        cover.add("dirt", north, 8)
        cover.add("apron", apron, 9)
        cover.add("concrete", shp.Polygon([(-324, 49), (-263, -152), (102, -202), (147, -42)]), 8)
        cover.add("lawn", shp.Point(-299, 69).buffer(17), 2)
        cover.add("lawn", shp.Point(-563, -1575).buffer(80), 6)
        cover.add("runway", shp.LineString(self.pit[:, :2]).buffer(4.7, quad_segs=4), 7)

    def populate(self, result, cover, coast):
        result["motorway"] = self.decks
        result["west_access"] = self.arc
        result["margins"] = walls(self.line, self.pit)
        result["banking"] = np.vstack((self.bank, np.zeros((len(self.pit), 2)))).tolist()
