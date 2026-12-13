"""Monaco race-weekend dressing for the full native bake, in Blender metres."""

from collections import defaultdict
from math import atan2, cos, pi, sin
from random import Random
import json

from circuit import catch_fence, corridor


class Riviera:
    def __init__(self, site):
        self.s = site
        self.rng = Random(590)
        self.extras = defaultdict(list)
        self.road = corridor(site.line)
        self.canvas = [
            site.ivory,
            site.white,
            site.red,
            site.terracotta,
            site.blue,
            site.teal,
        ]
        self.guests = [
            "tourist-with-camera",
            "realistic-young-woman",
            "middle-aged-man",
            "woman-in-casual-clothes",
            "man-in-casual-clothes",
        ]

    def clear(self, p, distance=5.7):
        for tree, d in ((self.road, distance), (self.s.pit_tree, 3.7)):
            if tree.find((p.x, p.y, 0))[2] < d:
                return False
        return True

    def place(self, name, p, scale=1, angle=None):
        a = self.rng.uniform(0, 2 * pi) if angle is None else angle
        c, t = scale * cos(a), scale * sin(a)
        # Same column order as extract.pose, including the change of up axis.
        self.extras[name].append(
            [[c, 0, -t], [-t, 0, -c], [0, scale, 0], [p.x, p.z, -p.y]]
        )

    def guest(self, p, face, marshal=False):
        if not self.clear(p, 5.35):
            return
        kind = "engineer-in-hard-hat" if marshal else self.rng.choice(self.guests)
        self.place(
            kind,
            p,
            self.rng.uniform(0.87, 1.02),
            atan2(face.x, -face.y) + self.rng.uniform(-0.38, 0.38),
        )

    def plantings(self):
        s = self.s
        for ob in list(s.scene.objects):
            if ob.data == s.Pine:
                self.place(
                    "island_tree_01",
                    ob.location,
                    ob.scale.z * 1.65,
                    ob.rotation_euler.z,
                )
            elif ob.data == s.Shrub:
                self.place(
                    "shrub_02", ob.location, ob.scale.z * 1.35, ob.rotation_euler.z
                )
            else:
                continue
            s.bpy.data.objects.remove(ob, do_unlink=True)
        for a, b, side in [
            (225, 650, 1),
            (745, 818, -1),
            (884, 1050, 1),
            (1302, 1404, 1),
            (1850, 1995, 1),
            (2114, 2300, 1),
            (3000, 3190, -1),
        ]:
            for i in range(a, b, 9):
                u = s.heading(i)
                p = s.at(i, side * 6.6, 0.32)
                if not self.clear(p, 6.0):
                    continue
                s.box(p, 3.75, 0.92, 0.75, s.stone, u)
                s.box(p + s.Z * 0.39, 3.84, 1, 0.11, s.plaster, u)
                for j in range(6):
                    q = p + s.Z * 0.43 + u * (j - 2.5) * 0.58
                    self.place("shrub_03", q, self.rng.uniform(1.6, 2.5))
                    self.place("flower_gazania", q + s.Z * 0.4, 1.45)
        s.flush("Stone planters")

    def trackside(self):
        s = self.s
        z = s.Z
        s.group("13   /   Course furniture")
        for side in [-1, 1]:
            for i in range(s.N):
                if (side == 1 and (i > 3235 or i < 217 or 2886 < i < 2914)) or (
                    side < 0 and 1155 < i < 1263
                ):
                    continue
                u = s.heading(i)
                if i % 3 == 0:
                    p = s.at(i, side * 5.34)
                    s.box(p + z * 0.51, 0.155, 0.21, 1.09, s.steel, u)
                    for h in (0.17, 0.49, 0.8):
                        v = p + z * h - s.left(u) * (-side * 0.118)
                        s.box(v, 0.075, 0.041, 0.074, s.iron, u)
                if 1445 <= i < 1826:
                    continue
                if i % 12 == 0:
                    p = s.at(i, side * 5.4, 1.14)
                    s.rod(p, s.at(i + 3, side * 5.4, 3.31), 0.029, s.iron, 4)
                if i % 6 == 0 and not (1110 < i < 1390):
                    s.strip(i, i + 1, side * 5.23, side * 5.23, 0.84, 0.91, s.white)
                if i % 110 == 0 and not (1100 < i < 1420):
                    p = s.at(i, side * 6.65)
                    if not self.clear(p):
                        continue
                    # Roof, platform, numbered post and equipment case.
                    s.box(p, 3.8, 1.95, 0.27, s.steel, u)
                    s.box(p + z * 2.75, 3.83, 2, 0.12, s.white, u)
                    s.box(p + z * 2.61, 3.84, 2.01, 0.18, s.red, u)
                    for x in [-1.72, 1.72]:
                        s.rod(p + u * x, p + u * x + z * 2.7, 0.053, s.iron)
                    s.box(p + u * 1.32 + z * 0.48, 0.51, 0.6, 0.76, s.red, u)
                    s.label(
                        "P %02d" % (1 + i // 110),
                        p + z * 2.34 + s.left(u) * side * 0.98,
                        -side * u,
                        0.43,
                    )
                    for x in [-1.05, 0.1]:
                        self.guest(p + u * x + z * 0.14, s.left(u) * side, True)
                if i % 400 == 399:
                    s.flush("Rail fixings")
        s.flush("Post fittings")
        # A woven, perforated material is applied over these ribbons in Godot.
        def opening(i, side):
            return (
                1445 <= i < 1826
                or 1110 < i < 1390
                or (side == 1 and (i > 3235 or i < 217 or 2886 < i < 2914))
            )

        catch_fence(s, 5.37, opening, (1.02, 3.34, 3.78, 0.4))
        for a, b, side in s.turns:
            if a == 1183:
                continue
            for i in range(a, b):
                for x, y, h, k in [
                    (3.99, 4.22, 0.019, 0.057),
                    (4.22, 4.71, 0.057, 0.095),
                    (4.71, 5.31, 0.095, 0.137),
                ]:
                    s.strip(
                        i,
                        i + 1,
                        x * side,
                        y * side,
                        h,
                        k,
                        s.red if (i - a) % 4 < 2 else s.white,
                    )
                if i % 4 == 0:
                    s.box(
                        s.at(i, 4.82 * side, 0.112),
                        0.16,
                        0.21,
                        0.011,
                        s.steel,
                        s.heading(i),
                    )
        s.flush("Kerb blocks")
        for i in (148, 692, 846, 1060, 1350, 2032, 2325, 2456, 2659, 2820, 2940):
            for m in [50, 100]:
                j = i - m
                if 1445 <= j <= 1826:
                    continue
                side = -1 if i in (148, 846, 1060, 1350, 2820, 2940) else 1
                u = s.heading(j)
                p = s.at(j, side * 5.28, 2.45)
                s.box(p, 0.14, 1.16, 0.7, s.white, u)
                s.label(str(m), p - u * 0.08, -s.left(u), 0.51, s.black)
        for i in [
            146,
            274,
            638,
            920,
            981,
            1060,
            1320,
            1392,
            1990,
            2190,
            2310,
            2730,
            2985,
            3090,
        ]:
            for j in range(-8, 9):
                s.box(
                    s.at(i, 0.54 * j, 0.012), 2.15, 0.26, 0.006, s.white, s.heading(i)
                )
        s.flush("Distance panels and crossings")

    def palace(self, a, b, casino):
        s = self.s
        u = s.unit(b - a)
        f = -s.left(u)
        z = s.Z

        def p(x, y, h):
            return (a + b) * 0.5 + u * x + f * y + z * h

        # The projecting glazed marquise rests on paired cast-iron columns.
        for i in range(6):
            s.box(
                p(0, 4.65 - i * 0.43, 0.06 + i * 0.11),
                18.5 - i * 0.43,
                1.36,
                0.16,
                s.plaster,
                u,
            )
        for i in range(-3, 4):
            s.box(p(i * 2.2, 1.48, 2.49), 2.17, 0.32, 3.84, s.glass, u)
            for x in (-1, 0, 1):
                s.box(p(i * 2.2 + x * 1.04, 1.69, 2.49), 0.085, 0.1, 3.84, s.bronze, u)
        for i in [-8, -4, 4, 8]:
            for j in [-0.21, 0.21]:
                c = p(i + j, 4, 0)
                s.rod(c, c + z * 4.82, 0.115, s.iron, 10, 0.07)
                for h in [0.49, 0.77, 3.72, 4.31]:
                    s.rod(c + z * h, c + z * (h + 0.17), 0.16, s.bronze)
                s.rod(c + z * 3.69, c + z * 4.6 + u * j * 5, 0.051, s.teal)
        for i in range(-14, 15):
            s.rod(p(i * 0.65, 1.5, 5.87), p(i * 0.65, 4.64, 5.43), 0.049, s.teal)
        for h in (4.34, 5.39):
            s.box(p(0, 4.61, h), 19.3, 0.16, 0.092, s.bronze, u)
        for x in (-13, 13):
            for h in [8.5, 12.75, 17]:
                s.box(p(x, 1.52, h), 6.55, 1.25, 0.31, s.plaster, u)
                for j in range(-12, 13):
                    c = p(x + j * 0.26, 2.09, h + 0.13)
                    s.rod(c, c + z * 0.88, 0.054, s.white, 6, 0.095)
                s.box(p(x, 2.09, h + 1.08), 6.55, 0.18, 0.15, s.plaster, u)
        if not casino:
            for k in [-6, -5, -4, -3, 3, 4, 5, 6]:
                for j in range(9):
                    x = k * 4.6 + (j - 4) * 0.44
                    mat = s.white if j % 2 == 0 else s.stucco[3]
                    s.poly(
                        [
                            p(x + dx, y, h)
                            for dx, y, h in [
                                (0, 1, 3.95),
                                (0.44, 1, 3.95),
                                (0.44, 3, 3.16),
                                (0, 3, 3.16),
                            ]
                        ],
                        mat,
                    )
                    s.box(p(x + 0.22, 3, 3.02), 0.44, 0.08, 0.28, mat, u)
            s.flush("Hôtel de Paris marquise")
            s.flags([p(x, 2.1, 15.95) for x in [-13, 13]], "Hôtel standards", 2.2)
            return
        # Clock pediment, roundels, fluted pilasters and copper lanterns.
        s.box(p(0, 1.6, 12), 15, 2, 12.4, s.ivory, u)
        for i in range(-2, 3):
            x = i * 2.7
            s.box(p(x, 2.64, 10.6), 1.89, 0.09, 6.32, s.glass, u)
            for j in [-1, 0, 1]:
                s.box(p(x + j * 0.92, 2.74, 10.6), 0.08, 0.1, 6.37, s.bronze, u)
            for j in range(12):

                def arch(t):
                    return p(x + 1.13 * cos(t), 2.81, 13.43 + 1.62 * sin(t))

                s.rod(arch(j * pi / 12), arch((j + 1) * pi / 12), 0.16, s.white)
        for side in [-1, 1]:
            s.rod(p(0, 3.12, 21), p(side * 8.6, 3.12, 16.59), 0.27, s.plaster)
            s.poly(
                [p(0, 2.62, 21), p(side * 8.6, 2.62, 16.59), p(0, 2.62, 16.59)], s.ivory
            )
            x = side * 10
            s.box(p(x, 0.74, 14), 4.66, 4.7, 17.3, s.plaster, u)
            for h in [7.3, 13, 17, 20.8, 22.6]:
                s.box(p(x, 0.74, h), 5, 5, 0.29, s.ivory, u)
            for h in [10.2, 14.9, 18.9]:
                s.rod(p(x, 3, h), p(x, 3.28, h), 1.32, s.bronze, 24)
                s.rod(p(x, 3.25, h), p(x, 3.31, h), 1.08, s.glass, 24)
            for j in [-1, 1]:
                c = p(x + j * 1.81, 3.2, 5.5)
                s.rod(c, c + z * 15.44, 0.24, s.ivory, 10, 0.19)
            s.cupola(p(x, 0.74, 22.7), 2.61, s.teal)
            s.rod(p(side * 5, 2.7, 17.9), p(side * 4, 2.7, 21), 0.71, s.teal, 8, 0.24)
            s.rod(p(side * 4, 2.7, 21), p(side * 4, 2.7, 22), 0.41, s.bronze, 8, 0.07)
        for y, r, mat in [
            (3.41, 2.26, s.ivory),
            (3.65, 1.87, s.bronze),
            (3.74, 1.64, s.white),
        ]:
            s.rod(p(0, y - 0.27, 18.8), p(0, y, 18.8), r, mat, 40)
        for j in range(12):
            v = u * sin(pi * j / 6) + z * cos(pi * j / 6)
            c = p(0, 3.8, 18.8)
            s.rod(c + v * 1.26, c + v * 1.54, 0.06, s.iron)
        for x, h in [(-0.84, 0.41), (1.04, 0.76)]:
            s.rod(c, c + u * x + z * h, 0.077, s.iron)
        s.flush("Place du Casino clock and lanterns")

    def uplands(self):
        s = self.s
        z = s.Z
        s.group("14   /   Place du Casino")
        self.palace(s.pt(-21, 26, 41), s.pt(-12, -43, 41), False)
        self.palace(s.pt(89, -27, 41), s.pt(27, -25, 41), True)
        # A curved colonnade, café tables and ribbed green canopy.
        c = s.pt(59, -68, 40)
        s.rod(c - z * 6, c + z * 10, 9.3, s.ivory, 32)
        s.cupola(c + z * 10, 9.6, s.teal)
        for j in range(32):
            v = s.az(j * pi / 16)
            u = s.left(v)
            p = c + v * 9.29
            for h in [2.1, 7.1]:
                s.box(p + z * h, 1.66, 0.26, 3.84, s.glass, u)
                s.box(p + z * h + u * 0.85, 0.16, 0.38, 4.52, s.bronze, u)
            s.box(c + v * 10.5 + z * 4.29, 2.35, 3.1, 0.33, s.plaster, u)
            s.rod(c + v * 11.84 - z * 1.5, c + v * 11.84 + z * 4.3, 0.11, s.teal)
            if j % 2 == 0:
                q = c + v * 10.4
                s.rod(q, q + z * 0.87, 0.07, s.iron)
                s.rod(q + z * 0.84, q + z * 0.93, 0.56, s.white, 16)
                self.guest(q + u * 0.76, v)
        s.flush("Café rotunda")
        # Stepped roadside retaining walls, lanterns and shop fronts on the descent.
        for a, b, side in [
            (241, 355, -1),
            (682, 764, -1),
            (941, 1057, 1),
            (1302, 1418, 1),
            (1840, 2000, 1),
        ]:
            for i in range(a, b, 12):
                p = s.at(i, side * 8.04)
                u = -s.heading(i) * side
                f = -s.left(u)
                if not all(self.clear(p + u * x, 6.32) for x in (-6, 0, 6)):
                    continue
                if a in (941, 1302):
                    s.box(p + z * 1.75, 11.9, 1, 6.35, s.stucco[i % 8], u)
                    for j in (-4, 0, 4):
                        q = p + u * j
                        s.box(q + f * 0.55 + z * 1.7, 3.56, 0.12, 3.56, s.glass, u)
                        s.box(
                            q + f * 1.17 + z * 3.5,
                            3.88,
                            1.58,
                            0.23,
                            self.canvas[i % 6],
                            u,
                        )
                        for k in [-1, 1]:
                            s.box(
                                q + f * 0.65 + u * k * 1.74 + z * 1.7,
                                0.26,
                                0.12,
                                3.56,
                                s.teal,
                                u,
                            )
                        self.guest(q + f * 1.32, f)
                else:
                    s.box(p - z * 1.92, 12.1, 0.67, 5.5, s.stone, u)
                    s.box(p + z * 0.89, 12.1, 0.89, 0.18, s.ivory, u)
                    for k in range(12):
                        q = p + u * (k - 5.5)
                        s.box(q + z * 1.42, 0.05, 0.05, 1, s.iron, u)
                    s.box(p + z * 1.93, 12, 0.09, 0.09, s.iron, u)
                q = p + f * 0.96 + u * 4.6
                s.rod(q - z * 0.35, q + z * 4.15, 0.11, s.iron, 8, 0.065)
                s.rod(q + z * 4.15, q + z * 4.69, 0.15, s.lamp, 6, 0.28)
                s.rod(q + z * 4.69, q + z * 4.97, 0.34, s.iron, 6, 0.035)
        s.flush("Middle corniches")
        p = s.pt(-470, 265.65, 10.2)
        for y, r, mat in [(0, 1.62, s.plaster), (0.17, 1.29, s.blue)]:
            s.rod(p - s.Y * y, p - s.Y * (y + 0.27), r, mat, 24)
        for j in range(12):
            q = p - s.Y * 0.45
            s.rod(
                q,
                q + (s.X * cos(j * pi / 6) + z * sin(j * pi / 6)) * 1.3,
                0.059,
                s.bronze,
            )
        for j in range(8):
            v = s.az((j + 0.5) * pi / 4)
            s.box(s.pt(-477, 265, 19) + v * 2.56, 1.23, 0.16, 2.04, s.glass, s.left(v))
        s.flush("Sainte Dévote belfry")

    def gallery(self):
        s = self.s
        z = s.Z
        s.group("15   /   Tunnel Louis II")
        for i in range(1445, 1826):
            u = s.heading(i)
            for side in [-1, 1]:
                s.strip(i, i + 1, side * 3.98, side * 3.53, 5.72, 5.72, s.iron)
                s.strip(i, i + 1, side * 3.62, side * 3.56, 5.68, 5.68, s.terracotta)
                if side < 0 and i <= 1610:
                    continue
                for h, t, m in [
                    (1, 0.44, s.slate),
                    (1.48, 0.12, s.azure),
                    (4.43, 0.147, s.iron),
                    (4.76, 0.062, s.terracotta),
                ]:
                    s.strip(i, i + 1, side * 6.19, side * 6.19, h, h + t, m)
                if i % 22 == 0:
                    c = s.at(i, side * 6.05, 2.6)
                    s.box(c, 1.45, 0.28, 2.16, s.iron, u)
                    s.box(c, 1.2, 0.37, 1.94, s.red, u)
                    s.box(c + z * 0.11, 1, 0.42, 0.9, s.glass, u)
                    s.box(c + z * 1.54, 1.16, 0.42, 0.57, s.green, u)
                    s.label(
                        "EXIT",
                        c + z * 1.55 + s.left(u) * side * 0.23,
                        -u * side,
                        0.34,
                        s.lamp,
                    )
            if i % 6 == 0:
                s.box(s.at(i, 0, 5.81), 0.23, 9.5, 0.13, s.slate, u)
            if i in (1493, 1604, 1690, 1791):
                for side in [-1, 1]:
                    c = s.at(i, side * 1.13, 5.13)
                    s.rod(c - u * 2, c + u * 2, 0.615, s.steel, 20)
                    for d in (-1, 1):
                        q = c + u * d * 2.03
                        s.rod(q, q + u * d * 0.08, 0.548, s.black, 20)
                        for k in range(8):
                            v = s.left(u) * cos(k * pi / 4) + z * sin(k * pi / 4)
                            s.rod(
                                q + u * d * 0.099,
                                q + u * d * 0.099 + v * 0.49,
                                0.056,
                                s.steel,
                            )
        s.flush("Middle gallery fittings")

    def waterfront(self):
        s = self.s
        z = s.Z
        s.group("16   /   Port Hercule")
        for i in range(2054, 2300, 18):
            u = s.heading(i)
            p = s.at(i, -7.24)
            if not self.clear(p):
                continue
            for j in range(-3, 4):
                self.guest(p + u * (j + self.rng.random() * 0.55), -s.left(u))
            s.rod(p, p + z * 5, 0.085, s.white)
            s.rod(p + z * 4.24, p + z * 5 + u * 2, 0.06, s.chrome)
            s.box(p + z * 5 + u, 2, 0.22, 0.18, s.iron, u)
            s.rod(p + z * 4.83 + u * 1.8, p + z * 5 + u * 1.8, 0.23, s.white)
        for i, side, rows, length in s.tribunes:
            u = s.heading(i)
            v = -s.left(u) * side
            p = s.at(i, side * (19 if i == 120 else 9))
            s.box(p - v * 0.46 + z * 1.3, length, 0.11, 0.84, s.red, u)
            for d in (-1, 1):
                q = p + u * d * (length / 2 + 0.66)
                for k in range(rows):
                    c = q + v * (k * 0.86) + z * (1.51 + k * 0.49)
                    s.box(c, 1.22, 0.86, 0.52, s.steel, u)
                    s.box(c + z * 0.26, 1.22, 0.86, 0.06, s.yellow, u)
                    s.rod(c + u * d * 0.55, c + u * d * 0.55 + z * 1.33, 0.04, s.chrome)
                c = q + u * d * 0.55 + z * 2.84
                s.rod(c, c + (v * 0.86 + z * 0.49) * (rows - 1), 0.05, s.chrome)
        s.flush("Middle tribune access")
        for i in range(9):
            p = s.pt(-424 + i * 2.5, 511.4, 0.47)
            for j in range(100):
                s.box(
                    p - s.Y * j * 0.494,
                    0.084,
                    0.45,
                    0.117,
                    s.red if j < 10 or j > 89 else s.white,
                )
            if i < 8:
                q = p + s.X * 1.25 + s.Y * 1.2
                s.box(q, 0.52, 0.52, 0.74, s.white)
                s.box(q + z * 0.46, 0.71, 0.7, 0.18, s.azure)
        for side in [-1, 1]:
            c = s.pt(-414 + side * 11.72, 536, 0.43)
            s.box(c, 0.72, 52, 0.15, s.white)
            for j in [-21, 21]:
                for k in [-0.29, 0.29]:
                    q = c + s.Y * (j + k)
                    s.rod(q, q + z * 0.85, 0.049, s.chrome)
                    s.rod(
                        q + z * 0.85, q + z * 0.85 - s.X * side * 0.97, 0.049, s.chrome
                    )
                    s.rod(
                        q + z * 0.85 - s.X * side * 0.97,
                        q - s.X * side * 0.97,
                        0.049,
                        s.chrome,
                    )
        s.flush("Middle Stade Nautique")
        c = s.pt(-331.5, 754.5, 7.61)
        corners = [
            c + s.X * x + s.Y * y
            for x, y in [(-12, -5.3), (12, -5.3), (12, 5.3), (-12, 5.3)]
        ]
        s.solid(corners, [c + z * 2.14 + (p - c) * 0.46 for p in corners], s.terracotta)
        for a, b in s.ring(corners):
            u = s.unit(b - a)
            f = -s.left(u)
            l = (b - a).length
            q = (a + b) * 0.5
            for h, r, w, m in [
                (-0.06, 0.1, 0.52, s.white),
                (-0.65, 0.2, 0.55, s.red),
                (-4.09, 0.7, 1.4, s.white),
                (-3.5, 1.25, 0.82, s.red),
            ]:
                s.box(q + f * r + z * h, l + w, w, 0.39, m, u)
            for j in range(int(l)):
                p = a + u * (j + 0.5)
                s.rod(p + f * 1.35 - z * 4.1, p + f * 1.35 - z * 2.75, 0.037, s.chrome)
                if j % 2 == 0:
                    self.guest(p + f * 0.81 - z * 3.89, f)
            s.box(q + f * 1.35 - z * 2.75, l, 0.1, 0.1, s.chrome, u)
        s.flush("La Rascasse terrace")

    def parasol(self, c, r, cloth):
        s = self.s
        z = s.Z
        top = c + z * 2.91
        s.rod(c, top, 0.044, s.bronze)
        s.rod(c, c + z * 0.17, 0.31, s.plaster)
        for i in range(12):
            a, b = [top + s.az(k * pi / 6) * r - z * 0.57 for k in [i, i + 1]]
            fabric = s.white if i % 2 else cloth
            s.poly([top, a, b], fabric)
            s.poly([a, b, b - z * 0.16, a - z * 0.16], fabric)
            s.rod(top, a, 0.019, s.ivory, 4)

    def decks(self):
        s = self.s
        z = s.Z
        # Grade the restaurant forecourt separately from the hillside.
        s.box(s.pt(-329, 760, 0.73), 34, 25, 0.42, s.ground)
        for x in [-341, -335, -329, -323, -317]:
            p = s.pt(x, 765, 0.95)
            self.parasol(p, 2.56, s.red)
            for k in range(3):
                q = p + s.az(2 * k * pi / 3) * 1.52
                s.rod(q, q + z * 0.98, 0.057, s.iron)
                s.rod(q + z * 0.98, q + z * 1.04, 0.47, s.cedar, 12)
                self.guest(q + s.X * 0.78, -s.Y)
            for k in range(5):
                self.guest(
                    p + s.X * (k - 2) * 1.02 - s.Y * (4.5 + self.rng.random()), -s.Y
                )
            s.box(p - s.Y * 6 + z * 0.28, 5.84, 1, 0.59, s.white)
            for k in range(7):
                self.place(
                    "shrub_03", p - s.Y * 6 + z * 0.56 + s.X * (k - 3) * 0.8, 2.5
                )
        s.label("L A   R A S C A S S E", s.pt(-331.5, 760.06, 6.96), s.X, 0.66, s.white)
        for x in [-345, -313]:
            q = s.pt(x, 764, 0.95)
            s.rod(q, q + z * 5, 0.064, s.chrome)
            s.rod(q + z * 5, q + z * 5.42, 0.31, s.lamp, 10, 0.16)
        s.flush("Middle restaurant garden")
        # Deck chairs, diving platform and railings around the 50 m pool.
        for i in range(4):
            q = s.pt(-400.34, 528 + 8.6 * i, 0.43)
            self.parasol(q, 1.48, s.azure)
            for d in (-1, 1):
                for k in range(2):
                    c = q + s.Y * d * (1.34 + 1.21 * k) + z * 0.34
                    s.box(c, 2.07, 0.78, 0.18, s.white)
                    s.box(c + z * 0.115, 1.95, 0.68, 0.079, s.azure)
                    s.box(c + s.X * 0.74 + z * 0.27, 0.47, 0.68, 0.19, s.ivory)
                    for side in [-1, 1]:
                        s.box(c + s.X * side * 0.71 - z * 0.19, 0.14, 0.7, 0.4, s.steel)
        q = s.pt(-414, 563, 0.38)
        for d in [-1, 1]:
            s.box(q + s.X * d * 1.42 + z * 2.2, 0.39, 1.31, 4.4, s.white)
        for i in [0, 1]:
            c = q + z * (2.24 + i * 2.17)
            s.box(c, 3.58, 2.46, 0.24, s.white)
            s.box(c + s.Y * 2.05 + z * 0.22, 1.04, 3.72, 0.19, s.azure)
            for d in [-1, 1]:
                s.box(c + s.X * d * 1.56 + z * 0.98, 0.08, 2.46, 0.08, s.chrome)
                for k in range(-3, 4):
                    s.box(
                        c + s.X * d * 1.56 + s.Y * 0.39 * k + z * 0.49,
                        0.055,
                        0.055,
                        0.98,
                        s.chrome,
                    )
        for x in range(-425, -404):
            self.guest(s.pt(x, 506, 0.56), s.X)
        s.flush("Middle pool deck")
        # The seaward lip of Portier, guard rails and lamp standards.
        for i in range(1320, 1445):
            s.strip(i, i + 1, -5.36, -9.12, -0.09, -0.09, s.ground)
            s.strip(i, i + 1, -9.12, -9.12, -9, 0.52, s.stone)
            if i % 2 == 0:
                q = s.at(i, -8.98, 0.52)
                s.rod(q, q + z * 0.76, 0.05, s.steel)
                s.rod(q + z * 0.76, s.at(i + 2, -8.98, 1.28), 0.048, s.chrome)
            if i % 4 == 0:
                self.guest(s.at(i, -6.54), -s.left(s.heading(i)))
        s.flush("Middle Portier promenade")

    def pits(self):
        s = self.s
        z = s.Z
        # Looking out from the garages, the entry and the Red Bull end
        # are to the left. Stationing here runs in the opposite direction.
        trim = [s.blue, s.teal, s.red, s.yellow, s.green, s.azure, s.blue, s.slate, s.green, s.white]
        for j, y in enumerate(range(523, 691, 8)):
            k = min(range(len(s.pit)), key=lambda i: abs(s.pit[i].y + y))
            u = s.unit(s.pit[k + 2] - s.pit[k - 2])
            f = -s.left(u)
            c = s.pit_edge(k, -12.5) + f * 4.93
            team = (20 - j) // 2
            paint = trim[team] if j else s.steel
            name = f"team{team}" if j else "circuit"
            sign = c + f * .83 + z * 4.27
            s.box(sign, 7.42, .16, 1.03, s.iron, u)
            s.graphics.panel(sign + f * .091, u, 7.27, .95, name)
            s.box(sign + z * .55, 7.6, .22, .086, paint, u)
            s.box(sign - f * 5.22 + z * 4.72, 7.98, 9.34, .39, s.white, u)
            for h in (9.63, 10.13):
                s.box(c + z * h, 8, .08, .07, s.chrome, u)
            for t in (-3.12, -1.41, .31, 2.39, 3.56):
                self.guest(c - f * .72 + z * 9.195 + u * t, f)
                s.rod(c + z * 9.14 + u * t, c + z * 10.17 + u * t, .07, s.steel, 5)
            for d in (-1, 1):
                for t in (.15, .71, 1.28, 1.84):
                    q = c + f * t + u * d * 3.53 + z * 3.46
                    s.rod(q, c + f * t - d * u * 3.53 + z * 3.46, .048, s.steel, 5)
                q = c + f * 2.26 + u * d * 3.52
                s.rod(q + z * 3.53, c + u * d * 3.52 + z * 4.12, .09, s.chrome, 6)
                s.box(q + z * 3.31, .41, .45, .44, paint, u)
                s.rod(q + z * 3.31, q + z * 1.08 + f * .25, .047, s.black, 6)
            s.box(c + z * 3.69 + f * 0.37, 6.91, 0.6, 0.1, s.lamp, u)
            s.label("%02d" % (21 - j), c + f * 0.99 + u * 3.17 + z * 4.3, u, .37, s.white)
            s.box(c + z * 8.59 - f * 1.91, 7.25, 3.8, 1.07, s.ivory, u)
            for x in [-3.22, -1.63, 0, 1.63, 3.22]:
                s.box(c + u * x + z * 6.33, 0.075, 0.17, 2.37, s.white, u)
            for d in [-1, 1]:
                p = c + u * d * 2.8 + f * 0.74
                s.box(p + z * 0.8, 1.12, 0.88, 1.64, paint, u)
                for i in range(6):
                    s.box(
                        p + z * (i * 0.19 + 0.4) + f * 0.46,
                        0.8,
                        0.04,
                        0.067,
                        s.chrome,
                        u,
                    )
                self.guest(p + f * 0.93 - u * d, f, True)
            for k in range(4):
                p = c + u * 3.16 + f * 2.24 + z * (k * 0.34)
                s.rod(p, p + z * 0.33, 0.365, s.black, 16)
                s.rod(p + z * 0.04, p + z * 0.063, 0.371, paint, 16)
        s.flush("Middle garage crews")
        # Leave the footbridge at its own location and suspend the actual
        # signal bridge in front of the pole box, clear of the service road.
        i = 3257
        u = s.heading(i)
        f = -s.left(u)
        for d in (-5.97, 13.54):
            p = s.at(i, d)
            s.box(p + z * 2.55, .83, .71, 7.19, s.iron, u)
            for j in range(4):
                s.box(p + z * (1.12 * j + 1.87), .96, .81, .11, s.white, u)
        p = s.at(i, 3.785, 6.65)
        s.box(p, 1.56, 20.44, 1.24, s.iron, u)
        s.graphics.panel(p - u * .79, f, 20.4, 1.21, "time", 4)
        s.graphics.panel(p + u * .79, -f, 20.4, 1.21, "event", 4)
        for j in range(-2, 3):
            a = s.at(i, .74 * j, 5.63) - u * .98
            s.rod(a - u * 1.13, a + z * .58, .066, s.steel)
            s.rod(a - u * 1.13, a + u * 1.55 + z * .64, .066, s.steel)
        q = s.at(i, 0, 5.2) - u * 2.1
        s.box(q, 3.85, 0.34, 1.31, s.black, -s.left(u))
        for j in range(-2, 3):
            for k in [-0.29, 0.29]:
                c = q + s.left(u) * j * 0.74 + z * k
                s.rod(c - u * 0.18, c - u * 0.33, 0.25, s.iron, 16)
                s.rod(c - u * 0.33, c - u * 0.35, 0.2, s.bark, 16)
        s.flush("Starting gantry")

    def build(self, dest):
        self.trackside()
        self.plantings()
        self.uplands()
        self.gallery()
        self.waterfront()
        self.pits()
        self.decks()
        from corniche import Corniche
        Corniche(self.s, self).build()
        self.s.harbour.promenade(self.s, self)
        (dest / "placements.json").write_text(json.dumps(self.extras))
