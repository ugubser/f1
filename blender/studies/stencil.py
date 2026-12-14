"""Drape plan drawings over the triangles of a painted escape road."""

from math import pi

import studio as s
from trackside import Z, attribute


def cut(poly, origin, normal):
    """Clip in XY, interpolating Z on the actual surface edge."""
    result = []
    for a, b in s.ring(poly):
        p, q = (a - origin).dot(normal), (b - origin).dot(normal)
        if p >= 0:
            result.append(a)
        if p * q < 0:
            result.append(a.lerp(b, p / (p - q)))
    return result


def area(points):
    c = points[0]
    return sum((a - c).cross(b - c).z for a, b in s.ring(points)) * 0.5


class Apron:
    """Lay the actual paved shoulder once. Accumulate single-sided triangles and clip convex artwork against them.

    An apron can be many times wider on one side of a hairpin than the
    other. Track-relative UVs stretch the art there and a flat quad can
    disappear into the changing grade.
    """

    def __init__(self, road, start, stop, side, pigment):
        self.triangles = []
        self.graphics = road.graphics
        for i in range(start, stop):

            def section(j):
                edge = road.limit(j, side)
                far = road.barrier(j, side) + 0.22
                fraction = (10 - edge) / (far - edge)
                a = road.at(j, side * edge, -0.009)
                b = road.at(j, side * far, -0.077)
                # Match adjacent ordinary shoulder sections at the two seams.
                hinge = (
                    a.lerp(b, fraction)
                    if j in (start, stop)
                    else road.at(j, side * 10, -0.009 - 0.068 * fraction)
                )
                return [a, hinge, b]

            a, b = section(i), section(i + 1)
            for k in range(2):
                row = [a[k], a[k + 1], b[k + 1], b[k]][::side]
                for triangle in (row[:3], [row[0], row[2], row[3]]):
                    if area(triangle) <= 0:
                        raise ValueError(f"Fold in painted apron at {i}")
                    self.triangles.append(triangle)
                    s.poly(triangle, pigment)

        base = s.flush("Field · painted pavement")
        base["contact_material"] = pigment.name
        base["exposed_surface"] = True

    def backdrop(self, edge, normal, mat):
        for tri in self.triangles:
            cap = cut(tri, edge, normal)
            if len(cap) > 2 and area(cap) > 1e-6:
                s.poly([p + Z * 0.009 for p in cap], mat)

    def project(self, outline, depth):
        planes = [(a, s.left(b - a)) for a, b in s.ring(outline)]
        total = 0
        for tri in self.triangles:
            pts = tri
            for p, n in planes:
                pts = cut(pts, p, n)
                if len(pts) < 3:
                    break
            else:
                value = area(pts)
                if value > 1e-6:
                    total += value
                    yield [p + Z * depth for p in pts]
        if abs(total - area(outline)) > 0.06:
            raise ValueError(
                f"Off the apron at {outline[0]} by {area(outline) - total:.2f} square metres"
            )

    def star(self, centre, radius, colors, rotation=0.0):
        for j, pigment in enumerate(colors):
            ring = [
                centre
                + s.az(rotation + i * pi / 5)
                * (radius - j * 0.54)
                * (1 if i % 2 == 0 else 0.382)
                for i in range(10)
            ]
            for a, b in s.ring(ring):
                for pts in self.project([centre, a, b], 0.019 + j * 0.012):
                    s.poly(pts, pigment)

    def lettering(self, name, centre, u, width, height, tile):
        """Render at a constant plan scale with a cropped region of the venue atlas."""
        v = s.left(u)
        a, b = u * (width * 0.5), v * (height * 0.5)
        rect = [centre - a - b, centre + a - b, centre + a + b, centre - a + b]
        x, y, w, h = self.graphics.slots[tile]
        uv = []
        s.flush(name + " · ground coat")
        for pts in self.project(rect, 0.014):
            for p in pts:
                d = p - centre
                uv.append(
                    (
                        x + w * (0.5 + d.dot(u) / width),
                        y + h * (0.5 - d.dot(v) / height),
                    )
                )
            s.poly(pts, self.graphics.sheet)
        attribute(s.flush(name), uv, "Boards", uv=True)
