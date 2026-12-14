"""Three animated Strip landmarks. East, south and height in local metres."""

from math import cos, pi, sin, tau

import studio as s
from trackside import Z, footing

BRONZE = s.mat("Anodised bronze", "7a6146", 0.31, 0.66)
STEEL = s.mat("Brushed nickel", "aab2be", 0.37, 0.55)
CYAN = s.neon("Spectrum · ice blue", "0a96ef", 1.87)
GOLD = s.neon("Spectrum · bulbs", "ffc65d", 1.82)
PINK = s.neon("Spectrum · fuchsia", "fd1394", 1.81)


def sphere(v):
    s.group("07a  /   Sphere · Sands Avenue")
    c = s.pt(-77, -1262, 36.2)
    radius = 79.7
    spectrum = [
        s.neon("Spectrum · ribbon " + str(i), col, 1.18)
        for i, col in enumerate(
            ["060c36", "151884", "005bd5", "079ce8", "26dcef", "eefbf0", "feb04f", "fd4838", "e31062", "6700af"]
        )
    ]

    # The shell is cut by its service plinth. Use the same azimuth and
    # elevation as the moving light bands in the real-time material.
    def skin(a, b):
        return c + radius * (s.az(a) * cos(b) + Z * sin(b))

    for i in range(96):
        b = -0.335 + i * (pi * 0.5 + 0.335) / 96
        t = -0.335 + (i + 1) * (pi * 0.5 + 0.335) / 96
        for j in range(236):
            a = j * tau / 236
            d = (j + 1) * tau / 236
            f = 0.5 + 0.33 * sin(4 * a + 5 * b + 2.4 * sin(3 * a + 6 * b)) + 0.17 * sin(10 * b - 2 * a)
            col = spectrum[min(9, int(10 * f))]
            if i % 4 == 0 and j % 5 == 0:
                col = spectrum[min(9, int(9 * f) + 1)]
            row = [skin(a, b), skin(d, b), skin(d, t)]
            if i != 95:
                row.append(skin(a, t))
            s.poly(row, col)
    s.flush("Exosphere · programmable LED skin")
    # Under the globe is an independent ring of ribs and a glazed entrance,
    # visible past the three alternating bends and the back straight.
    q = c - Z * 36.2
    feet = []
    for i in range(144):
        u = s.az(tau * i / 144)
        w = s.az(tau * (i + 1) / 144)
        foot = q + u * 73
        foot.z = v.floor(foot) - 0.13
        feet.append(foot)
        s.rod(foot, q + u * 76.4 + Z * 11, 0.25, STEEL, 5, 0.16)
        s.panel(q + u * 71 - Z * 2, q + w * 71 - Z * 2, 14, s.nightglass)
        for h, r in [(4.27, 75.2), (6.41, 76.3), (9.23, 77.1)]:
            a = q + u * r + Z * h
            b = q + w * r + Z * h
            s.rod(a, b, 0.42, s.iron, 5)
            s.rod(a + u * 0.43, b + w * 0.43, 0.084, s.pink if h < 9 else CYAN, 5)
        if i % 2 == 0:
            tip = q + u * 81 + Z * 8.34
            s.rod(foot, tip, 0.134, STEEL, 5)
            s.rod(tip, q + u * 76.4 + Z * 10.41, 0.115, s.steel, 5)
    footing(s.flush("Exosphere entry · diagonal hangers"), "Sphere ring", feet)
    for radius in (84.6, 89.9, 94.3):
        for k in range(168):
            a, b = [q + s.az(tau * j / 168) * radius for j in (k, k + 1)]
            if min(s.nearest(p)[1] for p in (a, b)) < 18:
                continue
            a.z, b.z = v.floor(a) + 0.34, v.floor(b) + 0.34
            s.panel(a - Z * 0.64, b - Z * 0.64, 0.65, s.slate)
            s.rod(a, b, 0.095, s.pink if k % 8 < 3 else CYAN, 5)
            if k % 6 == 0:
                s.rod(a, a + Z * 3.14, 0.091, STEEL, 6)
                s.rod(a + Z * 3.14, a + Z * 3.44, 0.245, s.pearl, 6)
    for i in range(12):
        s.light(
            "Sphere · coloured spill",
            c + s.az(i * tau / 12) * 84 - Z * 8,
            7160,
            24,
            (0.14, 0.19, 1.0) if i % 2 else (1.0, 0.07, 0.39),
        )
    s.flush("Entry rings below the Sphere")


def roller(v):
    s.group("07b  /   LINQ Promenade and High Roller")
    # The scan places the rim almost parallel to the boulevard. Export
    # the actual hub and axle so a seek rotates the whole assembly together.
    c = s.pt(-626.1, -865.1, 93.68)
    u = s.az(pi * 0.5 + 0.004)
    w = s.left(u)
    s.scene["wheel"] = [c.x, c.z, -c.y, w.x, w.z, -w.y]
    radius = 79.3
    footing_points = []
    for d in (-1, 1):
        for sign in (-1, 1):
            a = c + u * (d * 25.4) + w * (sign * 13.04)
            a.z = v.floor(a) - 0.14
            footing_points.append(a)
            b = c + w * (sign * 5.95)
            s.rod(a, b, 2.16, s.ivory, 10, 1.23)
            s.box(a + Z * 1.89, 6.36, 6.37, 4.12, s.stone, u)
            s.rod(a + u * d * 1.89, b + u * d * 1.03, 0.116, s.ice, 5)
    s.rod(c - w * 11, c + w * 11, 5.72, STEEL, 24)
    for side in [-1, 1]:
        for t, m in [(10.9, GOLD), (11.22, s.iron), (11.59, s.pink)]:
            s.rod(c + w * side * t, c + w * side * (t + 0.31), 6.1 if m == GOLD else 5.49, m, 32)
    footing(s.flush("High Roller · hub and support piers"), "High Roller piers", footing_points)

    def at(k, depth=0, r=radius):
        return c + (u * cos(k * tau / 112) + Z * sin(k * tau / 112)) * r + w * depth

    for i in range(112):
        col = (s.pink, CYAN, s.ice, s.indigo, s.pink, GOLD, s.hot)[(i // 8) % 7]
        a, b = at(i), at(i + 1)
        s.rod(a, b, 0.96, s.white, 9)
        for sign in (-1, 1):
            g = at(i, sign * 0.85)
            h = at(i + 1, sign * 0.85)
            s.rod(g, h, 0.29, col, 5)
            s.rod(at(i, sign * 0.4), c + w * sign * 8.6, 0.048, STEEL, 4)
            s.rod(g, at(i + 0.5, 0, radius - 1.97), 0.078, s.steel, 4)
            s.rod(h, at(i + 0.5, 0, radius - 1.97), 0.078, s.steel, 4)
        if i % 4 == 0:
            s.rod(a - w * 3.96, a + w * 3.96, 0.53, STEEL, 8)
            for t in [-3.97, 3.97]:
                s.rod(a + w * t, a + w * t + Z * 1.61, 0.34, s.white, 7)
    s.flush("WheelRim · cable pairs and outer light rail")
    for j in range(28):
        p = at(j * 4)
        for k in range(10):
            a = -1.21 + 0.246 * k
            b = a + 0.246
            for j0 in range(16):

                def shell(t, beta, p=p):
                    return p + (s.az(t) * cos(beta) + Z * sin(beta)) * 3.34

                x, y = tau * j0 / 16, tau * (j0 + 1) / 16
                s.poly([shell(x, a), shell(y, a), shell(y, b), shell(x, b)], s.nightglass)
        for t in (-1.83, 0, 1.83):
            for i in range(16):
                a, b = [
                    p + w * t + (u * cos(x * pi / 8) + Z * sin(x * pi / 8)) * (3.39 if not t else 2.85)
                    for x in (i, i + 1)
                ]
                s.rod(a, b, 0.102, s.ice if t else STEEL, 5)
        s.rod(p - Z * 3.08, p - Z * 2.07, 2.5, s.ivory, 14)
        s.rod(p + Z * 2.92, p + Z * 3.32, 1.87, s.pearl, 14)
        s.rod(p - Z * 2.46, p - Z * 2.26, 2.77, s.pink, 16)
        s.flush(f"WheelPod · cabin {j + 1}")
    # Boarding platform and ticket promenade under the level cabins.
    h = c - Z * 83.16
    for d in [-1, 1]:
        s.box(h + w * (5.41 * d) - Z * 1.68, 35.44, 4.26, 3.44, s.iron, u)
        s.box(h + w * (5.41 * d) + Z * 0.09, 35.78, 4.44, 0.186, s.pearl, u)
        for j in range(-8, 9):
            p = h + w * (7.47 * d) + u * j * 2.1
            s.rod(p, p + Z * 1.26, 0.057, STEEL, 5)
        s.rod(h + w * (7.47 * d) - u * 17 + Z * 1.26, h + w * (7.47 * d) + u * 17 + Z * 1.26, 0.094, CYAN, 6)
    for j in range(-3, 4):
        p = h + u * (j * 13) + w * 27
        top = 8.71 if abs(j) > 1 else 13.5
        s.box(p + Z * (top * 0.5 - 3.2), 12.86, 16.39, top + 6.4, s.slate, u)
        s.box(p + Z * top, 13.1, 17.1, 0.48, s.ivory, u)
        for k in range(-2, 3):
            a = p + u * k * 2.54
            s.box(a + Z * (top * 0.41) - w * 8.21, 2.42, 0.25, top * 0.84, s.rooms[(k + j) % 5], u)
            s.box(a + Z * (top - 0.2) - w * 8.47, 2.41, 0.19, 0.39, s.pink, u)
    s.screen(h + w * 17.97 + Z * 9.52, u, 28.09, 3.87, "HIGH ROLLER", s.ice)
    s.flush("LINQ · ticket windows and platforms")
