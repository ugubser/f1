"""COTA grandstands, hospitality decks and hillside viewing areas."""

from math import pi, sin

import studio as s
from events import hillside
from texas_pits import BONE, GLASS, RED, SILVER, STEEL, U, box, pt
from trackside import Z, footing

FABRIC = s.mat("Grandstand · canopy", "f3ebd9", grain=2)
BLACK = s.mat("Grandstand · screen", "292931")
LATTICE = s.mat("Grandstand · expanded metal", "717376", 0.34, 0.45)


def main_roof():
    """Eleven saddle-shaped bays. The aluminium slews up to the front lip."""
    pitch = 13.1
    for j in range(12):
        x = 8.42 + j * pitch
        for d in (-1, 1):
            p = pt(x + d * 0.22, -43.38, 21.46)
            s.rod(p, pt(x, -26.26, 23.59), 0.134, STEEL)
            s.rod(p, pt(x + 0.39 * d, -41.08, 17.02), 0.164, STEEL)
            s.rod(p, pt(x + 0.33 * d, -47.13, 22.74), 0.118, STEEL)
            s.rod(pt(x + d * 0.32, -40.8, 19.83), pt(x, -32.54, 22.72), 0.112, STEEL)
            s.rod(pt(x, -32.56, 22.72), pt(x + d * 1.39, -29.8, 23.19), 0.076, STEEL)
            box(x + d * 0.76, -30.6, 22.22, 0.74, 0.62, 0.42, LATTICE)
            box(x + d * 0.76, -30.6, 21.99, 0.67, 0.56, 0.09, s.lamp)
        s.rod(pt(x, -26.26, 23.62), pt(x, -48, 22.9), 0.107, STEEL)
        if j == 11:
            continue

        def point(a, b, x=x):
            t = a / 16
            f = b / 5
            sag = sin(pi * t)
            return pt(
                x + pitch * t,
                -26.26 - 21.74 * f - 1.89 * sag * (1 - f),
                23.7 - 0.82 * f - sag * (1.21 - 0.68 * sin(pi * f)),
            )

        for i in range(16):
            for k in range(5):
                a, b, c, d = (
                    point(i, k),
                    point(i + 1, k),
                    point(i + 1, k + 1),
                    point(i, k + 1),
                )
                s.poly([d, c, b, a], FABRIC)
                if k == 0:
                    s.rod(a, b, 0.083, STEEL, 6)
                if i in (3, 7, 11):
                    s.rod(b, c, 0.032, STEEL, 4)
            if i % 4 == 0:
                s.rod(point(i, 5), pt(x + pitch * i / 16, -47.42, 20.88), 0.086, SILVER)
    s.flush("Main grandstand · scalloped tensile canopy")


def main(v):
    # The lower bank extends far beyond the short run of white sails.
    v.plinth = BONE
    v.stand(
        "Main grandstand",
        112,
        1,
        18.8,
        309.7,
        18,
        deck=1.45,
        rise=0.325,
        banner="tyre",
        footprint=(pt(112, -18.8), -U),
    )
    v.plinth = None
    v.stand(
        "Mezzanine",
        80,
        1,
        34.2,
        145,
        16,
        deck=9.69,
        rise=0.39,
        footprint=(pt(80.5, -34.2), -U),
    )
    box(80.5, -42.3, 9.03, 146, 19.6, 0.86, BONE)
    box(80.5, -33.41, 9.32, 146, 0.51, 0.87, STEEL)
    box(80.5, -51.41, 11.09, 145.4, 8.22, 21.34, BONE)
    box(80.5, -47.05, 15.44, 145.4, 0.4, 3.01, RED)
    box(80.5, -50.16, 17.13, 145.4, 12.41, 0.53, BONE)
    box(80.5, -49.5, 22.32, 146.5, 13.81, 0.74, STEEL)
    box(80.5, -52.53, 20.1, 145.6, 7.08, 4.62, s.iron)
    box(80.5, -45.45, 19.63, 145, 3.61, 4.39, BLACK)
    s.flush("Club level · suites and cantilever")
    for k in range(22):
        x = 80.5 + (k - 10.5) * 6.54
        for j in range(3):
            a = x + (j - 1) * 2.18
            box(a, -43.54, 19.74, 2.09, 0.17, 4.35, GLASS[(j + k) % 4])
            box(a, -42.84, 17.7, 2.12, 0.068, 0.94, GLASS[0])
            box(a + 1.08, -42.79, 17.76, 0.058, 0.13, 1.15, SILVER)
        box(x, -42.8, 18.32, 6.54, 0.074, 0.084, STEEL)
        box(x, -32.69, 9.14, 6.54, 0.13, 0.52, SILVER)
        box(x, -36.03, 6.09, 0.34, 0.43, 5.68, STEEL)
    for k in (-1, 1):
        x = 80.5 + k * 73.32
        box(x, -50.27, 12.3, 1.81, 13.01, 22.96, STEEL)
        box(x, -43.11, 14.2, 1.73, 1.76, 19.37, STEEL)
        box(x, -41.82, 17.46, 1.61, 0.86, 3.94, LATTICE)
    # Track-facing displays at each end of the top bank.
    for x in (17.3, 143.68):
        box(x, -42.1, 19.69, 12.88, 0.72, 5.39, BLACK)
        v.graphics.panel(pt(x, -41.728, 19.69), -U, 12.62, 5.12, "video")
    # Perforated rear screen, red pipes and the louvred Rev Bar shade.
    v.exclude(pt(65, -49), U, 192, 22)
    box(60.2, -48.45, 4.92, 188.1, 15.64, 7.05, BLACK)
    box(60.2, -56.7, 4.51, 188.1, 0.54, 4.68, LATTICE)
    for x in range(9, 154, 8):
        box(x + 3.72, -56.99, 12.51, 7.79, 0.76, 10.36, SILVER)
        box(x, -57.16, 17.15, 0.16, 0.2, 12.67, STEEL)
        box(x + 4, -57.16, 23.44, 8.08, 0.22, 0.16, STEEL)
        for i in range(19):
            box(x + 3.8, -57.44, 8.11 + 0.53 * i, 7.77, 0.12, 0.18, LATTICE)
    for i in range(373):
        x = -32.5 + 0.501 * i
        s.rod(pt(x, -56.61, 7.2), pt(x, -65.49, 7.6), 0.061, STEEL, 4)
    for j in range(9):
        box(61, -57.09 - j, 7.12 + 0.045 * j, 188, 0.095, 0.137, STEEL)
    for k in range(5):
        x = 27.74 + k * 0.42
        s.rod(pt(x, -58.5, 1.68), pt(x, -58.5, 22.5), 0.14, RED)
        s.rod(pt(x, -58.5, 22.5), pt(x, -51.45, 22.5), 0.14, RED)
    v.graphics.panel(pt(2, -57.61, 6.42), U, 14.31, 2.62, "city")
    s.flush("Rev Bar · screening, fins and red steel")
    main_roof()


def frontage(v, a, b, depth, rise):
    """Clear the hillside at each end and under the back of a raked deck."""
    start, stop = s.pt(*a), s.pt(*b)
    c = (start + stop) * 0.5
    u = s.unit(stop - start)
    n = s.left(u)
    c.z = max(
        v.floor(start.lerp(stop, i / 20) + n * depth * j / 5) - rise * j / 5
        for i in range(21)
        for j in range(6)
    )
    return c, u, (stop - start).length


def seats(v, name, a, b, rows, tile=None, roof="open", rise=0.385, lift=1.6):
    p, u, length = frontage(v, a, b, rows * 0.84, rows * rise)
    v.stand(
        name,
        0,
        1,
        0,
        length,
        rows,
        roof,
        rise=rise,
        deck=lift,
        banner=tile,
        footprint=(p, u),
    )
    # These long decks cross the underlying slope. Add the smaller steel
    # bents between the primary frames so there are no unsupported tiers
    # above the hillside when viewed from the bottom of a climb.
    n = s.left(u)
    feet = []
    count = max(2, round(length / 4.22))
    for f in (0.04, 0.97):
        prev = None
        for i in range(count + 1):
            at = p + u * length * (i / count - 0.5) + n * (f * rows * 0.84)
            at.z += lift + int(f * rows) * rise - 0.19
            base = at.copy()
            base.z = v.floor(at) - 0.12
            feet.append(base)
            s.rod(base, at, 0.118, SILVER, 5)
            if prev:
                before, top = prev
                s.rod(before, at, 0.089, LATTICE, 5)
                s.rod(top, base, 0.085, SILVER, 5)
                s.rod(top, at, 0.154, STEEL, 5)
                if f > 0.9:
                    s.rod(top - Z * 2.76, at - Z * 2.76, 0.113, STEEL, 5)
                    s.poly([top, at, at - Z * 2.68, top - Z * 2.68], BLACK)
            prev = base, at
    footing(s.flush(name + " · intermediate bracing"), "intermediate frames", feet)


def club(v, name, start, finish, tile, *, levels=2, depth=14, tents=True):
    p, u, length = frontage(v, start, finish, depth, 0)
    v.hospitality(
        name,
        0,
        1,
        0,
        length,
        levels=levels,
        depth=depth,
        roof=False,
        sign=tile,
        footprint=(p, u),
    )
    n = s.left(u)
    peak = p + Z * (3.42 * levels + 1.22)
    count = max(1, round(length / 7.5))
    w = length / count
    for j in range(count):
        c = peak + u * ((j + 0.5) * w - length / 2)
        if tents:
            corners = [
                c + u * (x * w) + n * y
                for x, y in [
                    (-0.5, -0.43),
                    (0.5, -0.43),
                    (0.5, depth + 0.43),
                    (-0.5, depth + 0.43),
                ]
            ]
            for a, b in s.ring(corners):
                s.poly([a, b, c + n * depth * 0.5 + Z * 3.97], FABRIC)
        else:
            a, b = c - u * w / 2, c + u * w / 2
            for sign in (-1, 1):
                eave = n * (-0.6 if sign < 0 else depth + 0.6)
                ridge = n * (depth / 2) + Z * 2.87
                s.poly([a + eave, b + eave, b + ridge, a + ridge][::-sign], FABRIC)
                s.rod(a + eave, a + ridge, 0.073, SILVER, 5)
    if not tents:
        for d in (-1, 1):
            end = peak + u * length * d / 2
            s.poly(
                [
                    end - n * 0.6,
                    end + n * (depth + 0.6),
                    end + n * (depth / 2) + Z * 2.87,
                ],
                FABRIC,
            )
    s.flush(name + " · shade")


def outer(v):
    # The four permanent structures use the long front edges of the
    # mapped footprints. The remaining decks were race-week structures.
    seats(v, "Turn 1", (285.9, 270.84), (212.52, 250.21), 30, "tyre", rise=0.323)
    seats(v, "Turn 12", (304.7, -661.4), (434.4, -672.8), 28, "tyre", rise=0.384)
    seats(v, "Turn 15 · long gallery", (237.5, -368.8), (138.6, -508.9), 32, "time")
    seats(v, "Turn 15 · north", (139.9, -516.5), (138.3, -578.5), 32, "time")
    seats(v, "Main east", (34, 76), (-30, 27), 18, "tyre", "full")
    seats(v, "Turn 3", (513, -192), (457, -159), 20, "sea", "full")
    seats(v, "Turn 4", (630, -316), (527, -237), 24, "computer")
    seats(v, "Turn 6", (626, -570), (710, -585), 24, "zero", "full")
    seats(v, "Turn 9 · east", (1168, -478), (1030, -436), 26, "air")
    seats(v, "Turn 9 · west", (1016, -437), (970, -456), 21, "air")
    seats(v, "Turn 12 · extension", (446, -679), (567, -690), 23, "tyre")
    seats(v, "Turn 18", (74, -261), (127, -239), 19, "sales", "full")
    seats(v, "Turn 19", (-39, -423), (25, -323), 21, "sales", "partial")
    club(v, "Champions Club", (62, 125), (-25, 56), "event", depth=20.4, tents=False)
    club(v, "Turn 1 · crest", (344, 184), (349, 257), "computer", levels=1)
    club(v, "Turn 1 · terraces", (199, 245), (135, 214), "tyre", depth=12, levels=1)
    club(
        v,
        "Turn 2 · Biergarten",
        (308, 27),
        (338, 84),
        "computer",
        depth=18,
        tents=False,
    )
    club(v, "Turn 2 · hill", (268, -25), (296, 20), "sea", depth=15, levels=1)
    club(v, "Turn 6 terrace", (719, -578), (793, -539), "zero", depth=15, tents=False)
    club(
        v,
        "Turn 12 · hospitality",
        (184, -643),
        (294, -659),
        "oil",
        depth=21,
        tents=False,
    )
    club(
        v,
        "Grand Plaza club",
        (430, -486),
        (457, -423),
        "time",
        depth=15.65,
        tents=False,
    )
    club(v, "Turn 20", (-341, -208), (-419, -243), "bridge", levels=1)
    # Follow the incline in shorter benches. There is no steel grandstand
    # around the outside of Turn 11, just people on the high grassy bank.
    for a, b, d, x, rows, gap in [
        (405, 549, 1, 8.1, 9, 4.6),
        (840, 958, 1, 10.2, 8, 5.4),
        (1149, 1214, -1, 11.2, 11, 6.8),
        (1248, 1352, -1, 9.6, 12, 7.8),
        (1590, 1669, -1, 11.4, 7, 6.3),
        (1674, 1777, -1, 8.4, 9, 8.8),
        (2156, 2278, 1, 13.1, 9, 5.3),
        (2296, 2429, 1, 8.3, 16, 5.4),
        (2445, 2493, 1, 9.2, 14, 5.1),
        (2494, 2520, 1, 11.4, 11, 8.2),
        (2521, 2592, 1, 10.6, 13, 7.3),
        (4439, 4523, -1, 10, 8, 8.1),
        (4550, 4681, -1, 9.2, 9, 7.2),
        (4698, 4806, -1, 9.8, 8, 7.6),
    ]:
        hillside(v, a, b, d, x, rows, gap=gap, rise=0.216, length=17.5, occupancy=0.84)


def build(v):
    s.group("05   /   Main grandstand, bleachers and hillside seating")
    main(v)
    outer(v)
