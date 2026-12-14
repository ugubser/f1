"""Padang, Empress Place and the south end of Anderson Bridge."""

from math import cos, pi, sin

import studio as s
from architecture import fanlight
from marina_front import WARM, foundation
from trackside import footing, Z

COPPER = s.mat("Verdigris", "4e9788", 0.41, 0.36)
PATINA = s.neon("Suite · copper", "53b4a5", 0.64)
CLAY = s.mat("Singapore · pantiles", "a64a31", grain=3)
LOUVRE = s.mat("Painted shutters", "234233")
GLOW = s.neon("Suite · warm wall", "c99862", 0.46)
LIME = s.neon("Suite · fluted limestone", "edc692", 0.53)
NIGHT = s.mat("Recessed windows", "352e32", 0.38, 0.27)
CIVIC = {
    46594819,
    46594820,
    46595390,
    46595395,
    46595597,
    155980025,
    170960936,
    172931401,
    243427705,
    256153714,
    166311288,
    -3899820,
}


def cornice(a, b, z, thickness=1.25, glow=True):
    for off, d, h, m in [
        (-0.58, 0.75, 0.39, s.stone),
        (-0.19, 0.93, 0.32, s.ivory),
        (0.03, 1, 0.14, WARM if glow else s.plaster),
        (0.24, 1.12, 0.32, s.ivory),
    ]:
        s.span(a + Z * (z + off), b + Z * (z + off), d * thickness, h, m)


def shaft(p, u, r, h):
    s.box(p + Z * (h * 0.031), 2.74 * r, 2.74 * r, h * 0.062, s.stone, u)
    s.rod(p + Z * (h * 0.061), p + Z * (h * 0.95), r, LIME, 16, r * 0.87)
    for z, radius in [
        (0.076, 1.21),
        (0.094, 1.12),
        (0.87, 1.05),
        (0.903, 1.17),
        (0.944, 1.36),
    ]:
        a = p + Z * (z * h)
        s.rod(a, a + Z * 0.22, r * radius, s.ivory, 14)
    for i in range(10):
        direction = s.az(2 * pi * i / 10)
        s.rod(
            p + Z * (0.11 * h) + direction * r * 0.95,
            p + Z * (0.863 * h) + direction * r * 0.845,
            0.065,
            s.ivory,
            4,
        )
    s.box(p + Z * (h * 0.981), r * 2.87, r * 2.87, h * 0.048, s.plaster, u)
    s.box(p + Z * (h * 0.004), r * 2.92, r * 2.92, 0.22, WARM, u)


def classical(v, key, title, h, levels, *bands, stone=GLOW, roof=s.slate):
    outline = foundation(v, key, title, h, stone, roof)
    for a, b in s.ring(outline):
        length = (a - b).length
        if length < 0.04:
            continue
        u = s.unit(b - a)
        w = -s.left(u)
        for z in (*bands, h):
            cornice(a, b, z, 1.63 if z == h else 0.91, z == h)
        if length < 3.6:
            continue
        n = max(1, round(length / 4.66))
        pitch = length / n
        for k in range(n):
            p = a + u * (k + 0.5) * pitch + w * 0.17
            for index, (z, rise) in enumerate(levels):
                c = p + Z * z
                width = pitch * 0.46
                color = NIGHT if s.uniform(0, 1) < 0.71 else s.choice(s.rooms[:3])
                if not index and length > 17.4:
                    fanlight(c, u, width, rise, color, s.ivory)
                else:
                    s.box(
                        c + Z * rise * 0.5,
                        width + 0.345,
                        0.18,
                        rise + 0.31,
                        s.plaster,
                        u,
                    )
                    center = c + Z * rise * 0.5 + w * 0.105
                    s.box(center, width, 0.11, rise, color, u)
                    s.box(center + w * 0.077, 0.115, 0.099, rise, s.bronze, u)
                    s.box(
                        center + w * 0.082 + Z * rise * 0.16,
                        width,
                        0.09,
                        0.095,
                        s.ivory,
                        u,
                    )
                s.box(c - Z * 0.095, width + 0.7, 0.6, 0.224, s.ivory, u)
            if length > 21:
                s.box(
                    p - u * pitch * 0.5 + Z * h * 0.48, 0.74, 0.52, h * 0.94, s.stone, u
                )
    s.flush(title + " · arcades and mouldings")
    return outline


def hips(c, u, width, depth, rise):
    w = s.left(u)
    crest = max(0.09, (width - depth) / 2)
    for d in [-1, 1]:
        a = c + w * d * depth * 0.5
        s.poly(
            [
                a - u * width * 0.5,
                a + u * width * 0.5,
                c + u * crest + Z * rise,
                c - u * crest + Z * rise,
            ],
            CLAY,
        )
        a = c + u * d * width * 0.5
        end = c + u * d * crest + Z * rise
        s.poly([a - w * depth * 0.5, a + w * depth * 0.5, end], CLAY)
        for side in (-1, 1):
            s.rod(a + w * depth * 0.5 * side, end, 0.12, s.cedar, 6)
    s.rod(c - u * crest + Z * rise, c + u * crest + Z * rise, 0.17, s.stone, 6)


def pediment(p, u, width, height):
    w = s.left(u)
    left, right = p - u * width * 0.5, p + u * width * 0.5
    top = p + Z * height
    s.solid(
        [left, right, top], [left + w * 3.4, right + w * 3.4, top + w * 3.4], s.stone
    )
    for end in [left, right]:
        s.rod(end, top, 0.457, s.ivory, 6)
        s.rod(end + Z * 0.39, top + Z * 0.39, 0.113, WARM, 6)
    for i in range(-7, 8):
        q = p + u * i * width / 18 - w * 0.28
        h = height * (1 - abs(i) / 8.5) * 0.72
        s.rod(q, q + Z * h, 0.271, s.ivory, 6, 0.46)
    cornice(left, right, 0, 2.24)


def gallery(v):
    s.group("10   /   National Gallery and civic district")
    classical(
        v,
        46595597,
        "City Hall",
        25.71,
        [(2.13, 3.46), (8.37, 4.16), (14.64, 3.92), (20.22, 2.26)],
        6.8,
        23.67,
    )
    classical(
        v,
        170960936,
        "Old Supreme Court",
        26.01,
        [(2.49, 3.77), (9.34, 4.28), (16.1, 4.62)],
        7.8,
        22.05,
    )
    u = s.az(1.053)
    w = s.left(u)
    for p, width, n, z, rise in [
        (s.pt(-1358.86, 139.59), 115.8, 18, 6.34, 16.42),
        (s.pt(-1408.51, 233.92), 31.24, 6, 5.91, 16.21),
    ]:
        s.box(p - w * 2.21 + Z * z * 0.45, width + 3.81, 6.52, z * 1.1, s.stone, u)
        for j in range(14):
            a = p - w * (5.22 + j * 0.337)
            s.box(a + Z * (z - j * 0.336 - 0.34), width * 0.55, 1.41, 0.74, s.ivory, u)
        for j in range(n):
            foot = p + u * width * (j / (n - 1) - 0.5) - w * 3.26 + Z * z
            shaft(foot, u, 0.935, rise)
        s.box(p - w * 2.15 + Z * (rise + z + 0.54), width + 3.54, 6.47, 1.32, LIME, u)
        cornice(
            p - u * (width * 0.5 + 2) - w * 5.21,
            p + u * (width * 0.5 + 2) - w * 5.21,
            z + rise + 1.32,
            2.1,
        )
        if n == 6:
            pediment(p - w * 5.13 + Z * 23.51, u, 34.47, 4.83)
    s.label(
        "NATIONAL GALLERY SINGAPORE",
        s.pt(-1358.86, 139.59, 23.36) - w * 5.47,
        u,
        1.47,
        s.stone,
    )
    # Central rotunda and the patinated dome behind the old court portico.
    c = s.pt(-1429.44, 219.9, 25.42)
    s.rod(c, c + Z * 9.24, 11.13, s.stone, 40)
    for z, r, m in [
        (0, 13.4, s.ivory),
        (1.19, 12.88, WARM),
        (8.81, 12.66, s.ivory),
        (9.88, 12.18, s.ice),
    ]:
        s.rod(c + Z * z, c + Z * (z + 0.46), r, m, 36)
    for j in range(24):
        n = s.az(j * pi / 12)
        a = c + n * 11.59
        s.rod(a + Z * 0.65, a + Z * 9.28, 0.408, LIME, 8)
        s.box(
            c + s.az((j + 0.5) * pi / 12) * 11.1 + Z * 4.97,
            1.61,
            0.42,
            4.16,
            NIGHT,
            s.left(n),
        )
    for j in range(13):
        a, b = j * pi / 26, (j + 1) * pi / 26
        q = c + Z * (9.21 + 16.26 * sin(a))
        r = c + Z * (9.21 + 16.26 * sin(b))
        s.rod(q, r, 12.23 * cos(a), PATINA, 36, max(0.11, 12.23 * cos(b)))
        for k in range(12):
            u0 = s.az(k * pi / 6)
            s.rod(q + u0 * 12.23 * cos(a), r + u0 * 12.23 * cos(b), 0.132, COPPER, 5)
    s.rod(c + Z * 23.85, c + Z * 27.72, 2.36, s.ivory, 12)
    s.rod(c + Z * 27.71, c + Z * 31.7, 2.81, COPPER, 14, 0.14)
    s.flush("Gallery · column orders and rotunda")


def empress(v):
    classical(
        v,
        -3899820,
        "Victoria Theatre",
        18.83,
        [(2.53, 5.7), (10.64, 5.04)],
        9.17,
        16.49,
        stone=LIME,
    )
    classical(
        v,
        46595390,
        "Asian Civilisations Museum",
        16.88,
        [(3.11, 4.01), (10.21, 4.6)],
        8.88,
        stone=s.ivory,
        roof=CLAY,
    )
    classical(
        v,
        243427705,
        "Arts House",
        16.47,
        [(2.1, 4.88), (9.02, 4.44)],
        7.82,
        stone=s.ivory,
        roof=CLAY,
    )
    c = s.pt(-1376.91, 390.17)
    u = s.az(0.962)
    w = s.left(u)
    s.box(c + Z * 21.22, 12.63, 12.43, 42.14, s.ivory, u)
    for z, width, h, m in [
        (17.6, 14, 1.45, LIME),
        (21.7, 14, 0.76, s.ivory),
        (29.6, 13.74, 1.02, WARM),
        (38.51, 13.82, 0.91, s.plaster),
        (41.6, 13.52, 1.17, LIME),
        (45.27, 10.87, 7.01, s.ivory),
        (49.48, 11.44, 0.93, s.plaster),
    ]:
        s.box(c + Z * z, width, width, h, m, u)
    for side in (-1, 1):
        for edge in (-1, 1):
            p = c + w * side * 5.77 + u * edge * 5.81
            s.box(p + Z * 30.41, 1.71, 1.71, 21.91, s.stone, u)
            s.rod(p + Z * 40, p + Z * 44.11, 1.53, LIME, 8, 0.16)
        for d in (u, w):
            n = d * side
            t = s.left(n)
            p = c + n * 6.337 + Z * 34.57
            s.rod(p, p + n * 0.32, 3.55, s.slate, 32)
            s.rod(p + n * 0.31, p + n * 0.417, 3.25, s.pearl, 32)
            for i in range(12):
                a = t * sin(i * pi / 6) + Z * cos(i * pi / 6)
                s.rod(p + a * 2.71 + n * 0.45, p + a * 3.11 + n * 0.45, 0.091, NIGHT, 5)
            for angle, length in [(0.87, 2.51), (-1.32, 1.92)]:
                s.rod(
                    p + n * 0.48,
                    p + n * 0.48 + (t * sin(angle) + Z * cos(angle)) * length,
                    0.143,
                    NIGHT,
                    6,
                )
            fanlight(c + n * 6.37 + Z * 22.98, t, 4.3, 5.39, NIGHT, s.ivory)
            for i in range(-2, 3):
                s.box(
                    c + n * 5.47 + t * i * 1.28 + Z * 45.19, 0.79, 0.21, 4.97, NIGHT, t
                )
    s.rod(c + Z * 49.78, c + Z * 54.59, 7.14, PATINA, 8, 1.21)
    s.rod(c + Z * 54.4, c + Z * 57.7, 0.32, s.chrome, 7, 0.08)
    s.flush("Victoria · clock faces and belfry")


def hotel(v):
    outline = classical(
        v,
        46595395,
        "The Fullerton",
        29.52,
        [(3.3, 4.87), (10.2, 4.07), (16.38, 4.39), (23.4, 3.51)],
        9.12,
        22.1,
        27.66,
        stone=GLOW,
        roof=CLAY,
    )
    for a, b in s.ring(outline):
        width = (b - a).length
        if width < 9:
            continue
        u = s.unit(b - a)
        n = -s.left(u)
        a, b = a + n * 1.79, b + n * 1.79
        num = max(2, round(width / 5.66))
        for k in range(num):
            p = a.lerp(b, (k + 0.5) / num)
            shaft(p + Z * 8.87, u, 0.76, 13.88)
            s.box(p + Z * 4.37, 1.96, 2.62, 9.09, s.stone, u)
            s.box(p + n * 1.34 + Z * 7.63, 1.41, 0.31, 0.32, WARM, u)
        cornice(a, b, 9.2, 3.67)
        cornice(a, b, 22.6, 4.17)
        s.span(a + Z * 27.69, b + Z * 27.69, 3.94, 0.19, WARM)
        s.span(a + Z * 28.86, b + Z * 28.86, 3.85, 1.9, s.ivory)
    c = s.pt(-1234, 610, 29.44)
    u = s.az(1.36)
    s.box(c + Z * 2.72, 82.1, 31.82, 6.28, s.stone, u)
    s.box(c + Z * 5.71, 82.41, 32.19, 0.58, s.plaster, u)
    for j in range(-8, 9):
        for d in (-1, 1):
            p = c + s.left(u) * d * 15.98 + u * (j * 4.48)
            s.box(p + Z * 2.76, 3.56, 0.15, 2.91, s.nightglass, u)
            s.box(p + Z * 4.42, 4.21, 0.32, 0.149, WARM, u)
    for p, u in [
        (s.pt(-1232.25, 551.23, 31.33), s.az(3.11)),
        (s.pt(-1202.7, 606.4, 31.35), s.az(1.58)),
    ]:
        s.box(p, 32.02, 1.39, 4.76, s.iron, u)
        for j in (-1, 0, 1):
            s.box(p + u * j * 14.11 - Z * 3.75, 0.44, 0.71, 6.41, s.steel, u)
        s.label("THE FULLERTON HOTEL", p - s.left(u) * 0.714, u, 2.51, WARM)
    s.flush("Fullerton · Doric colonnade and roof signs")
    classical(
        v,
        172931401,
        "Waterboat House",
        11.67,
        [(2.68, 3.56), (7.64, 2.67)],
        6.83,
        stone=s.plaster,
        roof=CLAY,
    )
    p = s.pt(-1176.73, 518.44, 11.62)
    s.rod(p, p + Z * 3.51, 7.46, s.glass, 25)
    s.rod(p + Z * 3.48, p + Z * 3.82, 7.89, s.plaster, 25)
    for k in range(18):
        a = p + s.az(k * pi / 9) * 7.5
        s.rod(a, a + Z * 3.48, 0.114, s.ivory, 5)
    s.flush("Fullerton · Waterboat House")


def clubs(v):
    for key, p, u, name in [
        (46594820, s.pt(-1342.67, 311.54), s.az(-0.546), "Singapore Cricket Club"),
        (46594819, s.pt(-1153.73, -44.53), s.az(-0.466), "Recreation Club"),
    ]:
        rim = foundation(v, key, name, 11.57, s.ivory, CLAY)
        for a, b in s.ring(rim):
            if (a - b).length < 4.2:
                continue
            axis = s.unit(b - a)
            w = -s.left(axis)
            pitch = (a - b).length / max(1, round((a - b).length / 3.22))
            for j in range(round((a - b).length / pitch)):
                q = a + w * 0.21 + axis * (j + 0.5) * pitch
                for z in [3.61, 8.23]:
                    s.box(q + Z * z, 1.57, 0.12, 2.6, NIGHT, axis)
                    for d in (-1, 1):
                        s.box(
                            q + Z * z + axis * 0.975 * d, 0.59, 0.26, 2.84, LOUVRE, axis
                        )
                    s.box(q + Z * (z + 1.47), 2.74, 0.47, 0.12, s.ivory, axis)
                    s.box(q + Z * (z + 1.54), 2.66, 0.21, 0.079, WARM, axis)
            cornice(a, b, 6.03, 0.87, False)
            cornice(a, b, 11.38, 1.14)
        hips(p + Z * 11.51, u, 64, 25, 5.47)
        s.flush(name + " · tiled roof and shutters")
    c = s.pt(-1323.17, -64.53, 0)
    u = s.az(-0.547)
    w = s.left(u)
    foundation(v, 155980025, "St Andrew’s Cathedral", 10.61, s.plaster, s.slate)
    s.box(c + Z * 14.75, 63, 16, 12.15, s.ivory, u)
    for d in (-1, 1):
        p = c + w * d * 8.34 + Z * 19.91
        s.poly(
            [
                p - u * 32.2,
                p + u * 32.2,
                c + u * 32.2 + Z * 27.21,
                c - u * 32.2 + Z * 27.21,
            ],
            s.slate,
        )
        for i in range(-5, 6):
            base = c + w * d * 8.24 + u * i * 5.4
            fanlight(base + Z * 11.17, u * d, 2.84, 6.34, NIGHT, s.plaster)
            a = base + u * 2.37
            s.box(a + Z * 15.1, 0.8, 0.93, 11.47, s.plaster, u)
            s.rod(a + Z * 20.81, a + Z * 23.6, 0.65, s.ivory, 4, 0.07)
    a = c - u * 24.2
    s.box(a + Z * 26.41, 14.1, 13.41, 27.73, s.plaster, u)
    for z in [29, 37, 40]:
        s.box(a + Z * z, 14.93, 14.21, 0.68, LIME, u)
    for d in (-1, 1):
        for side in (-1, 1):
            p = a + u * d * 6.7 + w * side * 6.81
            s.rod(p + Z * 36, p + Z * 51.44, 1.32, s.ivory, 5, 0.06)
    s.rod(a + Z * 40, a + Z * 66.65, 7.05, s.plaster, 8, 0.069)
    s.rod(a + Z * 66.6, a + Z * 69.55, 0.094, WARM, 5)
    s.flush("St Andrew’s · spire and clerestory")


def memorials(v):
    c = s.pt(-1049.73, -130.12)
    c.z = v.floor(c) - 0.084
    v.exclude(c, s.X, 23, 23)
    for k in range(7):
        s.box(c + Z * (0.15 + k * 0.225), 24 - k * 1.4, 24 - k * 1.4, 0.4, s.stone)
    for x in [-1, 1]:
        for y in [-1, 1]:
            a = c + s.pt(x, y) * 1.73
            ring = [s.pt(i, j) for i, j in [(-1, 1), (1, 1), (1, -1), (-1, -1)]]
            s.solid(
                [a + p * 1.49 for p in ring],
                [a + p * 0.71 + Z * 68 for p in ring],
                LIME,
            )
            s.rod(
                a + s.pt(x, y) * 1.48 + Z * 1.41,
                a + s.pt(x, y) * 0.71 + Z * 67.88,
                0.094,
                s.pearl,
                5,
            )
    footing(s.flush("Civilian War Memorial · four piers"), "memorial base", [c])
    a = s.pt(-1149.35, 161.07)
    a.z = v.floor(a) - 0.12
    u = s.az(1.13)
    v.exclude(a, u, 25, 12)
    for j in range(8):
        s.box(a + Z * (j * 0.23), 23 - j, 13 - j, 0.54, s.stone, u)
    s.box(a + Z * 5.05, 13.41, 3.94, 7.28, s.ivory, u)
    s.box(a + Z * 8.89, 14.46, 4.73, 0.71, LIME, u)
    s.box(a + Z * 10.21, 9.72, 3.83, 2.17, s.ivory, u)
    footing(s.flush("Cenotaph · Esplanade Park"), "memorial base", [a])


def merlion(v):
    a = s.pt(-1072.97, 550.43)
    a.z = v.floor(a) - 0.16
    v.exclude(a, s.X, 17.6, 17.6)
    s.rod(a, a + Z * 1.36, 7.76, s.ivory, 24)
    footing(s.flush("Merlion Park · pedestal"), "memorial base", [a])
    u = s.az(0.31)
    w = s.left(u)
    a += Z * 1.36
    # Segmented relief, stepped tail scales and the arcing fountain jet.
    sections = [
        (0, 0, 2.01),
        (0.46, -0.38, 1.87),
        (0.88, -0.32, 1.51),
        (2.51, -0.55, 0.88),
        (4.76, -0.31, 1.26),
        (5.21, 0.21, 1.36),
        (6.71, 0.43, 1.85),
        (7.92, 0.41, 1.41),
        (8.54, 0.13, 0.29),
    ]

    def level(t):
        z, x, r = t
        return [
            a + Z * z + u * (x + r * cos(j * pi / 8)) + w * r * sin(j * pi / 8)
            for j in range(16)
        ]

    for b, c in zip(sections, sections[1:]):
        s.solid(level(b), level(c), s.plaster)
    for d in (-1, 1):
        s.rod(
            a + w * d * 1.12 + Z * 7.58,
            a + w * d * 1.53 + Z * 8.63,
            0.53,
            s.ivory,
            6,
            0.12,
        )
        for i in range(6):
            q = a + Z * (7.14 - i * 0.19) - u * (1.68 - i * 0.28) + w * d * 1.23
            s.rod(q, q + u * 0.19 + Z * (-3.11 + i * 0.16), 0.57, s.ivory, 5, 0.063)
        q = a + Z * 7.37 + u * 1.93 + w * d * 0.64
        s.rod(q - u * 0.46, q + u * 0.08, 0.159, NIGHT, 6)
    s.rod(a + Z * 6.85 + u * 1.61, a + Z * 6.77 + u * 2.78, 0.72, s.ivory, 8, 0.49)
    s.rod(a + Z * 6.18 + u * 1.52, a + Z * 6.13 + u * 2.56, 0.43, s.ivory, 7, 0.23)
    for j in range(23):

        def jet(k):
            t = k / 23
            return (
                a
                + u * (2.42 + 16.36 * t)
                + Z * (6.26 + 8.59 * t - (15.97 + a.z) * t * t)
            )

        s.rod(jet(j), jet(j + 1), 0.135 + j * 0.007, s.ice, 6)
    s.flush("Merlion · crest and jet")
