"""Temporary race installations, the marina and the Turnpike in Miami Gardens."""

from itertools import pairwise
from math import cos, floor, pi, sin

import autodrome as track
import studio as s
from trackside import Z, footing


def paint(r, dark):
    """Keep the palm silhouettes inside each sloping, curved runoff panel."""

    def point(x, fraction, side, lift=0):
        k = floor(x)

        def sample(i):
            start = r.limit(i, side)
            d = start + (r.barrier(i, side) + 0.25 - start) * fraction
            return r.at(i, side * d, 0.017 - 0.082 * fraction + lift)

        return sample(k).lerp(sample(k + 1), x - k)

    for k, side, scale, lean in [
        (342, -1, 0.65, -0.18),
        (533, -1, 0.69, 0.4),
        (1098, 1, 0.62, -0.38),
        (1221, -1, 0.64, 0.3),
        (1362, 1, 1.32, -0.25),
        (1485, 1, 1.32, 0.35),
        (1546, 1, 1.09, -0.47),
        (3057, 1, 0.8, 0.1),
        (4817, 1, 0.91, -0.27),
        (4956, 1, 0.7, 0.49),
    ]:

        def leaf(x, y, k=k, scale=scale, side=side):
            return point(k + scale * x, 0.644 + y * 0.0195, side)

        # Broad brush marks with individually serrated fronds.
        for j in range(-4, 5):
            angle = j * 0.39 + lean
            a, b = sin(angle), -cos(angle)
            length = 23.1 - abs(j) * 1.3

            def end(t, w, a=a, b=b, length=length):
                bend = 5.3 * t * t
                return leaf(a * length * t - b * w, b * length * t + a * w + bend)

            for n in range(7):
                t = n / 7
                t1 = (n + 1) / 7
                w = 0.32 + 2.05 * sin(t * pi)
                w1 = 0.13 + 2.05 * sin(t1 * pi)
                s.poly([end(t, -w), end(t, w), end(t1, w1 * 0.52), end(t1, -w1 * 0.49)][::side], dark)
        for n in range(9):

            def trunk(j, d, lean=lean):
                return leaf(lean * j + d * (0.67 + 0.042 * j), j * 1.52)

            s.poly([trunk(n, -1), trunk(n, 1), trunk(n + 1, 1), trunk(n + 1, -1)][::-side], dark)
    s.flush("Teal palm silhouettes")
    # Read from across the road, as seen in the helicopter view.
    for i in range(1402, 1454):
        r.graphics.quad(
            [
                point(i, 0.72, 1, 0.036),
                point(i + 1, 0.72, 1, 0.036),
                point(i + 1, 0.33, 1, 0.036),
                point(i, 0.33, 1, 0.036),
            ],
            "circuit",
            (i - 1402) / 52,
            (i - 1401) / 52,
        )


def foot(v, p, depth=0.13):
    q = p.copy()
    q.z = v.floor(p) - depth
    return q


def parasol(v, p, u, color):
    a = p + Z * 2.49
    s.rod(p, a, 0.043, s.white, 6)
    s.rod(a - Z * 0.74, a, 0.069, s.steel, 6)
    for j in range(10):
        x, y = (a + s.az(i * pi / 5) * 1.65 - Z * 0.36 for i in (j, j + 1))
        s.poly([a, x, y], color if j % 2 else s.white)
        s.panel(x - Z * 0.14, y - Z * 0.14, 0.14, color if j % 2 else s.white)
    s.rod(p, p + Z * 0.87, 0.089, s.steel)
    s.rod(p + Z * 0.83, p + Z * 0.91, 0.75, s.white, 14)
    for h in range(4):
        x = s.az(pi * h / 2)
        s.box(p + x * 0.93 + Z * 0.27, 0.46, 0.44, 0.54, s.plaster, x)
        s.box(p + x * 1.12 + Z * 0.67, 0.083, 0.46, 0.44, color, x)


def marina(v):
    s.group("05   /   MIA Marina and Yacht Club")
    r = v.road
    # The apparent water is a temporary blue installation on dry land.
    teal = s.mat("Vinyl water", "20d6c8", 0.38, 0.09, grain=2.8)
    planks = s.mat("Planks", "b28e76", grain=4)
    clear = s.mat("Plexiglass", "72afbd", 0.22, 0.34)
    pavers = s.mat("Plaza", "c4aa93", grain=3)

    def at(i, x, h):
        p = r.at(i, -x)
        p.z = h
        return p

    v.exclude(s.pt(-647, 265), s.X, 158, 119)
    feet = []
    for i in range(1361, 1590):
        for a, b, h, col in [(11.91, 23.95, 1.71, planks), (23.94, 56.72, 1.28, teal), (56.7, 66, 1.39, pavers)]:
            if a > 56 and i > 1512:
                continue
            lo = [at(i, a, h), at(i + 1, a, h), at(i + 1, b, h), at(i, b, h)]
            s.poly(lo, col)
            if a < 12 or a > 56:
                for j in [0, 2]:
                    ends = [lo[j], lo[j + 1]]
                    bases = [foot(v, p) for p in ends]
                    feet.extend(bases)
                    s.poly(ends + bases[::-1], s.cedar)
            if i in (1361, 1589):
                end = i + int(i == 1589)
                s.panel(at(end, a, -0.38), at(end, b, -0.38), h + 0.38, planks)
        for x in [12.08, 23.74]:
            a, b = at(i, x, 1.71), at(i + 1, x, 1.71)
            s.panel(a, b, 0.8, clear)
            s.rod(a + Z * 0.85, b + Z * 0.85, 0.044, s.chrome, 4)
            if i % 3 == 0:
                s.rod(a, a + Z * 0.86, 0.051, s.white, 5)
    obj = footing(s.flush("Marina · floating dock and pool"), "marina deck", feet)
    obj["support_layer"] = "seats"
    for i in range(1365, 1586, 6):
        u = s.heading(i, 6)
        for x in [13.1, 20.88, 22.9]:
            v.crowd.row(at(i, x, 1.71), u, 3.03, 0.83, True)
    # Stern-to moorings, with room for the bows at the tight end.
    for j, (i, length) in enumerate(
        [
            (1377, 24),
            (1393, 22),
            (1410, 25),
            (1428, 26),
            (1446, 21),
            (1464, 24),
            (1484, 23),
            (1506, 21),
            (1528, 22),
            (1553, 19),
            (1576, 17),
        ]
    ):
        p = at(i, 25.5, 1.26)
        u = -r.right[i]
        s.yacht(p.x, -p.y, u, length, waterline=p.z)
        s.box(p - u * 1.07 + Z * 0.51, 3.64, 1.13, 0.19, s.white, u)
        for d in (-1, 1):
            a = p + s.left(u) * (1.52 * d) + u * 1.4 + Z * 1.72
            s.rod(a, at(i + d * 4, 23.6, 2.59), 0.026, s.white, 4)
        s.flush(f"Berth {j + 1:02} · flybridge")
    for i in [1371, 1398, 1426, 1453, 1483, 1512, 1538, 1563, 1583]:
        parasol(v, at(i, 17.54, 1.71), s.heading(i), s.azure)
    s.flush("Marina bar · parasols")


def interchange(v):
    """Three different ramp decks cross the survey. The fourth is at grade."""
    s.group("06   /   Turnpike interchange")
    routes = dict(s.data["spans"])
    tarmac = s.mat("Turnpike asphalt", "605f60")
    beam = s.mat("Concrete girder", "b5b2a7")
    flange = s.mat("Turnpike sill", "d8d6ce")
    plate = s.mat("Girder web", "456c66")
    feet = []

    def viaduct(ids, lanes, peak, approach, departure, spacing=32):
        points = []
        for key in ids:
            segment = [s.pt(*a) for a in routes[key]]
            if points and (points[-1] - segment[0]).length > 0.5:
                raise ValueError(f"Recheck the Miami interchange near way {key}")
            points.extend(segment[1:] if points else segment)
        length = sum((a - b).length for a, b in pairwise(points))
        samples = [(0, points[0])]
        for a, b in pairwise(points):
            d = (a - b).length
            n = max(1, round(d / 4.4))
            start = samples[-1][0]
            samples.extend((start + d * j / n, a.lerp(b, j / n)) for j in range(1, n + 1))
        width = lanes * 3.65 + 3.8
        locs = []

        def point(i, d=0, h=0):
            p, x = locs[i]
            return p + x * d + Z * h

        for i, (along, p) in enumerate(samples):
            x = s.unit(samples[min(i + 1, len(samples) - 1)][1] - samples[max(0, i - 1)][1]).cross(Z)
            grade = min(1, along / approach, (length - along) / departure)
            h = 0.78 + (peak - 0.78) * grade
            locs.append((p + Z * h, x))
        for i in range(len(locs) - 1):

            def ribbon(x, y, z, w, m, i=i):
                s.poly([point(i, x, z), point(i, y, w), point(i + 1, y, w), point(i + 1, x, z)], m)

            k = width * 0.5
            ribbon(-k, k, 0, 0, tarmac)
            ribbon(k, -k, -0.34, -0.34, s.concrete)
            for d in [-1, 1]:
                ribbon(d * k, d * k, -0.34, 0.87, flange)
                ribbon(d * k, d * (k - 0.34), 0.87, 0.87, flange)
                ribbon(d * (k - 0.34), d * (k - 0.54), 0.87, 0, beam)
                ribbon(d * (k - 1.55), d * (k - 1.68), 0.014, 0.014, s.yellow if d < 0 else s.white)
            if i % 3 == 0:
                for j in range(1, lanes):
                    x = (j - lanes * 0.5) * 3.65
                    ribbon(x - 0.073, x + 0.073, 0.014, 0.014, s.white)
            for j in range(lanes + 2):
                d = (j / (lanes + 1) - 0.5) * (width - 2.2)
                for offset, h, w, m in [(-0.89, 1.17, 0.28, plate), (-1.44, 0.15, 0.93, beam)]:
                    a, b = point(i, d, offset), point(i + 1, d, offset)
                    s.span(a, b, w, h, m)
        last = 0
        for i, (along, _) in enumerate(samples[1:-1], 1):
            center, x = locs[i]
            v.exclude(center, x, width + 1.2, 6.8)
            if along - last < spacing or center.z < 3.08:
                continue
            if s.nearest(center)[1] < v.road.barrier(s.nearest(center)[0], 1) + 3.8:
                continue
            # Keep hammerheads outside the parallel roadway below.
            if 786 < center.x < 837 and peak > 10 or 586 < center.x < 708 and -center.y < -93 and peak > 10:
                continue
            last = along
            a = foot(v, center)
            feet.append(a)
            s.box(center - Z * 1.89, width - 0.85, 2.25, 0.82, beam, x)
            s.rod(a, center - Z * 2.11, 1.07, beam, 12, 1.19)
            for d in [-1, 1]:
                s.rod(center - Z * 3.75, center + x * d * (width * 0.37) - Z * 1.81, 0.62, beam, 6, 0.55)
            p = center + x * (width * 0.5 - 0.43)
            s.rod(p, p + Z * 9.7, 0.111, s.steel, 6, 0.075)
            s.rod(p + Z * 9.62, p + Z * 10.25 - x * 2.04, 0.071, s.steel, 6)
            s.box(p + Z * 10.2 - x * 2.28, 0.88, 0.39, 0.14, s.slate, x)

    viaduct([39361815, 619748403, 39361816, 1036406104, 519118997], 3, 6.15, 85, 86, 38)
    viaduct([39360822, 39361802], 3, 6.15, 86, 85, 38)
    viaduct([11105586, 39361892, 39361893, 39362012, 619748382], 2, 8.79, 188, 160)
    viaduct([1233167504, 619748375, 39361952, 39361954], 1, 13.76, 236, 242)
    viaduct([39374256, 39361975, 1309852911], 2, 20.64, 315, 267)
    footing(s.flush("Turnpike · express lanes and curved ramps"), "freeway piers", feet)


def beach(v):
    """The open double deck inside T11, with pools and a concert stage."""
    s.group("07   /   Hard Rock Beach Club")
    white = s.mat("Club · lilac white", "f8ecff")
    indigo = s.mat("Club · teal", "008c9b")
    pink = s.mat("Club · pink", "df2e6a")
    edge = [
        s.pt(x, y, 1.37)
        for x, y in [
            (537, 276),
            (575, 257),
            (605, 242),
            (630, 226),
            (648, 209),
            (649, 193),
            (628, 174),
            (604, 156),
            (587, 127),
            (589, 97),
        ]
    ]

    def inset(i, d):
        return edge[i] + s.left(s.unit(edge[min(i + 1, len(edge) - 1)] - edge[max(0, i - 1)])) * d

    v.exclude(s.pt(579, 185), s.X, 146, 187)
    feet = []
    for j, (a, b) in enumerate(pairwise(edge)):
        u = s.unit(b - a)
        w = s.left(u)
        bays = round((b - a).length / 5.2)
        for z in [0, 3.78]:
            top = [q + Z * z for q in [a, b, inset(j + 1, 10), inset(j, 10)]]
            s.solid([p - Z * 0.27 for p in top], top, white)
            for k in range(bays):
                lip = a.lerp(b, (k + 0.5) / bays) + Z * z
                inner = inset(j, 9.84).lerp(inset(j + 1, 9.84), (k + 0.5) / bays) + Z * z
                for p in (lip, inner):
                    column = p - 2.09 * u
                    if z == 0:
                        feet.append(foot(v, column))
                        s.rod(feet[-1], column, 0.17, s.steel, 5)
                    s.box(column + Z * 1.85, 0.28, 0.26, 3.78, white, u)
                s.span(lip + Z * 3.62, inner + Z * 3.62, 0.18, 0.32, white)
                s.box(lip + Z * 0.45, (b - a).length / bays + 0.03, 0.094, 0.93, white, u)
                for side in [-1, 1]:
                    p = lip + u * side * (b - a).length / bays * 0.25
                    q = p - w * 0.065 + Z * 0.46
                    s.poly([q - u * 0.85, q - Z * 0.42, q + u * 0.85, q + Z * 0.42], indigo)
                    s.poly(
                        [
                            q - w * 0.021 - u * 0.45,
                            q - w * 0.021 - Z * 0.32,
                            q - w * 0.021 + u * 0.45,
                            q - w * 0.021 + Z * 0.32,
                        ],
                        pink,
                    )
                if k % 3 == 1:
                    s.box(inner - w * 3.5 + Z * 3.41, 3.92, 5.7, 0.14, pink if j % 2 else white, u)
                if j % 2 == 0:
                    s.box(inner - Z * 0.01 + Z * 0.41, 2.34, 1, 0.81, s.slate, u)
                v.crowd.row(lip + w * 0.79, u, 3.42, 0.79, True)
            s.rod(a + Z * 1.08, b + Z * 1.08, 0.065, s.chrome)
            s.rod(a + Z * 3.71, b + Z * 3.71, 0.14, white)
    footing(s.flush("Beach Club · two terraces"), "club piers", feet)["support_layer"] = "seats"
    v.graphics.panel(s.pt(653, 202, 5.67), s.Y, 10, 5.61, "video")
    s.box(s.pt(652.35, 202, 5.67), 1.22, 10.24, 5.88, indigo)
    s.box(s.pt(651.33, 202, 2.07), 2.27, 6.64, 4.51, indigo)
    # Keep the stage apron continuous between the pools and the
    # curve of the VIP terrace.
    s.solid([a - Z * 1.76 for a in edge], [a - Z * 0.29 for a in edge], s.sand)
    center = s.pt(553, 185, 1.19)
    s.box(center + Z * 0.29, 41, 104, 1.77, s.sand)
    for x, y, d in [(587, 199, 52), (565, 146, 33)]:
        p = s.pt(x, y, 1.44)
        s.box(p, 47, d, 1.85, white)
        s.box(p + Z * 0.945, 36, d - 6, 0.22, indigo)
        s.box(p + Z * 1.08, 35.15, d - 6.88, 0.12, s.aqua)
        for k in range(2, d - 2, 4):
            for sign in (-1, 1):
                q = p + Z * 1.13 + s.pt(20 * sign, k - d / 2)
                s.box(q, 2.21, 0.77, 0.33, white)
                s.box(q + s.X * 0.72 * sign + Z * 0.26, 0.57, 0.75, 0.29, s.mint)
                if k % 8 == 2:
                    parasol(v, q + s.pt(1 * sign, 1.5, -0.21), s.X, s.coral)
    # Main double-sided video wall and sound towers.
    p = s.pt(530, 189, 2.4)
    s.box(p - Z * 1.2, 18, 47, 3.12, s.iron)
    s.box(p + Z * 8.7, 2.78, 27.5, 16.8, indigo)
    for d in [-1, 1]:
        v.graphics.panel(p + s.X * 1.43 * d + Z * 8.7, -s.Y * d, 25.5, 14.31, "video")
        for y in [-16.5, 16.5]:
            q = p + s.Y * y
            s.box(q + Z * 8.7, 4, 5.98, 17.77, indigo)
            s.box(q + s.X * d * 2.63 + Z * 8.71, 1.36, 3.97, 15.92, s.black)
        s.box(p + Z * 17.64, 7.34, 42, 0.78, indigo)
    v.graphics.panel(p + s.X * 3.72 + Z * 17.64, -s.Y, 18, 0.75, "rock")
    s.flush("Beach Club · stage and pools")


def clubs(v):
    s.group("08   /   Temporary stands and fan terraces")
    # Each bank follows a short chord. Leave a clear space between
    # neighbours for the television platforms and access stairs.
    for name, i, d, x, w, rows, tile in [
        ("Turn 1 north", 300, -1, 39, 81, 27, "exchange"),
        ("Turn 1 east", 359, -1, 45, 76, 28, "event"),
        ("Fountain", 420, -1, 27, 54, 19, "time"),
        ("Marina north", 1430, 1, 52, 55, 21, "tyre"),
        ("Marina west", 1480, 1, 55, 56, 21, "tyre"),
        ("Marina south", 1526, 1, 57, 54, 21, "tyre"),
        ("Family", 1970, 1, 19.5, 111, 22, "sea"),
        ("South Beach A", 2932, 1, 19.2, 104, 27, "zero"),
        ("South Beach B", 3026, 1, 41.5, 68, 28, "zero"),
        ("North Beach A", 3095, 1, 40.4, 39, 24, "rock"),
        ("North Beach B", 3168, 1, 26, 23, 18, "rock"),
        ("Turn 18 A", 4911, 1, 36, 68, 25, "auto"),
        ("Turn 18 B", 4984, 1, 35, 85, 25, "auto"),
        ("Turn 18 C", 5055, 1, 26.4, 39, 17, "event"),
    ]:
        v.stand(name, i, d, x, w, rows, "partial", banner=tile)
    c, u, w = v.hospitality("Paramount suites", 277, 1, 42, 61, depth=13, levels=3, roof=False, sign="summit")
    v.graphics.panel(c + Z * 10.34 - w * 0.13, u, 61, 3.24, "summit", 5)
    for name, i, d, x, width, levels, tile in [
        ("Paddock East", 209, 1, 29, 54, 2, "exchange"),
        ("East Campus", 494, -1, 28, 34, 2, "time"),
        ("Casa", 564, -1, 33, 70, 2, "time"),
        ("Grand promenade", 918, 1, 24, 105, 2, "energy"),
        ("Marina lounge", 1095, 1, 38, 78, 2, "energy"),
        ("Boathouse", 1228, 1, 28, 47, 2, "tyre"),
        ("Champions Club", 1746, -1, 23, 87, 2, "sea"),
        ("South Campus", 2130, 1, 25, 82, 2, "event"),
        ("The Vista", 2671, 1, 25, 100, 2, "zero"),
        ("Cabana", 2787, -1, 22, 99, 2, "zero"),
        ("Speed suites", 3862, -1, 23, 148, 2, "air"),
        ("West suites", 4043, -1, 24, 136, 2, "depot"),
        ("Turn 17", 4780, 1, 43, 80, 2, "depot"),
        ("West Campus", 4854, 1, 40, 36, 2, "event"),
        ("Pit entry", 5146, 1, 45, 66, 2, "auto"),
    ]:
        v.hospitality(name, i, d, x, width, levels=levels, depth=11, sign=tile)

    # The black canopies at the berths pitch down to a timber terrace,
    # leaving the moored boats visible through the front.
    u = s.unit(s.pt(-0.68, -0.73))
    w = s.left(u)
    c = s.pt(-585, 268, 1.45)
    for i in range(8):
        a = c + (i - 3.5) * 6.45 * u
        s.box(a - Z * 0.89, 6.45, 15.7, 1.78, s.cedar, u)
        for d in [-1, 1]:
            p = a + u * d * 3.18
            for k in [-7.52, 7.52]:
                s.rod(p + w * k, p + w * k + Z * (5.89 + 0.13 * k), 0.088, s.white, 5)
        p = a - w * 7.53 + Z * 4.95
        q = a + w * 7.53 + Z * 6.9
        for j in [-1, 1]:
            s.poly([p + j * u * 3.22, q + j * u * 3.22, q + Z * 0.7, p + Z * 0.7], s.blue)
        s.panel(p - u * 3.22 - Z * 0.62, p + u * 3.22 - Z * 0.62, 0.62, s.navy)
        for j in [-5, 0, 4]:
            v.crowd.row(a + w * j, u, 4.72, 0.88, True)
    s.flush("Yacht Club · navy canopies")["support_layer"] = "seats"
    inner = [at for at in (v.road.at(i, -42) for i in range(1361, 1588, 5))]
    inner.extend([s.pt(-686, 303), s.pt(-611, 309), s.pt(-577, 268)])
    bottom = [s.pt(a.x, -a.y, -0.52) for a in inner]
    s.solid(bottom, [q + Z * 1.38 for q in bottom], s.sand)
    s.box(s.pt(-645, 283, 0.13), 91, 61, 1.55, s.sand)
    s.box(s.pt(-598, 268, 0.19), 63, 72, 1.55, s.sand)
    for j in range(5):
        for k in range(7):
            p = s.pt(-671 + j * 12, 266 + k * 7, 0.905)
            if s.nearest(p)[1] > 26 and not (j < 2 and k < 3):
                parasol(v, p, s.X, s.azure)
    s.flush("Yacht Club · plaza")


def production(v, staff):
    from native import pennants

    s.group("09   /   Marshal stations and race infrastructure")
    for i, tile in [
        (220, "exchange"),
        (669, "time"),
        (1024, "energy"),
        (1308, "tyre"),
        (1664, "sea"),
        (2225, "event"),
        (2516, "zero"),
        (2862, "zero"),
        (3247, "rock"),
        (3795, "air"),
        (4230, "air"),
        (4695, "depot"),
        (5017, "depot"),
        (5266, "exchange"),
    ]:
        if i in [669, 1308, 1664, 2516, 2862, 4230, 4695]:
            v.bridge(i, tile, 4.4, 6.29)
        else:
            track.gantry(v, i, tile, side=-1, tip=8.34)
    for i, d, dist, width, yaw in [
        (248, -1, 20, 16, 0.4),
        (386, 1, 43, 14, 1),
        (571, 1, 23, 14, 0.63),
        (975, -1, 19, 12, 0.7),
        (1160, -1, 26, 10, 1),
        (1343, 1, 46, 14, 1),
        (1578, 1, 53, 15, 0.63),
        (1841, -1, 19, 14, 1.1),
        (2210, 1, 33, 10, 0.85),
        (2706, -1, 15.7, 13, 0.57),
        (2995, 1, 27, 12, 0.83),
        (3280, -1, 18, 13, 0.66),
        (3751, 1, 21, 16, 0.81),
        (4158, 1, 24, 12, 0.7),
        (4671, -1, 16, 14, 1.12),
        (4825, 1, 55, 17, 0.56),
        (4954, -1, 31, 16, 0.54),
        (5103, -1, 17, 12, 0.55),
    ]:
        v.screen(i, d, dist, width, yaw)
    track.equipment(
        v,
        staff.staff,
        [
            (288, -1),
            (350, -1),
            (453, -1),
            (573, 1),
            (823, 1),
            (1102, -1),
            (1262, 1),
            (1345, 1),
            (1442, 1),
            (1582, 1),
            (1650, 1),
            (2015, -1),
            (2160, 1),
            (2485, -1),
            (3051, 1),
            (3120, 1),
            (3267, 1),
            (3337, 1),
            (3374, -1),
            (3423, 1),
            (3516, -1),
            (3931, 1),
            (4204, 1),
            (4570, 1),
            (4771, 1),
            (4825, 1),
            (4948, 1),
            (5155, -1),
        ],
        [
            (331, -1),
            (543, -1),
            (707, 1),
            (1156, 1),
            (1388, 1),
            (1502, 1),
            (1610, 1),
            (1958, -1),
            (2368, 1),
            (3005, 1),
            (3090, 1),
            (3294, -1),
            (3492, 1),
            (3818, 1),
            (4745, 1),
            (4878, 1),
            (5182, -1),
        ],
        [
            (473, -1, 24),
            (754, 1, 24),
            (1151, 1, 35),
            (1728, 1, 19),
            (1966, -1, 31),
            (2573, 1, 17),
            (2835, -1, 21),
            (3108, 1, 39),
            (3718, 1, 12),
            (4067, 1, 23),
            (4638, 1, 14),
            (4913, 1, 47),
        ],
    )
    track.street_lamps(
        v,
        [
            (535, 1030, 1, 57),
            (1076, 1590, 1, 93),
            (1710, 2573, 1, 82),
            (2580, 3110, 1, 64),
            (3601, 4731, 1, 58),
            (4805, 5020, 1, 69),
        ],
        height=16.4,
        twins=True,
    )
    poles = []
    for a, b, d in [(265, 340, -1), (1315, 1630, 1), (2880, 2969, 1), (3886, 4146, -1), (4842, 5003, 1)]:
        for j in range(a, b, 15):
            p = foot(v, v.road.roadside(j, d, 2.66))
            if v.occupied(p, 0.63):
                continue
            s.rod(p, p + Z * 9.7, 0.095, s.steel, 6, 0.065)
            poles.append(p + Z * 9.78)
    s.flush("Concourse flagpoles")
    pennants(s, poles, [s.mint, s.coral, s.navy, s.white])


def sports(v):
    """Courts of the Miami Open south of the stadium and training fields west."""
    s.group("10   /   Miami Gardens")
    blue = s.mat("Hard court", "2d6589")
    turf = s.mat("Sports field", "30763c")
    stripes = s.mat("Sports stripe", "3d8647")
    for kind, ring in s.data["fields"]:
        points = [s.pt(*q) for q in ring]
        p = sum(points, s.V()) / len(points)
        _, d = s.nearest(p)
        if d < 40 or v.occupied(p, 10):
            continue
        u = max([b - a for a, b in s.ring(points)], key=lambda x: x.length)
        u = s.unit(u)
        w = s.left(u)
        p.z = v.floor(p)
        if kind == "american_football":
            p.z = 1.11
            u = s.unit(s.pt(1, 0.009))
            w = s.left(u)
            v.exclude(p, u, 117, 55)
            s.box(p - Z * 0.83, 116, 54, 1.66, turf, u)
            for j in range(-10, 11):
                x = p + u * j * 4.57
                s.box(x + Z * 0.042, 0.098, 48.8, 0.036, s.white, u)
                if j % 2:
                    s.box(x + u * 2.28 + Z * 0.014, 4.48, 48.7, 0.028, stripes, u)
                if j == 10:
                    continue
                for k in range(1, 5):
                    for sign in [-1, 1]:
                        s.box(x + u * k * 0.914 + w * sign * 2.81 + Z * 0.042, 0.106, 0.51, 0.036, s.white, u)
            for sign in [-1, 1]:
                s.box(p + w * (24.4 * sign) + Z * 0.049, 109.8, 0.48, 0.042, s.white, u)
                end = p + u * sign * 54.93
                cross = end + Z * 3.1
                s.rod(end, cross, 0.112, s.yellow)
                s.rod(cross - 2.82 * w, cross + 2.82 * w, 0.097, s.yellow)
                for a in [-1, 1]:
                    s.rod(cross + a * w * 2.82, cross + a * w * 2.82 + Z * 7.3, 0.081, s.yellow)
        elif kind == "tennis":
            v.exclude(p, u, 35, 16.2)
            p.z = max(v.floor(p + u * i + w * j) for i in [-16, 0, 16] for j in [-7, 0, 7]) + 0.13
            s.box(p - Z * 0.68, 34.5, 16.1, 1.36, s.teal, u)
            s.box(p + Z * 0.022, 25.2, 11.63, 0.039, blue, u)
            for sign in [-1, 1]:
                for x in (4.12, 5.48):
                    s.box(p + w * sign * x + Z * 0.058, 23.78, 0.081, 0.042, s.white, u)
                for x, length in [(6.4, 8.23), (11.89, 10.97)]:
                    s.box(p + u * sign * x + Z * 0.058, 0.087, length, 0.036, s.white, u)
                s.box(p + w * sign * 7.8 + Z * 1.65, 34.39, 0.13, 3.3, s.leaf[0], u)
            s.box(p + Z * 0.074, 12.8, 0.084, 0.042, s.white, u)
            s.box(p + Z * 0.56, 0.065, 12, 1.04, s.slate, u)
            s.box(p + Z * 1.1, 0.077, 12, 0.085, s.white, u)
    s.flush("Open courts and football practice fields")
    # Short bleachers on either side of the main tennis court.
    for d in (-1, 1):
        v.stand(
            "Grandstand Stadium",
            0,
            d,
            0,
            57,
            18,
            "partial",
            deck=1.61,
            occupancy=0.34,
            footprint=(s.pt(-303 + d * 17, 422, 1.1), -s.Y * d),
        )
    # Tall sports lighting with paired lamp racks.
    feet = []
    for x, y in [
        (-749, -33),
        (-624, -35),
        (-750, 67),
        (-617, 68),
        (-749, 16),
        (-621, 14),
        (-332, 383),
        (-274, 383),
        (-333, 459),
        (-275, 459),
        (-491, 420),
        (-406, 419),
    ]:
        a = foot(v, s.pt(x, y))
        feet.append(a)
        b = a + Z * 32
        s.rod(a, b, 0.32, s.steel, 8, 0.17)
        for j in [-1, 1]:
            s.box(b + Z * j * 0.58, 6.33, 0.25, 0.9, s.slate)
            for k in range(7):
                s.box(b + Z * j * 0.58 + s.X * (k - 3) * 0.89, 0.78, 0.34, 0.65, s.white)
    footing(s.flush("Practice field lighting"), "field lights", feet)


def parking(v):
    from trackside import instance

    cars = []
    for i, m in enumerate([s.white, s.iron, s.chrome, s.slate, s.red, s.azure]):

        def vehicle(m=m):
            s.box(Z * 0.57, 1.91, 4.75, 0.81, m)
            s.box(Z * 1.23, 1.72, 2.79, 0.63, s.glass)
            s.box(Z * 1.56, 1.69, 2.41, 0.094, m)
            for d in (-1, 1):
                s.box(Z * 0.65 + s.Y * 2.38 * d, 1.82, 0.064, 0.19, s.red if d < 0 else s.white)
                for y in [-1.54, 1.54]:
                    a = s.X * (d * 0.78) + s.Y * y + Z * 0.34
                    s.rod(a, a + s.X * d * 0.21, 0.36, s.black, 7)

        mesh = s.prototype(vehicle)
        mesh.name = f"Static_visitor_car_{i}"
        cars.append(mesh)
    street = s.mat("Car park", "68696b")
    for x, y, count, rows, angle in [
        (-193, -258, 54, 2, 0.04),
        (80, -280, 53, 3, 0.04),
        (324, -249, 55, 3, 0.04),
        (548, -245, 41, 3, 0.04),
        (-444, -256, 42, 2, 0.05),
        (-478, 56, 31, 4, 0.03),
        (-350, 85, 19, 4, 0.03),
        (-760, 558, 19, 4, 0.05),
        (374, 166, 34, 5, 0.12),
        (468, 99, 15, 4, 0.04),
        (177, -30, 37, 2, 0.06),
        (570, 484, 30, 5, 0.34),
        (343, 537, 43, 4, 0.12),
        (105, 584, 37, 4, 0.03),
        (723, 36, 9, 3, 0.25),
    ]:
        p = s.pt(x, y)
        u = s.az(angle)
        w = s.left(u)
        for j in range(rows):
            for k in range(count):
                q = p + u * ((k - count * 0.5) * 3.19) + w * ((j - rows * 0.5) * 17.5)
                if s.nearest(q)[1] < 43 or v.occupied(q, 10) or v.floor(q) < 0.04:
                    continue
                q.z = v.floor(q) + 0.11
                s.box(q - Z * 0.28, 3.2, 17.51, 0.56, street, u)
                for sign in [-1, 1]:
                    a = q + w * 5.8 * sign
                    s.box(a + u * 1.52 + Z * 0.016, 0.085, 5.17, 0.027, s.white, u)
                    if s.rng.random() < 0.22:
                        continue
                    car = instance(s.choice(cars), a - Z * 0.014, u * sign)
                    footing(car, "parking spaces", [s.V()], layer="parking")
    s.flush("Park and ride")["support_layer"] = "parking"


def grounds(v):
    from architecture import city

    sports(v)
    parking(v)
    # Outside the constructed campus, leave the real residential blocks,
    # lakes, training complex and nearby neighbourhoods on their footprints.
    city(v, omit=[1017340353], replacements=[(s.pt(-147, 131), 146)])
    track.forests(
        v,
        [
            (521, 811, 1, 7, 7, 13.6),
            (554, 847, -1, 5.3, 8, 14),
            (780, 1100, -1, 11, 7, 13),
            (887, 1022, 1, 5.65, 7, 12.1),
            (1036, 1132, -1, 7, 7, 12),
            (1205, 1358, 1, 9, 7, 14.1),
            (1388, 1609, 1, 29, 8, 10.7),
            (1664, 2097, -1, 5.2, 7, 12.81),
            (1654, 1956, 1, 11, 8, 12),
            (2085, 2398, -1, 6.2, 7, 11.4),
            (2253, 2780, 1, 10.17, 8, 12.4),
            (2368, 2756, -1, 9, 7, 14),
            (2752, 2891, 1, 6.9, 8, 10.83),
            (3160, 3349, -1, 9, 7, 10),
            (3212, 3334, 1, 6.4, 7, 12),
            (3606, 3817, -1, 7, 8, 12.96),
            (3598, 4788, 1, 5.8, 7, 13),
            (4127, 4358, -1, 9.2, 7, 12),
            (4417, 4665, -1, 5.8, 9, 10.8),
            (4635, 4838, 1, 24, 7, 12),
            (4792, 5053, 1, 38, 7, 11.5),
            (4995, 5300, -1, 9, 8, 9.5),
        ],
        palms=[
            (233, 555, -1, 7, 15, 14),
            (453, 677, 1, 4, 13, 11.4),
            (768, 1082, 1, 7, 12, 13.8),
            (1071, 1310, -1, 5.62, 13, 12.4),
            (1326, 1621, 1, 4.22, 18, 11.5),
            (1668, 2000, 1, 4.92, 13, 13.7),
            (2098, 2953, 1, 4.72, 12, 14.5),
            (2392, 2975, -1, 6.45, 13, 14.7),
            (3061, 3276, 1, 13, 14, 12.6),
            (3366, 3496, -1, 4.74, 9, 11),
            (3616, 4263, -1, 6.22, 14, 15.6),
            (4648, 4858, -1, 5.82, 12, 15.7),
            (4850, 5009, -1, 9.7, 12, 13.4),
            (5033, 5121, 1, 26, 14, 12.5),
        ],
        patches=[
            (-112, 524, 371, 64, 127),
            (372, 167, 148, 122, 66),
            (-461, 26, 113, 131, 76),
            (-324, -292, 438, 72, 212),
            (212, -311, 331, 80, 155),
            (-762, 196, 120, 141, 74),
            (90, 318, 48, 79, 44),
            (810, 117, 67, 219, 71),
            (344, 547, 160, 76, 87),
            (239, 189, 64, 91, 55),
            (-470, 481, 171, 64, 79),
        ],
        low=6,
        high=14.2,
    )
