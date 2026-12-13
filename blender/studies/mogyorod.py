"""Hungaroring · the Mogyoród valley, pit road and cross sections."""

import numpy as np
from scipy.ndimage import gaussian_filter1d

if __package__:
    from .margins import cross_sections, fairing, normals
    from .reference import match_merges, service_road
    from .relief import terraces
else:
    from margins import cross_sections, fairing, normals
    from reference import match_merges, service_road
    from relief import terraces


def pit_road(line, samples, data):
    """Recover the bend preceding the first usable pit trace.

    The position channel changes to the service lane partway through
    the final turn. Fit the fork to the mapped lane until it converges
    with the measured samples, then keep the trace along the garages.
    """
    raw = np.asarray(samples)
    path = np.asarray(data["pit"])
    if (
        len(line) != 4330
        or path.shape != (67, 2)
        or raw.ndim != 2
        or len(raw) != 357
        or raw.shape[1] < 2
        or np.linalg.norm(raw[31, :2] - [418, 280]) > 5
        or np.linalg.norm(path[0] - [334, 109]) > 2
    ):
        raise ValueError("Recheck the pit entrance at Turn 14")
    raw = raw[:, :2]
    u = normals(line)
    stations = np.arange(3776, 3897, 4)
    spread = np.interp(stations, [3776, 3788, 3833, 3878, 3896], [0.0, 1.0, 10.9, 16.9, 17.9])
    entry = line[stations, :2] + u[stations] * spread[:, None]
    # Geometric merge and end of pit speed restriction are distinct.
    leaving = np.arange(292, 409, 4)
    offsets = np.interp(leaving, [292, 306, 335, 359, 386, 396, 408], [14.65, 13.59, 9.24, 6.11, 2.34, 0.61, 0.0])
    exit = line[leaving, :2] + u[leaving] * offsets[:, None]
    plan = np.vstack([entry, path[1:32], raw[28:313], exit])
    lane = np.asarray(service_road(plan, line, pin_ends=True))
    j = np.arange(len(lane))
    smooth = gaussian_filter1d(lane[:, :2], 3.0, axis=0, mode="nearest")
    lane[:, :2] += (smooth - lane[:, :2]) * np.clip(np.minimum(j, len(lane) - j - 1)[:, None] / 10, 0, 1)
    return match_merges(line, lane, (j < 154) | (j > len(lane) - 160), inner=9, outer=13).round(4)


def margins(line, data):
    """Event perimeter, separate from the intermittent outer property fence.

    Retain the mapped continuous Armco run from T1A to T2. Fit gaps to
    the 2024 on-car and aerial views using the bleacher toe as an outside
    limit. At the chicane the gravel crosses the service access.
    """
    sections = cross_sections(line, data)
    # fmt: off
    wall={
     -1:[
        (0,9.86),(129,9.86),(235,10.21),(253,13.3),(300,14.35),(365,14.1),
        (412,15.4),(465,14.93),(516,14.44),(540,16),(553,22.24),(566,43),
        (578,62),(590,58.6),(603,43.4),(630,31.65),(656,23.12),(724,19.8),
        (852,15.94),(957,17.36),(1002,14.23),(1054,10.97),(1096,11.78),
        (1143,14.36),(1192,17.7),(1245,33.48),(1279,45.65),(1311,37.8),
        (1367,17.58),(1422,12.92),(1568,13.04),(1660,14.15),(1712,14.63),
        (1750,14.69),(1790,17.12),(1839,24.85),(1906,30.15),(1945,36.9),
        (1996,38.63),(2043,35.42),(2084,26.09),(2133,13.46),(2212,13.3),
        (2262,13.52),(2291,14.34),(2311,25.34),(2339,56.22),(2350,52.39),
        (2369,35.8),(2396,18.46),(2426,15.81),(2475,13.82),(2510,12.7),
        (2533,12.58),(2574,13.1),(2610,14.63),(2645,22.93),(2665,39.82),
        (2681,34.3),(2711,29.25),(2743,20.36),(2808,17.53),(2844,15.02),
        (2890,13.37),(2936,12.45),(2982,12.38),(3018,17.02),(3045,29.79),
        (3065,42.53),(3099,31.52),(3143,21.72),(3178,15.35),(3337,13.84),
        (3390,15.42),(3417,21.05),(3431,45.16),(3446,58.31),(3468,36.47),
        (3484,28.4),(3510,24.16),(3545,19.71),(3574,15.54),(3601,13.95),
        (3655,15.23),(3722,16.06),(3780,14.4),(3820,15.49),(3905,16.1),
        (3956,27.21),(3977,32.05),(4030,32.2),(4063,31.43),(4093,21.36),
        (4133,17.73),(4179,15.48),(4231,14.6),(4291,10.13)],
     1:[
        (0,8.66),(162,8.6),(231,8.54),(262,8.29),(278,8.19),(294,19.4),
        (334,19.82),(392,19.53),(479,17.8),(527,16.52),(562,12.6),
        (590,10.58),(611,11.78),(656,15.72),(708,18),(754,15.27),
        (782,14.5),(825,13.62),(902,11.71),(955,12.94),(1004,16.74),
        (1049,25.68),(1084,34.16),(1108,31.42),(1135,30.13),(1172,27.56),
        (1197,19.49),(1241,13.05),(1272,12.3),(1311,12.84),(1365,13.44),
        (1432,13.6),(1514,15.17),(1597,14.68),(1670,13.38),(1701,17.95),
        (1736,22.83),(1753,32.63),(1778,38),(1804,39.3),(1839,34.45),
        (1905,21.45),(1938,16.18),(1989,14.09),(2040,16.39),(2091,22.01),
        (2136,24.5),(2201,23.7),(2282,18.52),(2316,13.76),(2331,13.75),
        (2350,20.52),(2366,35.71),(2378,36.37),(2402,33.41),(2429,24.15),
        (2476,17.63),(2507,25.06),(2531,33.9),(2549,37.45),(2570,28.45),
        (2620,15.2),(2675,12.3),(2711,13.17),(2757,15.86),(2799,22.18),
        (2839,34.23),(2887,41.28),(2932,38.9),(2968,30.2),(3011,19.23),
        (3047,13.79),(3074,14.92),(3112,16.3),(3157,18.16),(3223,19.41),
        (3316,18.2),(3386,17.41),(3435,12.82),(3455,12.68),(3494,13.7),
        (3551,13.74),(3594,13.02),(3638,14.63),(3664,18.1),(3699,31.36),
        (3717,38.7),(3743,32.48),(3778,28.66),(3814,22.52),(3855,10.71),
        (3884,9.68),(3928,9.72),(3967,9.59),(4004,8.91),(4049,8.9),
        (4092,9.32),(4133,10.18),(4164,11.92),(4205,10.3),(4267,8.81)]
    }
    # fmt: on
    stations = np.arange(len(line))
    for side, cut in sections.items():
        k, offset = np.array(wall[side]).T
        profile = np.interp(stations, k, offset, period=len(line))
        if side < 0:
            actual = np.asarray(cut["wall"])
            known = (stations >= 600) & (stations <= 1099) & (abs(actual - profile) < 5)
            profile[known] = actual[known]
        profile = fairing(profile, 14, minimum=8.13, sigma=5.3)
        cut["wall"] = profile.round(2).tolist()
        near, far = gaussian_filter1d(np.asarray(cut["gravel"]), 2.1, axis=0, mode="wrap").T
        near = np.maximum(near, 8.03)
        far = np.minimum(profile - 0.68, far)
        cut["gravel"] = np.c_[near, np.maximum(near, far)].round(2).tolist()
    return sections


def terrain(points, line, d, i, dem):
    ref = line[i, 2]
    h = ref - 0.49 + (dem - ref) * np.clip((d - 18) / 87, 0, 1)
    h += terraces(
        points,
        line,
        d,
        i,
        [
            (190, 555, -1, 14, 5.42, 28),
            (549, 736, -1, 40, 3.34, 31),
            (827, 1057, 1, 12, 6.45, 16),
            (743, 1023, -1, 15, 4.15, 17),
            (1118, 1309, 1, 17, 3.23, 27),
            (1230, 1346, -1, 32, 5.48, 27),
            (1301, 1717, -1, 13, 3.85, 18),
            (1426, 1682, 1, 14, 6.24, 19),
            (1643, 1792, -1, 13, 5.56, 18),
            (1786, 2010, -1, 30, 3.79, 22),
            (1814, 2051, 1, 18, 3.6, 23),
            (2095, 2365, -1, 14, 6.82, 34),
            (2405, 2665, -1, 14, 4.32, 18),
            (2593, 2857, 1, 18, 2.83, 18),
            (2736, 3004, -1, 12, 4.7, 27),
            (3068, 3221, -1, 20, 5.6, 28),
            (3158, 3451, -1, 14, 4.18, 25),
            (3497, 3608, -1, 20, 4.75, 32),
            (3599, 3776, -1, 14, 3.57, 20),
            (3846, 4081, -1, 26, 5.6, 31),
            (4020, 4299, -1, 18, 9.87, 38),
        ],
    )
    return h


def pit_axes(lane):
    if len(lane) < 723:
        raise ValueError("Missing garage straight")
    u = lane[722, :2] - lane[502, :2]
    length = np.linalg.norm(u)
    if not 211 < length < 225:
        raise ValueError("Check the garage datum")
    u = u / length
    return lane[502, :2], u, np.array([-u[1], u[0]])


def paddock(points, h, service):
    """Bench the workshops and level the rescue centre inside T14."""
    origin, u, v = pit_axes(service)
    x = (points - origin) @ u
    y = (points - origin) @ v
    w = np.minimum.reduce([(x + 99) / 32, (309 - x) / 30, (y + 5) / 18, (88 - y) / 19])
    h += (34 - h) * np.clip(w, 0, 1)
    pad = np.minimum.reduce([(x + 263) / 28, (-67 - x) / 28, (y + 3) / 23, (93 - y) / 17])
    h += (33.04 - h) * np.clip(pad, 0, 1)


def infield(cover, line, data, service):
    import shapely as shp

    origin, u, v = pit_axes(service)
    lot = shp.Polygon(
        [
            origin + x * u + y * v
            for x, y in [
                (-88, 1),
                (299, 1),
                (296, 29),
                (264, 61),
                (50, 67),
                (-72, 61),
                (-74, 47),
                (-112, 42),
                (-112, 7),
            ]
        ]
    )
    ribbon = shp.union_all([shp.LineString(road).buffer(3.32, cap_style="flat") for road in data["karting"]])
    cover.add("practice", ribbon, 9)
    cover.add("paint", ribbon.boundary.buffer(0.115), 9)
    cover.add("apron", lot, 8)
