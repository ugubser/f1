"""La Monumental and its surrounding construction sites, as seen on race weekend."""

from math import ceil, cos, pi, sin

import studio as s
from trackside import footing, attribute
from events import palette

Z = s.Z
blue, gold, red, white, zinc, ash = palette("Valdebebas", "202642 fbc92a e53149 dedcd1 b8bdc2 5a5754")
stone = s.mat("La Monumental · base", "756865", grain=3)
shades = [s.mat("Glazing · Club", c, 0.17, 0.47) for c in ("364557", "253247", "34495e", "435166")]


def standard(root, u, k):
    """A narrow fabric sail with a contrasting lightning stripe and a curved head."""
    s.rod(root - Z * 0.68, root + Z * 6.85, 0.045, s.steel, 6)
    color = (red, blue, red, gold, blue, gold)[k % 6]
    base = root + Z * 2.27
    samples = []

    def point(x, y):
        a, b = x / 5, y / 15
        return (
            base
            + u * (a * (1.38 - 0.14 * b) * (0.26 + 0.74 * min(1, (1 - b) * 7) ** 0.47))
            + Z * (b * 4.76 - 0.45 * a * b * b)
            + s.left(u) * (0.17 * a * sin(6.4 * a + 3 * b))
        )

    with s.local_mesh():
        for i in range(5):
            for j in range(15):
                corners = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                stripe = j in (i + 4, i + 5) and i != 3
                s.poly([point(x, y) for x, y in corners], s.white if stripe else color)
                samples.extend((x / 5, y / 15) for x, y in corners)
        attribute(s.flush("Banderolas"), samples, "Flags")


def sector(
    v,
    a,
    b,
    side,
    rows,
    seq,
    *,
    distance=6.5,
    sign="sea",
    flags=False,
    roof="open",
    lift=1.92,
):
    """Calculate front and rear widths separately on the two sides of the banking.

    The shorter edge limits the rectangular stand. An inner stand sized
    from the barrier alone would intersect both neighbours at the rear.
    """
    r = v.road
    k = (a + b) // 2
    width = rows * 0.84
    front = r.roadside(k, side, distance)
    u = -side * s.heading(k, min(13, (b - a) // 2))
    rear = s.left(u)
    span = [
        abs((r.roadside(b, side, t) - r.roadside(a, side, t)).dot(u)) for t in (distance, distance + width)
    ]
    length = min(span) - 2.77
    if length < 10:
        raise ValueError(f"Section too narrow near station {k}")
    min_r = max((r.roadside(i, side) - front).dot(rear) for i in range(a, b + 1))
    front += rear * max(0, min_r + 2.97)
    # Row elevations use measured, banked wall heights and the actual
    # excavation on both sides. Keep the service lane in front of row 1.
    rise = 0.438 if flags else 0.412
    z = max(
        [
            *(r.roadside(i, side).z + lift for i in (a, k, b)),
            *(
                v.floor(front + u * x + rear * d) + 0.92 - d * rise / 0.84
                for x in (-length * 0.5, 0, length * 0.5)
                for d in (0, width * 0.5, width)
            ),
        ]
    )
    front.z = z - lift
    v.stand(
        f"La Monumental · {seq:02d}",
        k,
        side,
        0,
        length,
        rows,
        roof,
        rise=rise,
        deck=lift,
        occupancy=0.955 if flags else 0.89,
        footprint=(front, u),
        banner=sign,
    )
    crest = front + rear * (width - 0.22) + Z * (lift + rows * rise - 0.16)
    for h in (0, 0.4, 0.86, 1.27):
        s.box(crest + Z * h, length, 0.076, 0.067, s.steel, u)
    for j in range(ceil(length / 2) + 1):
        p = crest + u * (length * (j / ceil(length / 2) - 0.5))
        s.rod(p - Z * 0.6, p + Z * 1.33, 0.054, s.steel, 5)
    if flags:
        for j in range(round(length / 5.4)):
            point = crest + u * (length * ((j + 0.5) / round(length / 5.4) - 0.5))
            standard(point, s.unit(s.X * 0.49 - s.Y * 0.78), j + seq)
    else:
        s.box(crest - Z * 0.84, length, 0.19, 1.92, blue, u)
    # A numbered panel above each aisle, white-painted side girders,
    # a closed front and a staircase beside each access section.
    for signum in (-1, 1):
        low = front + u * (signum * (length * 0.5 + 0.07)) + Z * (lift - 0.43)
        high = crest + u * (signum * (length * 0.5 + 0.07))
        s.rod(low, high, 0.24, white, 5)
        s.rod(low + Z * 1.45, high + Z * 1.47, 0.044, zinc, 5)
        s.box(high - rear * 0.18 + Z * 0.48, 1.24, 0.18, 0.91, blue, u)
        s.label(f"M{seq}" if seq <= 29 else "·", high - rear * 0.29 + Z * 0.52, u, 0.452)
    s.flush("Grada · banderolas y vomitorios")
    return front, u, rear, length, z


def bowl(v):
    s.group("08   /   La Monumental")
    v.plinth = stone
    # Open outside banks with one covered central box. Shortly after the
    # exit the double row of Santander spectator stands continues downhill.
    for j in range(18):
        k = 2383 + j * 32
        sector(
            v,
            k,
            k + 32,
            -1,
            25 if j != 8 else 21,
            j + 1,
            distance=7.31,
            sign="sea" if j < 12 else "santander",
            flags=j != 8,
            roof="open" if j != 8 else "full",
        )
    for j in range(11):
        k = 2438 + j * 36
        sector(
            v,
            k,
            k + 36,
            1,
            11 if j in (3, 4, 5, 6, 7) else 13,
            19 + j,
            distance=5.15,
            sign="sea" if j < 9 else "santander",
            lift=1.54,
        )
    v.plinth = None
    # The permanent bank has a painted inner gutter and an unpainted
    # maintenance walk behind its catch fence. Scale transverse graphics
    # against the bank rather than stretching one flat decal over it.
    r = v.road
    for k in range(2428, 2811, 7):
        for i in range(7):
            a, b = k + i, k + i + 1

            def p(j, x):
                edge = r.limit(j, 1)
                return r.at(j, edge + (r.barrier(j, 1) - edge) * x, 0.047)

            v.graphics.quad(
                [p(a, 0.94), p(b, 0.94), p(b, 0.23), p(a, 0.23)],
                "sea",
                i / 7,
                (i + 1) / 7,
            )
    for side, extra in [(-1, 5.26), (1, 3.39)]:
        for k in range(2380, 2964, 2):

            def edge(i, off):
                base = r.roadside(i, side)
                return base + side * r.right[i] * off - Z * (0.057 + 0.028 * off)

            a, b = edge(k, 0.14), edge(k + 2, 0.14)
            c, d = edge(k + 2, extra), edge(k, extra)
            s.poly([a, b, c, d], ash)
            s.poly([d, c, c - Z * 3.6, d - Z * 3.6], stone)
            if k % 4 == 0:
                for h in (0.34, 0.81, 1.14):
                    s.rod(d + Z * h, edge(k + 4, extra) + Z * h, 0.044, zinc, 4)
                s.rod(d, d + Z * 1.16, 0.057, s.steel, 5)
    s.flush("Paseo de ronda · graderíos")


def club(v):
    """Round-ended box, two public terraces and a chequered tensile roof."""
    c = s.pt(-565, -1592, 14.13)
    u = s.unit(s.pt(-0.08, -1))
    n = s.left(u)

    def p(a, b, h=0):
        return c + u * a + n * b + Z * h

    def rim(length, radius, height):
        points = []
        for side in (1, -1):
            for j in range(17):
                theta = pi * j / 16 - pi / 2
                points.append(
                    p(
                        side * (length / 2 + radius * cos(theta)),
                        side * radius * sin(theta),
                        height,
                    )
                )
        return points

    def drum(length, radius, base, top, wall, cap):
        s.solid(rim(length, radius, base), rim(length, radius, top), wall, cap)

    v.exclude(c, u, 149, 76)
    drum(76, 34, -12, -0.23, stone, stone)
    drum(76, 34.3, -0.24, 0, ash, white)
    drum(82, 14.91, -0.01, 5.6, shades[1], shades[1])
    drum(82, 16.16, 5.1, 5.63, white, ash)
    drum(82, 13.61, 5.63, 10.48, shades[3], white)
    drum(82, 15.37, 10.22, 10.86, white, ash)
    s.flush("Club · basamento y terrazas")["support_layer"] = "club"
    for h, radius in [(0, 34.31), (5.63, 16.18), (10.86, 15.36)]:
        length = 76 if not h else 82
        for a, b in s.ring(rim(length, radius, h)):
            count = ceil((b - a).length / 2.35)
            for j in range(count):
                post = a.lerp(b, j / count)
                s.rod(post - Z * 0.14, post + Z * 1.17, 0.047, s.steel, 5)
            for dh in (0.47, 0.83, 1.16):
                if not h and (b - a).length > 39:
                    for start, end in ((-38, -32.5), (-27.5, -2.5), (2.5, 27.5), (32.5, 38)):
                        offset = (a + b) * 0.5 + Z * dh
                        s.rod(offset + u * start, offset + u * end, 0.036, zinc, 5)
                else:
                    s.rod(a + Z * dh, b + Z * dh, 0.036, zinc, 5)
        for side in (-1, 1):
            for i in range(-3, 4):
                v.crowd.row(
                    p(10 * i, side * (radius - 0.72), h),
                    u * side,
                    9.48,
                    0.955,
                    True,
                    "club",
                )
    for floor, radius in ((0, 14.98), (5.63, 13.67)):
        panels = rim(82, radius, floor)
        for a, b in s.ring(panels):
            pieces = ceil((b - a).length / 2.98)
            for j in range(pieces):
                start, end = a.lerp(b, j / pieces), a.lerp(b, (j + 1) / pieces)
                s.panel(start, end, 4.76, shades[j % 4])
                s.rod(start, start + Z * 4.98, 0.088, zinc, 5)
                s.rod(start + Z * 2.04, end + Z * 2.04, 0.048, zinc, 4)
        for j in range(-4, 5):
            for side in (-1, 1):
                a = p(j * 10, 16 * side, floor)
                s.rod(a, a + Z * 5.64, 0.18, s.steel, 6)
                s.rod(a + Z * 2.6, a + Z * 5.31 - u * 2.8, 0.103, white, 5)
    for side in (-1, 1):
        for k in range(-4, 5):
            for y in (20, 28):
                q = p(k * 9, side * y)
                s.rod(q, q + Z * 1.14, 0.116, zinc, 6)
                s.rod(q + Z * 1.04, q + Z * 1.18, 1.42, s.white, 9)
                s.rod(q, q + Z * 3.49, 0.055, s.steel, 6)
                s.rod(q + Z * 3.06, q + Z * 3.84, 3.44, s.white, 8, 0.09)
            s.box(p(9 * k, side * 24, 0.39), 3.89, 1.54, 0.8, stone, u)
            s.box(p(9 * k, side * 24, 1.1), 3.83, 1.49, 0.64, s.leaf[k % 4], u)
    s.flush("Club · ventanas y sombrillas")

    # An apron of access steps with hand rails, seating islands and
    # service huts at the foot of the retaining wall.
    for side in (-1, 1):
        for j in range(-3, 4):
            center = p(j * 10, side * 34.18)
            if j in (-3, 0, 3):
                target = center + n * side * 9.4
                bottom = v.floor(target) - 0.08
                drop = center.z - bottom
                count = ceil(max(1.0, drop) / 0.17)
                for i in range(count):
                    at = center + n * side * ((i + 0.5) * 9.4 / count)
                    top = center.z - drop * i / count
                    s.box(at - Z * (center.z - top + 4.03), 4.7, 9.4 / count + 0.017, 8.06, zinc, u)
                for edge in (-2.31, 0, 2.31):
                    a = center + u * edge + Z * 1.03
                    b = target + u * edge + Z * (1.03 - drop)
                    s.rod(a, b, 0.063, s.chrome, 5)
                    for m in range(8):
                        high = a.lerp(b, m / 7)
                        s.rod(high - Z * 1.19, high, 0.055, zinc, 5)
            else:
                for delta in (-3.7, 3.7):
                    q = center + u * delta
                    s.rod(q - Z * 6.47, q, 0.16, zinc, 6)
                s.box(center - Z * 1.24, 8.68, 0.42, 1.42, blue, u)
                v.graphics.panel(center + n * side * 0.24 - Z * 1.24, -side * u, 8.55, 1.33, "city")
                a = p(j * 10, side * 46)
                a.z = v.floor(a)
                s.box(a + Z * 0.16, 8.9, 2.6, 1.53, stone, u)
                s.box(a + Z * 1.11, 8.72, 2.47, 0.71, s.leaf[j % 4], u)
        for i in range(-4, 5):
            root = p(i * 9, side * 30, 0)
            v.crowd.row(root, u * side, 7.06, 0.64, True, "club")
        for i in range(4):
            q = p(-78, side * (7 + i * 7))
            q.z = v.floor(q)
            v.tent(q, 6.71, 6.71, u, 2.88)
    # Smaller tables on the two semi-circular ends.
    for j in range(-4, 5):
        for end in (-1, 1):
            root = p(end * 61, j * 4.5)
            s.rod(root, root + Z * 1.06, 0.091, ash, 6)
            s.rod(root + Z * 1.03, root + Z * 1.16, 1.04, s.cedar, 7)
            s.rod(root, root + Z * 3.35, 0.044, zinc, 6)
            s.rod(root + Z * 3.1, root + Z * 3.73, 2.15, s.white, 7, 0.14)
    s.flush("Club · accesos y salones")

    # Perforated canopy. Transverse arches run in opposite phase at
    # alternate supports. The open diamonds produce moving parallax below.
    def sail(i, j):
        wave = cos(pi * i / 6)
        return p(
            (i - 30) * 1.77,
            1.96 * (j - 9),
            17.54 + wave * 1.33 + 0.61 * sin(pi * j / 18),
        )

    for i in range(61):
        for j in range(18):
            a, b = sail(i, j), sail(i, j + 1)
            if i % 6 == 0:
                s.rod(a, b, 0.125, ash, 6)
            if i == 60:
                continue
            q, r = sail(i + 1, j), sail(i + 1, j + 1)
            if j % 3 == 0 or j == 17:
                s.rod(a, q, 0.081, zinc, 5)
            if (j + i) % 4:
                s.poly([a, q, r, b], s.white)
            else:
                s.poly([a, q, r], white)
                s.rod(a, r, 0.043, s.steel, 4)
        if i % 6 == 0:
            for side in (-1, 1):
                base = p((i - 30) * 1.48, side * 11.8, 10.73)
                head = base + Z * 4.25
                s.rod(base, head, 0.163, s.steel, 7)
                for j in (9 + side * 9, 9 + side * 4):
                    s.rod(head, sail(i, j), 0.124, ash, 6)
                for d in (-1, 1):
                    if 0 <= i + d * 6 <= 60:
                        s.rod(head, sail(i + d * 3, 9 + side * 7), 0.072, ash, 5)
    s.flush("Club · cubierta ondulada")


def crane(v, x, y, h, angle):
    """Lattice construction cranes on the Valdebebas expansion lots."""
    c = s.pt(x, y)
    c.z = v.floor(c) - 0.18
    v.exclude(c, s.X, 7, 7)
    u = s.az(angle)
    n = s.left(u)
    red_oxide = s.mat("Crane · oxide", "c7513b", 0.38, 0.42)
    s.box(c + Z * 1.11, 5.4, 5.4, 2.84, s.concrete, u)
    mast = c + Z * h
    for j in range(4):
        side = s.az(angle + j * pi / 2)
        w = s.left(side)
        start = c + side * 1.39 - w * 1.39
        end = start + w * 2.78
        s.rod(start, start + Z * h, 0.136, white, 5)
        for t in range(0, h - 2, 3):
            s.rod(start + Z * t, end + Z * t, 0.073, white, 5)
            s.rod(
                start + Z * (t + 3 * (t % 2)),
                end + Z * (t + 3 * ((t + 1) % 2)),
                0.071,
                white,
                5,
            )
    s.rod(mast - Z * 1.12, mast + Z * 1.17, 2.21, red_oxide, 12)
    s.box(mast + u * 1.38 + n * 1.63 + Z * 1.23, 2.6, 2.26, 2.8, shades[1], u)
    s.box(mast - u * 15.24, 6.86, 3.36, 3.41, white, u)
    crown = mast + Z * 10.65
    for dir in (-1, 1):
        s.rod(mast + u * dir * 2.6, crown, 0.187, red_oxide, 6)
        s.rod(
            mast + n * dir * 1.46 - u * 18,
            mast + n * dir * 1.46 + u * 66,
            0.146,
            red_oxide,
            6,
        )
        for i in range(-18, 66, 3):
            a = mast + u * i + Z * 2.13
            b = mast + n * dir * 1.46 + u * (i + 1.5)
            s.rod(a, b, 0.076, red_oxide, 4)
            s.rod(a + u * 3, b, 0.076, red_oxide, 4)
    s.rod(mast + Z * 2.13 - u * 18, mast + Z * 2.13 + u * 66, 0.137, red_oxide, 6)
    for i in (-14, 21, 51):
        s.rod(crown, mast + Z * 2.13 + u * i, 0.061, ash, 5)
    s.box(mast + u * 28 - Z * 0.49, 2.5, 2.3, 0.92, gold, u)
    for d in (-1, 1):
        s.rod(mast + u * 28 + n * 0.84 * d, mast + u * 28 - Z * 12, 0.035, ash, 4)
    s.box(mast + u * 28 - Z * 12, 0.83, 0.86, 1.27, gold, u)
    footing(s.flush("Grúa torre"), "crane foundations", [c])


def construction(v):
    """The two construction plots facing the high side of the banking."""
    brick = s.mat("Valdebebas · ladrillo", "a35f47", grain=2)
    mesh = s.mat("Safety net · azul", "267fb0")
    for x, y, stories, length, m in [
        (-697, -1793, 8, 48, brick),
        (-641, -1794, 8, 58, white),
        (-577, -1792, 9, 51, None),
        (-486, -1794, 8, 42, None),
        (-425, -1801, 7, 43, white),
    ]:
        c = s.pt(x, y)
        c.z = v.floor(c)
        v.exclude(c, s.X, length + 3, 34)
        s.box(c - Z * 3, length, 27, 7, ash)
        for j in range(stories):
            floor = c + Z * (3.39 * j)
            s.box(floor, length, 27, 0.38, m or zinc)
            if m:
                s.box(floor + Z * 1.79, length - 0.11, 26.87, 3.35, m)
                cols = round(length / 4)
                for i in range(cols):
                    a = floor + s.X * (length * ((i + 0.5) / cols - 0.5))
                    if i % 5 == 1:
                        s.box(a - s.Y * 13.47 + Z * 1.68, 3.89, 1.08, 3.39, ash)
                        s.box(a - s.Y * 14.04 + Z * 1.31, 3.61, 0.12, 0.73, shades[2])
                    else:
                        s.box(
                            a - s.Y * 13.47 + Z * 1.78,
                            2.39,
                            0.17,
                            1.82,
                            shades[(i + j) % 4],
                        )
                        s.box(a - s.Y * 13.53 + Z * 0.86, 2.62, 0.42, 0.15, ash)
                for side in (-1, 1):
                    for k in range(-10, 11, 5):
                        s.box(
                            floor + s.X * (side * length * 0.5) + s.Y * k + Z * 1.57,
                            0.21,
                            3.11,
                            1.87,
                            shades[2],
                        )
            else:
                for i in range(-length // 2 + 2, length // 2, 5):
                    for d in range(-12, 13, 6):
                        s.box(
                            floor + s.X * i + s.Y * d + Z * 1.8,
                            0.57,
                            0.51,
                            3.73,
                            s.concrete,
                        )
                for i in range(-length // 2, length // 2, 3):
                    s.box(
                        floor + s.X * i - s.Y * 13.98 + Z * 2.11,
                        0.13,
                        0.13,
                        4.68,
                        s.steel,
                    )
                    if (j * 3 + i) % 11 < 6 and j < stories - 1:
                        s.box(
                            floor + s.X * (i + 1.48) - s.Y * 14 + Z * 1.5,
                            3,
                            0.17,
                            3.47,
                            mesh,
                        )
        s.box(
            c + Z * (3.39 * stories),
            length + 0.46,
            27.46,
            0.6,
            ash if m else s.concrete,
        )
    s.flush("Valdebebas · fachadas y obras")
    for x, y, h, a in [
        (-604, -1769, 54, 2.73),
        (-541, -1806, 63, -0.4),
        (-461, -1818, 57, 2.86),
        (-402, -1764, 48, -0.12),
    ]:
        crane(v, x, y, h, a)


def tribunes(v):
    """Ribera del Sena, the crest, the chicane and the return to IFEMA."""
    s.group("09   /   Gradas y pasarelas")
    # GC01 on the right of the climb. Access bridges just before and
    # after the stand, with spectator screens along the opposite kerb.
    for start, end, side, rows, tile, dist in [
        (741, 816, 1, 20, "fashion", 5.9),
        (822, 897, 1, 20, "fashion", 5.9),
        (903, 978, 1, 20, "fashion", 5.9),
        (984, 1034, 1, 19, "fashion", 5.9),
        (1242, 1300, -1, 15, "gp", 5.6),
        (1306, 1364, -1, 16, "gp", 5.6),
        (1370, 1426, -1, 18, "exchange", 6.7),
        (1433, 1471, -1, 20, "exchange", 8.2),
        (1806, 1844, -1, 10, "express", 7.8),
        (1858, 1896, -1, 11, "express", 9.2),
        (2076, 2128, 1, 14, "air", 5.9),
        (2135, 2173, 1, 16, "air", 6.65),
        (2184, 2224, -1, 18, "air", 7.6),
        (2230, 2266, -1, 21, "air", 7.6),
        (2274, 2304, -1, 22, "air", 6.59),
        (2315, 2347, -1, 21, "air", 6.21),
        (2352, 2376, -1, 21, "air", 6.8),
        (2966, 3018, -1, 23, "santander", 7.1),
        (3027, 3088, -1, 23, "santander", 6.35),
        (3096, 3157, -1, 20, "santander", 5.4),
        (3163, 3200, -1, 19, "santander", 7.5),
        (2916, 2977, 1, 16, "santander", 7.11),
        (2985, 3030, 1, 18, "santander", 6.6),
        (3043, 3091, 1, 18, "santander", 6.1),
        (3100, 3133, 1, 12, "santander", 5.65),
        (3210, 3252, 1, 17, "tyre", 6.23),
        (3263, 3323, 1, 21, "tyre", 6.3),
        (3331, 3380, 1, 21, "tyre", 6.8),
        (3388, 3438, 1, 22, "tyre", 7.34),
        (3446, 3506, 1, 22, "tyre", 6.5),
        (3320, 3372, -1, 21, "tyre", 6.81),
        (3383, 3434, -1, 22, "tyre", 6.2),
        (3443, 3501, -1, 21, "tyre", 7.6),
        (3693, 3753, -1, 14, "sales", 6.55),
        (3761, 3821, -1, 15, "sales", 6.5),
        (3829, 3872, -1, 14, "sales", 6.9),
        (3880, 3916, -1, 19, "zero", 9.2),
        (3926, 3959, -1, 16, "zero", 7.6),
        (4186, 4234, -1, 17, "compute", 6.3),
        (4242, 4299, -1, 18, "compute", 6.7),
        (4307, 4342, -1, 16, "compute", 7.7),
    ]:
        sector(v, start, end, side, rows, start, distance=dist, sign=tile)
    v.hospitality("El Búnker", 1873, 1, 21, 29, sign="express")
    v.hospitality("Curva 11", 2314, 1, 17, 33, sign="air")
    v.hospitality("Grada Club", 2868, 1, 19, 52, sign="santander")
    for k, side, radius, width, a in [
        (810, -1, 18.7, 13, 0.2),
        (955, -1, 17.5, 12, 0.24),
        (1391, 1, 18.7, 13, 0.68),
        (1891, 1, 13.8, 8, 0.58),
        (2227, 1, 16.8, 11, 0.28),
        (2408, 1, 18.6, 12, 0.85),
        (2542, -1, 46, 16, 0.15),
        (2760, -1, 43.7, 14, 0.2),
        (3232, -1, 18, 11, 0.61),
        (3551, 1, 14.8, 10, 0.68),
        (3842, 1, 14.7, 11, 0.61),
        (4125, -1, 16.5, 10, 0.35),
    ]:
        v.screen(k, side, radius, width, a)
    for k, tile in [
        (718, "fashion"),
        (1035, "fashion"),
        (1200, "phone"),
        (2105, "air"),
        (2373, "sea"),
        (3021, "santander"),
        (3372, "tyre"),
        (3519, "tyre"),
    ]:
        v.bridge(k, tile, 3.9, 6.04)
    s.flush("Itinerario peatonal")


def roadside(v):
    # Distance boards sit on the catch fence in narrow service streets.
    r = v.road
    for k, d in [
        (401, 1),
        (1483, 1),
        (1852, -1),
        (2186, -1),
        (2301, 1),
        (3246, -1),
        (3910, -1),
        (4157, 1),
        (4692, 1),
        (4847, -1),
        (5149, -1),
    ]:
        for before, tile in ((50, "fifty"), (100, "hundred"), (150, "distance")):
            if k == 2301 and before >= 100:
                continue
            i = k - before
            u = r.right[i]
            p = r.roadside(i, d, 0.07, 2.49)
            s.box(p, 1.15, 0.13, 1.83, white, u)
            v.graphics.panel(p - s.left(u) * 0.082, u, 1.1, 1.41, tile)
            s.rod(p - Z * 1.52, p + Z * 0.81, 0.056, s.iron, 5)
    for i, d, end in [
        (1443, 1, 1506),
        (2095, -1, 2206),
        (2259, 1, 2310),
        (2393, -1, 2420),
        (3243, 1, 3260),
        (3877, -1, 3967),
    ]:
        for k in range(i, end, 3):
            a = r.roadside(k, d, 0.085, 1.04)
            b = r.roadside(k + 3, d, 0.085, 1.04)
            s.panel(a, b, 1.23, blue)
            v.graphics.panel(
                (a + b) * 0.5 + Z * 0.57 - r.right[k] * d * 0.04,
                -s.unit(b - a) * d,
                (b - a).length,
                1.11,
                "exchange" if i < 2000 else "air" if i < 2400 else "tyre" if i < 3800 else "zero",
            )
    s.flush("Frenadas · balizas y lonas")
