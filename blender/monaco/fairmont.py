"""Close-range Fairmont detailing. Receives the master builder's mesh primitives."""

from math import pi
from random import Random


def detail(site, fronts, apartments, visitors=None):
    # This seed is local. Editing hotel occupancy must not move a tree elsewhere.
    rand = Random(55)
    box, rod, poly, mat = site.box, site.rod, site.poly, site.mat
    at, az, Z, X = site.at, site.az, site.Z, site.X
    ivory, steel, iron = site.ivory, site.steel, site.iron
    white, red, navy = site.white, site.red, site.blue
    aqua = mat("Mirabeau enamel", "4382a0", 0.28, 0.24)
    coral = mat("Commissaires", "fb570c")
    greens = [
        mat("Agave " + str(k), c)
        for k, c in enumerate(["284430", "68805a", "99ad69", "426449"])
    ]
    skin = [
        mat("Terrace " + str(k), c)
        for k, c in enumerate(["e8ae85", "b77855", "774734", "f0bf98"])
    ]
    clothes = [
        navy,
        white,
        red,
        white,
        site.stucco[1],
        site.black,
        site.azure,
        site.green,
    ]

    def guest(p, u, marshal=False):
        n = -site.left(u)
        if visitors is not None:
            visitors.append([list(p), list(n), marshal])
            return
        z = Z * rand.uniform(0.92, 1.08)
        shirt = coral if marshal else rand.choice(clothes)
        face = rand.choice(skin)
        pants = coral if marshal else rand.choice([navy, iron, site.stone, white])
        photo = rand.random() < 0.39
        rod(p + z * 0.82, p + z * 1.41, 0.147, shirt, 7, 0.206)
        head = p + z * 1.61 + n * 0.06
        rod(head - z * 0.17, head + z * 0.095, 0.089, face, 8, 0.122)
        cap = white if marshal else rand.choice([site.bark, site.black, navy, red])
        rod(head + z * 0.065, head + z * 0.177, 0.143, cap, 8, 0.082)
        box(head + z * 0.06 + n * 0.137, 0.19, 0.17, 0.019, cap, u)
        box(head + n * 0.11, 0.213, 0.044, 0.05, iron, u)
        if marshal:
            rod(p + z * 1.1, p + z * 1.19, 0.18, white, 7, 0.195)
        if photo:
            box(head + n * 0.284, 0.19, 0.083, 0.12, site.black, u)
            rod(head + n * 0.31, head + n * 0.5, 0.062, iron)
        for s in (-1, 1):
            hip = p + u * (s * 0.093)
            foot = p + u * (s * 0.135) + n * rand.uniform(-0.12, 0.12)
            rod(foot + z * 0.06, hip + z * 0.87, 0.063, pants, 5, 0.095)
            box(foot + n * 0.056, 0.125, 0.255, 0.103, iron, u)
            elbow = p + u * (s * 0.267) + z * 1.085 + n * (0.18 if photo else 0.24)
            hand = (
                p
                + u * (s * 0.121)
                + n * (0.315 if photo else 0.51)
                + z * (1.6 if photo else 1.11)
            )
            rod(p + u * (s * 0.16) + z * 1.36, elbow, 0.082, shirt, 6, 0.059)
            rod(elbow, hand, 0.056, face, 6, 0.042)

    for a, b in zip(fronts[1:], fronts):
        u = site.unit(b - a)
        n = -site.left(u)
        length = (b - a).length
        count = round(length / 4.25)
        w = length / count
        for floor in range(5):
            origin = a + Z * (floor * 3.57 + 0.24)
            for j in range(count):
                c = origin + u * w * (j + 0.5)
                # Recessed sliding doors, curtains and the shadow under each slab.
                for side in (-1, 1):
                    box(
                        c + u * w * 0.36 * side + Z * 1.42 + n * 0.152,
                        rand.uniform(0.19, 0.51),
                        0.047,
                        2.62,
                        rand.choice([ivory, site.stone, site.stucco[5]]),
                        u,
                    )
                    box(
                        c + u * w * 0.29 * side + Z * 0.57 + n * 1.77,
                        0.027,
                        0.055,
                        1.1,
                        iron,
                        u,
                    )
                box(
                    c + n * 1.76 + Z * 0.37,
                    w - 0.12,
                    0.06,
                    0.66,
                    rand.choice(site.glasses[:3]),
                    u,
                )
                box(c + n * 0.19 + Z * 2.59, w * 0.77, 0.05, 0.09, iron, u)
                if floor and rand.random() < 0.39:
                    for offset in [-1, 0, 1][: rand.choice([1, 2, 3])]:
                        guest(c + u * (offset * 0.84) + n * 1.25, u)
                elif rand.random() < 0.44:
                    rod(c + n * 1.24, c + n * 1.24 + Z * 0.69, 0.046, steel)
                    rod(
                        c + n * 1.24 + Z * 0.69,
                        c + n * 1.24 + Z * 0.74,
                        0.364,
                        white,
                        10,
                    )
                    for side in (-1, 1):
                        chair = c + n * 1.13 + u * (side * 0.735)
                        box(chair + Z * 0.252, 0.42, 0.42, 0.49, ivory, u)
                        box(
                            chair + Z * 0.62 + u * (side * 0.2),
                            0.05,
                            0.42,
                            0.53,
                            white,
                            u,
                        )
        roof = (a + b) * 0.5 + Z * 19.0
        box(roof + n * 1.35, length, 0.27, 1.08, iron, u)
        for k in range(max(1, int(length / 13))):
            site.label(
                "fairmont monte carlo",
                roof
                + n * 1.505
                + u * length * ((k + 0.5) / max(1, int(length / 13)) - 0.5),
                u,
                0.825,
                white,
            )
        for k in range(int(length / 0.94)):
            if rand.random() < 0.68:
                guest(a + u * (k + 0.5) * 0.94 + Z * 18.05 + n * 0.64, u)
    site.flush("Fairmont   •   loggias and roof terrace")

    # Apartment end elevation facing the bend. Projecting blue rail panels,
    # paired windows and striped awnings set back between the columns.
    a, b, c, d = apartments
    u = site.unit(c - b)
    n = -site.left(u)
    for floor in range(10):
        for j in [-1, 1]:
            p = (b + c) * 0.5 + u * (j * 4.04) + Z * (floor * 3.08)
            box(p + n * 0.83 + Z * 0.12, 4.22, 1.8, 0.22, ivory, u)
            box(p + n * 1.68 + Z * 0.68, 4.21, 0.12, 0.86, aqua, u)
            for h in [0.32, 1.14, 1.32]:
                box(p + n * 1.762 + Z * h, 4.25, 0.078, 0.046, white, u)
            for side in [-1, 1]:
                box(
                    p + u * (side * 2.07) + n * 0.87 + Z * 1.53,
                    0.17,
                    1.79,
                    3.08,
                    site.stucco[4],
                    u,
                )
            if rand.random() < 0.31:
                guest(p + n * 1.2 + Z * 0.24, u)
            if rand.random() < 0.28:
                for k in range(14):
                    box(
                        p + n * 1.35 + u * ((k - 6.5) * 0.28) + Z * 2.49,
                        0.28,
                        1.37,
                        0.064,
                        white if k % 2 else aqua,
                        u,
                    )
    site.flush("Mirabeau   •   blue balconies")

    def rosette(p, scale):
        for k in range(19):
            angle = k * 2.399 + rand.uniform(-0.09, 0.09)
            v = az(angle)
            w = site.left(v) * scale * 0.061
            r = scale * (0.13 + 0.032 * k)
            mid = p + v * r * 0.47 + Z * scale * 0.39
            tip = p + v * r + Z * scale * (0.92 - 0.039 * k)
            ridge = mid + Z * scale * 0.063
            for s in (-1, 1):
                poly([p, mid + w * s, tip, ridge], rand.choice(greens))

    for i in range(1170, 1241):
        # Follow the steep drop between the incoming and outgoing roads.
        p = at(i, -5.46, 0.831)
        box(p, 0.023, 0.48, 0.017, site.stone, site.heading(i, 1))
        if visitors is not None:
            continue
        if i % 2 == 0:
            rosette(at(i, -6.07, 1.06), rand.uniform(0.55, 1.15))
        for j in range(6):
            v = at(i, -5.81, 1.1) + site.heading(i, 1) * rand.uniform(-0.48, 0.48)
            bud = v + Z * rand.uniform(0.035, 0.196)
            rod(v, bud, 0.026, greens[0], 4)
            flower = rand.choice([red, white, red, site.yellow])
            for petal in range(5):
                w = az(petal * 1.2566) * rand.uniform(0.071, 0.106)
                edge = site.left(w) * 0.48
                poly(
                    [
                        bud,
                        bud + w * 0.63 + edge,
                        bud + w + Z * 0.043,
                        bud + w * 0.63 - edge,
                    ],
                    flower,
                )
    for k in range(24 if visitors is None else 0):
        rosette(
            site.pt(191, -108, 19.89) + az(k * pi / 12) * 3.16, rand.uniform(0.55, 1.35)
        )
    # Paved walkway and coping stones between levels.
    a = site.pt(175, -135, 20.31)
    b = site.pt(189, -110, 19.6)
    u = site.unit(b - a)
    for k in range(46):
        p = a.lerp(b, (k + 0.5) / 46)
        for side in (-1, 1):
            box(
                p + site.left(u) * (0.49 * side),
                0.614,
                0.969,
                0.124,
                rand.choice(site.stucco[:2]),
                u,
            )
        box(p + site.left(u) * 1.12, 0.62, 0.265, 0.365, ivory, u)
    # Cut stone behind the entry garden, receding above the Armco.
    for level in range(5):
        for j in range(10):
            p = site.pt(
                164.8, -84.2 - j * 1.62 - 0.81 * (level % 2), 19.85 + level * 0.48
            )
            box(p, 0.42, 1.59, 0.47, rand.choice([site.stone, ivory, site.stucco[1]]))
    site.flush("Spélugues   •   agaves and parterre")

    for i in range(1164, 1248):
        # Vary panel joins and hardware independently of the billboard lettering.
        for h in [0.098, 1.02]:
            site.strip(i, i + 1, 5.324, 5.324, h - 0.023, h + 0.022, steel)
        if i % 2 == 0:
            u = site.heading(i, 1)
            box(at(i, 5.316, 0.55), 0.044, 0.036, 0.98, iron, u)
            for h in [0.19, 0.89]:
                rod(at(i, 5.275, h), at(i, 5.314, h), 0.034, steel, 6)
        if i in [1178, 1191, 1203, 1217, 1229]:
            v = at(i, 7.84, -0.32)
            rod(v, v + Z * 8.74, 0.146, iron, 9, 0.072)
            for s in [-1, 1]:
                joint = v + X * (s * 0.41) + Z * 9.57
                end = joint + X * (s * 0.98) + Z * 0.43
                rod(v + Z * 8.71, joint, 0.065, iron)
                rod(joint, end, 0.056, iron)
                box(end, 0.89, 0.35, 0.17, steel)
                box(end - Z * 0.1, 0.74, 0.31, 0.062, white)
        if i in [1191, 1192, 1200, 1201, 1210, 1211, 1212, 1225, 1226, 1234]:
            guest(at(i, 6.21, -0.019), -site.heading(i), True)
    site.flush("Fairmont   •   race stewards and fixtures")
    # Diagonal wire pairs clipped to each three metre inclined fence panel.
    for i in range(1164, 1248, 3):
        a, b = at(i, 5.35, 1.04), at(i + 3, 5.35, 1.04)
        length = (b - a).length
        for sign in [-1, 1]:
            for k in range(-12, int(length / 0.2) + 1):
                x0 = max(0, k * 0.2)
                x1 = min(length, k * 0.2 + 2.28)
                if x1 - x0 < 0.05:
                    continue

                def end(x):
                    z = x - k * 0.2
                    return a.lerp(b, x / length) + Z * (z if sign == 1 else 2.28 - z)

                p, q = end(x0), end(x1)
                poly([p, q, q + Z * 0.012, p + Z * 0.012], iron)
    site.flush("Fairmont   •   catch mesh")
