"""Spa-Francorchamps · the Bus Stop pit entry, Ardennes slopes and gravel beds."""

import numpy as np
import shapely as shp
from scipy.ndimage import gaussian_filter1d

from margins import cross_sections, fairing, follow_wall, normals
from reference import match_merges, service_road


def pit_road(line, samples, survey):
    """Connect the mapped Bus Stop branch to the measured lane.

    The 2024 traces leave the main line after the second apex and then
    point backwards. Norris also retraces ten metres at his box. Keep the
    independent fast lane, omitting the retrace in the pavement only.
    """
    lane = np.asarray(samples)[:, :2]
    entry = np.asarray(survey["pit"])
    if (
        len(lane) != 322
        or np.linalg.norm(lane[67] - [125, 170]) > 3
        or len(entry) != 47
        or np.linalg.norm(entry[0] - line[6684, :2]) > 2
    ):
        raise ValueError("Recheck the Bus Stop and La Source pit survey")
    plan = np.vstack([line[6678, :2], line[6684, :2], entry[1:15], lane[15:66], lane[79:], line[473, :2]])
    result = np.asarray(service_road(plan, line, pin_ends=True))
    j = np.arange(len(result))
    weight = np.clip(np.minimum(j, len(j) - 1 - j) / 9, 0, 1)
    smooth = gaussian_filter1d(result[:, :2], 2.5, axis=0, mode="nearest")
    result[:, :2] += (smooth - result[:, :2]) * weight[:, None]
    # The pit samples repeat an altitude of 44.1 m right through the
    # uphill sector. Fit the apron to the grade of the parallel straight,
    # and ease the transition on the inside of La Source.
    z = result[:, 2]
    soft = gaussian_filter1d(z, 19, mode="nearest")
    z += (soft - z) * weight
    return match_merges(line, result, (j < 90) | (j > len(j) - 127), inner=9, outer=14).round(4)


def margins(line, survey):
    """Measure cross sections to the crash barrier or an inset from the mesh.

    At the two pit lanes, the motorcycle fork and the Bus Stop some rays
    would cross a service road before hitting a wall on another course.
    Keep the wall on the Grand Prix side at these locations.
    """
    sections = cross_sections(line, survey)
    outer = cross_sections(line, {"barriers": survey["fences"], "traps": []})
    # fmt: off
    spans = {
        -1: [
            [(0,14.6),(96,12.96),(152,12.2),(211,15.08),(291,17.49),(328,29.94),
             (349,40.51),(370,32.12),(414,24.04),(496,25.58),(573,25.5)],
            [(969,22),(995,18.05),(1029,22.16),(1068,29.46),(1118,30.17),(1150,34.62),
             (1208,36.36),(1248,35.44),(1306,28.57),(1363,16.19)],
            [(2281,12.22),(2341,18.29),(2373,32.33),(2404,67.6),(2455,75.23),
             (2503,59.13),(2539,34.3),(2580,24.67),(2612,24.47)],
            [(3103,28.41),(3132,27.44),(3177,22.69),(3213,16.46),(3237,13.1),(3275,16.85),(3348,20.24)],
            [(4381,15.18),(4413,26.45),(4459,44.7),(4494,34.3),(4553,32.9),(4612,29.26)],
            [(5634,23.47),(5677,16.32),(5720,11.27),(5844,11.15)],
            [(6497,12.8),(6579,13.6),(6620,18.6),(6649,24.93),(6679,43.34),(6698,37.12),
             (6712,15.67),(6736,13.42),(6778,15.26),(6813,16.57),(6885,15.6),(6957,14.62)],
        ],
        1: [
            [(0,8.45),(105,9.1),(228,10.74),(298,11.21),(333,10.4),(352,13.15),
             (386,15.76),(417,10.6),(465,10.18),(532,9.96),(768,9.38),(941,9.46),(973,10.13),
             (1004,15.8),(1056,26.37),(1096,23.42),(1151,17.21),(1188,18.14),
             (1239,24.9),(1303,24.1),(1358,25.6),(1431,20.4),(1494,10.09)],
            [(2230,14.45),(2310,16.17),(2368,15.12),(2393,17.88),(2431,24.71),
             (2479,23.86),(2524,19.9),(2569,17.05),(2623,13.1),(2672,15.4)],
            [(3122,13.74),(3162,19.13),(3211,28.53),(3246,31.46),(3292,27.09),(3340,15.45),(3393,10.49)],
            [(4363,14.56),(4423,12.63),(4484,11.33),(4544,22.44),(4602,29.27),(4651,16.96),
             (4709,11.77),(4801,11.36),(4892,11.12),(4953,13.85),(5051,11.16),(5160,12.26),(5211,14.28)],
            [(6387,25.58),(6452,22.9),(6512,13.58),(6590,12.58),(6630,15.18),(6659,13.32),
             (6679,12.47),(6707,11.35),(6733,12.37),(6784,14.47),(6821,13.15),(6868,8.32),
             (6901,8.06),(6957,8.45)],
        ],
    }
    # fmt: on
    for side, section in sections.items():
        wall = np.asarray(section["wall"])
        fence = np.asarray(outer[side]["wall"])
        use = (wall <= 0) | ((fence >= 9) & (fence + 3.5 < wall))
        wall[use] = np.maximum(0, fence[use] - 2.12)
        wall[wall > 107] = 0
        for run in spans[side]:
            k, r = np.array(run).T
            part = np.arange(int(k[0]), int(k[-1]) + 1)
            wall[part] = np.interp(part, k, r)
        minimum = np.full(len(line), 10.21)
        if side == 1:
            minimum[(np.arange(len(line)) < 310) | (np.arange(len(line)) > 6828)] = 8.01
            minimum[479:996] = 9.14
        wall = fairing(wall, 17.3, minimum=minimum, sigma=5.3)
        section["wall"] = wall.round(2).tolist()
        near, far = gaussian_filter1d(np.asarray(section["gravel"]), 1.8, axis=0, mode="wrap").T
        near = np.maximum(near, 7.7)
        far = np.maximum(near, np.minimum(wall - 0.73, far))
        section["gravel"] = np.c_[near, far].round(2).tolist()
    # The diagonal escape road at Les Combes runs along the outside
    # boundary of the site. The next turn would project back across it.
    west = line[:, :2] - normals(line) * np.asarray(sections[-1]["wall"])[:, None]
    sections[-1]["course"] = {
        **follow_wall(west, 2375, 2525, [(910, 1487), (908, 1510), (905, 1527), (900, 1551)]),
        **follow_wall(west, 6682, 6733, [(133.1, 262), (137.5, 274.3), (141.9, 278.5)]),
    }
    return sections


def terrain(points, line, d, i, dem):
    from relief import terraces

    # Cut a shelf for the road, picking up the steep natural hillside on
    # the left of Kemmel and the downhill right edge above Pouhon.
    ref = line[i, 2]
    h = ref - 0.46 + (dem - ref) * np.clip((d - 16) / 58, 0, 1)
    h += terraces(
        points,
        line,
        d,
        i,
        [
            (105, 402, -1, 19, 3.1, 19),
            (467, 781, -1, 23, 4.7, 24),
            (1080, 1315, -1, 34, 4.3, 15),
            (1360, 2209, -1, 14, 5.4, 14),
            (2311, 2512, -1, 42, 5.4, 24),
            (2679, 2980, -1, 11, 4.7, 17),
            (2941, 3110, -1, 33, 5.9, 19),
            (3224, 3349, 1, 30, 4.75, 20),
            (3375, 3726, 1, 16, 5.41, 21),
            (3735, 3966, 1, 38, 4.4, 15),
            (4062, 4379, 1, 27, 4.84, 21),
            (4377, 4566, -1, 34, 4.8, 20),
            (4811, 5224, -1, 32, 4.7, 22),
            (5670, 6494, -1, 14, 5.73, 16),
            (6532, 6757, -1, 24, 2.78, 14),
        ],
    )
    return h


def pit_axes(service):
    forward = service[560, :2] - service[262, :2]
    forward /= np.linalg.norm(forward)
    return service[262, :2], forward, np.array([-forward[1], forward[0]])


def paddock(points, height, service):
    """Grade the garage shelf across the fall towards the second paddock."""
    origin, u, v = pit_axes(service)
    x = (points - origin) @ u
    y = (points - origin) @ v
    end = np.minimum(309, 359 - 1.27 * y)
    weight = np.minimum.reduce([(x + 48) / 28, (end - x) / 17, (y - 7) / 17, (76 - y) / 21])
    # The emergency apron spans two roads at different levels. The terrain
    # nearest to the hairpin would otherwise protrude through its centre.
    island = shp.Polygon([(-98, -212), (-83, -212), (-52, -191), (-75, -145), (-102, -179)])
    inside = shp.contains_xy(island.buffer(2), points[:, 0], points[:, 1])
    height[inside] = np.minimum(height[inside], service[629, 2] - 0.81)
    ramp = np.interp(x + 262, np.arange(len(service)), service[:, 2])
    height += (ramp - 0.46 - height) * np.clip(weight, 0, 1)


def infield(cover, line, data, service):
    """Karting and the alternative motorcycle corner occupy their own clearings."""
    kart = shp.union_all([shp.LineString(p).buffer(3.85, cap_style="flat") for p in data["karting"]])
    cover.add("practice", kart, 9)
    cover.add("paint", kart.boundary.buffer(0.105), 10)
    moto = shp.LineString(data["moto"]).buffer(6.8)
    origin, u, v = pit_axes(service)
    pad = shp.Polygon(
        [
            origin + u * x + v * y
            for x, y in [(-71, 2), (337, 2), (353, 11), (336, 30), (301, 57), (279, 69), (103, 91), (-56, 96)]
        ]
    )
    cover.add("apron", moto.union(pad).difference(shp.LineString(line[:, :2]).buffer(9.5)), 8)
