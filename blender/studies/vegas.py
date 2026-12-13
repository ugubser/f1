"""Native Las Vegas race dressing. Source coordinates are east/south/up."""

from math import ceil, pi
from circuit import corridor, floor_at, ground_index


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
    points = [s.pt(*t) for t in controls]
    pit = []
    for i, (a, b) in enumerate(zip(points, points[1:])):
        m = (b - points[max(0, i - 1)]) * 0.5
        n = (points[min(len(points) - 1, i + 2)] - a) * 0.5
        steps = ceil((b - a).length * 1.2)
        for j in range(steps):
            t = j / steps
            pit.append(a.lerp(b, t * t * (3 - 2 * t)) + m * t * (1 - t) ** 2 - n * t * t * (1 - t))
    pit.append(points[-1])
    s.scene["pit_line"] = [x for p in pit for x in (p.x, p.z, -p.y)]
    idx = corridor(pit)
    for v in s.data["ground"]:
        _, k, d = idx.find((v[0], -v[1], 0))
        if d < 8:
            v[2] = min(v[2], pit[k].z - 0.21)
    return pit, idx


def apron(s):
    z = s.Z

    def edge(k, r, h):
        t = s.unit(s.pit[min(k + 1, len(s.pit) - 1)] - s.pit[max(k - 1, 0)])
        return s.pit[k] - s.left(t) * r + z * h

    for i, a in enumerate(s.pit[:-1]):
        for left, r, h, m in [
            (-7.5, 3.2, -0.032, s.asphalt),
            (-2.85, -2.71, -0.018, s.yellow),
            (2.56, 2.74, -0.018, s.white),
        ]:
            if h > -0.03 and s.nearest(a)[1] < 5:
                continue
            s.poly([edge(i, left, h), edge(i, r, h), edge(i + 1, r, h), edge(i + 1, left, h)], m)
    s.flush("Pit lane")
    for j, i in enumerate(range(135, 425, 10)):
        a = s.pit[i]
        u = s.unit(s.pit[i + 2] - s.pit[i - 2])
        f = -s.left(u)
        q = a - f * 8
        w = 9.1
        s.box(q - f * 5 + z * 5.62, w, 10, 12.2, s.navy, u)
        s.box(q + z * 2.15, w - 0.56, 0.19, 4.3, s.nightglass, u)
        s.box(q + z * 3.94, w - 0.98, 0.31, 0.09, s.tube, u)
        s.box(q + z * 4.57, w, 0.36, 0.64, [s.pink, s.ice, s.hot, s.indigo, s.gold][j // 3 % 5], u)
        s.label("%02d" % (j + 1), q + z * 4.55 + f * 0.21, u, 0.49, s.black)
        for k in range(-3, 4):
            s.box(q + u * k * 1.19 + z * 8, 0.99, 0.24, 4.5, s.rooms[(j + k) % 5], u)
        for h in (5.24, 10.67, 11.42):
            s.box(q + z * h, w, 1.21, 0.16, s.pearl, u)
        s.box(q + z * 11.85 - f * 4, w, 14, 0.32, s.steel, u)
        for d in (-1, 1):
            c = q + u * d * 3.6 + f * 0.8
            s.box(c + z * 0.86, 1.05, 1.22, 1.73, s.slate, u)
            for k in range(6):
                s.box(c + z * (0.45 + k * 0.18) + f * 0.62, 0.86, 0.04, 0.06, s.chrome, u)
    s.flush("Paddock club and pit wall")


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


def seat_plants(s):
    surface = ground_index([s.bpy.data.objects["Landform"]])
    for ob in list(s.scene.objects):
        if ob.data not in (s.Palm, s.Shrub):
            continue
        p = ob.location
        if s.nearest(p)[1] < 8.4 or s.pit_tree.find((p.x, p.y, 0))[2] < 4.1:
            s.bpy.data.objects.remove(ob, do_unlink=True)
        else:
            p.z = floor_at(surface, p.x, p.y) - 0.08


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
