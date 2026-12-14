"""Circuit of The Americas. Fit the race lap to the Texas 3DEP survey."""

from pathlib import Path

import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d, map_coordinates

if __package__:
    from .margins import measured_margins, normals
    from .reference import match_merges, service_road
    from .relief import cut_terraces
else:
    from margins import measured_margins, normals
    from reference import match_merges, service_road
    from relief import cut_terraces


def ease(t):
    t = np.clip(t, 0, 1)
    return t**2 * (3 - 2 * t)


def pit_road(line, samples, data, elevation):
    """Use the mapped slip road from Turn 19 up to the first reliable fixes.

    The trace starts with a jump across the inside of the last bend and a
    backwards step. The last position is still on the striped merge area.
    """
    fixes = np.asarray(samples)[:, :2]
    mapped = np.asarray(data["pit"])
    if (
        len(line) != 5430
        or fixes.shape != (323, 2)
        or mapped.shape != (37, 2)
        or np.linalg.norm(fixes[9] - [-321.92, -316.87]) > 0.65
        or np.linalg.norm(mapped[10] - [-325.17, -294.94]) > 0.65
    ):
        raise ValueError("Recheck the Austin pit forks")
    right = normals(line)
    k = np.arange(5015, 5169, 5)
    spread = np.interp(k, [5015, 5035, 5070, 5130, 5165], [0, 0.35, 3.35, 10.72, 12.57])
    entry = line[k, :2] - right[k] * spread[:, None]
    # Ease the discrepancy between the two surveys into the long left.
    approach = mapped[1:11].copy()
    approach[:, 0] -= np.linspace(0.1, 0.85, len(approach))
    k = np.arange(446, 487, 4)
    spread = np.interp(k, [446, 453, 472, 486], [2.67, 1.98, 0.37, 0])
    exit_lane = line[k, :2] - right[k] * spread[:, None]
    points = np.vstack([entry, approach, fixes[24:], exit_lane])
    lane = np.array(service_road(points, line, pin_ends=True))
    station = np.arange(len(lane))
    blend = ease(np.minimum(station, station[-1] - station) / 17)
    flat = lane[:, :2]
    flat += (gaussian_filter1d(flat, 3.5, axis=0, mode="nearest") - flat) * blend[:, None]
    # Avoid snapping the inside of Turn 20 to the lower track on its outside.
    actual = gaussian_filter1d(elevation(flat), 7, mode="nearest")
    select = ease((station - 140) / 38) * ease((310 - station) / 47)
    lane[:, 2] += (actual - lane[:, 2]) * select
    return match_merges(
        line, lane, (station < 166) | (station > len(lane) - 135), inner=9.0, outer=13.7
    ).round(4)


def banking(line, elevation):
    """Estimate the crossfall with an eight-metre chord across the ground returns."""
    delta = 4 * normals(line)
    xy = line[:, :2]
    grade = (elevation(xy + delta) - elevation(xy - delta)) / 8
    grade = gaussian_filter1d(np.clip(grade, -0.081, 0.081), 12, mode="wrap")
    # The common pit mesh is level across its width. Taper before both joins.
    k = np.arange(len(line))
    grade *= ease((k - 486) / 65) * ease((5015 - k) / 48)
    return np.column_stack([grade, np.zeros(len(k))]).round(6)


# Expected fence distances in metres. Use a nearby mapped barrier if
# present. Reject hits on the next track section across a service opening.
PERIMETER = {
    -1: [
        (0, 9.75),
        (300, 9.4),
        (390, 8.5),
        (408, 19.3),
        (538, 19.7),
        (565, 19),
        (592, 14.7),
        (614, 12.8),
        (636, 12.8),
        (671, 22),
        (750, 21),
        (800, 22),
        (842, 43),
        (865, 72),
        (905, 48),
        (1027, 36),
        (1080, 26),
        (1158, 24),
        (1224, 25),
        (1272, 33),
        (1307, 36),
        (1355, 44),
        (1423, 41),
        (1486, 78),
        (1539, 78),
        (1590, 64),
        (1634, 37),
        (1664, 18.2),
        (1690, 21),
        (1743, 17),
        (1818, 44),
        (1860, 39),
        (1910, 23),
        (1934, 27),
        (1983, 18),
        (2057, 12),
        (2109, 11.6),
        (2175, 15),
        (2340, 14),
        (2453, 16.5),
        (2480, 15.1),
        (2499, 12.8),
        (2518, 13.4),
        (2545, 22),
        (2630, 18.5),
        (2760, 14),
        (2852, 12),
        (3250, 11.66),
        (3355, 14.8),
        (3490, 15),
        (3597, 17),
        (3676, 14.2),
        (3700, 13.3),
        (3735, 15),
        (3810, 22),
        (3840, 21),
        (3880, 17.8),
        (3910, 21),
        (3940, 39),
        (3980, 31),
        (4012, 37),
        (4063, 28),
        (4096, 21),
        (4132, 17),
        (4172, 14),
        (4210, 12.5),
        (4247, 14),
        (4287, 19),
        (4333, 14.6),
        (4364, 16),
        (4400, 26),
        (4450, 61),
        (4599, 60),
        (4661, 68),
        (4833, 65),
        (4880, 53),
        (4918, 30),
        (4960, 18),
        (5015, 17.4),
        (5134, 17.5),
        (5150, 8.27),
        (5192, 10),
        (5220, 14),
        (5245, 14),
        (5271, 13.2),
        (5314, 13),
        (5350, 11.1),
        (5392, 9.8),
    ],
    1: [
        (0, 11.32),
        (196, 12.25),
        (302, 12.81),
        (345, 13),
        (364, 21.4),
        (501, 20.5),
        (569, 19),
        (587, 28.2),
        (604, 70),
        (620, 72),
        (643, 37.4),
        (684, 22.5),
        (739, 24),
        (818, 19),
        (899, 21),
        (981, 24),
        (1060, 21),
        (1105, 23),
        (1138, 36),
        (1176, 60),
        (1204, 44),
        (1233, 25),
        (1271, 30),
        (1307, 42),
        (1350, 54),
        (1390, 49),
        (1426, 26),
        (1471, 36),
        (1522, 21),
        (1561, 15),
        (1648, 19),
        (1687, 52),
        (1738, 55),
        (1771, 40),
        (1805, 19),
        (1828, 17.5),
        (1865, 28),
        (1922, 37),
        (1978, 24),
        (2037, 20),
        (2092, 23),
        (2158, 41),
        (2210, 38),
        (2315, 34),
        (2380, 20),
        (2447, 17),
        (2483, 20),
        (2497, 49),
        (2512, 83),
        (2525, 45),
        (2566, 22),
        (2655, 14.2),
        (2720, 17),
        (2805, 11.3),
        (3150, 12.6),
        (3296, 13.5),
        (3337, 18.7),
        (3451, 19.2),
        (3538, 17.6),
        (3635, 15.3),
        (3684, 21),
        (3701, 61),
        (3720, 81),
        (3760, 26),
        (3835, 23),
        (3894, 23),
        (3938, 14),
        (3990, 15),
        (4020, 21),
        (4095, 23.5),
        (4136, 26),
        (4170, 41),
        (4196, 65),
        (4215, 38),
        (4244, 19.5),
        (4320, 20),
        (4387, 13),
        (4461, 11.8),
        (4531, 14.4),
        (4636, 10.75),
        (4706, 15),
        (4769, 18),
        (4885, 15),
        (4920, 21),
        (4955, 48),
        (4978, 80),
        (5044, 52),
        (5089, 36),
        (5140, 18),
        (5188, 16),
        (5211, 19.5),
        (5248, 76),
        (5274, 43),
        (5309, 23),
        (5348, 15.9),
        (5390, 11.5),
    ],
}
GUIDES = {
    1: [
        (580, 662, [(298, 259), (303, 262), (317, 242), (315, 190), (309, 155)]),
        (2476, 2557, [(1527, -872), (1529, -883), (1507, -900), (1467, -891)]),
        (3677, 3752, [(219, -633), (209, -622), (216, -597), (275, -564)]),
        (4180, 4255, [(168, -577), (151, -571), (154, -515)]),
        (4939, 5021, [(-101, -483), (-155, -469)]),
        (5204, 5302, [(-424, -302), (-428, -293), (-411, -259)]),
    ]
}


def margins(line, data):
    profile = measured_margins(line, data, PERIMETER, guides=GUIDES, match=5.2, smooth=5, minimum=8.67)

    # The map joins the outside of the pit road to the inner divider.
    # Keep a car's width plus room for the wall on the recorded fast lane.
    k = np.r_[5134 : len(line), 0:405]
    x = np.array(
        [
            5134,
            5148,
            5159,
            5181,
            5220,
            5254,
            5287,
            5332,
            5374,
            5414,
            5510,
            5650,
            5816,
            5834,
        ]
    )
    offset = [
        17.5,
        9.31,
        8.26,
        9.12,
        13.72,
        14.08,
        14.6,
        13.22,
        11.09,
        9.96,
        9.88,
        9.53,
        8.58,
        18.9,
    ]
    wall = np.asarray(profile[-1]["wall"])
    wall[k] = np.interp(np.arange(len(k)) + k[0], x, offset)
    profile[-1]["wall"] = wall.round(2).tolist()
    return profile


class Austin:
    radius = 110
    datum = 151.19

    def __init__(self, line, samples, data):
        self.line = line
        self.data = data
        with np.load(Path(__file__).with_name("maps") / "Austin-height.npz") as grid:
            self.origin = grid["origin"]
            self.step = float(grid["step"])
            self.dem = grid["decimetres"] * 0.1 - self.datum
        self.pit = pit_road(line, samples, data, self.elevation)
        self.bank = banking(line, self.elevation)
        self.margins = margins(line, data)

    def elevation(self, xy):
        return map_coordinates(self.dem, (xy - self.origin).T[::-1] / self.step, order=1, mode="nearest")

    def terrain(self, xy, d, i):
        # Preserve the steep outer face of Big Red, the cut at Turn 9 and
        # the excavated concert bowl. Only blend the crown into the road.
        ground = self.elevation(xy)
        bed = self.line[i, 2] - 0.64
        return bed + (ground - bed) * ease((d - 8) / 10)

    def cut_terraces(self, xy, h):
        cut_terraces(self.line, self.margins, self.bank, xy, h)

    def infield(self, cover):
        axis = shp.LineString(self.line[:, :2])
        short = shp.union_all([shp.LineString(c).buffer(5.1) for c in self.data["links"]])
        cover.add("practice", short.difference(axis.buffer(10.3)), 5)
        cover.add("kart", shp.LineString(self.data["karting"]).buffer(3.78), 3)
        paddock = shp.Polygon([(-324, -299), (-231, -353), (82, -99), (102, 38), (59, 42)])
        support = shp.Polygon([(381, -603), (525, -636), (531, -481), (451, -470)])
        cover.add("apron", paddock.union(support).difference(axis.buffer(12)), 7)
        plaza = shp.Polygon([(-99, -548), (64, -622), (207, -383), (115, -243), (51, -288)])
        # USGP's concert lawn and the oval surrounding the retention pond.
        stage = shp.Polygon([(151, -278), (195, -303), (96, -435), (36, -394)])
        pond = shp.Point(-5.9, -555.1)
        lawn = next(
            shp.Polygon(ring)
            for kind, ring in self.data["land"]
            if kind == "grass" and shp.Polygon(ring).contains(pond)
        )
        cover.add("concrete", plaza.difference(stage).difference(lawn), 6)
        cover.add("oval", stage.union(lawn), 5)

    def populate(self, result, cover, coast):
        result["margins"] = self.margins
        result["banking"] = np.vstack([self.bank, np.zeros((len(self.pit), 2))]).tolist()
        for key in ("walkways", "bleachers", "tunnels"):
            result[key] = self.data[key]
        trees = np.asarray(cover.woodland(self.line, seed=32, near=550, reach=1120, spacing=8.8)).reshape(
            -1, 2
        )
        keep = ~shp.contains_xy(coast, *trees.T)
        for key in ["kart", "concrete", "practice", "apron", "oval"]:
            keep &= ~shp.contains_xy(cover.regions[key].buffer(2), *trees.T)
        result["woodland"] = trees[keep].tolist()
