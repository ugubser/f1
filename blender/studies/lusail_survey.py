"""The 2024 Lusail perimeter, service route and desert plain, in local metres."""

import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d, map_coordinates

if __package__:
    from .margins import cross_sections, fairing, follow_wall, normals
    from .reference import match_merges, service_road
    from .relief import cut_terraces
else:
    from margins import cross_sections, fairing, follow_wall, normals
    from reference import match_merges, service_road
    from relief import cut_terraces


def ease(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def close_straight(line):
    """Remove the seven repeated metres at the join of Norris’s two timing samples."""
    if len(line) != 5397 or np.linalg.norm(line[-7, :2] - line[0, :2]) > 0.18:
        raise ValueError("Recheck Lusail control line")
    return line[:-7]


def pit_road(line, samples, data):
    """Follow the inside of T16 before the start of the recorded fast lane."""
    entry = np.array(data["entry"])
    fixes = np.asarray(samples)[:, :2]
    if (
        len(line) != 5390
        or entry.shape != (30, 2)
        or fixes.shape != (368, 2)
        or np.linalg.norm(fixes[0] - [209.5, 387.6]) > 0.5
        or np.linalg.norm(entry[0] - [476.0, 432.0]) > 1
    ):
        raise ValueError("Recheck Lusail pit attachments")
    # The current OSM connector turns sharply off a club link. Interpolate
    # the fork from the GP approach, then pick up the surveyed inside curve.
    normal = normals(line)
    k = np.arange(4684, 4764, 4)
    fork = line[k, :2] + (13.55 * ease((k - k[0]) / 86))[:, None] * normal[k]
    # Pit locations only start on the main straight, with a short lateral
    # connector. Ease across the gap between the two registrations.
    k = np.arange(5050, 5186, 5)
    link = line[k, :2] + (18.32 - 1.57 * ease((k - 5050) / 119))[:, None] * normal[k]
    k = np.arange(506, 599, 4)
    exit_lane = line[k, :2] + (10.2 * ease((598 - k) / 101))[:, None] * normal[k]
    plan = np.vstack([fork, entry[8:29], link, fixes[12:360], exit_lane])
    lane = np.asarray(service_road(plan, line, pin_ends=True))
    # Smooth over the long spans between fixes without moving either end.
    j = np.arange(len(lane))
    weight = ease(np.minimum(j, j[-1] - j) / 20)[:, None]
    lane[:, :2] += weight * (gaussian_filter1d(lane[:, :2], 4.4, axis=0) - lane[:, :2])
    lane[:, 2] = gaussian_filter1d(lane[:, 2], 8, mode="nearest")
    lane = match_merges(line, lane, (j < 380) | (j > 1050), inner=10.5, outer=14)
    return lane.round(4)


def margins(line, data):
    """Measure the four mapped fences. Fill openings at the two ends of the pits."""
    profiles = cross_sections(line, {"barriers": data["barriers"], "traps": []})
    for side, profile in profiles.items():
        offsets = np.array(profile["wall"])
        if side == 1:
            # From T14 through T15 the infield fence stops at the club
            # gate. The pit wall faces the start, then the fence resumes.
            for points in [
                [(4160, 14.3), (4250, 15.8), (4345, 22), (4394, 54), (4444, 85), (4476, 114), (4501, 115)],
                [
                    (4660, 85),
                    (4700, 74),
                    (4760, 31),
                    (4814, 22),
                    (4874, 15.1),
                    (4922, 16.2),
                    (4980, 25.3),
                    (5066, 27),
                    (5156, 31),
                    (5199, 30),
                ],
                [(5200, 9.44), (5340, 9.44), (5389, 9.3)],
                [(0, 9.3), (220, 9.15), (413, 9.45)],
                [(414, 26.1), (450, 25.4), (507, 24.8), (582, 19.1), (631, 19.5)],
            ]:
                k, v = np.array(points).T
                j = np.arange(int(k[0]), int(k[-1]) + 1)
                offsets[j] = np.interp(j, k, v)
        wall = fairing(offsets, 52, minimum=9.05, sigma=4.75)
        if side == 1:
            # The first and last pit wall faces are free-standing returns.
            wall[5200:] = offsets[5200:]
            wall[:414] = offsets[:414]
            wall[5180:5200] = offsets[5180:5200]
            wall[414:435] = offsets[414:435]
        profile["wall"] = wall.round(2).tolist()
    # On the insides of T7, T9, T10 and T15, several normals can
    # hit the same piece of fence, in reverse order. Trace the mapped
    # fence independently and fan the sand out from a 10 m hinge.
    guides = {
        1: [
            (2530, 2673, [(691, -613), (688, -602)]),
            (2844, 2956, []),
        ],
        -1: [
            (3025, 3151, [(440, -216), (424, -220), (414, -222), (410, -221), (408, -219)]),
            (4420, 4456, [(637, 251)]),
        ],
    }
    for side, spans in guides.items():
        profile = profiles[side]
        edge = line[:, :2] + side * np.array(profile["wall"])[:, None] * normals(line)
        course = {}
        for start, stop, anchors in spans:
            course.update(follow_wall(edge, start, stop, anchors))
        profile["course"] = course
    return profiles


class Lusail:
    datum = 11
    radius = 127

    def __init__(self, line, samples, terrain, data):
        self.line, self.data = line, data
        self.pit = pit_road(line, samples, data)
        self.margins = margins(line, data)
        self.origin = np.array(terrain[:2])
        self.dem = np.reshape(terrain[2:], (81, 81)).astype(float) - self.datum

    def elevation(self, xy):
        return map_coordinates(self.dem, (xy - self.origin).T[::-1] / 64, order=1, mode="nearest")

    def terrain(self, xy, d, i):
        grade = self.line[i, 2] - 0.49
        h = grade + (self.elevation(xy) - grade) * ease((d - 52) / 135)
        x, y = xy.T
        # Paddock plaza and grandstand foundations share a graded terrace.
        station = 229 - 0.48 * x - 0.877 * y
        across = 0.877 * x - 0.48 * y
        pad = ease(np.minimum(520 - station, station + 195) / 103) * ease((163 - abs(across)) / 54)
        h += (1.61 - station * 0.00285 - h) * pad * ease((d - 9.5) / 22)
        return h

    def cut_terraces(self, xy, h):
        cut_terraces(self.line, self.margins, np.zeros((len(self.line), 2)), xy, h)

    def infield(self, cover):
        axis = shp.LineString(self.line[:, :2])
        short = shp.union_all([shp.LineString(c).buffer(5.65) for c in self.data["links"]])
        cover.add("practice", short.difference(axis.buffer(10)), 5)
        cover.add("kart", shp.LineString(self.data["karting"]).buffer(4.2), 4)
        apron = shp.Polygon([(-178, -468), (6, -195), (198, -128), (377, 244), (271, 346), (-117, -314)])
        cover.add("apron", apron.difference(axis.buffer(13)), 6)
        plaza = shp.Polygon([(-390, -316), (-201, -345), (173, 336), (45, 378), (-278, -113)])
        cover.add("concrete", plaza.difference(axis.buffer(20)), 7)

    def populate(self, result, cover, coast):
        result["margins"] = self.margins
        result["karting"] = self.data["karting"]
        result["skyline"] = self.data["skyline"]
        result["boulevards"] = [row for row in self.data["roads"] if row[0] >= 6.7]
