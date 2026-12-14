"""Street lighting, service areas and palm-lined casino approaches."""

import autodrome as track
import studio as s
from equipment import Visitors
from marina_park import avenues, crane
from park import Park, broadleaf, reuse
from trackside import Z, footing
from vegas_lights import CYAN, GOLD, PINK

BLACK = s.mat("Vegas · signal cases", "202121", 0.42, 0.61)
SIGN = s.mat("Vegas · highway signs", "0d6744", 0.41)
LIT = s.neon("Spectrum · walk", "f7f2de", 2.31)


def signals(v):
    """Unlit traffic signals on the public intersections along the route."""
    s.group("10a  /   Street lights and signal heads")
    avenues(v)
    for k, d, label in [
        (714, 1, "Koval Ln"),
        (1094, -1, "Flamingo Rd"),
        (1501, 1, "Westchester Dr"),
        (2416, -1, "Koval Ln"),
        (2686, 1, "Sands Ave"),
        (3138, 1, "Las Vegas Blvd"),
        (3524, -1, "The Venetian"),
        (3894, -1, "Harrah’s"),
        (4114, 1, "Caesars Palace"),
        (4331, 1, "Flamingo Rd"),
        (4413, -1, "Bally’s"),
        (4601, 1, "Bellagio Dr"),
        (4826, -1, "Paris Dr"),
        (5033, 1, "Harmon Ave"),
        (5291, -1, "Harmon Ave"),
        (5644, -1, "Audrie St"),
        (5967, 1, "Koval Ln"),
    ]:
        p = v.road.roadside(k, d, 4.12)
        if v.occupied(p, 1.38) or not v.road.outside(p, 1.29):
            continue
        p.z = v.floor(p) - 0.12
        v.exclude(p, s.X, 1.2, 1.2)
        u = v.road.right[k]
        w = s.left(u)
        high = max(7.42, s.line[k].z - p.z + 7.44)
        top = p + Z * high
        s.rod(p, top + Z * 2.73, 0.195, BLACK, 8, 0.102)
        s.rod(top, top - u * (5.53 * d), 0.146, BLACK, 6, 0.099)
        s.rod(top + Z * 2, top - u * 4.4 * d, 0.061, BLACK, 5)
        s.rod(top + Z * 2.73, top + Z * 3.61 - u * 2 * d, 0.083, BLACK, 6)
        s.box(top + Z * 3.61 - u * 2 * d, 1.16, 0.47, 0.18, LIT, u)
        name = top - u * 1.97 * d - Z * 0.56
        s.box(name, 3.46, 0.18, 0.83, SIGN, u)
        s.label(label, name - w * 0.105, u, 0.346, s.white)
        for x in (4.1, 5.24):
            head = top - u * x * d - Z * 0.68
            s.box(head, 0.58, 0.35, 1.34, BLACK, u)
            for j in (0, 1, 2):
                c = head + Z * (j - 1) * 0.38
                s.rod(c - w * 0.15, c - w * 0.42, 0.16, s.iron, 8)
                s.rod(c - w * 0.41, c - w * 0.434, 0.135, BLACK, 8)
        footing(s.flush("Signals · " + label), "signal poles", [p])


def plaza(v):
    s.group("10b  /   Plaza gates, service areas and parking")
    for x, y, angle, h in [
        (142, -48, 2.86, 42),
        (-186, -213, 4.4, 40),
        (-110, -1566, -0.23, 46),
        (-411, 309, 1.89, 37),
    ]:
        p = s.pt(x, y)
        p.z = v.floor(p) - 0.11
        if v.occupied(p, 5) or not v.road.outside(p, 9):
            continue
        crane(v, p, s.az(angle), h, 36.4)
        v.exclude(p, s.X, 8, 8)
    # Event tents, clear of both the service road and show platforms.
    for k, d, r, n in [
        (35, 1, 68, 15),
        (339, 1, 47, 9),
        (559, -1, 24, 7),
        (757, 1, 38, 6),
        (938, -1, 44, 12),
        (1297, -1, 43, 9),
        (1640, 1, 48, 10),
        (1954, 1, 49, 6),
        (2251, -1, 32, 6),
        (5812, 1, 56, 14),
    ]:
        u = s.heading(k, 26)
        for j in range(n):
            p = v.road.at(k, r * d) + u * (9.76 * (j - (n - 1) * 0.5))
            if v.occupied(p, 6.14) or not v.road.outside(p, 6.72):
                continue
            p.z = v.floor(p)
            v.tent(p, 8.77, 8.41, u, 3.22)
            q = p - s.left(u) * d * 4.23
            s.box(q + Z * 2.83, 8.71, 0.38, 0.37, (s.hot, GOLD, CYAN, PINK)[j % 4], u)
            s.box(q + Z * 1.18, 4.13, 0.2, 2.66, s.nightglass, u)
        s.flush("Entrances and hospitality village")
    parking = Visitors(v)
    for x, y, a, width, rows in [
        (103, 116, 0.824, 29, 6),
        (217, -71, 0.05, 26, 5),
        (-124, -249, 0, 46, 5),
        (-157, -674, 0.034, 47, 4),
        (-416, -756, 0, 33, 3),
        (-390, 326, 0, 58, 4),
        (-477, -1718, 0.089, 39, 4),
        (283, -1104, 0, 28, 3),
    ]:
        parking.field(s.pt(x, y), s.az(a), width, rows, 0.69)


def activity(v, staff):
    s.group("10c  /   Marshals and cameras")
    kit = track.equipment(
        v,
        staff,
        [
            (72, 1),
            (224, 1),
            (288, 1),
            (411, 1),
            (497, -1),
            (555, -1),
            (628, 1),
            (691, 1),
            (789, -1),
            (981, 1),
            (1115, 1),
            (1315, -1),
            (1432, 1),
            (1542, -1),
            (1720, 1),
            (1845, -1),
            (1935, 1),
            (2016, 1),
            (2088, 1),
            (2192, -1),
            (2354, 1),
            (2596, -1),
            (2707, 1),
            (2874, -1),
            (3015, -1),
            (3172, 1),
            (3241, -1),
            (3433, 1),
            (3594, -1),
            (3812, 1),
            (3992, -1),
            (4151, 1),
            (4276, 1),
            (4448, -1),
            (4617, -1),
            (4776, 1),
            (4982, -1),
            (5080, 1),
            (5143, 1),
            (5213, -1),
            (5266, -1),
            (5427, 1),
            (5563, 1),
            (5729, -1),
            (5922, 1),
            (6038, 1),
        ],
        [
            (136, 1),
            (309, 1),
            (604, -1),
            (680, -1),
            (974, 1),
            (1184, 1),
            (1514, -1),
            (1596, 1),
            (1765, -1),
            (1944, -1),
            (2029, 1),
            (2164, -1),
            (2480, -1),
            (2698, 1),
            (2864, -1),
            (3156, -1),
            (3188, 1),
            (3457, -1),
            (3674, 1),
            (3930, -1),
            (4142, -1),
            (4457, 1),
            (4689, -1),
            (4869, 1),
            (5028, -1),
            (5152, 1),
            (5530, -1),
            (5821, 1),
            (5978, 1),
        ],
        [
            (210, 1, 16),
            (325, 1, 15),
            (562, -1, 11),
            (811, 1, 12),
            (1200, -1, 9.7),
            (1443, 1, 21),
            (1964, 1, 40),
            (2196, 1, 17),
            (2731, 1, 26),
            (3194, 1, 18.3),
            (3982, -1, 14),
            (4821, 1, 10.7),
            (5354, -1, 13),
            (5977, 1, 16),
        ],
    )
    # At these five posts the inside fence is closer to the racing line.
    # Move the scaffold behind the full cantilever of the raised mesh.
    for k in (462, 1832, 2314, 3278, 5227):
        kit.place(kit.camera, v.road.roadside(k, 1, 5.34), -s.heading(k), 3.2, 2.84)
    for k, d, off in [
        (227, 1, 9),
        (346, 1, 16),
        (498, -1, 12),
        (656, 1, 14),
        (1205, 1, 9),
        (1526, -1, 14),
        (1824, 1, 27),
        (2015, 1, 14),
        (2205, 1, 16),
        (2565, 1, 19),
        (3065, 1, 16),
        (3265, -1, 17),
        (3915, 1, 12),
        (4180, -1, 9),
        (5060, 1, 12),
        (5158, 1, 15),
        (5286, 1, 13),
        (5533, -1, 19),
        (5962, 1, 10),
    ]:
        kit.place(kit.hoist, v.road.roadside(k, d, off), s.heading(k), 5.81, 3.15)
    for _ in range(612):
        k = s.rng.randrange(s.N)
        d = s.choice([-1, 1])
        if (k < 412 or k > 5863) and d < 0:
            continue
        p = v.road.roadside(k, d, s.uniform(1.5, 5.1))
        if v.occupied(p, 0.73) or not v.road.outside(p, 1.32):
            continue
        p.z = v.floor(p) - 0.036
        name = s.choice(["tourist-with-camera", "woman-in-casual-clothes", "middle-aged-man"])
        reuse(staff[name], p, -d * s.heading(k), s.uniform(0.91, 1.041))
        v.exclude(p, s.X, 0.71, 0.71)


def gardens(v):
    s.group("10d  /   Strip palms, the Wynn entrance and hotel gardens")
    park = Park(v, broadleaf)
    for a, b, d, off, pitch, h in [
        (776, 1120, 1, 7, 15, 11),
        (1120, 1524, 1, 11, 13, 12),
        (2301, 2611, 1, 7, 12, 11),
        (2614, 2954, -1, 7.5, 9, 13),
        (2821, 3183, 1, 8.9, 9, 14),
        (3204, 3439, -1, 6.5, 9, 13),
        (3230, 3524, 1, 9, 13, 11),
        (3498, 3819, -1, 9, 8, 13),
        (3520, 3960, 1, 6.2, 9, 11),
        (3780, 4050, -1, 6.4, 12, 11),
        (4022, 4329, 1, 8, 11, 12),
        (4104, 4361, -1, 6, 9, 11),
        (4390, 4764, -1, 7, 9, 12),
        (4771, 5076, -1, 5.7, 10, 12),
        (4801, 5050, 1, 8, 10, 13),
        (5309, 5664, 1, 7, 10, 9),
        (5400, 5816, -1, 6, 16, 11),
    ]:
        park.avenue(a, b, d, off, pitch, h, True)
        if a > 3100:
            park.undergrowth(a, b, d, off - 1.47, 4)
    for a, b, d, off, gap, h in [
        (706, 911, 1, 33, 16, 9),
        (865, 983, 1, 13, 15, 9),
        (1190, 1430, 1, 18, 11, 8),
        (2257, 2450, -1, 12, 14, 7),
        (2418, 2719, 1, 20, 7, 12),
        (2588, 3155, 1, 33, 9, 16),
        (2663, 3106, 1, 13, 8, 11),
        (3221, 3446, 1, 19, 11, 10),
        (3614, 3841, 1, 19, 9, 8),
        (4088, 4332, 1, 33, 8, 11),
        (5352, 5542, -1, 15, 11, 8),
    ]:
        park.avenue(a, b, d, off, gap, h)
    for x, y, _ in s.data["trees"]:
        p = s.pt(x, y)
        if v.floor(p) > -0.26 and not (-1310 < x < -1094 and -490 < y < -154):
            park.plant(p, s.uniform(6.24, 10.89), minimum=5.35)
    s.bpy.data.orphans_purge(do_recursive=True)
