"""Singapore Flyer, performing arts centre and the landmarks on the south shore."""

from math import cos, pi, sin

import studio as s
from trackside import Z, footing

PLATINUM = s.mat("Pearlescent aluminium", "d6d6e4", 0.38, 0.47)
GLAZING = s.mat("Glazing · waterfront", "285374", 0.19, 0.38)
MIDNIGHT = s.mat("Deep tint", "192841", 0.24, 0.45)
PETAL = s.neon("Porcelain · lotus", "76aedf", 0.82)
CERULEAN = s.neon("Spectrum · aqua", "257bd0")
PURPLE = s.neon("Spectrum · purple", "9c3ed9")
LATTICE = s.neon("Spectrum · Durian", "c9914b", 0.8)
WARM = s.neon("Spectrum · downlight", "fbc678", 1.78)

# The wheel is marked as a separate polygon over the pavilion in OpenStreetMap.
FRONT = {
    230082125,
    51761904,
    172474137,
    97582570,
    256163011,
    256163012,
    116800998,
    116801004,
    172307471,
    172307472,
    172014438,
    172014442,
    261191086,
    171142595,
    171142597,
}


def footprint(key, height=0):
    return [
        s.pt(*p, height) for p in next(h[-1] for h in s.data["houses"] if h[0] == key)
    ]


def foundation(v, key, title, height, material=GLAZING, cap=s.slate):
    outline = footprint(key)
    v.frontages.add(outline)
    feet = [s.pt(p.x, -p.y, v.floor(p) - 0.16) for p in outline]
    # A flat lid over a skirt cut to the grade of the individual footprint.
    high = [p + Z * height for p in outline]
    s.solid(feet, high, material, cap)
    footing(s.flush(title), "waterfront footings", feet)
    return outline


def flyer(v):
    """Cable stays and rotating triangular rim with 28 independently level cabins."""
    s.group("08   /   Singapore Flyer")
    points = footprint(230082125)
    assert len(points) == 4
    c = sum(points, s.V()) / 4 + Z * 90
    u = s.unit(max((b - a for a, b in s.ring(points)), key=lambda t: t.length))
    if u.x < 0:
        u = -u
    w = s.left(u)
    # The animation reads the same hub and axle as the mesh, in Godot axes.
    s.scene["wheel"] = [c.x, c.z, -c.y, w.x, w.z, -w.y]
    outline = foundation(v, 51761904, "Flyer · podium", 10.42)
    for a, b in s.ring(outline):
        for z in (3.98, 7.34, 10.42):
            s.span(a + Z * z, b + Z * z, 2.34, 0.36, PLATINUM)
            s.span(a + Z * (z - 0.13), b + Z * (z - 0.13), 2.41, 0.11, WARM)
            s.span(a + Z * (z + 0.94), b + Z * (z + 0.94), 1.88, 0.095, s.chrome)
        count = max(1, round((a - b).length / 4.1))
        for k in range(count):
            p = a.lerp(b, k / count)
            s.rod(p, p + Z * 11.39, 0.18, s.plaster, 6)
    s.flush("Flyer · terraced annexe")
    parking = foundation(v, 172474137, "Flyer · parking", 13.98, s.iron)
    for a, b in s.ring(parking):
        for z in (3.59, 6.96, 10.33, 13.71):
            s.span(a + Z * z, b + Z * z, 1.28, 1.41, s.concrete)
            s.span(a + Z * (z - 0.57), b + Z * (z - 0.57), 1.37, 0.15, s.pearl)
        s.rod(a, a + Z * 14.23, 0.284, s.white, 6)
    s.flush("Flyer · open parking levels")
    ground = c - Z * c.z
    # Boarding apron. The capsule at six o'clock is 14.85 m above datum.
    s.box(ground + Z * 12.18, 47.6, 19.11, 5.19, s.steel, u)
    for j in (-1, 1):
        s.box(ground + w * j * 7.44 + Z * 14.82, 46.4, 4.96, 0.21, s.ivory, u)
        s.box(ground + w * j * 8.04 + Z * 18.39, 46.5, 5.79, 0.46, s.nightglass, u)
        for k in range(-4, 5):
            p = ground + u * k * 5.6 + w * j * 9.1
            s.box(p + Z * 16.5, 0.32, 0.28, 3.89, PLATINUM, u)
        for k in (-1, 1):
            p = ground + w * j * 23.1 + u * (k * 16.93)
            b = p + Z * 9.84
            a = c + w * j * 9.4
            s.box(b, 7.57, 6.38, 3.39, s.concrete, u)
            s.rod(b, a, 2.47, PLATINUM, 12, 1.53)
            s.rod(b + w * j * 2.41, a + w * j * 1.56, 0.106, CERULEAN, 6)
            s.rod(b + u * k * 2.34, a + u * k * 1.48, 0.14, s.white, 6)
            for h in range(1, 9):
                p = b.lerp(a, h / 9)
                s.rod(p, p + Z * 0.24, 2.56 - h * 0.091, s.steel, 10)
    s.rod(c - w * 11.58, c + w * 11.58, 4.62, s.steel, 32)
    for j in (-1, 1):
        for shift, length, radius, m in [
            (9.51, 2.28, 5.56, PLATINUM),
            (11.75, 0.12, 5.3, CERULEAN),
            (11.86, 0.21, 4.95, GLAZING),
            (12.06, 0.03, 2.99, s.pearl),
        ]:
            a = c + w * j * shift
            s.rod(a, a + w * j * length, radius, m, 32)
    s.flush("Flyer · A frames, boarding platforms and axle")

    def q(i, d, radius):
        angle = pi * i / 56
        return c + radius * (u * cos(angle) + Z * sin(angle)) + w * d

    for i in range(112):
        for side in (-1, 1):
            a = q(i, side * 2.57, 70.12)
            b = q(i + 1, side * 2.57, 70.12)
            low = q(i + 0.5, 0, 66.82)
            s.rod(a, b, 0.44, PLATINUM, 7)
            s.rod(
                a + w * side * 0.39,
                b + w * side * 0.39,
                0.14,
                (s.indigo, CERULEAN, PURPLE, s.ice)[(i // 14) % 4],
                5,
            )
            s.rod(a, low, 0.225, s.steel, 5)
            s.rod(b, low, 0.225, s.white, 5)
            if i % 2 == 0:
                hub = c + w * side * 6.75
                s.rod(hub, a, 0.066, s.chrome, 4)
                s.rod(a.lerp(hub, 0.97), a.lerp(hub, 0.93), 0.193, s.white, 5)
            if not i % 4:
                tip = q(i, side * 2.72, 73.08)
                s.rod(a, tip, 0.29, s.plaster, 6)
                s.rod(q(i - 0.7, side * 2.57, 70.12), tip, 0.164, s.plaster, 6)
                s.rod(q(i + 0.7, side * 2.57, 70.12), tip, 0.164, s.plaster, 6)
        s.rod(q(i + 0.5, 0, 66.82), q(i + 1.5, 0, 66.82), 0.28, s.steel, 6)
        s.rod(q(i, 2.57, 70.12), q(i, -2.57, 70.12), 0.15, s.steel, 5)
    s.flush("WheelRim")
    for k in range(28):
        p = q(k * 4, 0, 73.08)
        # Symmetry about p is important. The runtime can use the actual
        # cabin bounds to place a level floor even after a full rotation.
        s.rod(p - w * 3.01, p + w * 3.01, 1.87, GLAZING, 20)
        for d in (-2.94, -1.54, 0, 1.54, 2.94):
            a = p + w * d
            s.rod(a - w * 0.072, a + w * 0.072, 1.964, PLATINUM, 20)
        for side in (-1, 1):
            a = p + w * side * 2.96
            s.rod(a, a + w * side * 0.36, 1.93, s.indigo, 20, 1.7)
            s.rod(a + w * side * 0.32, a + w * side * 0.52, 1.66, MIDNIGHT, 20, 1.34)
            s.rod(a + w * side * 0.49, a + w * side * 0.54, 1.05, CERULEAN, 16)
            for z in (-1.16, 1.06):
                s.box(
                    p + u * side * 1.52 + Z * z,
                    0.12,
                    5.91,
                    0.133,
                    s.pearl if z > 0 else s.ice,
                    u,
                )
            s.box(p + Z * side * 1.77, 2.14, 5.37, 0.32, PLATINUM, u)
        s.flush("WheelPod")


def skypark(v):
    """Three distinct splayed supports under one cantilevered observation deck."""
    s.group("09   /   Bayfront · Sands and the museum")
    for key, cx, cy, angle, width, splay in [
        (172307471, -349, 805, -1.846, 54.7, 7.3),
        (172307472, -384, 906, -2.011, 59.3, 17.2),
        (116801004, -440, 1008, -2.178, 58.4, 22.5),
    ]:
        c = s.pt(cx, cy)
        u = s.az(angle)
        w = s.left(u)
        v.frontages.add(footprint(key))

        # The west wall is nearly plumb. The back folds outward over the lobby.
        def depth(t):
            return 13.45 + splay * max(0, 1 - t * 1.76) ** 1.81

        def q(x, y, z):
            return c + u * x + w * y + Z * z

        def ring(t, z):
            return [
                q(x, y, z)
                for x, y in [
                    (-width / 2, -13.6),
                    (width / 2, -13.6),
                    (width / 2, depth(t)),
                    (-width / 2, depth(t)),
                ]
            ]

        base = ring(0, 0)
        for p in base:
            p.z = v.floor(p) - 0.21
        s.solid(base, ring(0, 4.6), s.steel)
        footing(s.flush("Bayfront · hotel atrium"), "Sands foundations", base)
        for i in range(55):
            start, end = i / 55, (i + 1) / 55
            z, h = 4.6 + 188.8 * start, 188.8 / 55
            a, b = ring(start, z), ring(end, z + h)
            for (low, high), (p, r) in zip(s.ring(a), s.ring(b)):
                s.poly([low, high, r, p], MIDNIGHT)
            for d in (-1, 1):
                # Room bays grouped about the vertical core and window wall.
                for j in range(15):
                    x = width * ((j + 0.5) / 15 - 0.5)
                    # Two elevator cores divide the lit windows into three wings.
                    density = 0.39 if key == 116801004 else 0.34
                    if j in (4, 10) or i in (14, 34) or s.rng.random() > density:
                        continue
                    y = -13.77 if d < 0 else depth(start) + 0.17
                    a = q(x, y, z + h * 0.51)
                    light = s.choice(s.rooms[:3])
                    s.box(a, width * s.uniform(0.025, 0.044), 0.265, 2.02, light, u)
                    if j % 3:
                        s.box(a + w * d * 0.18, 0.138, 0.15, 2.08, MIDNIGHT, u)
                p = q(d * (width * 0.5 + 0.084), -13.6, z)
                a = q(d * (width * 0.5 + 0.084), depth(start), z)
                s.span(p + Z * 0.07, a + Z * 0.07, 0.49, 0.158, PLATINUM)
                s.span(p, a, 0.35, 0.097, CERULEAN)
            if i % 5 == 0:
                s.box(q(0, -13.72, z), width, 0.28, 0.152, s.steel, u)
        for j in range(16):
            s.box(
                q(width * (j / 15 - 0.5), -13.82, 98.87),
                0.182,
                0.49,
                188.84,
                s.slate,
                u,
            )
        for side in (-1, 1):
            for y in (-13.83, 13.37):
                a = q(side * width * 0.5, y, 2.12)
                s.rod(a, a + Z * 191.8, 0.59, PLATINUM, 5)
                s.rod(
                    a + u * side * 0.57,
                    a + u * side * 0.57 + Z * 191.8,
                    0.28,
                    CERULEAN,
                    5,
                )
            for frac in (0.15, 0.36, 0.61, 0.81):
                for i in range(9):

                    def rib(t):
                        return q(
                            side * (width / 2 + 0.23),
                            -13.5 + (depth(t) + 13.5) * frac,
                            4.6 + t * 188.8,
                        )

                    s.rod(rib(i / 9), rib((i + 1) / 9), 0.455, PLATINUM, 5)
        s.flush("Marina Bay Sands · room wings")

    # The underside narrows to a curved spine, including the overhang at the north end.
    rim = footprint(116800998)

    def rib(p, frac, height):
        t = (p.x + 337) * -0.433 + (-p.y - 745) * 0.901
        centerline = s.pt(
            -337.0 - 0.181 * t - 0.0007 * t * t, 745.0 + 1.03 * t - 0.0004 * t * t
        )
        return p.lerp(centerline, 1 - frac) + Z * height

    rows = [
        [rib(p, f, z) for p in rim]
        for f, z in [(0.42, 190.1), (0.84, 193.2), (1, 198.66), (1, 200.19)]
    ]
    for index, (a, b) in enumerate(zip(rows, rows[1:])):
        for (p, q), (t, r) in zip(s.ring(a), s.ring(b)):
            s.poly([p, q, r, t], (PLATINUM, s.white, s.slate)[index])
    s.poly(rows[0][::-1], PLATINUM)
    s.poly(rows[-1], s.stone)
    for a, b in s.ring(rows[-1]):
        s.rod(a - Z * 2.25, b - Z * 2.25, 0.33, s.ice, 6)
        s.rod(a + Z * 1.19, b + Z * 1.19, 0.138, WARM, 5)
        n = max(1, round((a - b).length / 3))
        for j in range(n):
            p = a.lerp(b, j / n)
            s.rod(p, p + Z * 1.19, 0.065, s.steel, 4)
    for j in range(51):
        theta = 0.343 + j * 0.00478
        # Follow the edge of the curved deck using the longitudinal pool path.
        u = s.az(-pi / 2 - theta)
        w = s.left(u)
        p = s.pt(
            -366.7 - 0.312 * j * 3 - 0.000845 * (j * 3) ** 2, 843 + j * 2.65, 200.54
        )
        s.box(p, 3.33, 10.65, 0.48, CERULEAN, u)
        s.box(p - w * 5.16, 3.31, 0.13, 0.68, s.ice, u)
        if not j % 2:
            s.box(p + w * 8.6, 2.05, 3.86, 0.58, s.white, u)
        if not j % 4:
            a = p + w * 13.5
            s.rod(a - Z * 0.55, a + Z * 3.65, 0.173, s.cedar, 5)
            s.rod(a + Z * 2.86, a + Z * 5.96, 2.16, s.leaf[3], 7, 0.55)
    for x, y, a in [(-340, 777, -1.83), (-459, 1025, -2.195)]:
        p = s.pt(x, y, 203.22)
        s.box(p, 22, 13.7, 6.11, s.nightglass, s.az(a))
        s.box(p + Z * 3.22, 23, 14.5, 0.49, PLATINUM, s.az(a))
    s.flush("Sands SkyPark · curved soffit and pool")


def mall(v):
    for j, key in enumerate([172014438, 172014442]):
        line = foundation(v, key, "Sands · Shoppes", 17.2, MIDNIGHT, s.slate)
        for a, b in s.ring(line):
            for z in [5.2, 11.5, 17.2]:
                s.span(a + Z * z, b + Z * z, 1.28, 0.58, WARM)
            for n in range(max(1, round((a - b).length / 4.22))):
                p = a.lerp(b, n / max(1, round((a - b).length / 4.22)))
                s.rod(p, p + Z * 17.22, 0.32, s.ivory, 5)
        c, u, L = (
            (s.pt(-455.82, 724.73, 17.19), s.az(-2.23), 110)
            if j == 0
            else (s.pt(-497.7, 871.08, 17.19), s.az(-2.23), 123)
        )
        w = s.left(u)
        # Keep both spring lines inside the stone parapets, including the
        # diagonal corners where the two wings meet by the canal.
        def q(i, t):
            return (
                c
                + u * L * (i / 16 - 0.5)
                + w * 34.14 * cos(t * pi / 16)
                + Z * 15.41 * sin(t * pi / 16)
            )

        for i in (0, 16):
            hub = c + u * L * (i / 16 - 0.5)
            for n in range(16):
                s.poly([hub, q(i, n), q(i, n + 1)], GLAZING)
                s.rod(hub, q(i, n), 0.137, PLATINUM, 4)
        for k in range(16):
            for n in range(16):
                p, a, b, d = q(k, n), q(k, n + 1), q(k + 1, n + 1), q(k + 1, n)
                s.poly([p, a, b, d], s.nightglass)
                s.rod(p, a, 0.183, CERULEAN if k % 4 == 0 else PLATINUM, 5)
                s.rod(p, d, 0.105, s.indigo, 4)
                if k == 15:
                    s.rod(b, d, 0.183, s.ice, 5)
        s.flush("Shoppes · barrel vaulted roofs")


def museum(v):
    c = s.pt(-545, 631)
    s.rod(c - Z * 2, c + Z * 6.7, 41.37, s.slate, 64)
    s.rod(c + Z * 6.68, c + Z * 6.94, 39.47, s.glass, 64)
    for i, height in enumerate([48, 36, 30, 32, 38, 50, 56, 60, 58, 53]):
        theta = i * pi / 5 + 0.24
        u, w = s.az(theta), s.az(theta + pi / 2)
        a = c + u * 12.5 + Z * 5
        b = c + u * 19.6 + Z * 17.4
        s.rod(a, b, 0.588, PLATINUM, 6)
        s.rod(a - w * 6.34, b, 0.34, s.steel, 6)
        s.rod(a + w * 6.34, b, 0.34, s.steel, 6)

        # Each gallery sweeps upward to an individually glazed skylight.
        def edge(t, k, inside=False):
            d = 15.38 + (28.8 + height * 0.118) * sin(t * 1.43)
            width = d * (0.315 - 0.157 * t * t)
            z = 15.11 + (height - 15.11) * t**1.92
            return (
                c
                + u * (d - (7.77 if inside else 0) - 1.41 * k * k)
                + w * (width * k)
                + Z * (z + k * k * 1.45)
            )

        for j in range(10):
            a, b = j / 10, (j + 1) / 10
            for side in [-1, 1]:
                for back in (False, True):
                    pts = [
                        edge(a, 0, back),
                        edge(a, side, back),
                        edge(b, side, back),
                        edge(b, 0, back),
                    ]
                    s.poly(pts, PETAL)
                s.poly(
                    [
                        edge(a, side),
                        edge(a, side, True),
                        edge(b, side, True),
                        edge(b, side),
                    ],
                    s.plaster,
                )
                s.rod(edge(a, side), edge(b, side), 0.128, CERULEAN, 5)
            if j == 9:
                s.poly(
                    [
                        edge(1, -1),
                        edge(1, 0),
                        edge(1, 1),
                        edge(1, 1, True),
                        edge(1, 0, True),
                        edge(1, -1, True),
                    ],
                    MIDNIGHT,
                )
        for j in range(7):
            s.rod(edge(j / 10, 0), edge((j + 1) / 10, 0), 0.17, s.ice, 5)
    s.rod(c + Z * 13.5, c + Z * 24.76, 17.36, s.ivory, 32, 11.36)
    s.flush("ArtScience Museum · ten petals")


def esplanade(v):
    """Twin theatres. Offset triangular shades leave the glazing visible underneath."""
    outline = foundation(
        v, 97582570, "Esplanade · retail galleries", 11.85, s.nightglass
    )
    for a, b in s.ring(outline):
        s.span(a + Z * 11.84, b + Z * 11.84, 1.8, 0.66, s.plaster)
        s.span(a + Z * 11.43, b + Z * 11.43, 1.82, 0.19, WARM)
        for i in range(max(1, round((a - b).length / 6.34))):
            p = a.lerp(b, i / max(1, round((a - b).length / 6.34)))
            s.rod(p, p + Z * 11.5, 0.4, s.ivory, 5)
    s.flush("Esplanade · concourse")
    for key, x, y, angle, length, width, rise in [
        (256163011, -998.8, 260.51, 0.393, 48.38, 31.16, 33.17),
        (256163012, -956.03, 168.16, -1.16, 53.82, 31.83, 36.01),
    ]:
        c = s.pt(x, y, 13.48)
        u = s.az(angle)
        w = s.left(u)
        N = 111
        M = 16

        # Parametric barrel with rounded end bays and a staggered space frame.
        def tile(i, j):
            t = i * 2 * pi / N
            lat = min(j / M, 1.0) * pi / 2
            a = cos(t) * cos(lat)
            b = sin(t) * cos(lat)
            return (
                c
                + u * length * a * (1.09 - 0.09 * a * a)
                + w * width * b
                + Z * rise * sin(lat)
            )

        def normal(p):
            delta = p - c
            return (
                u * delta.dot(u) / length**2
                + w * delta.dot(w) / width**2
                + Z * delta.z / rise**2
            ).normalized()

        foundation(v, key, "Esplanade · auditorium", 13.66, GLAZING, s.slate)
        for j in range(0, N, 3):
            a, b = tile(j, 0), tile(j + 3, 0)
            low = (a + b) * 0.5 - Z * 11.65
            base = low.copy()
            base.z = v.floor(base) - 0.12
            s.rod(base, low + Z * 0.37, 0.72, s.concrete, 7)
            for p in (a, b):
                s.rod(low, p, 0.457, PLATINUM, 6)
                s.rod(low + normal(p) * 0.42, p + normal(p) * 0.42, 0.088, LATTICE, 4)
            s.rod(a, b, 0.82, s.ivory, 7)
            s.rod(a - Z * 0.42, b - Z * 0.42, 0.59, WARM, 6)
        s.flush("Esplanade · paired columns")
        for row in range(M):
            for col in range(N):
                i = col + 0.5 * row
                a, b, p, q = (
                    tile(i, row),
                    tile(i + 1, row),
                    tile(i + 0.5, row + 1),
                    tile(i + 1.5, row + 1),
                )
                s.poly([a, b, p], s.nightglass)
                if row < M - 1:
                    s.poly([p, b, q], GLAZING)
                for m, n, t in [(a, b, p), (q, p, b)]:
                    if row == M - 1 and n == p:
                        continue
                    center = (m + n + t) / 3
                    direction = normal(center)
                    light = s.ice if row >= 13 else LATTICE
                    tip = t.lerp(center, 0.13) + direction * (
                        0.53 + 0.54 * abs(direction.dot(u))
                    )
                    h = m.lerp(center, 0.063) + direction * 0.081
                    k = n.lerp(center, 0.063) + direction * 0.081
                    s.poly([h, k, tip], PLATINUM if col % 4 else s.ivory)
                    # A warm sliver seen between two overlapping fins.
                    s.poly(
                        [
                            h,
                            k,
                            k.lerp(tip, 0.061) + direction * 0.032,
                            h.lerp(tip, 0.061) + direction * 0.032,
                        ],
                        light,
                    )
                    if col % 3 == 0 and row % 2 == 0:
                        s.rod(t, tip, 0.049, s.steel, 4)
                if row % 3 == 0:
                    s.rod(a, b, 0.072, s.iron, 4)
            if row % 4 == 3:
                s.flush("Esplanade · durian sunshades")


def gardens(v):
    for key, c, rise in [
        (171142595, s.pt(72, 818), 34),
        (171142597, s.pt(215, 884), 49),
    ]:
        outline = foundation(v, key, "Gardens · conservatory plinth", 6.4)
        # Ribbed glasshouses, with the taller side facing the Supertrees.
        for j, (a, b) in enumerate(s.ring(outline)):

            def frame(d, t):
                p = c.lerp(d, cos(t * pi / 2))
                return p + Z * (
                    6.4 + rise * sin(t * pi / 2) * (1 - (p.y - c.y) * 0.004)
                )

            for n in range(9):
                g, h = n / 9, (n + 1) / 9
                p, q = frame(a, g), frame(a, h)
                r, t = frame(b, h), frame(b, g)
                s.poly([p, q, t] if n == 8 else [p, q, r, t], GLAZING)
                s.rod(p, q, 0.53, PLATINUM, 6)
                if j % 3 == 1:
                    s.rod(p + Z * 0.49, q + Z * 0.49, 0.114, s.ice, 5)
        s.flush("Flower Dome and Cloud Forest · glazing")
    for j, (x, y, h) in enumerate(
        [
            (34, 1050, 44),
            (85, 1083, 51),
            (128, 1134, 42),
            (51, 1167, 38),
            (193, 1161, 35),
            (144, 1071, 38),
            (195, 1097, 31),
            (-13, 1097, 36),
            (95, 1131, 27),
        ]
    ):
        c = s.pt(x, y)
        foot = c + Z * (v.floor(c) - 0.17)
        s.rod(foot, c + Z * h, 3.73, s.leaf[1], 10, 1.88)
        for k in range(22):
            u = s.az(k * pi / 11)
            a = foot + u * 3.11
            for m in range(7):
                t = (m + 1) / 7
                b = c + u * (2.33 + 16.36 * t**4.58) + Z * h * t
                s.rod(a, b, 0.25, PURPLE if (k + j) % 3 == 0 else s.steel, 4)
                a = b
            s.rod(a, c + s.az((k + 1) * pi / 11) * 18.69 + Z * h, 0.23, CERULEAN, 4)
        footing(s.flush("Supertrees · lit canopy"), "supertree bases", [foot])
