"""Promenade crowds, purple floodlights, event flags and race support."""

from math import sin, tau

import studio as s
from autodrome import equipment
from equipment import Visitors
from floodlights import approaches
from jeddah_paddock import ALLOY, FRAME, U
from jeddah_spectators import BLUE, ROSE, MOON
from jeddah_water import ULTRA
from park import Park, broadleaf
from trackside import Z, attribute, footing

MAUVE = s.mat("Festival · purple", "65287d", 0.49, grain=3)
CYAN = s.mat("Festival · sea", "05ae96", 0.55, grain=5)
GOLD = s.mat("Festival · sunset", "fab253", grain=4)


def pennant(p, index):
    coords = []
    u = s.unit(s.pt(0.92, -0.27))
    mat = (MAUVE, s.green, CYAN, MAUVE)[index % 4]
    for i in range(8):
        for j in range(6):
            face = []
            for x, y in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)):
                a, b = x / 8, y / 6
                coords.append((a, b))
                bend = 0.24 * a * sin(a * 8.54 + 0.77 * b + index * 0.34)
                face.append(p + u * a * 3.91 + s.left(u) * bend - Z * (2.44 * b + 0.21 * a))
            s.poly(face, (s.white if j == 2 else GOLD) if j == i // 2 + 1 else mat)
    attribute(s.flush("Festival · pennants"), coords, "Flags")


def rail(v, lights):
    """Pit-side timing totems. Lower brackets appear only on vertical fences."""
    r = v.road
    for k in range(1, 249, 36):
        u = -s.heading(k)
        p = r.roadside(k, 1, 3.78)
        p.z = v.floor(p) - 0.18
        b = p + Z * 6.48
        s.rod(p, b + Z * 3.27, 0.23, FRAME, 8)
        s.box(b, 2.86, 0.39, 6.7, s.black, u)
        for j in range(3):
            a = b + Z * (2.1 * (j - 1)) - s.left(u) * 0.221
            r.graphics.panel(a, u, 2.62, 2.05, "timing" if j < 2 else "video")
        lights.pool(b, 2.24, 16, (0.56, 0.19, 1), size=6)
        footing(s.flush("Main stand · timing pylon"), "timing pylon", [p])
        v.exclude(p, u, 3.41, 1.47)
    for start, end, d, tile, gap in [
        (5906, 6112, 1, "city", 14),
        (0, 236, -1, "city", 15),
        (270, 444, 1, "city", 14),
        (656, 946, 1, "black", 13),
        (754, 903, -1, "tyre", 23),
        (1875, 2207, -1, "air", 21),
        (3155, 3394, -1, "time", 20),
        (3806, 4091, -1, "sea", 26),
        (4587, 4781, -1, "computer", 21),
        (5336, 5465, -1, "energy", 16),
    ]:
        for k in range(start, end, gap):
            p = r.roadside(k, d, -0.24, 3.67)
            u = r.right[k]
            w = s.left(u)
            s.box(p, 2.29, 0.108, 0.917, s.iron, w)
            r.graphics.panel(p - u * d * 0.078, -w * d, 2.19, 0.856, tile)
            if k % 4 == 0 and tile != "black":
                continue
            # The angled marker is readable from the approaching car.
            a = p - d * u * 0.78 + Z * 1.52
            s.rod(r.roadside(k, d, 0.16, 1.1), p + Z * 1.54, 0.056, s.steel, 5)
            s.rod(p + Z * 1.5, a, 0.051, s.steel, 5)
            s.box(a, 1.21, 0.12, 0.69, s.iron, u)
            r.graphics.panel(a - w * 0.085, u, 1.17, 0.644, tile)
    s.flush("Event · fence brackets")


def avenue(v, lights):
    r = v.road
    for start, end, d, shift in [
        (716, 927, 1, 5.57),
        (1299, 1411, -1, 5.16),
        (1898, 2125, 1, 7.43),
        (3136, 3406, 1, 6.21),
        (3569, 3779, 1, 5.41),
        (4684, 4910, 1, 6.38),
        (5122, 5343, -1, 6.21),
        (5633, 5769, -1, 6.24),
    ]:
        for j, k in enumerate(range(start, end, 17)):
            p = r.roadside(k, d, shift)
            if v.occupied(p, 1.07) or not r.outside(p, 3.6):
                continue
            p.z = v.floor(p) - 0.185
            if p.z < -0.58:
                continue
            b = p + Z * (11.21 + 0.49 * (j % 3))
            s.rod(p, b, 0.119, ALLOY, 7, 0.052)
            s.rod(b, b + Z * 0.18, 0.135, MOON, 8)
            s.box(p + Z * 0.49, 0.88, 0.86, 1.1, s.concrete)
            footing(s.flush("Race weekend · flagpoles"), "flagpoles", [p])
            pennant(b, j)
            v.exclude(p, s.X, 1.47, 1.47)
    # Lamps line both sides of the public streets inland of the main stand.
    approaches(v, FRAME, s.gold)
    for j in range(34):
        x = 2.2 + 20.36 * j
        p = s.pt(54, 88) + x * U
        if v.occupied(p, 0.74) or not r.outside(p, 2):
            continue
        p.z = v.floor(p) - 0.16
        h = 6.87
        s.rod(p, p + Z * h, 0.113, FRAME, 7, 0.076)
        s.box(p + Z * h, 0.19, 0.18, 2.24, ULTRA, U)
        footing(s.flush("East gate · light standard"), "fairground lamps", [p])
        if j % 2 == 0:
            lights.pool(p + Z * h, 2.74, 19, (0.36, 0.23, 1), size=5)


def race_week(v, staff):
    posts = [
        (288, 1),
        (384, 1),
        (486, 1),
        (557, -1),
        (695, 1),
        (821, -1),
        (937, 1),
        (1012, -1),
        (1117, 1),
        (1211, -1),
        (1363, 1),
        (1468, -1),
        (1586, 1),
        (1714, -1),
        (1795, 1),
        (1921, -1),
        (2132, 1),
        (2246, -1),
        (2312, 1),
        (2420, 1),
        (2498, -1),
        (2705, 1),
        (2904, -1),
        (3031, 1),
        (3121, -1),
        (3294, 1),
        (3402, -1),
        (3537, -1),
        (3645, 1),
        (3793, -1),
        (3962, 1),
        (4062, -1),
        (4216, 1),
        (4311, -1),
        (4446, 1),
        (4584, -1),
        (4777, 1),
        (4968, -1),
        (5117, 1),
        (5257, -1),
        (5374, 1),
        (5477, 1),
        (5545, -1),
        (5765, 1),
        (5899, 1),
        (6048, 1),
    ]
    cameras = [
        (324, 1),
        (459, 1),
        (775, 1),
        (911, -1),
        (998, 1),
        (1097, -1),
        (1358, -1),
        (1442, 1),
        (1765, 1),
        (1957, -1),
        (2292, 1),
        (2429, 1),
        (2559, -1),
        (2788, 1),
        (3012, -1),
        (3140, 1),
        (3364, -1),
        (3567, -1),
        (3684, 1),
        (3787, -1),
        (3974, -1),
        (4273, 1),
        (4382, 1),
        (4716, 1),
        (5071, -1),
        (5229, 1),
        (5360, -1),
        (5494, 1),
        (5551, 1),
        (5810, 1),
    ]
    access = [
        (769, 1, 12),
        (981, 1, 7.8),
        (1345, -1, 9.7),
        (1623, -1, 8.32),
        (1765, 1, 10.31),
        (2223, 1, 9.57),
        (2493, 1, 7.33),
        (2653, -1, 8.51),
        (3077, -1, 8.26),
        (3239, 1, 10.51),
        (3623, -1, 6.85),
        (3915, 1, 9.21),
        (4456, 1, 11.6),
        (4875, -1, 9.7),
        (5271, 1, 8.61),
        (5587, -1, 10),
        (5933, 1, 8.14),
    ]
    equipment(v, staff, posts, cameras, access)


def market(v, lights):
    """Vendors on the pedestrian spine, access plaza and festival lawn."""
    for cx, cy, az, count in (
        (64, 17, -1.251, 19),
        (-60, -274, 0.28, 9),
        (-214, -827, 0.13, 8),
        (-205, -1102, -1.54, 18),
        (-250, -1250, 0.26, 9),
        (-345, -1439, 0.38, 7),
        (-145, -1925, -1.53, 15),
        (-297, -1824, -1.41, 6),
        (-205, -100, 0.7, 5),
        (-283, 50, 1.54, 7),
        (4, 323, -0.57, 7),
        (-18, 377, -0.57, 6),
        (67, 513, 0, 4),
        (-150, -2291, 0, 16),
    ):
        u = s.az(az)
        for j in range(count):
            p = s.pt(cx, cy) + u * (j - count * 0.5) * 8.44
            if v.occupied(p, 5.6) or not v.road.outside(p, 9):
                continue
            points = [p + u * x + s.left(u) * y for x in (-3.93, 3.93) for y in (-3.93, 3.93)]
            heights = [v.floor(a) for a in points]
            if (
                min(heights) < -0.43
                or max(heights) - min(heights) > 0.68
                or any(v.occupied(a, 0.4) for a in points)
            ):
                continue
            p.z = v.floor(p)
            v.tent(p, 7.84, 7.82, u, 3.54)
            a = p - s.left(u) * 3.9 + Z * 1.83
            s.box(a, 6.83, 0.19, 2.64, s.nightglass, u)
            s.box(a + Z * 1.32, 7.91, 0.22, 0.18, MOON if j % 2 else ROSE, u)
            v.graphics.panel(a - s.left(u) * 0.111 + Z * 0.2, u, 6.53, 1.75, "banner" if j % 3 else "view")
            if j % 3 == 1:
                lights.pool(a + Z * 5.1, 3.78, 22, (0.47, 0.38, 1), size=13)
    s.flush("Village · peaked hospitality tents")


def concert(v, lights):
    # The long mapped building is an outdoor concert zone. Keep the arena
    # open and use a raised stage, trusses and audience platforms at its end.
    c = s.pt(-116, -2606)
    u = s.az(0.23)
    w = s.left(u)
    v.exclude(c, u, 139, 81)
    s.box(c + Z * 1.17, 104, 27.2, 3.89, s.iron, u)
    s.box(c + w * 10.21 + Z * 12.7, 102, 4.22, 20.08, s.black, u)
    for k in (-1, 0, 1):
        width = 46 if k == 0 else 18
        p = c + u * k * 36.8 + w * 7.87 + Z * 13.45
        s.box(p, width + 0.73, 1.09, 17.44, FRAME, u)
        v.graphics.panel(p - w * 0.61, u, width, 16.92, "view" if not k else "video")
    feet = []
    for i in range(7):
        p = c + u * (i - 3) * 17
        for d in (-1, 1):
            q = p + w * d * 13
            foot = q.copy()
            foot.z = v.floor(q) - 0.13
            feet.append(foot)
            for k in (-1, 1):
                a = q + u * k * 0.61
                s.rod(foot + u * k * 0.61, a + Z * 25.4, 0.12, FRAME, 6)
                for j in range(16):
                    s.rod(a + Z * j * 1.56, a + Z * (j + 1) * 1.56 - u * k * 1.22, 0.075, ALLOY, 5)
        s.rod(p - w * 13 + Z * 24.7, p + w * 13 + Z * 24.7, 0.28, FRAME, 6)
        s.box(p - w * 13 + Z * 24.85, 15.4, 0.68, 0.39, ROSE if i % 2 else BLUE, u)
    s.box(c + Z * 25.51, 105, 28.1, 0.79, s.slate, u)
    footing(s.flush("Concert stage · LED screens and trusses"), "concert piers", feet)
    for j in range(-2, 3):
        a = c + u * j * 20 - w * 16 + Z * 18
        lights.pool(a, 8.41, 46, (0.81, 0.12, 0.65) if j % 2 else (0.09, 0.43, 1), size=12)
    for j in range(4):
        a = c - w * (24 + j * 11.2)
        s.box(a, 90, 9.5, 0.82, s.iron, u)
        s.flush("Fan zone · viewing platform")["support_layer"] = "stage"
        for k in (-1, 0, 1):
            v.crowd.row(a + u * k * 30 + Z * 0.41, u, 27.68, 0.77, True, "stage")


def illumination(v, lights):
    # On the park side, angled bands of synchronized colour pick out the
    # low pavilions visible across the water from the grandstand.
    for base, angle, n in [(s.pt(-140, 458), -0.81, 8), (s.pt(-335, -736), -1.03, 7)]:
        u = s.az(angle)
        w = s.left(u)
        for k in range(n):
            p = base + u * 18.9 * (k - n / 2)
            if not v.road.outside(p, 12) or v.occupied(p, 9) or v.floor(p) < -0.4:
                continue
            p.z = v.floor(p)
            v.exclude(p, u, 18.4, 15.1)
            s.box(p, 17.86, 14.61, 0.61, FRAME, u)
            peak = p + Z * (10.63 if k % 2 else 14.11)
            points = []
            for j in range(6):
                a = p + s.az(tau * j / 6 + angle) * 8.43
                b = a + Z * (4.15 if j % 2 else 6.12)
                s.rod(a, b, 0.136, FRAME)
                s.rod(b, peak, 0.122, ULTRA)
                points.append(b)
            for a, b in s.ring(points):
                s.poly([a, b, peak], MAUVE)
                s.rod(a, b, 0.12, ULTRA, 6)
            lights.pool(p + w + Z * 7.42, 6.19, 27, (0.79, 0.038, 1), size=12)
        s.flush("Promenade · folded festival roofs")


def trees(v, lights):
    park = Park(v, broadleaf)
    for a, b, d, t, y, h in [
        (42, 264, 1, 28.7, 12, 11.4),
        (288, 422, 1, 11.1, 11, 11.3),
        (641, 912, -1, 16.3, 16, 9.1),
        (653, 928, 1, 9.4, 12, 11.5),
        (883, 1104, -1, 10.3, 9, 7.9),
        (1234, 1388, 1, 11.3, 11, 9.7),
        (1429, 1613, -1, 6.7, 12, 10.85),
        (1606, 1889, 1, 12.8, 12, 9.75),
        (1840, 2266, 1, 8.1, 15, 10.23),
        (2048, 2244, -1, 11.64, 11, 9.24),
        (2315, 2437, 1, 14.9, 14, 9.35),
        (2498, 2783, 1, 12.71, 11, 10.6),
        (2756, 2984, -1, 8.56, 15, 11.2),
        (2846, 3042, 1, 8.91, 10, 9.32),
        (3077, 3201, 1, 8.14, 11, 8.47),
        (3236, 3491, -1, 8.47, 11, 10.4),
        (3488, 3882, 1, 12.42, 13, 8.36),
        (3831, 4101, -1, 7.44, 12, 9.53),
        (4086, 4208, 1, 27.3, 14, 8.64),
        (4322, 4511, 1, 14.48, 13, 8.72),
        (4521, 4693, -1, 11.2, 12, 9.53),
        (4736, 5136, 1, 11.76, 11, 9.85),
        (5090, 5346, -1, 15.22, 11, 8.23),
        (5320, 5590, 1, 9.6, 12, 10.59),
        (5600, 5800, -1, 13.8, 16, 9.55),
        (5830, 6089, 1, 13.5, 16, 11.05),
    ]:
        park.avenue(a, b, d, t, y, h, True)
    for x, y, _ in s.data["trees"]:
        park.plant(s.pt(x, y), s.uniform(7, 12), True)
    for cx, cy, rx, ry, n in [
        (-165, -346, 23, 52, 41),
        (-258, -283, 28, 21, 18),
        (-321, -1136, 33, 44, 28),
        (-247, -1286, 54, 46, 29),
        (-390, -2100, 39, 99, 48),
        (-319, -1959, 29, 23, 22),
        (-199, -2227, 38, 55, 43),
        (-168, -88, 35, 41, 24),
        (24, 276, 26, 78, 33),
        (41, 462, 41, 88, 37),
        (-103, 443, 61, 38, 31),
        (-202, 268, 27, 68, 19),
    ]:
        for j in range(n):
            p = s.pt(cx + s.uniform(-rx, rx), cy + s.uniform(-ry, ry))
            ob = park.plant(p, s.uniform(6, 11.3), j % 4 != 3)
            if ob and j % 8 == 0:
                lights.pool(ob.location + Z * 3, 2.56, 13, (0.09, 1, 0.27), size=5)
    for a, b, d in (
        (1304, 1434, 1),
        (1667, 1852, 1),
        (2146, 2241, -1),
        (2452, 2737, 1),
        (2772, 2974, 1),
        (3806, 3951, 1),
        (4535, 4615, 1),
        (5201, 5356, -1),
        (5530, 5696, 1),
    ):
        park.undergrowth(a, b, d, 4.75, 4)


def vehicle_park(v, lights):
    cars = Visitors(v)
    for x, y, w, cols, rows in [
        (49, -77, U, 51, 3),
        (118, -159, U, 61, 4),
        (88, -522, s.Y, 44, 3),
        (-110, -1524, s.Y, 58, 3),
        (-86, -2011, s.Y, 47, 4),
        (-210, -2457, s.Y, 56, 3),
        (134, 121, U, 54, 3),
        (155, 315, s.Y, 33, 2),
        (271, 573, s.X, 37, 2),
    ]:
        p = s.pt(x, y)
        cars.field(p, w, cols, rows, 0.69)
        v.exclude(p, w, cols * 3.12, rows * 15.34)
        lights.pool(p + Z * 21.16, 4.14, 66, (0.97, 0.83, 0.69), size=34)


def build(v, lights, staff):
    s.group("11   /   Festival and service roads")
    rail(v, lights)
    concert(v, lights)
    race_week(v, staff)
    avenue(v, lights)
    market(v, lights)
    illumination(v, lights)
    vehicle_park(v, lights)
    trees(v, lights)
