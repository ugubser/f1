"""Yas Central, spectator lawns, the island's second circuits and race-week activity."""

from math import ceil

import studio as s

from abudhabi_paddock import AMBER, BONE, CABLE, DARK, IVORY, LIME, TINT, U, VILLAS, pavilion, q as promenade
from architecture import city
from autodrome import equipment
from equipment import Visitors
from floodlights import bank
from park import Park, broadleaf
from trackside import Z, footing

PARK = 139010069
OCHRE = s.mat("Yas · copper cladding", "af6640", 0.36, 0.32)
SKY = s.mat("Glazing · west terrace", "35768a", 0.17, 0.47)
BLUE = s.mat("KartZone · rail", "01aabe", 0.4)


def central(v, lights):
    # Long three-storey hospitality building by the right edge of T4.
    c = s.pt(88.94, -724.9)
    u = s.unit(s.pt(0.121, 1))
    w = s.left(u)
    c.z = v.floor(c)
    v.exclude(c, u, 112, 25)
    s.box(c + Z * 3.46, 106.8, 19.33, 12.86, LIME, u)
    for side in (-1, 1):
        for j in range(3):
            p = c + w * (side * 9.79) + Z * (1.96 + j * 3.55)
            s.box(p, 106.27, 0.31, 2.89, SKY, u)
            s.box(p + Z * 1.63, 108, 2.86, 0.33, BONE, u)
            if j > 0:
                s.box(p - Z * 1.7 + w * (side * 0.61), 107.65, 2.44, 0.34, BONE, u)
                s.box(p - Z * 1.13 + w * (side * 1.77), 107.7, 0.095, 0.87, TINT, u)
            for k in range(34):
                s.box(p + u * ((k - 16.5) * 3.12) + w * (side * 0.18), 0.12, 0.19, 3.4, CABLE, u)
        for j in range(-4, 5):
            p = c + u * j * 11.58 + w * side * 10.2
            s.box(p + Z * 4.35, 0.63, 1.73, 12.84, BONE, u)
            s.box(p + Z * 11.16, 11.7, 2.14, 0.45, OCHRE, u)
            s.box(p + Z * 10.82, 11.64, 2.13, 0.15, IVORY, u)
    for i in range(9):
        p = c + u * (i - 4) * 11.82
        s.box(p + Z * 11.28, 11.86, 23.91, 0.46, BONE, u)
        for side in (-1, 1):
            s.rod(p + w * side * 9.55 + Z * 11.38, p + w * side * 8.68 + Z * 14.77, 0.13, CABLE, 6)
        s.box(p + Z * 12.09, 4.88, 3.68, 1.53, DARK, u)
        bank(p - w * 11.75 + Z * 11.73, -w, 4)
        if i % 3 == 1:
            lights.pool(p - w * 14 + Z * 13.1, 4.84, 28, size=13)
    s.flush("Yas Central · Sunset Lounge")
    for k in range(5):
        p = c + u * (k - 2) * 20.94 + Z * 15.04
        for side in (-1, 1):
            s.rod(p + u * 9.74 + w * side * 10 - Z * 4, p + u * 10.47 + w * side * 12, 0.19, CABLE, 6)
        s.flush("Sunset Lounge · mast")
        pavilion(p, u, 20.94, 24, 3.37)


def karting(v, lights):
    for lane in s.data["karting"]:
        run = [s.pt(*p) for p in lane]
        for side in (-1, 1):
            for i, (p, q) in enumerate(zip(run, run[1:])):
                u = s.unit(q - p)
                count = ceil((q - p).length / 2.2)
                for j in range(count):
                    mid = p.lerp(q, (j + 0.5) / count) + s.left(u) * side * 4.19
                    if v.occupied(mid, 0.54):
                        continue
                    mid.z = v.floor(mid) + 0.13
                    s.box(mid, (q - p).length / count + 0.12, 0.7, 0.51, BLUE if (i + j) % 2 else BONE, u)
    s.flush("KartZone · club track")
    v.exclude(s.pt(169, -846), s.X, 128, 202)
    for x, y in [(110, -841), (149, -951), (218, -857), (164, -755)]:
        p = s.pt(x, y)
        p.z = v.floor(p) - 0.19
        s.rod(p, p + Z * 12.18, 0.16, CABLE, 7, 0.092)
        bank(p + Z * 12, s.unit(s.pt(164, -839) - p), 4)
        footing(s.flush("KartZone · lights"), "karting lights", [p])
        lights.pool(p + Z * 11.5, 5.63, 55, size=18)


def hill(v, lights, trees):
    # Clusters of six face T3 from the sloping lawn. Turn each row
    # along the contour and check all six foot contacts before placement.
    for k in range(767, 910, 4):
        if k % 24 == 15:
            continue
        u = s.heading(k, 6)
        for radius in range(43, 68, 3):
            if s.rng.random() > 0.66:
                continue
            p = v.road.at(k, -radius) + u * s.uniform(-0.17, 0.17)
            if not v.road.outside(p, 2.42) or v.occupied(p, 1.82):
                continue
            g = s.V((v.floor(p + s.X) - v.floor(p - s.X), v.floor(p + s.Y) - v.floor(p - s.Y), 0))
            tangent = s.left(g.normalized()) if g.length > 0.013 else u
            if tangent.dot(u) < 0:
                tangent = -tangent
            if tangent.dot(u) < 0.88:
                continue
            heights = [v.floor(p + tangent * 0.57 * (i - 2.5)) for i in range(6)]
            if max(heights) - min(heights) > 0.056:
                continue
            p.z = sum(heights) / 6 - 0.016
            v.crowd.row(p, tangent, 3.42, 0.62, True, "terrain")
    for k in range(758, 911, 11):
        p = v.road.at(k, -70.5)
        trees.plant(p, s.uniform(7.39, 10.1), True)
        if k % 44 == 758 % 44:
            p.z = v.floor(p)
            lights.pool(p + Z * 12, 6.8, 49, (1, 0.88, 0.71), size=19)
    for x, y in [(-103, -421), (-83, -375), (-44, -327), (-9, -306)]:
        p = s.pt(x, y)
        p.z = v.floor(p)
        lights.pool(p + Z * 21, 6.34, 52, (0.78, 0.88, 1), size=23)
    v.exclude(s.pt(-34, -375), s.unit(s.pt(1, 0.74)), 252, 149)


def terrace(v, lights):
    # The spectator deck on the second half of the longest straight.
    p = s.pt(-350.64, -134.85)
    q = s.pt(-387.7, -25.74)
    u = s.unit(p - q)
    w = s.left(u)
    c = (p + q) * 0.5
    c.z = v.floor(c)
    v.exclude(c, u, 118, 18)
    s.box(c + Z * 2.31, 114.9, 14.28, 10.23, LIME, u)
    for level in [2.86, 6.26]:
        s.box(c + Z * level - w * 7.31, 114, 0.73, 2.74, TINT, u)
        for j in range(-15, 16):
            s.box(c + Z * level - w * 7.73 + u * j * 3.73, 0.14, 0.57, 2.8, BONE, u)
        s.box(c + Z * (level + 1.47) - w * 7.83, 115.24, 2.85, 0.29, BONE, u)
    s.box(c + Z * 8.1, 115.3, 16.66, 0.46, BONE, u)
    roof = s.flush("North straight · spectator terrace")
    roof["support_layer"] = "straight"
    for k in range(7):
        p = c + u * (k - 3) * 16.46
        for side in (-1, 1):
            for j in (-1, 1):
                a = p + u * j * 8.17 + w * side * 7.96
                s.rod(a + Z * 8.1, a + Z * 12.32, 0.154, CABLE, 6)
        s.box(p - w * 8.04 + Z * 8.92, 16.39, 0.11, 1.2, TINT, u)
        s.box(p - w * 8.11 + Z * 9.52, 16.43, 0.19, 0.12, IVORY, u)
        s.flush("North terrace · railings")
        pavilion(p + Z * 12.32, u, 16.46, 16.88, 3.58)
        for j in range(3):
            v.crowd.row(p - w * (7.11 - j * 1.41) + Z * 8.322, u, 14.2, 0.66, True, "straight")
        if k % 2 == 1:
            lights.pool(p - w * 5.1 + Z * 11.3, 3.55, 24, (1, 0.77, 0.56), size=14)


def race_week(v, staff):
    posts = [
        (296, -1),
        (358, -1),
        (479, 1),
        (565, 1),
        (632, 1),
        (854, 1),
        (997, -1),
        (1111, 1),
        (1224, -1),
        (1519, -1),
        (1636, 1),
        (1804, -1),
        (1971, 1),
        (2109, 1),
        (2262, -1),
        (2444, -1),
        (2544, -1),
        (2663, -1),
        (2752, -1),
        (2928, -1),
        (3040, -1),
        (3357, 1),
        (3486, -1),
        (3647, -1),
        (3811, 1),
        (3885, -1),
        (3981, 1),
        (4052, 1),
        (4196, -1),
        (4331, 1),
        (4545, 1),
        (4761, -1),
        (4875, -1),
        (5106, -1),
    ]
    cameras = [
        (335, 1),
        (593, 1),
        (898, -1),
        (1364, -1),
        (1597, -1),
        (1898, 1),
        (2154, 1),
        (2613, -1),
        (2777, 1),
        (2923, 1),
        (3288, 1),
        (3555, -1),
        (3731, 1),
        (3972, -1),
        (4147, -1),
        (4312, 1),
        (4636, 1),
        (4832, 1),
        (5024, -1),
    ]
    service = [
        (531, 1, 5),
        (1007, 1, 7),
        (1754, 1, 8.31),
        (2188, -1, 7),
        (2450, -1, 5.8),
        (2796, 1, 7.61),
        (3440, 1, 8.24),
        (3840, -1, 6.9),
        (4181, -1, 5.7),
        (4925, -1, 9.88),
    ]
    kit = equipment(v, staff, posts, cameras, service)
    for k, d in [(370, 1), (614, 1), (1290, -1), (1741, 1), (2489, -1), (3482, -1), (3831, 1), (4850, -1)]:
        kit.place(kit.hoist, v.road.roadside(k, d, 6.4), s.heading(k, 7), 5.4, 2.9)


def access(v, lights):
    # Main paddock promenade and north parking aisles.
    cars = Visitors(v)
    for x, y, u, cols, rows in [
        (-5, -149, -U, 105, 5),
        (189, -492, s.unit(s.pt(1, -0.115)), 36, 8),
        (192, -679, s.unit(s.pt(1, -0.115)), 32, 4),
        (-507, -61, s.unit(s.pt(0.317, -1)), 73, 6),
        (-667, 285, s.unit(s.pt(0.56, 0.86)), 46, 4),
        (-213, 752, s.unit(s.pt(0.78, 0.62)), 79, 6),
        (-2, 817, s.unit(s.pt(0.91, 0.41)), 49, 5),
        (-302, -701, s.unit(s.pt(0.32, -1)), 71, 4),
    ]:
        cars.field(s.pt(x, y), u, cols, rows, 0.69)
        p = s.pt(x, y)
        p.z = v.floor(p)
        lights.pool(p + Z * 24, 5.0, 82, (1, 0.82, 0.67), size=38)
    for k in range(-11, 362, 13):
        p = promenade(k, 35)
        if not v.occupied(p, 1.68):
            p.z = v.floor(p) - 0.14
            s.rod(p, p + Z * 4.44, 0.099, CABLE, 6, 0.074)
            s.rod(p + Z * 4.24, p + Z * 4.62, 0.39, IVORY, 8, 0.31)
            footing(s.flush("Promenade · lamp"), "promenade", [p])
    # Small warm lights pick out the service loops, beyond the white
    # banks aimed at the racetrack. Stop at the edge of the model.
    feet = []
    seen = set()
    for width, run in s.data["boulevards"]:
        for a, b in zip(run, run[1:]):
            a, b = s.pt(*a), s.pt(*b)
            u = s.unit(b - a)
            if (a - b).length < 0.3:
                continue
            for j in range(0, int((a - b).length), 41):
                p = a + u * j + s.left(u) * (width * 0.5 + 0.74)
                cell = round(p.x / 30), round(p.y / 30)
                if (
                    p.xy.length > 1734
                    or cell in seen
                    or not v.road.outside(p, 11.3)
                    or v.occupied(p, 1.3)
                    or v.floor(p) < -0.12
                ):
                    continue
                seen.add(cell)
                p.z = v.floor(p) - 0.18
                head = p + Z * 9.77
                s.rod(p, head, 0.13, CABLE, 5, 0.065)
                s.rod(head, head - s.left(u) * 2.34 + Z * 0.41, 0.08, CABLE, 5)
                s.box(head - s.left(u) * 2.34 + Z * 0.39, 0.49, 1.46, 0.21, AMBER, u)
                feet.append(p)
                if len(feet) % 12 == 1:
                    lights.pool(head, 2.64, 35.34, (1, 0.679, 0.314), size=15)
    if feet:
        footing(s.flush("Island avenues"), "street lighting", feet)


def plant(v, trees):
    for x, y, z in s.data["trees"]:
        if x * x + y * y > 1940**2 or -943 < y < -739 and 88 < x < 240:
            continue
        # Boats and the open coastal water have their own surface.
        if 203 < y < 573 and -6 < x < 368:
            continue
        palm = s.rng.random() < 0.82
        trees.plant(s.pt(x, y), s.uniform(6.6, 11.7) if palm else s.uniform(4.88, 8.23), palm)
    for k in range(-3, 365, 10):
        for d in (30.34, 43.65):
            trees.plant(promenade(k, d), s.uniform(5.85, 8.54), True)
    for a, b, d, offset, gap, h in [
        (263, 343, -1, 7.4, 12, 11.45),
        (470, 610, 1, 8.38, 14, 9.04),
        (878, 1102, 1, 8.47, 11, 8.8),
        (1514, 1780, 1, 9.8, 18, 9.4),
        (1813, 2015, 1, 13.2, 14, 10.82),
        (2255, 2470, -1, 7.6, 13, 9.41),
        (2694, 2788, 1, 7.61, 11, 8.73),
        (2857, 2948, -1, 6.04, 10, 9.54),
        (3303, 3519, 1, 7.6, 11, 8.92),
        (3840, 4011, 1, 8.76, 12, 9.41),
        (4048, 4180, -1, 6.41, 11, 9.19),
        (4246, 4345, -1, 7.17, 12, 8.27),
        (4545, 4684, -1, 5.52, 10, 9.46),
        (4718, 4863, -1, 6.04, 11, 9.31),
    ]:
        trees.avenue(a, b, d, offset, gap, h, True)
    for a, b, d in [(4528, 4650, -1), (4720, 4850, -1), (4126, 4205, -1), (4913, 5010, -1)]:
        trees.undergrowth(a, b, d, 2.17, 3)


def build(v, lights, staff):
    s.group("09   /   Clubs and spectator precincts")
    central(v, lights)
    karting(v, lights)
    terrace(v, lights)
    # All other generic map shells are omitted at hand-modelled sites.
    city(v, omit=[PARK, 204618671, 1575292260, 188469514, 188469515, *VILLAS])
    s.group("10   /   Working circuit")
    race_week(v, staff)
    trees = Park(v, broadleaf)
    hill(v, lights, trees)
    access(v, lights)
    plant(v, trees)
