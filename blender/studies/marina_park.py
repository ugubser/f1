"""Gardens, promenade edges, public lighting and the NS Square work site."""

from math import ceil, pi, sin, cos
import studio as s
import autodrome as track
from trackside import Z, footing
from park import Park, broadleaf, reuse

AMBER = s.neon("Spectrum · streetlight", "f9aa51", 1.7)
FLOOD = s.neon("Spectrum · park", "ffd497", 1.38)
TEAL = s.neon("Spectrum · promenade", "51baf1", 1.46)
HOARD = s.mat("Work hoarding", "254c57", grain=3)
YELLOW = s.mat("Mobile lift", "f5b22d", 0.52, 0.22)
GREY = s.mat("Galvanised rail", "878788", 0.45, 0.27)


def quay(v):
    s.group("12   /   The reservoir and promenades")
    for path in s.data["quays"]:
        top = []
        feet = []
        for x, y in path:
            p = s.pt(x, y)
            p.z = v.floor(p) - 0.15
            feet.append(p)
            q = p.copy()
            q.z = max(0.84, p.z + 0.34)
            top.append(q)
        for i, (a, b) in enumerate(zip(top, top[1:])):
            if (b - a).length < 0.12:
                continue
            s.poly([feet[i], feet[i + 1], b, a], s.stone)
            s.rod(a, b, 0.27, s.concrete, 6)
            if not v.road.outside(a, 3.0) or v.occupied(a, 0.21):
                continue
            s.rod(a, a + Z * 1.11, 0.056, s.steel, 5)
            for h in (0.48, 1.07):
                s.rod(a + Z * h, b + Z * h, 0.038, s.chrome, 5)
            if i % 3 == 0:
                q = a + Z * 1.29
                s.rod(a, q, 0.12, s.iron, 6)
                s.rod(q, q + Z * 0.36, 0.18, TEAL if q.y < -615 else FLOOD, 7)
            if i % 8 == 0:
                t = a.lerp(b, 0.52)
                s.rod(t - Z * 0.53, t + Z * 4.83, 0.091, GREY, 6, 0.062)
                s.box(t + Z * 4.75, 0.64, 0.64, 0.68, FLOOD)
                s.box(t + Z * 5.19, 0.86, 0.86, 0.158, s.iron)
        footing(s.flush("Reservoir · granite seawall"), "quay anchors", feet)


def avenues(v):
    """Follow mapped arterial roads. Omit the race course and buried tunnels."""
    lights = 0
    busy = set()
    feet = []
    for coords in s.data["avenues"]:
        travel = 9.7
        points = [s.pt(*xy) for xy in coords]
        for a, b in zip(points, points[1:]):
            length = (b - a).length
            u = s.unit(b - a)
            w = s.left(u)
            while travel < length:
                p = a + u * travel + w * 5.64
                travel += 32.48
                if abs(p.x) > 3570 or abs(p.y) > 2450:
                    continue
                key = (round(p.x / 12), round(p.y / 12))
                if key in busy or v.frontages.blocked(p, 1.4):
                    continue
                k, d = s.nearest(p)
                if d < 29 or d < 271 and v.occupied(p, 1.56):
                    continue
                p.z = v.floor(p) - 0.12
                if p.z < -0.28:
                    continue
                busy.add(key)
                feet.append(p)
                q = p + Z * 9.11
                if d < 428:
                    s.rod(p, q, 0.102, s.steel, 6, 0.065)
                    tip = q - w * 2.42 + Z * 0.65
                    s.rod(q - Z * 0.65, tip, 0.063, s.steel, 5)
                    s.box(tip, 0.6, 1.31, 0.21, s.steel, u)
                    s.box(
                        tip - Z * 0.13,
                        0.51,
                        1.24,
                        0.16,
                        AMBER if lights % 4 else s.pearl,
                        u,
                    )
                else:
                    s.box(p + Z * 4.56, 0.163, 0.163, 9.15, GREY, u)
                    s.box(q, 1.13, 1.46, 0.47, FLOOD if lights % 5 else s.ice, u)
                lights += 1
                if len(feet) >= 120:
                    footing(s.flush("Distant city lights"), "avenue lamps", feet)
                    feet = []
            travel -= length
    if feet:
        footing(s.flush("Distant city lights"), "avenue lamps", feet)
    s.scene["avenue_lamps"] = lights


def crane(v, p, u, height, length):
    w = s.left(u)
    b = p + Z * height
    s.box(p + Z * 0.48, 7.06, 7.06, 1.35, s.concrete, u)
    footing(s.flush("Crane · ballast"), "crane foundations", [p])
    corners = [
        p + u * x + w * y
        for x, y in [(-1.27, -1.27), (1.27, -1.27), (1.27, 1.27), (-1.27, 1.27)]
    ]
    sections = ceil(height / 2.89)
    for a, c in s.ring(corners):
        s.rod(a, a + Z * height, 0.159, YELLOW, 6)
        for i in range(sections):
            z = i / sections * height
            s.rod(a + Z * z, c + Z * z, 0.11, YELLOW, 5)
            s.rod(
                (a if i % 2 else c) + Z * z,
                (c if i % 2 else a) + Z * ((i + 1) * height / sections),
                0.088,
                YELLOW,
                5,
            )
    s.box(b, 4.56, 4.44, 1.8, s.slate, u)
    s.box(b + w * 2, 2.97, 1.92, 2.27, s.glass, u)
    s.box(b + w * 2 + Z * 1.14, 3.02, 2.16, 0.24, s.white, u)
    tail = b - u * 14.52 + Z * 1.9
    head = b + u * length + Z * 1.9
    fin = b + Z * 11.51
    s.box(tail - Z * 0.41, 5, 3.26, 4.79, s.concrete, u)
    s.box(tail + Z * 1.99, 5.5, 3.74, 0.35, YELLOW, u)
    s.rod(tail + Z * 1.93, head + Z * 1.93, 0.16, YELLOW, 6)
    for sign in (-1, 1):
        s.rod(b + u * sign * 2.25, fin, 0.148, YELLOW, 6)
        s.rod(tail + w * sign, head + w * sign, 0.142, YELLOW, 6)
        n = round((head - tail).length / 2.36)
        for i in range(n):
            mid = tail.lerp(head, (i + 0.5) / n) + Z * 1.93
            for j in (i, i + 1):
                s.rod(mid, tail.lerp(head, j / n) + w * sign, 0.087, YELLOW, 5)
    for t in (0, 0.61, 1):
        s.rod(fin, tail.lerp(head, t) + Z * 1.96, 0.079, s.iron, 5)
    for a in (fin, head + Z * 1.94, tail + Z * 2.21):
        s.rod(a, a + Z * 0.66, 0.297, s.hot, 6)
    hoist = b + u * (length * 0.71) + Z * 1.31
    for d in (-1, 1):
        a = hoist + w * d * 0.49
        s.rod(a, a - Z * 19.44, 0.052, s.steel, 5)
    s.box(hoist - Z * 19.51, 1.26, 1.31, 1.92, YELLOW, u)
    s.flush("NS Square · dismantling the floating venue")


def works(v):
    # The 2024 course ran beside a construction compound. Keep the old
    # Bay grandstand and the later permanent stadium out of the sightline.
    u = s.heading(3980)
    for i in range(3810, 4146, 6):
        p = v.road.roadside(i, 1, 5.98)
        p.z = v.floor(p)
        s.box(p + Z * 1.12, 6.22, 0.24, 3.22, HOARD, s.heading(i))
        s.box(p + Z * 2.78, 6.27, 0.3, 0.126, s.white, s.heading(i))
        s.box(p + Z * 1.57, 0.095, 0.36, 2.75, s.steel, u)
        if i % 30 == 0:
            s.box(p + Z * 2.95, 1.58, 0.34, 0.18, FLOOD, u)
    s.flush("Temporary hoarding · Raffles Avenue")
    for x, y, angle, h in [(-671, 289, 0.21, 40), (-519, 286, -1.12, 50)]:
        p = s.pt(x, y)
        p.z = v.floor(p) - 0.11
        crane(v, p, s.az(angle), h, 57.6)
    c = s.pt(-576, 294)
    v.exclude(c, u, 289, 112)
    for i in range(12):
        p = s.pt(-695 + i * 19.3, 257 + i * 0.35 + s.uniform(-1, 1))
        p.z = v.floor(p) - 0.16
        for level in range(2 if i % 3 == 0 else 1):
            a = p + Z * (level * 2.94 + 1.43)
            s.box(a, 12.25, 3.64, 2.94, s.white if i % 4 else s.azure, u)
            for j in range(3):
                s.box(
                    a + s.left(u) * 1.84 + u * (j - 1) * 3.62,
                    2.82,
                    0.17,
                    1.41,
                    s.glass if j else s.rooms[2],
                    u,
                )
            s.box(a + Z * 1.48, 12.32, 3.78, 0.13, s.slate, u)
    for x in range(-698, -441, 8):
        for y in range(284, 335, 9):
            p = s.pt(x, y)
            h = v.floor(p)
            if h > -0.34:
                s.rod(
                    p + Z * (h - 0.17),
                    p + Z * (h + s.uniform(0.13, 3.22)),
                    0.77,
                    s.concrete,
                    8,
                )
    s.flush("Shoring and site offices")


def activity(v, staff):
    kit = track.equipment(
        v,
        staff,
        [
            (260, 1),
            (371, 1),
            (522, -1),
            (608, 1),
            (736, -1),
            (858, 1),
            (963, -1),
            (1155, -1),
            (1261, 1),
            (1372, -1),
            (1621, -1),
            (1746, -1),
            (1816, 1),
            (1927, -1),
            (2037, 1),
            (2114, -1),
            (2281, -1),
            (2407, 1),
            (2540, -1),
            (2673, -1),
            (2773, 1),
            (2892, -1),
            (2944, 1),
            (3244, -1),
            (3374, 1),
            (3449, -1),
            (3558, -1),
            (3711, 1),
            (3825, -1),
            (3990, 1),
            (4146, -1),
            (4290, -1),
            (4388, 1),
            (4511, 1),
            (4582, 1),
            (4724, 1),
        ],
        [
            (187, 1),
            (332, 1),
            (455, 1),
            (572, -1),
            (876, -1),
            (1311, -1),
            (1689, 1),
            (1866, -1),
            (2108, 1),
            (2197, 1),
            (2361, 1),
            (2547, 1),
            (2686, -1),
            (2907, 1),
            (2965, -1),
            (3293, 1),
            (3492, -1),
            (3678, 1),
            (3927, 1),
            (4203, -1),
            (4313, 1),
            (4580, 1),
            (4748, 1),
        ],
        [
            (728, -1, 10.62),
            (834, 1, 17.3),
            (2027, -1, 13),
            (2600, -1, 9.1),
            (3808, -1, 8.5),
            (4051, -1, 11.2),
            (4711, -1, 46.5),
        ],
    )
    # Leave room for the raked fence on the inside approach to Anderson Bridge.
    kit.place(kit.camera, v.road.roadside(2764, -1, 5.34), s.heading(2764), 3.2, 2.84)
    for k, d, x in [
        (255, 1, 16.2),
        (478, -1, 21),
        (863, 1, 12),
        (973, -1, 9.24),
        (1657, 1, 12.1),
        (2059, 1, 11.2),
        (2479, -1, 11.8),
        (2874, -1, 8.7),
        (3386, -1, 9.11),
        (3710, -1, 8.4),
        (3954, -1, 13.2),
        (4194, 1, 16.1),
        (4521, 1, 11.2),
    ]:
        kit.place(kit.hoist, v.road.roadside(k, d, x), s.heading(k), 5.81, 3.15)
    for j in range(0, 365):
        k = s.rng.randrange(s.N)
        if 2761 < k < 2881 or 2970 < k < 3251 or 3900 < k < 4184:
            continue
        d = s.choice([-1, 1])
        if d < 0 and (k < 438 or k > 4515):
            continue
        p = v.road.roadside(k, d, s.uniform(1.54, 5.72))
        if not v.road.outside(p, 1.09) or v.occupied(p, 0.6):
            continue
        p.z = v.floor(p) - 0.03
        if p.z < -0.23:
            continue
        reuse(
            staff[
                s.choice(
                    [
                        "tourist-with-camera",
                        "woman-in-casual-clothes",
                        "middle-aged-man",
                    ]
                )
            ],
            p,
            s.heading(k) * -d,
            s.uniform(0.87, 1.04),
        )


def gardens(v):
    s.group("13   /   Rain trees and palms")
    park = Park(v, broadleaf)
    # The large trees along the Padang and under the gallery lamps are
    # delicate at low eye height. Test their actual swept branches in Park.
    for a, b, d, x, gap, h in [
        (381, 536, 1, 16, 8, 16),
        (490, 680, -1, 11, 9, 17),
        (521, 730, 1, 8, 8, 15),
        (718, 863, -1, 8, 8, 12),
        (720, 884, 1, 9, 11, 13),
        (878, 1132, -1, 9, 10, 16),
        (988, 1215, 1, 7, 10, 17),
        (1238, 1456, -1, 8, 13, 14),
        (1421, 1668, 1, 7, 11, 17),
        (1455, 1661, -1, 8, 12, 15),
        (1650, 1883, 1, 8, 9, 14),
        (1771, 1921, -1, 7, 8, 18),
        (1880, 2130, 1, 7, 9, 18),
        (1926, 2104, -1, 9, 8, 15),
        (2118, 2562, 1, 6, 10, 15),
        (2163, 2486, -1, 6, 9, 17),
        (2472, 2667, -1, 11, 8, 16),
        (2522, 2664, 1, 11, 7, 18),
        (2632, 2775, 1, 6, 7, 15),
        (2676, 2761, -1, 8, 9, 16),
        (2881, 2958, -1, 11, 9, 13),
        (2876, 2948, 1, 8, 8, 14),
        (3224, 3463, -1, 10, 9, 17),
        (3272, 3411, 1, 8, 11, 13),
        (3461, 3678, 1, 8, 11, 16),
        (3501, 3712, -1, 9, 8, 15),
        (3738, 4128, -1, 14, 12, 16),
        (4119, 4196, 1, 9, 7, 13),
        (4208, 4270, -1, 8, 7, 14),
        (4278, 4512, -1, 7, 10, 14),
        (4471, 4621, 1, 9, 8, 15),
        (4623, 4790, 1, 14, 9, 15),
    ]:
        park.avenue(a, b, d, x, gap, h)
        if gap < 10:
            park.avenue(a + 3, b, d, x + 9, gap + 2, h + 2)
    for a, b, d, x in [
        (180, 233, 1, 8),
        (580, 812, -1, 7),
        (944, 1228, -1, 7),
        (1315, 1397, 1, 7),
        (1530, 1661, -1, 6),
        (1918, 2011, 1, 6),
        (2492, 2708, 1, 8),
        (2868, 2956, -1, 7),
        (3641, 3801, 1, 8),
        (3768, 4168, -1, 8),
        (4249, 4487, -1, 8),
        (4552, 4738, 1, 9),
    ]:
        park.avenue(a, b, d, x, 9, 12.1, True)
    for x, y, z in s.data["trees"]:
        if -2870 < x < 1630 and -1610 < y < 1810 and z > -0.27:
            park.plant(s.pt(x, y), s.uniform(8.18, 18.31), minimum=4.1)
    # Park and riverfront groves, bounded in plan independently of the
    # race. Avoid open water, the cricket field and the fenced paddock.
    for x, y, rx, ry, count in [
        (-1091, 215, 74, 180, 146),
        (-1076, -91, 58, 84, 89),
        (-1137, -141, 98, 42, 79),
        (-1357, -63, 68, 64, 64),
        (-1272, 393, 91, 54, 73),
        (-1144, 147, 79, 134, 94),
        (-906, 316, 71, 64, 55),
        (-112, 107, 48, 86, 47),
        (-138, -195, 89, 75, 69),
        (-27, -376, 115, 51, 66),
        (-357, 127, 39, 93, 46),
        (-268, 209, 89, 112, 96),
        (81, 914, 180, 290, 541),
        (-136, 941, 174, 215, 322),
        (602, 257, 74, 472, 355),
        (362, -471, 316, 114, 230),
        (-435, -672, 266, 84, 169),
        (-1439, -517, 220, 116, 153),
    ]:
        for j in range(count):
            theta = s.uniform(0, 2 * pi)
            d = s.uniform(0.04, 1) ** 0.5
            p = s.pt(x + rx * d * cos(theta), y + ry * d * sin(theta))
            if v.floor(p) > 0.02:
                park.plant(p, s.uniform(10.8, 18.74), palm=j % 12 == 0, minimum=5.12)
    for a, b, d in [
        (594, 831, -1),
        (911, 1196, -1),
        (1219, 1361, 1),
        (1457, 1574, -1),
        (1746, 1887, 1),
        (1936, 2112, 1),
        (2142, 2478, 1),
        (2524, 2756, -1),
        (2885, 2952, -1),
        (3237, 3482, -1),
        (3518, 3758, 1),
        (3770, 4083, -1),
        (4291, 4570, -1),
        (4624, 4808, 1),
    ]:
        park.undergrowth(a, b, d, 3.29, 3)
