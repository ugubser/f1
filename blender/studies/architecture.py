"""Map-backed city infill and individual curtain-wall towers."""

from math import cos, pi, sin

import studio as s
from trackside import footing, Z


def city(venue, omit=(), replacements=()):
    """Footprint shells, with windows, balconies and roof equipment at trackside."""
    shades = [
        s.mat(f"Roof {i}", c) for i, c in enumerate(("b3afa0", "66686a", "aa7967", "5c6a78", "968b80", "b9bab5"))
    ]
    neutral = [
        s.mat(f"Stucco {i}", c) for i, c in enumerate(("ca9679", "d7d1bd", "e2e1d5", "707a85", "be9172", "afb1ac"))
    ]
    bases = []
    for idx, _, height, d, coords in s.data["houses"]:
        if idx in omit:
            continue
        pts = [s.pt(*p) for p in coords]
        center = sum(pts, s.V()) / len(pts)
        if d < 125 and (venue.occupied(center, 4) or any(venue.occupied(p) for p in pts)):
            continue
        if any((center - p).xy.length < radius for p, radius in replacements):
            continue
        # The lowest actual footprint vertex anchors the skirt of every building.
        levels = [venue.floor(p) for p in pts]
        low = min(levels)
        if low < -0.63 and not s.inland:
            continue
        p = pts[levels.index(low)] + Z * (low - 0.24)
        bases.append(p)
        base = sum(levels) / len(levels)
        H = base + height
        taller = height > 23
        close = d < 315
        wall = s.choice(s.glasses if taller else neutral)
        roof = s.choice(shades)
        s.solid([p + Z * (low - 0.24) for p in pts], [p + Z * H for p in pts], wall, roof)
        if height < 10.5 and d > 140:
            continue
        if taller:
            s.box(center + Z * (H + 1.53), 6.7, 7.8, 3.3, roof)
            if height > 75:
                s.rod(center + Z * H, center + Z * (H + height * 0.056), 0.21, s.steel, 5)
        for a, b in s.ring(pts):
            length = (b - a).length
            if length < 3 or (not close and length < 9):
                continue
            u = s.unit(b - a)
            out = -s.left(u)
            if close:
                # Most of the St Kilda Road buildings have projecting floor slabs.
                curtain = wall in s.glasses
                count = max(1, round(height / 3.37))
                for i in range(count):
                    level = base + height * (i + 0.26) / count
                    q = a + Z * level + out * 0.084
                    if not curtain:
                        s.panel(
                            q + u * 0.25, q + u * (length - 0.25), height * 0.53 / count, s.choice(s.glasses[:5])
                        )
                    if height > 15:
                        s.span(q - Z * 0.55, q + u * length - Z * 0.55, 0.74, 0.29, s.white if i % 5 else s.slate)
                if length > 8:
                    n = round(length / 4.21)
                    for i in range(1, n):
                        p = a.lerp(b, i / n) + out * 0.154
                        s.box(
                            p + Z * (base + height * 0.5), 0.15, 0.34, height, s.steel if curtain else s.white, u
                        )
                s.span(a + Z * H, b + Z * H, 0.54, 0.49, s.white)
            elif taller:
                for f in (0.22, 0.47, 0.69, 0.93):
                    z = base + height * f
                    s.panel(a + out * 0.12 + Z * z, b + out * 0.12 + Z * z, 0.92, s.choice(shades))
        if len(bases) >= 750:
            footing(s.flush("Distant districts"), "building bases", bases)
            bases = []
    if bases:
        footing(s.flush("Distant districts"), "building bases", bases)


def rounded_tower(c, u, width, depth, floors, radius=6.0, glazing=None, trim=None):
    """Rounded balconies, vertical fins, narrow mullions and a recessed penthouse."""
    v = s.left(u)
    glazing = glazing or s.glasses[2]
    trim = trim or s.white
    height = floors * 3.36

    def outline(dx, z):
        row = []
        for k in range(4):
            x = width * 0.5 - radius
            y = depth * 0.5 - radius
            core = c + u * (x if k in (0, 3) else -x) + v * (y if k < 2 else -y) + Z * z
            for j in range(6):
                t = (k + j / 5) * pi * 0.5
                row.append(core + (u * cos(t) + v * sin(t)) * (radius + dx))
        return row

    s.solid(outline(-0.4, -2), outline(-0.4, height), glazing)
    for j in range(1, floors + 1):
        h = 3.36 * j
        s.solid(outline(0.96, h - 0.32), outline(0.96, h), trim)
        if j < floors:
            for a, b in s.ring(outline(0.85, h + 0.05)):
                s.panel(a, b, 0.96, s.glasses[3])
    for a, b in s.ring(outline(-0.34, 0)):
        n = max(1, round((b - a).length / 3.7))
        for j in range(n):
            p = a.lerp(b, j / n)
            s.box(p + Z * (height * 0.5), 0.165, 0.165, height, s.chrome, u)
    for d in (-1, 1):
        for t in (-1, 1):
            p = c + u * (width * 0.33 * d) + v * (depth * 0.5 + 0.86) * t
            s.box(p + Z * (height * 0.5), 0.76, 0.58, height + 1.8, s.white, u)
    s.box(c + Z * (height + 1.85), width * 0.63, depth * 0.7, 3.4, s.glass, u)
    s.box(c + Z * (height + 3.68), width * 0.71, depth * 0.74, 0.46, trim, u)
    s.flush("Rounded balconies")


class Frontages:
    """Index street polygons so that shrubs, trees and kiosks stay outside walls."""

    def __init__(self):
        self.cells = {}

    def add(self, points):
        corners = [(p.x, p.y) for p in points]
        xs, ys = zip(*corners)
        for ix in range(int((min(xs) - 4) // 32), int((max(xs) + 4) // 32) + 1):
            for iy in range(int((min(ys) - 4) // 32), int((max(ys) + 4) // 32) + 1):
                self.cells.setdefault((ix, iy), []).append(corners)

    def blocked(self, p, pad):
        x, y = p.x, p.y
        for polygon in self.cells.get((int(x // 32), int(y // 32)), ()):
            inside = False
            for (ax, ay), (bx, by) in s.ring(polygon):
                if (ay > y) != (by > y) and x < ax + (y - ay) * (bx - ax) / (by - ay):
                    inside = not inside
                dx, dy = bx - ax, by - ay
                t = max(
                    0,
                    min(
                        1,
                        ((x - ax) * dx + (y - ay) * dy) / max(1e-8, dx * dx + dy * dy),
                    ),
                )
                if (ax + t * dx - x) ** 2 + (ay + t * dy - y) ** 2 < pad * pad:
                    return True
            if inside:
                return True
        return False


def fanlight(p, u, width, height, glass, trim, elaborate=False):
    """Tall glazed opening with recessed masonry and a radial fanlight."""
    n = -s.left(u)
    radius = width * 0.5
    y = p + Z * (height - radius)
    s.panel(p - u * radius, p + u * radius, height - radius, glass)
    crown = [u * cos(pi * j / 10) + Z * sin(pi * j / 10) for j in range(11)]
    s.poly([y + v * radius for v in crown], glass)
    for i, (a, b) in enumerate(zip(crown, crown[1:])):
        lip = 0.22 if i in (4, 5) else 0.148
        s.poly(
            [
                y + v * r + n * z
                for v, r, z in [
                    (a, radius, 0.018),
                    (a, radius + lip, 0.093),
                    (b, radius + lip, 0.093),
                    (b, radius, 0.018),
                ]
            ],
            trim,
        )
        if elaborate and i in (2, 5, 8):
            s.rod(y + n * 0.03, y + a * radius + n * 0.03, 0.03, s.bronze, 4)
    for end in (-1, 1):
        b = p + u * end * (radius + 0.08) + n * 0.036
        s.box(
            b + Z * (height - radius) * 0.5,
            0.155,
            0.18,
            height - radius + 0.06,
            trim,
            u,
        )
        if elaborate:
            s.box(b + Z * (height - radius), 0.31, 0.245, 0.145, trim, u)
    s.box(y + n * 0.049, width, 0.08, 0.116, trim, u)
    s.box(
        p + n * 0.046 + Z * (height - radius) * 0.5,
        0.083,
        0.072,
        height - radius,
        trim,
        u,
    )
