"""Sakhir's upper terrace, service compounds, kart track and drag strip."""

from math import ceil, tau

import studio as s
from architecture import city
from autodrome import equipment
from bahrain_paddock import STONE, WALL, U, V, q
from bahrain_tower import COOL, DARK, GOLD, IVORY, RED, SILVER, TINT, WHITE, tent
from equipment import Visitors
from floodlights import approaches, bank
from park import Park, broadleaf
from trackside import Z, footing

LIME = s.neon("Spectrum · mint", "71ffac", 2.12)
MIST = s.mat("Oasis jets", "bdd6eb", 0.37, 0.06, 0.24)
ROCK = s.mat("Desert · scree", "9a7e62", grain=5)
DUST = s.mat("Desert · windblown", "c4ab86", grain=4)


def upper(v, lights):
    # Green vertical fins seen to the left under the T4 braking boards.
    uid = 1357571374
    ring = next(row[-1] for row in s.data["houses"] if row[0] == uid)
    pts = [s.pt(*p) for p in ring]
    a, b = max(s.ring(pts), key=lambda pair: (pair[0] - pair[1]).length)
    u = s.unit(b - a)
    if u.x < 0:
        u = -u
    w = s.left(u)
    c = sum(pts, s.V()) / len(pts)
    c.z = v.floor(c)
    v.exclude(c, u, 46, 15.23)
    s.box(c + Z * 3.87, 43.84, 12.17, 12.9, WALL, u)
    for h in (3.1, 6.56, 10.41):
        p = c + Z * h
        s.box(p, 44.71, 13.4, 0.47, IVORY, u)
        s.box(p - Z * 1.64, 44.31, 12.52, 2.97, TINT, u)
    for side in (-1, 1):
        for h in (6.56, 10.41):
            p = c + Z * h
            s.box(p + w * side * 6.72, 43.87, 0.18, 0.17, LIME, u)
        for j in range(36):
            p = c + u * ((j - 17.5) * 1.232) + w * side * 6.41
            s.box(p + Z * 6.97, 0.19, 0.56, 7.32, LIME, u)
        for j in range(9):
            p = c + u * 22.44 * side + w * (j - 4) * 1.48
            s.box(p + Z * 6.97, 0.28, 0.21, 7.32, LIME, u)
        p = c + u * side * 15.25 + Z * 10.84
        s.rod(p - Z * 0.8, p + Z * 3.59, 0.112, SILVER, 6)
        s.rod(p + Z * 3.48, p + Z * 3.75, 0.14, s.hot, 6)
        lights.pool(c + u * side * 12 - w * 9 + Z * 7.26, 4.44, 22, (0.19, 1, 0.38), size=15)
    s.box(c + Z * 11.13, 31.24, 9.37, 1.36, DARK, u)
    s.flush("Upper terrace · green fins, rooftop rail")
    return uid


def water(v, lights):
    # Select the reservoir by its actual triangulated water surface. The
    # two nozzles share its level and remain in place while the spray bends.
    reserves = set()
    for h, poly in s.data["ponds"]:
        x, y = poly[0]
        if 565 < x < 641 and -423 < y < -365:
            reserves.add(h)
    if len(reserves) != 1:
        raise ValueError("Check the Sakhir reservoir waterline")
    level = reserves.pop()
    s.scene["pond_level"] = level
    for x, y, width, depth in [(605, -392, 58, 48), (247, 215, 56, 41), (470, 187, 39, 43)]:
        v.exclude(s.pt(x, y), s.X, width, depth)
    for x, y in [(596, -395), (615, -391)]:
        c = s.pt(x, y, level)
        s.rod(c - Z * 0.18, c + Z * 0.111, 1.16, SILVER, 8)
        s.rod(c + Z * 0.06, c + Z * 13.81, 0.193, MIST, 6, 0.074)
        for i in range(30):
            u = s.az(i * tau / 30)
            start = c + u * s.uniform(0, 0.25)
            rise = s.uniform(10.47, 14.38)
            spread = u * s.uniform(1.32, 3.37)
            a = start
            for j in range(1, 17):
                t = j / 16
                b = start + Z * rise * (4 * t * (1 - t)) + spread * t + s.X * (t * t * 1.79)
                if j <= 7:
                    s.rod(a, b, 0.047, MIST, 4, 0.079)
                else:
                    p = a.lerp(b, s.uniform(0.12, 0.62))
                    s.rod(a, p, 0.037, MIST, 4, 0.018)
                a = b
        lights.pool(c + Z * 3.06, 1.72, 15, (0.459, 0.568, 0.88), size=4)
    s.flush("Upper reservoir · twin plumes")


def desert(v):
    # Warm rough cuts along the eastern skyline. The ground already follows
    # the surveyed climb and DEM. Alluvial slabs add a broken upper edge.
    for x, y, width, depth, count in [
        (884, 95, 136, 163, 127),
        (842, 294, 178, 65, 91),
        (635, 478, 108, 48, 94),
        (863, -290, 60, 198, 99),
    ]:
        for _ in range(count):
            c = s.pt(s.uniform(x - width, x + width), s.uniform(y - depth, y + depth))
            extent = s.uniform(2.63, 11.84)
            if not v.road.outside(c, extent + 1) or v.occupied(c, extent):
                continue
            height = s.uniform(0.18, 0.47) * extent
            u = s.az(s.uniform(0, tau))
            w = s.left(u)
            c.z = v.floor(c)
            base, cap = [], []
            for j in range(7):
                ray = s.az(j * tau / 7)
                edge = c + (u * ray.x + w * ray.y * 0.57) * extent * s.uniform(0.78, 1.13)
                peak = c.lerp(edge, s.uniform(0.26, 0.72))
                edge.z = v.floor(edge) - 0.33
                peak.z += height * s.uniform(0.89, 1.09)
                base.append(edge)
                cap.append(peak)
            s.solid(base, cap, ROCK if s.rng.random() < 0.63 else DUST, DUST)
        s.flush("Jebel plateau · weathered strata")


def kart(v):
    course = [s.pt(*p) for p in s.data["karting"][0]]
    anchors = []
    for d in (-1, 1):
        for i, (a, b) in enumerate(zip(course, course[1:])):
            axis = s.unit(b - a)
            n = max(1, round((b - a).length / 2.29))
            for j in range(n):
                p = a.lerp(b, (j + 0.5) / n) + s.left(axis) * (d * 4.54)
                p.z = v.floor(p) + 0.163
                s.box(p, (a - b).length / n + 0.125, 0.53, 0.51, WHITE if (i + j) % 2 else RED, axis)
            if d > 0:
                continue
            p = a - s.left(axis) * 7.83
            if any((p - t).xy.length < 38 for t in anchors):
                continue
            if min((p - other).xy.length for other in course) < 6.1:
                continue
            p.z = v.floor(p) - 0.13
            anchors.append(p)
            head = p + Z * 11.6
            s.rod(p, head, 0.113, SILVER, 6, 0.071)
            bank(head, s.left(axis), cols=3)
    footing(s.flush("BIKC · starting lights and karting blocks"), "kart track masts", anchors)
    outline = [s.pt(*p) for p in s.data["landmarks"]["415669577"][:-1]]
    lower = [p + Z * (v.floor(p) - 0.28) for p in outline]
    roof = max(p.z for p in lower) + 6.82
    s.solid(lower, [p + Z * roof for p in outline], WALL, WHITE)
    footing(s.flush("BIKC · garages"), "kart workshops", lower)
    u = s.unit(s.pt(1, 0.049))
    for j in range(14):
        a = s.pt(-408, 327, roof) + u * (j * 4.31)
        s.box(a - Z * 1.78, 4.13, 0.31, 2.49, TINT, u)
        s.box(a - Z * 0.34, 4.22, 0.51, 0.16, COOL, u)
    s.flush("BIKC · viewing boxes")
    v.exclude(s.pt(-377, 321), u, 82, 18.5)


def drag(v, lights):
    # These are independent asphalt lanes beside the main circuit. Keep
    # the divider continuous except where the mapped access roads cross.
    data = s.data["drag"]
    for index, ways in enumerate([[271528378, 1251965006], [271528411, 1251965000, 1251965005, 1251965004]]):
        length = 0
        for key in ways:
            path = [s.pt(*a) for a in data[str(key)]]
            for a, b in zip(path, path[1:]):
                count = max(1, ceil((b - a).length / 4.8))
                u = s.unit(b - a)
                if u.y > 0:
                    u = -u
                w = s.left(u)
                for i in range(count):
                    c = a.lerp(b, (i + 0.5) / count)
                    if not v.road.outside(c, 4.71):
                        continue
                    c.z = v.floor(c)
                    v.exclude(c, u, 5.5, 9.95)
                    for d in (-1, 1):
                        p = c + w * d * 3.44
                        p.z = v.floor(p) + 0.065
                        s.box(p, 0.84 * (a - b).length / count, 0.14, 0.027, IVORY, u)
                    edge = c + w * (4.04 if not index else -4.04)
                    edge.z = v.floor(edge) + 0.34
                    if not v.road.outside(edge, 1.1):
                        continue
                    s.box(edge, (b - a).length / count + 0.118, 0.311, 0.92, WHITE, u)
                    if length % 9 == 0 and not index:
                        s.box(edge + Z * 0.47, 0.52, 0.28, 0.138, COOL, u)
                    length += 1
    s.flush("Bahrain Drag Racing Club · twin lanes")
    # Launch markers at the tower end face the shut-down area.
    for x in (173.45, 182.25):
        p = s.pt(x, -342)
        p.z = v.floor(p)
        for j in range(9):
            s.box(p + s.X * (j - 4) * 0.68 + Z * 0.081, 0.54, 0.61, 0.025, RED if j % 2 else WHITE)
    for k in range(11):
        p = s.pt(178 - k * 1.83, -338 + k * 45)
        lights.pool(p + Z * (v.floor(p) + 8), 1.73, 25, (0.97, 0.84, 0.52), size=13)
    s.flush("Quarter mile · launch aprons")


def support(v, lights):
    """Service hall behind Victory and the shading arrays in car park 2."""
    points = [s.pt(*p) for p in s.data["landmarks"]["1176476960"][:-1]]
    skirt = [p + Z * (v.floor(p) - 0.26) for p in points]
    roof = max(p.z for p in skirt) + 8.01
    s.solid(skirt, [p + Z * roof for p in points], STONE, WHITE)
    footing(s.flush("Victory · service hall"), "hall foundations", skirt)
    v.exclude(s.pt(272, 618), s.unit(s.pt(1, -0.93)), 111, 31)
    u = s.unit(points[1] - points[0])
    for i in range(9):
        p = points[0].lerp(points[1], (i + 0.5) / 9) + Z * roof
        s.box(p - Z * 2, 7.71, 0.76, 3.32, TINT, u)
        s.box(p - Z * 0.3, 7.92, 1.31, 0.14, COOL, u)
    s.flush("Victory · gallery")
    # Long narrow mapped 'buildings' abutting car park 2 are open carports.
    omit = {1359417721, 1359393108, 1359393109, *range(1359393094, 1359393104)}
    feet = []
    for idx, _, _, _, ring in s.data["houses"]:
        if idx not in omit:
            continue
        pts = [s.pt(*p) for p in ring]
        a, b = max(s.ring(pts), key=lambda pair: (pair[0] - pair[1]).length)
        u = s.unit(b - a)
        w = s.left(u)
        center = sum(pts, s.V()) / len(pts)
        count = round((a - b).length / 8)
        pitch = (a - b).length / count
        for i in range(count + 1):
            base = center + u * ((i - count * 0.5) * pitch)
            base.z = v.floor(base) - 0.17
            feet.append(base)
            top = base + Z * 3.71
            s.rod(base, top, 0.106, SILVER, 6)
            for d in (-1, 1):
                wing = top + w * d * 5.47 + Z * 1.31
                s.rod(top - Z * 0.32, wing, 0.116, SILVER, 5)
                if i < count:
                    far = top + u * pitch
                    far.z = v.floor(far) + 3.54
                    s.poly([top, wing, wing + (far - top), far], WALL)
            if i % 5 == 2:
                s.box(top, 0.68, 0.45, 0.28, GOLD, u)
    footing(s.flush("Car park 2 · shade wings"), "parking shades", feet)
    return omit


def race_week(v, staff):
    kit = equipment(
        v,
        staff,
        [
            (385, -1),
            (521, 1),
            (633, -1),
            (705, -1),
            (825, 1),
            (981, -1),
            (1170, 1),
            (1350, -1),
            (1450, 1),
            (1501, -1),
            (1646, 1),
            (1767, -1),
            (1853, 1),
            (2079, -1),
            (2160, 1),
            (2234, -1),
            (2389, 1),
            (2542, -1),
            (2638, 1),
            (2730, -1),
            (2880, -1),
            (3094, 1),
            (3245, -1),
            (3352, 1),
            (3412, -1),
            (3567, -1),
            (3613, 1),
            (3780, -1),
            (3986, 1),
            (4086, -1),
            (4299, 1),
            (4527, -1),
            (4704, 1),
            (4819, -1),
            (4953, 1),
            (5138, -1),
            (5255, 1),
        ],
        [
            (522, -1),
            (668, 1),
            (735, -1),
            (956, 1),
            (1418, -1),
            (1552, 1),
            (1841, -1),
            (2052, 1),
            (2212, -1),
            (2499, -1),
            (2624, 1),
            (2779, -1),
            (3218, -1),
            (3356, -1),
            (3438, 1),
            (3619, -1),
            (3856, 1),
            (4034, -1),
            (4217, 1),
            (4488, -1),
            (4853, -1),
            (5011, 1),
        ],
        [
            (459, -1, 8),
            (790, -1, 9),
            (1085, 1, 7.9),
            (1497, -1, 8.99),
            (1834, -1, 7),
            (2111, -1, 8.42),
            (2568, -1, 7.61),
            (2696, 1, 14),
            (3260, -1, 8),
            (3538, 1, 10),
            (3824, -1, 9.36),
            (4170, 1, 7.54),
            (4710, -1, 11),
            (5080, 1, 6.3),
        ],
    )
    for k, d in [
        (662, -1),
        (852, 1),
        (1385, 1),
        (1456, -1),
        (1536, -1),
        (1701, -1),
        (2060, -1),
        (2192, 1),
        (2600, -1),
        (3401, -1),
        (3889, -1),
        (4070, 1),
        (4805, -1),
        (4952, -1),
    ]:
        kit.place(kit.hoist, v.road.roadside(k, d, 6.26), s.heading(k), 5.3, 2.86)


def oasis_safari(v, lights):
    # Jagged pale berms and a string of low tents inside the long loop.
    for x, y in [(290, 78), (305, 83), (320, 88), (335, 93), (350, 98), (366, 101)]:
        p = s.pt(x, y)
        p.z = v.floor(p)
        if v.road.outside(p, 11):
            v.tent(p, 13.14, 12.73, s.unit(s.pt(1, 0.3)), 3.72)
    s.flush("Oasis · guest tents")
    for x, y in [(275, 62), (332, 71), (344, -336), (573, -304), (860, -334), (432, 77)]:
        p = s.pt(x, y)
        if not v.road.outside(p, 11) or v.occupied(p, 8):
            continue
        p.z = v.floor(p) - 0.15
        u = s.unit(s.pt(0.97, 0.24))
        v.exclude(p, u, 13, 11)
        s.box(p + Z * 2.03, 12.46, 10.07, 4.62, STONE, u)
        s.box(p + Z * 3.46, 12.57, 10.11, 1.42, TINT, u)
        s.box(p + Z * 4.46, 13.18, 10.63, 0.34, WHITE, u)
        tent(p + Z * 4.71, u, 12.66, 10.48, 3.49, cables=False)
        lights.pool(p + Z * 6.27, 3.1, 18, (0.99, 0.71, 0.36), size=11)
        footing(s.flush("Oasis · raised pavilion"), "pavilion foundations", [p])


def grounds(v, lights):
    approaches(v, SILVER, GOLD)
    cars = Visitors(v)
    for x, y, axis, cols, rows in [
        (-355, -214, U, 117, 14),
        (-371, -624, U, 56, 14),
        (-228, 92, U, 74, 4),
        (-231, 341, U, 26, 5),
        (-209, -163, U, 36, 3),
        (-146, -481, V, 36, 12),
        (-329, 814, V, 83, 6),
        (75, 799, U, 36, 8),
        (344, -687, V, 53, 3),
        (76, -819, U, 28, 3),
    ]:
        cars.field(s.pt(x, y), axis, cols, rows, 0.71)
    trees = Park(v, broadleaf)
    for k in range(-136, 373, 11):
        for y in (-69, -145, 74, 103):
            trees.plant(q(k, y), s.uniform(7.82, 11.84), True)
    for k in range(-257, 427, 66):
        p = q(k, -84)
        p.z = v.floor(p)
        lights.pool(p + Z * 11.16, 3.7, 34, (0.976, 0.649, 0.385), size=16)
    for c, radius, count in [
        (s.pt(105, -411), 58, 89),
        (s.pt(612, -389), 43, 22),
        (s.pt(472, 190), 33, 15),
        (s.pt(256, 216), 46, 16),
    ]:
        for j in range(count):
            a = c + s.az(s.uniform(0, tau)) * s.uniform(radius * 0.59, radius)
            trees.plant(a, s.uniform(6.86, 10.82), True)
    for x, y, _ in s.data["trees"]:
        p = s.pt(x, y)
        if (p - s.pt(295, -16)).xy.length > 1775 or (x > 528 and y > 0):
            continue
        trees.plant(p, s.uniform(4.5, 9.3), p.x < 195 or s.rng.random() < 0.33, minimum=7.26)
    for side in (-1, 1):
        trees.undergrowth(1102, 1434, side, 9.22, 5)
    trees.undergrowth(529, 612, 1, 13.42, 4)


def build(v, lights, staff):
    s.group("07   /   Sakhir plateau and support circuits")
    water(v, lights)
    omit = support(v, lights)
    omit.add(upper(v, lights))
    drag(v, lights)
    kart(v)
    oasis_safari(v, lights)
    desert(v)
    s.group("08   /   Marshals and service openings")
    race_week(v, staff)
    s.group("09   /   Low-rise districts, visitors and date groves")
    city(v, omit)
    grounds(v, lights)
