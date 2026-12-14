"""Mapped seats and temporary race-weekend structures in the Royal Park."""

import studio as s
import autodrome as track
from palazzina import U, at, flag, zinc, ocean

Z = s.Z


def plan(vertices):
    """Minimum-area rectangle of a building footprint, in local axes."""

    def candidate(u):
        normal = s.left(u)
        along = [p.dot(u) for p in vertices]
        across = [p.dot(normal) for p in vertices]
        length = max(along) - min(along)
        depth = max(across) - min(across)
        c = u * ((max(along) + min(along)) * 0.5) + normal * ((max(across) + min(across)) * 0.5)
        return length * depth, c, u if length >= depth else normal, max(length, depth), min(length, depth)

    return min(
        (candidate(s.unit(b - a)) for a, b in s.ring(vertices) if (a - b).length > 0.1),
        key=lambda item: item[0],
    )[1:]


def stand(v, name, coords, rows, *, lift=1.65, sign=None, roof="open", pad=2.1, shorten=1.15):
    center, u, width, depth = plan([s.pt(*p) for p in coords])
    k, _ = s.nearest(center)
    side = 1 if (center - s.line[k]).dot(v.road.right[k]) > 0 else -1
    if (center - s.line[k]).dot(s.left(u)) < 0:
        u = -u
    n = s.left(u)
    front = center - n * (depth * 0.5)
    # A stationary building may predate a wider runoff or the event fence.
    # Check its actual angle against the installed barrier, even where the
    # wall turns independently of the vehicle path.
    limit = round(width * 0.5) + 88
    dx = [(v.road.roadside(i, side) - front) for i in range(k - limit, k + limit)]
    retreat = max([0, *[p.dot(n) + pad for p in dx if abs(p.dot(u)) <= width * 0.5 + 2]])
    front += n * retreat
    front.z = s.line[k].z
    w = width - shorten
    rise = 0.386
    lift = max(
        lift,
        max(
            v.floor(front + u * x + n * y) - front.z - y * rise / 0.84 + 0.63
            for x in (-w * 0.5, 0, w * 0.5)
            for y in (0, rows * 0.84)
        ),
    )
    a, b, back = v.stand(
        name,
        k,
        side,
        0,
        w,
        rows,
        roof,
        rise=rise,
        deck=lift,
        occupancy=0.955,
        footprint=(front, u),
        banner=sign if lift < 3.2 else None,
    )
    if lift >= 3.2:
        z = lift - 0.85
        c = a + Z * (z * 0.5 - 0.14)
        s.box(c, w, 0.16, z + 0.44, ocean, b)
        v.graphics.panel(c - back * 0.1, b, w, z, sign, round(w / (z * 4.3)))
    if w > 18:
        for j in range(round(w / 12)):
            p = a + Z * (lift + 0.27) + b * (w * ((j + 0.45) / round(w / 12) - 0.5)) - back * 0.21
            flag(p, b, s.uniform(0.58, 0.98), team=j % 3 != 1)
        s.flush(name + " · tricolori")
    return a, b, back, w


def spectators(v):
    s.group("05   /   Monza · i tifosi")
    buildings = {i: coords for i, kind, _, _, coords in s.data["structures"] if kind == "grandstand"}
    for i, name, rows, tile in [
        (231257063, "Piscina", 11, "tyre"),
        (1529562455, "Rettilineo", 10, "tyre"),
        (231026019, "Prima Variante Esterna", 30, "event"),
        (231265139, "Seconda Variante", 9, "energy"),
        (231265140, "Roggia", 9, "zero"),
        (231026027, "Ascari Tre", 12, "sea"),
        (194457674, "Ascari Due", 7, "sea"),
        (194457677, "Amici Autodromo", 11, "event"),
        (194457685, "Ascari Uno", 10, "sea"),
        (231260684, "Ascari", 11, "sea"),
        (194457688, "Uscita Ascari A", 10, "time"),
        (194457680, "Uscita Ascari B", 10, "time"),
        (194457686, "Museo", 9, "event"),
        (179794158, "Parabolica", 16, "event"),
        (194457681, "Parabolica Interna", 10, "consulting"),
        (194457691, "Ingresso Box", 9, "air"),
        (231026020, "Vedano", 16, "bridge"),
    ]:
        stand(
            v,
            name,
            buildings[i],
            rows,
            sign=tile,
            roof="full" if i in (179794158, 231026020) else "open",
            pad=4.23 if i == 231026019 else 2.53,
        )
    for i in (194457679, 194457667, 194457675, 194457672, 194457692):
        stand(v, "Laterale Parabolica", buildings[i], 14, sign="event", shorten=3)
    for i in (194457687, 194457670, 194457668, 194457690, 194457671, 194457666):
        stand(v, "Prato Parabolica", buildings[i], 5, sign="consulting", shorten=3.5)
    for j, i in enumerate((231026018, 231026024, 231026025)):
        stand(
            v, "Alta Velocità " + str(j + 1), buildings[i], 18, sign="city", lift=4.86, pad=8.91, shorten=4.7
        )
    track.bleachers(
        v,
        "Prima Variante · uscita",
        [(131.5, -632.7), (121.7, -702.6)],
        12,
        banner="strip",
        lift=2.5,
        sections=2,
    )
    track.bleachers(
        v, "Biassono", [(101.1, -865.6), (143.4, -991.7)], 6, banner="exchange", lift=1.42, sections=3
    )
    track.bleachers(v, "Roggia interna", [(696, -1214), (772, -1213)], 8, banner="event", lift=1.22)
    track.bleachers(v, "Lesmo", [(1217, -1418), (1254, -1368)], 7, banner="computer", lift=1.32)
    track.bleachers(v, "Seconda di Lesmo", [(1265, -1099), (1231, -1020)], 6, banner="work", lift=1.05)
    track.bleachers(v, "Variante Ascari", [(270, -440), (273, -356)], 10, banner="sea", lift=1.8)
    track.bleachers(v, "Serraglio", [(429, -489), (377, -452)], 5, banner="event", lift=1.1)
    track.bleachers(v, "Ingresso Parabolica", [(223, 467), (230, 377)], 9, banner="time", lift=1.39)
    track.bleachers(v, "Tribuna Vedano", [(-41, 541), (-56, 500)], 8, banner="tyre", lift=1.45)


def wedges(v, lane):
    """The pit fork is marked in blue, with a short yellow flexible bollard."""
    r = v.road
    blue = s.mat("Runoff paint", "338acd", grain=6)

    def split(k):
        a = r.at(k, 6.49, 0.023)
        b = lane(k - 5480, -2.12, 0.023)
        t = min(1, max(0, (k - 5595) / 33))
        return a, a.lerp(b, t)

    for k in range(5595, 5632):
        a, b = split(k)
        c, d = split(k + 1)
        s.poly([a, b, d, c], blue)
        for p, q in [(a, c), (b, d)]:
            u = s.unit(q - p)
            side = s.left(u) * 0.083
            s.poly([x + Z * 0.008 for x in (p - side, q - side, q + side, p + side)], s.white)
    r.across(5595, -r.limit(5595, -1), 6.65, 0.17)
    p = r.at(5595, 6.55)
    for h, m in enumerate([r.gold, r.gold, s.white, r.gold, r.gold]):
        s.rod(p + Z * h * 0.19, p + Z * (h + 1) * 0.19, 0.13, m, 10)
    p = r.roadside(5632, 1, -0.16)
    u = r.right[5632]
    s.box(p + u * 0.48 + Z * 0.52, 2.12, 1.93, 1.37, s.blue, u)
    v.graphics.panel(p + u * 0.48 + Z * 0.58 - s.heading(5632) * 0.99, u, 2.13, 1.11, "strip")
    # Secondary kerbs in the two chicanes are made of orange ramps.
    orange = s.mat("Road marking", "f4780c")
    for a, b, d in [(877, 896, 1), (916, 938, -1), (2075, 2097, -1), (2122, 2141, 1), (3884, 3907, -1)]:
        for k in range(a, b):

            def crest(i):
                h = min(1, (i - a + 0.01) / 3, (b - i + 0.01) / 3)
                x = r.limit(i, d) + 1.56
                return [
                    r.at(i, d * (x + y), 0.029 + z * h)
                    for y, z in [(0, 0), (0.24, 0.1), (0.57, 0.1), (0.83, 0)]
                ]

            p, q = crest(k), crest(k + 1)
            for i in range(3):
                s.poly([p[i], p[i + 1], q[i + 1], q[i]][::d], orange)
    track.stripes(r, -1, [(1271, 0), (1371, 2.1), (1804, 2.74), (1932, 0)], [r.apron])
    track.stripes(
        r, 1, [(2098, 1.2, 0), (2113, 2.32, 12.23), (2126, 2.1, 7.5), (2149, 1.14, 0)], [None, blue]
    )
    for i in range(5632, 5680, 4):
        p = r.roadside(i, 1, 0, 0.84)
        s.box(p, 0.045, 0.63, 1.41, s.iron, s.heading(i))
    s.flush("Blue fork and secondary kerbs")


def walkways(v):
    s.group("06   /   Passerelle e servizio pista")
    r = v.road
    yellow = s.mat("Painted steel · yellow", "ffcf00", 0.53, 0.21)
    for k, tile in ((604, "tyre"), (4366, "time"), (4660, "time")):
        u = s.heading(k, 10)
        b = s.left(u)
        if k == 604:
            # A single centred panel and continuous yellow-clad piers.
            a, c = r.roadside(k, -1, 3.31), r.roadside(k, 1, 3.37)
            length = (a - c).length
            top = (a + c) * 0.5 + Z * 7.2
            s.box(top, length + 3.75, 3.52, 3.47, yellow, b)
            for d in (-1, 1):
                v.graphics.panel(top + u * (1.77 * d), b * d, 16.21, 3.36, tile)
            for low in (a, c):
                s.box(low + Z * 4.16, 4.15, 3.82, 10.15, yellow, b)
                base = low.copy()
                base.z = v.floor(base) - 0.12
                s.box(base + Z * 0.42, 4.56, 4.03, 0.95, s.concrete, b)
                v.exclude(low, b, 4.56, 4.43)
        else:
            v.bridge(k, tile, width=3.48, clearance=5.91)
        for side in (-1, 1):
            p = r.roadside(k, side, 3.23)
            h = p.z + 6.38
            # Stair flights turn parallel to the fences at each landing.
            along = u * side
            origin = p + along * 1.66 - b * side * 0.39
            ground = v.floor(origin + along * 10.74)
            rise = (h - ground) / 36
            color = zinc if k == 604 else s.steel
            for j in range(36):
                q = origin + along * (0.302 * j)
                q.z = h - rise * (j + 0.5)
                s.box(q, 0.32, 2.28, 0.147, color, along)
                if j % 4 == 0:
                    for sign in (-1, 1):
                        a = q + b * (sign * 1.14)
                        s.rod(a, a + Z * 1.12, 0.041, color, 5)
            for d in (-1, 1):
                a = origin + b * (d * 1.14)
                a.z = h
                c = a + along * 10.91
                c.z = ground
                s.rod(a - Z * 0.15, c - Z * 0.15, 0.174, color, 5)
                for lift in (0.56, 1.1):
                    s.rod(a + Z * lift, c + Z * lift, 0.04, color, 5)
            v.exclude(origin + along * 5.4, along, 11.7, 2.67)
    s.flush("Passerelle · landings and flights")


def crews(v, staff):
    from equipment import Visitors

    kit = track.equipment(
        v,
        staff.staff,
        [
            (520, -1),
            (742, 1),
            (853, 1),
            (965, -1),
            (1143, 1),
            (1324, -1),
            (1590, 1),
            (1824, 1),
            (1961, -1),
            (2081, 1),
            (2242, -1),
            (2482, 1),
            (2626, 1),
            (2786, -1),
            (2910, -1),
            (3163, 1),
            (3440, -1),
            (3674, 1),
            (3754, -1),
            (3917, 1),
            (4076, -1),
            (4309, 1),
            (4476, -1),
            (4782, -1),
            (5028, 1),
            (5116, -1),
            (5346, 1),
            (5488, -1),
            (5613, -1),
        ],
        [
            (111, -1),
            (614, 1),
            (837, -1),
            (996, 1),
            (1240, 1),
            (1985, 1),
            (2168, -1),
            (2520, -1),
            (2841, 1),
            (3421, -1),
            (3832, 1),
            (3903, -1),
            (4176, 1),
            (4530, -1),
            (5192, -1),
        ],
        [
            (826, 1, 5.42),
            (1019, -1, 4.13),
            (2090, 1, 9.71),
            (2488, -1, 10.23),
            (2783, -1, 11.52),
            (3823, 1, 9.4),
            (4027, -1, 7.68),
            (5083, -1, 6.83),
            (5211, -1, 12.87),
        ],
    )
    for k, d, z in [
        (767, 1, 5),
        (881, 1, 4),
        (942, -1, 8),
        (1903, -1, 7),
        (2214, 1, 9),
        (2444, -1, 9),
        (2822, 1, 10),
        (3784, -1, 8),
        (4165, 1, 8),
        (5134, -1, 8),
        (5230, 1, 15),
    ]:
        kit.place(kit.hoist, v.road.roadside(k, d, z), s.heading(k), 9.52, 3.17)
    for k, d, off, width, yaw in [
        (451, 1, 36, 13, 0.45),
        (623, -1, 19, 12, 1.12),
        (983, 1, 48, 14, 0.63),
        (2102, -1, 32, 11, 0.46),
        (2511, 1, 32, 11, 0.73),
        (4012, -1, 43, 13, 0.54),
        (4137, -1, 27, 10, 0.64),
        (4896, 1, 24, 12, 0.18),
        (5411, -1, 49, 13, 0.82),
    ]:
        v.screen(k, d, off, width, yaw=yaw)
    yard = Visitors(v)
    for x, y, n, m in [
        (-241, 142, 27, 3),
        (-121, 171, 21, 4),
        (-28, 90, 11, 3),
        (-215, -101, 39, 3),
        (-109, -116, 24, 3),
    ]:
        yard.field(at(x, y), U, n, m)
