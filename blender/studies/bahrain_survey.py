"""Sakhir at GP length. Coordinates are metres east, south and up."""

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


def ease(x):
    u = np.clip(x, 0, 1)
    return u * u * (3 - 2 * u)


def pit_road(line, samples, data):
    """Join the mapped approach to the stationary fixes along the service road."""
    entry = np.asarray(data["pit"])
    fixes = np.asarray(samples)[:, :2]
    if (
        len(line) != 5339
        or entry.shape != (20, 2)
        or fixes.shape != (328, 2)
        or np.linalg.norm(entry[5] - [-11.3, 349]) > 12
        or np.linalg.norm(fixes[0] - [-18.1, 201.7]) > 0.4
    ):
        raise ValueError("Recheck Sakhir pit alignment")
    # At station 5254 the first samples go backwards along the straight
    # before snapping to the pit speed line. Split sooner, as at the oval
    # junction, leaving the actual service positions and exit trace in place.
    k = np.arange(5020, 5110, 4)
    off = 14.25 * ease((k - 5020) / 87)
    split = line[k, :2] + off[:, None] * normals(line)[k]
    trajectory = np.vstack([split, entry[6:13], fixes[18:323], line[515, :2]])
    lane = np.asarray(service_road(trajectory, line, pin_ends=True))
    j = np.arange(len(lane))
    smooth = gaussian_filter1d(lane[:, :2], 4.65, axis=0, mode="nearest")
    lane[:, :2] += (smooth - lane[:, :2]) * ease(np.minimum(j, j[-1] - j) / 18)[:, None]
    lane[:, 2] = gaussian_filter1d(lane[:, 2], 7.5, mode="nearest")
    lane = match_merges(line, lane, (j < 200) | (j > 660), inner=10.1, outer=14)
    return lane.round(4)


# Distances from the driven lap to the two sides. The outer circuit goes
# straight on at T4. Keep its fence outside the GP runoff. The long walls at
# the paddock and most of the temporary returns are absent from the site map.
# fmt: off
PERIMETER = {
    -1: [
        (0,12.3),(164,13.4),(315,14.6),(361,15.4),(440,16.3),(574,17.9),
        (624,18.1),(650,19.7),(665,24),(676,39),(685,72),(694,96),(699,75),
        (708,47),(723,36),(750,43),(786,43),(842,33),(880,29),(920,30),
        (968,29),(1030,17),(1084,16),(1193,15),(1320,14.5),(1426,15.7),
        (1454,18),(1467,33),(1483,75),(1500,91),(1531,79),(1591,57),
        (1645,35),(1713,33),(1778,36),(1820,54),(1874,93),(1936,102),
        (1999,91),(2063,74),(2110,47),(2147,31),(2169,42),(2186,73),
        (2206,50),(2240,28),(2312,17),(2366,21),(2433,27),(2499,26),
        (2557,27),(2611,27),(2648,20),(2716,19),(2760,17),(2838,11.7),
        (2976,11.2),(3038,15),(3131,16),(3256,18),(3322,17),(3369,17),
        (3400,23),(3472,21),(3531,16),(3583,14),(3632,11.4),(3672,22),
        (3741,59),(3809,105),(3851,63),(3906,58),(3977,61),(4023,81),
        (4080,65),(4173,44),(4262,22),(4381,16),(4540,16),(4759,18),
        (4796,32),(4830,88),(4855,87),(4884,55),(4915,35),(4966,20),
        (5010,13),(5186,12.2),(5280,12.4),
    ],
    1: [
        (0,9.66),(219,9.53),(368,9.7),(369,24.8),(437,23.4),(508,19),
        (554,17.8),(597,22),(635,27),(651,30),(672,24),(685,18),
        (700,19),(726,35),(757,46),(795,36),(865,25),(900,26),(940,54),
        (966,58),(1031,36),(1093,18),(1154,18),(1246,15.3),(1379,16),
        (1434,14),(1476,25),(1520,37),(1570,32),(1644,24),(1702,32),
        (1740,39),(1798,59),(1855,57),(1900,43),(1949,46),(2022,64),
        (2072,84),(2119,56),(2156,46),(2186,27),(2210,16),(2320,13),
        (2374,12),(2411,12),(2492,10.9),(2538,19),(2577,36),(2619,63),
        (2638,67),(2651,48),(2686,26),(2730,21),(2800,19),(2900,16),
        (3029,14),(3093,12.7),(3200,11.5),(3281,11),(3322,14),(3357,28),
        (3386,81),(3404,111),(3422,97),(3477,71),(3532,59),(3607,34),
        (3674,22),(3730,19),(3788,18.4),(3865,25),(3940,20),(4016,23),
        (4126,22),(4223,16),(4370,14),(4500,11.3),(4600,11.7),(4716,12.8),
        (4761,15),(4800,22),(4830,25),(4868,24),(4910,35),(4980,26),
        (5037,23.6),(5140,23.4),(5210,25.3),(5275,25.1),(5276,9.72),(5338,9.66),
    ],
}
# fmt: on


def margins(line, data):
    guides = {
        -1: [
            (648, 739, [(-1, -584), (4, -653), (28, -669), (72, -663), (82, -617)]),
            (1880, 2030, [(484, -46), (464, -40)]),
            (2602, 2681, [(245, -363), (241, -365), (238, -364)]),
        ],
        1: [
            (620, 748, [(35, -520), (36, -538), (41, -542), (47, -540), (51, -531)]),
            (1750, 1895, [(543, -216), (524, -209)]),
            (2128, 2245, [(279, -19), (277, -8), (273, -4), (270, -6), (268, -16)]),
        ],
    }
    profiles = measured_margins(line, data, PERIMETER, guides=guides, minimum=9.38, match=3.8, smooth=4.2)
    # Retain the two free-standing ends of the pit wall on the straights.
    wall = profiles[1]["wall"]
    a, b = np.array(PERIMETER[1]).T
    for start, stop in ((5276, len(line)), (0, 369), (369, 397), (5248, 5276)):
        wall[start:stop] = np.interp(np.arange(start, stop), a, b).round(2).tolist()
    return profiles


class Sakhir:
    """Blend the laser-flat pit compound into the undulating desert."""

    datum = 10.0
    radius = 125

    def __init__(self, line, samples, terrain, data):
        self.line, self.data = line, data
        self.pit = pit_road(line, samples, data)
        self.margins = margins(line, data)
        self.origin = np.asarray(terrain[:2])
        self.dem = np.reshape(terrain[2:], (81, 81)).astype(float) - self.datum

    def elevation(self, xy):
        return map_coordinates(self.dem, (xy - self.origin).T[::-1] / 64, order=1, mode="nearest")

    def terrain(self, xy, d, i):
        grade = self.line[i, 2] - 0.48
        raw = self.elevation(xy)
        x, y = xy.T
        # The ridge beyond the outer layout should still be visible above
        # the barrier at Turns 12 and 13. Keep the edge of the paved bench.
        ridge = np.exp(-(((x - 849) / 95) ** 2) - ((y - 163) / 230) ** 2)
        h = grade + (raw + ridge * 4.5 - grade) * ease((d - 29) / 92)
        station = 116.5 + 0.044 * x - 0.999 * y
        across = 8.1 + 0.999 * x + 0.044 * y
        # Pit buildings, Beyon and the two drag lanes on a common terrace.
        flat = ease((191 - abs(across - 46)) / 47) * ease((535 - station) / 155) * ease((station + 305) / 103)
        h += (-0.26 + 0.0041 * np.maximum(0, station - 210) - h) * flat * ease((d - 8) / 19)
        return h

    def cut_terraces(self, xy, h):
        cut_terraces(self.line, self.margins, np.zeros((len(self.line), 2)), xy, h)

    def infield(self, cover):
        axis = shp.LineString(self.line[:, :2])
        links = [shp.LineString(c).buffer(5.53) for c in self.data["short"].values()]
        drag = [shp.LineString(c).buffer(5) for c in self.data["drag"].values()]
        apron = shp.Polygon([(7, 207), (130, 198), (154, -320), (26, -325)])
        plaza = shp.Polygon([(-32, 243), (-284, 208), (-224, -335), (-32, -370)])
        cover.add("concrete", plaza.difference(axis.buffer(13)), 8)
        cover.add("apron", apron.difference(axis.buffer(13)), 7)
        # Short courses and the quarter mile are inactive during the Grand Prix.
        cover.add("practice", shp.union_all(links + drag).difference(axis.buffer(10)), 5)
        cover.add("kart", shp.union_all([shp.LineString(c).buffer(4.3) for c in self.data["karting"]]), 4)

    def populate(self, result, cover, coast):
        result["margins"] = self.margins
        for field in ("landmarks", "karting", "drag"):
            result[field] = self.data[field]
        result["boulevards"] = [r for r in self.data["roads"] if r[0] >= 6.7]
