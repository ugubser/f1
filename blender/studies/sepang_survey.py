"""Sepang · the two straights, spectator banks and pit fork at Turn 15."""

import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree

if __package__:
    from .margins import measured_margins, normals
    from .reference import match_merges, service_road
    from .relief import terraces
else:
    from margins import measured_margins, normals
    from reference import match_merges, service_road
    from relief import terraces


def ease(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def pit_road(line, samples, data):
    """Leave the back straight before the apex, then follow the recorded fast lane."""
    fixes = np.asarray(samples)[:, :2]
    north = next(p for p in data["pits"] if len(p) == 16)
    if (
        len(line) != 5497
        or fixes.shape != (502, 2)
        or np.linalg.norm(fixes[20] - [659.7, -58.5]) > 0.5
        or np.linalg.norm(np.array(north[1]) - [664.92, -22.97]) > 0.5
    ):
        raise ValueError("Recheck Sepang pit registration")
    # The inferred connection snaps to the returning straight and points
    # backwards for 35 m. Approach the mapped bend on its eastern side.
    split = np.array(north[:5]) + np.array([[6.9, 0], [5.6, 0], [4.2, 0], [3.9, 0], [3.6, 0]])
    approach = line[4996:5037:5, :2] + normals(line)[4996:5037:5] * np.linspace(0, 4.9, 9)[:, None] ** 1.19
    end = np.arange(519, 551, 3)
    exit_lane = line[end, :2] + normals(line)[end] * (3.52 * ease((end[-1] - end) / 30))[:, None]
    path = np.vstack([approach, [652, 11.9], [661.5, 3.5], split, fixes[20:498], exit_lane])
    lane = np.array(service_road(path, line, pin_ends=True))
    j = np.arange(len(lane))
    xy = gaussian_filter1d(lane[:, :2], 4.2, axis=0, mode="nearest")
    lane[:, :2] += ease(np.minimum(j, j[-1] - j) / 14)[:, None] * (xy - lane[:, :2])
    lane = match_merges(line, lane, (j < 190) | (j > len(lane) - 185), inner=11.6, outer=14.4)
    return lane.round(4)


def banking(n):
    """The inside of the final left turn is higher than the outside."""
    if n != 5497:
        raise ValueError("Recheck the registration of the last hairpin")
    k = np.arange(n)
    grade = -0.04 * ease((k - 5064) / 36) * ease((5199 - k) / 71)
    return np.column_stack([grade, np.zeros(n)]).round(6)


# The ground rises steeply behind the spectator fences. Each tuple gives
# the lap interval, side, distance to the foot of the slope, rise and run.
HILLS = [
    (313, 540, 1, 28, 8.8, 28),
    (803, 1209, -1, 78, 13.4, 34),
    (1156, 1436, -1, 55, 10.7, 38),
    (1422, 1655, -1, 76, 8.1, 29),
    (1660, 1840, -1, 27, 10.3, 30),
    (1834, 2051, 1, 73, 7.8, 31),
    (2057, 2294, -1, 78, 8.6, 34),
    (2395, 2703, -1, 69, 10.4, 43),
    (2682, 3062, -1, 35, 12.3, 34),
    (3151, 3489, -1, 78, 12.2, 36),
    (3555, 3840, 1, 32, 8.9, 31),
    (3849, 4302, -1, 72, 12.6, 40),
    (4520, 4829, 1, 24, 7.9, 24),
]


class Sepang:
    radius = 105
    datum = 26

    def __init__(self, line, samples, terrain, data):
        self.line, self.data = line, data
        self.pit = pit_road(line, samples, data)
        self.margins = margins(line, data)
        self.origin = np.array(terrain[:2])
        self.dem = np.reshape(terrain[2:], (81, 81)).astype(float) - self.datum

    def elevation(self, xy):
        return map_coordinates(self.dem, (xy - self.origin).T[::-1] / 64, order=1, mode="nearest")

    def terrain(self, xy, d, i):
        grade = self.line[i, 2] - 0.45
        h = grade + (self.elevation(xy) - grade) * ease((d - 40) / 118)
        h += terraces(xy, self.line, d, i, HILLS)
        # One platform under both long decks and the pit buildings. Keep
        # the raised T15 crown and the descent into T1 outside this blend.
        x, y = xy.T
        u = x - 0.104 * y
        v = y + 0.104 * x
        pad = ease(np.minimum(u + 147, 641 - u) / 86) * ease(np.minimum(162 - v, v + 174) / 73)
        pad *= ease((d - 13) / 17)
        h += (12.85 - h) * pad
        # The bench carrying the south garages precedes the next grassy slope.
        south = ease(np.minimum(x - 15, 255 - x) / 32) * ease(np.minimum(226 - v, v - 133) / 25)
        return h + (12.97 - h) * south

    def cut_terraces(self, xy, h):
        # On the descent one patch of ground can sit below two fans of
        # pavement. Use the lower surface at every shared terrain vertex.
        # The envelope extends by one terrain cell beyond the actual fence.
        origin = self.line[:, :2]
        right = normals(self.line)
        index = cKDTree(xy)
        for d, profile in self.margins.items():
            widths = np.asarray(profile["wall"])
            inner = origin + 10 * d * right
            edge = origin + d * right * widths[:, None]
            for k, shift in profile["course"].items():
                edge[k] += shift
            z = self.line[:, 2] - 0.42 + 8.2 * d * banking(len(self.line))[:, 0]
            for distance in range(0, int(max(widths)), 3):
                use = widths > distance + 7
                if not use.any():
                    break
                t = np.clip(distance / np.maximum(0.01, widths[use] - 10), 0, 1)
                q = inner[use] + (edge[use] - inner[use]) * t[:, None]
                close = index.sparse_distance_matrix(cKDTree(q), 7.1, output_type="coo_matrix")
                np.minimum.at(h, close.row, z[use][close.col] + 0.19 * np.maximum(0, close.data - 5.65))

    def infield(self, cover):
        axis = shp.LineString(self.line[:, :2])
        short = shp.union_all([shp.LineString(c).buffer(5.8) for c in self.data["links"]])
        cover.add("practice", short.difference(axis.buffer(11)), 5)
        karts = shp.union_all([shp.LineString(c).buffer(4.3) for c in self.data["karting"]])
        cover.add("kart", karts, 5)
        cover.add("runway", shp.LineString(self.data["handling"]).buffer(4.7), 5)
        apron = shp.Polygon([(-148, -162), (70, -181), (205, -203), (381, -143), (343, -40), (-123, 4)])
        south = shp.Polygon([(14, 159), (262, 115), (268, 162), (39, 208)])
        cover.add("apron", apron.union(south).difference(axis.buffer(10)), 7)
        plaza = shp.Polygon([(-455, 92), (-25, 31), (540, -12), (552, 16), (-5, 102), (-412, 153)])
        cover.add("concrete", plaza.difference(axis.buffer(15)), 7)

    def populate(self, result, cover, coast):
        result["margins"] = self.margins
        result["banking"] = np.vstack([banking(len(self.line)), np.zeros((len(self.pit), 2))]).tolist()
        palms = np.asarray(cover.woodland(self.line, seed=30, near=440, reach=930, spacing=10.8)).reshape(
            -1, 2
        )
        keep = ~shp.contains_xy(coast, *palms.T)
        for key in ["kart", "concrete", "practice", "runway", "apron"]:
            keep &= ~shp.contains_xy(cover.regions[key].buffer(1.85), *palms.T)
        result["woodland"] = palms[keep].tolist()


def margins(line, data):
    """Barrier offsets from successive forward and reverse track views in 2026."""
    anchors = {
        -1: [
            (0, 12.6),
            (278, 12.4),
            (335, 14),
            (498, 18),
            (541, 26),
            (581, 53),
            (622, 61),
            (643, 52),
            (660, 48),
            (685, 38),
            (705, 21),
            (732, 12),
            (768, 17),
            (801, 39),
            (865, 60),
            (947, 79),
            (1069, 80),
            (1168, 68),
            (1264, 56),
            (1382, 24),
            (1436, 18),
            (1463, 23),
            (1506, 52),
            (1547, 70),
            (1604, 53),
            (1683, 32),
            (1774, 22),
            (1832, 16),
            (1913, 15),
            (1996, 37),
            (2057, 65),
            (2132, 70),
            (2204, 61),
            (2270, 38),
            (2338, 25),
            (2387, 21),
            (2420, 17.4),
            (2456, 13.4),
            (2481, 11.9),
            (2500, 13.9),
            (2518, 18),
            (2549, 71),
            (2561, 81),
            (2619, 72),
            (2689, 47),
            (2804, 32),
            (2973, 19),
            (3031, 17),
            (3078, 13),
            (3114, 12),
            (3166, 25),
            (3238, 48),
            (3301, 53),
            (3341, 62),
            (3422, 78),
            (3469, 81),
            (3527, 60),
            (3668, 26),
            (3744, 19),
            (3796, 18),
            (3896, 40),
            (3971, 52),
            (4064, 68),
            (4135, 75),
            (4188, 52),
            (4259, 34),
            (4334, 21),
            (4521, 18),
            (4644, 16),
            (4814, 17),
            (4978, 17),
            (5047, 12),
            (5099, 11.5),
            (5142, 12.5),
            (5184, 13.1),
            (5310, 13),
            (5452, 12.65),
        ],
        1: [
            (0, 8.87),
            (171, 9.38),
            (324, 10.05),
            (404, 10.74),
            (427, 19.2),
            (460, 21.4),
            (516, 32),
            (552, 28),
            (602, 17),
            (633, 12),
            (661, 15),
            (692, 31),
            (724, 38),
            (769, 30),
            (809, 19),
            (942, 16),
            (1054, 14),
            (1174, 17),
            (1381, 14),
            (1463, 13),
            (1545, 15),
            (1621, 18),
            (1743, 22),
            (1812, 39),
            (1884, 64),
            (1940, 77),
            (1996, 62),
            (2050, 39),
            (2110, 22),
            (2180, 19),
            (2271, 34),
            (2332, 45),
            (2394, 50),
            (2494, 21),
            (2554, 18),
            (2642, 23),
            (2703, 28),
            (2836, 24),
            (2969, 22),
            (3004, 21),
            (3058, 39),
            (3093, 51),
            (3142, 43),
            (3203, 24),
            (3287, 18),
            (3389, 17),
            (3452, 13),
            (3507, 19),
            (3671, 28),
            (3738, 44),
            (3817, 50),
            (3889, 30),
            (3939, 22),
            (4075, 17),
            (4153, 14),
            (4191, 17),
            (4261, 15),
            (4456, 14),
            (4593, 15),
            (4785, 17),
            (4868, 19),
            (4928, 27),
            (4995, 35),
            (5044, 59),
            (5099, 52),
            (5166, 35),
            (5222, 20),
            (5294, 15),
            (5341, 12),
            (5387, 9.4),
            (5434, 8.58),
        ],
    }
    # At T1/T2 and T9, a long normal from the outside of the bend
    # would cross the return leg. Guide the barrier independently of the
    # road edges and keep the gravel inside the resulting enclosure.
    guides = {
        -1: [(647, 714, [(-353, -76), (-333, -76), (-309, -68), (-294, -60), (-281, -52)])],
        1: [
            (446, 588, [(-202, 1.7), (-266, 7.1), (-299, 8.8)]),
            (661, 766, [(-301, -12), (-282, -7.8), (-246, -9.1), (-225, -13.2), (-211, -29)]),
            (
                2990,
                3157,
                [
                    (361, 96),
                    (329, 102),
                    (280, 112),
                    (256, 124),
                    (249, 139),
                    (249, 164),
                    (261, 184),
                    (279, 202),
                ],
            ),
        ],
    }
    return measured_margins(line, data, anchors, guides=guides, minimum=8.55, match=3.0)
