"""Ciudad Deportiva. Separate the park floor from INEGI's surface returns."""

from pathlib import Path

import numpy as np
import shapely as shp
from scipy.ndimage import (
    gaussian_filter,
    gaussian_filter1d,
    grey_opening,
    map_coordinates,
    maximum_filter,
)
from scipy.spatial import cKDTree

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


def pit_road(line, samples):
    """Complete the two tapers of the Peraltada pit lane.

    The first fix is already 3.6 m right of the passing line. The last
    one is still on the diagonal stripes. Only extend the surface mesh.
    """
    fixes = np.asarray(samples)[:, :2]
    if (
        len(line) != 4245
        or fixes.shape != (318, 2)
        or np.linalg.norm(fixes[0] - [-217.65, 8.54]) > 0.6
        or np.linalg.norm(fixes[-1] - [404.81, 60.06]) > 0.6
    ):
        raise ValueError("Recheck the Mexico City pit forks")
    right = normals(line)
    k = np.arange(3928, 4015, 4)
    width = np.interp(k, [3928, 3956, 3980, 4000, 4016], [0, 0.27, 1.32, 2.35, 3.55])
    entry = line[k, :2] + right[k] * width[:, None]
    k = np.arange(408, 481, 4)
    width = np.interp(k, [404, 429, 459, 480], [3.5, 2.1, 0.49, 0])
    exit_lane = line[k, :2] + right[k] * width[:, None]
    # The service trace reverses briefly through a stationary stop at x=120.
    # Span it with a single forward segment on the fast lane.
    lane = np.asarray(
        service_road(
            np.vstack([entry, fixes[:171], fixes[176:], exit_lane]), line, pin_ends=True
        )
    )
    j = np.arange(len(lane))
    weight = ease(np.minimum(j, j[-1] - j) / 18)
    xy = lane[:, :2]
    xy += weight[:, None] * (gaussian_filter1d(xy, 2.35, axis=0, mode="nearest") - xy)
    return match_merges(line, lane, (j < 205) | (j > 600), inner=9, outer=13.3).round(4)


# Event wall offsets from the filmed lap in metres. Long straights,
# grass islands and paved escapes are markedly asymmetric.
PERIMETER = {
    -1: [
        (0, 13.7),
        (135, 12),
        (265, 12),
        (315, 15),
        (392, 13),
        (461, 10),
        (552, 11.7),
        (571, 15),
        (599, 11.7),
        (860, 11.2),
        (1030, 9.7),
        (1103, 10.1),
        (1118, 12.5),
        (1142, 29),
        (1160, 55),
        (1183, 74),
        (1218, 69),
        (1242, 70),
        (1269, 49),
        (1297, 19),
        (1316, 11),
        (1346, 10.5),
        (1402, 11),
        (1521, 10.5),
        (1615, 10.6),
        (1793, 10.3),
        (1849, 13),
        (1940, 12.2),
        (1967, 24.5),
        (1988, 31),
        (2020, 19.5),
        (2042, 16),
        (2068, 16.1),
        (2108, 11.4),
        (2141, 11.1),
        (2172, 19.1),
        (2193, 31),
        (2211, 24.3),
        (2243, 11.4),
        (2339, 13.1),
        (2405, 20),
        (2466, 22),
        (2520, 20.5),
        (2559, 14.5),
        (2580, 11.7),
        (2631, 19.6),
        (2660, 20),
        (2695, 14.1),
        (2724, 11.1),
        (2789, 10.4),
        (2826, 12.4),
        (2855, 20),
        (2890, 37),
        (2920, 49),
        (2952, 48),
        (2988, 31),
        (3014, 25.2),
        (3074, 16.9),
        (3129, 10.9),
        (3280, 11.1),
        (3374, 9.9),
        (3479, 11.5),
        (3520, 11.9),
        (3543, 17.9),
        (3557, 32),
        (3578, 67),
        (3596, 48),
        (3615, 16),
        (3635, 14),
        (3683, 13.5),
        (3712, 12.7),
        (3739, 13.4),
        (3766, 17.1),
        (3788, 46.3),
        (3815, 33.5),
        (3836, 12.7),
        (3854, 9.2),
        (3871, 9.6),
        (3902, 12.5),
        (3930, 12.4),
        (3975, 10.2),
        (4020, 10.6),
        (4066, 13.6),
        (4154, 13.1),
        (4200, 14.2),
    ],
    1: [
        (0, 10.8),
        (231, 9.8),
        (324, 10.2),
        (340, 16),
        (376, 14.6),
        (474, 11.8),
        (565, 10.7),
        (746, 10.8),
        (840, 10.2),
        (946, 10.8),
        (1100, 12.8),
        (1127, 17.5),
        (1148, 15.4),
        (1175, 15.2),
        (1219, 17.5),
        (1240, 24),
        (1261, 35),
        (1297, 40),
        (1330, 34),
        (1381, 20),
        (1427, 14.1),
        (1500, 14.2),
        (1578, 11.7),
        (1767, 10.8),
        (1853, 10.9),
        (1911, 14),
        (1952, 38),
        (1983, 44),
        (2014, 29.8),
        (2033, 16.8),
        (2062, 13.2),
        (2110, 14.3),
        (2153, 18),
        (2194, 14.3),
        (2220, 18.6),
        (2256, 24.4),
        (2290, 26.4),
        (2325, 24.6),
        (2376, 15.7),
        (2422, 10.4),
        (2503, 12.5),
        (2531, 19.6),
        (2562, 25.4),
        (2624, 19.6),
        (2641, 14.4),
        (2680, 17.1),
        (2712, 25),
        (2740, 38.3),
        (2780, 38),
        (2826, 33.7),
        (2851, 19.2),
        (2874, 12.7),
        (2915, 13.3),
        (2957, 15.9),
        (3006, 24.6),
        (3039, 37.2),
        (3078, 29.5),
        (3127, 20),
        (3184, 13.6),
        (3222, 19),
        (3257, 23),
        (3328, 14.5),
        (3383, 12.8),
        (3478, 12.3),
        (3522, 13.6),
        (3553, 14),
        (3589, 19.1),
        (3630, 24.5),
        (3689, 22.1),
        (3727, 30.8),
        (3746, 29.1),
        (3776, 36.5),
        (3810, 28.1),
        (3843, 13.2),
        (3868, 12.3),
        (3894, 12.9),
        (3924, 16.3),
        (3976, 15.7),
        (4014, 15.4),
        (4057, 16.4),
        (4108, 20.9),
        (4124, 11.8),
        (4182, 12.4),
    ],
}

# In the stadium, different bends share one continuous wall. Also steer
# the escape roads past the interior fold in their cross-sections.
GUIDES = {
    -1: [
        (1140, 1304, [(1217, 175), (1223, 180), (1211, 263)]),
        (1950, 2020, [(884, 882), (895, 899)]),
        (3536, 3600, [(-113, 276), (-151, 270), (-149, 252)]),
        (3758, 3836, [(-127, 160), (-136, 177), (-175, 168), (-190, 149)]),
    ],
    1: [
        (1224, 1351, [(1121, 271), (1123, 285), (1144, 332)]),
        (1953, 2023, [(827, 878), (821, 907), (838, 930)]),
        (3694, 3840, [(-59, 103), (-73, 81), (-89, 71), (-151, 73), (-190, 105)]),
    ],
}


def margins(line, data):
    result = measured_margins(
        line, data, PERIMETER, guides=GUIDES, match=3.8, smooth=5, minimum=9.26
    )
    wall = np.array(result[1]["wall"])
    # Keep the start wall between the recorded fast lane and the grid.
    # Neither perimeter of the service road is a usable divider here.
    ids = np.r_[4108 : len(line), 0:333]
    wall[ids] = np.interp(
        np.arange(len(ids)) + ids[0],
        [
            4108,
            4115,
            4136,
            4169,
            4202,
            4245,
            4320,
            4386,
            4440,
            4505,
            4530,
            4555,
            4561,
            4577,
        ],
        [
            20.3,
            9.65,
            10.8,
            11.4,
            11.1,
            10.66,
            10.35,
            10.15,
            9.98,
            10.36,
            10.94,
            9.87,
            9.15,
            16.4,
        ],
    )
    result[1]["wall"] = wall.round(2).tolist()
    return result


class Mexico:
    radius = 89
    datum = 2226.60

    def __init__(self, line, samples, data):
        self.line = line
        self.data = data
        self.pit = pit_road(line, samples)
        self.margins = margins(line, data)
        with np.load(Path(__file__).with_name("maps") / "Mexico-height.npz") as grid:
            self.origin = grid["origin"]
            self.step = float(grid["step"])
            self.surface = (grid["decimetres"] * 0.1 - self.datum).astype(np.float32)
        # An optical surface model includes the old stadium, rooftops and
        # trees. Use a wide opening for the low park floor, never as banking.
        self.ground = gaussian_filter(
            grey_opening(np.clip(self.surface, -2, 4), size=53), 7
        )
        self.ground = np.maximum(self.ground, -1.45)

    def elevation(self, xy):
        return map_coordinates(
            self.ground, (xy - self.origin).T[::-1] / self.step, order=1, mode="nearest"
        )

    def terrain(self, xy, d, i):
        ground = self.elevation(xy)
        bed = self.line[i, 2] - 0.57
        return bed + (ground - bed) * ease((d - 10) / 27)

    def cut_terraces(self, xy, h):
        cut_terraces(self.line, self.margins, np.zeros_like(self.line), xy, h)

    def infield(self, cover):
        axis = shp.LineString(self.line[:, :2])
        # Short configuration, old banked turn and the north kart circuit.
        auxiliary = shp.union_all(
            [shp.LineString(c).buffer(4.8) for c in self.data["links"]]
        )
        cover.add("practice", auxiliary.difference(axis.buffer(10)), 5)
        cover.add("kart", shp.LineString(self.data["karting"]).buffer(3.16), 4)
        paddock = shp.Polygon([(-81, 9), (246, 52), (246, 188), (192, 273), (-54, 247)])
        apron = shp.Polygon(
            [(-251, 19), (-90, 16), (-50, 19), (-53, 249), (-147, 247), (-254, 214)]
        )
        cover.add("apron", paddock.difference(axis.buffer(10)), 7)
        cover.add("concrete", apron.difference(axis.buffer(10)), 6)
        # Twin athletics ovals north of the start line. Fit the two
        # straights to the mapped athletics lanes and adjacent pitches.
        ovals = [
            shp.LineString([(-440, -193), (-452, -111)]),
            shp.LineString([(-58, -199), (-69, -116)]),
        ]
        track = shp.union_all(
            [p.buffer(46.6).difference(p.buffer(36.5)) for p in ovals]
        )
        cover.add("athletics", track, 6)

    def crowns(self, cover, coast):
        """Find high points in the 2018 park canopy. Exclude stadiums and hardstanding."""
        heights = gaussian_filter(self.surface, 0.72) - self.ground
        peaks = (
            (maximum_filter(heights, size=5) == heights)
            & (heights > 4.6)
            & (heights < 30)
        )
        y, x = np.where(peaks)
        xy = self.origin + np.c_[x, y] * self.step
        h = heights[y, x]
        dist = cKDTree(self.line[:, :2]).query(xy)[0]
        keep = (dist > 12) & (dist < 650)
        for polygon in (
            coast,
            *(
                cover.regions[key]
                for key in [
                    "kart",
                    "practice",
                    "apron",
                    "concrete",
                    "carpark",
                    "street",
                    "path",
                    "court",
                    "athletics",
                    "oval",
                ]
            ),
            shp.box(820, 122, 1075, 417),
            shp.box(-696, 16, -460, 201),
            shp.box(-116, -66, 256, 25),
            shp.box(-247, -89, -114, -21),
        ):
            keep &= ~shp.contains_xy(polygon, *xy.T)
        buildings = shp.STRtree(
            [
                shp.Polygon(row[-1])
                for key in ("structures", "buildings")
                for row in self.data[key]
            ]
        )
        covered, _ = buildings.query(shp.points(xy), predicate="dwithin", distance=3)
        keep[covered] = False
        return np.c_[xy, np.clip(h, 5.4, 23.6)][keep].round(2).tolist()

    def blocks(self, cover):
        """Recover missing urban mass from the DSM inside road-bounded blocks.

        A rectangle is an estimate of a group of roofs, not a surveyed lot.
        Require persistent returns and stay off every known road and structure.
        """
        extent = shp.box(-1470, -1570, 2700, 2170)
        park = shp.Polygon(
            [
                (-802, -230),
                (-323, -318),
                (1420, -55),
                (1490, 162),
                (1188, 695),
                (1092, 771),
                (861, 1158),
                (710, 1147),
                (647, 920),
                (489, 820),
                (297, 752),
                (-370, 502),
                (-822, 444),
            ]
        )
        roads = cover.regions["street"].buffer(0.82, quad_segs=1)
        city = extent.difference(park).difference(roads)
        lots = shp.get_parts(city)
        lots = lots[shp.area(lots) > 171]
        rectangles = shp.oriented_envelope(lots)
        pts = shp.get_coordinates(rectangles).reshape(-1, 5, 2)
        centres = []
        owners = []
        for idx, p in enumerate(pts):
            u, v = p[1] - p[0], p[3] - p[0]
            w, h = np.linalg.norm([u, v], axis=1)
            if min(w, h) < 6:
                continue
            cols, rows = np.ceil([w / 21, h / 17]).astype(int)
            i, j = np.mgrid[0:cols, 0:rows].reshape(2, -1)
            u, v = u / cols, v / rows
            owners.append(np.full(len(i), idx))
            c = p[0] + np.outer(i + 0.5, u) + np.outer(j + 0.5, v)
            centres.append(c[:, None] + np.array([-u - v, u - v, u + v, -u + v]) * 0.48)
        cell = np.vstack(centres)
        tree = shp.STRtree(lots)
        a, b = tree.query(shp.polygons(cell), predicate="within")
        cell = cell[a[np.concatenate(owners)[a] == b]]
        shapes = [shp.Polygon(ring).buffer(0) for _, _, ring in self.data["buildings"]]
        shapes.extend(
            cover.regions[key] for key in ("carpark", "court", "oval", "forest")
        )
        collision = shp.STRtree(shapes).query(
            shp.polygons(cell), predicate="intersects"
        )[0]
        cell = np.delete(cell, np.unique(collision), axis=0)
        i, j = np.mgrid[0.09:0.92:0.2, 0.09:0.92:0.2].reshape(2, -1)
        xy = (
            cell[:, 0:1]
            + (cell[:, 1:2] - cell[:, 0:1]) * i[None, :, None]
            + (cell[:, 3:4] - cell[:, 0:1]) * j[None, :, None]
        )
        above = map_coordinates(
            self.surface - self.ground,
            (xy.reshape(-1, 2) - self.origin).T[::-1] / self.step,
            order=1,
            mode="nearest",
        ).reshape(len(cell), -1)
        low, med, high = np.percentile(above, [22, 50, 78], axis=1)
        valid = (low > 2.9) & (med > 3.77) & (high - low < 9.6)
        h = np.clip(0.5 * med + 0.5 * high, 3.45, 48)
        return np.column_stack([h[valid], cell[valid].reshape(-1, 8)]).round(2).tolist()

    def populate(self, result, cover, coast):
        result["margins"] = self.margins
        result["shells"] = self.data["shells"]
        result["metro"] = self.data["metro"]
        result["blocks"] = self.blocks(cover)
        result["fields"] = self.data["pitches"]
        result["crowns"] = self.crowns(cover, coast)
