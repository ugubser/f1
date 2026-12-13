"""Measured clearances, the international pit route and the airfield surface."""

import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d

from margins import cross_sections, fairing
from reference import match_merges, service_road


def pit_road(line, samples):
    """Join the useful part of Sainz's lap 26 stop to the two straights.

    All ten continuous 2024 stop traces jump backwards at Vale. In this
    one the first sample lies at station 5306 and the next at 5261.
    Start the turn-off at the mapped branch before that jump. Keep the
    international lane level past the building while the race track rises.
    """
    lane = np.asarray(samples)
    if len(lane) != 511 or np.linalg.norm(lane[23, :2] - [-330.8, 1484.3]) > 0.25:
        raise ValueError("Recheck the Vale pit entry")
    path = np.vstack([line[5186], lane[26:], line[605]])
    result = np.array(service_road(path, line, pin_ends=True))
    j = np.arange(len(result))
    # The garage sill follows a gentle grade, lower than the track at
    # the Abbey end. Blend it back to the actual road at both ends.
    z = result[:, 2]
    floor = 0.46 + (j - 426) * 0.0013
    merge = np.clip(np.minimum((j - 65) / 286, (len(j) - 35 - j) / 203), 0, 1)
    grade = gaussian_filter1d(z, 28, mode="nearest")
    ease = np.clip(np.minimum(j, len(j) - 1 - j) / 23, 0, 1)
    z += ease * (grade - z)
    z += (floor - z) * merge**2 * (3 - 2 * merge)
    return match_merges(line, result, (j < 110) | (j > 985), inner=8.6, outer=13.5).round(4)


def margins(line, features):
    """Use the wall where present and an inset from the outer fence elsewhere.

    Near the Loop, Brooklands and Club the nearest intersection is sometimes
    across an alternative layout or on the next bend, with no fixed wall
    between them. Resolve each of these windows in station coordinates.
    """
    sections = cross_sections(line, features, reach=150)
    fences = cross_sections(line, {"barriers": features["fences"], "traps": []}, reach=150)
    for side, profile in sections.items():
        wall = np.asarray(profile["wall"])
        fence = np.asarray(fences[side]["wall"])
        limit = np.where(fence > 0, fence - 1.86, 0)
        mask = (wall < 5.5) | ((fence > 0) & (fence < wall - 3.5))
        wall[mask] = limit[mask]
        wall[wall > 120] = 0
        if side == -1:
            spans = [
                [(0, 23.7), (84, 23.75), (143, 21.6), (235, 18.9), (269, 17.88), (310, 19.77)],
                [(349, 26.78), (384, 59), (409, 92), (425, 100), (459, 84), (498, 62.4)],
                [
                    (742, 30.65),
                    (780, 25.1),
                    (808, 26.8),
                    (842, 65),
                    (860, 80),
                    (895, 62.5),
                    (928, 43.7),
                    (961, 21.64),
                    (981, 14.01),
                    (1008, 12.89),
                    (1039, 14.37),
                    (1088, 18),
                    (1138, 15.1),
                    (1198, 13.9),
                    (1222, 16.6),
                    (1254, 34.6),
                    (1285, 37.34),
                ],
                [(1495, 28.1), (1544, 16.44), (1567, 10.43), (1591, 10.8), (1632, 15.7), (1660, 20.81)],
                [(1811, 33.3), (1863, 37.01), (1905, 19.9), (1932, 13.74), (1977, 19.3), (2013, 42.71)],
                [(3978, 60), (4013, 64.72), (4040, 46.7), (4077, 33.2), (4113, 28.01)],
                [(4355, 16.54), (4402, 11.93), (4430, 11.56), (4465, 11.35), (4492, 10.67)],
                [
                    (5227, 47.3),
                    (5299, 43),
                    (5360, 53.52),
                    (5405, 45.71),
                    (5454, 20.02),
                    (5490, 23.67),
                    (5515, 33.2),
                    (5588, 44.7),
                    (5677, 43.25),
                    (5750, 32.19),
                    (5829, 23.7),
                ],
            ]
        else:
            spans = [
                [
                    (0, 10.4),
                    (108, 10.34),
                    (226, 10.52),
                    (285, 10.47),
                    (335, 10.47),
                    (355, 11.26),
                    (383, 14),
                    (413, 18),
                    (442, 19.23),
                    (475, 15.6),
                    (510, 9.48),
                    (531, 9.8),
                    (557, 18.2),
                    (573, 19.11),
                    (611, 25.7),
                    (643, 41.63),
                    (711, 63),
                    (754, 53.5),
                    (805, 24.27),
                    (837, 16.01),
                    (882, 17.2),
                    (912, 26),
                    (940, 29.6),
                    (978, 56),
                    (1004, 58.2),
                    (1030, 48.2),
                    (1106, 42.8),
                    (1156, 43.64),
                    (1204, 60.13),
                    (1260, 63.1),
                    (1302, 62.91),
                ],
                [(1493, 20.2), (1544, 11.27), (1577, 10.19), (1615, 10.65), (1642, 12.1)],
                [
                    (1826, 17.1),
                    (1875, 33),
                    (1913, 48.49),
                    (1940, 51.89),
                    (1970, 46.16),
                    (2024, 27.9),
                    (2063, 15.33),
                    (2120, 11.2),
                    (2168, 10.95),
                    (2207, 12.05),
                    (2244, 15.02),
                    (2320, 26.12),
                    (2379, 24.4),
                    (2411, 15.2),
                    (2456, 10.07),
                    (2499, 9.58),
                    (2580, 9.27),
                    (2740, 9.87),
                    (2872, 10.35),
                    (2957, 11.64),
                    (3008, 10.6),
                    (3039, 12.54),
                    (3074, 22.5),
                ],
                [
                    (3710, 46.3),
                    (3761, 42.5),
                    (3799, 53.43),
                    (3823, 56.67),
                    (3883, 62.24),
                    (3913, 44.2),
                    (3953, 28.5),
                    (4007, 26.56),
                    (4081, 49.4),
                    (4118, 51.32),
                ],
                [
                    (5164, 34.1),
                    (5197, 24),
                    (5244, 19.9),
                    (5277, 17.5),
                    (5306, 9.38),
                    (5346, 12.18),
                    (5386, 17.79),
                    (5405, 19.2),
                    (5437, 34),
                    (5460, 32.15),
                    (5497, 17.5),
                    (5535, 13.2),
                    (5600, 12.1),
                    (5652, 11.9),
                    (5699, 12.23),
                    (5749, 11.46),
                    (5829, 10.4),
                ],
            ]
        for span in spans:
            k, d = np.array(span).T
            ids = np.arange(int(k[0]), int(k[-1]) + 1)
            wall[ids] = np.interp(ids, k, d)
        wall = fairing(wall, 24.0, minimum=9.28, sigma=5.6)
        profile["wall"] = wall.round(2).tolist()
        near, far = gaussian_filter1d(np.asarray(profile["gravel"]), 2.1, axis=0, mode="wrap").T
        start = np.maximum(7.9, near)
        end = np.maximum(start, np.minimum(wall - 0.91, far))
        profile["gravel"] = np.c_[start, end].round(2).tolist()
    return sections


def airfield(cover, line, service, data):
    """Keep runway and training-course paint on the same ground mesh."""
    reserve = shp.LineString(line[:, :2]).buffer(15.2)
    strips = shp.union_all(
        [shp.LineString(p).buffer(width * 0.5, cap_style="flat") for width, p in data["airfield"]]
    )
    cover.add("runway", strips.difference(reserve), 10)
    courses = shp.union_all([shp.LineString(p).buffer(width * 0.5, quad_segs=3) for width, p in data["training"]])
    courses = courses.difference(reserve).simplify(0.19)
    cover.add("practice", courses, 7)
    cover.add("paint", courses.boundary.buffer(0.136, quad_segs=2), 7)
    # The second pit road on the northern straight is used by national
    # events. The F1 garages and the paddock face Hamilton Straight.
    old = shp.union_all([shp.LineString(p).buffer(6.5) for p in data["national"]]).difference(reserve)
    u = service[775, :2] - service[475, :2]
    u /= np.linalg.norm(u)
    n = np.array([-u[1], u[0]])
    p = service[475, :2]
    yard = shp.Polygon(
        [p + u * a + n * b for a, b in ((-26, 2), (347, 2), (347, 78), (229, 137), (20, 137), (-26, 96))]
    )
    cover.add("apron", old.union(yard.difference(reserve)), 7)
