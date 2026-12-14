"""Austin · Texas hills, campgrounds, service roads and spectator access."""

import itertools
from math import atan2, ceil, cos, pi, sin

import studio as s
from architecture import city
from autodrome import equipment, guard_rail
from equipment import Visitors
from park import Park, broadleaf
from texas_pits import BONE, GLASS, RED, SILVER, STEEL
from trackside import Z, attribute, footing

BLACK = s.mat("Super Stage · truss", "1a1a20")
RUBBER = s.mat("RV tyres", "222124", grain=5)
BLUE = s.mat("Flag · union blue", "182b50")
FLY = s.unit(s.pt(0.63, -0.78))
SKIN = s.mat("Coach enamel", "f1eee1", 0.29, 0.22)


def flag(v, p, size, texan=False):
    base = p.copy()
    base.z = v.floor(p) - 0.11
    top = base + Z * size * 3.83
    s.rod(base, top + Z * 0.21, 0.051 * size, SILVER, 9, 0.016 * size)
    s.rod(base, base + Z * 0.82, 0.134 * size, BONE, 8)
    footing(s.flush("Flagstaff"), "flag bases", [base])
    v.exclude(base, s.X, 1.25, 1.25)
    uv = []
    across = s.left(FLY)

    def panel(points, mat, shift=0):
        verts = []
        for a, b in points:
            x, y = a / 30, b / 13
            flutter = sin(9 * x + y * 0.74) * (x**0.6) * 0.18
            verts.append(
                top
                + size
                * (
                    FLY * (x * (1.53 if texan else 1.9))
                    + across * (flutter + shift)
                    - Z * (y + 0.061 * x)
                )
            )
            uv.append((x, y))
        s.poly(verts, mat)

    for i in range(30):
        for j in range(13):
            if texan:
                levels = (6, 6.5, 7) if j == 6 else (j, j + 1)
                for a, b in itertools.pairwise(levels):
                    panel(
                        [(i, a), (i + 1, a), (i + 1, b), (i, b)],
                        BLUE if i < 10 else RED if a >= 6.5 else s.white,
                    )
            else:
                m = BLUE if i < 12 and j < 7 else RED if j % 2 == 0 else s.white
                panel([(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)], m)
    points = (
        [(5, 6.5, 3.61)]
        if texan
        else [(1 + (i % 2) + 2 * j, 0.71 + 0.69 * i, 0.367) for i in range(9) for j in range(6 - i % 2)]
    )
    for x, y, scale in points:

        def corner(i, x=x, y=y, scale=scale):
            t = i * pi / 5
            radius = scale * (0.382 if i % 2 else 1)
            return x + radius * sin(t) * (1.4 if texan else 1.22), y - radius * cos(t)

        for j in range(10):
            for d in (-1, 1):
                panel([(x, y), corner(j), corner(j + 1)], s.white, d * 0.008)
    attribute(s.flush("Lone Star" if texan else "Stars and Stripes"), uv, "Flags")


def bridges(v):
    # Read both skew and asymmetric landings from the mapped centre lines.
    # The blue and red signs on the Esses bridge face opposite ways.
    specs = {
        191582144: (1090, "sea", "computer", 6.73, 5),
        1285657865: (2096, "air", None, 6.13, 3),
        191582102: (4401, "time", None, 7.09, 7),
    }
    for key, ends in s.data["walkways"]:
        station, tile, reverse, clearance, count = specs[key]
        a, b = [s.pt(*point) for point in ends]
        p = s.line[station]
        right = v.road.right[station]
        if (b - a).dot(right) < 0:
            a, b = b, a
        u = s.unit(b - a)
        tilt = atan2(u.dot(s.left(right)), u.dot(right))
        spans = [(p - a).dot(u), (b - p).dot(u)]
        v.bridge(station, tile, 4.72, clearance, tilt, spans, reverse=reverse, repeat=count)
        fascia = RED if station != 2096 else BLACK
        forward = s.left(u)
        for index, span in enumerate(spans):
            side = 2 * index - 1
            end = p + u * (span * side) + Z * (clearance + 0.49)
            out = forward if station != 1090 else -forward
            v.exclude(end, u, 8.6, 10.3)
            # T3 has a prominent red landing, with stairs on the lower side.
            deck = end + u * (side * 2.61)
            low = v.floor(deck)
            s.box(deck - Z * 0.31, 5.3, 5.29, 0.62, BLACK, u)
            feet = []
            for d in (-1, 1):
                for t in (-1, 1):
                    tip = deck + u * d * 2.41 + out * t * 2.44
                    base = tip.copy()
                    base.z = v.floor(tip) - 0.14
                    s.rod(base, tip + Z * 2.46, 0.123, SILVER, 6)
                    feet.append(base)
                s.box(deck + out * d * 2.51 + Z * 0.97, 5.3, 0.23, 3.14, fascia, u)
            s.box(deck + u * side * 2.53 + Z * 0.93, 5.27, 0.24, 3.22, fascia, forward)
            if end.z - low > 1.18:
                target = deck + out * max(5, 2.7 + 1.63 * (end.z - low))
                target.z = min(end.z - 0.34, v.floor(target) - 0.05)
                start = deck + out * 2.59
                steps = max(3, ceil((start.z - target.z) / 0.177))
                v.exclude((start + target) * 0.5, u, 5.6, (target - start).xy.length + 1.76)
                for j in range(steps):
                    mid = start.lerp(target, (j + 0.5) / steps)
                    s.box(
                        mid,
                        4.32,
                        (target - start).xy.length / steps + 0.01,
                        0.21,
                        SILVER,
                        u,
                    )
                for a in (-2.2, 2.2):
                    left, right_end = start + u * a, target + u * a
                    foot = right_end.copy()
                    foot.z = v.floor(foot) - 0.142
                    feet.append(foot)
                    s.rod(foot, right_end + Z * 1.51, 0.13, SILVER, 6)
                    s.poly(
                        [
                            left - Z * 0.31,
                            right_end - Z * 0.31,
                            right_end + Z * 1.53,
                            left + Z * 1.53,
                        ],
                        fascia,
                    )
                    s.rod(left + Z * 1.6, right_end + Z * 1.6, 0.071, STEEL, 6)
            footing(s.flush("Pedestrian ramp · " + str(station)), "stair columns", feet)


def portals(v):
    # These are the mouths of the access tunnels. Keep the continuous race
    # surface above them and bury the cut on the road side of the apron.
    for _, points in s.data["tunnels"]:
        for end in (points, points[::-1]):
            c, n = (s.pt(*a) for a in end[:2])
            u = s.unit(n - c)
            if not v.road.outside(c, 2) or v.occupied(c, 6):
                continue
            a = s.left(u)
            c.z = v.floor(c) - 0.16
            v.exclude(c, a, 12, 12)
            s.box(c + Z * 2.05, 10.62, 1.04, 4.52, BLACK, a)
            s.box(c + Z * 4.56, 11.36, 3.43, 0.82, BONE, a)
            for dx in (-5.4, 5.4):
                p = c + a * dx
                s.box(p + Z * 2.09, 0.97, 3.25, 4.75, BONE, a)
                far = p - u * 7.42 + a * (dx * 0.25)
                far.z = v.floor(far) - 0.08
                s.poly([p, far, far + Z * 1.08, p + Z * 4.53], BONE)
                s.rod(p + Z * 4.62, far + Z * 1.17, 0.09, STEEL)
            s.flush("Course tunnels · retaining walls")


def super_stage(v):
    # Unlike the permanent amphitheater, the Super Stage faces out across
    # the concert lawn from the long straight, just before the crest.
    u = s.unit(s.pt(-0.968, 0.252))
    n = s.left(u)
    p = s.pt(1040, -690, 14.98)
    v.exclude(p, u, 67, 31)
    feet = []
    for x in (-27, -16, 16, 27):
        for y in (-9.2, 8.8):
            q = p + u * x + n * y
            for dx in (-0.79, 0.79):
                a = q + u * dx
                base = a.copy()
                base.z = v.floor(a) - 0.1
                feet.append(base)
                s.rod(base, a + Z * 24.6, 0.198, BLACK)
            for j in range(14):
                s.rod(
                    q - u * 0.79 + Z * (j * 1.72),
                    q + u * 0.79 + Z * ((j + 1) * 1.72),
                    0.083,
                    SILVER,
                    5,
                )
                s.rod(
                    q + u * 0.79 + Z * (j * 1.72),
                    q - u * 0.79 + Z * ((j + 1) * 1.72),
                    0.083,
                    SILVER,
                    5,
                )
    footing(s.flush("Super Stage · truss towers"), "concert stage piers", feet)
    s.box(p + Z * 1.02, 58.7, 23.18, 3.47, BLACK, u)
    s.box(p + Z * 22.7, 57.45, 24.18, 1.44, BLACK, u)
    s.box(p + Z * 12.79 + n * 8.51, 54.9, 0.83, 19.85, SILVER, u)
    for dx in (-21.5, 21.5):
        a = p + u * dx - n * 9.44 + Z * 12.8
        s.box(a, 9.21, 0.9, 16.85, BLACK, u)
        v.graphics.panel(a - n * 0.49, u, 8.79, 6.31, "event")
    v.graphics.panel(p + Z * 13.7 + n * 8.06, u, 29.1, 11.75, "video")
    for i in range(-13, 14):
        q = p + u * (i * 1.09) - n * 9 + Z * 21.46
        s.rod(q, q - Z * 0.62, 0.24, BLACK)
        s.rod(q - Z * 0.62, q - Z * 0.67, 0.19, s.lamp)
    s.flush("Concert lawn · Super Stage")


def motorhomes(v):
    # Vary the side graphics and the air conditioners while sharing mesh
    # data. A motorhome is only accepted if all six tyres sit on the slope.
    from mathutils import Matrix
    from trackside import instance

    tires = [s.V((x, d * 0.982, 0)) for x in (-4.01, -2.71, 3.79) for d in (-1, 1)]
    models = []
    for i, trim in enumerate([SILVER, BLACK, BONE, BLUE]):

        def coach(i=i, trim=trim):
            s.box(s.V((0, 0, 0.79)), 10.65, 2.49, 0.53, BLACK)
            s.box(s.V((0, 0, 2.14)), 11.47, 2.65, 2.83, SKIN)
            s.box(s.V((0, 0, 3.61)), 11.23, 2.57, 0.165, BONE)
            s.box(s.V((5.68, 0, 2.54)), 0.18, 2.59, 1.66, GLASS[1])
            s.box(s.V((5.7, 0, 1.24)), 0.23, 2.63, 0.82, trim)
            for j in range(2 + i % 2):
                s.box(s.V((-3.35 + j * 3.4, 0, 3.85)), 1.32, 1.18, 0.36, STEEL)
            for d in (-1, 1):
                s.box(s.V((0, d * 1.334, 1.85)), 11.47, 0.08, 0.37, trim)
                for dx in (-4.39, -2.03, 0, 2.1, 4.58):
                    s.box(s.V((dx, 1.349 * d, 2.7)), 1.78, 0.094, 0.92, GLASS[i % 3])
                for j in range(3):
                    s.box(
                        s.V((0.07, 1.35 * d, 1.21 + j * 0.13)),
                        11.07,
                        0.051,
                        0.057,
                        trim,
                    )
                s.box(s.V((5.57, 1.37 * d, 1.37)), 0.153, 0.166, 0.3, s.lamp)
                s.box(s.V((-5.75, 1.17 * d, 1.39)), 0.131, 0.149, 0.51, RED)
            for p in tires:
                c = p + Z * 0.49
                s.rod(c - s.Y * 0.264, c + s.Y * 0.264, 0.493, RUBBER, 12)
                s.rod(c - s.Y * 0.272, c + s.Y * 0.272, 0.298, SILVER, 10)

        mesh = s.prototype(coach)
        mesh.name = "Static_coach_" + str(i)
        models.append(mesh)
    for start, end, side, offset in [
        (2611, 2751, 1, 16.5),
        (2809, 3239, 1, 13.82),
        (2890, 3232, 1, 33.7),
        (979, 1099, 1, 114),
        (1135, 1335, 1, 107),
        (1157, 1312, 1, 127),
        (1130, 1287, 1, 151),
    ]:
        for k in range(start, end, 6):
            c = v.road.roadside(k, side, offset)
            u = v.road.right[k] * -side
            n = s.left(u)
            if v.occupied(c, 3.39) or not v.road.outside(c, 7.12) or s.rng.random() < 0.12:
                continue
            low = v.floor(c - u * 4)
            high = v.floor(c + u * 4)
            a, b = v.floor(c - n), v.floor(c + n)
            up = (u + Z * ((high - low) / 8)).cross(n + Z * ((b - a) * 0.5)).normalized()
            if up.z < 0.989:
                continue
            fwd = n.cross(up).normalized()
            basis = Matrix([fwd, up.cross(fwd), up]).transposed()
            c.z = (a + b) * 0.5 - 0.014
            if any(abs((q := c + basis @ p).z - v.floor(q)) > 0.072 for p in tires):
                continue
            obj = instance(s.choice(models), c, u)
            obj.rotation_euler = basis.to_euler()
            footing(obj, "RV tyres", tires, tolerance=(0.077, 0.095))
            v.exclude(c, u, 12, 3.21)


def mast(v, p, height):
    u = s.unit(s.pt(0.62, -0.78))
    base = p.copy()
    base.z = v.floor(base) - 0.13
    crown = base + Z * height
    s.rod(base, crown, 0.33, SILVER, 7, 0.103)
    s.box(crown, 3.43, 0.32, 0.23, STEEL, u)
    for d in (-1, 1):
        for j in (-1, 0, 1):
            a = crown + u * (j * 1.1) + Z * d * 0.4
            s.box(a, 1, 0.46, 0.68, s.iron, u)
            s.box(a - s.left(u) * 0.24, 0.85, 0.09, 0.54, STEEL, u)
    footing(s.flush("Mast · service field"), "area lights", [base])
    v.exclude(p, u, 2, 2)


def services(v, staff):
    kit = equipment(
        v,
        staff,
        [
            (408, 1),
            (539, -1),
            (645, 1),
            (834, 1),
            (1129, -1),
            (1220, 1),
            (1350, -1),
            (1580, 1),
            (1724, -1),
            (1882, 1),
            (2150, -1),
            (2281, 1),
            (2436, -1),
            (2538, 1),
            (2800, -1),
            (3060, 1),
            (3298, -1),
            (3527, 1),
            (3706, -1),
            (3917, -1),
            (4067, 1),
            (4224, -1),
            (4450, 1),
            (4728, 1),
            (4949, -1),
            (5140, 1),
            (5334, 1),
        ],
        [
            (459, -1),
            (607, 1),
            (728, 1),
            (923, -1),
            (1068, -1),
            (1203, 1),
            (1470, -1),
            (1702, 1),
            (1868, -1),
            (2102, 1),
            (2220, -1),
            (2514, -1),
            (2685, 1),
            (2898, -1),
            (3150, 1),
            (3485, 1),
            (3641, -1),
            (3780, -1),
            (3970, -1),
            (4168, 1),
            (4340, -1),
            (4587, -1),
            (4860, -1),
            (5012, 1),
            (5236, 1),
        ],
        [
            (436, -1, 9),
            (901, -1, 11),
            (1277, -1, 12),
            (1550, 1, 8),
            (1780, -1, 10),
            (2120, -1, 13),
            (2260, 1, 8),
            (2602, -1, 13),
            (2856, -1, 12),
            (3227, -1, 21),
            (3309, 1, 9),
            (3789, -1, 10),
            (4044, 1, 8),
            (4522, 1, 13),
            (4988, 1, 8),
        ],
    )
    for k, d in [
        (417, -1),
        (705, 1),
        (913, -1),
        (1271, 1),
        (1712, -1),
        (2508, -1),
        (2818, 1),
        (3682, 1),
        (3939, -1),
        (4226, 1),
        (4911, -1),
        (5273, 1),
    ]:
        kit.place(kit.hoist, v.road.roadside(k, d, 8.6), s.heading(k), 6.21, 3.58)
    for k, d, gap, width in [
        (465, -1, 12, 13),
        (611, -1, 17, 10),
        (661, 1, 12, 11),
        (851, -1, 13, 12),
        (1015, -1, 15, 19),
        (1154, -1, 8, 11),
        (1342, 1, 24, 15),
        (1444, -1, 15, 12),
        (1637, 1, 12, 15),
        (1914, -1, 15, 14),
        (2027, -1, 13, 12),
        (2223, -1, 13, 11),
        (2495, -1, 19, 15),
        (2876, -1, 9, 13),
        (3358, -1, 9, 14),
        (3638, -1, 11, 14),
        (3746, 1, 11, 16),
        (3961, 1, 16, 11),
        (4206, -1, 13, 13),
        (4341, -1, 11, 15),
        (4720, -1, 23, 15),
        (4973, 1, 8, 12),
        (5254, -1, 13, 14),
    ]:
        p = v.road.roadside(k, d, gap)
        if v.road.outside(p, 7.8) and not v.occupied(p, 7.3):
            v.screen(k, d, v.road.barrier(k, d) + gap, width, 0.64)
    guard_rail(
        v,
        [
            (423, 590, -1),
            (735, 867, 1),
            (1204, 1383, -1),
            (1849, 2089, 1),
            (2160, 2484, -1),
            (2640, 3100, -1),
            (3450, 3692, 1),
            (4221, 4321, -1),
            (4582, 4933, 1),
        ],
    )
    for k, d, gap in [
        (70, 1, 64),
        (316, 1, 64),
        (568, 1, 31),
        (632, 1, 21),
        (974, 1, 52),
        (1294, -1, 30),
        (1620, -1, 72),
        (1951, 1, 48),
        (2502, 1, 26),
        (2747, 1, 33),
        (3050, 1, 57),
        (3339, 1, 58),
        (3699, 1, 49),
        (3917, 1, 42),
        (4170, -1, 22),
        (4337, 1, 54),
        (4502, -1, 62),
        (4739, 1, 22),
        (5146, 1, 30),
        (5364, 1, 36),
    ]:
        p = v.road.roadside(k, d, gap)
        if not v.occupied(p, 3.3) and v.road.outside(p, 4.2):
            mast(v, p, s.uniform(18, 25))


def park(v):
    for k, d, gap, count in [
        (468, -1, 17, 7),
        (846, -1, 6, 6),
        (930, 1, 37, 9),
        (1126, 1, 66, 11),
        (1467, 1, 20, 6),
        (1761, -1, 36, 7),
        (1870, 1, 47, 12),
        (2196, 1, 28, 12),
        (2504, 1, 31, 14),
        (3095, -1, 31, 9),
        (3538, -1, 35, 12),
        (3652, 1, 43, 8),
        (4148, 1, 23, 6),
        (4617, -1, 36, 9),
        (4981, 1, 31, 11),
        (5298, 1, 38, 6),
    ]:
        for j in range(count):
            i = (k + j * 10) % s.N
            p = v.road.roadside(i, d, gap)
            if v.occupied(p, 5.38) or not v.road.outside(p, 6.73):
                continue
            p.z = v.floor(p)
            if max(abs(v.floor(p + s.az(j * pi / 4) * 5.12) - p.z) for j in range(8)) < 0.73:
                v.tent(p, 8.94, 8.82, s.heading(i), 3.3)
    for i in range(11):
        p = s.pt(380 + i * 12.55, -585 - i * 1.53)
        p.z = v.floor(p)
        if not v.occupied(p, 6.6):
            v.tent(p, 11.98, 14.26, s.unit(s.pt(1, -0.13)), 4.22)
    s.flush("USGP · support paddock and team tents")
    # Exclude the 2026 map's new works inside Grand Plaza and the footprints
    # of the structures built separately to the 2024 event plan.
    city(
        v,
        omit=(
            376713391,
            376713392,
            376713393,
            460658888,
            460658889,
            460658890,
            460658891,
            460658892,
            460683347,
            1183793500,
            1183793496,
            998801547,
            998801549,
            847730369,
            847781223,
            1216518886,
            1216518887,
        ),
    )
    visitors = Visitors(v)
    for x, y, dx, dy, n, h in [
        (-266, 129, 0.8, 0.59, 64, 9),
        (-49, 249, 0.8, 0.59, 42, 9),
        (-222, -598, 0.83, -0.6, 47, 5),
        (-438, -74, 0.71, -0.71, 38, 8),
        (455, -748, 0.99, -0.098, 64, 4),
        (635, -222, 0.79, 0.61, 43, 5),
        (498, -12, 0.81, 0.58, 42, 4),
        (1392, -946, 0.97, -0.27, 38, 5),
        (869, -879, 0.96, -0.21, 51, 7),
        (456, -544, 1, -0.18, 24, 3),
        (925, -335, 0.85, -0.48, 26, 4),
    ]:
        visitors.field(s.pt(x, y), s.unit(s.pt(dx, dy)), n, h, 0.73)


def scrub(v):
    s.group("09   /   Travis County · woodland and farm lots")

    # Low, broad canopies and isolated stands of trees on the uphill side
    # of the Esses. Leave the centre of the concert field unobstructed.
    def oak(i, image, bark):
        return broadleaf(1 + 3 * i, image, bark)

    grove = Park(v, oak)
    for a, b, d, gap, distance, h in [
        (474, 552, -1, 41, 13, 8),
        (633, 768, 1, 107, 14, 7),
        (815, 1012, 1, 94, 17, 9),
        (1165, 1294, 1, 81, 14, 9),
        (1553, 1755, 1, 32, 9, 9),
        (1680, 1824, 1, 79, 10, 8),
        (1850, 1950, -1, 51, 12, 7),
        (2108, 2244, -1, 31, 13, 7),
        (2390, 2538, 1, 82, 11, 8),
        (2650, 2698, 1, 46, 8, 7),
        (4007, 4114, 1, 32, 12, 6),
        (4610, 4832, 1, 32, 15, 6),
        (5005, 5124, 1, 82, 12, 8),
        (5312, 5413, 1, 91, 12, 8),
    ]:
        grove.avenue(a, b, d, gap, distance, h)
        if distance < 11:
            grove.undergrowth(a, b, d, gap, 5)
    for x, y in s.data["woodland"]:
        grove.plant(s.pt(x, y), s.uniform(5.3, 11.3))
    for coord in s.data["trees"]:
        grove.plant(s.pt(*coord), s.uniform(4.5, 9.38))
    for x, y, r, n in [
        (154, 23, 41, 43),
        (495, -366, 40, 51),
        (874, -443, 35, 36),
        (1116, -355, 84, 180),
        (1280, -378, 115, 270),
        (549, -501, 32, 11),
        (336, -270, 27, 14),
        (-102, -719, 101, 150),
    ]:
        for i in range(n):
            grove.plant(s.pt(x + s.uniform(-r, r), y + s.uniform(-r, r)), s.uniform(5, 11.1))
    s.bpy.data.orphans_purge(do_recursive=True)


def build(v, staff):
    s.group("06   /   Hill flags, grand plaza and three overpasses")
    bridges(v)
    portals(v)
    for k, d, offset, size, tx in [
        (591, 1, 9.04, 7.9, False),
        (2130, 1, 12.63, 8.45, True),
        (609, 1, 6.21, 3.6, True),
        (898, 1, 10.7, 4.1, False),
        (1586, 1, 17, 4.8, True),
        (2484, 1, 8, 4.96, False),
        (3750, 1, 20, 4.4, True),
        (4876, -1, 15.24, 4.12, False),
    ]:
        flag(v, v.road.roadside(k, d, offset), size, tx)
    s.group("07   /   Concert lawn and track services")
    super_stage(v)
    services(v, staff)
    s.group("08   /   Support paddock and campgrounds")
    motorhomes(v)
    park(v)
    scrub(v)
