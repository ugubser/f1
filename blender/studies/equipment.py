"""Reusable race-weekend equipment. Vehicle local +X points forward."""

from math import pi

import studio as s
from trackside import Z, instance, footing
from park import reuse

X, Y = s.X, s.Y


def wheels(c, axle, width, radius, tyre, rim):
    for d in (-1, 1):
        p = c + X * axle + Y * d * (width * 0.5 - 0.13) + Z * radius
        s.rod(p - Y * 0.144, p + Y * 0.144, radius, tyre, 16)
        p += Y * 0.146 * d
        s.rod(p, p + Y * d * 0.027, radius * 0.64, rim, 14)
        s.rod(p + Y * d * 0.029, p + Y * d * 0.061, radius * 0.25, tyre, 8)


class Equipment:
    def __init__(self, venue, people):
        self.venue = venue
        self.people = people
        self.iron = s.mat("Chassis", "21252c", 0.43, 0.4)
        self.yellow = s.mat("Cab yellow", "fea820", 0.54, 0.31)
        self.tread = s.mat("Radial", "14161b", 0.92)
        self.orange = s.mat("Service orange", "f85108", 0.54)
        self.glass = s.mat("Glazing · visor", "244454", 0.21, 0.26)
        self.vans = []
        for color in [s.white, s.navy, s.steel, self.orange]:
            self.vans.append(s.prototype(lambda: self.van(color)))
        for i, mesh in enumerate(self.vans):
            mesh.name = "Static_van_" + str(i)
        self.genset = s.prototype(self.generator)
        self.genset.name = "Static_generator"
        self.hoist = s.prototype(self.lift)
        self.hoist.name = "Static_hoist"
        self.camera = s.prototype(self.platform)
        self.camera.name = "Static_podium"

    def van(self, color):
        # Van with a sloping cab, separate door glass and speed stripe.
        s.box(Z * 0.61, 5.3, 1.91, 0.38, self.iron)
        s.box(Z * 1.01, 5.56, 2, 0.88, color)
        s.box(Z * 1.81 - X * 0.71, 3.84, 1.99, 1.72, color)
        s.box(Z * 2.56 - X * 0.48, 4.52, 2.03, 0.175, color)
        for d in (-1, 1):
            a = Y * d * 1.007
            b = [a + Z * z + X * x for x, z in ((1.27, 1.46), (2.46, 1.46), (1.67, 2.43), (1.27, 2.43))]
            s.poly(b, self.glass)
            s.rod(b[1], b[2], 0.084, color, 6)
            s.box(a + Z * 1.17, 5.36, 0.019, 0.103, self.iron)
            s.box(a + Z * 1.66 + X * 2.21, 0.19, 0.18, 0.25, self.iron)
            s.box(a + Z * 1.89 - X * 2.63, 0.114, 0.049, 0.87, s.red)
            s.box(a + Z * 1.15 + X * 2.75 - Y * 0.22 * d, 0.094, 0.478, 0.265, s.white)
        s.poly(
            [X * 2.48 + Y * y + Z * 1.44 for y in (-1, 1)] + [X * 1.7 + Y * y + Z * 2.45 for y in (1, -1)],
            self.glass,
        )
        s.box(X * 2.784 + Z * 0.855, 0.055, 1.47, 0.46, self.iron)
        s.box(-X * 2.799 + Z * 0.823, 0.054, 0.5, 0.187, s.gold)
        for x in (-1.81, 1.88):
            wheels(s.V(), x, 2.04, 0.395, self.tread, s.steel)

    def generator(self):
        s.box(Z * 0.23, 3.17, 1.36, 0.45, self.iron)
        s.box(Z * 1.12, 3.09, 1.26, 1.48, s.plaster)
        s.box(Z * 1.87, 3.18, 1.33, 0.08, self.iron)
        for d in (-1, 1):
            for i in range(8):
                s.box(Y * 0.641 * d + Z * (0.78 + i * 0.116) - X * 0.72, 1.26, 0.043, 0.066, self.iron)
            s.box(Y * 0.64 * d + Z * 1.48 + X * 0.88, 0.46, 0.05, 0.37, self.iron)
        s.rod(Z * 1.89 - X, Z * 2.24 - X, 0.102, s.steel, 8)

    def lift(self):
        # Track recovery crane, stowed behind the fence.
        s.box(Z * 1.15, 8.76, 2.62, 1.02, self.iron)
        s.box(Z * 1.69, 9.01, 2.77, 0.45, self.yellow)
        for x in (-3.33, -1.9, 1.93, 3.36):
            wheels(s.V(), x, 2.86, 0.695, self.tread, s.steel)
        s.box(X * 3.49 + Z * 2.58, 2.01, 2.69, 1.65, self.glass)
        s.box(X * 3.49 + Z * 3.47, 2.14, 2.78, 0.17, self.yellow)
        s.box(-X * 0.96 + Z * 2.72, 4.52, 2.37, 1.58, self.yellow)
        s.box(-X * 3.19 + Y * 0.64 + Z * 3.28, 1.86, 1.23, 2.19, self.glass)
        s.box(-X * 3.19 + Y * 0.64 + Z * 4.44, 2.04, 1.38, 0.185, self.yellow)
        a = -X * 1.6 + Z * 3.27
        b = X * 7.37 + Z * 19.75
        for j in range(3):
            p = a.lerp(b, j / 3)
            q = a.lerp(b, (j + 1) / 3)
            s.rod(p, q, 0.56 - 0.095 * j, self.yellow, 6)
            s.rod(p, p.lerp(q, 0.071), 0.59 - 0.095 * j, self.iron, 6)
        s.rod(a + X * 2.59, a.lerp(b, 0.44), 0.152, s.steel, 7)
        s.rod(a + X * 1.99, a.lerp(b, 0.28), 0.21, self.iron, 6)
        for side in (-1, 1):
            s.rod(b + Y * 0.13 * side, b + Y * 0.13 * side - Z * 3.86, 0.034, self.iron, 5)
        s.box(b - Z * 3.91, 0.32, 0.38, 0.68, self.yellow)

    def platform(self):
        # Portable elevated television camera on scaffold.
        for x in (-1, 1):
            for y in (-1, 1):
                a = X * 1.31 * x + Y * 1.14 * y
                s.rod(a - Z * 0.65, a + Z * 5.91, 0.066, s.steel)
                for i in range(3):
                    s.rod(a + Z * 1.6 * i, a - X * 2.62 * x + Z * 1.6 * (i + 1), 0.044, s.steel, 5)
                for z in (4.69, 5.41, 5.92):
                    for b in (a - X * 2.62 * x, a - Y * 2.28 * y):
                        if x + y >= 0:
                            s.rod(a + Z * z, b + Z * z, 0.043, s.steel, 5)
        s.box(Z * 4.72, 2.92, 2.64, 0.22, self.iron)
        s.box(Z * 5.22, 2.83, 2.54, 0.79, s.navy)
        for j in range(3):
            s.rod(s.az(j * 2 * pi / 3) * 0.59 + Z * 4.81, Z * 6.18, 0.043, s.steel)
        s.box(Z * 6.32, 0.69, 0.98, 0.59, self.iron)
        s.rod(Z * 6.38 - Y * 0.48, Z * 6.38 - Y * 1.25, 0.221, self.iron, 10, 0.296)
        s.rod(Z * 6.38 - Y * 1.25, Z * 6.38 - Y * 1.29, 0.251, self.glass, 10)
        s.box(Z * 6.4 + Y * 0.65, 0.53, 0.18, 0.41, self.glass)

    def place(self, mesh, p, u, width, depth):
        # Reject narrow shores, steep grades and previously reserved spaces.
        v = s.left(u)
        samples = [p] + [p + u * (width * i * 0.5) + v * (depth * j * 0.5) for i in (-1, 1) for j in (-1, 1)]
        if any(not self.venue.road.outside(k, 0.46) or self.venue.occupied(k, 0.38) for k in samples):
            return False
        heights = [self.venue.floor(k) for k in samples]
        if min(heights) < -0.48 or max(heights) - min(heights) > 0.48:
            return False
        p.z = heights[0] - 0.015
        self.venue.exclude(p, u, width, depth)
        ob = instance(mesh, p, u)
        footing(ob, "event equipment")
        return True

    def post(self, i, d, television=False):
        road = self.venue.road
        p = road.roadside(i, d, 3.48)
        u = -s.heading(i) * d
        v = s.left(u)
        if television:
            self.place(self.camera, p, u, 3.2, 2.84)
            return
        if not road.outside(p, 2.45) or self.venue.occupied(p, 2.45):
            return
        p.z = self.venue.floor(p)
        if p.z < -0.31:
            return
        self.venue.exclude(p, u, 4.12, 3.1)
        # The canopy protects a pair of workers, with coloured flags and an extinguisher.
        s.box(p + Z * 2.72, 3.58, 2.53, 0.17, s.white, u)
        s.box(p + Z * 1.21 + v * 1.12, 3.47, 0.19, 2.99, self.iron, u)
        for side in (-1, 1):
            q = p + u * side * 1.65
            s.rod(q - v * 1.04 - Z * 0.37, q - v * 1.04 + Z * 2.72, 0.056, s.steel, 5)
            s.box(q + Z * 0.47, 0.13, 2.11, 1.54, self.orange, u)
        for j, mat in enumerate([s.gold, s.azure, s.red, s.sage]):
            a = p + u * (1.06 + j * 0.13) - v * 1.27
            s.rod(a - Z * 0.15, a + Z * (1.36 + j * 0.12), 0.054, mat, 5)
        a = p - u * 1.24 - v * 1.44
        s.rod(a - Z * 0.09, a + Z * 0.89, 0.155, s.red, 8)
        s.box(a + Z * 0.93, 0.21, 0.114, 0.146, self.iron, u)
        footing(s.flush("Intervention post"), "marshal huts", [p])
        for j, name in enumerate(("engineer-in-hard-hat", "oil-rig-worker")):
            q = p + u * (j * 1.1 - 0.5) - v * (0.54 + j * 0.46)
            q.z = self.venue.floor(q) - 0.035
            reuse(self.people[name], q, u, 0.98)


class Visitors:
    """Cars in spectator fields with both axles resting on the local grade."""

    def __init__(self, venue):
        self.venue = venue
        self.models = []
        self.tyres = [s.V((x, y, 0)) for x in (-1.36, 1.36) for y in (-0.763, 0.763)]
        for i, paint in enumerate([s.white, s.iron, s.steel, s.slate, s.red, s.azure]):

            def build(colour=paint, tall=i % 2):
                s.box(Z * 0.48, 4.37, 1.8, 0.41, s.black)
                s.box(Z * 0.791, 4.42, 1.86, 0.61, colour)
                back = -1.45 - 0.33 * tall
                roof = 1.48 + 0.21 * tall
                corners = [
                    s.V((x, y, 1.07)) for x, y in [(-1.92, -0.882), (1.48, -0.882), (1.48, 0.882), (-1.92, 0.882)]
                ]
                top = [
                    s.V((x, y, roof)) for x, y in [(back, -0.746), (0.86, -0.746), (0.86, 0.746), (back, 0.746)]
                ]
                s.solid(corners, top, s.glass, colour)
                s.box(Z * (roof + 0.04) + X * ((back + 0.86) * 0.5), 0.86 - back, 1.486, 0.09, colour)
                for a, b in zip(corners, top):
                    s.rod(a, b, 0.041, colour, 4)
                for side in (-1, 1):
                    s.rod(
                        X * -0.29 + Y * side * 0.897 + Z * 1.06,
                        X * -0.29 + Y * side * 0.765 + Z * roof,
                        0.05,
                        s.black,
                        4,
                    )
                    for y in (-0.63, 0.63):
                        s.box(
                            X * 2.21 * side + Y * y + Z * 0.852, 0.04, 0.49, 0.169, s.red if side < 0 else s.white
                        )
                for p in self.tyres:
                    a = p + Z * 0.32
                    s.rod(a - Y * 0.167, a + Y * 0.167, 0.32, s.black, 8)

            model = s.prototype(build)
            model.name = f"Static_weekend_car_{i}"
            self.models.append(model)

    def place(self, c, u):
        from mathutils import Matrix

        # Fit a plane to the wheel contacts. Reject nonplanar spots instead
        # of parking on a kerb or letting one side float above the bank.
        v = s.left(u)
        heights = [self.venue.floor(c + u * p.x + v * p.y) for p in self.tyres]
        z = sum(heights) / 4
        a, b, d, e = heights
        dx = (d + e - a - b) / (4 * 1.36)
        dy = (e + b - d - a) / (4 * 0.763)
        if abs(dx) > 0.247 or abs(dy) > 0.226 or abs(a + e - b - d) > 0.138:
            return
        f = (u + Z * dx).normalized()
        up = f.cross(v + Z * dy).normalized()
        basis = Matrix([f, up.cross(f), up]).transposed()
        c.z = z - 0.026
        if any(abs((q := c + basis @ p).z - self.venue.floor(q)) > 0.082 for p in self.tyres):
            return
        mesh = s.choice(self.models[:4] if s.rng.random() < 0.7 else self.models)
        ob = instance(mesh, c, u)
        ob.rotation_euler = basis.to_euler()
        footing(ob, "parked tyres", self.tyres)

    def field(self, c, u, width, rows, fill=0.85):
        """Place double rows around a service aisle. Keep existing assets clear."""
        v = s.left(u)
        for j in range(rows):
            base = c + v * ((j - (rows - 1) / 2) * 15.34)
            for k in range(width):
                point = base + u * ((k - (width - 1) / 2) * 3.12)
                for side in (-1, 1):
                    p = point + v * (side * 4.86 + s.uniform(-0.21, 0.21)) + u * s.uniform(-0.18, 0.18)
                    if (
                        s.rng.random() > fill
                        or self.venue.occupied(p, 3.08)
                        or not self.venue.road.outside(p, 4.02)
                    ):
                        continue
                    self.place(p, s.unit(v * side + u * s.uniform(-0.041, 0.041)))
        self.venue.exclude(c, u, width * 3.15, rows * 15.41)
