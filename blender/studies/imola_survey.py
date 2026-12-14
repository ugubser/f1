"""Imola, the Santerno floodplain and the foothills above the circuit."""

from pathlib import Path

import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree

if __package__:
    from .margins import measured_margins, normals, passing
    from .reference import match_merges, service_road
    from .relief import Ponds, cut_terraces
else:
    from margins import measured_margins, normals, passing
    from reference import match_merges, service_road
    from relief import Ponds, cut_terraces


def ease(x):
    u = np.clip(x, 0, 1)
    return u * u * (3 - 2 * u)


def pavement(stripes):
    """Retain the asymmetry and width of the two measured white lines.

    The 2024 fixes leave the right-hand stripe by up to 2.2 m above Tosa.
    Slide those sections of pavement far enough to support the car. Keep
    the recorded coordinates, the painted width and an asymmetric passing
    envelope. Account for the 2025 line further left on the climb to Alta.
    """
    k = np.arange(len(stripes))
    width = np.clip(stripes[:, 1] - stripes[:, 0], 9.65, 15.9)
    minimum = 2.31 + 1.95 * ease((k - 3050) / 82) * ease((3370 - k) / 55)
    # A full standing grid extends beyond the timing gate. The diagonal
    # access for the motorcycle chicane crosses the left stripe before T1.
    grid = ease((k - 4760) / 65) + ease((238 - k) / 64)
    left = np.clip(
        width * 0.5 - stripes.mean(axis=1), minimum + 2.55 * grid, width - 2.31
    )
    edges = np.column_stack([left, width - left])
    return gaussian_filter1d(edges, 6, axis=0, mode="wrap").round(3)


def measure_deck(line, profile, datum):
    """Retain the bridge deck at Via Fratelli Rosselli and the fall at Piratella."""
    k = np.arange(len(line))
    h = profile[:, 10] - datum
    # The bare-earth returns at the underpass belong to the road below.
    bridge = (k >= 653) & (k <= 681)
    if np.any(np.abs(h[~bridge] - line[~bridge, 2]) > 0.75):
        raise ValueError("Check the Imola elevation datum")
    h[bridge] = line[bridge, 2]
    line[:, 2] = gaussian_filter1d(h, 6.1, mode="wrap")
    # The across-track samples are half a metre apart. Use the median of
    # four chords to reduce the effects of single returns on the kerbs.
    slope = np.median(
        [(profile[:, 10 + j] - profile[:, 10 - j]) / j for j in (3, 4, 5, 6)], axis=0
    )
    slope[bridge] = np.interp(k[bridge], k[~bridge], slope[~bridge])
    slope = gaussian_filter1d(np.clip(slope, -0.059, 0.068), 9, mode="wrap")
    # Use common, level pavement through both service-lane junctions.
    slope *= 1 - ease((k - 4502) / 48) * ease((4736 - k) / 52)
    slope *= 1 - ease((k - 322) / 52) * ease((730 - k) / 45)
    return np.column_stack([slope, np.zeros(len(line))]).round(6)


def pit_road(line, samples, data):
    """Join the two arms at Rivazza and after the timing tower."""
    fixes = np.asarray(samples)[:, :2]
    approach = np.asarray(data["pit"])
    if (
        len(line) != 4870
        or fixes.shape != (385, 2)
        or approach.shape != (34, 2)
        or np.linalg.norm(fixes[10] - (337.54, -28.41)) > 0.4
        or np.linalg.norm(approach[3] - (396.3, -43.3)) > 0.4
    ):
        raise ValueError("Check the Imola pit survey")
    # At the first off-line sample the fast lane is already 12 metres
    # away. Start with a common tangent at the end of the Rivazza kerb.
    right = normals(line)
    j = np.arange(4540, 4645, 3)
    gap = np.interp(j, [4540, 4551, 4581, 4625, 4644], [0, 0.4, 4.3, 10, 10.9])
    entry = line[j, :2] + gap[:, None] * right[j]
    k = np.arange(580, 695, 3)
    gap = np.interp(k, [580, 600, 646, 674, 694], [3.59, 3.1, 2.16, 0.43, 0])
    exit_lane = line[k, :2] + gap[:, None] * right[k]
    points = np.vstack([entry, fixes[11:], exit_lane])
    lane = np.array(service_road(points, line, pin_ends=True))
    j = np.arange(len(lane))
    weight = ease(np.minimum(j, j[-1] - j) / 18)
    smooth = gaussian_filter1d(lane[:, :2], 4.5, axis=0, mode="nearest")
    lane[:, :2] += weight[:, None] * (smooth - lane[:, :2])
    lane[:, 2] = gaussian_filter1d(lane[:, 2], 5, mode="nearest")
    return match_merges(
        line, lane, (j < 161) | (j > 636), inner=10.4, outer=13.7
    ).round(4)


# Event fences in metres from the driven line. There are several parallel
# spectator fences and some service gates on the outside of the park.
# fmt: off
WALLS = {
    -1: [
        (0,27),(42,32),(55,46),(139,25),(187,13),(232,9.8),(277,9.7),(373,14),
        (417,13),(463,10),(521,9.4),(666,10.6),(733,9.1),(805,12.8),(832,16.2),
        (859,23.6),(893,23.4),(913,28),(946,36.3),(974,34.1),(1026,21.4),(1064,12.9),
        (1112,12.4),(1181,12.8),(1250,16.3),(1362,28),(1446,40),(1502,34),(1551,33),
        (1577,34),(1600,48),(1625,58.5),(1652,47),(1681,18.4),(1745,16),(1823,12.7),
        (1889,13.5),(1929,15.6),(2002,16.3),(2066,14),(2136,14.8),(2190,16.8),
        (2251,21.4),(2342,22.1),(2469,24),(2522,24.6),(2575,16.5),(2607,11.3),
        (2641,8.4),(2702,8.4),(2793,9.9),(2841,10.6),(2882,18.1),(2909,34.8),
        (2942,31.4),(2972,36.1),(2992,57.3),(3000,60.4),(3039,49.3),(3073,43.2),
        (3111,30.6),(3148,15.3),(3220,14.5),(3310,14.1),(3399,10.1),(3457,9.8),
        (3479,10.5),(3496,24.9),(3519,39.5),(3556,37.2),(3596,29.4),(3631,21.2),
        (3697,11.6),(3741,10.4),(3810,10.5),(3851,10.2),(3916,10.9),(3997,9.2),
        (4078,7.9),(4106,17.9),(4160,29.4),(4251,48),(4283,48),(4300,42),
        (4333,20.6),(4396,20.9),(4424,26),(4490,23.1),(4542,21.4),(4644,20.7),
        (4683,17.8),(4736,17.7),(4762,16.6),(4816,20.2),(4860,26),
    ],
    1: [
        (0,10.8),(158,14.8),(240,13.2),(361,8),(390,7),(408,13.3),(453,15.4),
        (477,19.7),(527,25),(558,25),(637,19.7),(670,11.9),(701,14.5),(750,17.3),
        (808,25.1),(849,26.5),(877,47.8),(898,63.1),(927,64),(960,60.6),(1028,40.4),
        (1052,38),(1090,29.9),(1160,24.1),(1200,16.9),(1230,14.4),(1291,10.2),
        (1325,9.9),(1368,12.4),(1445,13.7),(1479,21.5),(1502,27.2),(1551,46.2),
        (1584,48.9),(1601,46.5),(1628,29.4),(1652,16),(1705,13.1),(1744,13.8),
        (1801,15.5),(1829,20),(1853,34),(1864,37.6),(1876,34.2),(1901,16.1),
        (1941,13.7),(2018,14.7),(2102,15),(2133,13.5),(2161,14.6),(2210,11.6),
        (2263,9.4),(2304,10.8),(2395,12.9),(2440,14.9),(2460,23.7),(2503,41),
        (2532,54.7),(2555,49.5),(2614,29.8),(2645,26),(2692,28.7),(2754,26.2),
        (2826,19),(2908,19.9),(2951,26.1),(2990,25.5),(3022,18.1),(3102,14.4),
        (3161,13.7),(3211,14.6),(3289,8.2),(3338,9.3),(3398,12.5),(3458,16.6),
        (3501,16.8),(3517,17.8),(3537,16.7),(3563,16.4),(3634,22.1),(3703,22),
        (3751,28.9),(3822,17.9),(3893,13.5),(3967,14.4),(3986,21.4),(4060,23.4),
        (4110,26.4),(4172,21.4),(4212,21.5),(4251,25.7),(4266,44),(4280,71),
        (4299,58.8),(4355,46.9),(4371,31.4),(4394,26.4),(4426,20.1),
        (4465,17.9),(4515,14.9),(4596,14),(4636,15.9),(4660,16.2),(4732,6.2),
        (4800,9),(4860,10.8),
    ],
}
# fmt: on

# The pit wall has a much tighter clearance than the perimeter. Leave
# the actual opening for both the 2024 and 2025 off-line location fixes.
DIVIDER = np.r_[4669:4870, 0:388]

# Inner walls that continue across more than one bend. A normal to the
# driving line folds over its neighbour before reaching these fences.
GUIDES = {
    -1: [
        (3488, 3578, [(43, 355.6), (64.8, 354.2), (79.7, 352.1)]),
        (
            4182,
            4341,
            [(617, -14.1), (628.5, -22), (635.2, -28), (637, -36), (636.1, -45.6)],
        ),
    ],
    1: [
        (853, 998, [(-703.2, -16.4), (-745.5, 4.8), (-772.4, 28.5), (-793.5, 48.6)]),
        (1522, 1646, [(-1018, 602.4), (-1021.4, 617.2), (-1027.8, 638.7)]),
    ],
}


def perimeter(line, lane, edges, data):
    sections = measured_margins(
        line, data, WALLS, guides=GUIDES, minimum=7.8, match=3.15, smooth=5.1
    )
    for side, profile in sections.items():
        wall = np.asarray(profile["wall"])
        edge = edges[:, int(side > 0)]
        wall = np.maximum(wall, edge + 1.91)
        if side > 0:
            k = DIVIDER
            base, right = line[k, :2], normals(line)[k]
            index = cKDTree(lane[:, :2])
            apron = index.query(base)[0]
            # Between the equipment bays and the pit exit the racing line
            # moves from the left edge to the middle of the straight.
            target = np.interp(
                np.arange(len(k)),
                [0, 38, 103, 185, 366, 461, 514, 588],
                [4.68, 4.97, 8.48, 10.2, 14.83, 12.8, 10.52, 6.1],
            )
            # The timing consoles extend into the service side at the
            # last two garages. Retain a through lane and its wheel margin
            # as the pit building turns away from the grid at the kink.
            station = np.arange(len(k))
            desks = ease((station - 149) / 30) * ease((474 - station) / 39)
            reserve = 2.96 + 2.38 * desks
            width = np.minimum(target, apron - reserve)
            for _ in range(3):
                width -= np.maximum(
                    0, reserve - 0.02 - index.query(base + width[:, None] * right)[0]
                )
            if width.min() < 4.45:
                raise ValueError("Check gap between Imola pit wall and exit")
            wall[k] = width
            edge[k] = np.minimum(edge[k], width - 0.5)
        profile["wall"] = wall.round(3).tolist()
        profile["edge"] = edge.round(3).tolist()
    return sections


# RER2022 water returns reveal steps at the two sluices. Keep the
# Santerno's three reaches separate from the other ponds and pools.
REACHES = (
    (
        39.43,
        shp.Polygon(
            [(-3000, -400), (-1198, 610), (-1118, 655), (0, 1850), (-3000, 1850)]
        ),
    ),
    (
        31.84,
        shp.Polygon(
            [(-261, -146), (-238, -550), (2700, -1800), (2700, 500), (-261, 500)]
        ),
    ),
)


class River(Ponds):
    def __init__(self, coast, district):
        river = max(shp.get_parts(coast), key=lambda part: part.area)
        if not river.contains(shp.Point(-307, -145)):
            raise ValueError("Check Santerno banks")
        super().__init__(coast.difference(river), district.elevation)
        levels = self.levels.tolist()
        for height, area in (*REACHES, (34.96, river)):
            reach = river.intersection(area)
            river = river.difference(reach)
            for part in shp.get_parts(reach):
                if part.area < 0.01:
                    continue
                self.basins.append(part)
                levels.append(height - district.datum)
                for tri in shp.get_parts(
                    shp.constrained_delaunay_triangles(part.buffer(0.85, quad_segs=2))
                ):
                    self.faces.append(
                        [
                            round(levels[-1], 3),
                            shp.get_coordinates(shp.orient_polygons(tri))[:3]
                            .round(3)
                            .tolist(),
                        ]
                    )
        self.levels = np.asarray(levels)
        self.index = shp.STRtree(self.basins)


class Santerno:
    datum = 37.70
    radius = 90

    def __init__(self, line, samples, terrain, data):
        self.line, self.data = line, data
        self.right = normals(line)
        self.base = np.asarray(terrain[:2])
        self.outer = np.asarray(terrain[2:]).reshape(81, 81) - self.datum
        with np.load(Path(__file__).with_name("maps") / "Imola-height.npz") as grid:
            self.origin = grid["origin"]
            self.step = int(grid["step"])
            self.ground = grid["ground"] * 0.01 - self.datum
            self.bank = measure_deck(line, grid["profile"] * 0.01, self.datum)
            edges = pavement(grid["stripes"] * 0.01)
        self.pit = pit_road(line, samples, data)
        self.margins = perimeter(line, self.pit, edges, data)
        # Leave room for smoothing and the wheelbase minimum to meet at
        # the narrow apexes without changing the envelope by over 8.3 cm/m.
        self.limits = passing(edges, ramp=0.075)
        # Limit passing through the grid only once the stagger has cleared.
        if self.limits[:168].min() < 3.3:
            raise ValueError("Check Imola starting grid width")

    def elevation(self, points):
        near = (points - self.origin) / self.step
        depth = np.minimum(near, self.ground.shape[::-1] - near - 1).min(axis=1)
        local = map_coordinates(self.ground, near.T[::-1], order=1, mode="nearest")
        outer = map_coordinates(
            self.outer, ((points - self.base) / 64).T[::-1], order=1, mode="nearest"
        )
        return outer + (local - outer) * ease(depth * self.step / 98)

    def terrain(self, xy, distance, index):
        h = self.elevation(xy)
        across = np.sum((xy - self.line[index, :2]) * self.right[index], axis=1)
        deck = (
            self.line[index, 2]
            + np.clip(across, -8.2, 8.2) * self.bank[index, 0]
            - 0.47
        )
        return deck + (h - deck) * ease((distance - 8) / 8.3)

    def cut_terraces(self, xy, h):
        cut_terraces(self.line, self.margins, self.bank, xy, h)

    def infield(self, cover):
        main = shp.LineString(self.line[:, :2])
        paddock = shp.Polygon(
            [
                (-363, -77),
                (-274, -91),
                (65, -83),
                (344, -179),
                (564, -260),
                (613, -150),
                (424, -55),
                (298, -14),
                (245, -9),
                (-60, -12),
                (-222, -44),
                (-354, -57),
            ]
        )
        cover.add("apron", paddock.difference(main.buffer(9.5)), 6)
        cover.add(
            "practice",
            shp.LineString(self.pit[:, :2]).buffer(6).difference(main.buffer(8.8)),
            6,
        )
        cover.add("helipad", shp.Polygon(self.data["grounds"]["201330301"]), 3)
        # The park's running track rings the pitch between the old circuit
        # and Tamburello. Keep a continuous oval outside the grass.
        grass = shp.Polygon(self.data["grounds"]["524615742"])
        pitch = next(
            shp.Polygon(p)
            for sport, p in self.data["pitches"]
            if sport == "soccer" and grass.contains(shp.Polygon(p).centroid)
        )
        cover.add("stadium", grass, 7)
        center = shp.get_coordinates(pitch.minimum_rotated_rectangle)[:4]
        sides = np.roll(center, -1, axis=0) - center
        u = sides[np.argmax(np.linalg.norm(sides, axis=1))]
        u /= np.linalg.norm(u)
        p = np.array(pitch.centroid.coords[0])
        self.stadium = (p, u)
        axis = shp.LineString([p - u * 42.19, p + u * 42.19])
        cover.add("cinder", axis.buffer(44.5).difference(axis.buffer(36.5)), 3)
        cover.add("pitch", pitch, 4)
        # Rows of fruit trees above Tosa and between Villeneuve and the hill.
        self.farms = [
            [
                [-1120, 796],
                [-1066, 763],
                [-812, 671],
                [-790, 724],
                [-948, 787],
                [-1087, 816],
            ],
            [[-1056, 875], [-816, 851], [-691, 897], [-720, 947], [-1008, 920]],
            [[-1155, 803], [-1124, 781], [-1089, 774], [-1105, 811], [-1148, 818]],
        ]
        orchards = shp.union_all([shp.Polygon(p).buffer(0) for p in self.farms])
        cover.add("fruit", orchards.difference(main.buffer(15)), 6)

    def populate(self, result, cover, coast):
        result["margins"] = self.margins
        result["banking"] = np.vstack(
            [self.bank, np.zeros((len(self.pit), 2))]
        ).tolist()
        result["passing_limits"] = self.limits.ravel().tolist()
        result["divider_span"] = [int(DIVIDER[0]), int(DIVIDER[-1])]
        result["stadium"] = [a.round(4).tolist() for a in self.stadium]
        result["orchards"] = self.farms + self.data["orchards"]
        for key in ("grounds", "memorials", "bridges", "pitches"):
            result[key] = self.data[key]
        woods = np.array(
            cover.woodland(self.line, seed=40, near=225, reach=850, spacing=8.7)
        ).reshape(-1, 2)
        result["woodland"] = woods[~shp.contains_xy(coast, *woods.T)].tolist()
