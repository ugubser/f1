"""Monza Park, the Serraglio underpass, pit exit and 1955 high-speed ring."""

from pathlib import Path
import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d, map_coordinates
from scipy.spatial import cKDTree

if __package__:
    from .margins import normals, measured_margins
    from .reference import match_merges, service_road
else:
    from margins import normals, measured_margins
    from reference import match_merges, service_road


# Ordered from the branch at the junior circuit, clockwise through the
# north and south curves. The two ends return to the active pit straight.
OVAL = (
    1313097098,
    19982933,
    725687995,
    725687994,
    34404729,
    34404730,
    231256008,
    231256009,
    34404638,
    19983025,
    1313098146,
    1313098145,
)


def pit_road(line, samples, data):
    """Bridge the sideways jump at the end of Parabolica using the mapped entry."""
    mapped = np.asarray(data["pit"])
    fixes = np.asarray(samples)[:, :2]
    if (
        len(line) != 5761
        or mapped.shape != (22, 2)
        or fixes.shape != (371, 2)
        or np.linalg.norm(fixes[8] - [-20.5, 394.8]) > 0.5
        or np.linalg.norm(mapped[8] - [-31.9, 471.6]) > 0.5
    ):
        raise ValueError("Recheck Monza pit lane registration")
    # The fast lane runs slightly east of the map at the first boxes.
    approach = mapped[1:11].copy()
    approach[:, 0] += np.linspace(0.5, 2.7, len(approach))
    k = np.arange(586, 664, 3)
    spread = np.interp(k, [586, 601, 630, 652, 661], [4.08, 3.59, 1.62, 0.25, 0.0])
    exit_lane = line[k, :2] + normals(line)[k] * spread[:, None]
    path = np.vstack([line[5480, :2], approach, fixes[8:365], exit_lane])
    lane = np.array(service_road(path, line, pin_ends=True))
    j = np.arange(len(lane))
    weight = np.minimum(1.0, np.minimum(j, j[-1] - j) / 17)
    clean = gaussian_filter1d(lane[:, :2], 4.2, axis=0, mode="nearest")
    lane[:, :2] += weight[:, None] * (clean - lane[:, :2])
    return match_merges(line, lane, (j < 186) | (j > 628), inner=10.0, outer=13.4).round(4)


def old_oval(ways, line):
    """Project the concrete bridge onto both courses, without altering either."""
    parts = dict(ways)
    if set(parts) != set(OVAL):
        raise ValueError("Recheck the high-speed ring")
    road = []
    for key in OVAL:
        a = np.array(parts[key])
        if road and np.linalg.norm(a[0] - road[-1]) > 0.15:
            raise ValueError("Gap in the historic Monza oval")
        road.extend(a[1:] if road else a)
    path = shp.LineString(road)
    main = shp.LineString(line[:, :2])
    crossing = path.intersection(main)
    if crossing.geom_type != "Point" or abs(main.project(crossing) - 3539) > 4:
        raise ValueError("Serraglio underpass moved")
    # Include an exact centre sample where the two centre lines intersect.
    middle = path.project(crossing)
    before, after = round(middle / 2), round((path.length - middle) / 2)
    where = np.r_[np.linspace(0, middle, before + 1), np.linspace(middle, path.length, after + 1)[1:]]
    samples = shp.get_coordinates(shp.line_interpolate_point(path, where))
    xy = gaussian_filter1d(samples, 2.6, axis=0, mode="nearest")
    delta = xy[before] - samples[before]
    xy -= np.exp(-(((where - middle) / 28) ** 2))[:, None] * delta
    return xy, before, round(main.project(crossing))


class Monza:
    radius = 67
    datum = 179.0

    def __init__(self, line, samples, data):
        self.line = line
        self.data = data
        self.pit = pit_road(line, samples, data)
        self.oval, self.bridge, self.underpass = old_oval(data["oval"], line)
        with np.load(Path(__file__).with_name("maps") / "Monza-height.npz") as grid:
            self.origin = grid["origin"]
            self.step = float(grid["step"])
            self.dem = grid["decimetres"] * 0.1 - self.datum

    def elevation(self, xy):
        return map_coordinates(self.dem, (xy - self.origin).T[::-1] / self.step, order=1, mode="nearest")

    def terrain(self, xy, d, i):
        # The ten-metre survey spans the cut below the banking. Follow
        # the actual dive and climb, with steep sides at the abutments.
        ref = self.line[i, 2]
        x, y = xy.T
        h = self.elevation(xy)
        cutting = np.clip((260 - abs(i - self.underpass)) / 125, 0, 1)
        mix = np.clip((d - 25 + 15 * cutting) / (94 - 81 * cutting), 0, 1)
        grade = ref - 0.48
        h = grade + (h - grade) * mix**2 * (3 - 2 * mix)
        # The workshops and grandstands are on a common graded platform.
        u, v = 0.101 * x - 0.99489 * y, 0.99489 * x + 0.101 * y
        pad = np.clip((193 - abs(v - 65)) / 58, 0, 1) * np.clip((441 - abs(u + 91)) / 70, 0, 1)
        h += (2.55 + (u + 267) * 0.0053 - h) * pad
        # The long escape chute cuts across the nearest-station boundary
        # of both turns. Give the intervening wedge a continuous grade.
        at_chute = (x > 26) & (x < 104) & (y < -567) & (y > -805)
        h[at_chute] = np.minimum(h[at_chute], 7.1 - (y[at_chute] + 610) * 0.0054)
        return h

    def infield(self, cover):
        data = self.data
        axis = shp.LineString(self.line[:, :2])
        avenue = shp.LineString(self.oval)
        # The Junior section and the return of the old oval lie alongside
        # the current course. Their colour follows the terrain at the joins.
        links = shp.union_all([shp.LineString(c).buffer(5.3) for c in data["links"]])
        cover.add("practice", links.difference(axis.buffer(9)), 6)
        cover.add("runway", avenue.buffer(7.1).difference(axis.buffer(16)), 8)
        court = shp.Polygon(
            [(-16, 326), (36, -108), (188, -101), (241, 16), (213, 309), (103, 313), (54, 362), (6, 376)]
        )
        cover.add("apron", court.difference(axis.buffer(14)), 8)
        pad = shp.Polygon(data["helipad"]).buffer(0)
        cover.add("concrete", pad, 4)
        pool = next(shp.Polygon(p).buffer(0) for p in data["pools"] if -72 < p[0][0] < -29 and p[0][1] < -170)
        cover.add("tiles", pool.buffer(2.3), 5)
        cover.add("pool", pool, 4)
        river = shp.union_all([shp.LineString(p) for p in data["river"]])
        channel = river.intersection(shp.box(-1370, -2250, 2250, 2220)).buffer(6.82, quad_segs=3)
        cover.add("channel", channel, 6)

    def populate(self, result, cover, coast):
        result["margins"] = margins(self.line, self.data)
        result["oval"] = dict(
            points=self.oval.round(3).tolist(), bridge=self.bridge, underpass=self.underpass
        )
        for key in ("helipad", "tunnels", "walkways"):
            result[key] = self.data[key]
        result["podium"] = list(shp.Polygon(self.data["podium"]).centroid.coords[0])
        # Woodland, dirt roads, golf greens and the old oval share the
        # same park. Clear every service route before placing tree meshes.
        woods = np.asarray(cover.woodland(self.line, seed=27, near=276, reach=915, spacing=9.5)).reshape(
            -1, 2
        )
        ok = ~shp.contains_xy(coast, *woods.T)
        for name in ("practice", "apron", "pool", "channel"):
            ok &= ~shp.contains_xy(cover.regions[name].buffer(1.72), *woods.T)
        ok &= cKDTree(self.oval).query(woods)[0] > 10.9
        result["woodland"] = woods[ok].tolist()


def margins(line, data):
    """The park wall is much farther back than the race-weekend barriers."""
    # fmt: off
    anchors = {
        -1: [
            (0,16.73),(108,15.02),(238,12.59),(296,11.25),(325,12.51),(461,11.8),
            (536,11.84),(652,12.09),(745,13.06),(831,14.91),(862,18.35),
            (879,29.8),(892,52.8),(907,32.7),(919,17.41),(946,14.78),(971,13.95),
            (1024,13.59),(1108,12.1),(1210,13.27),(1271,15.65),(1365,23.49),
            (1443,31.79),(1524,34.39),(1663,29.5),(1760,21.9),(1863,14.89),
            (1904,10.97),(1952,10.02),(2034,9.77),(2071,10.96),(2098,17.62),
            (2122,15.47),(2142,12.99),(2161,17.76),(2197,14.68),(2244,13.77),
            (2310,12.5),(2415,11.78),(2445,14.91),(2464,21.88),(2490,41.42),
            (2516,44.88),(2566,37.62),(2612,24.45),(2679,14.7),(2720,12.91),
            (2760,14.49),(2804,34.07),(2827,44.18),(2862,48.5),(2890,39.88),
            (2920,27.22),(2967,15.91),(3048,12.11),(3126,11.28),(3237,10.58),
            (3400,10.47),(3485,10.01),(3539,9.35),(3567,9.81),(3691,10.45),
            (3801,12.38),(3866,13.58),(3894,12.72),(3943,18.97),(3995,26.88),
            (4040,27.09),(4095,15.42),(4135,11.16),(4211,12.06),(4329,13.06),
            (4420,12.91),(4539,13.45),(4708,15.46),(4889,14.46),(4984,14.59),
            (5055,18.09),(5105,39.06),(5139,51.65),(5185,54.76),(5234,50.92),
            (5300,44.74),(5361,42.93),(5471,30.94),(5520,24.53),(5609,19.24),(5700,17.68),
        ],
        1: [
            (0,9.53),(202,13.2),(292,14.58),(316,19.32),(403,18.83),(491,23.9),
            (550,22.47),(630,16.91),(687,14.44),(773,13.9),(843,15.96),
            (871,17.42),(891,13.44),(912,22.04),(927,38.55),(950,33.68),
            (986,25.92),(1030,15.13),(1213,11.79),(1321,9.97),(1450,10.47),
            (1561,10.27),(1688,12.15),(1782,13.39),(1902,15.29),(1975,17.39),
            (2052,20.42),(2088,29.78),(2101,39.76),(2124,22.36),(2151,15.92),
            (2175,11.35),(2259,10.89),(2356,12.64),(2419,14.49),(2480,11.66),
            (2513,10.15),(2580,11.83),(2683,13.52),(2734,14.4),(2813,12.15),
            (2840,10.96),(2884,12.86),(2983,15.47),(3034,13.87),(3123,11.71),
            (3280,10.66),(3464,10.11),(3539,9.39),(3567,10.19),(3656,11.15),
            (3779,13.84),(3839,19.88),(3881,37.27),(3900,50.05),(3925,50.28),
            (3972,44.11),(4006,23.91),(4035,16.58),(4067,20.69),(4101,26.44),
            (4122,28.62),(4178,22.73),(4208,15.54),(4341,13.14),(4429,12.38),
            (4578,13.08),(4664,12.1),(4853,13.43),(4996,13.8),(5075,13.27),
            (5142,12.09),(5194,10.39),(5308,11.21),(5398,11.8),(5456,13.54),
            (5514,17.78),(5582,19.73),(5627,21.37),(5674,9.22),(5746,9.37),
        ],
    }
    # fmt: on
    guides = {
        -1: [(839, 1082, [(37.8, -617.5), (49.8, -776.3)])],
        1: [
            (866, 976, [(77.2, -596.9), (104.5, -594.6), (124.5, -617.9), (119.4, -653.4)]),
            (2051, 2166, [(794.1, -1224.9), (833.6, -1247.4), (841.5, -1281.8)]),
        ],
    }
    return measured_margins(line, data, anchors, guides=guides, smooth=3.4, match=2.94)
