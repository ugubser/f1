"""Sepang · entrance arcade, support areas and plantation slopes."""

from math import pi, sin

import studio as s
from architecture import city
from autodrome import equipment, guard_rail, street_lamps
from equipment import Visitors
from park import Park, foliage
from sepang_stands import FABRIC, STEEL, TINT
from trackside import Z, footing


def oil_palm():
    """Old leaf bases on the bole. Broad fronds bend back below the crown."""
    bark = s.mat("Kelapa sawit · trunk", "665243")
    scars = s.mat("Kelapa sawit · scars", "98795b")
    leaves = [s.mat("Kelapa sawit · leaf", c) for c in ("405427", "4b612c", "2e4827", "70813e", "53602d")]
    crown = Z * 8.86 + s.X * 0.39
    s.rod(-Z * 0.09, crown, 0.46, bark, 9, 0.347)
    for i in range(74):
        u = s.az(i * 2.4)
        q = crown * (i / 74)
        s.rod(
            q + u * (0.32 + (74 - i) * 0.0017),
            q + u * 0.537 + Z * 0.36,
            0.206,
            scars if i % 5 != 0 else bark,
            5,
            0.093,
        )
    for i in range(35):
        a = i / 35
        u = s.az(i * 2.39996)
        v = s.left(u)
        color = s.choice(leaves[:3] if i < 21 else leaves[1:])
        reach = (1 - 0.77 * a**5) * s.uniform(4.82, 5.77)
        turn = s.uniform(-0.74, 0.74)

        def rib(t):
            drop = 1.41 * a * t + 0.32 * t - 0.9 * t * t
            return crown + Z * (drop * 5.36 + a * 0.917) + u * (t * reach) + v * (turn * t * t)

        for j in range(9):
            p = rib(j / 9)
            q = rib((j + 1) / 9)
            if j < 5:
                s.rod(p, q, 0.086 - j * 0.012, color, 4, 0.073 - j * 0.012)
            for d in (-1, 1):
                for part in range(3):
                    t = (j + part / 3) / 9
                    start = rib(t)
                    size = (0.186 + 0.63 * sin(pi * t) ** 0.61) * s.uniform(0.85, 1.1)
                    end = start + v * (d * size) + u * (t * 0.34 + 0.18) - Z * (0.49 * size)
                    middle = start.lerp(end, 0.48) + Z * 0.093
                    s.poly([start, middle, end, middle + u * 0.139, start + u * 0.15], color)


def rainforest(index, image, bark):
    """Low branches and a broad, irregular crown on the tropical forest edge."""
    fork = Z * (3.81 + 0.36 * (index % 5))
    wood = bark[index % len(bark)]
    s.rod(-Z * 0.167, fork, 0.383, wood, 7, 0.235)
    clusters = []
    for i in range(12):
        u = s.az(index * 1.7 + i * 2.4)
        t = i / 12
        limb = fork + u * s.uniform(0.78, 2.3) + Z * (1.37 + 2.39 * t)
        tip = fork + u * ((1 - t * t) * s.uniform(3.8, 4.96)) + Z * (3.5 + t * 4.65)
        s.rod(fork, limb, 0.132, wood, 5, 0.077)
        s.rod(limb, tip, 0.094, wood, 5, 0.029)
        clusters.append((tip, s.uniform(0.82, 1.23), u))
    return foliage(index, image, clusters)


def welcome(v):
    """Flanking museum and ticket office wings under the arched entrance roof."""
    u = s.unit(s.pt(1, -0.13))
    n = s.left(u)
    c = s.pt(-431.2, 126.1, 16.72)
    v.exclude(c, u, 57, 69)
    feet = []
    for d in (-1, 1):
        center = c + n * (d * 22.24)
        s.box(center + Z * 5.72, 51.31, 17.83, 14.6, s.plaster, u)
        for z in (2.1, 6.74, 10.93):
            s.box(center + Z * z, 51.52, 18.1, 2.58, TINT, u)
            for i in range(-12, 13):
                for y in (-9.12, 9.12):
                    p = center + u * (i * 2.12) + n * y + Z * z
                    s.box(p, 0.13, 0.18, 2.74, STEEL, u)
        s.box(center + Z * 13.11, 52.31, 18.74, 0.76, s.white, u)
        for i in range(5):
            p = center + u * (i - 2) * 11.4 - n * d * 8.64
            root = p.copy()
            root.z = v.floor(root) - 0.14
            feet.append(root)
            s.rod(root, p + Z * 14.13, 0.26, STEEL, 8)

    def arch(j, i):
        return c + u * ((i - 2) * 13.34) + n * ((j - 7) * 2.4) + Z * (13.21 + sin(pi * j / 14) * 4.11)

    for i in range(5):
        for j in range(14):
            a = arch(j, i)
            b = arch(j + 1, i)
            s.rod(a, b, 0.182, STEEL, 7)
            if i < 4:
                s.poly([a, b, arch(j + 1, i + 1), arch(j, i + 1)], FABRIC)
    p = c - u * 26.96 + Z * 10.26
    s.box(p, 26.9, 0.84, 4.84, s.black, n)
    v.graphics.panel(p - u * 0.48, n, 26.91, 4.85, "city")
    footing(s.flush("Pusat Selamat Datang"), "entrance piers", feet)


def services(v, staff):
    s.group("08   /   Litar dan pasukan sokongan")
    welcome(v)
    for i, d, distance, width, yaw in [
        (471, -1, 37, 12, 0.59),
        (793, 1, 46, 14, 0.49),
        (1106, 1, 28, 10, 0.57),
        (1417, -1, 41, 10, 0.31),
        (1802, 1, 53, 14, 0.39),
        (1952, 1, 93, 12, 0.2),
        (2343, 1, 62, 11, 0.71),
        (2532, 1, 34, 15, 0.7),
        (2764, -1, 66, 12, 0.46),
        (3198, 1, 48, 14, 0.16),
        (3521, 1, 36, 12, 0.47),
        (3977, 1, 32, 12, 0.32),
        (4276, 1, 37, 11, 0.84),
        (5259, 1, 68, 18, 0.62),
    ]:
        p = v.road.at(i, d * distance)
        if v.road.outside(p, 6.81) and not v.occupied(p, 7.3):
            v.screen(i, d, distance, width, yaw)
    guard_rail(
        v,
        [
            (344, 517, -1),
            (893, 1395, 1),
            (2235, 2350, 1),
            (2644, 2885, -1),
            (3310, 3506, 1),
            (3774, 4001, 1),
            (4863, 4995, 1),
        ],
    )
    kit = equipment(
        v,
        staff,
        [
            (310, -1),
            (527, 1),
            (627, -1),
            (788, 1),
            (1073, 1),
            (1308, -1),
            (1532, 1),
            (1683, 1),
            (1910, -1),
            (2195, 1),
            (2461, 1),
            (2609, -1),
            (2845, -1),
            (3118, 1),
            (3305, 1),
            (3440, -1),
            (3652, 1),
            (3835, -1),
            (4123, -1),
            (4397, 1),
            (4637, 1),
            (4902, 1),
            (5040, 1),
            (5288, -1),
        ],
        [
            (449, -1),
            (589, -1),
            (812, -1),
            (1157, -1),
            (1491, -1),
            (1756, -1),
            (2013, 1),
            (2290, 1),
            (2519, -1),
            (2710, -1),
            (3012, 1),
            (3267, -1),
            (3426, 1),
            (3778, 1),
            (4082, 1),
            (4289, -1),
            (4822, 1),
            (4986, 1),
        ],
        [
            (408, -1, 11),
            (996, 1, 9),
            (1452, 1, 11),
            (1831, 1, 13),
            (2036, 1, 10),
            (2313, 1, 9),
            (2591, 1, 7),
            (2808, -1, 22),
            (3454, 1, 8),
            (3741, 1, 11),
            (4172, 1, 11),
        ],
    )
    for i, d in [(533, -1), (1427, 1), (2071, 1), (2566, -1), (3341, 1), (4021, 1), (5068, 1)]:
        kit.place(kit.hoist, v.road.roadside(i, d, 10), s.heading(i), 6.21, 3.58)
    for i, d, gap, count in [
        (475, -1, 17, 8),
        (991, 1, 21, 6),
        (1400, -1, 9, 3),
        (1913, 1, 12, 3),
        (2736, -1, 32, 4),
        (3077, -1, 36, 4),
        (3329, 1, 27, 4),
        (3845, 1, 17, 6),
        (4118, 1, 18, 4),
        (4639, 1, 6, 1),
        (5327, 1, 49, 10),
    ]:
        for j in range(count):
            k = (i + j * 8) % s.N
            p = v.road.roadside(k, d, gap)
            if v.occupied(p, 3.7) or not v.road.outside(p, 4.9):
                continue
            p.z = v.floor(p)
            if max(abs(v.floor(p + s.az(j * pi / 4) * 4.95) - p.z) for j in range(8)) < 0.62:
                v.tent(p, 7.5, 7.2, s.heading(k))
    s.flush("Service tents")
    street_lamps(
        v,
        [
            (471, 542, -1, 70),
            (837, 1265, 1, 72),
            (1430, 1472, -1, 31),
            (1597, 1801, 1, 76),
            (1890, 2316, 1, 65),
            (2487, 2781, -1, 71),
            (3111, 3296, 1, 75),
            (3457, 3704, 1, 77),
            (3904, 4246, -1, 73),
        ],
    )
    city(v, omit=(107364040, 1106756634, 1106756635, 144362327, 1105232836))
    visitors = Visitors(v)
    for x, y, dir_x, dir_y, count, rows in [
        (-558, 48, 1, -0.17, 28, 6),
        (-732, 64, 0.22, 1, 55, 9),
        (1004, 71, 0, 1, 44, 5),
        (402, -556, 1, 0.23, 28, 5),
        (138, -141, 1, -0.091, 71, 3),
        (-534, -182, 1, -0.14, 29, 6),
        (134, 211, 1, -0.18, 14, 1),
    ]:
        visitors.field(s.pt(x, y), s.unit(s.pt(dir_x, dir_y)), count, rows, 0.67)


def forest(v):
    s.group("09   /   Pokok kelapa sawit")
    park = Park(v, rainforest)
    palm = park.palm
    # The high, evenly spaced avenue between the north and south decks.
    for x in range(-26, 544, 13):
        for y in [46.5 - 0.1 * x, 89.61 - 0.179 * x]:
            park.plant(s.pt(x, y), s.uniform(8.43, 12.36), True)
    for x in range(-399, -53, 15):
        for y in [90 - x * 0.09, 67 - x * 0.091]:
            park.plant(s.pt(x, y), s.uniform(10.4, 14.7), True)
    park.palm = s.prototype(oil_palm)
    for a, b, d, start, n, height in [
        (253, 480, -1, 6, 10, 10),
        (350, 518, 1, 34, 10, 12),
        (808, 872, 1, 8, 12, 7.5),
        (885, 1103, -1, 31, 9, 12.5),
        (1140, 1360, -1, 29, 11, 12),
        (1364, 1510, -1, 28, 10, 12.7),
        (1510, 1750, -1, 29, 9, 10.4),
        (1676, 1749, 1, 27, 12, 10),
        (1855, 2063, -1, 26, 9, 11),
        (2088, 2292, -1, 13, 10, 11.5),
        (2120, 2272, 1, 37, 12, 10.4),
        (2551, 2848, -1, 31, 10, 12.4),
        (2892, 2966, -1, 29, 12, 11),
        (2946, 3055, -1, 17, 9, 10),
        (3240, 3468, -1, 37, 10, 13.5),
        (3456, 3577, -1, 16, 10, 11.2),
        (3501, 3682, 1, 26, 12, 9.7),
        (3727, 3919, -1, 31, 11, 13.4),
        (3865, 4025, 1, 15, 11, 10.9),
        (4087, 4231, -1, 28, 11, 11.3),
        (4216, 4391, -1, 10, 12, 9.4),
        (4221, 4329, 1, 17, 10, 10),
        (4972, 5051, 1, 19, 9, 9.5),
        (5225, 5421, 1, 57, 10, 11.6),
    ]:
        park.avenue(a, b, d, start, n, height, True)
    for a, b, d, offset, h in [
        (377, 520, 1, 49, 13.7),
        (811, 1116, -1, 45, 15),
        (1021, 1408, 1, 64, 14),
        (1092, 1688, -1, 54, 16),
        (1749, 1941, -1, 34, 14),
        (1960, 2294, -1, 35, 12),
        (2359, 2581, -1, 64, 16),
        (2544, 2845, -1, 45, 15),
        (2978, 3470, -1, 45, 17),
        (3399, 3610, 1, 39, 13),
        (3506, 3628, -1, 51, 12),
        (3699, 4185, -1, 54, 14),
        (4095, 4351, -1, 37, 13),
        (4695, 4791, 1, 6, 6.4),
    ]:
        park.avenue(a, b, d, offset, 7, h)
        if h > 7:
            park.avenue(a + 3, b, d, offset + 9, 8, h * 1.14)
    # Mapped trees in the paddock, along public roads and in the car parks.
    for x, y, z in s.data["trees"]:
        p = s.pt(x, y)
        is_palm = s.rng.random() < 0.41
        park.plant(p, s.uniform(9.6, 14.8), is_palm, minimum=6.4)
    # Add depth to the distant vegetation without blocking sight lines.
    for x, y in s.data["woodland"]:
        park.plant(s.pt(x, y), s.uniform(12, 22), minimum=7.3)
    for x, y, dx, dy, count in [
        (-342, -531, 211, 150, 700),
        (-429, -230, 87, 294, 246),
        (38, -703, 328, 65, 568),
        (460, -755, 397, 77, 472),
        (844, -591, 138, 283, 432),
        (1165, 0, 99, 354, 445),
        (704, 324, 132, 125, 335),
        (557, 562, 134, 151, 567),
        (-217, 593, 186, 86, 589),
        (-458, 362, 116, 97, 317),
        (11, -281, 112, 50, 134),
        (138, -321, 77, 61, 72),
    ]:
        for _ in range(count):
            p = s.pt(x + s.uniform(-dx, dx), y + s.uniform(-dy, dy))
            park.plant(p, s.uniform(10.5, 18.1), minimum=7.6)
    park.palm = palm
    for a, b, d, offset in [
        (911, 1168, 1, 6),
        (1380, 1490, -1, 5),
        (2165, 2310, -1, 5),
        (2649, 2885, -1, 4),
        (3420, 3599, 1, 8),
        (3960, 4143, -1, 8),
    ]:
        park.undergrowth(a, b, d, offset, 6)
    s.bpy.data.orphans_purge(do_recursive=True)
