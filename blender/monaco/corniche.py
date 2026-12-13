"""Street elevations and skyline of the Principality in the 2024 survey frame."""

from math import cos, pi, sin
from random import Random

from artwork import canopy, textured
from circuit import floor_at, ground_index


class Corniche:
    def __init__(self, site, promenade):
        self.s = site
        self.promenade = promenade
        self.random = Random(1863)
        self.relief = ground_index([o for o in site.scene.objects if o.get("support_layer") == "terrain"])

    def foot(self, p):
        return self.s.V((p.x, p.y, floor_at(self.relief, p.x, p.y)))

    def hinterland(self):
        """Beyond the original first row of 511 mapped shells, build to
        the horizon. On steep lots take the uphill sill for the roofline
        and key the individual corners into the downhill face of the site.
        """
        s = self.s
        rng = self.random
        z = s.Z
        s.group("19   /   Beausoleil and La Condamine")
        for fid, height, points in s.data["backdrop"]:
            base = [self.foot(s.pt(*p)) for p in points]
            high = max(p.z for p in base)
            if high < 1.5 or min(p.z for p in base) < -1:
                continue
            wall = rng.choice(s.stucco + [s.white, s.plaster, s.ivory])
            cap = rng.choice(
                [s.terracotta, s.terracotta, s.cedar, s.stone] if height < 11 else [s.stone, s.plaster]
            )
            roof = high + height
            top = [s.V((p.x, p.y, roof)) for p in base]
            s.solid([p - z * 1.5 for p in base], top, wall, cap)
            eye = s.pt(-132, 242)
            dist = (eye - top[0]).length
            if dist < 1160 or height > 23:
                for a, b in s.ring(top):
                    length = (b - a).length
                    u = s.unit(b - a)
                    f = -s.left(u)
                    if length < 5.4 or f.dot(eye - a) < -12:
                        continue
                    first = a + u * 0.57 + f * 0.037
                    last = b - u * 0.57 + f * 0.037
                    for j in range(int(height / 3.15)):
                        down = z * (1 + j * 3.15)
                        rail = z * (1.33 + 0.12 * (fid % 4))
                        s.poly(
                            [first - down, last - down, last - down - rail, first - down - rail],
                            rng.choice(s.glasses),
                        )
                        if length > 12 and dist < 760:
                            s.poly(
                                [
                                    first - down - rail,
                                    last - down - rail,
                                    last - down - rail + f * 0.89,
                                    first - down - rail + f * 0.89,
                                ],
                                s.plaster,
                            )
                            s.poly(
                                [
                                    first - down - rail + f * 0.89,
                                    last - down - rail + f * 0.89,
                                    last - down - rail + f * 0.89 + z * 0.4,
                                    first - down - rail + f * 0.89 + z * 0.4,
                                ],
                                s.ivory,
                            )
            if len(s.verts) > 74000:
                s.flush("Distant districts · Alpes-Maritimes")
        s.flush("Distant districts · Alpes-Maritimes")
        for x, y in s.data["woodland"]:
            p = self.foot(s.pt(x, y))
            if p.z < 18 or p.z > 455:
                continue
            # Low-poly mixed evergreen cover on the distant wooded slopes.
            w = rng.uniform(5, 10)
            a = [p + s.az(k * pi / 3) * w for k in range(6)]
            s.solid([v - z * 3 for v in a], [p.lerp(v, 0.58) + z * w for v in a], rng.choice(s.leaf[:5]))
        s.flush("Distant districts · Bois de la Turbie")

    def pine(self, index, leaves):
        """Clustered umbrella crowns, with a flared trunk and low forks."""
        s, rng = self.s, self.random
        z = s.Z
        fork = z * rng.uniform(4.35, 5.2) + s.az(index) * 0.56
        s.rod(-z * 0.36, fork, 0.345, s.bark, 9, 0.231)
        clusters = []
        for i in range(11):
            u = s.az(2.4 * i + index)
            spread = 0.4 + i * 0.39
            branch = fork + u * spread + z * (5.84 - 0.115 * i + rng.uniform(-0.63, 0.63))
            joint = fork.lerp(branch, 0.48) + u * 0.39
            s.rod(fork, joint, 0.154, s.bark, 6, 0.104)
            s.rod(joint, branch, 0.104, s.bark, 6, 0.036)
            twig = joint.lerp(branch, 0.77) + s.left(u) * 1.27
            s.rod(joint, twig, 0.073, s.bark, 5, 0.032)
            clusters.append((twig, 0.56, u))
            clusters.append((branch, rng.uniform(0.78, 1.14), u))
        tree = canopy(s, f"PinParasol{index}", leaves, clusters, thickness=0.58)
        data = tree.data
        s.bpy.data.objects.remove(tree, do_unlink=True)
        return data

    def boulevard(self):
        s = self.s
        s.group("20   /   Pins parasols and stone terraces")
        leaves = textured(s, "Crown layers", "fairmont/canopy.png", True)
        trees = [self.pine(i, leaves) for i in range(5)]
        for a, b, step, offset in [
            (3, 98, 12, 14.1),
            (183, 226, 7, 16),
            (246, 301, 8, 7.6),
            (371, 426, 12, 8.2),
            (596, 653, 11, 9),
            (698, 751, 8, -9),
            (921, 1042, 10, 10),
            (1910, 1995, 15, -10),
            (2124, 2292, 13, -10),
            (2930, 3140, 11, -8.4),
        ]:
            for i in range(a, b, step):
                p = s.at(i, offset)
                if not self.promenade.clear(p, 7.3):
                    continue
                foot = self.foot(p)
                if foot.z < -0.4 or abs(foot.z - p.z) > 3.6:
                    continue
                tree = self.random.choice(trees)
                obj = s.bpy.data.objects.new(tree.name, tree)
                s.coll.objects.link(obj)
                obj.location = foot
                obj.rotation_euler.z = self.random.uniform(0, 2 * pi)
                w = self.random.uniform(0.83, 1.26)
                obj.scale = (w, w, self.random.uniform(0.87, 1.31))
                obj["instanced"], obj["motion"] = True, "Gum"
                obj["rest_on"], obj["support_type"] = "terrain", "pine roots"

    def arcade(self, p, u, span, rise, count, depth, mat, trim, backing=None):
        """An extruded round arch, with a separate reveal and keystone course."""
        s = self.s
        z = s.Z
        front = -s.left(u)
        for i in range(count):
            c = p + u * span * (i + 0.5)
            rad = span * 0.397
            spring = c + z * rise
            if backing:
                s.box(
                    c + z * ((rise + rad) * 0.5) - front * (depth + 0.045),
                    span * 0.999,
                    0.1,
                    rise + rad,
                    backing,
                    u,
                )
            for d in [-1, 1]:
                q = c + u * d * (span * 0.25 + rad * 0.5) - front * (depth * 0.5)
                s.box(q + z * (rise * 0.5), span * 0.5 - rad, depth, rise, mat, u)
                s.box(q + z * rise, span * 0.5 - rad + 0.23, depth + 0.19, 0.19, trim, u)
            for j in range(12):
                corners = []
                for k in [j, j + 1]:
                    a = k * pi / 12
                    q = spring + (u * cos(a) + z * sin(a)) * rad
                    top = spring + u * (0.5 * span * cos(a)) + z * (rad + 0.43)
                    corners.append((q, top))
                (a, b), (d, c) = corners
                s.solid([v - front * depth for v in [a, b, c, d]], [a, b, c, d], mat)
                s.rod(a, d, 0.092, trim, 5)

    def chapel(self):
        """Climb the Sainte-Dévote ravine, with the chapel facing the bay."""
        s, z = self.s, self.s.Z
        s.group("21   /   Sainte-Dévote")
        u = s.unit(s.pt(0.64, -0.77))
        f = -s.left(u)
        p = s.pt(-496, 217, 11.35)
        s.box(p - f * 9 - z * 2.55, 18.5, 24, 9, s.ivory, u)
        s.box(p - f * 10 + z * 6, 16.1, 20, 12, s.plaster, u)
        s.box(p - f * 10 + z * 12.8, 9.5, 21, 6.1, s.ivory, u)
        front = [p - u * 5 + z * 15, p + u * 5 + z * 15, p + z * 20]
        s.solid([q - f * 21 for q in front], front, s.plaster, s.plaster)
        s.box(p - f * 10 + z * 14, 10, 20, 0.33, s.terracotta, u)
        for k, height in [(0, 19.8), (-3.28, 17.5), (3.28, 17.5)]:
            q = p + z * height + u * k
            s.rod(q, q + z * 1.8, 0.106, s.stone, 6)
            s.rod(q - u * 0.61 + z * 1.29, q + u * 0.61 + z * 1.29, 0.085, s.stone, 6)
        for x in (-6.6, -3.15, 0, 3.15, 6.6):
            q = p + u * x + f * 0.57 + z * 1.8
            self.arcade(
                q - u * 1.38, u, 2.76, 2.96, 1, 0.44, s.ivory, s.white, s.bark if x == 0 or abs(x) > 6 else s.glass
            )
        for x in (-4.63, -1.48, 1.48, 4.63):
            q = p + u * x + f * 0.32
            s.rod(q, q + z * 9.05, 0.285, s.plaster, 9, 0.212)
            for h in (2, 8.92):
                s.box(q + z * h, 0.78, 0.8, 0.26, s.white, u)
        for h, w in [(8.91, 16.88), (9.18, 16.88), (14.88, 10.35), (15.28, 10.35)]:
            s.box(p + z * h + f * 0.36, w, 0.88, 0.18, s.white, u)
        self.arcade(p + z * 10 - u * 1.4 + f * 0.56, u, 2.8, 2.43, 1, 0.45, s.ivory, s.white, s.glass)
        for x in (-1.57, 0, 1.57):
            q = p + z * 15.57 + u * x + f * 0.36
            self.arcade(q - u * 0.73, u, 1.46, 1.15, 1, 0.36, s.plaster, s.white, s.stone)
        # The campanile is on the right in the approach from the port.
        tower = p + u * 6.55 - f * 6.4
        s.box(tower + z * 10.31, 3.74, 3.74, 24, s.ivory, u)
        for h in (17.2, 17.67, 22.33):
            s.box(tower + z * h, 4.19, 4.19, 0.23, s.white, u)
        for direction in [f, u, -f, -u]:
            q = tower + z * 17.86 + direction * 2.19
            self.arcade(
                q - s.left(direction) * 1.46, s.left(direction), 2.92, 2.8, 1, 0.28, s.plaster, s.white, s.iron
            )
        s.cupola(tower + z * 22.38, 1.98, s.plaster)
        s.rod(tower + z * 25.77 - u * 0.67, tower + z * 25.77 + u * 0.67, 0.097, s.bronze)
        q = p - f * 32 - u * 48
        self.arcade(q - z * 9, u, 23.5, 26, 4, 8.1, s.stone, s.plaster)
        s.box(q + u * 47 - f * 4 + z * 26.95, 95, 9.8, 2.06, s.ivory, u)
        for i in range(65):
            s.box(q + u * 1.47 * i + z * 28.67, 0.38, 0.39, 1.45, s.plaster, u)
        s.box(q + u * 47 + z * 29.38, 95, 0.65, 0.31, s.ivory, u)
        s.flush("Chapelle Sainte-Dévote · belfry and railway viaduct")

    def rivage(self):
        """Separate architectural bays, balconies and galleries on Avenue d'Ostende."""
        s, z = self.s, self.s.Z
        s.group("22   /   Avenue d’Ostende")
        carmine = s.mat("Villa carmine", "a6473e", grain=3)
        for a, b, h, floors, wall in [
            (195, 221, 10.8, 4, carmine),
            (222, 242, 12.05, 4, s.stucco[4]),
            (244, 262, 13.9, 7, s.stucco[2]),
            (265, 318, 14, 8, s.ivory),
            (320, 363, 18.1, 6, s.stucco[6]),
        ]:
            p, q = s.at(a, -12.32), s.at(b, -12.32)
            p.z = q.z = h
            u = s.unit(q - p)
            f = -s.left(u)
            center = (p + q) * 0.5
            width = (p - q).length
            s.block(p, q, 11, floors, wall, 3.28, True, foundation=16)
            for k in range(floors + 1):
                c = center + z * (k * 3.28)
                if a >= 265:
                    s.box(c + f * 0.81, width + 0.5, 2.73, 0.22, s.white, u)
                    for dy in (0.58, 0.71, 0.86):
                        s.box(c + f * 2.13 + z * dy, width, 0.069, 0.059, s.plaster, u)
                    if k < floors:
                        for j in range(1, round(width / 3.3)):
                            x = (j / round(width / 3.3) - 0.5) * width
                            s.box(c + u * x + f * 1.99 + z * 1.64, 0.18, 0.23, 3.23, s.stone, u)
                else:
                    for pos in (-0.264, 0.264):
                        q = c + u * pos * width
                        s.rod(q + z * 0.021, q + z * 0.242, 2.71, s.plaster, 22)
                        prev = None
                        for j in range(17):
                            v = u * cos(j * pi / 16) + f * sin(j * pi / 16)
                            post = q + v * 2.63
                            s.rod(post + z * 0.24, post + z * 1.14, 0.061, s.white, 5)
                            if prev is not None:
                                s.span(prev + z * 1.1, post + z * 1.1, 0.18, 0.17, s.plaster)
                            prev = post
            if a < 260:
                s.box(center - z * 3.4 + f * 2.67, width, 6, 6.28, s.stone, u)
                s.box(center - z * 0.33 + f * 2.68, width, 6.02, 0.52, s.leaf[0], u)
                for i in range(7):
                    self.promenade.place("shrub_02", center + u * width * (i - 3) / 7 + f * 4.64, 3.35)
        s.flush("Villas and Le Beau Rivage · rounded loggias")
        # The lower shopping gallery steps up the hill. The roof is a continuous
        # balustraded terrace; tall glazed openings give way to stone arcades.
        for a, b, bays in [
            (367, 410, 9),
            (411, 453, 8),
            (454, 487, 7),
            (488, 513, 5),
            (514, 551, 8),
            (552, 584, 6),
            (585, 622, 7),
            (623, 656, 7),
        ]:
            p, q = s.at(a, -9.5), s.at(b, -9.5)
            width = (p - q).length
            u = s.unit(q - p)
            f = -s.left(u)
            center = (p + q) * 0.5
            center.z = p.z
            step = width / bays
            high = 14.9 if a < 552 else 10.44
            s.box(center - f * 6.31 + z * (high * 0.5 - 3), width, 11.6, high + 6, s.ivory, u)
            for j in range(bays):
                c = center + u * (j + 0.5 - bays * 0.5) * step
                if a < 488:
                    s.box(c + z * 3.17 - f * 0.49, step * 0.83, 0.21, 6.94, s.glass, u)
                    s.box(c + z * 10.14 - f * 0.48, step * 0.79, 0.19, 7.12, s.glasses[(j + a) % 4], u)
                    for dz in (6.63, 9.38, 11.87, 13.56):
                        s.box(c + z * dz - f * 0.23, step * 0.89, 0.25, 0.11, s.bronze, u)
                    for d in (-1, 1):
                        s.box(c + z * 7 + u * d * step * 0.45, 0.37, 1.25, 15.48, s.plaster, u)
                else:
                    self.arcade(
                        c - u * step * 0.5 - z * 0.35,
                        u,
                        step,
                        4.69,
                        1,
                        0.61,
                        s.ivory,
                        s.white,
                        s.iron if j % 3 else s.glass,
                    )
                    s.box(c + z * 8.7 - f * 0.29, step * 0.62, 0.77, 2.4, s.glasses[j % 5], u)
                    if high > 12:
                        self.arcade(
                            c - u * step * 0.5 + z * 10.3,
                            u,
                            step,
                            2.23,
                            1,
                            0.56,
                            s.ivory,
                            s.plaster,
                            s.glasses[j % 4],
                        )
                for k in range(9):
                    post = c + u * (k - 4) * step / 9 + z * high
                    s.rod(post, post + z * 1.08, 0.101, s.plaster, 5, 0.086)
            for h in (high - 0.32, high, high + 1.11):
                s.box(center + z * h - f * 0.12, width + 0.15, 1.61, 0.28, s.plaster, u)
            for x in (-0.49, 0, 0.49):
                s.box(center + u * x * width + z * 5.83, 0.6, 0.86, 12.69, s.stone, u)
            if a < 585:
                p = center - f * 6.38 + z * (high + 0.25)
                s.block(
                    p - u * width * 0.47,
                    p + u * width * 0.47,
                    14,
                    4 if a < 488 else 3,
                    s.stucco[5],
                    3.3,
                    True,
                    foundation=1.35,
                )
            s.flush("Galerie des Princes · " + str(a))

    def rock(self):
        s, z = self.s, self.s.Z
        s.group("23   /   Le Rocher")
        # Landward courtyard and seaward bastions of the Palais Princier.
        # The angular corners and lifted tower caps read from Port Hercule.
        origin = s.pt(-551, 870, 51.83)
        u = s.unit(s.pt(0.58, -0.82))
        f = -s.left(u)
        s.box(origin - f * 32 - z * 9.7, 99, 90, 19.4, s.stone, u)
        s.box(origin - f * 32 + z * 4.8, 97, 78, 10.3, s.stucco[5], u)
        s.box(origin - f * 34 + z * 10.16, 95, 77, 0.33, s.terracotta, u)
        for d in [-1, 1]:
            q = origin - f * 32 + d * u * 41
            s.box(q + z * 11.9, 12, 74, 4.1, s.ivory, u)
            s.box(q + z * 14.05, 13, 75, 0.41, s.terracotta, u)
        s.box(origin - f * 2 + z * 8.32, 86, 14, 16.68, s.plaster, u)
        self.arcade(origin + f * 5.48 + z * 5.7 - u * 28, u, 4.67, 4.1, 12, 0.55, s.white, s.ivory, s.glasses[1])
        for j in range(14):
            q = origin + f * 5.32 + u * (j - 6.5) * 4.7
            for h in (2.43, 13.39):
                s.box(q + z * h, 1.42, 0.74, 1.94, s.glass, u)
                s.box(q + z * (h - 1), 1.81, 0.95, 0.2, s.white, u)
        for x, y, w, h in [
            (-42, 3, 9, 19),
            (-25, 4, 6.8, 17),
            (37, 2, 13, 26),
            (46, -45, 10.9, 20),
            (-43, -67, 9.6, 22),
            (14, -65, 12, 27),
        ]:
            q = origin + u * x + f * y
            s.box(q + z * (h * 0.5 - 3.51), w, w, h + 7, s.ivory, u)
            s.box(q + z * (h - 1.5), w + 0.71, w + 0.71, 0.42, s.plaster, u)
            s.box(q + z * h, w + 0.94, w + 0.94, 0.61, s.plaster, u)
            for axis in [u, -u, f, -f]:
                side = s.left(axis)
                for j in range(5):
                    v = q + axis * (w * 0.5) + side * (w / 5 * (j - 2))
                    s.box(v + z * (h + 1), w * 0.112, 0.91, 2, s.plaster, side)
                    if j % 2 == 1:
                        s.box(v + z * (h - 4.13), 0.74, 0.25, 2.3, s.iron, side)
        q = origin + f * 2.5 + u * 37 + z * 26
        s.rod(q, q + z * 14.3, 0.17, s.chrome)
        for j in range(2):
            s.box(q + u * 2.84 + z * (13.44 - 1.48 * j), 5.66, 0.12, 1.48, s.white if j else s.red, u)
        s.flush("Palais Princier · towers and court")
        # The rising Chemin des Révoires is beyond the study. Keep the
        # visible ramparts on the Rock itself, high above Quai Antoine Ier.
        rng = self.random
        trees = [s.bpy.data.meshes[f"Gum_PinParasol{j}"] for j in range(5)]
        for i in range(50):
            x = -440 + i * 9.7
            y = 822 - (x + 357) * 0.232
            p = s.pt(x, y)
            if self.promenade.clear(p, 24):
                for k in range(3):
                    foot = self.foot(p + s.pt(rng.uniform(-4.6, 4.6), rng.uniform(-11, 19)))
                    if foot.z < 9 or not self.promenade.clear(foot, 21):
                        continue
                    mesh = rng.choice(trees)
                    obj = s.bpy.data.objects.new(mesh.name, mesh)
                    s.coll.objects.link(obj)
                    obj.location = foot
                    obj.rotation_euler.z = rng.uniform(0, 2 * pi)
                    w = rng.uniform(0.69, 1.48)
                    obj.scale = (w, w, w)
                    obj["instanced"], obj["motion"] = True, "Gum"
                    obj["rest_on"], obj["support_type"] = "terrain", "pine roots"
            q = self.foot(p)
            if q.z < 9:
                continue
            u = s.unit(s.pt(-1, 0.232))
            f = -s.left(u)
            # Limestone shelves, talus, ivy and a broken curtain wall.
            for k in range(3):
                c = q + f * (k * 7.1) - z * (7.4 + k * 8.1)
                if not self.promenade.clear(c, 21):
                    continue
                for j in range(5):
                    v = c + u * (j * 2.1 - 4.2) + f * rng.uniform(-1.4, 0.84)
                    w = rng.uniform(2.1, 4.72)
                    h = rng.uniform(3.2, 7.2)
                    s.rod(
                        v - z * 8 + f * 1.53,
                        v + z * h,
                        w * 1.3,
                        rng.choice([s.rock, s.stone, s.cliff]),
                        6,
                        w * 0.77,
                    )
                    if j % 2 == 0:
                        s.rod(v + z * (h - 0.74), v + z * (h + 1.8), w * 0.94, rng.choice(s.leaf[:4]), 7, w * 0.51)
            if i > 6 and i < 49:
                c = q + f * 3.62
                s.box(c - z * 2.14, 10.64, 4.13, 12, s.stone, u)
                s.box(c + z * 3.96, 10.64, 4.5, 0.51, s.plaster, u)
                for j in range(4):
                    s.box(c + u * (j * 2.5 - 3.75) + z * 4.7 + f * 1.7, 1.33, 0.95, 1.23, s.stone, u)
        s.flush("Promenade des Remparts · Le Rocher")
        # Tall salmon-coloured frontage overlooking Rascasse and the dark
        # masonry arcade along the bottom of the approach to the Rock.
        p, q = s.pt(-277, 793, 3.8), s.pt(-315, 802, 3.8)
        u, f = s.unit(q - p), -s.left(s.unit(q - p))
        s.block(p, q, 16, 6, s.stucco[7], 3.53, True)
        self.arcade(p + f * 2.64, u, 4.91, 3.5, 8, 2.89, s.stone, s.plaster, s.glass)
        for k in range(7):
            q = p + u * (3.53 + 5.04 * k)
            s.box(q + z * 6.28 + f * 1.23, 4.98, 3.41, 0.35, s.ivory, u)
            self.promenade.place("shrub_02", q + z * 6.45 + f * 2.33, 3.12)
        center = s.pt(-277, 760, 2.81)
        for i in range(6):
            p = center + s.Y * (i * 5.41 - 16)
            self.arcade(p - s.X * 6.83, -s.Y, 5.3, 4.3, 1, 2.99, s.stone, s.ivory, s.iron)
            s.box(p - s.Y * 2.65 - s.X * 1.37 + z * 7.73, 12.3, 5.52, 1.71, s.stone)
            s.box(p - s.Y * 2.65 - s.X * 7.53 + z * 8.42, 0.62, 5.55, 1.21, s.plaster)
        s.flush("Quai Antoine Ier · arcades and apartments")

    def terraces(self):
        s, z = self.s, self.s.Z
        s.group("25   /   Boulevard Albert Ier")
        # Scaffolding around the Garages and Tribune K, hospitality decks
        # and striped awnings on the port-facing side of the pit building.
        for i, side, rows, length in s.tribunes:
            u = s.heading(i)
            v = -s.left(u) * side
            p = s.at(i, side * (19 if i == 120 else 9))
            height = 1.5 + 0.49 * (rows - 1)
            rear = p + v * (0.86 * (rows - 1))
            for k in range(-length // 2, length // 2 - 2, 3):
                a, b = rear + u * k, rear + u * (k + 3)
                for x, y in ((a, b), (b, a)):
                    s.rod(x - z * 0.32, y + z * height, 0.055, s.chrome, 5)
                if k % 2:
                    s.rod(a - z * 2.69, a + z * (height + 2.21), 0.064, s.steel, 6)
            for h in (height + 0.43, height + 1.18, height + 2.19):
                s.box(rear + z * h + v * 0.41, length, 0.078, 0.091, s.steel, u)
            for d in [-1, 1]:
                q = rear + d * u * (length * 0.5 - 0.69) + z * (height + 1.96)
                s.box(q + v * 0.58, 2.64, 0.15, 0.99, s.blue, u)
                s.label(str(i // 40), q + v * 0.76, u * side, 0.62, s.white)
        s.flush("Tribune K and the swimming pool · undercroft and rails")
        # No balcony over the last service bay, where the two roads converge.
        for y in range(531, 691, 8):
            k = min(range(len(s.pit)), key=lambda i: abs(s.pit[i].y + y))
            u = s.unit(s.pit[k + 2] - s.pit[k - 2])
            f = s.left(u)
            c = s.pit_edge(k, -17.32)
            # The rear of the pit building faces the race track.
            s.box(c + z * 5.7 + f * 0.02, 7.74, 0.25, 3.35, s.glass, u)
            s.box(c + z * 4.13 + f * 0.68, 8.16, 2.53, 0.31, s.steel, u)
            s.box(c + z * 7.37 + f * 0.66, 8.14, 2.77, 0.28, s.white, u)
            for k in range(7):
                a = c + u * (k * 1.18 - 3.53)
                s.box(a + z * 6.1 + f * 0.345, 0.106, 0.18, 3.42, s.white, u)
                self.promenade.guest(a + z * 4.34 + f * 1.16, f)
            for d in [-1, 1]:
                a = c + u * d * 3.55 + f * 1.72
                s.rod(a - z * 0.71, a + z * 7.32, 0.144, s.white, 6)
            s.box(c + z * 4.89 + f * 1.81, 7.89, 0.064, 1.06, s.white, u)
            s.graphics.panel(c + z * 4.89 + f * 1.86, -u, 7.87, 1, "time", 2)
        s.flush("Back of pits · hospitality terrace")
        for i in range(2969, 3043, 7):
            p, u = s.at(i, -10.73), s.heading(i)
            f = -s.left(u)
            s.box(p - z * 4, 7.41, 6.72, 7.4, s.stone, u)
            s.box(p + z * 0.09, 7.32, 6.99, 0.68, s.ivory, u)
            s.box(p + z * 5.74 - f * 1.37, 7.38, 8.3, 0.3, s.plaster, u)
            for d in (-1, 1):
                q = p + f * 2.33 + u * d * 3.16
                s.rod(q, q + z * 5.71, 0.17, s.steel, 7)
                s.rod(q + z * 0.43, q + z * 1.83, 0.22, s.white, 7)
            for j in range(-3, 4):
                self.promenade.guest(p + u * j + z * 0.44 + f * 1.64, f)
                q = p + z * 5.84 + f * 2.74 + u * j
                s.box(q, 1.04, 0.54, 0.84, s.red if j % 2 else s.ivory, u)
        s.flush("Antony Noghès · viewing terrace")

    def build(self):
        self.hinterland()
        self.boulevard()
        self.chapel()
        self.rivage()
        self.rock()
        self.terraces()
