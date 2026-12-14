"""Hillside suites, the Ferradura retaining wall and the festival at Bico de Pato."""

from math import cos, pi, sin

import studio as s
from events import hillside
from interlagos_pits import BONE, GLASS, INDIGO, SHELL, STEEL, TAR
from interlagos_stands import front
from mathutils.kdtree import KDTree
from trackside import Z, footing

FOREST = s.mat("Village · lawn green", "088148")
SEA = s.mat("Village · skew panels", "067474")
APPLE = s.mat("Village · pale green", "60ba56")
BASALT = s.mat("Village · speakers", "19191c")
STONE = [s.mat("Ferradura · precast", c, grain=4) for c in ("a09177", "baac90", "a59d88", "b3a691")]
STREAK = s.mat("Ferradura · weathering", "867862", grain=5)


def suites(v):
    # The frontages climb in short steps between the two plateaus. Each has
    # its own ground height and back-of-house access on the service road.
    for name, a, b, depth, levels, sign, canvas in [
        ("Official Guest", (354, -362), (323, -318), 17, 2, "city", True),
        ("Terraço", (320, -313), (297, -282), 18, 2, "ribbons", True),
        ("São Paulo Lounge", (280, -251), (246, -205), 17, 2, "city", False),
        ("Ferrari São Paulo", (244, -201), (218, -166), 17, 2, "computer", False),
        ("Senna Club", (205, -148), (159, -112), 19, 2, "senna", True),
        ("Interlagos Suites", (144, -102), (80, -87), 13, 2, "city", False),
        ("Grand Prix Club", (294, -168), (248, -110), 24, 2, "city", True),
        ("Orange Tree Club", (38, -102), (7, -128), 11, 1, "city", True),
    ]:
        c, u, width = front(v, a, b, depth, 0)
        n = s.left(u)
        v.hospitality(
            name, 0, 1, 0, width, levels=levels, depth=depth, roof=canvas, sign=sign, footprint=(c, u)
        )
        # Vented skirt along the high side of the road cut, plus the narrow
        # panes and vertical battens on the shorter ends facing downhill.
        segments = round(width / 2.53)
        for j in range(segments):
            start = c + u * (width * (j / segments - 0.5)) + n * 0.25
            end = start + u * (width / segments)
            hi = [p + Z * 0.73 for p in (start, end)]
            lo = [p + Z * (v.floor(p) - p.z - 0.25) for p in (start, end)]
            s.poly([*lo, *hi[::-1]], INDIGO if j % 11 else TAR)
            s.rod(lo[0], hi[0], 0.048, STEEL, 5)
        for side in (1, -1):
            x = c + u * (width / 2 * side)
            for j in range(levels):
                for y in range(3, depth, 2):
                    p = x + n * (y + 0.88) + Z * (2.66 + j * 3.42)
                    s.box(p, 0.14, 1.8, 2.82, s.choice(GLASS), u)
                    s.box(p - n * 0.96, 0.24, 0.13, 3.52, SHELL, u)
            s.box(x + n * depth / 2 + Z * (1 + 3.42 * levels), 0.46, depth + 0.49, 0.36, BONE, u)
        if not canvas:
            cap = c + Z * (1 + levels * 3.42)
            s.box(cap + n * 1.6, width + 0.56, 4.66, 0.33, SHELL, u)
            for j in range(segments // 3):
                p = cap + u * (width * ((j + 0.5) / (segments // 3) - 0.5)) + n * (depth - 2.64)
                s.box(p + Z * 0.55, 2.07, 1.96, 1.04, STEEL, u)
                s.rod(p + Z * 1.06, p + Z * 1.13, 0.71, TAR, 12)
        s.flush(name + " · end elevations")


def cutting(v):
    """Stained shuttering panels behind the left catch fence, T6 to T8."""
    r = v.road
    feet = []
    prior = None
    # Laranjinha runs beneath pit entry. Tie the upper edge to the
    # back of its parapet as the two roads converge to within 5.2 m.
    lane = [s.pt(*xyz) for xyz in s.data["pit"][:321]]
    nearest = KDTree(len(lane))
    for j, point in enumerate(lane):
        nearest.insert(point.xy.to_3d(), j)
    nearest.balance()
    for k in range(2052, 2285, 4):
        face = r.roadside(k, -1)
        _, j, gap = nearest.find(face.xy.to_3d())
        offset = max(0.66, min(5.86, gap - 6.5))
        p = r.roadside(k, -1, offset)
        behind = p - r.right[k] * min(3.48, gap - offset - 3.92)
        ground = v.floor(p)
        behind.z = v.floor(behind) - 0.21
        taper = min(1, (k - 2052) / 24, (2284 - k) / 24)
        p.z = ground - 0.24
        q = p.copy()
        q.z = max(behind.z, ground + 1.14 + 4.7 * taper)
        if gap < 21:
            t = min(1, (21 - gap) / 8)
            edge = lane[j] + s.left(s.unit(lane[j + 1] - lane[j - 1])) * 4.96
            behind = behind.lerp(edge, t)
            # Do not project the cap onto the upper driving surface.
            q.z += (lane[j].z - 0.13 - q.z) * t
            behind.z = min(behind.z, q.z - 0.06)
        feet.append(p)
        if prior:
            a, b, c = prior
            v.exclude((a + p) * 0.5, s.unit(p - a), (p - a).length + 2, 13.4)
            # Bury a skirt beneath the sampled contact line in case the
            # terrain bends away between two panels.
            s.poly([a - Z * 1.64, p - Z * 1.64, q, b], s.choice(STONE))
            s.poly([b, q, behind, c], r.grass)
            u = s.unit(q - b)
            outward = r.right[k]
            s.span(b, q, 0.43, 0.21, BONE)
            for _ in range(4):
                x = s.uniform(0.06, 0.95)
                top = b.lerp(q, x) + outward * 0.035
                bot = top.lerp(a.lerp(p, x) + outward * 0.035, s.uniform(0.08, 0.54))
                s.poly([top, top + u * s.uniform(0.064, 0.34), bot], STREAK)
            s.rod(b, b + Z * 1.1, 0.049, STEEL, 5)
            for h in (0.52, 1.04):
                s.rod(b + Z * h, q + Z * h, 0.047, STEEL, 5)
            # The long blue panels sit on the concrete, above the
            # continuous low row of boards at the foot of the cut.
            if 2172 < k <= 2268:
                start = a + r.right[k - 4] * 0.122
                end = p + outward * 0.122
                start.z = r.roadside(k - 4, -1).z + 2.49
                end.z = face.z + 2.49
                high = Z * 2.98
                part = ((k - 2176) // 4) % 3
                v.graphics.quad([start, end, end + high, start + high], "exchange", part / 3, (part + 1) / 3)
                for lift in (Z * 0, high):
                    s.rod(start + lift, end + lift, 0.068, INDIGO, 5)
        if k == 2284 or k == 2052:
            # Return panels into the hill to close the exposed end of the cut.
            corner = behind.copy()
            corner.z = p.z
            s.poly([p, q, behind, corner], STONE[1])
        prior = (p, q, behind)
    footing(s.flush("Ferradura · concrete cut"), "cutting", feet)


def stage(v):
    """Open green stage across the slope from the checked village dome."""
    u = s.unit(s.pt(0.77, 0.64))
    n = s.left(u)
    p = s.pt(216, -618)
    p.z = max(v.floor(p + s.az(j * pi / 12) * 12) for j in range(24)) + 0.56
    v.exclude(p, u, 29, 26)
    s.box(p - Z * 0.36, 24, 14, 0.68, TAR, u)
    s.box(p + Z * 3.88 + n * 6, 23, 0.91, 8, BASALT, u)
    feet = []
    for side in (-1, 1):
        for d in (-6, 5):
            start = p + u * (side * 10.8) + n * d
            start.z = v.floor(start) - 0.27
            feet.append(start)
            end = start + Z * (p.z - start.z + 9.74)
            s.rod(start, end, 0.72, FOREST, 14)
            s.rod(end - Z * 1.75, end, 1.08, APPLE, 14)
        for i in range(9):
            s.box(p + u * side * 8.5 - n * 5.8 + Z * (8.75 - 0.48 * i), 1.64, 1.07, 0.436, BASALT, u)
        c = p + u * side * 10.8 - n * 6.82 + Z * 4.2
        s.box(c, 4.52, 0.62, 4.55, TAR, u)
        v.graphics.panel(c - n * 0.33, u, 4.26, 4.37, "video")
    s.rod(p + Z * 9, p + Z * 10.63, 13.85, FOREST, 40)
    s.rod(p + Z * 10.53, p + Z * 10.78, 13.96, APPLE, 40)
    v.graphics.panel(p - n * 13.89 + Z * 9.85, u, 7, 1.52, "village")
    footing(s.flush("Palco · Village"), "stage piers", feet)


def dome(v):
    p = s.pt(146, -596)
    p.z = v.floor(p)
    v.exclude(p, s.X, 31, 31)
    radius = 13.83
    feet = []
    last = None
    for j in range(10):
        angle = pi * j / 18
        ring = []
        for i in range(44):
            point = p + (s.az(pi * (i + 0.42 * j) / 22) * cos(angle) + Z * sin(angle)) * radius
            if j == 0:
                base = point + Z * (v.floor(point) - p.z - 0.21)
                feet.append(base)
                s.rod(base, point + Z * 2.36, 0.137, FOREST, 6)
            ring.append(point + Z * 1.33)
        if last:
            for i in range(44):
                mat = (SEA, FOREST)[(i + j) % 2] if j % 3 else (APPLE, FOREST)[i % 2]
                face = [last[i - 1], last[i], ring[i]]
                if j < 9:
                    face.append(ring[i - 1])
                s.poly(face, mat)
                if j == 1:
                    s.poly([feet[i - 1], feet[i], last[i], last[i - 1]], FOREST)
        last = ring
    footing(s.flush("Domo · Village"), "dome", feet)


def build(v):
    s.group("05   /   Ferradura · hospitality")
    suites(v)
    cutting(v)
    s.group("06   /   Heineken Village")
    dome(v)
    stage(v)
    for a, b, levels in [(2784, 2831, 6), (2836, 2891, 6), (2898, 2942, 5), (2974, 3052, 4)]:
        hillside(v, a, b, -1, 6.7, levels, rise=0.2, length=22, occupancy=0.71, name="Village · grass bank")
    v.screen(2919, -1, 39, width=13, yaw=-0.36)
    v.screen(3060, -1, 35, width=14, yaw=0.17)
    # Screened service tents behind the suites, the temporary club and
    # the lake end of the climb. Step each fabric unit down to the slope.
    for x, y, dx, dy, count, width in [
        (352, -310, -6.4, 8.6, 6, 10),
        (286, -95, -6.4, 8.6, 5, 10),
        (393, -414, 7.4, 2.9, 5, 7.7),
        (302, -766, -7.93, 2.72, 7, 8),
        (82, -607, 5.17, -4.89, 6, 6.8),
        (221, -570, 7.49, 2.72, 5, 7.5),
        (291, -669, 7.03, 2.38, 4, 7),
        (334, -812, 7.27, 2.36, 6, 7.3),
        (324, 280, 7.91, 1.33, 5, 7.5),
    ]:
        u = s.unit(s.pt(dx, dy))
        for i in range(count):
            p = s.pt(x + i * dx, y + i * dy)
            if not v.road.outside(p, width * 0.82) or v.occupied(p, width * 0.50):
                continue
            p.z = max(v.floor(p + s.az(k * pi / 4) * width * 0.68) for k in range(8))
            low = min(v.floor(p + s.az(k * pi / 4) * width * 0.68) for k in range(8))
            s.box(p - Z * ((p.z - low) / 2 + 0.21), width - 0.23, width - 0.23, p.z - low + 0.62, BONE, u)
            v.tent(p, width, width, u)
    s.flush("Praça · peaked tents")
