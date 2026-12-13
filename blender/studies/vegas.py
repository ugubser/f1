"""Native Las Vegas race dressing. Source coordinates are east/south/up."""

from math import pi
from native import service_lane


def lane(s):
    # Controls fitted to the 2024 pit stop trace, excluding its initial reversal.
    controls = [
        (-245, 209, 9.42),
        (-233, 205, 9.04),
        (-221, 188, 8.8),
        (-195, 170, 8.12),
        (-166, 147, 7.1),
        (-147, 142, 6.52),
        (-121, 121, 6.49),
        (-86, 82, 6.4),
        (-51, 42, 6.4),
        (-24, 12, 6.4),
        (4, -19, 6.33),
        (36, -54, 6.34),
        (50, -71, 6.31),
        (60, -83, 6.33),
        (62, -99, 6.35),
        (55, -119, 6.22),
        (33, -135, 6.0),
        (10, -137, 6.04),
        (-9, -133, 6.12),
        (-29, -128, 6.28),
    ]
    return service_lane(s, controls)


def strip(s):
    z = s.Z
    # The temporary lakeside hospitality decks face Paris across the boulevard.
    for i in (4490, 4536, 4582, 4628, 4674, 4720):
        s.stands(i, 1, 12, 44)
        u = s.heading(i)
        q = s.at(i, 26, 0)
        for h in (6.6, 10.7, 14.8):
            s.box(q + z * h, 45.8, 12, 0.39, s.stone, u)
            s.box(q + z * h + s.left(u) * 6.03, 45.8, 0.12, 0.22, s.gold, u)
            for j in range(-4, 5):
                c = q + u * j * 5
                s.rod(c + z * (h - 6.6), c + z * h, 0.15, s.iron)
                if h > 7:
                    s.box(c + z * (h - 2.03), 4.66, 0.16, 3.36, s.rooms[(j + i) % 5], u)
                    s.box(c + z * (h - 0.38) + s.left(u) * 4, 3, 0.7, 0.06, s.pearl, u)
        for j in range(-10, 11):
            q = s.at(i + j * 2, 19.9, 14.8)
            s.rod(q, q + z * 1.1, 0.036, s.chrome)
    s.flush("Bellagio Fountain Club")
    # Vertical light ribs, copper cornices and the cupola of the centre pavilion.
    for j in range(7):
        u = s.az((j - 3) * 0.142)
        c = s.pt(-1359, -329, 13) + u * 92
        height = 116 + 7 * (j == 3)
        for k in range(-5, 6):
            p = c + u * 17.24 + s.left(u) * k * 5.68
            s.box(p + z * height * 0.5, 0.62, 0.74, height, s.ivory, u)
            s.rod(p + z * 7, p + z * height, 0.108, s.gold)
        for h in (12, 93, height - 4, height):
            s.box(c + z * h, 35, 60, 0.55, s.gold, u)
        if j == 3:
            s.cupola(c + z * height, 9, s.gold)
    s.flush("Bellagio cornices")
    # Large LED walls mounted above the shopfronts and the Paris porte cochère.
    for i, side, w, h in [
        (3800, 1, 32, 15),
        (4080, -1, 36, 23),
        (4320, 1, 30, 17),
        (4530, -1, 24, 21),
        (4696, -1, 34, 31),
        (4810, 1, 38, 22),
        (4970, -1, 35, 18),
    ]:
        u = -side * s.heading(i)
        c = s.at(i, side * 20, 10 + h / 2)
        s.box(c, w + 0.85, 0.85, h + 0.85, s.iron, u)
        s.box(c - s.left(u) * 0.48, w, 0.09, h, s.indigo, u)
    s.flush("Video walls")
    # Rows of projecting illuminated fins, uplights and sidewalk pavers.
    for a, b in [(720, 1410), (1730, 2270), (3160, 5080), (5340, 5750)]:
        for i in range(a, b, 4):
            for side in [-1, 1]:
                u = s.heading(i)
                q = s.at(i, side * 9.25)
                if s.nearest(q)[1] < 8:
                    continue
                s.box(q - z * 0.21, 4.02, 3.2, 0.36, s.ground, u)
                if i % 16 == 0:
                    s.box(q + z * 0.41, 0.43, 0.57, 0.85, s.steel, u)
                    s.box(q + z * 0.84, 0.37, 0.48, 0.12, s.pearl, u)
                if a == 3160 and (side == -1 or not 4450 < i < 4760):
                    if i % 8 == 0:
                        p = s.at(i, side * 17, 0)
                        s.rod(p, p + z * 6.4, 0.084, s.gold, 6)
                    for k in range(4):
                        p = s.at(i + k, side * 15, 0.08)
                        s.rod(p, p + z * 0.22, 0.09, s.ice if i % 100 < 30 else s.gold, 6)
        s.flush("Promenade")
    for i in (240, 481, 587, 1518, 1981, 2039, 2172, 3149, 5109, 5215):
        for d in (50, 100, 150):
            j = i - d
            u = s.heading(j)
            p = s.at(j, 7.22, 2.38)
            s.box(p, 0.14, 1.47, 0.77, s.white, u)
            s.label(str(d), p - u * 0.081, -s.left(u), 0.57, s.black)
    s.flush("Brake markers")


def plazas(s):
    # Terraced paths and pedestrian light rings under the Sphere.
    z = s.Z
    for r in (93, 98, 105, 111):
        for j in range(128):
            a, b = s.az(j * pi / 64), s.az((j + 1) * pi / 64)
            p, q = (s.pt(-77, -1262, 1.8) + v * r for v in [a, b])
            if min(s.nearest(x)[1] for x in [p, q]) < 14:
                continue
            s.span(p - z * 2, q - z * 2, 4.98, 4, s.slate)
            s.rod(p, q, 0.068, s.pink if r % 2 else s.ice, 5)
            if r == 105 and j % 3 == 0:
                s.rod(p, p + z * 4, 0.1, s.chrome)
                s.rod(p + z * 4, p + z * 4.36, 0.26, s.pearl)
    s.flush("Sphere plaza")
    # Screen the empty service deck below the observation wheel and model the
    # low promenade, queue rails, ticket hall and illuminated canopy fascia.
    c = s.pt(-626, -856, 9)
    u = s.az(0.29)
    v = s.left(u)
    for j in range(-4, 5):
        p = c + u * (j * 17) - v * 27
        h = 10 if abs(j) > 1 else 13
        s.box(p + z * (h / 2 - 3), 16.8, 21, h + 6, s.slate, u)
        s.box(p + z * (h + 0.23), 17, 22, 0.46, s.iron, u)
        s.box(p + z * h - v * 11, 17, 0.3, 0.42, s.pink, u)
        for k in range(-2, 3):
            a = p + u * k * 3.3 - v * 10.62
            s.box(a + z * 4, 3, 0.14, 7, s.rooms[(k + j) % 5], u)
            s.rod(a + u * 1.6, a + u * 1.6 + z * h, 0.13, s.chrome)
            s.box(a - v * 3 + z * 3.67, 3.32, 6, 0.18, s.gold, u)
        for d in (20, 27, 35):
            q = p - v * d
            s.rod(q - z * 4, q + z * 3.31, 0.105, s.steel)
            s.rod(q + z * 3.31, q + z * 3.74, 0.36, s.pearl)
    s.flush("Promenade ticket hall")
    # Cross streets and residential blocks outside the surveyed circuit area
    # are represented only by a low distant carpet of lights.
    for i in range(-44, 45):
        for j in range(-42, 43):
            if abs(i) < 15 and abs(j) < 17:
                continue
            p = s.pt(i * 69 - 530, j * 77 - 720, -2)
            if s.nearest(p)[1] < 250:
                continue
            h = s.uniform(6, 22)
            s.box(p + z * h * 0.5, 59, 63, h, s.navy)
            for k in (-23, 0, 23):
                q = p + s.X * k + z * (h + 0.22)
                s.box(q, 6, 0.85, 0.3, s.gold if (i * j + k) % 4 else s.ice)
                if k == 0:
                    s.box(q + s.Y * 32, 57, 0.64, 0.31, s.lamp)
    s.flush("Distant city lights")
