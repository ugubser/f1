"""Jeddah Corniche Circuit. The survey runs in metres east, south and up."""

import numpy as np
import shapely as shp
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

if __package__:
    from .berthing import pier_decks, place_fleet
    from .margins import normals, passing
    from .reference import match_merges, service_road
    from .relief import cut_terraces
else:
    from berthing import pier_decks, place_fleet
    from margins import normals, passing
    from reference import match_merges, service_road
    from relief import cut_terraces


def ease(u):
    u = np.clip(u, 0, 1)
    return u * u * (3 - 2 * u)


def pit_road(line, samples, data):
    """Follow the chicane at pit entry and the continuous fixes near the garages."""
    approach = np.asarray(data["pit"]["1121870473"])
    fixes = np.asarray(samples)[:, :2]
    if (
        len(line) != 6112
        or fixes.shape != (322, 2)
        or approach.shape != (17, 2)
        or np.linalg.norm(fixes[0] - (30, 82)) > 0.5
    ):
        raise ValueError("Recheck Jeddah pit alignment")
    # The first fixes take a right-angle turn from station 6043. The FIA map
    # places the fork much earlier. Follow that left branch to the speed line.
    start = np.arange(5800, 5916, 4)
    offset = 15.1 * ease((start - 5800) / 122)
    ramp = line[start, :2] - offset[:, None] * normals(line)[start]
    end = np.arange(574, 611, 3)
    return_lane = line[end, :2] - (3.53 * ease((610 - end) / 44))[:, None] * normals(line)[end]
    points = np.vstack((ramp, approach[3:12], fixes[6:319], return_lane))
    pit = np.asarray(service_road(points, line, pin_ends=True))
    j = np.arange(len(pit))
    scale = ease(np.minimum(j, j[-1] - j) / 19)
    pit[:, :2] += (gaussian_filter1d(pit[:, :2], 3.6, 0, mode="nearest") - pit[:, :2]) * scale[:, None]
    pit[:, 2] = gaussian_filter1d(pit[:, 2], 7.1, mode="nearest")
    pit = match_merges(line, pit, (j < 238) | (j > len(j) - 153), inner=12.3, outer=15.1)
    return pit.round(4)


def banking(n):
    """The outside of the long left at the marina rises twelve degrees."""
    if n != 6112:
        raise ValueError("Recheck the Turn 13 entry")
    k = np.arange(n)
    slope = np.tan(np.deg2rad(12)) * ease((k - 2244) / 102) * ease((2552 - k) / 115)
    return np.c_[slope, np.zeros(n)].round(6)


# Changes of width from the onboard. Distances to the concrete faces, measured
# from Leclerc's line. The open edges at T1, T4, T8–11, T13 and T16–17 include
# the painted aprons. The extra space at T14 and T20 follows the 2023 changes.
# fmt: off
WIDTHS = [
    (0, 8.5, 8.1), (220, 5.9, 11.1), (302, 10.4, 7.6), (378, 14.7, 3.4),
    (416, 14.9, 3.1), (443, 11.2, 5.2), (453, 6.1, 16), (462, 6.6, 27),
    (477, 8.8, 25), (489, 7.9, 12.2), (497, 13.4, 9.8), (506, 11.7, 7.4),
    (519, 10.7, 5.9), (539, 11.4, 7.1), (561, 9.3, 10.3), (584, 6.8, 13),
    (614, 4.4, 11.1), (643, 3.9, 10.4), (711, 4.6, 8.4), (813, 8.9, 4.6),
    (877, 10.1, 3.4), (932, 9.5, 4.2), (960, 4.4, 14.6), (982, 4.6, 23),
    (1002, 6.9, 20), (1033, 11.6, 7.7), (1066, 14.5, 4.3), (1103, 12.8, 4.8),
    (1139, 10.6, 3.5), (1180, 5.8, 8.4), (1218, 3.5, 14.3), (1265, 3.7, 16.2),
    (1304, 3.26, 21.6), (1358, 4.4, 19.8), (1392, 9.5, 15.1), (1420, 13, 11.7),
    (1467, 18.9, 8.6), (1518, 23.7, 6.8), (1563, 23.6, 4.7), (1606, 15.8, 3.7),
    (1637, 9.7, 12.3), (1667, 5.7, 23), (1692, 6.1, 25), (1750, 10.4, 21),
    (1793, 14.2, 16.7), (1852, 3.42, 12.3), (1898, 4.1, 10.8),
    (1985, 11, 4.1), (2068, 12, 3.43), (2234, 12.4, 3.26), (2277, 12.6, 4.3),
    (2316, 7.8, 19), (2352, 4.7, 23.3), (2402, 3.17, 19.6), (2438, 4.2, 16.3),
    (2474, 6.7, 11.6), (2510, 8.6, 7.6), (2568, 8.1, 5.9), (2638, 10.6, 3.3),
    (2673, 12, 8.7), (2723, 8.7, 11.7), (2798, 6.2, 13.5), (2841, 4.8, 11.3),
    (2905, 4.3, 8.9), (2957, 5.6, 7.8), (2985, 4.2, 9.5), (3029, 11.3, 3.3),
    (3053, 15.2, 3.7), (3091, 11.2, 9.7), (3138, 13.8, 15.7), (3173, 10.7, 13.5),
    (3210, 6.9, 9.9), (3277, 4.6, 9.8), (3357, 5.7, 7.5), (3442, 9.6, 4.2),
    (3558, 10.3, 3.3), (3612, 8.9, 4.7), (3688, 4.5, 11.1), (3736, 10.6, 12.8),
    (3776, 8.8, 11.9), (3811, 4.2, 11.4), (3875, 6.7, 6.5), (3986, 9.7, 4.1),
    (4082, 11.5, 3.37), (4156, 10.6, 5.5), (4207, 4.1, 10.8), (4229, 4.6, 19.1),
    (4257, 7.7, 22.6), (4295, 6.8, 20.9), (4342, 8.5, 13.6), (4395, 11.5, 5.8),
    (4440, 10.9, 3.5), (4471, 10.7, 3.7), (4547, 8.1, 5.5), (4635, 5.2, 8.2),
    (4737, 3.7, 9.9), (4827, 4.1, 9.6), (4901, 5.6, 8.2), (4995, 9.8, 4.1),
    (5046, 7.7, 6.3), (5108, 4.3, 9.2), (5180, 5.5, 8.7), (5272, 9.8, 4.7),
    (5384, 11.4, 3.5), (5420, 11.9, 4.), (5454, 5.6, 14.1), (5489, 3.26, 23.6),
    (5517, 3.54, 18.3), (5557, 5.7, 11.6), (5627, 11.8, 3.8), (5693, 10.8, 4.2),
    (5756, 9.6, 5.68), (5800, 9.1, 6.2), (5870, 11.4, 7.2), (5959, 25.6, 7.8),
    (5997, 27.5, 7.7), (5998, 10.6, 7.7), (6046, 8.91, 7.56), (6112, 8.5, 8.1),
]
# fmt: on


def margins(line, pit):
    table = np.array(WIDTHS)
    wall = PchipInterpolator(table[:, 0], table[:, 1:])(np.arange(len(line)))
    # The pit fixes and racing line converge near the front of the grid.
    # Fit the divider from both directions, including the nose at Turn 1.
    k = np.r_[5998:6112, 0:491]
    outward = normals(line)[k]
    base = line[k, :2]
    apron = cKDTree(pit[:, :2])
    left = np.minimum(wall[k, 0], apron.query(base)[0] - 2.91)
    for _ in range(4):
        left -= np.maximum(0, 2.89 - apron.query(base - left[:, None] * outward)[0])
    if left.min() < 3.6:
        raise ValueError("Check the gap between garages and grid")
    wall[k, 0] = left
    return wall.round(3)


def lagoon():
    """Inland shoreline from the 2024 spectator plan and the overhead race views."""
    points = np.asarray(
        [
            (-157, -106),
            (-117, -77),
            (-108, -37),
            (-80, 28),
            (-57, 68),
            (-47, 89),
            (-28, 76),
            (-12, 101),
            (-47, 182),
            (-41, 207),
            (-11, 249),
            (-6, 287),
            (-34, 333),
            (-18, 369),
            (7, 394),
            (21, 457),
            (51, 458),
            (52, 501),
            (27, 533),
            (-44, 488),
            (-131, 405),
            (-165, 366),
            (-192, 302),
            (-213, 231),
            (-215, 191),
            (-207, 145),
            (-185, 92),
            (-203, 55),
            (-227, 60),
            (-231, 14),
            (-207, -57),
            (-191, -55),
            (-188, -29),
            (-173, -29),
        ]
    )
    for _ in range(3):
        a, b = points, np.roll(points, -1, 0)
        points = np.stack((0.75 * a + 0.25 * b, 0.25 * a + 0.75 * b), axis=1).reshape(-1, 2)
    return [points.round(2).tolist()]


class Corniche:
    datum = 3.5
    radius = 58

    def __init__(self, line, samples, data):
        self.line, self.data = line, data
        self.pit = pit_road(line, samples, data)
        self.wall = margins(line, self.pit)
        self.margins = {d: dict(wall=w.tolist()) for d, w in zip((-1, 1), self.wall.T)}
        self.bank = banking(len(line))
        self.right = normals(line)
        # OSM follows the building edge. The south arcade of Al-Rahma
        # stands on piles with water visible underneath in shore photos.
        c = shp.Point(data["mosques"]["539501874"])
        arcade = c.buffer(23.2, quad_segs=16).intersection(shp.box(-470, c.y - 7, -410, -1932))
        self.shore = shp.Polygon(data["sea"][0], data["sea"][1:]).union(arcade)
        self.sea = [shp.get_coordinates(r).tolist() for r in shp.get_rings(self.shore)]
        self.lagoon = lagoon()
        self.basin = shp.Polygon(self.lagoon[0])
        if (
            not self.basin.is_valid
            or self.basin.distance(shp.LineString(line[:, :2])) < 16
            or self.basin.distance(shp.LineString(self.pit[:, :2])) < 21
        ):
            raise ValueError("Check Jeddah lagoon and pit lane")

    def terrain(self, xy, d, i):
        x, y = xy.T
        # The long hairpin wraps around the marina. Lower the spectator
        # island on the inside and bring the ground up behind the outer wall.
        across = np.einsum("ij,ij->i", xy - self.line[i, :2], self.right[i])
        bank = np.clip(across, -8.2, 8.2) * self.bank[i, 0]
        edge = self.line[i, 2] + bank - 0.5
        relief = 0.04 + 0.09 * np.sin(y * 0.011) + 0.54 * ease((x - 190) / 815)
        return edge + (relief - edge) * ease((d - 16) / 23)

    def cut_terraces(self, xy, h):
        cut_terraces(self.line, self.margins, self.bank, xy, h)

    def infield(self, cover):
        inland = shp.Polygon(self.line[:, :2]).buffer(-17)
        service = shp.LineString(self.pit[179:752, :2])
        cover.add("apron", service.buffer(66).difference(self.basin.buffer(3.4)), 5)
        cover.add("runway", service.buffer(11), 5)
        island = inland.intersection(shp.box(-430, -2090, -165, -795))
        parks = [
            island,
            self.basin.buffer(24).difference(self.basin),
            shp.Polygon([(-421, -2032), (-355, -2125), (-360, -1770), (-375, -1832)]),
        ]
        cover.add("lawn", shp.union_all(parks).difference(service.buffer(42)), 4)
        plaza = shp.Polygon([(-150, -514), (-19, -580), (120, 22), (35, 83)])
        cover.add("concrete", plaza, 6)

    def populate(self, result, cover, coast):
        result["margins"] = self.margins
        # On the fast approaches to T4, T13 and T27, start easing back
        # before closing in on the narrower walls at the apex.
        result["passing_limits"] = passing(self.wall, ramp=0.065).ravel().tolist()
        result["banking"] = np.vstack([self.bank, np.zeros((len(self.pit), 2))]).tolist()
        for key in ("landmarks", "piers", "mosques", "central_link"):
            result[key] = self.data[key]
        result["pier_decks"] = pier_decks(self.data["piers"])
        result["moorings"] = place_fleet(self.data["piers"], coast, limit=67, seed=39)
        result["lagoon"] = self.lagoon[0]
        result["quays"] = [
            shp.get_coordinates(shp.segmentize(run, 7)).round(2).tolist()
            for run in shp.get_parts(self.shore.boundary.intersection(shp.box(-615, -2595, 13, 750)))
            if run.length > 14
        ]
        result["ponds"] = [
            [-0.92, shp.get_coordinates(triangle)[:3].round(3).tolist()]
            for triangle in shp.get_parts(shp.constrained_delaunay_triangles(coast))
        ]
        result["boulevards"] = [row for row in self.data["roads"] if row[0] >= 7.15]


def infill(outlines, data, district):
    """Fill gaps in the city east of the circuit with independent rooftop outlines.

    These satellite-derived polygons have no reliable heights in this tile.
    Reserve the race precinct, custom towers and the full widths of mapped
    streets before placing any estimated low-rise buildings.
    """
    built = [shp.Polygon(pts).buffer(1.2) for _, _, pts in data["buildings"]]
    protected = [
        *built,
        *[shp.LineString(pts).buffer(w / 2 + 0.4) for w, pts in data["roads"] if len(pts) > 1],
        *[shp.Polygon(pts).buffer(6) for pts in data["landmarks"].values()],
        shp.Polygon(district.line[:, :2]).buffer(41.0),
        shp.LineString(district.pit[:, :2]).buffer(64.0),
        district.shore.buffer(6),
        district.basin,
        shp.box(-106, -457, -4, -351),
        shp.box(-135, -352, 68, 116),
        shp.box(-590, -2660, -213, -1904),
        shp.box(-226, -1490, -148, -956),
        shp.box(178, 326, 294, 470),
    ]
    obstacles = shp.STRtree(protected)
    # Imagery overlaps at tile seams. Resolve these independently of input
    # order, preferring the larger complete roof over an intersecting stub.
    roofs = [shp.Polygon(points) for _, points in outlines]
    neighbours = shp.STRtree(roofs)
    taken = set()
    for i in sorted(range(len(outlines)), key=lambda i: (-roofs[i].area, outlines[i][0])):
        p = roofs[i]
        if i in taken or len(obstacles.query(p, predicate="intersects")):
            continue
        uid, points = outlines[i]
        taken.update(neighbours.query(p, predicate="intersects"))
        # Keep the coast and outlying suburbs low. The main local landmarks
        # have separate geometry and do not inherit these height estimates.
        levels = min(6, 1 + int(p.area**0.5 / 11.6) + (abs(uid) % 7 == 0))
        yield uid, round(3.18 * levels + 0.48, 2), points
